# Demo sonuçları

Tutarlar en yakın tam USD’ye, çarpanlar iki ondalığa yuvarlandı.

Doğrulama: eşleşti. Log R² = 0.667349682549, USD MAE = 35616837.09473843. Model yalnız 6967 eğitim filmiyle eğitildi, 1742 film test için ayrıldı.

| Film | Kategori | Tahmin | Gerçek | %80 alt | %80 üst | Gerçek/tahmin |
|---|---|---:|---:|---:|---:|---:|
| My Film with Andrei, Or: How I Learned to Stop Worrying and Document a Sex Party. | İyi tahmin | 1.961 USD | 2.000 USD | 292 USD | 13.127 USD | 1.02 |
| Márió, a varázsló | İyi tahmin | 237.461 USD | 238.776 USD | 35.490 USD | 1.588.819 USD | 1.01 |
| Iron Man | İyi tahmin | 591.388.611 USD | 585.174.222 USD | 88.387.944 USD | 3.956.880.007 USD | 0.99 |
| മാമാങ്കം | İyi tahmin | 8.936.207 USD | 11.663.406 USD | 1.335.590 USD | 59.790.641 USD | 1.31 |
| Maléfique | İyi tahmin | 513.902 USD | 398.016 USD | 76.806 USD | 3.438.438 USD | 0.77 |
| Diskóeyjan | İyi tahmin | 28.255 USD | 25.692 USD | 4.222 USD | 189.057 USD | 0.91 |
| 你好，李焕英 | Beklenmedik patlama | 85.497.688 USD | 822.049.668 USD | 12.778.339 USD | 572.050.408 USD | 9.61 |
| Joker | Beklenmedik patlama | 134.987.028 USD | 1.078.958.629 USD | 20.174.933 USD | 903.175.113 USD | 7.99 |
| Aladdin | Beklenmedik patlama | 198.036.877 USD | 1.054.304.000 USD | 29.598.257 USD | 1.325.030.862 USD | 5.32 |
| Frankenstein | Flop | 206.372.907 USD | 480.678 USD | 30.844.146 USD | 1.380.805.815 USD | 0.00 |

## Gelecek senaryoları

Tarih/tür/süre görevde verilen varsayımlardır. Nominal USD. Gerçek hasılatla karşılaştırılmaz.

### Dune: Part Three

Önceki film: Dune: Part Two; bütçe varsayımı: 190.000.000 USD.

```json
{
  "production_company_count": 1.0,
  "production_country_count": 1.0,
  "spoken_language_count": 1.0,
  "cast_count": 98.0,
  "crew_count": 153.0,
  "runtime": 150,
  "original_language": "en",
  "is_franchise": 1,
  "is_us_production": 1,
  "release_year": 2026,
  "release_month": 12,
  "genres": "Science Fiction|Adventure|Drama"
}
```

Model senaryosu: 584.356.816 USD. Yaklaşık %80 aralık: 87.336.983 USD – 3.909.831.466 USD.

### Avengers: Doomsday

Önceki film: Avengers: Endgame; bütçe varsayımı: 356.000.000 USD.

```json
{
  "production_company_count": 1.0,
  "production_country_count": 1.0,
  "spoken_language_count": 3.0,
  "cast_count": 103.0,
  "crew_count": 603.0,
  "runtime": 150,
  "original_language": "en",
  "is_franchise": 1,
  "is_us_production": 1,
  "release_year": 2026,
  "release_month": 12,
  "genres": "Action|Adventure|Science Fiction"
}
```

Model senaryosu: 993.798.772 USD. Yaklaşık %80 aralık: 148.531.488 USD – 6.649.337.533 USD.

## Kontroller

Model metrikleri notebook ile eşleşti. Notebook/CSV SHA-256 özetleri değişmedi; üretim kodu demo dışındaki tüm mevcut proje dosyaları için aynı kontrolü yaptı. Gerçek anahtar/jetonlar rg ile demo metinlerinde arandı, eşleşme yok. Chrome file:// testlerinde filtreler, 10 detay, tahmin oyunu, bütçe kaydırıcıları ve mobil görünüm geçti; dış ağ isteği ve JavaScript hatası yok.

## Dosyalar

- `build_demo.py`
- `build_log.txt`
- `build_result.txt`
- `demo_data.json`
- `index.html`
- `README.md`
- `screenshot_dark.png`
- `screenshot_desktop.png`
- `screenshot_detail.png`
- `screenshot_mobile.png`
- `template.html`
- `test_demo.py`
- `ui_test_results.json`
- `validation.json`
