#!/usr/bin/env python3
"""Inject computed pipeline variables into the advanced manuscript."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Callable
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from _bootstrap import bootstrap_project

PROJECT_ROOT = bootstrap_project()

from infrastructure.core.files.portability import PUBLICATION_TEXT_SUFFIXES, sanitize_machine_local_text
from infrastructure.core.files.secure_write import (
    atomic_write_bytes_confined,
    read_bytes_confined,
    unlink_confined,
)
from infrastructure.core.logging.utils import get_logger, log_operation
from infrastructure.rendering.manuscript_injection import (
    hydrate_manuscript_tree,
    validate_hydration_paths,
    validate_project_selection,
)

from manuscript.variables import compute_variables, inject_variables

logger = get_logger(__name__)

_EXCLUDED_DOC_FILENAMES = frozenset({"AGENTS.md", "MANUSCRIPT_STATUS.md", "README.md", "SYNTAX.md"})
_HYDRATION_MANIFEST = "hydration_manifest.json"
_HYDRATION_SCHEMA = "template-hydrated-manuscript/v1"
_HYDRATION_FILE_BYTES = 8 * 1024 * 1024
_HYDRATION_TOTAL_BYTES = 64 * 1024 * 1024
_HYDRATION_MANIFEST_BYTES = 512 * 1024
_TOKEN_RE = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")


def _hydration_member(name: str) -> bool:
    """Source code owns numbered sections and finite rendering auxiliaries."""
    return (
        name in {"config.yaml", "preamble.md", "references.bib"}
        or re.fullmatch(r"[0-9]{2}[a-z]?_.+\.md", name) is not None
    )


def _validate_docs_hydration_paths(project_root: Path, *, retain_variables: bool) -> None:
    """Apply the shared hydration path rules to the canonical docs/manuscript tree."""
    source = project_root / "docs" / "manuscript"
    if not source.is_dir() or source.is_symlink():
        raise ValueError("hydration requires a regular source manuscript directory")
    entries = list(source.iterdir())
    if len(entries) > 512 or any(path.is_symlink() for path in entries):
        raise ValueError("hydration refuses linked or unbounded manuscript source entries")
    for directory in (project_root / "output", project_root / "output" / "manuscript"):
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            raise ValueError("hydration refuses linked or non-directory output paths")
    if retain_variables:
        variables_path = project_root / "output/data/manuscript_variables.json"
        parent = variables_path.parent
        if parent.is_symlink() or variables_path.is_symlink():
            raise ValueError("manuscript variables refuse linked output paths")
        if parent.exists() and not parent.is_dir():
            raise ValueError("manuscript variables require a data directory")
        if variables_path.exists() and not variables_path.is_file():
            raise ValueError("manuscript variables require a regular file")


def _stale_docs_members(
    project_root: Path,
    destination: Path,
    current: dict[str, bytes],
) -> list[tuple[Path, str]]:
    previous: dict[str, str] = {}
    manifest_path = destination / _HYDRATION_MANIFEST
    stale: list[tuple[Path, str]] = []
    if not destination.exists():
        return stale
    observed = sorted(destination.iterdir())
    if len(observed) > 1024:
        raise ValueError("hydration destination exceeds its file-count budget")
    if any(path.is_symlink() for path in observed):
        raise ValueError("hydration refuses linked destination entries")
    if manifest_path.exists():
        manifest = json.loads(read_bytes_confined(project_root, manifest_path, max_bytes=_HYDRATION_MANIFEST_BYTES))
        if (
            not isinstance(manifest, dict)
            or set(manifest) != {"schema_version", "files"}
            or manifest["schema_version"] != _HYDRATION_SCHEMA
            or not isinstance(manifest["files"], dict)
        ):
            raise ValueError("hydration ownership manifest is invalid")
        for name, digest in manifest["files"].items():
            if (
                not isinstance(name, str)
                or Path(name).name != name
                or not _hydration_member(name)
                or not isinstance(digest, str)
                or re.fullmatch(r"[0-9a-f]{64}", digest) is None
            ):
                raise ValueError("hydration ownership manifest contains an invalid file binding")
            previous[name] = digest
    for path in observed:
        if path.name in current or path.name == _HYDRATION_MANIFEST:
            if not path.is_file():
                raise ValueError("hydration target must be a regular file")
            continue
        if path.is_file() and path.suffix.lower() == ".md" and path.stem[:1].isdigit():
            if path.name not in previous:
                raise ValueError(
                    f"unowned rendered manuscript section {path.name!r}; move it outside "
                    "output/manuscript or restore its matching source section before retrying hydration"
                )
            content = read_bytes_confined(project_root, path, max_bytes=_HYDRATION_FILE_BYTES)
            if hashlib.sha256(content).hexdigest() != previous[path.name]:
                raise ValueError("stale generated manuscript was edited; refusing removal")
            stale.append((path, previous[path.name]))
    return stale


def _hydrate_docs_manuscript(
    project_root: Path,
    render: Callable[[str, str], str],
    *,
    dry_run: bool,
    variables: dict[str, str],
) -> tuple[int, int]:
    """Hydrate ``docs/manuscript`` into ``output/manuscript`` with the shared budgets."""
    _validate_docs_hydration_paths(project_root, retain_variables=True)
    if any(not isinstance(key, str) or not isinstance(value, str) for key, value in variables.items()):
        raise ValueError("manuscript variables require exact string keys and values")
    variable_bytes = (json.dumps(variables, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n").encode(
        "utf-8"
    )
    if len(variable_bytes) > _HYDRATION_FILE_BYTES:
        raise ValueError("manuscript variables exceed the native reader's 8 MiB limit")

    source = project_root / "docs" / "manuscript"
    destination = project_root / "output" / "manuscript"
    originals: dict[str, bytes] = {}
    total = 0
    for path in sorted(source.iterdir()):
        if path.is_symlink():
            raise ValueError("hydration refuses linked manuscript source entries")
        if not path.is_file() or path.name in _EXCLUDED_DOC_FILENAMES or not _hydration_member(path.name):
            continue
        content = read_bytes_confined(project_root, path, max_bytes=_HYDRATION_FILE_BYTES)
        total += len(content)
        if total > _HYDRATION_TOTAL_BYTES:
            raise ValueError("hydration exceeds its aggregate byte budget")
        originals[path.name] = content

    prepared: dict[str, bytes] = {}
    changed = injected = 0
    for name, content in originals.items():
        if name.endswith(".md"):
            text = content.decode("utf-8")
            result = render(name, text)
            if not isinstance(result, str):
                raise ValueError("manuscript renderer must return text")
            result = sanitize_machine_local_text(result)
            changed += result != text
            injected += len(_TOKEN_RE.findall(text)) - len(_TOKEN_RE.findall(result))
            content = result.encode("utf-8")
        elif Path(name).suffix.lower() in PUBLICATION_TEXT_SUFFIXES:
            text = content.decode("utf-8")
            result = sanitize_machine_local_text(text)
            if result != text:
                content = result.encode("utf-8")
                changed += 1
        prepared[name] = content

    stale = _stale_docs_members(project_root, destination, prepared)
    manifest = {
        "schema_version": _HYDRATION_SCHEMA,
        "files": {name: hashlib.sha256(content).hexdigest() for name, content in sorted(prepared.items())},
    }
    manifest_bytes = (json.dumps(manifest, sort_keys=True) + "\n").encode()
    if dry_run:
        return changed, injected

    for name, content in prepared.items():
        atomic_write_bytes_confined(project_root, destination / name, content)
    for path, _digest in stale:
        unlink_confined(project_root, path)
    atomic_write_bytes_confined(project_root, destination / _HYDRATION_MANIFEST, manifest_bytes)
    atomic_write_bytes_confined(
        project_root, project_root / "output/data/manuscript_variables.json", variable_bytes
    )
    return changed, injected


def main() -> int:
    """Compute variables and render manuscript Markdown files."""
    parser = argparse.ArgumentParser(description="Inject pipeline variables into manuscript templates")
    parser.add_argument("--project", default=PROJECT_ROOT.name)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    validate_project_selection(PROJECT_ROOT, args.project)

    top_level_manuscript = PROJECT_ROOT / "manuscript"
    docs_manuscript = PROJECT_ROOT / "docs" / "manuscript"
    using_docs_layout = not top_level_manuscript.is_dir() and docs_manuscript.is_dir()
    manuscript_dir = docs_manuscript if using_docs_layout else top_level_manuscript
    output_dir = PROJECT_ROOT / "output"
    if not manuscript_dir.is_dir():
        logger.error("Manuscript directory not found: %s", manuscript_dir)
        return 1
    if not output_dir.is_dir():
        logger.error("Output directory not found: %s", output_dir)
        return 1

    if not using_docs_layout:
        validate_hydration_paths(PROJECT_ROOT, retain_variables=True)

    with log_operation("Manuscript variable injection"):
        variables = compute_variables(output_dir)

        def render(filename: str, content: str) -> str:
            return inject_variables(content, variables, filename=filename)

        if using_docs_layout:
            files_changed, total_injected = _hydrate_docs_manuscript(
                PROJECT_ROOT, render, dry_run=args.dry_run, variables=variables
            )
        else:
            files_changed, total_injected = hydrate_manuscript_tree(
                PROJECT_ROOT, render, dry_run=args.dry_run, variables=variables
            )

        logger.info(
            "Variable injection complete: %d variables across %d files",
            total_injected,
            files_changed,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
