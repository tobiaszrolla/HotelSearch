# Dokumentacja

Opis modułów projektu i historia ich zmian.

| Plik | Opis |
|---|---|
| [google_hotels.md](google_hotels.md) | Adapter Google Hotels (SerpApi): parametry, API w kodzie, struktura odpowiedzi, limity |
| [claude_hooks.md](claude_hooks.md) | Hooki Claude Code: blokady gałęzi i pip, ruff po edycji, mypy na koniec |
| [ci.md](ci.md) | CI w GitHub Actions: ruff, mypy i smoke test skryptu przy push/PR na `master` i `dev` |

## Konwencja

- Jeden plik na moduł lub obszar (np. adapter źródła, schemat bazy, workflow n8n).
- Każdy plik kończy się sekcją „Historia zmian” z datą i krótkim opisem.
- Nowy plik dopisz do tabeli powyżej.
- Bez sekretów i danych osobistych, tak jak w całym repozytorium.
