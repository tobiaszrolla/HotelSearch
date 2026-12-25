"""Stop: sprawdza typy (mypy) w plikach .py zmienionych względem HEAD.

Gdy są błędy, zwraca decision=block, żeby Claude je poprawił przed zakończeniem.
Przy powtórnym wywołaniu (stop_hook_active) nie blokuje, żeby uniknąć pętli.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from _common import PROJECT_DIR, read_input, tool, venv_for


def changed_python_files() -> list[Path]:
    def git(*args: str) -> list[str]:
        result = subprocess.run(
            ["git", *args], cwd=PROJECT_DIR, capture_output=True, text=True, check=False
        )
        return result.stdout.splitlines() if result.returncode == 0 else []

    names = set(git("diff", "--name-only", "HEAD"))
    names |= set(git("ls-files", "--others", "--exclude-standard"))
    files = (PROJECT_DIR / n for n in names if n.endswith(".py"))
    return sorted(p for p in files if p.is_file())


def main() -> int:
    data = read_input()
    if data.get("stop_hook_active"):
        return 0

    groups: dict[Path, list[Path]] = defaultdict(list)
    for path in changed_python_files():
        groups[venv_for(path)].append(path)

    errors: list[str] = []
    for venv, files in groups.items():
        mypy = tool(venv, "mypy")
        if mypy is None:
            print(f"mypy nie jest zainstalowany w {venv}; pomijam.", file=sys.stderr)
            continue
        result = subprocess.run(
            [str(mypy), *map(str, files)],
            cwd=PROJECT_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            errors.append(result.stdout + result.stderr)

    if errors:
        reason = "mypy zgłosił błędy typów, popraw je:\n" + "\n".join(errors)
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
