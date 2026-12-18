# TMDB ham film verisi

Python 3.12 ile hazırlanmıştır. Kurulum ve çalıştırma:

```powershell
python -m pip install -r requirements.txt
python collect_tmdb.py
```

`APİ Bilgileri.txt` içine TMDB v3 API anahtarını ve/veya API Okuma Erişim Jetonunu yerel olarak ekleyin. Etiketli metin veya ayrı satırlar kullanılabilir. Alternatif: `TMDB_API_KEY` ve `TMDB_READ_ACCESS_TOKEN` ortam değişkenleri. Kimlik dosyasını teslim paketine eklemeyin. Kimlik bilgilerini terminal komutuna veya sohbete yapıştırmayın.

Script başındaki `GROUP_NO = "03"` değiştirilebilir; alternatif olarak `--group-no 12` kullanılabilir. Varsayılan komut 2019 için en fazla üç sayfalık testi çalıştırır, sütunları ve örnekleri doğrular, ardından 2000–2025 çekimine geçer. Yalnızca test için `--mode test`, daha önce test edildiğinde doğrudan devam etmek için `--mode full` kullanılır.

Sonuç `BIL361_Grup03_Veri.csv`, ara dosyalar `data/years/`, test çıktısı `data/test/`, güvenli hata günlüğü `data/errors.jsonl`, rapor `data/validation_report.json` konumundadır. Yalnızca CSV ile tamamlanma JSON dosyası birlikte mevcut olan yıllar atlanır. Kesintiye uğrayan yıl baştan çekilir. Filtreleri veya kodu değiştirirseniz eski ara dosyaları ayrı bir konuma taşıyın. CSV ham değerleri korur; sıfırlar ve eksikler silinmez. Test verisi tam çekimin yıl dosyası olarak kullanılmaz.

Varsayımlar: tek iş parçacığı kullanılır (en fazla 15 istek/sn, gerçek hız gecikmeye bağlıdır). Eksik liste boş hücre ve boş sayı, mevcut boş liste ise boş hücre ve 0 sayı üretir. Bir sayfada 404 varsa o sayfa tümü sıfır kabul edilmez. Yıl sınırı discover primary_release_date filtresine uygulanır; detay release_date değeri değiştirilmez. Detay uç noktası title/overview/tagline gibi alanları yanıtında gönderebilir; bunlar ve kişi bilgileri bellekte yalnızca yanıt işlenirken bulunur, dosyalara kaydedilmez. Yalnızca istenen 23 alan dışa aktarılır.

Üç sayfalık test sıfır hasılatlı ilk sayfanın yerini gösteremez. Bu nedenle script ölçülen hızla ihtiyatlı bir üst sınır hesaplar: 26 × 500 × 21 = 273.000 temel istek (yeniden denemeler hariç). 15 istek/sn teorik hızda yaklaşık 5,1 saat; tek iş parçacığında gerçek süre daha uzun olabilir. Test yapılmadan ölçülmüş süre veya beklenen kesin istek sayısı verilemez.

Çevrimdışı kontroller: `python -m unittest -v`. Gerçek API erişimi bu testlerden ayrıdır.
