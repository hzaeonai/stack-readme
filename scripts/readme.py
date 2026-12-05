#!/usr/bin/env python3
"""Run Stack README with Python 3.11 or newer."""

import sys

if sys.version_info < (3, 11):
    raise SystemExit("Stack README needs Python 3.11 or newer.")

from readme_tool.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
