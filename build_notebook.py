"""Teslim notebook'unu oluşturur; veri toplama veya kimlik dosyası okuma yapmaz."""
from pathlib import Path
import nbformat as nbf

cells = []
def md(s): cells.append(nbf.v4.new_markdown_cell(s.strip()))
def code(s): cells.append(nbf.v4.new_code_cell(s.strip()))

md('# TMDB Verileri ile Bütçe ve Vizyon Öncesi Özellik Tabanlı Film Gişe Hasılatı Tahmini\n\n## 1. Proje özeti\n\nBu bölüm çalıştırma sonrasında gerçek sonuçlarla doldurulur.')
md('## 2. Problem tanımı\n\nBir filmin bütçesi ve vizyon öncesi özellikleri küresel gişe hasılatını ne doğrulukla tahmin eder? Regresyon sonucu yapımcı, yatırımcı ve dağıtımcıların risk ve bütçe planlamasına yardımcı olur. Nedensel bir etki tahmini yapılmaz.\n\nVeriler 2000–2025 için `/discover/movie` üzerinden yıl yıl ID toplanarak ve `/movie/{id}?append_to_response=credits` ile detay alınarak derlendi. Filtreler: `sort_by=revenue.desc`, `include_adult=false`, `with_runtime.gte=60`, `language=en-US`, her yılın başlangıç/bitiş tarihleri. Tamamı sıfır hasılatlı ilk sayfa dahil edilerek yıl durduruldu; bu nedenle örneklem TMDB evreninin tamamı değildir.\n\nAşağıdaki kod yalnızca **referans, çalıştırılmaz**. Bu notebook yalnızca CSV okur; API veya veritabanı çağrısı yapmaz.')
source = Path('collect_tmdb.py').read_text(encoding='utf-8')
md('```python\n' + source + '\n```')
md('## 3. Veriyi tanıma: kaynak ve lisans, satır/sütun sayısı, SÜTUN SÖZLÜĞÜ tablosu\n\nKaynak: [TMDB](https://www.themoviedb.org/). Lisans: [TMDB API Terms of Use](https://www.themoviedb.org/api-terms-of-use); Creative Commons değildir.\n\nThis product uses the TMDB API but is not endorsed or certified by TMDB.\n\nÖnce ham veri incelenir; sayılar dosyadan hesaplanır.')
code('''import time, json, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.base import BaseEstimator, TransformerMixin, clone
from sklearn.model_selection import train_test_split, KFold, cross_val_score, cross_val_predict, RandomizedSearchCV, learning_curve
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.inspection import permutation_importance
from IPython.display import display, Markdown
START = time.perf_counter()
SEED = 42
rng = np.random.default_rng(SEED)
sns.set_theme(style='whitegrid')
plt.rcParams.update({'figure.figsize': (9, 5), 'axes.titlesize': 13})
path = Path('BIL361_Grup03_Veri.csv')
if not path.exists():
    try:
        from google.colab import files
    except ImportError:
        raise FileNotFoundError('BIL361_Grup03_Veri.csv dosyasını notebook ile aynı klasöre koyun.')
    uploaded = files.upload()
    if not path.exists():
        raise FileNotFoundError('Beklenen adlı CSV yüklenmedi.')
raw = pd.read_csv(path)
print('Ham satır/sütun:', raw.shape)
display(raw.dtypes.to_frame('Tür'), raw.head(), raw.isna().mean().to_frame('Boş oranı'))
display(raw.describe(include='all').T)
''')
meanings = ['Film kimliği','Özgün başlık','Küresel hasılat (USD)','Bütçe (USD)','Süre (dakika)','Tür adları','Özgün dil kodu','Vizyon tarihi','Seri kimliği','Seri adı','Yapım şirket adları','Yapım şirket sayısı','Yapım ülke kodları','Yapım ülke sayısı','Konuşulan dil kodları','Konuşulan dil sayısı','Oyuncu sayısı','Ekip sayısı','Yetişkin içerik','Yayın durumu','Oy ortalaması','Oy sayısı','Popülerlik']
names='id original_title revenue budget runtime genres original_language release_date collection_id collection_name production_companies production_company_count production_countries production_country_count spoken_languages spoken_language_count cast_count crew_count adult status vote_average vote_count popularity'.split()
table='| Sütun | Anlam | Tür | Kullanım |\n|---|---|---|---|\n'
for name, meaning in zip(names,meanings):
    role='hedef' if name=='revenue' else 'kimlik' if name in ('id','original_title') else 'yalnızca EDA' if name in ('collection_name','production_companies','spoken_languages','status','vote_average','vote_count','popularity') else 'özellik (türetilerek)' if name in ('budget','release_date','collection_id','production_countries') else 'özellik (adult sabitse atılır)'
    typ='metin/liste' if name in ('original_title','genres','original_language','release_date','collection_name','production_companies','production_countries','spoken_languages','status') else 'bool' if name=='adult' else 'sayısal'
    table+=f'| {name} | {meaning} | {typ} | {role} |\n'
