from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from urllib.request import urlopen, Request
from pathlib import Path
from io import BytesIO
import re,json,os,unicodedata
from pypdf import PdfReader
os.chdir(Path(__file__).resolve().parent)
class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  u=urlparse(self.path)
  if u.path!='/api/market': return super().do_GET()
  try:
   month=parse_qs(u.query)['month'][0]
   if not re.fullmatch(r'20\d\d-(0[1-9]|1[0-2])',month): raise ValueError()
   url='https://energy.rakuten.co.jp/electricity/fee/market_linked/pdf/'+month.replace('-','')+'.pdf'
   with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=15) as f: data=f.read(5000000)
   txt='\n'.join(p.extract_text() or '' for p in PdfReader(BytesIO(data)).pages)
   txt=unicodedata.normalize('NFKC',txt).replace('−','-').replace('▲','-')
   m=re.search(r'東京電力パワーグリッド株式会社の供給区域\s*([+-]?\s*\d+(?:\.\d+)?)\s*円\s*/\s*kWh',txt)
   if not m: raise ValueError('東京エリアの単価を特定できません')
   body=json.dumps({'rate':float(m[1].replace(' ','')),'source':url,'month':month}).encode();self.send_response(200)
  except Exception:
   body=b'{"error":"source unavailable or format changed"}';self.send_response(502)
  self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
if __name__=='__main__': ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
