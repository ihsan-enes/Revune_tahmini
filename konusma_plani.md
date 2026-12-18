# Grup 03 video konuşma planı

Hedef toplam süre **9 dakika 20 saniye**. Süreler çekim planıdır, ölçülmüş konuşma süreleri değildir. İhsan **3:00**, Deniz **3:20**, Mehmet **3:00** konuşur. Herkes kendi ilk slaydında adını söyler. Konuşma ve görüntü gerçek grup üyelerine aittir; yapay zekâ sesi veya avatar kullanılmaz. Kod satır satır anlatılmaz. Prova sırasında kısa duraklamalarla grafikte anlatılan bölge işaretlenir; gerekirse cümleler kısaltılarak aşağıdaki zaman aralıklarına uyulur.

Sayısal kaynaklar yalnızca `BIL361_Grup03_Notebook.ipynb` dosyasının kayıtlı çıktıları/kodu ve `data/notebook_results.json` dosyasıdır. Başlık ve zaman planındaki sayılar sunum düzenidir. Veri adetleri tam sayıdır. Ondalıklı metrikler genellikle üç haneye, milyon USD tutarları iki haneye, oranlar bir haneye yuvarlandı; ablation farkı dört hanedir. Çarpıklık değerleri notebook çıktısındaki iki haneli gösterimle aktarılır. p değeri yaklaşık iki anlamlı basamakla verilir. Yuvarlanmış değerleri çıkararak yeni fark hesaplamayın: sızıntı farkı yuvarlanmamış çıktılardan gelir. Süre toplamları ve 8.371 çıkarılan film, kaynak adetlerden hesaplanmıştır.

## Slayt 1 — Vizyon öncesi bilgiler gişe riskini açıklayabilir

**İhsan Enes Çelebi — 60 saniye — 00:00–01:00**

“Merhaba, ben İhsan Enes Çelebi. BIL361 Grup 03 olarak Deniz Demirtaş ve Mehmet Emin Utkucu ile film gişe hasılatını tahmin etmeye çalıştık. Sorumuza bir yapımcının gözünden baktık: Film henüz vizyona girmeden, elimizdeki bütçe ve yapım bilgileriyle küresel hasılat hakkında ne söyleyebiliriz? Burada hedefimiz izleyicilerin daha sonra verdiği oyları kullanarak geçmişi açıklamak değil, karar anında bilinebilecek bilgilerle bir risk göstergesi oluşturmak. Böyle bir gösterge yapımcıya, yatırımcıya ve dağıtımcıya bütçe planlarken yardımcı olabilir. Ancak hasılatı kârla karıştırmıyoruz. Pazarlama maliyetleri ve salon payları elimizde olmadığı için bu çalışma doğrudan yatırımın getirisini hesaplamıyor. Sunumda önce verinin nasıl oluştuğunu, ardından bulguları ve son olarak tahminin ne kadar hata yaptığını göstereceğiz.”

**Görsel yönlendirme:** Araştırma sorusunu vurgula; üye isimlerini tek tek yeniden okuma.

**Kaynak:** Notebook bölümler 1, 2, 9 ve 12.

## Slayt 2 — 17.080 ham filmden 8.709 film analiz edildi

**İhsan Enes Çelebi — 60 saniye — 01:00–02:00**

“Veri kaynağımız TMDB. İki bin ile iki bin yirmi beş yılları arasındaki filmleri yıl yıl topladık. Önce discover movie uç noktasından film kimliklerini, sonra her film için movie detay uç noktasından bütçe, hasılat ve yapım bilgilerini aldık. Credits yanıtından kişi isimlerini değil, yalnız oyuncu ve ekip sayılarını kaydettik. Ham dosyada on yedi bin seksen film ve yirmi üç sütun var. Yetişkin içerikleri dışarıda bıraktık, en az altmış dakika süre filtresi uyguladık ve sonuçları hasılata göre sıraladık. Bir yılın sayfasındaki bütün hasılatlar sıfır olduğunda o sayfayı da kaydedip durduk. Bu ayrıntı önemli: veri bütün film evreninin tarafsız bir örneği değil. Notebook yalnızca kaydedilmiş CSV’yi okuyor. Temizlikten sonra sekiz bin yedi yüz dokuz filmle devam ettik.”

