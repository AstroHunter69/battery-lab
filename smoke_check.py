"""Exercise API handlers without opening a socket (restricted environments)."""
import io,json
from server import Handler

def request(path,data):
    h=Handler.__new__(Handler);raw=json.dumps(data).encode()
    h.path=path;h.headers={'Content-Length':str(len(raw))};h.rfile=io.BytesIO(raw);h.wfile=io.BytesIO()
    codes=[];h.send_response=lambda c:codes.append(c);h.send_header=lambda *a:None;h.end_headers=lambda:None
    h.do_POST();result=json.loads(h.wfile.getvalue())
    assert codes==[200],result
    return result
if __name__=='__main__':
    d=request('/api/eis',{'n':2,'inductance':True})
    v=request('/api/time',{'parameters':d['parameters']})
    assert len(v['t'])==1201
    print(json.dumps({'eis':d['metrics'],'time':v['metrics']},indent=2))
