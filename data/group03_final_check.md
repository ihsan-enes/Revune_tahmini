# Grup 03 son kontrol

Değişen hücreler (1 tabanlı): 3 (toplama referansı), 5 (CSV yolu), 10 (yıl bulgusu), 16 (sızıntı yorumu), 28 (katkı tablosu), 29 (yapay zekâ beyanı).

Analiz kodu AST karşılaştırması: dosya yolu ve iki çıktı cümlesi dışında aynı. Modeller, özellikler, parametreler ve random_state korunmuştur.

| Ölçek | Metrik | Eski | Yeni |
|---|---|---:|---:|
| Log | MAE | 1.19162969285 | 1.19162969285 |
| Log | RMSE | 1.65978483617 | 1.65978483617 |
| Log | R² | 0.667349682549 | 0.667349682549 |
| USD | MAE | 35616837.0947 | 35616837.0947 |
| USD | RMSE | 96046915.5878 | 96046915.5878 |
| USD | R² | 0.671671703685 | 0.671671703685 |

Analiz çalışma süresi: 135.25 saniye (ilk analiz hücresinden sonuç hücresine; dışa aktarım hariç).

11 kod hücresi sıralı çalıştı; hücre hatası yok.

rg (grep) ile gerçek gizli değerler sabit metin olarak stdin üzerinden arandı; notebook ve HTML dosyalarında eşleşme yok (çıkış kodu 1). Gizli değerler komut satırına veya rapora yazılmadı. Toplama kodu yalnızca tek markdown Python kod bloğunda; çalıştırılan hücrelerde API çağrısı yok.