**Görsel yönlendirme:** Ham ve temiz film adetleri arasında durakla. `en-US` ayarının yalnız İngilizce filmleri seçen bir filtre olmadığını, yanıt dilini belirttiğini sorulursa açıkla.

**Kaynak:** Notebook bölümler 2–4; JSON `ham_satir`, `son_satir`.

## Slayt 3 — Eksik hedef ve bütçe 8.371 filmi dışarıda bıraktı

**İhsan Enes Çelebi — 60 saniye — 02:00–03:00**

“Temizlikte sıfır bütçe ve sıfır hasılatı gerçek bir ekonomik değer olarak değil, bilinmeyen bilgi olarak ele aldık. Bin dolar altındaki değerleri de olası ölçek veya giriş hatası varsayımıyla eksik yaptık. Bütçede yedi bin dokuz yüz altmış dokuz sıfır ve iki yüz doksan dokuz düşük değer vardı. Hasılatta sekiz yüz on dokuz sıfır ve beş yüz yetmiş yedi düşük değer vardı. Önce hedefi eksik bin üç yüz doksan altı filmi, ardından kalanlar içinde bütçesi eksik altı bin dokuz yüz yetmiş beş filmi çıkardık. Toplam sekiz bin üç yüz yetmiş bir satır elendi. Tablodaki eksik değere çevirme sayılarını tekrar bu toplama eklemiyoruz. Mükerrer kimlik veya Released dışı kayıt çıkmadı. Uç süreleri raporladık, otomatik silmedik. Bu seçim küçük filmleri dışarıda bırakabilir. Şimdi bulguları Deniz anlatacak.”

**Kaynak:** Notebook bölüm 4 denetim tablosu. Toplam: 1.396 + 6.975 = 8.371.

## Slayt 4 — Log dönüşümü büyük hasılatların baskısını azaltıyor

**Deniz Demirtaş — 50 saniye — 03:00–03:50**

“Merhaba, ben Deniz Demirtaş. Keşifsel analiz ve istatistiksel çıkarımı eğitim kümesinde yaptık. Solda ham hasılat dağılımını görüyorsunuz. Çok yüksek hasılatlı az sayıda film, ölçeği büyük ölçüde belirliyor. Sağda aynı değerlerin log dönüşümü var. Hasılat çarpıklığı ham ölçekte altı iken log ölçekte eksi sıfır virgül yetmiş. Bu yüzden hedefimizi log bir artı hasılat olarak tanımladık. Dönüşüm dağılımı tamamen normal yapmıyor ve veri sorunlarını ortadan kaldırmıyor. Farklı büyüklükteki filmleri model açısından daha karşılaştırılabilir hale getiriyor. Bunun karşılığında sonuçları hem log ölçekte hem de tekrar dolara dönüştürerek değerlendirmemiz gerekiyor. Bir ölçekte iyi görünen sonucun dolar hatası yine büyük olabilir.”

**Görsel yönlendirme:** Önce soldaki uzun kuyruğu, sonra sağdaki dağılımı göster.

**Kaynak:** Notebook bölüm 5, ilk kayıtlı PNG ve altındaki bulgu.

## Slayt 5 — Bütçe ile hasılat birlikte artıyor

**Deniz Demirtaş — 50 saniye — 03:50–04:40**

“Bu grafikte her nokta bir film. Hem bütçe hem hasılat ekseni logaritmik. Bütçe büyüdükçe hasılatın da genel olarak yükseldiğini görüyoruz. Spearman korelasyonu yaklaşık sıfır virgül yedi yüz yetmiş bir. Bu güçlü bir birliktelik ama ‘bütçeyi artırırsak hasılat kesin artar’ sonucunu vermiyor. Büyük bütçeli yapımların dağıtımı ve tanıtımı da farklı olabilir; bunları burada ayrı ayrı ölçemiyoruz. Grafikte aynı bütçe düzeyindeki noktaların dikey olarak ne kadar dağıldığına dikkat edin. Benzer bütçeli filmler oldukça farklı hasılatlara ulaşabiliyor. Dolayısıyla bütçe güçlü bir başlangıç bilgisi olsa da filmin başarılı mı başarısız mı olacağını tek başına belirlemiyor. Model hatalarını yorumlarken bu dağılımı aklımızda tutmalıyız.”

**Kaynak:** Notebook bölüm 5, bütçe–hasılat grafiği ve Spearman çıktısı.

## Slayt 6 — Seri filmlerin hasılatı daha yüksek, neden kesin değil

