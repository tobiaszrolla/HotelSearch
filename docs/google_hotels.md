# Google Hotels (SerpApi)

Adapter źródła ofert, etap 1. Pobiera oferty z Google Hotels przez [SerpApi](https://serpapi.com/google-hotels-api) i zapisuje surową odpowiedź JSON. Na tym etapie danych jeszcze nie normalizuje.

- Kod: `scripts/serp-api/google_hotels.py`
- Zależności: `scripts/serp-api/requirements.txt` (`serpapi`, `python-dotenv`)
- Wyniki: `scripts/serp-api/output/` (ignorowany przez Git)
- Próbka do testów: `scripts/serp-api/samples/google_hotels_sample.json`

## Uruchomienie

Instalacja i przykłady CLI są w `scripts/serp-api/README.md`. Klucz API czytany jest ze zmiennej `SERP_API_KEY` w `.env` w korzeniu repozytorium (wzór w `.env.example`).

## API w kodzie

Logika jest oddzielona od CLI, żeby dało się jej użyć jako toola dla Ollamy albo z frontu.

| Element | Opis |
|---|---|
| `HotelSearchParams` | Zamrożony dataclass z parametrami wyszukiwania. Waliduje dane w `__post_init__`, przy błędzie rzuca `ValueError`. |
| `HotelSearchParams.to_api_params()` | Zamienia parametry na słownik SerpApi (`engine="google_hotels"`, daty ISO, listy jako CSV, bez pól `None`, bez klucza API). |
| `search_hotels(params, api_key, timeout=30)` | Wykonuje jedno zapytanie i zwraca odpowiedź jako `dict`. |
| `save_raw(response, params, out_dir)` | Zapisuje JSON jako `google_hotels_<slug-q>_<check_in>_<znacznik-czasu>.json`. |
| `HotelSearchError` | Błędy HTTP, połączenia i timeoutu oraz klucz `"error"` w odpowiedzi SerpApi. |

### Parametry `HotelSearchParams`

| Pole | Domyślnie | Uwagi |
|---|---|---|
| `q` | wymagane | miejsce lub zapytanie, niepuste |
| `check_in_date`, `check_out_date` | wymagane | `date`; wyjazd musi być po przyjeździe |
| `adults` | 2 | co najmniej 1 |
| `children_ages` | `()` | wiek 1–17; `children` liczone automatycznie |
| `currency`, `gl`, `hl` | `PLN`, `pl`, `pl` | |
| `min_price`, `max_price` | `None` | min nie może być większe niż max |
| `rating` | `None` | 7 = 3.5+, 8 = 4.0+, 9 = 4.5+ (CLI: `--min-rating 3.5/4.0/4.5`) |
| `hotel_class` | `()` | gwiazdki 2–5 |
| `sort_by` | `None` | 3 cena, 8 ocena, 13 liczba opinii (CLI: `--sort-by price/rating/reviews`) |
| `free_cancellation`, `vacation_rentals` | `False` | |
| `next_page_token` | `None` | kolejna strona wyników |

CLI zwraca kod 0 przy sukcesie, 1 przy błędzie API i 2 przy błędnych parametrach lub braku klucza.

## Struktura odpowiedzi

Opis na podstawie rzeczywistej odpowiedzi z 2026-12-25 (Zakopane, `gl=pl`, `hl=pl`, `PLN`).

Klucze najwyższego poziomu:

| Klucz | Zawartość |
|---|---|
| `search_metadata` | ID wyszukiwania, linki SerpApi, czasy (usunięte z próbki) |
| `search_parameters` | parametry zapytania, które przyjęło SerpApi |
| `search_information` | `total_results` |
| `brands` | sieci hotelowe (`id`, `name`, `children`) do filtra `brands` |
| `ads` | oferty sponsorowane (w próbce 9), inna struktura niż `properties` |
| `properties` | właściwe oferty, 20 na stronę |
| `serpapi_pagination` | `current_from`, `current_to`, `next_page_token`, `next` |

### Pola `properties[]`

Nie każda oferta ma wszystkie pola. Na przykład `hotel_class` występuje tylko przy hotelach, a `description` tylko przy części ofert.

| Pole | Typ | Uwagi |
|---|---|---|
| `type` | str | `hotel` albo `vacation rental` |
| `name` | str | |
| `description` | str | opcjonalne |
| `link` | str | strona obiektu |
| `property_token` | str | stały identyfikator obiektu, dobry klucz do deduplikacji |
| `serpapi_property_details_link` | str | szczegóły obiektu (kolejne zapytanie, zużywa limit) |
| `gps_coordinates` | `{latitude, longitude}` | float |
| `check_in_time`, `check_out_time` | str | np. `15:00` |
| `rate_per_night`, `total_rate` | obiekt | `lowest`, `extracted_lowest`, `display_price`, `extracted_display_price`; wartości `extracted_*` są liczbowe w walucie zapytania |
| `prices[]` | lista | `source`, `logo`, `num_guests`, `rate_per_night` (oferty poszczególnych serwisów) |
| `overall_rating` | float | 1–5 |
| `reviews` | int | liczba opinii |
| `ratings[]` | lista | `stars`, `count` (rozkład gwiazdek) |
| `location_rating` | float | |
| `reviews_breakdown[]` | lista | `name`, `description`, `total_mentioned`, `positive`, `negative`, `neutral`, `category_token`, `serpapi_link` |
| `hotel_class` | str | tekst zlokalizowany, np. `Hotel 4-gwiazdkowy` |
| `extracted_hotel_class` | int | liczba gwiazdek |
| `amenities[]`, `excluded_amenities[]` | lista str | zlokalizowane wg `hl` |
| `essential_info[]` | lista str | np. typ lokalu i liczba gości przy apartamentach |
| `nearby_places[]` | lista | `name`, `transportations[]` (`type`, `duration`) |
| `health_and_safety` | obiekt | `groups[]` |
| `images[]` | lista | `thumbnail`, `original_image` |
| `serpapi_google_hotels_reviews_link`, `serpapi_google_hotels_photos_link` | str | linki do innych silników SerpApi |

Różnice względem dokumentacji SerpApi: odpowiedź zawiera też `display_price` i `extracted_display_price` w cenach, a także `ratings`, `reviews_breakdown` i `description`. Teksty (`hotel_class`, udogodnienia, nazwy miejsc) zależą od `hl`, więc do filtrowania lepiej używać pól liczbowych (`extracted_*`).

## Paginacja

Każda strona ma 20 wyników. Następną pobiera się, przekazując `serpapi_pagination.next_page_token` jako `next_page_token`, z tymi samymi pozostałymi parametrami. Każda strona to osobne zapytanie i zużywa limit.

## Limity i zasady

- Każde wywołanie zużywa jedno wyszukiwanie z limitu konta. Wyniki z cache SerpApi (do 1 h) są darmowe.
- Testy i rozwój prowadź na próbce z `samples/`. Prawdziwe zapytania wykonuj tylko po zapytaniu użytkownika.
- Przed commitem próbki usuń z niej `search_metadata` i sprawdź, czy nie zawiera `api_key`.

## Historia zmian

- 2026-12-25: pierwsza wersja skryptu (`HotelSearchParams`, `search_hotels`, zapis surowego JSON, CLI) i próbka odpowiedzi.
- 2026-12-25: kod sformatowany ruffem (linia 100 znaków); dodane `requirements-dev.txt` z ruff i mypy.
- 2026-12-26: poprawka w `search_hotels`: błąd połączenia i timeout obsługiwane przed `HTTPError`, bo w serpapi `HTTPConnectionError` dziedziczy po `HTTPError` (wcześniej dawało to komunikat „SerpApi HTTP -1: None”).
