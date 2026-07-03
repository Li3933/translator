#!/usr/bin/env python3
"""Ensure Playwright + Chromium are installed for HTML->PDF rendering.

Safe to run repeatedly; it only does work the first time. Used by the
translate-cn-en skill before html_to_pdf.py.
"""
import importlib.util
import subprocess
import sys


def have_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def main() -> int:
    # 1. Install the playwright python package if missing.
    if not have_module("playwright"):
        print("Installing playwright (pip)...", flush=True)
        rc = subprocess.call(
            [sys.executable, "-m", "pip", "install", "--quiet", "playwright"]
        )
        if rc != 0:
            print("ERROR: failed to pip install playwright.", file=sys.stderr)
            return rc

    # 2. Install the Chromium browser binary (no-op if already present).
    print("Ensuring Chromium browser is installed...", flush=True)
    rc = subprocess.call(
        [sys.executable, "-m", "playwright", "install", "chromium"]
    )
    if rc != 0:
        print("ERROR: failed to install Chromium.", file=sys.stderr)
        return rc

    print("PDF renderer ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
