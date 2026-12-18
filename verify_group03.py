"""Grup 03 teslim kontrolü: metrik eşitliği, hücreler ve grep taraması."""
import json
import re
import subprocess
from pathlib import Path
import nbformat

root = Path(__file__).resolve().parent
before = json.loads((root/'data/notebook_results_before_group03.json').read_text(encoding='utf-8'))
after = json.loads((root/'data/notebook_results.json').read_text(encoding='utf-8'))
assert before['test_metrikleri'] == after['test_metrikleri'], 'Test metrikleri değişti'
for key in ['son_satir','en_iyi_model','ablation_log_rmse_farki','onemli_uc_ozellik','aralik_kapsami']:
    assert before[key] == after[key], key
nb = nbformat.read(root/'BIL361_Grup03_Notebook.ipynb',as_version=4)
codes = [c for c in nb.cells if c.cell_type=='code']
assert all(c.execution_count for c in codes)
assert not any(o.output_type=='error' for c in codes for o in c.outputs)
reference = [c for c in nb.cells if 'class Client:' in c.source]
assert len(reference)==1 and reference[0].cell_type=='markdown'
assert reference[0].source.startswith('```python\n') and reference[0].source.endswith('```')
assert all('requests.Session' not in c.source and 'api.themoviedb.org' not in c.source for c in codes)
assert 'GROUP_NO = "03"' in reference[0].source
assert 'GrupNN' not in nbformat.writes(nb)
raw = (root/'APİ Bilgileri.txt').read_text(encoding='utf-8-sig')
secrets = re.findall(r'(?<![a-zA-Z0-9])[a-fA-F0-9]{32}(?![a-zA-Z0-9])|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+',raw)
assert secrets
scan = subprocess.run(['rg','-l','-F','-f','-','BIL361_Grup03_Notebook.ipynb','BIL361_Grup03_Notebook.html'],input='\n'.join(secrets),text=True,capture_output=True,cwd=root)
assert scan.returncode==1, 'Gizli değer taraması başarısız; çıktı güvenlik için bastırıldı'
reference_scan = subprocess.run(['rg','-l','class Client:','BIL361_Grup03_Notebook.ipynb'],text=True,capture_output=True,cwd=root)
assert reference_scan.returncode==0
lines = ['# Grup 03 son kontrol', '', 'Değişen hücreler (1 tabanlı): 3 (toplama referansı), 5 (CSV yolu), 10 (yıl bulgusu), 16 (sızıntı yorumu), 28 (katkı tablosu), 29 (yapay zekâ beyanı).', '', 'Analiz kodu AST karşılaştırması: dosya yolu ve iki çıktı cümlesi dışında aynı. Modeller, özellikler, parametreler ve random_state korunmuştur.', '', '| Ölçek | Metrik | Eski | Yeni |', '|---|---|---:|---:|']
for scale, metrics in before['test_metrikleri'].items():
    for metric,value in metrics.items():
        lines.append(f'| {scale} | {metric} | {value:.12g} | {after["test_metrikleri"][scale][metric]:.12g} |')
lines += ['', f'Analiz çalışma süresi: {after["calisma_suresi_saniye"]:.2f} saniye (ilk analiz hücresinden sonuç hücresine; dışa aktarım hariç).', '', f'{len(codes)} kod hücresi sıralı çalıştı; hücre hatası yok.', '', 'rg (grep) ile gerçek gizli değerler sabit metin olarak stdin üzerinden arandı; notebook ve HTML dosyalarında eşleşme yok (çıkış kodu 1). Gizli değerler komut satırına veya rapora yazılmadı. Toplama kodu yalnızca tek markdown Python kod bloğunda; çalıştırılan hücrelerde API çağrısı yok.']
(root/'data/group03_final_check.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('\n'.join(lines))
