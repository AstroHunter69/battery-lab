"""Local-only GUI server. Run python server.py then open localhost:8765."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import io,json,traceback,csv
import numpy as np
import pandas as pd
from model import *
ROOT=Path(__file__).parent
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ('/','/index.html'):
            self.send_error(404); return
        b=(ROOT/'index.html').read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        try:
            size=int(self.headers.get('Content-Length',0))
            if size>5_000_000: raise ValueError('Maximum request size: 5 MB')
            q=json.loads(self.rfile.read(size))
            if self.path=='/api/eis':
                f,z=read_eis(io.StringIO(q['csv']),q.get('negative',False)) if q.get('csv') else synthetic(noise=float(q.get('noise',.003)))
                p,m=fit(f,z,int(q.get('n',2)),q.get('inductance',True),q.get('weighting','relative'))
                pred=impedance(f,p)
                out={'f':f.tolist(),'real':z.real.tolist(),'imag':z.imag.tolist(),'fit_real':pred.real.tolist(),'fit_imag':pred.imag.tolist(),'parameters':p,'metrics':m}
            elif self.path=='/api/time':
                p=q['parameters']; ocv=float(q.get('ocv',3.7))
                if q.get('csv'):
                    d=pd.read_csv(io.StringIO(q['csv']))
                    t=d['time_s'].to_numpy(float); cur=d['current_a'].to_numpy(float)
                    measured=d['voltage_v'].to_numpy(float) if 'voltage_v' in d else None
                    if measured is not None and not np.isfinite(measured).all(): raise ValueError('Voltage must be finite.')
                else:
                    t=np.linspace(0,120,1201); cur=np.where(((t>=10)&(t<40))|((t>=60)&(t<90)),2.,0.)
                    measured=simulate(t,cur,TRUTH,ocv)+np.random.default_rng(9).normal(0,.001,len(t))
                v=simulate(t,cur,p,ocv)
                out={'t':t.tolist(),'current':cur.tolist(),'voltage':v.tolist(),'measured':measured.tolist() if measured is not None else None,'metrics':metrics(measured,v) if measured is not None else {}}
            else: raise ValueError('Unknown endpoint')
            b=json.dumps(out,allow_nan=False).encode(); self.send_response(200)
        except Exception as e:
            b=json.dumps({'error':str(e)}).encode(); self.send_response(400)
        self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(b)
if __name__=='__main__':
    print('Battery Lab: http://127.0.0.1:8765 (Ctrl+C to stop)',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
