import os,sqlite3,json,csv,io
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
DB=os.environ.get('DATABASE','/data/ams-autospool.sqlite')
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  path=urlsplit(self.path).path
  try:
   if path=='/': data=Path(__file__).with_name('index.html').read_bytes(); typ='text/html; charset=utf-8'
   elif path in ('/api/history','/export.csv'):
    with sqlite3.connect(Path(DB).as_uri()+'?mode=ro',uri=True,timeout=5) as conn:
     conn.row_factory=sqlite3.Row
     rows=[dict(r) for r in conn.execute('SELECT * FROM spool_bookings ORDER BY recorded_at_utc DESC')]
    for row in rows:
     parts=row['filament'].split()
     if len(parts)>=2 and parts[0].casefold()==parts[1].casefold():
      row['filament']=' '.join(parts[1:])
    if path=='/api/history': data=json.dumps(rows).encode(); typ='application/json'
    else:
     out=io.StringIO(); fields=['fingerprint','spool_id','recorded_at_utc','print_name','print_result','filament','print_weight','used_weight','remaining_weight']; w=csv.DictWriter(out,fieldnames=fields); w.writeheader(); w.writerows(rows); data=out.getvalue().encode(); typ='text/csv; charset=utf-8'
   else: self.send_error(404); return
   self.send_response(200); self.send_header('Content-Type',typ); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(data)
  except Exception as e: self.send_error(503,'Database or application unavailable'); print(str(e),flush=True)
ThreadingHTTPServer(('0.0.0.0',8080),Handler).serve_forever()
