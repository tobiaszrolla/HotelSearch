"""PreToolUse (Bash): blokuje instalację pakietów pip poza wirtualnym środowiskiem.

Dozwolone: `.venv/bin/pip install ...`, `path/.venv/bin/python -m pip install ...`
oraz polecenia po `source .venv/bin/activate`. Pozostałe `pip install` są blokowane,
żeby nie instalować niczego globalnie.
"""

from __future__ import annotations

import re
import sys

from _common import read_input

# `[ścieżka/]pip install` albo `[ścieżka/]python -m pip install`, ale tylko jako polecenie:
# na początku, po `;`, `&&`, `||`, `|`, `(` albo po `sudo`. Tekst w cudzysłowach
# (np. w sed czy echo) zwykle nie stoi w tej pozycji, więc nie jest blokowany.
PIP_INSTALL = re.compile(
    r"(?:^\s*|[;&|(]\s*|\bsudo\s+)"
    r"(?P<exe>(?:\S*/)?(?:pip3?(?:\.\d+)?|python3?(?:\.\d+)?\s+-m\s+pip))\s+install\b",
    re.MULTILINE,
)


def violation(command: str) -> str | None:
    if re.search(r"\b(?:source|\.)\s+\S*\.venv/bin/activate\b", command):
        return None
    for match in PIP_INSTALL.finditer(command):
        if ".venv/" not in match.group("exe"):
            return match.group(0)
    return None


def main() -> int:
    command = str(read_input().get("tool_input", {}).get("command", ""))
    found = violation(command)
    if found is None:
        return 0
    print(
        f"Zablokowano `{found}`: instaluj pakiety tylko do wirtualnego środowiska, "
        "np. `scripts/serp-api/.venv/bin/pip install -r scripts/serp-api/requirements.txt`. "
        "Nowy pakiet dopisz do requirements.txt z przypiętą wersją.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
