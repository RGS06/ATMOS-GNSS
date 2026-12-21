"""ATMOS-GNSS Observatory. Loopback only. No arbitrary filesystem routes."""
import csv, gzip, json, io, webbrowser, sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from plotly.offline import get_plotlyjs
from collections import defaultdict
from urllib.parse import urlsplit
P=Path(__file__).resolve().parent
R=P.parent/'results'
PORT=8765
def rows(path):
    with (gzip.open if path.suffix=='.gz' else open)(path,'rt',encoding='utf8') as f:
        yield from csv.DictReader(f)
files={}
def add(name,mime,data):
    files['/'+name]=(mime,data.encode() if isinstance(data,str) else data)
def payload(name,data):
    add(name+'.json','application/json',json.dumps(data,separators=(',',':'),allow_nan=False))
add('plotly.js','text/javascript',get_plotlyjs())
payload('stations',list(rows(P.parent/'sites.csv')))
payload('monthly',list(rows(R/'monthly.csv')))
replay=defaultdict(list)
for row in rows(R/'replay.csv.gz'):
    code=row.pop('site_code')
    ts=row.pop('issue')
    replay[code].append(dict(time=ts,**{k:float(v) if v else None for k,v in row.items()}))
for c,rr in replay.items():payload(c,rr)
avg=defaultdict(lambda:defaultdict(list))
for row in rows(R/'estimated.csv.gz'):
    avg[row['timestamp_utc'][:7]][row['site_code']].append(float(row['estimated_pwv_mm']))
payload('regions',{t:{k:sum(v)/len(v) for k,v in group.items()} for t,group in avg.items()})
for name in ['replay.csv','estimated.csv','metrics.json','monthly.csv','sites.geojson']:
    data=gzip.decompress((R/(name+'.gz')).read_bytes()) if name in ('replay.csv','estimated.csv') else (R/name).read_bytes()
    add(name,'text/csv' if name.endswith('.csv') else 'application/json',data)
assets={'/precision.json':('precision.json','application/json'),'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/style.css':('style.css','text/css'),'/terrain.png':('terrain.png','image/png')}
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path).path
        if self.headers.get('Host') not in [f'localhost:{PORT}',f'127.0.0.1:{PORT}']:
            return self.send_error(403)
        if path in assets:
            name,mime=assets[path]
            body=(P/name).read_bytes()
        elif path in files:
            mime,body=files[path]
        else:return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-cache')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    if '--quiet' not in sys.argv:webbrowser.open(f'http://127.0.0.1:{PORT}/')
    server.serve_forever()

