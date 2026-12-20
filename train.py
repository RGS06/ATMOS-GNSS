"""Offline, fixed-split retrospective experiment. No network or serialized model loading."""
import os,sys,joblib

def save(model,name):
    if '--save-models' in sys.argv:
        folder=P/'local_models'
        folder.mkdir(exist_ok=True)
        joblib.dump(model,folder/(name+'.joblib'))
os.environ['OMP_NUM_THREADS']='3'
from pathlib import Path
import numpy as np,pandas as pd,json
from sklearn.ensemble import HistGradientBoostingRegressor as R, HistGradientBoostingClassifier as C
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,r2_score
P=Path(__file__).resolve().parent
D=P/'results'
D.mkdir(exist_ok=True)
site='site_code'
t='timestamp_utc'
u='pwv_india_mm'
d=pd.read_csv(P/'hourly.csv.gz',parse_dates=[t]).merge(pd.read_csv(P/'sites.csv'),on=site,validate='m:1').sort_values([site,t]).reset_index(drop=True)
assert d.groupby(site)[t].diff().dropna().eq(pd.Timedelta('1h')).all()
d['issue']=d[t]+pd.Timedelta('1h')
year=d.issue.dt.year
obs=d.ztd_mm.notna()
cal=obs & (year==2024)
test=obs & (year==2026)
ts=d.temperature_2m+273.15
wet=d.ztd_mm-2.2768*d.surface_pressure/(1-.00266*np.cos(np.deg2rad(2*d.lat))-.00000028*d.elev_m)
assert wet[obs].gt(0).all()
def convert(tm):
    return wet*1e8/(1000*461.495*(22.1+373900/tm))
def fit_tm(mask):
    return np.polyfit(ts[mask],d.tm_k[mask],1)
coef=fit_tm(cal)
d[u]=convert(np.polyval(coef,ts))
def score(y,p):
    e=np.array(p)-np.array(y)
    return dict(n=len(e),rmse=float(np.mean(e**2)**.5),mae=float(abs(e).mean()),bias=float(e.mean()),r2=float(r2_score(y,p)))
metrics=dict(calibration_slope_intercept=coef.tolist(),calibration_n=int(cal.sum()),regional=score(d.pwv_mm[test],d.loc[test,u]),bevis=score(d.pwv_mm[test],convert(70.2+.72*ts)[test]))
for k,x,period in [('clock',d.issue.dt.hour,24),('season',d.issue.dt.dayofyear,365.25)]:
    for f in [np.sin,np.cos]:
        d[k+f.__name__]=f(2*np.pi*x/period)
met=['temperature_2m','surface_pressure','relative_humidity_2m','dew_point_2m','cloud_cover','lat','lon','clocksin','clockcos','seasonsin','seasoncos']
gn=[u]
g=d.groupby(site)
for h in (1,3,6,12,24):
    key='lag'+str(h)
    d[key]=g[u].shift(h)
    gn.append(key)
    if h<=6:
        d['delta'+str(h)]=d[u]-d[key]
        gn.append('delta'+str(h))
# Hourly grid retains empty observations. No shift can skip a gap.
history=g[u].transform(lambda x:x.rolling(25,min_periods=25).mean()).notna()
def model(cls=R):
    return cls(max_iter=160,max_depth=6,learning_rate=.07,early_stopping=False,random_state=42)
def split(valid,h):
    end=d.issue+pd.Timedelta(hours=h)
    a=valid&(year==2025)&(end.dt.year==2025)
    b=valid&(year==2026)&(end.dt.year==2026)
    assert end[a].max()<d.issue[b].min() and d.issue[cal].max()<d.issue[a].min()
    assert d.loc[a|b,met+gn].notna().all().all()
    return a,b
metrics['features']=dict(weather=met,additional=gn)
metrics['forecast']={}
for h in (1,3,6):
    target=g[u].shift(-h)
    a,b=split(history & g[u].transform(lambda x:x.rolling(h).mean().shift(-h)).notna(),h)
    m=model().fit(d.loc[a,met+gn],target[a])
    save(m,'pwv_'+str(h))
    pred=m.predict(d.loc[b,met+gn])
    d.loc[b,'forecast_'+str(h)]=pred
    d.loc[b,'actual_'+str(h)]=target[b]
    metrics['forecast'][h]=dict(train=int(a.sum()),ai=score(target[b],pred),persistence=score(target[b],d.loc[b,u]))
# Rain timestamp is interval end. Issue t+1, first future interval ends t+2.
rain=sum(g.precipitation.shift(-k) for k in range(2,8))
a,b=split(history & rain.notna(),6)
y=rain.ge(2).where(rain.notna())
metrics['rain']=dict(train=int(a.sum()),test=int(b.sum()),rate=float(y[b].mean()))
for name,cols in [('weather',met),('regional',met+gn)]:
    m=model(C).fit(d.loc[a,cols],y[a].astype(int))
    save(m,'rain_'+name)
    pred=m.predict_proba(d.loc[b,cols])[:,1]
    truth=y[b].astype(int)
    metrics['rain'][name]=dict(auc=float(roc_auc_score(truth,pred)),ap=float(average_precision_score(truth,pred)),brier=float(brier_score_loss(truth,pred)))
    d.loc[b,'rain_'+name]=pred
d.loc[b,'rain_mm']=rain[b]
d.loc[test,[site,'issue',u,'forecast_1','actual_1','forecast_3','actual_3','forecast_6','actual_6','rain_regional','rain_weather','rain_mm']].to_csv(D/'replay.csv.gz',index=False)
train=obs&(year==2025)
sp=model().fit(d.loc[train,met],d.loc[train,u])
save(sp,'spatial')
metrics['seen']=score(d.loc[test,u],sp.predict(d.loc[test,met]))
metrics['loso']={}
pairs=[]
for c in sorted(d.loc[obs,site].unique()):
    other=d[site]!=c
    target=convert(np.polyval(fit_tm(cal&other),ts))
    a=train&other
    b=test&~other
    m=model().fit(d.loc[a,met],target[a])
    pred=m.predict(d.loc[b,met])
    metrics['loso'][c]=score(target[b],pred)
    pairs.append(np.column_stack([target[b],pred]))
metrics['unseen']=score(*np.vstack(pairs).T)
r=d[d.elev_m.isna()].copy()
r['estimated_pwv_mm']=sp.predict(r[met])
r[[site,t,'estimated_pwv_mm']].to_csv(D/'estimated.csv.gz',index=False)
features=[]
for c,v in r.groupby(site):
    features.append(dict(type='Feature',geometry=dict(type='Point',coordinates=[v.lon.iloc[0],v.lat.iloc[0]]),properties=dict(site=c,source='Weather model estimate',mean_mm=float(v.estimated_pwv_mm.mean()))))
(D/'sites.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features)))
summary=d[obs].groupby([site,d[t].dt.strftime('%Y-%m').rename('month')])[u].agg(['count','mean','std']).reset_index()
summary['coverage']=summary['count']/(pd.to_datetime(summary.month).dt.days_in_month*24)
summary.to_csv(D/'monthly.csv',index=False)
(D/'metrics.json').write_text(json.dumps(metrics,indent=2,allow_nan=False))
print('Completed',metrics['rain'],metrics['unseen'])

