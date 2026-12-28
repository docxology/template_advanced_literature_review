"""Paired artifact path arguments for standalone pipeline stages."""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_scoped_paths(
    parser: argparse.ArgumentParser,
    input_flag: str,
    default_input: Path,
    default_output: Path,
) -> argparse.Namespace:
    """Use the normal fixture paths or require both paths for a separate run."""
    input_key = input_flag.removeprefix("--").replace("-", "_")
    parser.add_argument(input_flag, help=f"Input path (project default: {default_input})")
    parser.add_argument("--output-dir", help=f"Output directory (project default: {default_output})")
    args = parser.parse_args()
    source = getattr(args, input_key)
    destination = args.output_dir
    if source is None and destination and Path(destination).resolve() != default_output.resolve():
        parser.error(f"{input_flag} is required with a separate --output-dir")
    if destination is None and source and Path(source).resolve() != default_input.resolve():
        parser.error(f"--output-dir is required with a separate {input_flag}")
    setattr(args, input_key, source or str(default_input))
    args.output_dir = destination or str(default_output)
    return args
