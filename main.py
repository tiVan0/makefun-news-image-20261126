#!/usr/bin/env python3
"""Entrypoint: copy entry.png into the make.fun output dir.

Standard library only. Deterministic: the same input file is copied
byte-for-byte on every run, so two runs produce identical output.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(os.path.join(here, "entry.png"), target)
    os.chmod(target, 0o644)


if __name__ == "__main__":
    main()
