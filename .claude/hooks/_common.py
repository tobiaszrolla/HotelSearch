"""Wspólne funkcje hooków Claude Code (tylko biblioteka standardowa)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path(__file__).resolve().parents[2]))
DEFAULT_VENV = PROJECT_DIR / "scripts" / "serp-api" / ".venv"


def read_input() -> dict[str, Any]:
    """Wczytuje JSON przekazany przez Claude Code na stdin."""
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def venv_for(path: Path) -> Path:
    """Najbliższy katalog .venv nad plikiem, w obrębie projektu; inaczej domyślny."""
    for parent in path.resolve().parents:
        candidate = parent / ".venv"
        if candidate.is_dir():
            return candidate
        if parent == PROJECT_DIR:
            break
    return DEFAULT_VENV


def tool(venv: Path, name: str) -> Path | None:
    """Ścieżka do narzędzia w venv albo None, gdy nie jest zainstalowane."""
    exe = venv / "bin" / name
    return exe if exe.is_file() else None