**Deniz Demirtaş — 55 saniye — 04:40–05:35**

“Seri filmlerde medyan hasılat yaklaşık elli beş virgül yirmi beş milyon dolar, seri olmayanlarda altı virgül doksan milyon dolar. Bu karşılaştırma eğitim örneklemine ait. Ortalama log hasılat farkı yaklaşık iki virgül yüz kırk dokuz. Welch testinin yüzde doksan beş güven aralığı iki virgül sıfır sıfır beş ile iki virgül iki yüz doksan iki arasında; yani sıfırı içermiyor. p değeri de çok küçük. Etki büyüklüğü Hedges g yaklaşık sıfır virgül yedi yüz yetmiş sekiz. Normallik reddedildiği için notebook’ta Mann–Whitney testi de var. Ancak bu sonuç seriye dahil olmanın tek başına hasılatı artırdığını kanıtlamıyor. Bütçe için düzeltme yapılmadı. Aynı serinin filmleri birbirinden bağımsız olmayabilir. Güven aralığını bu sınırlılıkla birlikte okuyoruz.”

**Görsel yönlendirme:** p değerinin bütün basamaklarını okumak yerine farkın güven aralığının sıfırı içermediğini anlat.

**Kaynak:** Notebook bölüm 5 seri tablosu ve bölüm 6 test çıktıları. Welch p ≈ 2,2e-164; güven aralığı log ölçektedir, dolar aralığı değildir.

## Slayt 7 — Örneklem küçük ve yerel filmleri eksik temsil ediyor

**Deniz Demirtaş — 45 saniye — 05:35–06:20**

“Yıl grafiğinde en yüksek medyan iki bin yılında. Bunu eski filmler gerçekte daha çok kazanıyordu diye okumamalıyız. Eski büyük filmlerin hasılatı daha iyi kayıtlı olabilir; küçük filmler eksik hasılat yüzünden temizlemede dışarıda kalıyor. Bu, seçilim yanlılığına işaret ediyor. Eğitim kümesinde İngilizce filmlerin oranı yüzde altmış dört virgül üç, ABD yapımlarının oranı yüzde elli yedi virgül üç. Bu ağırlık, yerel ve bağımsız yapımlarda haksız düşük tahmin riski doğurabilir. Ayrıca enflasyon düzeltmesi yapmadık. Model bu filmleri otomatik elemek veya tek başına yatırım reddetmek için kullanılmamalı. Modelleme ve test sonuçlarını Mehmet anlatacak.”

**Kaynak:** Notebook bölümler 5 ve 9. Oranlar eğitim kümesine aittir, bütün sinema sektörüne genellenmez.

## Slayt 8 — GradientBoosting eğitim CV’sinde en iyi aile oldu

**Mehmet Emin Utkucu — 55 saniye — 06:20–07:15**

“Merhaba, ben Mehmet Emin Utkucu. Önce eğitim ve testi ayırdık. Altı bin dokuz yüz altmış yedi film eğitimde, bin yedi yüz kırk iki film testte kaldı. Eksik doldurma, ölçekleme ve kodlama Pipeline içinde her eğitim katında öğrenildi. Medyan tahmin eden baseline ile LinearRegression, Ridge, RandomForest ve GradientBoosting modellerini beş kat çapraz doğrulamada karşılaştırdık. Burada düşük log RMSE daha iyi. GradientBoosting zengin özelliklerle en iyi aile oldu. Bütçe, süre, tür, dil ve tarihe seri ve yapım bilgilerini eklemek log RMSE’yi yaklaşık sıfır virgül sıfır dokuz yirmi sekiz azalttı. Bu fark ayarlama öncesindeki aynı aileye ait. Ardından yalnız eğitimde yirmi adaylı RandomizedSearchCV kullandık. Teste model veya parametre seçtirmedik.”

**Kaynak:** Notebook bölümler 7–8; JSON eğitim/test adetleri ve ablation farkı. CV tablosu 3, ablation 4 ondalık haneye yuvarlandı.

## Slayt 9 — Oy ve popülerlik küçük kazanç sağladı, kullanılmadı

**Mehmet Emin Utkucu — 40 saniye — 07:15–07:55**

