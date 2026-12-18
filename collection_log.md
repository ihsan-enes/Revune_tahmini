# TMDB toplama günlüğü

Durum: Hazırlık tamamlandı; yerel kimlik dosyası 0 bayt olduğundan API testi ve tam çekim henüz yapılmadı. Veri satırı/sütunu ve ölçülen istek hızı hakkında gerçek sonuç yoktur. Çıktı şeması 23 sütundur. Başarılı tam çekim raporu bu dosyaya otomatik eklenir.

Hazırlık kontrolü (2026-12-18 UTC): Beş çevrimdışı test başarılı. Gerçek test komutu boş kimlik dosyası nedeniyle veri çekmeden sonlandı. `rg` ile kimlik dosyası ve derleme önbelleği hariç proje metinlerinde 32 haneli hex anahtar ve JWT jeton örüntüleri tarandı; eşleşme bulunmadı. Kimlik dosyası boş olduğundan gerçek gizli değerle birebir karşılaştırma henüz mümkün değildir. Dosya `.gitignore` kapsamındadır; teslimata ayrıca eklenmemelidir.

- GET /3/discover/movie: her yıl ayrı, 2000–2025 dahil; sort_by=revenue.desc, include_adult=false, with_runtime.gte=60, language=en-US, primary_release_date.gte=YYYY-01-01, primary_release_date.lte=YYYY-12-31.
- GET /3/movie/{id}: append_to_response=credits, language=en-US.
- Sayfa başına bütün detayların revenue değeri tam olarak 0 ise bu sayfa dahil edilip yıl bitirilir. En fazla 500 sayfa/yıl. 404 kaydedilir ve atlanır; diğer kalıcı hatalar yıl tamamlanmadan çalışmayı durdurur.
- Tek requests.Session, tek iş parçacığı, en fazla 15 istek/sn, 15 saniye timeout. En fazla 6 deneme; Retry-After veya 1, 2, 4, 8, 16 saniye bekleme.
- Yıl CSV ve tamamlanma metaverisi birlikte resume işareti olur. Son birleştirmede id bazında ilk kayıt tutulur.
- Test: 2019, en fazla 3 sayfa; test dosyaları tam çekimden ayrıdır.
- Kimlik dosyası teslimata dahil edilmez. Anahtar/jeton içerikleri hiçbir günlüğe yazılmaz.

This product uses the TMDB API but is not endorsed or certified by TMDB.

