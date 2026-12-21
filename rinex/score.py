from pathlib import Path
import pandas as pd
import json
out = Path('precision_run')
s = pd.read_csv(out/'solution.csv',parse_dates=['gpst'])
d = pd.read_csv('derived/comparison_5min.csv',parse_dates=['gpst']).merge(
    s,on='gpst',how='left',validate='1:1')
d = d[d.eligible & d.sigma.between(.01,20) & (d.ns>=5) & (d.tight>d.zhd_mm)].copy()
assert len(d)==789 and not d[['ngl_ztd_mm','ngl_pwv_mm']].isna().any().any()
d['wet'] = (d.tight-d.zhd_mm)*1e8/(1000*461.495*(22.1+373900/d.tm_k))

def metrics(g):
    def score(x,y):
        e = x-y
        return dict(rmse=round((e.pow(2).mean())**.5,4),bias=round(e.mean(),4),
                    mae=round(e.abs().mean(),4),sd=round(x.std(),3),ref_sd=round(y.std(),3))
    return dict(n=len(g),base=score(g.ztd_mm,g.ngl_ztd_mm),tight=score(g.tight,g.ngl_ztd_mm),
                oldPWV=score(g.pwv_mm,g.ngl_pwv_mm),pwv=score(g.wet,g.ngl_pwv_mm))
result = {'all':metrics(d),'dev':metrics(d[d.doy<302]),'days':[]}
for day,g in d.groupby('doy'):
    result['days'].append(dict(day=int(day),**metrics(g),
        time=g.gpst.dt.strftime('%H:%M').tolist(),original=g.ztd_mm.round(1).tolist(),
        filtered=g.tight.round(1).tolist()))
    print(day, metrics(g)['tight'])
print(result['all'])
(out/'precision.json').write_text(json.dumps(result,allow_nan=False))
