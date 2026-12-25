"""PostToolUse (Write|Edit): formatuje i lintuje zmieniony plik .py ruffem z .venv.

Najpierw `ruff check --fix` i `ruff format`, potem ponowne `ruff check`.
Gdy zostają błędy, kod wyjścia 2 przekazuje je Claude do poprawienia.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from _common import PROJECT_DIR, read_input, tool, venv_for


def main() -> int:
    raw = read_input().get("tool_input", {}).get("file_path")
    if not raw:
        return 0
    path = Path(str(raw))
    if path.suffix != ".py" or not path.is_file():
        return 0

    venv = venv_for(path)
    ruff = tool(venv, "ruff")
    if ruff is None:
        print(
            f"ruff nie jest zainstalowany w {venv}; pomijam. "
            "Zainstaluj: pip install -r scripts/serp-api/requirements-dev.txt",
            file=sys.stderr,
        )
        return 0

    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(ruff), *args, str(path)],
            cwd=PROJECT_DIR,
            capture_output=True,
            text=True,
            check=False,
        )

    run("check", "--fix", "--quiet")
    run("format", "--quiet")
    result = run("check", "--output-format", "concise")
    if result.returncode != 0:
        print(f"ruff: błędy w {path}:\n{result.stdout}{result.stderr}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
