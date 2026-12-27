# HotelSearch

Samodzielnie hostowany asystent noclegowy: cyklicznie pobiera oferty z API Google Hotels (przez SerpApi), filtruje je po cenie i dojeździe, ocenia lokalnym modelem w Ollamie i wysyła podsumowanie z linkami e-mailem. Całość orkiestruje n8n.

Repozytorium jest **publiczne** (projekt do portfolio).

## Stan projektu

Etap 1 gotowy: `scripts/serp-api/google_hotels.py` pobiera oferty i zapisuje surowy JSON do `scripts/serp-api/output/` (ignorowany). Przykładowa odpowiedź do testów: `scripts/serp-api/samples/google_hotels_sample.json`. Klucz w `.env` jako `SERP_API_KEY`. Opis: `docs/google_hotels.md`. Pozostałe części repo to szkielet (`docker-compose.yaml` pusty, katalogi z `.gitkeep`). Nie zakładaj, że coś istnieje, dopóki tego nie sprawdzisz.

Kolejność prac (nie wyprzedzaj etapów bez prośby):

1. Skrypt pobierający oferty z SerpApi (`scripts/serp-api/`)
2. `docker-compose.yaml`: Postgres z pgvector, Ollama, n8n
3. Schemat bazy, dopasowany do rzeczywistej struktury odpowiedzi SerpApi
4. Workflow n8n: pobranie, normalizacja, zapis, mail (bez AI)
5. Dojazd i filtry twarde
6. Ocena i podsumowania z Ollamy

Po ukończeniu etapu zaktualizuj tę sekcję.

## Struktura

- `docker-compose.yaml` – wszystkie usługi
- `docs/` – dokumentacja modułów i historia zmian (indeks w `docs/README.md`)
- `db/init/` – SQL uruchamiany przez Postgresa tylko przy pustej bazie
- `n8n/workflow/` – workflow wyeksportowane z n8n (JSON)
- `scripts/serp-api/` – skrypty Pythona pobierające oferty
- `.github/workflows/` – CI w GitHub Actions: `python.yml` (ruff, smoke test) i `types.yml` (mypy); opis w `docs/ci.md`

## Dokumentacja

- Przed pracą nad modułem przeczytaj `docs/README.md` i plik danego modułu. Opis struktury danych i decyzji jest tam, a nie w kodzie.
- Po zmianie zachowania, parametrów lub formatu danych zaktualizuj odpowiedni plik w `docs/` i dopisz wpis do jego sekcji „Historia zmian”.
- Nowy moduł to nowy plik w `docs/` i wiersz w tabeli w `docs/README.md`.
- W `docs/` obowiązują te same zasady bezpieczeństwa: bez sekretów i danych osobistych.

## Granice pracy

- Pracuj tylko na plikach w tym repozytorium. Nie łącz się z serwerem ani maszyną wirtualną (SSH, zdalny Docker) i nie wdrażaj zmian. Jeśli coś trzeba uruchomić na serwerze, podaj polecenia do ręcznego wykonania.
- Nie wykonuj prawdziwych zapytań do SerpApi bez pytania, bo zużywają limit konta. Do testów używaj zapisanych, przykładowych odpowiedzi.

## Bezpieczeństwo

- Żadnych sekretów w plikach śledzonych przez Git: kluczy API, haseł, danych SMTP, `N8N_ENCRYPTION_KEY`. Wartości trafiają do `.env` (ignorowany).
- Nie odczytuj ani nie wypisuj zawartości `.env`. Każdą nową zmienną dopisz do `.env.example` z wartością przykładową.
- Żadnych danych osobistych: prywatnych e-maili, adresu domowego, współrzędnych punktu dojazdu. W przykładach i testach używaj danych zmyślonych.
- Eksporty z n8n przed commitem sprawdź pod kątem e-maili, nazw kont, współrzędnych i ścieżek webhooków.

## Zasady projektowe

- Cenę, dystans i czas dojazdu liczy i filtruje kod lub SQL. Model AI tylko streszcza i ocenia dopasowanie do preferencji opisowych.
- Parametry wyszukiwania (miejsce, daty, budżet, maksymalny dojazd) są konfiguracją, nie stałymi w kodzie.
- Źródło ofert to wymienny adapter: jeden moduł na źródło, wspólny format wyjściowy.
- Mail zawiera tylko nowe oferty i spadki cen.

## Docker i Ollama

- Wersje obrazów przypinaj do konkretnych tagów przez zmienne w `.env`, nigdy `latest`.
- GPU to GTX 1070 Ti (8 GB VRAM). Dobieraj modele 7-9B w kwantyzacji Q4, `num_ctx` 4096, jeden załadowany model naraz.
- W sieci Dockera Ollama ma adres `http://ollama:11434`, a Postgres `postgres:5432`.
- Zmiany schematu na istniejącej bazie zapisuj jako osobne migracje, bo `db/init/` nie wykona się ponownie.

## Weryfikacja

- Po zmianie `docker-compose.yaml`: `docker compose --env-file .env.example config --quiet`
- Po zmianie workflow: `jq empty n8n/workflow/*.json`
- Po zmianie kodu Pythona: te same kroki co w CI (`ruff check .`, `ruff format --check .`, `mypy scripts/serp-api`, `mypy .claude/hooks`) z `scripts/serp-api/.venv`; szczegóły w `docs/ci.md`. Nowy katalog z Pythonem dopisz do kroku mypy w `.github/workflows/types.yml`.

## Git

- Główna gałąź to `master`. Pracuj na krótkich gałęziach (`feat/...`, `fix/...`, `docs/...`).
- Commity w stylu Conventional Commits: `feat:`, `fix:`, `docs:`, `chore:`, `infra:`.
- Nie commituj i nie wypychaj zmian bez prośby.
