"""Merge registered extractors into the final variable map."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from config_loader import _load_yaml
from manuscript.variables._logging import logger
from manuscript.variables.context import ExtractContext
from manuscript.variables.io import load_config
from manuscript.variables.registry import EXTRACTORS


def _load_project_config(project_root: Path) -> dict[str, Any]:
    """Load the canonical manuscript config for both supported project layouts."""
    for candidate in (
        project_root / "manuscript" / "config.yaml",
        project_root / "docs" / "manuscript" / "config.yaml",
    ):
        if candidate.is_file():
            return _load_yaml(candidate)
    return load_config(project_root)


def compute_variables(output_dir: Path) -> dict[str, str]:
    """Process compute variables."""
    cfg = _load_project_config(output_dir.parent)
    ctx = ExtractContext.from_output_dir(output_dir, cfg)
    variables: dict[str, str] = {}
    for extractor in EXTRACTORS:
        variables.update(extractor(ctx))
    logger.info("Computed %d template variables from pipeline output", len(variables))
    return variables
