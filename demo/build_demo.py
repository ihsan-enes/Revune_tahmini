"""Notebook hücrelerini yeniden kullanır; yalnız demo/ içine dosya yazar.

Çalıştırma: python demo/build_demo.py
Seçim gösterim amaçlıdır: hata ölçütüne göre seçilmiş 10 film temsilî test değildir.
"""
import ast
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
from unittest.mock import patch

import nbformat
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NOTEBOOK = ROOT / 'BIL361_Grup03_Notebook.ipynb'
CSV = ROOT / 'BIL361_Grup03_Veri.csv'


def fingerprints():
    """Demo dışındaki mevcut proje dosyalarını salt okunur koruma kontrolü."""
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in ROOT.rglob('*') if p.is_file()
            and p.relative_to(ROOT).parts[0] not in ('demo', '__pycache__', '.git')}


def main():
    original = fingerprints()
    nb = nbformat.read(NOTEBOOK, as_version=4)
    sources = [c.source for c in nb.cells if c.cell_type == 'code']
    def find(prefix):
        matches = [s for s in sources if s.startswith(prefix)]
        if len(matches) != 1:
            raise RuntimeError(f'Notebook hücresi tekil bulunamadı: {prefix}')
        return matches[0]
    # Hücreler metin olarak yeniden uygulanır; algoritma/parametre kopyası tutulmaz.
    snippets = [find('import time, json, warnings'), find('df = raw.copy()'),
                find('class GenreEncoder'), find('results = []')]
    ns = {'__name__': '__demo_notebook__'}
    log = io.StringIO()
    previous_cwd = Path.cwd()
    try:
        os.chdir(ROOT)
        with contextlib.redirect_stdout(log), patch('IPython.display.display', lambda *a, **k: None):
            for i, source in enumerate(snippets):
                print(f'Notebook eğitim aşaması {i+1}/{len(snippets)}', flush=True)
                exec(compile(source, f'{NOTEBOOK.name}:reused_{i+1}', 'exec'), ns)
            # Öğrenme eğrisi bir demo gereksinimi değildir. Aynı hücreden yalnız
            # OOF artıklarını ve q80'i üreten atamaları AST ile seç.
            tree = ast.parse(find('sizes, learning_train, learning_valid'))
            chosen = [node for node in tree.body if isinstance(node, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id in ('oof', 'q80') for t in node.targets)]
            assert len(chosen) == 2
            exec(compile(ast.Module(body=chosen, type_ignores=[]), 'notebook:OOF', 'exec'), ns)
            # Final hücrenin bootstrap öncesi tahmin/metrik bölümü aynen kullanılır.
            tree = ast.parse(find('ytest = np.log1p'))
            chosen = []
            for node in tree.body:
                if isinstance(node, ast.Assign) and any(isinstance(t,ast.Name) and t.id == 'boot' for t in node.targets):
                    break
                chosen.append(node)
            exec(compile(ast.Module(body=chosen,type_ignores=[]), 'notebook:final_metrics', 'exec'), ns)
    finally:
        os.chdir(previous_cwd)
        (HERE / 'build_log.txt').write_text(log.getvalue(), encoding='utf-8')
    expected = json.loads((ROOT/'data/notebook_results.json').read_text(encoding='utf-8'))
    actual = ns['finalmetrics'].to_dict(orient='index')
    matches = all(np.isclose(value, expected['test_metrikleri'][scale][name], rtol=1e-10, atol=1e-10)
                  for scale, metrics in actual.items() for name,value in metrics.items())
    check = {'matched': bool(matches), 'expected': expected['test_metrikleri'], 'actual': actual,
             'model': ns['best_name'], 'parameters': ns['search'].best_params_,
             'enriched': ns['enriched'], 'train_rows': len(ns['train']), 'test_rows': len(ns['test']),
             'q80_absolute_log_oof_residual': float(ns['q80']),
             'notebook_sha256': original[NOTEBOOK.name], 'csv_sha256': original[CSV.name]}
    (HERE/'validation.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
    if not matches or ns['best_name'] != 'GradientBoosting':
        raise RuntimeError('Metrikler/model eşleşmedi; demo üretilmedi. demo/validation.json farklarını inceleyin.')
    train, test, best, raw = [ns[k] for k in ('train','test','best','raw')]
    features, q80 = ns['enriched'], float(ns['q80'])
    assert set(train.id).isdisjoint(set(test.id))
    evaluation = test.copy()
    evaluation['prediction_log'] = ns['predlog']
    evaluation['prediction'] = ns['predusd']
    evaluation['abs_log_error'] = np.abs(ns['ytest'] - ns['predlog'])
    evaluation['factor'] = evaluation.revenue / evaluation.prediction
    used = set()
    picks = []
    def take(frame, category, reason):
        frame = frame.loc[~frame.id.isin(used)]
        if frame.empty:
            raise RuntimeError('Seçim koşulu sağlanamadı: '+reason)
        row = frame.iloc[0].copy(); used.add(int(row.id))
        picks.append((row, category, reason))
        return row
    good = evaluation.loc[evaluation.abs_log_error.lt(.3)].copy()
    # Açık deterministik kurallar, id son eşitlik bozucudur:
    # küçük bütçe = 1M USD veya altı (min bütçe); İngilizce dışı = en dışı;
    # büyük stüdyo = şirket listesinde büyük ABD stüdyosu ve >=100M bütçe.
    take(good.loc[good.budget.le(1_000_000)].sort_values(['budget','abs_log_error','id']),
         'good','İyi tahminler arasında en küçük bütçe (en fazla 1 milyon USD).')
    take(good.loc[good.original_language.ne('en')].sort_values(['abs_log_error','id']),
         'good','İngilizce dışı filmler arasında en düşük mutlak log hata.')
    studio = good.production_companies.fillna('').str.contains(
        r'Walt Disney|Warner Bros|Universal Pictures|Paramount|Columbia Pictures|Twentieth Century|20th Century|Marvel Studios', case=False, regex=True)
    take(good.loc[studio & good.budget.ge(100_000_000)].sort_values(['abs_log_error','id']),
         'good','En az 100 milyon USD bütçeli büyük stüdyo filmi; en düşük log hata.')
    # Kalan üç seçimde yeni dil ve yeni tür kapsaması, ardından hasılatın
    # seçilmiş filmlere log mesafesi en büyük olsun; eşitlikte düşük hata/id.
    for _ in range(3):
        pool = good.loc[~good.id.isin(used)].copy()
        selected = [r for r,_,_ in picks]
        languages = {r.original_language for r in selected}
        genres = {g for r in selected for g in str(r.genres).split('|')}
        pool['new_language'] = ~pool.original_language.isin(languages)
        pool['new_genres'] = pool.genres.fillna('').map(lambda s: len(set(s.split('|')) - genres))
        existing = np.log1p([r.revenue for r in selected])
        pool['revenue_distance'] = pool.revenue.map(lambda v: float(np.min(np.abs(np.log1p(v)-existing))))
        take(pool.sort_values(['new_language','new_genres','revenue_distance','abs_log_error','id'],
                              ascending=[False,False,False,True,True]),'good',
             'Yeni dil/tür kapsaması, ardından hasılat çeşitliliği; eşitlikte düşük hata ve id.')
    # Notebook'un 10 en büyük mutlak USD hatası tablosunu aynen yeniden oluştur.
    evaluation['abs_usd_error'] = np.abs(evaluation.revenue-evaluation.prediction)
    largest = evaluation.sort_values(['abs_usd_error','id'],ascending=[False,True]).head(10)
    boom = largest.loc[largest.factor.gt(1)].sort_values(['factor','id'],ascending=[False,True])
    for _ in range(3):
        take(boom,'breakout','Notebook en büyük 10 USD hatası içinde en yüksek gerçek/tahmin oranı.')
    take(evaluation.loc[evaluation.budget.ge(100_000_000) & evaluation.factor.lt(1)]
         .sort_values(['factor','id']), 'flop',
         'En az 100 milyon USD bütçeli filmler arasında en düşük gerçek/tahmin oranı.')
    def record(row, category, reason):
        lp = float(row.prediction_log)
        return {'id':int(row.id), 'original_title':str(row.original_title),
                'release_date':str(row.release_date), 'budget':float(row.budget),
                'runtime':None if pd.isna(row.runtime) else float(row.runtime),
                'genres':None if pd.isna(row.genres) else str(row.genres),
                'original_language':str(row.original_language),'is_franchise':bool(row.is_franchise),
                'prediction_log':lp,'prediction_usd':float(row.prediction), 'actual_usd':float(row.revenue),
                'lower80_usd':float(np.expm1(max(lp-q80,0))), 'upper80_usd':float(np.expm1(lp+q80)),
                'factor':float(row.factor),'abs_log_error':float(row.abs_log_error),
                'category':category,'selection_reason':reason,
                'features':{c:None if pd.isna(row[c]) else row[c].item() if isinstance(row[c],np.generic) else row[c] for c in features}}
    films = [record(*pick) for pick in picks]
    assert len(films)==10 and len({f['id'] for f in films})==10
    assert all(f['id'] in set(test.id) for f in films)
    assert all(f['abs_log_error']<.3 for f in films if f['category']=='good')
    future = []
    for title, prior, genre in [('Dune: Part Three','Dune: Part Two','Science Fiction|Adventure|Drama'),
                                 ('Avengers: Doomsday','Avengers: Endgame','Action|Adventure|Science Fiction')]:
        previous = raw.loc[raw.original_title.eq(prior)]
        if len(previous)!=1:
            raise RuntimeError(f'Önceki film adı tekil bulunamadı: {prior}. Kullanıcıdan açıklama gerekli.')
        previous = previous.iloc[0]
        counts = ['production_company_count','production_country_count','spoken_language_count','cast_count','crew_count']
        inputs = {c:float(previous[c]) for c in counts}
        budget = float(previous.budget)
        if not np.isfinite(budget) or budget<=0:
            raise RuntimeError(f'Önceki filmin bütçesi geçersiz: {prior}. Kullanıcıdan açıklama gerekli.')
        inputs.update(runtime=150,original_language='en',is_franchise=1,is_us_production=1,
                      release_year=2026,release_month=12,genres=genre)
        def scenario(budget_value):
            x={**inputs,'log_budget':float(np.log1p(budget_value))}
            if 'budget_missing' in features:x['budget_missing']=0
            lp = float(max(best.predict(pd.DataFrame([x])[features])[0],0))
            return dict(budget=budget_value,prediction_log=lp,prediction_usd=float(np.expm1(lp)),
                        lower80_usd=float(np.expm1(max(lp-q80,0))),upper80_usd=float(np.expm1(lp+q80)))
        future.append(dict(title=title,release_date='2026-12-18',previous_title=prior,
                           previous_id=int(previous.id),default_budget=budget,inputs=inputs,
                           default=scenario(budget),grid=[scenario(b) for b in range(100_000_000,600_000_001,25_000_000)]))
    payload = dict(metrics=actual,model=ns['best_name'],train_rows=len(train),test_rows=len(test),
                   enriched=features,parameters=ns['search'].best_params_,q80=q80,films=films,future=future,
                   training_year_min=2000,training_year_max=2025,
                   interval_method='Eğitimde 5 kat OOF mutlak log artıklarının %80 yüzdeliği; simetrik log aralığı. Yaklaşıktır, garanti değildir.')
    serialized=json.dumps(payload,ensure_ascii=False,allow_nan=False,indent=2)
    (HERE/'demo_data.json').write_text(serialized,encoding='utf-8')
    template=(HERE/'template.html').read_text(encoding='utf-8')
    assert template.count('__DEMO_DATA__')==1
    (HERE/'index.html').write_text(template.replace('__DEMO_DATA__',serialized.replace('<','\\u003c')),encoding='utf-8')
    assert fingerprints()==original, 'Demo dışındaki dosya değişti!'
    print(json.dumps({'validation':check,'selected_films':films,'future':future},ensure_ascii=True,indent=2))
    print('Demo dışındaki mevcut proje dosyaları SHA-256 kontrolü: aynı.')


if __name__=='__main__':
    main()
