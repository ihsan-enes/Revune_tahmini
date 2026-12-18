"""Notebook çıktılarından 16:9 PDF sunum. Analiz yeniden eğitilmez."""
import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from PIL import Image
import numpy as np
import fitz

ROOT=Path(__file__).resolve().parent
D=ROOT/'data/slides'
R=json.loads((ROOT/'data/notebook_results.json').read_text(encoding='utf-8'))
for name,file in [('Arial','arial.ttf'),('ArialBold','arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/file)))
W,H=960,540
C=canvas.Canvas(str(ROOT/'BIL361_Grup03_Slaytlar.pdf'),pagesize=(W,H))
C.setTitle('TMDB Verileri ile Film Gişe Hasılatı Tahmini - BIL361 Grup 03')
C.setAuthor('İhsan Enes Çelebi, Deniz Demirtaş, Mehmet Emin Utkucu')
INK='#172B36'; GRAY='#53646E'; ACC='#167D8D'; LIGHT='#E7F2F3'
titles=[]
def text(s,x,y,size=18,bold=False,color=INK):
    assert x>=30 and y>=24 and y+size<=H-18,(s,x,y)
    assert pdfmetrics.stringWidth(s,'ArialBold' if bold else 'Arial',size)<=W-x-28,(s,'width')
    C.setFillColor(HexColor(color));C.setFont('ArialBold' if bold else 'Arial',size);C.drawString(x,y,s)
def lines(items,x,y,size=18,gap=29,color=INK):
    for s in items:text(s,x,y,size,color=color);y-=gap
def base(title,source,speaker):
    titles.append(title)
    C.setFillColor(HexColor('#FFFFFF'));C.rect(0,0,W,H,fill=1,stroke=0)
    text(title,42,477,30,True)
    text(source,42,27,10,color=GRAY)
    C.setFillColor(HexColor(ACC));C.rect(42,438,38,4,fill=1,stroke=0)
    text(f'Grup 03   {speaker}',650,27,10,color=GRAY)
    text(str(len(titles)),899,27,10,color=GRAY)
def end():C.showPage()
def image(n,x,y,w,h):
    im=Image.open(D/f'figure_{n:02}.png'); iw,ih=im.size
    # Kaynak PNG'nin veri/etiketleri korunur; yalnız renk tek vurguya uyarlanır.
    arr=np.array(im.convert('RGB'))
    lo=arr.min(axis=2).astype(float); hi=arr.max(axis=2).astype(float)
    mask=(hi-lo)>15
    strength=np.clip((255-lo)/233,0,1)
    for k,basevalue in enumerate([22,125,141]):
        arr[:,:,k]=np.where(mask,255-strength*(255-basevalue),arr[:,:,k]).astype('uint8')
    im=Image.fromarray(arr)
    scale=min(w/iw,h/ih);dw,dh=iw*scale,ih*scale
    C.drawImage(ImageReader(im),x+(w-dw)/2,y+(h-dh)/2,dw,dh,mask='auto')
def big(value,label,x,y):
    text(value,x,y,36,True,ACC);text(label,x,y-30,16)

base('Vizyon öncesi bilgiler gişe riskini açıklayabilir','Kaynak: Notebook, bölümler 1-2 ve 12','İhsan')
lines(['TMDB Verileri ile Bütçe ve Vizyon Öncesi Özellik Tabanlı', 'Film Gişe Hasılatı Tahmini'],42,388,23,36)
text('Araştırma sorusu',42,273,16,True,ACC)
text('Bütçe ve film özellikleri küresel hasılatı ne kadar öngörebilir?',42,237,23)
text('Yapımcılar, yatırımcılar ve dağıtımcılar için risk planlaması',42,201,19,color=GRAY)
lines(['İhsan Enes Çelebi    24120205007','Deniz Demirtaş    24120205060','Mehmet Emin Utkucu    24120205071'],42,134,16,25)
end()
base('17.080 ham filmden 8.709 film analiz edildi','Kaynak: Notebook, bölümler 2-4; notebook_results.json','İhsan')
big(f"{R['ham_satir']:,}".replace(',','.'),'ham film',42,363)
big(f"{R['son_satir']:,}".replace(',','.'),'temiz film',350,363)
big('23','ham sütun',658,363)
lines(['TMDB, 2000-2025 arası filmler', 'Yıllık ID listesi: /discover/movie', 'Detay ve kişi sayıları: /movie/{id}?append_to_response=credits'],42,266,19,33)
lines(['Hasılata göre sıralama, yetişkin içerik hariç, süre en az 60 dakika', 'Dil: en-US; tamamı sıfır hasılatlı ilk sayfada yılın çekimi durur'],42,139,17,29,color=GRAY)
end()
base('Eksik hedef ve bütçe 8.371 filmi dışarıda bıraktı','Kaynak: Notebook, bölüm 4 denetim tablosu; 8.371 = 1.396 + 6.975','İhsan')
rows=[('İşlem','Etkilenen satır','Sonuç'),('Bütçe 0 / 1.000 USD altı','7.969 / 299','Eksik değer'),('Hasılat 0 / 1.000 USD altı','819 / 577','Eksik değer'),('Süre 0','559','Eksik değer'),('Eksik hedefi çıkar','1.396','Satır silme'),('Ardından eksik bütçeyi çıkar','6.975','Satır silme'),('Mükerrer / Released dışı','0 / 0','Silinen yok')]
for i,row in enumerate(rows):
    y=390-i*39
    for s,x in zip(row,[42,465,710]):text(s,x,y,17,i==0,color=ACC if i==0 else INK)
lines(['Eksik değere çevirme sayıları, silinen satır sayılarıyla toplanmaz.', 'Tür/ülke standardizasyonu satır silmez. Beş uç süre korunur.'],42,90,15,24,color=GRAY)
end()
base('Log dönüşümü büyük hasılatların baskısını azaltıyor','Kaynak: Notebook, bölüm 5, PNG 1; çarpıklık değerleri yuvarlandı','Deniz')
image(1,30,135,900,290)
text('Hasılat çarpıklığı: ham 6,00; log ölçekte -0,70',42,100,23,True,ACC)
text('Modelin hedefi log1p(revenue). Değerler eğitim örneklemini betimler.',42,67,16,color=GRAY)
end()
base('Bütçe ile hasılat birlikte artıyor','Kaynak: Notebook, bölüm 5, kayıtlı PNG 3; korelasyon yuvarlandı','Deniz')
image(3,26,70,625,355)
big('0,771','Spearman korelasyonu',674,320)
lines(['İlişki güçlü.', 'Nedensellik kanıtı değil.', 'Aynı bütçede hasılat', 'geniş bir aralıkta.'],674,237,18,31)
end()
base('Seri filmlerin hasılatı daha yüksek, neden kesin değil','Kaynak: Notebook, bölümler 5-6; milyon USD ve test değerleri yuvarlandı','Deniz')
image(6,24,90,535,335)
lines(['Medyan hasılat', 'Seri: 55,25 milyon USD', 'Seri değil: 6,90 milyon USD'],590,382,19,30)
lines(['Ortalama log farkı: 2,149', '%95 GA: [2,005; 2,292]', 'Welch p ≈ 2,2e-164', 'Hedges g ≈ 0,778'],590,260,19,32)
text('Bütçe için düzeltilmedi. Seri içi bağımlılık olabilir.',42,65,17,color=GRAY)
end()
base('Örneklem küçük ve yerel filmleri eksik temsil ediyor','Kaynak: Notebook, bölümler 5 ve 9, kayıtlı PNG 5; oranlar yuvarlandı','Deniz')
image(5,25,147,535,277)
lines(['Eğitimde İngilizce: %64,3', 'ABD yapımı: %57,3', 'Bağımsız ve yerel filmler', 'haksız düşük tahmin alabilir.', 'Nominal USD kullanıldı.', 'Enflasyon düzeltmesi yok.'],590,382,18,33)
lines(['En yüksek medyan yıl: 2000. Büyük olasılıkla seçilim yanlılığı.', 'Eski küçük filmlerde eksik hasılat, medyanı yükseltebilir.', 'Bu grafik, eski filmlerin gerçekte daha çok kazandığını göstermez.'],42,122,17,27,color=GRAY)
end()
base('GradientBoosting eğitim CV’sinde en iyi aile oldu','Kaynak: Notebook, bölüm 8; CV log RMSE değerleri 3 haneye yuvarlandı','Mehmet')
rows=[('Model','Temel','Zengin'),('Dummy, medyan','2,938','2,938'),('LinearRegression','1,851','1,751'),('Ridge','1,851','1,751'),('RandomForest','1,809','1,699'),('GradientBoosting','1,779','1,686')]
for i,row in enumerate(rows):
    for s,x in zip(row,[42,330,445]):text(s,x,392-i*40,18,i in (0,5),color=ACC if i in (0,5) else INK)
lines(['6.967 eğitim / 1.742 test', 'Pipeline içinde ön işleme', 'Eğitimde 5 kat CV', '20 adaylı parametre araması', 'Ayarlı CV log RMSE: 1,666'],590,390,18,37)
text('Zengin özelliklerle log RMSE kazancı: 0,0928 (yuvarlandı)',42,100,22,True,ACC)
text('Test, model ve parametre seçimine dahil edilmedi.',42,66,17,color=GRAY)
end()
base('Oy ve popülerlik küçük kazanç sağladı, kullanılmadı','Kaynak: Notebook, bölümler 7-8; notebook_results.json; R² değerleri yuvarlandı','Mehmet')
text('Ridge, eğitim içindeki doğrulama',42,386,21,True)
big('0,658','vizyon öncesi log R²',42,309)
big('0,686','oy/popülerlik ekli log R²',350,309)
big('+0,027','log R² farkı',675,309)
text('Vizyon sonrası alanlar tahmin anında bilinmez.',42,216,23,True,ACC)
lines(['Ana modelin en önemli girdileri: log bütçe, ekip sayısı, süre.', 'Önem nedensellik göstermez. Bütçe zaten güçlü bir sinyal taşır.', 'TMDB ekip bilgileri zamanla güncellenebilir.'],42,155,19,34)
end()
base('Test R² yaklaşık 0,67, dolar hatası ise büyük','Kaynak: Notebook, bölüm 8 ve notebook_results.json; metrikler yuvarlandı','Mehmet')
big('0,667','log R²',42,372)
big('35,62 milyon USD','dolar MAE',274,372)
big('96,05 milyon USD','dolar RMSE',628,372)
text('%95 GA: log R² [0,634; 0,697]; dolar MAE [31,65; 39,87] milyon USD',42,302,17)
image(9,42,67,875,220)
end()
base('Tahmini yatırım kararında risk göstergesi olarak kullanın','Kaynak: Notebook, bölümler 9-11; notebook_results.json','Mehmet')
lines(['Bütçe en güçlü sinyal. Seri ve yapım bilgileri katkı sağlıyor.', 'Dolar hatası büyük. Hit/flop için güvenilir bir garanti yok.', 'Yerel ve bağımsız filmleri otomatik elemek için kullanmayın.'],42,389,21,43)
text('Gelecek adım: zaman/seri bazlı doğrulama ve enflasyon düzeltmesi',42,219,19,True,ACC)
lines(['Kaynaklar: BIL361_Grup03_Notebook.ipynb ve data/notebook_results.json', 'Analiz: pandas, NumPy, matplotlib, seaborn, SciPy, scikit-learn', 'Veri lisansı: TMDB API Terms of Use; Creative Commons değildir.', 'https://www.themoviedb.org/'],42,157,15,24,color=GRAY)
text('This product uses the TMDB API but is not endorsed or certified by TMDB.',42,53,13)
end()
C.save()
doc=fitz.open(ROOT/'BIL361_Grup03_Slaytlar.pdf')
assert len(doc)==11
for i,p in enumerate(doc):
    assert abs(p.rect.width/p.rect.height-16/9)<.0001
    pix=p.get_pixmap(matrix=fitz.Matrix(1.4,1.4));pix.save(D/f'slide_{i+1:02}.png')
    for b in p.get_text('dict')['blocks']:
        if b['type']==0:
            x0,y0,x1,y1=b['bbox'];assert x0>=20 and y0>=10 and x1<=W-15 and y1<=H-12,(i,b['bbox'])
(D/'titles.json').write_text(json.dumps(titles,ensure_ascii=False,indent=2),encoding='utf-8')
print('PDF:',len(doc),'sayfa;',W,'x',H,'pt;', (ROOT/'BIL361_Grup03_Slaytlar.pdf').stat().st_size,'bayt')
