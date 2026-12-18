"""Local-only experimental browser interface. Do not expose to the internet."""
import argparse
import html
import secrets
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from campaign import Session
from adapter import ChatAdapter
from framework import load_framework
from game import Game

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--campaign',required=True)
    p.add_argument('--framework',required=True)
    p.add_argument('--model',required=True)
    p.add_argument('--endpoint',default='http://localhost:11434/v1')
    p.add_argument('--key-env')
    p.add_argument('--srd-index',help='Path to the verified French SRD SQLite index')
    p.add_argument('--port',type=int,default=8765)
    args=p.parse_args()
    framework=load_framework(args.framework)
    adapter=ChatAdapter(args.endpoint,args.model,args.key_env)
    token=secrets.token_urlsafe(32)
    session=Session(args.campaign)
    game=Game(session,adapter,framework,srd_index=args.srd_index)
    class Handler(BaseHTTPRequestHandler):
        def page(self,error=''):
            rows=[]
            for e in session.events.history():
                if e['kind'] in ('player','gm'):
                    label='Vous' if e['kind']=='player' else 'MJ'
                    rows.append('<article><b>'+label+'</b><p>'+html.escape(e['payload']['text'])+'</p></article>')
            body='''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>JDR Solo Lab</title><style>body{max-width:760px;margin:auto;padding:20px;background:#171c24;color:#eee;font:18px system-ui}article{padding:12px;margin:12px 0;background:#252e3b;border-radius:8px}p{white-space:pre-wrap}textarea{width:100%;box-sizing:border-box;font:inherit}button{padding:12px;font:inherit}</style><h1>JDR Solo Lab — alpha</h1>'''+''.join(rows)+'<p>'+html.escape(error)+'</p><form method="post"><input type="hidden" name="token" value="'+token+'"><label for="action">Votre action ou jet physique</label><textarea id="action" name="action" required rows="4"></textarea><button>Envoyer</button></form></html>'
            data=body.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            if self.path!='/': self.send_error(404); return
            self.page()
        def do_POST(self):
            if self.path!='/': self.send_error(404); return
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=65536: self.send_error(400); return
                fields=parse_qs(self.rfile.read(size).decode('utf-8'))
                if not secrets.compare_digest(fields.get('token',[''])[0],token): self.send_error(403); return
                game.turn(fields.get('action',[''])[0])
            except Exception:
                self.page('Erreur de traitement. Consultez le journal avant de renvoyer votre action.')
                return
            self.send_response(303)
            self.send_header('Location','/')
            self.end_headers()
    try:
        with HTTPServer(('127.0.0.1',args.port),Handler) as server:
            print(f'Interface locale : http://127.0.0.1:{args.port}')
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        session.close()

if __name__=='__main__': main()
