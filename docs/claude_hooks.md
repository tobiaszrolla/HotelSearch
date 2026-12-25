# Hooki Claude Code

Hooki uruchamia Claude Code według `.claude/settings.json`. Skrypty są w `.claude/hooks/`. Hooki w Pythonie używają tylko biblioteki standardowej i działają na systemowym `python3`. Narzędzia (ruff, mypy) biorą z najbliższego `.venv` nad sprawdzanym plikiem, a gdy go nie ma, z `scripts/serp-api/.venv`.

## Instalacja narzędzi

```bash
scripts/serp-api/.venv/bin/pip install -r scripts/serp-api/requirements-dev.txt
```

Konfiguracja ruff i mypy jest w `pyproject.toml` w korzeniu repo (linia 100 znaków, mypy `strict`, `serpapi` bez typów). Bez zainstalowanych narzędzi hooki ruff i mypy tylko ostrzegają i niczego nie blokują.

## Hooki

| Zdarzenie | Skrypt | Działanie |
|---|---|---|
| PreToolUse `Bash` | `guard-master.sh`, `guard-dev.sh` | blokują `git commit`/`git push` na `master` i `dev` |
| PreToolUse `Bash` | `enforce-venv.py` | blokuje `pip install` i `python -m pip install` poza `.venv` (dozwolone `…/.venv/bin/pip`, `…/.venv/bin/python -m pip` i polecenia po `source …/.venv/bin/activate`); sprawdza tylko pip w pozycji polecenia, więc tekst w `echo` czy `sed` nie jest blokowany |
| PostToolUse `Write\|Edit` | `ruff-after-edit.py` | dla plików `.py`: `ruff check --fix`, `ruff format`, ponowne `ruff check`; pozostałe błędy (kod 2) wracają do Claude |
| Stop | `check-types.py` | mypy na plikach `.py` zmienionych względem `HEAD` (w tym nieśledzonych); przy błędach zwraca `decision: block` z listą błędów; nie blokuje drugi raz z rzędu (`stop_hook_active`) |

Wspólne funkcje (wczytanie wejścia, wyszukanie `.venv`) są w `_common.py`.

## Ręczny test

```bash
echo '{"tool_input":{"command":"pip install requests"}}' | python3 .claude/hooks/enforce-venv.py; echo $?
```

Oczekiwany kod wyjścia to 2 i komunikat o blokadzie.

## Historia zmian

- 2026-12-25: wypełnione puste hooki Pythona. `enforce-uv.py` zastąpiony przez `enforce-venv.py`, bo projekt używa `venv` + `pip`, a nie `uv`. Hooki uruchamiane przez `python3` zamiast `uv run`. Dodane `pyproject.toml` i `requirements-dev.txt`.
