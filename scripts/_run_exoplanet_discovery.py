#!/usr/bin/env python3
"""Run the opt-in metadata discovery or deterministic offline replay."""

import importlib
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from _bootstrap import bootstrap_project

bootstrap_project()
main = importlib.import_module("multi_phase.discovery").main

if __name__ == "__main__":
    raise SystemExit(main())
