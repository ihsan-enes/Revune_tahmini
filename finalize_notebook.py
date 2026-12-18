"""Gerçek çalışma sonuçlarıyla özet doldurma ve teslim güvenlik kontrolü."""
import json
import re
from pathlib import Path
import nbformat

root = Path(__file__).resolve().parent
path = root / 'BIL361_Grup03_Notebook.ipynb'
nb = nbformat.read(path, as_version=4)
result = json.loads((root / 'data/notebook_results.json').read_text(encoding='utf-8'))
metrics = result['test_metrikleri']
nb.cells[0].source = f'''# TMDB Verileri ile Bütçe ve Vizyon Öncesi Özellik Tabanlı Film Gişe Hasılatı Tahmini

## 1. Proje özeti

Bu proje, vizyon öncesi film özelliklerinin küresel gişe hasılatını ne doğrulukla tahmin ettiğini araştırır.
TMDB'den toplanan {result['ham_satir']:,} filmden temizlik sonrası {result['son_satir']:,} film analiz edildi.
Beş regresyon ailesi eğitimde beş kat çapraz doğrulama ile karşılaştırıldı ve en iyi ailede parametre araması yapıldı.
Seçilen {result['en_iyi_model']} modeli final testte log R²={metrics['Log']['R²']:.3f}, dolar MAE={metrics['USD']['MAE']:,.0f} USD ve dolar RMSE={metrics['USD']['RMSE']:,.0f} USD verdi.
Zengin özelliklerin temel özelliklere göre CV log RMSE kazancı {result['ablation_log_rmse_farki']:.4f}; sonuçlar temsil ve tarihsel veri sınırlılıklarıyla birlikte değerlendirilmelidir.'''
nbformat.validate(nb)
code_cells = [c for c in nb.cells if c.cell_type == 'code']
assert all(c.execution_count is not None for c in code_cells), 'Çalıştırılmamış hücre var'
assert not any(o.output_type == 'error' for c in code_cells for o in c.outputs), 'Hücre hatası var'
# Değerler hiçbir zaman ekrana veya teslim dosyasına yazılmaz.
raw = (root / 'APİ Bilgileri.txt').read_text(encoding='utf-8-sig')
values = re.findall(r'(?<![a-zA-Z0-9])[a-fA-F0-9]{32}(?![a-zA-Z0-9])|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+',raw)
serialized = nbformat.writes(nb)
assert not any(secret in serialized for secret in values), 'Gizli bilgi kontrolü başarısız'
nbformat.write(nb,path)
print('Çalıştırılan kod hücresi:',len(code_cells),'| Hata: 0 | Gizli değer eşleşmesi: 0')
print(json.dumps(result,ensure_ascii=True,indent=2))
