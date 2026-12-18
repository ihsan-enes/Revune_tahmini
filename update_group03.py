"""Yalnızca teslim bilgileri ve açıklamaları günceller; analizi değiştirmez."""
import json
from pathlib import Path
import nbformat

root = Path(__file__).resolve().parent
old = root / 'BIL361_GrupNN_Notebook.ipynb'
nb = nbformat.read(old, as_version=4)
(root / 'data/notebook_results_before_group03.json').write_bytes((root / 'data/notebook_results.json').read_bytes())
before = [c.source for c in nb.cells]
for c in nb.cells:
    c.source = c.source.replace('GrupNN', 'Grup03').replace('GROUP_NO = "NN"', 'GROUP_NO = "03"')
old_eda = 'enflasyon düzeltmesi yapılmadı.'
new_eda = ('Bu bulgu büyük olasılıkla seçilim yanlılığını yansıtır: eski yıllarda büyük filmlerin hasılatının kayıtlı olması, küçük filmlerin ise 0/eksik hasılat nedeniyle çıkarılması medyanı yükseltebilir. '
           'Bu, o yılın filmlerinin gerçekte daha çok kazandığı anlamına gelmez; enflasyon düzeltmesi de yapılmadı.')
assert old_eda in nb.cells[9].source
nb.cells[9].source = nb.cells[9].source.replace(old_eda,new_eda)
old_leak = 'Bu model final seçime dahil edilmez.'
new_leak = ('Oy/popülerlik eklenince Ridge ile log R² artışı küçüktür; bütçe hasılatın büyük kısmını zaten açıklıyor. '
            'Bu yorum nedensel değildir. Bu alanlar vizyon öncesi bilinemediği için yine de kullanılmaz; model final seçime dahil edilmez.')
assert old_leak in nb.cells[15].source
nb.cells[15].source = nb.cells[15].source.replace(old_leak,new_leak)
nb.cells[27].source = '''## 12. Katkı tablosu

| Üye | Öğrenci no | Sorumlu olduğu bölümler |
|---|---|---|
| İhsan Enes Çelebi | 24120205007 | Problem tanımı, veri toplama, veriyi tanıma, veri temizleme |
| Deniz Demirtaş | 24120205060 | Keşifsel analiz, istatistiksel çıkarım, etik ve sınırlılıklar |
| Mehmet Emin Utkucu | 24120205071 | Modelleme, doğrulama ve ayarlama, sonuç ve öneriler |

Her üye projenin tüm aşamalarını bilmekte ve açıklayabilmektedir.'''
nb.cells[28].source = '''## 13. Yapay zekâ kullanım beyanı

| Araç | Hangi bölümde | Ne için |
|---|---|---|
| Codex | Problem tanımı / veri toplama | TMDB toplama kodunun (collect_tmdb.py) yazılması ve çalıştırılması |
| Codex | Veriyi tanıma, veri temizleme | Sütun sözlüğü, temizleme kodu ve denetim tablosunun taslağı |
| Codex | Keşifsel analiz, istatistiksel çıkarım | Grafik ve test kodunun, yorum cümlelerinin taslağı |
| Codex | Modelleme, doğrulama ve ayarlama | Pipeline, modeller, çapraz doğrulama, RandomizedSearchCV, ablation, sızıntı deneyi ve test değerlendirme kodunun yazılması |
| Claude (Anthropic) | Proje planı, model ve sonuçların gözden geçirilmesi | Proje yapısının planlanması, notebook çıktılarının kontrolü, sunum planı |

Kod ve metin yapay zekâ ile taslaklanmış, grup üyeleri tarafından gözden geçirilmiş ve doğrulanmıştır; sonuçlardan grup sorumludur.'''
# Çalıştırılan kodun AST'si yalnız dosya yolu ve yorum çıktısı güncellemeleri dışında aynı kalır.
import ast
for i,c in enumerate(nb.cells):
    if c.cell_type != 'code':
        continue
    normalized = c.source.replace('Grup03','GrupNN').replace(new_eda,old_eda).replace(new_leak,old_leak)
    assert ast.dump(ast.parse(normalized)) == ast.dump(ast.parse(before[i])), i
nbformat.write(nb,root / 'BIL361_Grup03_Notebook.ipynb')
old.rename(root / 'data/BIL361_GrupNN_Notebook_before_group03.ipynb')
(root / 'BIL361_GrupNN_Veri.csv').rename(root / 'BIL361_Grup03_Veri.csv')
(root / 'BIL361_GrupNN_Notebook.html').rename(root / 'data/BIL361_GrupNN_Notebook_before_group03.html')
for name in ['collect_tmdb.py','README.md','finalize_notebook.py']:
    p = root / name
    p.write_text(p.read_text(encoding='utf-8').replace('GrupNN','Grup03').replace('GROUP_NO = "NN"','GROUP_NO = "03"'),encoding='utf-8')
# Üretici scripti yeniden çağrılırsa aynı güncel hücreleri üretir.
p = root / 'build_notebook.py'
source = p.read_text(encoding='utf-8').replace('GrupNN','Grup03').replace(old_eda,new_eda).replace(old_leak,new_leak)
for i in [27,28]:
    previous = before[i]
    assert repr(previous) in source
    source = source.replace(repr(previous),repr(nb.cells[i].source))
p.write_text(source,encoding='utf-8')
print('Değişen hücreler (1 tabanlı):',[i+1 for i,c in enumerate(nb.cells) if c.source != before[i]])
print('Analiz kodu AST kontrolü: aynı (CSV yolu ve iki çıktı cümlesi hariç).')
