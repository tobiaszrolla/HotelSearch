"""Adapter źródła ofert: Google Hotels przez SerpApi.

Na tym etapie pobiera oferty i zapisuje surową odpowiedź JSON do pliku.
Logika jest w funkcji `search_hotels`, żeby później dało się jej użyć
jako toola dla Ollamy albo z frontu. CLI to tylko cienka nakładka.

Klucz API: zmienna `SERP_API_KEY` w pliku `.env` w korzeniu repozytorium.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

import serpapi
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "output"
API_KEY_ENV = "SERP_API_KEY"

SORT_BY = {"price": 3, "rating": 8, "reviews": 13}
MIN_RATING = {"3.5": 7, "4.0": 8, "4.5": 9}


class HotelSearchError(RuntimeError):
    """Błąd zapytania do SerpApi lub błąd zwrócony w odpowiedzi."""


@dataclass(frozen=True)
class HotelSearchParams:
    q: str
    check_in_date: date
    check_out_date: date
    adults: int = 2
    children_ages: tuple[int, ...] = field(default_factory=tuple)
    currency: str = "PLN"
    gl: str = "pl"
    hl: str = "pl"
    min_price: int | None = None
    max_price: int | None = None
    rating: int | None = None  # 7 = 3.5+, 8 = 4.0+, 9 = 4.5+
    hotel_class: tuple[int, ...] = field(default_factory=tuple)  # 2-5
    sort_by: int | None = None  # 3 cena, 8 ocena, 13 liczba opinii
    free_cancellation: bool = False
    vacation_rentals: bool = False
    next_page_token: str | None = None

    def __post_init__(self) -> None:
        if not self.q.strip():
            raise ValueError("Zapytanie (q) nie może być puste.")
        if self.check_out_date <= self.check_in_date:
            raise ValueError("Data wyjazdu musi być późniejsza niż data przyjazdu.")
        if self.adults < 1:
            raise ValueError("Liczba dorosłych musi wynosić co najmniej 1.")
        if any(not 1 <= age <= 17 for age in self.children_ages):
            raise ValueError("Wiek dziecka musi mieścić się w przedziale 1-17.")
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price nie może być większe niż max_price.")
        if self.rating is not None and self.rating not in MIN_RATING.values():
            raise ValueError("rating musi być jedną z wartości: 7, 8, 9.")
        if self.sort_by is not None and self.sort_by not in SORT_BY.values():
            raise ValueError("sort_by musi być jedną z wartości: 3, 8, 13.")
        if any(not 2 <= c <= 5 for c in self.hotel_class):
            raise ValueError("hotel_class musi mieścić się w przedziale 2-5.")

    def to_api_params(self) -> dict[str, str | int | bool]:
        """Słownik parametrów w formacie SerpApi (bez klucza API)."""
        params: dict[str, str | int | bool] = {
            "engine": "google_hotels",
            "q": self.q,
            "check_in_date": self.check_in_date.isoformat(),
            "check_out_date": self.check_out_date.isoformat(),
            "adults": self.adults,
            "currency": self.currency,
            "gl": self.gl,
            "hl": self.hl,
        }
        if self.children_ages:
            params["children"] = len(self.children_ages)
            params["children_ages"] = ",".join(map(str, self.children_ages))
        if self.hotel_class:
            params["hotel_class"] = ",".join(map(str, self.hotel_class))
        optional: dict[str, int | str | None] = {
            "min_price": self.min_price,
            "max_price": self.max_price,
            "rating": self.rating,
            "sort_by": self.sort_by,
            "next_page_token": self.next_page_token,
        }
        params.update({k: v for k, v in optional.items() if v is not None})
        if self.free_cancellation:
            params["free_cancellation"] = True
        if self.vacation_rentals:
            params["vacation_rentals"] = True
        return params


def search_hotels(params: HotelSearchParams, api_key: str, timeout: float = 30) -> dict[str, Any]:
    """Wykonuje jedno zapytanie do Google Hotels i zwraca surową odpowiedź."""
    client = serpapi.Client(api_key=api_key, timeout=timeout)
    try:
        results = client.search(params.to_api_params())
    # HTTPConnectionError dziedziczy po HTTPError, więc musi być obsłużony wcześniej.
    except (serpapi.HTTPConnectionError, serpapi.TimeoutError) as exc:
        raise HotelSearchError(f"Brak połączenia z SerpApi: {type(exc).__name__}") from exc
    except serpapi.HTTPError as exc:
        raise HotelSearchError(f"SerpApi HTTP {exc.status_code}: {exc.error}") from exc

    response: dict[str, Any] = results.as_dict()
    if "error" in response:
        raise HotelSearchError(f"SerpApi zwróciło błąd: {response['error']}")
    return response


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "query"


def save_raw(response: dict[str, Any], params: HotelSearchParams, out_dir: Path) -> Path:
    """Zapisuje surową odpowiedź do pliku JSON i zwraca jego ścieżkę."""
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    name = f"google_hotels_{_slug(params.q)}_{params.check_in_date}_{stamp}.json"
    path = out_dir / name
    path.write_text(json.dumps(response, ensure_ascii=False, indent=2), "utf-8")
    return path


def _int_list(value: str) -> tuple[int, ...]:
    try:
        return tuple(int(v) for v in value.split(",") if v.strip())
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Oczekiwano liczb po przecinku: {value!r}") from exc


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Pobiera oferty z Google Hotels (SerpApi) i zapisuje surowy JSON."
    )
    p.add_argument("--q", required=True, help='Miejsce/zapytanie, np. "Zakopane"')
    p.add_argument("--check-in", required=True, type=date.fromisoformat, help="YYYY-MM-DD")
    p.add_argument("--check-out", required=True, type=date.fromisoformat, help="YYYY-MM-DD")
    p.add_argument("--adults", type=int, default=2)
    p.add_argument("--children-ages", type=_int_list, default=(), help="Wiek dzieci, np. 5,8")
    p.add_argument("--currency", default="PLN")
    p.add_argument("--gl", default="pl", help="Kod kraju Google")
    p.add_argument("--hl", default="pl", help="Język wyników")
    p.add_argument("--min-price", type=int)
    p.add_argument("--max-price", type=int)
    p.add_argument("--min-rating", choices=list(MIN_RATING), help="Minimalna ocena")
    p.add_argument("--hotel-class", type=_int_list, default=(), help="Gwiazdki, np. 3,4")
    p.add_argument("--sort-by", choices=list(SORT_BY))
    p.add_argument("--free-cancellation", action="store_true")
    p.add_argument("--vacation-rentals", action="store_true")
    p.add_argument("--next-page-token")
    p.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    return p


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        params = HotelSearchParams(
            q=args.q,
            check_in_date=args.check_in,
            check_out_date=args.check_out,
            adults=args.adults,
            children_ages=args.children_ages,
            currency=args.currency,
            gl=args.gl,
            hl=args.hl,
            min_price=args.min_price,
            max_price=args.max_price,
            rating=MIN_RATING[args.min_rating] if args.min_rating else None,
            hotel_class=args.hotel_class,
            sort_by=SORT_BY[args.sort_by] if args.sort_by else None,
            free_cancellation=args.free_cancellation,
            vacation_rentals=args.vacation_rentals,
            next_page_token=args.next_page_token,
        )
    except ValueError as exc:
        print(f"Błędne parametry: {exc}", file=sys.stderr)
        return 2

    load_dotenv(REPO_ROOT / ".env")
    api_key = os.environ.get(API_KEY_ENV)
    if not api_key:
        print(f"Brak zmiennej {API_KEY_ENV} w .env.", file=sys.stderr)
        return 2

    try:
        response = search_hotels(params, api_key)
    except HotelSearchError as exc:
        print(exc, file=sys.stderr)
        return 1

    path = save_raw(response, params, args.out_dir)
    count = len(response.get("properties", []))
    print(f"Zapisano {count} ofert do {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
