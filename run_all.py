"""Tek komutla tum hatti calistirir:  py run_all.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from ic_harita.cli import main  # noqa: E402


if __name__ == "__main__":
    main(["run-all", *sys.argv[1:]])