"""TMDB ham film verisi. Varsayılan: önce test, başarılıysa tam çekim."""
import argparse
import csv
import json
import os
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import requests

GROUP_NO = "03"
ROOT = Path(__file__).resolve().parent
CREDENTIAL_FILE = ROOT / "APİ Bilgileri.txt"
COLUMNS = "id original_title revenue budget runtime genres original_language release_date collection_id collection_name production_companies production_company_count production_countries production_country_count spoken_languages spoken_language_count cast_count crew_count adult status vote_average vote_count popularity".split()
DIRECT = "id original_title revenue budget runtime original_language release_date adult status vote_average vote_count popularity".split()


def credentials():
    # İçerik ve istisna mesajları hiçbir zaman yazdırılmaz.
    raw = CREDENTIAL_FILE.read_text(encoding="utf-8-sig") if CREDENTIAL_FILE.exists() else ""
    key = os.environ.get("TMDB_API_KEY")
    token = os.environ.get("TMDB_READ_ACCESS_TOKEN")
    if not key:
        match = re.search(r"(?<![a-zA-Z0-9])[a-fA-F0-9]{32}(?![a-zA-Z0-9])", raw)
        key = match.group() if match else None
    if not token:
        match = re.search(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", raw)
        token = match.group() if match else None
    if not (key or token):
        raise RuntimeError("Kimlik bilgisi bulunamadı. Yerel kimlik dosyasını veya TMDB ortam değişkenlerini doldurun.")
    return key, token


class Client:
    def __init__(self, key, token, folder):
        self.key, self.token = key, token
        self.bearer = bool(token)
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})
        self.last = 0
        self.started = time.monotonic()
        self.requests = 0
        self.errors = Counter()
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)

    def error(self, kind, endpoint, attempt):
        self.errors[kind] += 1
        # URL, response gövdesi, headers ve exception metni saklanmaz.
        with (self.folder / "errors.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(dict(time=datetime.now(timezone.utc).isoformat(), kind=kind, endpoint=endpoint, attempt=attempt)) + "\n")

    def get(self, endpoint, params=None, allow_404=False):
        attempt = 0
        switched = False
        while attempt < 6:
            attempt += 1
            time.sleep(max(0, 1 / 15 - (time.monotonic() - self.last)))
            self.last = time.monotonic()
            self.requests += 1
            query = dict(params or {})
            headers = {}
            if self.bearer:
                headers["Authorization"] = "Bearer " + self.token
            else:
                query["api_key"] = self.key
            response = None
            try:
                response = self.session.get("https://api.themoviedb.org/3" + endpoint, params=query, headers=headers, timeout=15)
            except requests.RequestException:
                self.error("connection", endpoint, attempt)
            else:
                code = response.status_code
                if code == 200:
                    try:
                        return response.json()
                    except ValueError:
                        self.error("invalid_json", endpoint, attempt)
                elif code in (401, 403) and not switched and self.key and self.token:
                    self.error("auth_fallback", endpoint, attempt)
                    self.bearer = not self.bearer
                    switched = True
                    continue
                elif code == 404 and allow_404:
                    self.error("404", endpoint, attempt)
                    return None
                elif code == 429 or 500 <= code < 600:
                    self.error(str(code), endpoint, attempt)
                else:
                    self.error(str(code), endpoint, attempt)
                    raise RuntimeError(f"API isteği durduruldu: {endpoint}, HTTP {code}")
            if attempt < 6:
                delay = 2 ** (attempt - 1)
                retry = response.headers.get("Retry-After") if response is not None else None
                if retry:
                    try:
                        delay = max(0, float(retry))
                    except ValueError:
                        try:
                            delay = max(0, (parsedate_to_datetime(retry) - datetime.now(timezone.utc)).total_seconds())
                        except (ValueError, TypeError, OverflowError):
                            pass
                time.sleep(delay)
        raise RuntimeError(f"Altı deneme başarısız: {endpoint}; yıl tamamlandı olarak işaretlenmedi.")


def clean_text(value):
    return value.replace("|", " ") if isinstance(value, str) else value


def movie_row(detail):
    row = {name: clean_text(detail.get(name)) for name in DIRECT}
    collection = detail.get("belongs_to_collection") or {}
    row.update(collection_id=collection.get("id"), collection_name=clean_text(collection.get("name")))
    for field, key, count in [("genres", "name", None), ("production_companies", "name", "production_company_count"), ("production_countries", "iso_3166_1", "production_country_count"), ("spoken_languages", "iso_639_1", "spoken_language_count")]:
        values = detail.get(field)
        row[field] = "|".join(clean_text(item.get(key) or "") for item in values) if values is not None else None
        if count:
            row[count] = len(values) if values is not None else None
    credits = detail.get("credits") or {}
    for field in ("cast", "crew"):
        row[field + "_count"] = len(credits[field]) if credits.get(field) is not None else None
    return row


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise RuntimeError("Ara dosya sütunları uyumsuz.")
        return list(reader)


def collect_year(client, year, cap=500):
    start = time.monotonic()
    rows, ids = [], set()
    pages = 0
    reason = "page_cap"
    total_pages = 0
    for page in range(1, min(cap, 500) + 1):
        result = client.get("/discover/movie", dict(sort_by="revenue.desc", include_adult="false", **{"with_runtime.gte": 60, "language": "en-US", "primary_release_date.gte": f"{year}-01-01", "primary_release_date.lte": f"{year}-12-31", "page": page}))
        total_pages = result.get("total_pages", 0)
        movies = result.get("results", [])
        pages += 1
        if not movies:
            reason = "empty_page"
            break
        details = []
        for movie in movies:
            detail = client.get(f"/movie/{movie['id']}", {"append_to_response": "credits", "language": "en-US"}, allow_404=True)
            if detail is not None:
                details.append(detail)
                if detail["id"] not in ids:
                    rows.append(movie_row(detail))
                    ids.add(detail["id"])
        # Eksik veya 404 kayıt, tüm sayfanın sıfır olduğunu kanıtlamaz.
        if len(details) == len(movies) and all(d.get("revenue") == 0 for d in details):
            reason = "all_zero_revenue"
            break
        if page >= total_pages:
            reason = "last_page"
            break
    meta = dict(year=year, rows=len(rows), pages=pages, total_pages=total_pages, stop_reason=reason, seconds=round(time.monotonic() - start, 2), date=datetime.now(timezone.utc).isoformat())
    print(json.dumps(meta, ensure_ascii=False))
    return rows, meta


def report(rows):
    dates = [r["release_date"] for r in rows if r.get("release_date")]
    def positive(value):
        return value not in (None, "") and float(value) > 0
    return dict(rows=len(rows), columns=len(COLUMNS), rows_by_release_year=dict(sorted(Counter(d[:4] for d in dates).items())), budget_and_revenue_positive=sum(positive(r.get("budget")) and positive(r.get("revenue")) for r in rows), missing_fraction={c: round(sum(r.get(c) in (None, "") for r in rows) / len(rows), 4) if rows else None for c in COLUMNS}, duplicate_ids=len(rows) - len({str(r["id"]) for r in rows}), release_date_min=min(dates, default=None), release_date_max=max(dates, default=None))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["all", "test", "full"], default="all")
    parser.add_argument("--group-no", default=GROUP_NO)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.group_no):
        raise RuntimeError("Grup numarası yalnızca harf, rakam, alt çizgi ve tire içerebilir.")
    client = Client(*credentials(), ROOT / "data")
    try:
        if args.mode in ("all", "test"):
            before = client.requests
            start = time.monotonic()
            rows, meta = collect_year(client, 2019, 3)
            write_csv(ROOT / "data/test/movies_2019.csv", rows)
            stats = report(rows)
            rate = (client.requests - before) / max(time.monotonic() - start, .001)
            # Üç sayfa sıfır sayfasının yerini belirleyemez; yalnızca aralık tahmini.
            upper = 26 * 500 * 21
            print(json.dumps(dict(columns=COLUMNS, sample=rows[:3], validation=stats, requests=client.requests-before, average_requests_per_second=rate, full_request_upper_bound=upper, upper_bound_hours_at_measured_rate=upper / max(rate, .001) / 3600, assumption="Üst sınır: sayfa başına 20 film; sıfır sayfasına göre gerçek sayı azalır."), ensure_ascii=False, indent=2))
            if not rows or stats["duplicate_ids"] or any(set(r) != set(COLUMNS) for r in rows):
                raise RuntimeError("Küçük test doğrulaması başarısız; tam çekim başlatılmadı.")
            if args.mode == "test":
                return
        all_rows, yearly = {}, []
        for year in range(2000, 2026):
            path = ROOT / f"data/years/movies_{year}.csv"
            marker = path.with_suffix(".json")
            if path.exists() and marker.exists():
                rows = read_csv(path)
                meta = json.loads(marker.read_text(encoding="utf-8"))
                print(f"{year}: tamamlanmış yıl atlandı ({len(rows)} film)")
            else:
                rows, meta = collect_year(client, year)
                write_csv(path, rows)
                marker.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            yearly.append(meta)
            for row in rows:
                all_rows.setdefault(str(row["id"]), row)
        rows = list(all_rows.values())
        write_csv(ROOT / f"BIL361_Grup{args.group_no}_Veri.csv", rows)
        stats = report(rows)
        stats["collection_years"] = yearly
        stats["errors_this_run"] = dict(client.errors)
        stats["duplicates_removed"] = sum(m["rows"] for m in yearly) - len(rows)
        stats["average_requests_per_second"] = client.requests / max(time.monotonic()-client.started, .001)
        (ROOT / "data/validation_report.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(stats, ensure_ascii=False, indent=2))
        with (ROOT / "collection_log.md").open("a", encoding="utf-8") as f:
            f.write(f"\n\nÇekim tamamlandı (UTC): {datetime.now(timezone.utc).isoformat()}\n\n```json\n{json.dumps(stats, ensure_ascii=False, indent=2)}\n```\n")
    finally:
        client.session.close()


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, ValueError, KeyError):
        # Ham exception kimlik bilgisi veya yanıt içerebilir; yalnızca güvenli mesaj.
        print("Çekim tamamlanamadı. Kimlik dosyasını, ağ erişimini ve data/errors.jsonl dosyasını kontrol edin. Tamamlanan yıllar korunur.", file=sys.stderr)
        sys.exit(1)
