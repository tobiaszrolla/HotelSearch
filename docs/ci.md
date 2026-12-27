# CI (GitHub Actions)

Workflow są w `.github/workflows/`. Uruchamiają się przy `push` na `master` i `dev` oraz przy pull requeście do tych gałęzi. Push na krótką gałąź (`feat/...`, `fix/...`) sam nie uruchamia CI; sprawdzenie następuje po otwarciu PR.

Oba workflow mają uprawnienia tylko do odczytu (`permissions: contents: read`), działają na `ubuntu-latest` z Pythonem 3.11 (minimalna wersja z `pyproject.toml`) i instalują narzędzia z `scripts/serp-api/requirements-dev.txt`. Cache pip jest kluczowany plikami `scripts/serp-api/requirements*.txt`. Nie potrzebują sekretów ani `.env` i nie łączą się z SerpApi.

## Workflow

| Plik | Nazwa | Kroki |
|---|---|---|
| `python.yml` | Python CI | `ruff check .`, `ruff format --check .`, smoke test `google_hotels.py --help` |
| `types.yml` | Types | `mypy scripts/serp-api`, `mypy .claude/hooks` |

Konfiguracja ruff i mypy jest w `pyproject.toml` (ta sama co dla hooków Claude, zob. [claude_hooks.md](claude_hooks.md)). Smoke test sprawdza tylko, czy skrypt się importuje i parsuje argumenty: `--help` kończy działanie przed wczytaniem `.env`, więc nie wymaga klucza API.

Akcje są przypięte do konkretnych wersji: `actions/checkout@v7.0.1`, `actions/setup-python@v7.1.0`.

## Lokalne odtworzenie

```bash
scripts/serp-api/.venv/bin/pip install -r scripts/serp-api/requirements-dev.txt
```

```bash
scripts/serp-api/.venv/bin/ruff check . && scripts/serp-api/.venv/bin/ruff format --check .
```

```bash
scripts/serp-api/.venv/bin/mypy scripts/serp-api && scripts/serp-api/.venv/bin/mypy .claude/hooks
```

```bash
scripts/serp-api/.venv/bin/python scripts/serp-api/google_hotels.py --help
```

## Zasady

- Nowy katalog z kodem Pythona dopisz do kroku mypy w `types.yml` (ruff obejmuje całe repo).
- Nowa zależność narzędziowa trafia do `requirements-dev.txt` z przypiętą wersją.
- Testy nie mogą wykonywać prawdziwych zapytań do SerpApi; używają `scripts/serp-api/samples/`.
- Sekrety nie trafiają do workflow. Jeśli kiedyś będą potrzebne, tylko przez GitHub Secrets.

## Historia zmian

- 2026-12-27: dodane workflow `python.yml` (lint, format, smoke test) i `types.yml` (mypy). Dodany brakujący znak nowej linii na końcu obu plików.
