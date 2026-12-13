from datetime import date
from pathlib import Path
import json, re, unicodedata
from urllib.request import urlopen, Request
from io import BytesIO
from pypdf import PdfReader
root=Path(__file__).resolve().parent/'rates'; root.mkdir(exist_ok=True)
today=date.today(); failures=[]
for offset in range(-11,2):
 n=today.year*12+today.month-1+offset; month=f'{n//12:04d}-{n%12+1:02d}'
 url='https://energy.rakuten.co.jp/electricity/fee/market_linked/pdf/'+month.replace('-','')+'.pdf'
 try:
  with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as f: raw=f.read(5000000)
  txt=unicodedata.normalize('NFKC','\n'.join(p.extract_text() or '' for p in PdfReader(BytesIO(raw)).pages)).replace('−','-').replace('▲','-')
  m=re.search(r'東京電力パワーグリッド株式会社の供給区域\s*([+-]?\s*\d+(?:\.\d+)?)\s*円\s*/\s*kWh',txt)
  if not m: raise ValueError('row not found')
  rate=float(m[1].replace(' ','')); assert abs(rate)<=100
  (root/(month+'.json')).write_text(json.dumps(dict(month=month,rate=rate,source=url,checked=str(today))))
 except Exception as e: failures.append(month); print(month, str(e))
if failures: raise SystemExit('Unverified months: '+', '.join(failures))