md(table+'\nSeri kimliği yalnızca is_franchise üretir; kimlik veya isimler modele girmez. Oy ve popülerlik alanları vizyon sonrasına ait olduğundan ana modelde kullanılmaz.')
md('## 4. Veri temizleme\n\nSıfır bütçe ve hasılat bilinmeyen değer kabul edilir. 1.000 USD altı pozitif değerler, uzun metrajlı filmler için olası ölçek/veri girişi hatası varsayımıyla eksik sayılır; bu gerçek küçük yapımları dışlayabilir. Bilinen bütçeli en az 500 film ve geçerli hasılatlı örneklemin en az %30’u kalıyorsa eksik bütçeler çıkarılır; aksi halde eğitim içinde medyan ve eksiklik göstergesi kullanılır. Çıkarılan her aşama ayrı raporlanır. Runtime uçları otomatik silinmez.')
code('''df = raw.copy()
audit = []
def note(action, why, n): audit.append({'Müdahale': action, 'Gerekçe': why, 'Etkilenen satır': int(n)})
dups = df.duplicated('id'); note('Mükerrer id: ilkini koru', 'Film başına tek kayıt', dups.sum()); df = df.loc[~dups].copy()
numeric = ['revenue','budget','runtime','production_company_count','production_country_count','spoken_language_count','cast_count','crew_count','vote_average','vote_count','popularity']
for c in numeric:
    old = df[c]; new = pd.to_numeric(old, errors='coerce')
    note(c + ': sayıya dönüştür', 'Tip hatasını eksik yap', (old.notna() & new.isna()).sum()); df[c] = new
for c in ['status','original_language','genres','production_countries']:
    before = df[c].fillna('').astype(str)
    after = before.str.strip()
    if c in ['genres','production_countries']:
        after = after.map(lambda s: '|'.join(sorted(set(x.strip() for x in s.split('|') if x.strip()))))
    if c == 'original_language': after = after.str.lower()
    note(c + ': kategori standardizasyonu', 'Boşluk/tekrar düzelt; türleri birleştirme', (before != after).sum())
    df[c] = after.replace('', np.nan)
parsed = pd.to_datetime(df.release_date, errors='coerce')
note('Tarih ayrıştırma', 'Hatalı tarihi NaT yap', (df.release_date.notna() & parsed.isna()).sum()); df['date'] = parsed
old = df.adult.astype('string').str.lower()
df['adult'] = old.map({'true':1.,'false':0.,'1':1.,'0':0.})
note('Bool ayrıştırma', 'Geçersiz adult eksik', (old.notna() & df.adult.isna()).sum())
mask = df.status.ne('Released'); note('Released dışını çıkar', 'Tamamlanmış vizyon hasılatı', mask.sum()); df = df.loc[~mask].copy()
for c in ['budget','revenue','runtime']:
    mask = df[c].le(0); note(c + ' <= 0 → NaN', 'Bilinmeyen/geçersiz değer', mask.sum()); df.loc[mask,c] = np.nan
for c in ['budget','revenue']:
    mask = df[c].lt(1000); note(c + ' < 1000 → NaN', 'Olası ölçek hatası varsayımı', mask.sum()); df.loc[mask,c] = np.nan
mask = df.revenue.isna(); note('Eksik hedefi çıkar', 'Denetimli regresyonda hedef gerekli', mask.sum()); df = df.loc[~mask].copy()
known = df.budget.notna().sum()
drop_budget = known >= 500 and known / max(len(df),1) >= .30
mask = df.budget.isna()
note('Eksik bütçeyi çıkar' if drop_budget else 'Eksik bütçeyi koru', 'Önceden belirlenen örneklem yeterliliği kuralı', mask.sum() if drop_budget else 0)
if drop_budget: df = df.loc[~mask].copy()
df['budget_missing'] = df.budget.isna().astype(int)
extreme = df.runtime.lt(40) | df.runtime.gt(300)
note('Runtime uç kontrolü (silinmedi)', '<40 veya >300 dakika', extreme.sum())
display(pd.DataFrame(audit))
display(df.loc[extreme, ['id','original_title','runtime']].head(20))
print('Kalan satır/sütun:', df.shape, '| Bilinen bütçeli:', known)
df['log_budget'] = np.log1p(df.budget)
df['release_year'] = df.date.dt.year
df['release_month'] = df.date.dt.month
df['is_franchise'] = df.collection_id.notna().astype(int)
df['is_us_production'] = df.production_countries.fillna('').map(lambda s: int('US' in s.split('|')))
train, test = train_test_split(df, test_size=.2, random_state=SEED)
train, test = train.copy(), test.copy()
print('Eğitim:', len(train), 'Ayrılmış test:', len(test))
display(Markdown(f'Temizlik sonrası **{len(df):,}** film kaldı. Bundan sonraki EDA ve çıkarım eğitim kümesindeki **{len(train):,}** filmle yapılır; test model seçimine kapalıdır.'))
''')
md('## 5. Keşifsel analiz\n\nGrafikler yalnızca eğitim kümesini betimler. Korelasyon nedensellik göstermez. Oy/popülerlik ilişkileri burada incelenir, ana modele taşınmaz.')
code('''for c, label in [('revenue','Hasılat'), ('budget','Bütçe')]:
    fig, axes = plt.subplots(1,2,figsize=(12,4))
    sns.histplot(train[c], ax=axes[0]); axes[0].set(xlabel=label+' (USD)', ylabel='Film sayısı', title=label+' — ham dağılım')
    sns.histplot(np.log1p(train[c]), ax=axes[1]); axes[1].set(xlabel='log1p('+label+')', ylabel='Film sayısı', title=label+' — log dağılım')
    plt.tight_layout(); plt.show()
    display(Markdown(f'{label} çarpıklığı ham ölçekte **{train[c].skew():.2f}**, log ölçekte **{np.log1p(train[c]).skew():.2f}**.'))
plt.figure(); sns.scatterplot(data=train, x='budget', y='revenue', alpha=.25)
plt.xscale('log'); plt.yscale('log'); plt.xlabel('Bütçe (USD, log)'); plt.ylabel('Hasılat (USD, log)'); plt.title('Bütçe ve hasılat'); plt.show()
rho = train[['budget','revenue']].corr(method='spearman').iloc[0,1]
display(Markdown(f'Bütçe–hasılat Spearman korelasyonu **{rho:.3f}**; bu ilişki bir nedensellik kanıtı değildir.'))
corrcols = ['budget','revenue','runtime','is_franchise','vote_average','vote_count','popularity']
plt.figure(figsize=(9,6)); sns.heatmap(train[corrcols].corr(method='spearman'), annot=True, fmt='.2f', cmap='coolwarm', vmin=-1,vmax=1)
plt.title('Spearman korelasyonları (oy ve popülerlik yalnızca EDA)'); plt.show()
postcorr = train[corrcols].corr(method='spearman')['revenue'][['vote_average','vote_count','popularity']]
display(Markdown('Vizyon sonrası alanların hasılat korelasyonları: '+', '.join(f'{k}: **{v:.3f}**' for k,v in postcorr.items())+'.'))
byyear = train.groupby('release_year').revenue.agg(['size','median','mean'])
display(byyear)
byyear['median'].plot(marker='o'); plt.xlabel('Vizyon yılı'); plt.ylabel('Medyan hasılat (USD)'); plt.title('Yıla göre medyan hasılat'); plt.show()
display(Markdown(f'Eğitim örnekleminde en yüksek medyan hasılatlı yıl **{int(byyear["median"].idxmax())}**; Bu bulgu büyük olasılıkla seçilim yanlılığını yansıtır: eski yıllarda büyük filmlerin hasılatının kayıtlı olması, küçük filmlerin ise 0/eksik hasılat nedeniyle çıkarılması medyanı yükseltebilir. Bu, o yılın filmlerinin gerçekte daha çok kazandığı anlamına gelmez; enflasyon düzeltmesi de yapılmadı.'))
byfr = train.groupby('is_franchise').revenue.agg(['size','median','mean']); display(byfr)
sns.boxplot(x=train.is_franchise.map({0:'Seri değil',1:'Seri'}), y=np.log1p(train.revenue)); plt.xlabel('Seri üyeliği'); plt.ylabel('log1p(hasılat)'); plt.title('Seri üyeliği ve hasılat'); plt.show()
display(Markdown('Seri durumuna göre medyan USD: '+', '.join(f'{k}: **{v:,.0f}**' for k,v in byfr['median'].items())+'.'))
bylang = train.groupby('original_language').revenue.agg(['size','median']).sort_values('size',ascending=False).head(8)
bylang['median'].plot.bar(); plt.xlabel('Özgün dil'); plt.ylabel('Medyan hasılat (USD)'); plt.title('En sık sekiz dilin hasılatı'); plt.xticks(rotation=0); plt.show()
display(Markdown(f'En sık dil **{bylang.index[0]}**, eğitim kümesinde **{int(bylang.iloc[0]["size"])}** filmle temsil ediliyor.'))
''')
md('## 6. İstatistiksel çıkarım\n\nSeri ve seri olmayan filmlerin log hasılat farkı bağımsız gruplar için incelenir. Shapiro testi (en fazla 5.000 örnek) ve Levene testi tanısaldır; Welch eşit varyans varsaymaz. Normallik reddedilirse Mann–Whitney U eklenir (dağılım farkını sınar). Aynı seriye ait filmler bağımsız olmayabilir; sonuç nedensel değildir. Final test R²/MAE bootstrap güven aralıkları, testin erken açılmaması için 8. bölümde hesaplanır ve orada yorumlanır.')
code('''a = np.log1p(train.loc[train.is_franchise.eq(1),'revenue']).to_numpy()
b = np.log1p(train.loc[train.is_franchise.eq(0),'revenue']).to_numpy()
normal_p = [stats.shapiro(rng.choice(x,min(len(x),5000),replace=False)).pvalue for x in (a,b)]
levene_p = stats.levene(a,b, center='median').pvalue
welch = stats.ttest_ind(a,b,equal_var=False)
diff = a.mean()-b.mean(); va, vb = a.var(ddof=1)/len(a), b.var(ddof=1)/len(b)
se = np.sqrt(va+vb); dof=(va+vb)**2/(va**2/(len(a)-1)+vb**2/(len(b)-1))
ci = diff + stats.t.ppf([.025,.975],dof)*se
pooled = np.sqrt(((len(a)-1)*a.var(ddof=1)+(len(b)-1)*b.var(ddof=1))/(len(a)+len(b)-2))
hedges = (diff/pooled)*(1-3/(4*(len(a)+len(b))-9))
display(pd.DataFrame([dict(seri_n=len(a), seri_degil_n=len(b), shapiro_seri=normal_p[0], shapiro_diger=normal_p[1], levene_p=levene_p, welch_p=welch.pvalue, fark=diff, GA_alt=ci[0], GA_ust=ci[1], Hedges_g=hedges)]))
if min(normal_p)<.05:
    print('Normallik reddedildi; ek Mann–Whitney U p:', stats.mannwhitneyu(a,b,alternative='two-sided').pvalue)
display(Markdown(f'Serilerin ortalama log hasılat farkı **{diff:.3f}**, %95 GA **[{ci[0]:.3f}, {ci[1]:.3f}]**, standartlaştırılmış etki **g={hedges:.3f}**. Welch p={welch.pvalue:.3g}. İlişki bütçe gibi karıştırıcılar için düzeltilmemiştir.'))
''')
md('## 7. Modelleme\n\nHedef `log1p(revenue)`; dolar tahmini `expm1` ile geri çevrilir. log bütçe, yıl/ay, seri göstergesi ve ABD yapımı göstergesi türetilmiş özelliklerdir. İsimler, kimlikler ve serbest metin kullanılmaz. Türler ayrı ayrı multi-hot kodlanır, nadir türler birleştirilmez. Dilin en sık sekiz kategorisi **her eğitim katında** öğrenilir. İmputer, scaler ve encoder Pipeline içindedir. Teste model seçimi bitene kadar bakılmaz. Adult yalnız eğitimde değişiyorsa eklenir.\n\nAblation aynı CV bölmeleriyle temel ve zengin özellikleri karşılaştırır. Sızıntı deneyi yalnız eğitim içindeki ayrı doğrulama bölmesinde tek kez eğitilir.')
code('''class GenreEncoder(TransformerMixin, BaseEstimator):
    def fit(self, X, y=None):
        self.classes_ = sorted({v for s in np.asarray(X).ravel() for v in str(s).split('|') if v and v!='nan'})
        return self
    def transform(self, X):
        return np.asarray([[float(c in str(s).split('|')) for c in self.classes_] for s in np.asarray(X).ravel()])

class TopLanguage(TransformerMixin, BaseEstimator):
    def fit(self, X, y=None):
        self.top_ = pd.Series(np.asarray(X).ravel()).value_counts().head(8).index.tolist()
        return self
    def transform(self, X):
        return np.asarray([[str(s) if s in self.top_ else 'other'] for s in np.asarray(X).ravel()])

basic = ['log_budget','runtime','release_year','release_month','genres','original_language']
extra = ['is_franchise','production_company_count','production_country_count','spoken_language_count','cast_count','crew_count','is_us_production']
if not drop_budget: extra += ['budget_missing']
if train.adult.nunique()>1: extra += ['adult']
enriched = basic + extra
leakcols = ['vote_average','vote_count','popularity']
cv = KFold(n_splits=5,shuffle=True,random_state=SEED)
ytrain = np.log1p(train.revenue)
def pipeline(model, features):
    nums = [c for c in features if c not in ['genres','original_language']]
    pre = ColumnTransformer([
        ('numeric', Pipeline([('imputer',SimpleImputer(strategy='median',keep_empty_features=True)),('scaler',StandardScaler())]),nums),
        ('genres', Pipeline([('imputer',SimpleImputer(strategy='constant',fill_value='')),('encode',GenreEncoder())]),['genres']),
        ('language', Pipeline([('imputer',SimpleImputer(strategy='constant',fill_value='missing')),('top',TopLanguage()),('encode',OneHotEncoder(handle_unknown='ignore',sparse_output=False))]),['original_language'])
    ])
    return Pipeline([('pre',pre),('model',model)])
models = {'Dummy':DummyRegressor(strategy='median'), 'LinearRegression':LinearRegression(), 'Ridge':Ridge(), 'RandomForest':RandomForestRegressor(n_estimators=100,min_samples_leaf=3,max_depth=16,random_state=SEED,n_jobs=1), 'GradientBoosting':GradientBoostingRegressor(random_state=SEED)}
print('Temel özellikler:', basic); print('Zengin özellikler:',enriched)
''')
md('### Bu model kullanılmaz: sızıntı etkisini göstermek içindir\n\nOy ve popülerlik vizyon sonrasında oluşur; bu deneydeki artış üretimde erişilebilir başarı sayılmaz. Aynı iç doğrulama bölümünde ana modellerden Ridge ile karşılaştırılır; iki model birer kez eğitilir, final teste dokunulmaz.')
code('''inner, valid = train_test_split(train,test_size=.2,random_state=SEED)
leak_scores = []
for label, features in [('Vizyon öncesi',enriched),('Vizyon sonrası ekli (kullanılmaz)',enriched+leakcols)]:
    experiment = pipeline(Ridge(),features).fit(inner[features],np.log1p(inner.revenue))
    pred = experiment.predict(valid[features])
    leak_scores.append({'Deney':label,'Doğrulama log R²':r2_score(np.log1p(valid.revenue),pred),'Doğrulama log MAE':mean_absolute_error(np.log1p(valid.revenue),pred)})
display(pd.DataFrame(leak_scores))
display(Markdown(f'Sızıntılı alanlarla iç doğrulama log R² farkı **{leak_scores[1]["Doğrulama log R²"]-leak_scores[0]["Doğrulama log R²"]:.3f}**. Oy/popülerlik eklenince Ridge ile log R² artışı küçüktür; bütçe hasılatın büyük kısmını zaten açıklıyor. Bu yorum nedensel değildir. Bu alanlar vizyon öncesi bilinemediği için yine de kullanılmaz; model final seçime dahil edilmez.'))
''')
md('## 8. Doğrulama ve ayarlama\n\nEğitim kümesinde beş kat CV ile ortalama log RMSE karşılaştırılır. Testten bağımsız en iyi model ailesine 20 adaylı RandomizedSearchCV uygulanır. Ablation her model için aynı katlarda raporlanır. En iyi CV sonucu ayarlama sürecinde seçildiği için iyimser olabilir; final test ayrı değerlendirmedir.')
code('''results = []
for group, features in [('Temel',basic),('Zengin',enriched)]:
    for name, model in models.items():
        scores = -cross_val_score(pipeline(clone(model),features),train[features],ytrain,cv=cv,scoring='neg_root_mean_squared_error',n_jobs=1)
        results.append({'Grup':group,'Model':name,'CV log RMSE':scores.mean(),'Kat std':scores.std()})
        print(group,name,round(scores.mean(),4),flush=True)
cvtable = pd.DataFrame(results)
display(cvtable.sort_values('CV log RMSE'))
ablation = cvtable.pivot(index='Model',columns='Grup',values='CV log RMSE')
ablation['Temel - Zengin (pozitif iyileşme)'] = ablation.Temel-ablation.Zengin
display(ablation)
# Nihai aile zengin ön-vizyon modelleri arasından seçilir; baseline seçilmez.
best_name = cvtable.query("Grup == 'Zengin' and Model != 'Dummy'").sort_values('CV log RMSE').iloc[0]['Model']
spaces = {
 'LinearRegression': {'model__fit_intercept':[True,False], 'model__positive':[True,False], 'pre__numeric__imputer__strategy':['mean','median'], 'pre__numeric__scaler__with_std':[True,False], 'pre__numeric__scaler__with_mean':[True,False]},
 'Ridge': {'model__alpha':np.logspace(-3,4,40), 'model__fit_intercept':[True,False]},
 'RandomForest': {'model__n_estimators':[80,120,160], 'model__max_depth':[8,14,20,None], 'model__min_samples_leaf':[2,4,8,16], 'model__max_features':[.6,1.]},
 'GradientBoosting': {'model__n_estimators':[80,120,180], 'model__learning_rate':[.025,.05,.1], 'model__max_depth':[2,3,4], 'model__min_samples_leaf':[5,15,30], 'model__subsample':[.8,1.]}
}
search = RandomizedSearchCV(pipeline(clone(models[best_name]),enriched),spaces[best_name],n_iter=20,cv=cv,scoring='neg_root_mean_squared_error',random_state=SEED,n_jobs=1,refit=True)
search.fit(train[enriched],ytrain)
best = search.best_estimator_
print('Seçilen:',best_name,'CV log RMSE:',-search.best_score_,'Parametreler:',search.best_params_)
display(pd.DataFrame(search.cv_results_)[['params','mean_test_score','std_test_score','rank_test_score']].sort_values('rank_test_score'))
display(Markdown(f'En iyi zengin model ailesi **{best_name}**. Aynı ailenin temel–zengin CV log RMSE farkı **{ablation.loc[best_name].iloc[2]:.4f}**.'))
''')
md('### Eğitim büyüklüğü ve yaklaşık tahmin aralığı\n\nÖğrenme eğrisi sadece eğitim kümesindeki CV ile hesaplanır. %80 tahmin aralığı eğitimdeki kat dışı mutlak log artıklarının %80 yüzdeliğine dayanır. Bu, değişen hata varyansını modellemez; model seçimi aynı eğitimde yapıldığından tam conformal kapsama garantisi yoktur. Test kapsamı yalnız finalde ölçülür.')
code('''sizes, learning_train, learning_valid = learning_curve(best,train[enriched],ytrain,cv=cv,train_sizes=[.2,.4,.6,.8,1.],scoring='neg_root_mean_squared_error',n_jobs=1,shuffle=True,random_state=SEED)
plt.plot(sizes,-learning_train.mean(axis=1),'o-',label='Eğitim'); plt.plot(sizes,-learning_valid.mean(axis=1),'o-',label='CV doğrulama')
plt.xlabel('Eğitim satır sayısı'); plt.ylabel('Log RMSE'); plt.title('Öğrenme eğrisi'); plt.legend(); plt.show()
display(Markdown(f'CV log RMSE en küçük eğitim boyutunda **{-learning_valid.mean(axis=1)[0]:.3f}**, en büyük boyutta **{-learning_valid.mean(axis=1)[-1]:.3f}**.'))
oof = cross_val_predict(best,train[enriched],ytrain,cv=cv,n_jobs=1)
q80 = np.quantile(np.abs(ytrain-oof),.8)
''')
md('### Final test değerlendirmesi ve bootstrap %95 güven aralıkları\n\nArtık model/özellik/parametre değiştirilmeyecektir. Log tahminler fiziksel alt sınır olan sıfıra kırpılır; aynı kural tüm metriklere uygulanır. Dolar dönüşümü koşullu ortalamayı garanti etmez ve log dönüşümü yanlılığı içerebilir. Bootstrap 1.000 kez test satırlarını tekrar örnekler; yeniden eğitim belirsizliğini veya seri içi bağımlılığı kapsamaz. Permutation importance final testte açıklama içindir, yeniden özellik seçmek için kullanılmaz.')
code('''ytest = np.log1p(test.revenue.to_numpy())
predlog = np.maximum(best.predict(test[enriched]),0)
predusd = np.expm1(predlog); trueusd = test.revenue.to_numpy()
def metrics(y,p):
    return {'MAE':mean_absolute_error(y,p),'RMSE':np.sqrt(mean_squared_error(y,p)),'R²':r2_score(y,p)}
finalmetrics = pd.DataFrame({'Log':metrics(ytest,predlog),'USD':metrics(trueusd,predusd)}).T
display(finalmetrics)
boot = []
for i in range(1000):
    idx = rng.integers(0,len(test),len(test))
    for scale,y,p in [('Log',ytest,predlog),('USD',trueusd,predusd)]:
        boot.append({'Ölçek':scale,'R²':r2_score(y[idx],p[idx]),'MAE':mean_absolute_error(y[idx],p[idx])})
boot = pd.DataFrame(boot)
intervals = boot.groupby('Ölçek')[['R²','MAE']].quantile([.025,.975]); display(intervals)
for scale in ['Log','USD']:
    low = intervals.loc[(scale,.025)]; high = intervals.loc[(scale,.975)]
    display(Markdown(f'{scale} ölçeğinde test R² %95 GA **[{low["R²"]:.3f}, {high["R²"]:.3f}]**; MAE %95 GA **[{low["MAE"]:,.3f}, {high["MAE"]:,.3f}]**.'))
fig,ax=plt.subplots(1,2,figsize=(12,4))
ax[0].scatter(ytest,predlog,alpha=.3); lim=[min(ytest.min(),predlog.min()),max(ytest.max(),predlog.max())]; ax[0].plot(lim,lim,'r--'); ax[0].set(xlabel='Gerçek log hasılat',ylabel='Tahmin log hasılat',title='Gerçek ve tahmin')
ax[1].scatter(predlog,ytest-predlog,alpha=.3); ax[1].axhline(0,color='r'); ax[1].set(xlabel='Tahmin log hasılat',ylabel='Artık (gerçek − tahmin)',title='Test artıkları'); plt.tight_layout(); plt.show()
display(Markdown(f'Testte ortalama log artık **{np.mean(ytest-predlog):.3f}**; pozitif değer eksik tahmine işaret eder.'))
importance = permutation_importance(best,test[enriched],ytest,n_repeats=8,random_state=SEED,scoring='neg_root_mean_squared_error',n_jobs=1)
imp = pd.DataFrame({'Özellik':enriched,'RMSE artışı':importance.importances_mean,'Std':importance.importances_std}).sort_values('RMSE artışı',ascending=False)
display(imp)
imp.sort_values('RMSE artışı').plot.barh(x='Özellik',y='RMSE artışı',xerr='Std',legend=False,figsize=(9,6)); plt.xlabel('Karıştırma sonrası log RMSE artışı'); plt.title('Permutation importance'); plt.show()
display(Markdown('En yüksek üç önem: **'+', '.join(imp.head(3)['Özellik'])+'**. İlişkili özellikler önemi paylaşabilir; önem nedensel değildir.'))
lower = np.expm1(np.maximum(predlog-q80,0)); upper = np.expm1(predlog+q80)
coverage = np.mean((trueusd>=lower)&(trueusd<=upper))
errors = test[['id','original_title','budget','revenue','is_franchise']].copy()
errors['Tahmin USD']=predusd; errors['Alt %80']=lower; errors['Üst %80']=upper
errors['Mutlak hata USD']=np.abs(trueusd-predusd)
errors['Olası açıklama'] = np.where(errors.revenue < errors.budget,'Hasılat bütçeden düşük: başarısız vizyon olasılığı',np.where(errors.revenue>predusd,'Beklenenden güçlü talep; pazarlama/dağıtım bilgisi yok','Beklenenden zayıf talep; dağıtım bilgisi yok'))
display(errors.nlargest(10,'Mutlak hata USD'))
display(Markdown(f'Yaklaşık %80 aralığın test kapsamı **%{100*coverage:.1f}**; ortalama genişlik **{np.mean(upper-lower):,.0f} USD**. Hata açıklamaları doğrulanmış nedenler değil, gözlenen değerlere dayalı hipotezlerdir.'))
''')
md('## 9. Etik, önyargı ve sınırlılıklar\n\nBağımsız ve yerel filmlere düşük tahmin verilmesi finansmana erişimi haksız biçimde zorlaştırabilir. ABD/İngilizce ağırlığı, bütçesi bilinmeyen küçük filmlerin dışlanması ve revenue sıralamasıyla sıfır sayfasında durma seçilim yanlılığı yaratır. Nominal USD kullanılır, enflasyon/kur düzeltmesi yapılmaz. Oylar ve popülerlik vizyon öncesinde erişilemez. Oyuncu/ekip sayıları, bütçe ve seri bilgileri TMDB üzerinde zamanla güncellenebilir; tarihsel bir vizyon öncesi anlık görüntü yoktur. Sonuç bu nedenle tam anlamıyla ileriye dönük bir simülasyon değildir.\n\nRastgele bölme aynı serinin filmlerini iki kümeye koyabilir; geleceğe genelleme için zaman ve seri grubu bazlı dış doğrulama gerekir. Gişe hasılatı kâr değildir; pazarlama, dağıtım ve salon payları yoktur. Model tek başına yatırım onayı, kredi reddi veya yerel yapımları elemek için kullanılmamalıdır.')
code('''display(Markdown(f'Eğitimde İngilizce oranı **%{100*train.original_language.eq("en").mean():.1f}**, ABD yapımı oranı **%{100*train.is_us_production.mean():.1f}**. Bu oranlar temsil sınırlılıklarını değerlendirirken dikkate alınmalıdır.'))''')
md('## 10. Sonuç ve öneriler\n\nAşağıdaki sonuçlar doğrudan son hesaplamalardan üretilir. Karar verici tahmini, bütçe ve dağıtım uzmanlarının değerlendirmesiyle birlikte bir risk göstergesi olarak kullanmalıdır. Gelecek çalışma: enflasyona göre düzeltme, pazarlama/dağıtım verisi, tarihsel anlık görüntüler ve zaman/seri gruplu doğrulama.')
code('''elapsed = time.perf_counter()-START
delta = float(ablation.loc[best_name,'Temel - Zengin (pozitif iyileşme)'])
summary = {'ham_satir':len(raw),'son_satir':len(df),'egitim_satir':len(train),'test_satir':len(test),'en_iyi_model':best_name,'test_metrikleri':finalmetrics.to_dict(orient='index'),'ablation_log_rmse_farki':delta,'calisma_suresi_saniye':elapsed,'onemli_uc_ozellik':imp.head(3)['Özellik'].tolist(),'aralik_kapsami':coverage}
display(Markdown(f"Sorunun yanıtı: {best_name}, ayrılmış testte log R²={finalmetrics.loc['Log','R²']:.3f} ve dolar MAE={finalmetrics.loc['USD','MAE']:,.0f} USD sağladı. Üç bulgu: (1) test dolar RMSE={finalmetrics.loc['USD','RMSE']:,.0f} USD; (2) zengin özelliklerin CV log RMSE kazancı={delta:.4f}; (3) en önemli girdiler {', '.join(imp.head(3)['Özellik'])}. Hata düzeyi ve temsil sınırlılıkları nedeniyle tahmin tek başına yatırım kararı için yeterli değildir."))
print('Toplam analiz çalışma süresi (saniye):',round(elapsed,2))
Path('data/notebook_results.json').parent.mkdir(exist_ok=True)
Path('data/notebook_results.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
''')
md('## 11. Kaynaklar\n\n- [TMDB](https://www.themoviedb.org/), [API Terms of Use](https://www.themoviedb.org/api-terms-of-use), [API atıf bilgisi](https://developer.themoviedb.org/docs/faq). This product uses the TMDB API but is not endorsed or certified by TMDB.\n- [pandas](https://pandas.pydata.org/docs/), [NumPy](https://numpy.org/doc/), [matplotlib](https://matplotlib.org/stable/), [seaborn](https://seaborn.pydata.org/), [SciPy](https://docs.scipy.org/doc/scipy/).\n- [scikit-learn: veri sızıntısı ve Pipeline](https://scikit-learn.org/stable/common_pitfalls.html), [model değerlendirme](https://scikit-learn.org/stable/modules/model_evaluation.html), [permutation importance](https://scikit-learn.org/stable/modules/permutation_importance.html).\n\nAnaliz kodu bu proje için yazılmıştır; Pipeline/CV kullanımı scikit-learn belgelerindeki API düzenini izler. Notebook üretimi ve dışa aktarımı için nbformat/nbconvert kullanılır; analiz hücreleri pandas, NumPy, matplotlib, seaborn, SciPy, scikit-learn kullanır. IPython yalnızca çıktı sunar.')
md('## 12. Katkı tablosu\n\n| Üye | Öğrenci no | Sorumlu olduğu bölümler |\n|---|---|---|\n| İhsan Enes Çelebi | 24120205007 | Problem tanımı, veri toplama, veriyi tanıma, veri temizleme |\n| Deniz Demirtaş | 24120205060 | Keşifsel analiz, istatistiksel çıkarım, etik ve sınırlılıklar |\n| Mehmet Emin Utkucu | 24120205071 | Modelleme, doğrulama ve ayarlama, sonuç ve öneriler |\n\nHer üye projenin tüm aşamalarını bilmekte ve açıklayabilmektedir.')
md('## 13. Yapay zekâ kullanım beyanı\n\n| Araç | Hangi bölümde | Ne için |\n|---|---|---|\n| Codex | Problem tanımı / veri toplama | TMDB toplama kodunun (collect_tmdb.py) yazılması ve çalıştırılması |\n| Codex | Veriyi tanıma, veri temizleme | Sütun sözlüğü, temizleme kodu ve denetim tablosunun taslağı |\n| Codex | Keşifsel analiz, istatistiksel çıkarım | Grafik ve test kodunun, yorum cümlelerinin taslağı |\n| Codex | Modelleme, doğrulama ve ayarlama | Pipeline, modeller, çapraz doğrulama, RandomizedSearchCV, ablation, sızıntı deneyi ve test değerlendirme kodunun yazılması |\n| Claude (Anthropic) | Proje planı, model ve sonuçların gözden geçirilmesi | Proje yapısının planlanması, notebook çıktılarının kontrolü, sunum planı |\n\nKod ve metin yapay zekâ ile taslaklanmış, grup üyeleri tarafından gözden geçirilmiş ve doğrulanmıştır; sonuçlardan grup sorumludur.')
nb = nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.12'}})
nbf.write(nb,'BIL361_Grup03_Notebook.ipynb')
print('Notebook oluşturuldu:',len(cells),'hücre')
