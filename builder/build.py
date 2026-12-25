"""
Command-line runner that compiles `sessions/session_XX.py` into `dist/*.ipynb`.

Usage examples (from the project root):
    uv run python -m builder.build session_01
    uv run python -m builder.build session_01 session_02
    uv run python -m builder.build --all
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

import nbformat

from builder.theme import DIST_DIR, ROOT_DIR, SESSIONS_DIR, load_logo_src

# Ensure the project root is importable even if this script is run directly
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def compile_session(raw_name: str, out_dir: Path = DIST_DIR) -> None:
    """Import `sessions/<name>.py`, call its `build()`, and write starter + solutions."""
    # Accept "session_01", "session_01.py", or "sessions/session_01.py"
    module_name = Path(raw_name).stem

    module = importlib.import_module(f"sessions.{module_name}")
    if not hasattr(module, "build"):
        raise AttributeError(f"sessions/{module_name}.py must define a build() function.")

    sheet = module.build()
    out_dir.mkdir(parents=True, exist_ok=True)

    for mode in ("starter", "solutions"):
        nb = sheet.to_notebook(mode=mode)
        out_path = out_dir / f"{module_name}_{mode}.ipynb"
        with out_path.open("w", encoding="utf-8") as fh:
            nbformat.write(nb, fh)

        size_kb = out_path.stat().st_size / 1024
        print(f"Built {out_path.relative_to(ROOT_DIR)} ({len(nb.cells)} cells, {size_kb:.1f} KB)")


def discover_sessions() -> list[str]:
    """Return sorted module names for every `sessions/session_*.py` file."""
    return sorted(p.stem for p in SESSIONS_DIR.glob("session_*.py"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile workshop session notebooks.")
    parser.add_argument("sessions", nargs="*", help="Session name(s), e.g. session_01")
    parser.add_argument("--all", action="store_true", help="Compile all sessions/session_*.py files")
    args = parser.parse_args()

    targets = discover_sessions() if args.all else args.sessions
    if not targets:
        parser.error("Pass at least one session name (e.g. session_01) or use --all.")

    # Print which logo source will be used so you can spot misconfigurations immediately
    _, logo_status = load_logo_src()
    print(f"Logo: {logo_status}")

    for name in targets:
        compile_session(name)


if __name__ == "__main__":
    main()
