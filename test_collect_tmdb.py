"""Ağ ve gerçek kimlik bilgisi kullanmayan davranış kontrolleri."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import collect_tmdb as app


class CollectorTests(unittest.TestCase):
    def test_missing_values_zero_and_text(self):
        row = app.movie_row(dict(id=1, original_title="A|B", revenue=0,
                                 genres=[{"name": "Drama|Comedy"}],
                                 credits={"cast": [], "crew": [{"name": "PRIVATE"}]}))
        self.assertEqual(set(row), set(app.COLUMNS))
        self.assertEqual(row["original_title"], "A B")
        self.assertEqual(row["genres"], "Drama Comedy")
        self.assertEqual(row["revenue"], 0)
        self.assertIsNone(row["budget"])
        self.assertIsNone(row["production_company_count"])
        self.assertEqual(row["cast_count"], 0)
        self.assertEqual(row["crew_count"], 1)
        self.assertNotIn("PRIVATE", str(row))

    def test_zero_page_saved_and_year_stops(self):
        class Fake:
            def get(self, endpoint, params, **kwargs):
                if endpoint == "/discover/movie":
                    self.page = params["page"]
                    return {"total_pages": 10, "results": [{"id": self.page}]}
                return {"id": self.page, "revenue": 10 if self.page == 1 else 0}
        rows, meta = app.collect_year(Fake(), 2019)
        self.assertEqual([r["revenue"] for r in rows], [10, 0])
        self.assertEqual(meta["pages"], 2)
        self.assertEqual(meta["stop_reason"], "all_zero_revenue")

    def test_404_does_not_prove_zero_page(self):
        class Fake:
            def get(self, endpoint, params, **kwargs):
                if endpoint == "/discover/movie":
                    self.page = params["page"]
                    return {"total_pages": 2, "results": [{"id": 1}, {"id": 2}]}
                return None if endpoint.endswith("2") else {"id": 1, "revenue": 0}
        _, meta = app.collect_year(Fake(), 2019)
        self.assertEqual(meta["pages"], 2)
        self.assertEqual(meta["stop_reason"], "last_page")

    def test_retry_and_auth_fallback(self):
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as folder:
            client = app.Client("fake-key", "fake-token", Path(folder))
            responses = [Mock(status_code=401), Mock(status_code=429, headers={"Retry-After": "0"}), Mock(status_code=200)]
            responses[-1].json.return_value = {"id": 1}
            with patch.object(client.session, "get", side_effect=responses) as get, patch.object(app.time, "sleep"):
                self.assertEqual(client.get("/movie/1"), {"id": 1})
                self.assertEqual(get.call_count, 3)
                self.assertFalse(client.bearer)
            log = (Path(folder) / "errors.jsonl").read_text()
            self.assertNotIn("fake-key", log)
            self.assertNotIn("fake-token", log)
            client.session.close()

    def test_csv_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "year.csv"
            app.write_csv(path, [app.movie_row({"id": 7, "revenue": 0, "original_title": "Türkçe, film"})])
            rows = app.read_csv(path)
            self.assertEqual(rows[0]["original_title"], "Türkçe, film")
            self.assertEqual(rows[0]["budget"], "")
            self.assertEqual(rows[0]["revenue"], "0")


if __name__ == "__main__":
    unittest.main()
