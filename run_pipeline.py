"""Master entry point for the mutual fund analytics pipeline."""

import subprocess
import sys
from pathlib import Path


def main():
    """Execute the existing automated pipeline and forward arguments."""

    project_root = Path(__file__).resolve().parent

    return subprocess.call(
        [
            sys.executable,
            "-m",
            "scripts.run_pipeline",
            *sys.argv[1:]
        ],
        cwd=project_root
    )


if __name__ == "__main__":
    raise SystemExit(main())