[TMDB](https://www.themoviedb.org/)

Doğrulanan kaynaklar: [kimlik doğrulama](https://developer.themoviedb.org/docs/authentication-application), [hız sınırı](https://developer.themoviedb.org/docs/rate-limiting), [500 sayfa sınırı ve hata kodları](https://developer.themoviedb.org/docs/errors).

## Canlı çekim başlangıcı — 2026-12-18 UTC

Kimlik dosyası dolduruldu. Ağ erişimiyle 2019 testi başarılı: 60 satır, 23 sütun, 0 mükerrer ID; budget ve revenue birlikte pozitif 57 satır. 63 istek, 10,16 saniye, ortalama 6,19 istek/sn. Koleksiyon alanlarının boş oranı %41,67; diğer sütunlarda test örnekleminde boş yok. 2000–2025 tam çekimi otomatik başlatıldı; henüz tamamlanmadı. Üst sınır 273.000 temel istek ve ölçülen hızda 12,24 saat; sıfır sayfasında durma gerçek sayıyı azaltacaktır.

Güvenlik kontrolü: kimlik dosyasındaki iki gizli değer, kimlik dosyası ve derleme önbelleği hariç diğer proje dosyalarında birebir arandı; eşleşme yok. İlk kısıtlı ağ denemesi bağlantı hatasıyla sonuçlandı; ağ erişimiyle test başarılı oldu.


Çekim tamamlandı (UTC): 2026-12-18T08:19:37.137092+00:00

```json
{
  "rows": 17080,
  "columns": 23,
  "rows_by_release_year": {
    "2000": 340,
    "2001": 380,
    "2002": 420,
    "2003": 440,
    "2004": 480,
    "2005": 520,
    "2006": 600,
    "2007": 640,
    "2008": 620,
    "2009": 660,
    "2010": 680,
    "2011": 719,
    "2012": 760,
    "2013": 720,
    "2014": 780,
    "2015": 740,
    "2016": 820,
    "2017": 860,
    "2018": 780,
    "2019": 760,
    "2020": 500,
    "2021": 580,
    "2022": 720,
    "2023": 819,
    "2024": 920,
    "2025": 820
  },
  "budget_and_revenue_positive": 9076,
  "missing_fraction": {
    "id": 0.0,
    "original_title": 0.0,
    "revenue": 0.0,
    "budget": 0.0,
    "runtime": 0.0,
    "genres": 0.0239,
    "original_language": 0.0,
    "release_date": 0.0001,
    "collection_id": 0.8136,
    "collection_name": 0.8136,
    "production_companies": 0.0812,
    "production_company_count": 0.0,
    "production_countries": 0.0532,
    "production_country_count": 0.0,
    "spoken_languages": 0.0365,
    "spoken_language_count": 0.0,
    "cast_count": 0.0,
    "crew_count": 0.0,
    "adult": 0.0,
    "status": 0.0,
    "vote_average": 0.0,
    "vote_count": 0.0,
    "popularity": 0.0
  },
  "duplicate_ids": 0,
  "release_date_min": "2000-01-01",
  "release_date_max": "2025-12-31",
  "collection_years": [
    {
      "year": 2000,
      "rows": 340,
      "pages": 17,
      "total_pages": 239,
      "stop_reason": "all_zero_revenue",
      "seconds": 55.2,
      "date": "2026-12-18T07:33:08.815015+00:00"
    },
    {
      "year": 2001,
      "rows": 380,
      "pages": 19,
      "total_pages": 255,
      "stop_reason": "all_zero_revenue",
      "seconds": 61.88,
      "date": "2026-12-18T07:34:10.690657+00:00"
    },
    {
      "year": 2002,
      "rows": 420,
      "pages": 21,
      "total_pages": 276,
      "stop_reason": "all_zero_revenue",
      "seconds": 69.56,
      "date": "2026-12-18T07:35:20.253964+00:00"
    },
    {
      "year": 2003,
      "rows": 440,
      "pages": 22,
      "total_pages": 307,
      "stop_reason": "all_zero_revenue",
      "seconds": 72.62,
      "date": "2026-12-18T07:36:32.885471+00:00"
    },
    {
      "year": 2004,
      "rows": 480,
      "pages": 24,
      "total_pages": 331,
      "stop_reason": "all_zero_revenue",
      "seconds": 79.09,
      "date": "2026-12-18T07:37:51.994995+00:00"
    },
    {
      "year": 2005,
      "rows": 520,
      "pages": 26,
      "total_pages": 365,
      "stop_reason": "all_zero_revenue",
      "seconds": 86.11,
      "date": "2026-12-18T07:39:18.105224+00:00"
    },
    {
      "year": 2006,
      "rows": 600,
      "pages": 30,
      "total_pages": 403,
      "stop_reason": "all_zero_revenue",
      "seconds": 100.02,
      "date": "2026-12-18T07:40:58.133315+00:00"
    },
    {
      "year": 2007,
      "rows": 640,
      "pages": 32,
      "total_pages": 424,
      "stop_reason": "all_zero_revenue",
      "seconds": 105.45,
      "date": "2026-12-18T07:42:43.590566+00:00"
    },
    {
      "year": 2008,
      "rows": 620,
      "pages": 31,
      "total_pages": 448,
      "stop_reason": "all_zero_revenue",
      "seconds": 103.06,
      "date": "2026-12-18T07:44:26.663956+00:00"
    },
    {
      "year": 2009,
      "rows": 660,
      "pages": 33,
      "total_pages": 469,
      "stop_reason": "all_zero_revenue",
      "seconds": 108.28,
      "date": "2026-12-18T07:46:14.962033+00:00"
    },
    {
      "year": 2010,
      "rows": 680,
      "pages": 34,
      "total_pages": 457,
      "stop_reason": "all_zero_revenue",
      "seconds": 112.72,
      "date": "2026-12-18T07:48:07.685126+00:00"
    },
    {
      "year": 2011,
      "rows": 720,
      "pages": 36,
      "total_pages": 496,
      "stop_reason": "all_zero_revenue",
      "seconds": 118.48,
      "date": "2026-12-18T07:50:06.177483+00:00"
    },
    {
      "year": 2012,
      "rows": 760,
      "pages": 38,
      "total_pages": 532,
      "stop_reason": "all_zero_revenue",
      "seconds": 125.12,
      "date": "2026-12-18T07:52:11.310876+00:00"
    },
    {
      "year": 2013,
      "rows": 720,
      "pages": 36,
      "total_pages": 577,
      "stop_reason": "all_zero_revenue",
      "seconds": 119.77,
      "date": "2026-12-18T07:54:11.088749+00:00"
    },
    {
      "year": 2014,
      "rows": 780,
      "pages": 39,
      "total_pages": 604,
      "stop_reason": "all_zero_revenue",
      "seconds": 128.17,
      "date": "2026-12-18T07:56:19.262426+00:00"
    },
    {
      "year": 2015,
      "rows": 740,
      "pages": 37,
      "total_pages": 627,
      "stop_reason": "all_zero_revenue",
      "seconds": 120.55,
      "date": "2026-12-18T07:58:19.821680+00:00"
    },
    {
      "year": 2016,
      "rows": 820,
      "pages": 41,
      "total_pages": 660,
      "stop_reason": "all_zero_revenue",
      "seconds": 136.89,
      "date": "2026-12-18T08:00:36.717638+00:00"
    },
    {
      "year": 2017,
      "rows": 860,
      "pages": 43,
      "total_pages": 724,
      "stop_reason": "all_zero_revenue",
      "seconds": 146.84,
      "date": "2026-12-18T08:03:03.580453+00:00"
    },
    {
      "year": 2018,
      "rows": 780,
      "pages": 39,
      "total_pages": 758,
      "stop_reason": "all_zero_revenue",
      "seconds": 132.0,
      "date": "2026-12-18T08:05:15.596459+00:00"
    },
    {
      "year": 2019,
      "rows": 760,
      "pages": 38,
      "total_pages": 784,
      "stop_reason": "all_zero_revenue",
      "seconds": 124.31,
      "date": "2026-12-18T08:07:19.928464+00:00"
    },
    {
      "year": 2020,
      "rows": 500,
      "pages": 25,
      "total_pages": 649,
      "stop_reason": "all_zero_revenue",
      "seconds": 85.75,
      "date": "2026-12-18T08:08:45.697748+00:00"
    },
    {
      "year": 2021,
      "rows": 580,
      "pages": 29,
      "total_pages": 727,
      "stop_reason": "all_zero_revenue",
      "seconds": 99.16,
      "date": "2026-12-18T08:10:24.859113+00:00"
    },
    {
      "year": 2022,
      "rows": 720,
      "pages": 36,
      "total_pages": 796,
      "stop_reason": "all_zero_revenue",
      "seconds": 120.25,
      "date": "2026-12-18T08:12:25.108582+00:00"
    },
    {
      "year": 2023,
      "rows": 820,
      "pages": 41,
      "total_pages": 851,
      "stop_reason": "all_zero_revenue",
      "seconds": 138.64,
      "date": "2026-12-18T08:14:43.758290+00:00"
    },
    {
      "year": 2024,
      "rows": 920,
      "pages": 46,
      "total_pages": 871,
      "stop_reason": "all_zero_revenue",
      "seconds": 154.02,
      "date": "2026-12-18T08:17:17.776940+00:00"
    },
    {
      "year": 2025,
      "rows": 820,
      "pages": 41,
      "total_pages": 862,
      "stop_reason": "all_zero_revenue",
      "seconds": 138.98,
      "date": "2026-12-18T08:19:36.790321+00:00"
    }
  ],
  "errors_this_run": {},
  "duplicates_removed": 0,
  "average_requests_per_second": 6.306575911592374
}
```
