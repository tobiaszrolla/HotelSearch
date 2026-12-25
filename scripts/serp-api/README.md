# serp-api

Pobiera oferty z Google Hotels przez [SerpApi](https://serpapi.com/google-hotels-api) i zapisuje surową odpowiedź JSON do `output/` (ignorowany przez Git).

## Środowisko

```bash
cd scripts/serp-api
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
# narzędzia deweloperskie (ruff, mypy, używane przez hooki Claude):
.venv/bin/pip install -r requirements-dev.txt
```

Klucz API ustaw w `.env` w korzeniu repozytorium jako `SERP_API_KEY` (wzór w `.env.example`).

## Użycie

```bash
.venv/bin/python google_hotels.py --q "Zakopane" --check-in 2027-01-15 --check-out 2027-01-17 --adults 2
```

Najważniejsze opcje: `--children-ages 5,8`, `--currency PLN`, `--min-price`, `--max-price`, `--min-rating {3.5,4.0,4.5}`, `--hotel-class 3,4`, `--sort-by {price,rating,reviews}`, `--free-cancellation`, `--vacation-rentals`, `--next-page-token` (kolejna strona, z `serpapi_pagination.next_page_token`), `--out-dir`. Pełna lista: `--help`.

Każde wywołanie zużywa jedno wyszukiwanie z limitu konta (wyniki z cache SerpApi z ostatniej godziny są darmowe).

W kodzie: `search_hotels(HotelSearchParams(...), api_key)` zwraca odpowiedź jako `dict`.

`samples/google_hotels_sample.json` to przykładowa odpowiedź do testów bez zużywania limitu.
