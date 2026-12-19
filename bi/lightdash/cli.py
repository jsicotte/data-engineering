#!/usr/bin/env python3
"""Task runner for the Lightdash + dbt stack — replaces the old Makefile.

Usage:
    uv run cli.py <target>      # or ./cli.py <target> (stdlib only)

Run with no target to list the available commands.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

# Run from the project root so relative paths (DBT_PROFILES_DIR, src/oltp/...)
# resolve the same way they did under `make`.
os.chdir(Path(__file__).resolve().parent)

# Equivalent of `export DBT_PROFILES_DIR := .` in the Makefile.
os.environ["DBT_PROFILES_DIR"] = "."


def run(*cmd: str) -> None:
    """Run a command, echoing it first and aborting on failure (like make)."""
    print("+", *cmd)
    subprocess.run(cmd, check=True)


def up() -> None:
    """start ClickHouse, RustFS and Lightdash"""
    run("docker", "compose", "up", "-d")


def down() -> None:
    """stop containers"""
    run("docker", "compose", "down")


def reset() -> None:
    """stop containers and delete all volumes"""
    run("docker", "compose", "down", "-v")


def ps() -> None:
    """container status"""
    run("docker", "compose", "ps", "-a")


def logs() -> None:
    """follow Lightdash logs"""
    run("docker", "compose", "logs", "-f", "lightdash")


def seed() -> None:
    """generate dbt seed CSVs and populate the OLTP database"""
    run("uv", "run", "python", "src/oltp/gen_dbt_seeds.py")
    run("uv", "run", "python", "src/oltp/seed.py")


def build() -> None:
    """dbt seed + dbt run"""
    run("uv", "run", "dbt", "seed")
    run("uv", "run", "dbt", "run")


def test() -> None:
    """dbt test"""
    run("uv", "run", "dbt", "test")


def compile_() -> None:  # `compile` is a builtin, hence the trailing underscore
    """lightdash compile (marts only)"""
    # Lightdash shells out to whichever `dbt` is first on PATH. A Homebrew dbt
    # Fusion would win and reject this project ("the 'postgres' adapter is not
    # yet supported"), so put the venv's dbt-core in front of it.
    venv_bin = Path(".venv/bin").resolve()
    os.environ["PATH"] = f"{venv_bin}{os.pathsep}{os.environ['PATH']}"

    # The Lightdash CLI ships as a bundled Node binary whose dependencies still
    # require the deprecated `punycode` module (DEP0040) and url.parse
    # (DEP0169). Nothing here can fix that upstream, and the binary ignores
    # NODE_OPTIONS, so silence the noise with the variable it does honour.
    os.environ["NODE_NO_WARNINGS"] = "1"

    # The staging views are plumbing, not explores: they carry no column
    # definitions, so Lightdash would fail them with "No dimensions available".
    # Selecting the tag keeps them out of the compile entirely.
    run("lightdash", "compile", "--select", "tag:lightdash_exposed")


def all_() -> None:  # `all` is a Python keyword, hence the trailing underscore
    """up + seed + build + test"""
    up()
    seed()
    build()
    test()
    print("Lightdash: http://localhost:8085")


# Display order matches the old Makefile's help target.
TASKS = {
    "up": up,
    "seed": seed,
    "build": build,
    "test": test,
    "compile": compile_,
    "all": all_,
    "ps": ps,
    "logs": logs,
    "down": down,
    "reset": reset,
}


def show_help() -> None:
    width = max(map(len, TASKS)) + 2
    for name, func in TASKS.items():
        print(f"{name:<{width}}- {func.__doc__}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="target", metavar="<target>")
    for name, func in TASKS.items():
        subparsers.add_parser(name, help=func.__doc__)
    subparsers.add_parser("help", help="show this list of commands")

    args = parser.parse_args(argv)
    if not args.target or args.target == "help":
        show_help()
        return 0

    try:
        TASKS[args.target]()
    except subprocess.CalledProcessError as exc:
        print(f"error: command failed with exit code {exc.returncode}", file=sys.stderr)
        return exc.returncode or 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())