“Bir de veri sızıntısını göstermek için Ridge ile ayrı bir deney yaptık. Eğitim içindeki doğrulamada log R kare, vizyon öncesi özelliklerle yaklaşık sıfır virgül altı yüz elli sekiz, oy ve popülerlik eklenince sıfır virgül altı yüz seksen altı oldu. Artış yaklaşık sıfır virgül sıfır yirmi yedi. Bütçe zaten güçlü bir sinyal taşıdığı için bu artış küçük. Yine de oy ve popülerlik vizyon öncesi bilinemediğinden ana modele girmedi. Final modelde en önemli girdiler log bütçe, ekip sayısı ve süreydi. Bunlar nedensel etkiler değil. Ekip sayısının TMDB’de sonradan güncellenebilmesi de tarihsel bir sınırlılık.”

**Kaynak:** Notebook bölüm 7 sızıntı deneyi ve bölüm 8 permutation importance; JSON önemli üç özellik. Fark yuvarlanmamış değerlerden hesaplanmıştır.

## Slayt 10 — Test R² yaklaşık 0,67, dolar hatası ise büyük

**Mehmet Emin Utkucu — 50 saniye — 07:55–08:45**

“Final testte log R kare yaklaşık sıfır virgül altı yüz altmış yedi. Yüzde doksan beş bootstrap güven aralığı sıfır virgül altı yüz otuz dört ile sıfır virgül altı yüz doksan yedi arasında. Dolar ölçeğinde ortalama mutlak hata otuz beş virgül altmış iki milyon dolar, RMSE ise doksan altı virgül sıfır beş milyon dolar. MAE’nin güven aralığı yaklaşık otuz bir virgül altmış beş ile otuz dokuz virgül seksen yedi milyon dolar. Solda kusursuz tahmini temsil eden çizgiden uzaklaşan filmleri görüyorsunuz. Model yararlı bir ilişki öğrenmiş, ancak dolar hatası ciddi. Büyük hit veya flop sonuçlarını güvenilir biçimde önceden bildiğimizi söyleyemeyiz. Bootstrap aralığı da yeniden eğitim ve seri içi bağımlılık belirsizliğini bütünüyle kapsamıyor.”

**Kaynak:** Notebook bölüm 8 final test/1.000 tekrarlı bootstrap ve kayıtlı gerçek–tahmin PNG; JSON test metrikleri. Buradaki güven aralıkları modelin metrikleri içindir, tek bir filmin hasılat aralığı değildir.

## Slayt 11 — Tahmini yatırım kararında risk göstergesi olarak kullanın

**Mehmet Emin Utkucu — 35 saniye — 08:45–09:20**

“Sorumuza cevabımız şu: Vizyon öncesi bilgiler hasılat hakkında anlamlı bir sinyal veriyor. Bütçe en güçlü girdi, seri ve yapım bilgileri ek katkı sağlıyor, fakat dolar hatası yüksek kalıyor. Karar verici bu tahmini tek başına yatırım onayı veya reddi için değil, uzman değerlendirmesine eşlik eden bir risk göstergesi olarak kullanmalı. Gelecekte enflasyon düzeltmesi ve zamanla seri gruplarını dikkate alan doğrulama gerekli. Verinin kaynağı TMDB, analiz ve sayısal sonuçların kaynağı notebook ile sonuç JSON dosyası. TMDB bu projeyi onaylamıyor veya sertifikalandırmıyor. Dinlediğiniz için teşekkür ederiz.”

**Kaynak:** Notebook bölümler 9–11 ve JSON sonuçları. Son slayttaki İngilizce TMDB atfı ekranda tam olarak görünür.

## Çekim ve kaynak kontrolü

- İhsan 00:00–03:00, Deniz 03:00–06:20, Mehmet 06:20–09:20. Her sunucu en az 1,5 dakika konuşur.
- Grafik üstünde kısa duraklamalar süreye dahildir. İstatistiksel testte bilimsel gösterimi, modelde kod satırlarını sesli okumayın.
- Slaytlardaki grafikler notebook’un PNG çıktılarından çıkarıldı. Yalnızca renkleri tek vurgu rengine uyarlandı; eksen, veri, ölçek ve etiketler değiştirilmedi.
- Yeni model eğitilmedi veya veri analizi değiştirilmedi. Konuşma metni kaynak çıktıları yorumlar. Sayısal karşılaştırmalar gözlemseldir, nedensellik iddiası taşımaz.
- Son slayt atfı: “This product uses the TMDB API but is not endorsed or certified by TMDB.” https://www.themoviedb.org/
