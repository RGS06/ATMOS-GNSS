from pathlib import Path
import numpy as np,pandas as pd,json
P=Path(__file__).resolve().parent
d=pd.read_csv(P/'hourly.csv.gz',parse_dates=['timestamp_utc'])
r=pd.read_csv(P/'results/replay.csv.gz',parse_dates=['issue'])
m=json.loads((P/'results/metrics.json').read_text())
assert not d.duplicated(['site_code','timestamp_utc']).any()
assert not r.duplicated(['site_code','issue']).any()
assert r.issue.dt.year.eq(2026).all() and len(r)==m['regional']['n']
assert 'pwv_india_mm' in m['features']['additional']
for site,v in r.groupby('site_code'):
    w=d[d.site_code==site].set_index('timestamp_utc').sort_index()
    z=w.ztd_mm
    assert w.pwv_mm.loc[v.issue-pd.Timedelta("1h")].notna().all()
    for h in (1,3,6):
        pred=v['forecast_'+str(h)].notna()
        q=v.issue[pred]
        for k in range(-25,h):
            assert z.loc[q+pd.Timedelta(hours=k)].notna().all()
        assert np.allclose(v.loc[pred,'actual_'+str(h)],v.set_index('issue').pwv_india_mm.loc[q+pd.Timedelta(hours=h)])
    a=v.dropna(subset=['rain_regional'])
    totals=np.sum([w.precipitation.loc[a.issue+pd.Timedelta(hours=k)].values for k in range(1,7)],axis=0)
    assert np.allclose(totals,a.rain_mm)
for k,stats in m['forecast'].items():
    a=r.dropna(subset=['forecast_'+k])
    assert len(a)==stats['ai']['n']
    for field,key in [('forecast_'+k,'ai'),('pwv_india_mm','persistence')]:
        assert np.isclose(((a[field]-a['actual_'+k])**2).mean()**.5,stats[key]['rmse'])
print('Verified hourly keys, histories, forecast and rainfall targets, and RMSE.')

