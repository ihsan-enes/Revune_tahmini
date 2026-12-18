# Çevrimdışı gişe demosu

`index.html` dosyasını çift tıklayarak açın. Web sunucusu, API anahtarı, internet veya JavaScript kütüphanesi gerekmez. Yerel JSON verisi HTML içine gömülüdür. TMDB bağlantısı yalnız kullanıcı tıklarsa açılır. Poster yoktur.

Demo, ders tesliminden bağımsız ek çalışmadır. Kök klasördeki notebook, veri ve diğer teslim dosyalarına yazmaz. Üretim öncesi/sonrası SHA-256 kontrolüyle demo dışındaki mevcut dosyaların değişmediğini doğrular.

## Tekrar üretme

Projenin kök klasöründen:

```powershell
python demo/build_demo.py > demo/build_result.txt
```

Kök `requirements.txt` dosyasındaki Python bağımlılıklarını kullanır. Model algoritması kopyalanmaz: notebook'un veri yükleme, temizleme/bölme, özellik/Pipeline ve CV/RandomizedSearchCV hücreleri çalışma zamanında bulunup yürütülür. OOF hücresinden yalnız `oof` ve `q80` atamaları, final değerlendirme hücresinden bootstrap öncesi metrik hesapları AST ile alınır. Markdown içindeki toplama referansı çalıştırılmaz. Notebook veya veri dosyası değişmişse ve sonuçlar eşleşmiyorsa üretim durur; `validation.json` farkları gösterir.

Modeli bütün veriyle yeniden eğitmez. Eğitim kümesinde CV ve arama yapılır; ayrı test kümesi doğrulama ve örnek seçimi içindir. Tam test metrikleri üstte gösterilir. Kartlar sonuca göre seçilmiş bir vitrin olduğundan genel başarı örneklemi değildir.

## Seçim ve senaryolar

- İyi tahmin: mutlak log hata `<0.3`. Önce en fazla 1 milyon USD bütçeli en küçük film; sonra İngilizce dışı en düşük hatalı film; ardından en az 100 milyon USD bütçeli, şirket listesinde büyük stüdyo bulunan film seçilir. Kalan üçünde yeni dil/tür kapsaması ve hasılat çeşitliliği önceliklidir. Tüm eşitlikler hata/kimlikle deterministik çözülür.
- Patlama: notebook'taki en büyük 10 USD hatası içinde en yüksek gerçek/tahmin oranına sahip üç test filmi.
- Flop: bütçesi en az 100 milyon USD olan test filmleri arasında en düşük gerçek/tahmin oranı. Kârlılık iddiası değildir.
- Aralık: notebook'un eğitim OOF mutlak log artıklarının %80 yüzdeliği. Log ölçekte simetrik, dolar ölçekte asimetrik ve yaklaşık bir aralıktır. Garanti veya tam conformal kapsam değildir.
- Gelecek filmlerin tarihi/türleri/süresi görevde verilen varsayımlardır; haricî bir kaynak doğrulaması yapılmamıştır. Bütçe ve sayımlar önceki filmin ham CSV satırından alınır. Önceki film bulunamazsa üretim durur.
- 100–600 milyon USD ızgara 25 milyon USD adımlıdır. Kaydırıcı 1 milyon USD hassasiyetle hareket eder; ızgara arasında log tahmin doğrusal interpolasyonla üretilir. Önceki filmin tam bütçesi ızgaraya denk gelmezse varsayılan nokta ayrıca doğrudan modelden hesaplanır. Diğer girdiler sabittir; model tarayıcıda yeniden eğitilmez.

## Dosyalar

- `index.html`: tek başına paylaşılabilir arayüz.
- `build_demo.py`, `template.html`: tekrar üretim kaynakları.
- `demo_data.json`: HTML'e gömülen hesaplanmış veri, sayılar ve varsayımlar.
- `validation.json`: test metrikleri, gerçek arama parametreleri ve kaynak özetleri.
- `build_log.txt`, `build_result.txt`: kimlik bilgisi içermeyen üretim sonuçları.
- `test_demo.py`: isteğe bağlı Playwright/Google Chrome tarayıcı kontrolü; üretim veya kullanım için gerekmez.
- `ui_test_results.json`, `screenshot_*.png`: tarayıcı kontrolleri ve görüntüleri.

This product uses the TMDB API but is not endorsed or certified by TMDB.

https://www.themoviedb.org/
