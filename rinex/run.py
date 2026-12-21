"""Run inside the prepared IISC pilot directory. Requires pandas and RTKLIB EX 2.5.1."""
from datetime import datetime, timedelta
from pathlib import Path
import json
import subprocess
import pandas as pd

out = Path('precision_run')
out.mkdir(exist_ok=False)
config = Path('static.conf').read_text()
assert config.count('0.0001') == 1
(out/'tight.conf').write_text(config.replace('0.0001', '0.000001'))
rows = []
for day in range(300, 303):
    pos = out/f'{day}.pos'
    subprocess.run([str(Path('rnx2rtkp.exe').resolve()), '-k', str(out/'tight.conf'),
                    '-o', str(pos), *[f'{day}.{e}' for e in ('obs','nav','sp3','clk')]],
                   check=True, stderr=subprocess.DEVNULL)
    counts = {}
    for line in pos.read_text().splitlines():
        if line.startswith('%') or not line.strip():
            continue
        d,h,x,y,z,q,ns,*_ = line.split()
        if q == '6':
            counts[datetime.strptime(d+' '+h,'%Y/%m/%d %H:%M:%S.%f')] = int(ns)
    for line in Path(str(pos)+'.stat').read_text().splitlines():
        if not line.startswith('$TROP,'):
            continue
        _,week,sec,q,rcv,z,sig = line.split(',')[:7]
        t = datetime(1980,1,6)+timedelta(weeks=int(week),seconds=float(sec))
        if q == '6' and rcv == '1' and t in counts:
            rows.append([t, float(z)*1000, float(sig)*1000, counts[t]])
s = pd.DataFrame(rows,columns=['gpst','tight','sigma','ns'])
s.to_csv(out/'solution.csv',index=False)
