"""Assemble lesson files in a new directory for recovery and verification."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

MATERIALS = Path(__file__).resolve().parent
STAGES = (
    "00",
    "02",
    "03",
    "04",
    "05",
    "06",
    "07",
    "09",
    "10",
    "11",
    "12-register",
    "12-session",
    "12-state",
    "13",
    "14-login",
    "14",
    "15",
    "16",
    "17",
)


def execute(folder, *args):
    subprocess.run([sys.executable, *args], cwd=folder, check=True)


def assemble(stage, target):
    target.mkdir()
    for current in STAGES:
        if current == "05":
            execute(target, "-m", "django", "startproject", "config", ".")
            execute(target, "manage.py", "startapp", "quest")
        files = MATERIALS / current
        if files.is_dir():
            shutil.copytree(
                files, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__")
            )
        if current == "09":
            (target / "data").mkdir()
        if current in ("09", "12-register"):
            execute(target, "manage.py", "makemigrations", "quest")
        if current == "13":
            shutil.copy2(MATERIALS.parent / "openapi.yaml", target / "openapi.yaml")
        if current == stage:
            return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=STAGES[STAGES.index("05") :])
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    try:
        assemble(args.stage, args.target.resolve())
    except FileExistsError:
        parser.exit(1, "Выберите новый каталог для контрольной точки.\n")
    print(f"Контрольная точка {args.stage}: {args.target}")


if __name__ == "__main__":
    main()
