import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler
from html.parser import HTMLParser
from urllib.parse import urlencode

class FakeModel(BaseHTTPRequestHandler):
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        assert self.path=='/v1/chat/completions'
        assert body['model']=='fake'
        data=json.dumps({'choices':[{'message':{'content':json.dumps({'narration':'Une porte apparaît.'})}}]}).encode()
        self.send_response(200)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

class TokenParser(HTMLParser):
    token=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='input' and a.get('name')=='token': self.token=a.get('value')

class BrowserSmoke(unittest.TestCase):
    def test_http_roundtrip_and_restart(self):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            # Copy application to isolate the synthetic framework manifest.
            import shutil
            for f in root.glob('*.py'): shutil.copy(f,p/f.name)
            data=b'Test framework'
            (p/'00.md').write_bytes(data)
            (p/'framework_manifest.json').write_text(json.dumps([{'name':'00.md','status':'reference','sha':hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()}]))
            with HTTPServer(('127.0.0.1',0),FakeModel) as model:
                t=threading.Thread(target=model.serve_forever,daemon=True); t.start()
                try:
                    import socket
                    with socket.socket() as sock:
                        sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
                    url=f'http://127.0.0.1:{port}/'
                    cmd=[sys.executable,str(p/'play.py'),'--campaign',str(p/'game.db'),'--framework',str(p),'--model','fake','--endpoint',f'http://127.0.0.1:{model.server_port}/v1','--port',str(port)]
                    for first in (True,False):
                        proc=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                        try:
                            for _ in range(100):
                                try:
                                    with urllib.request.urlopen(url,timeout=1) as r: page=r.read().decode()
                                    break
                                except OSError: time.sleep(.05)
                            else: self.fail('UI did not start')
                            if first:
                                parser=TokenParser(); parser.feed(page)
                                self.assertTrue(parser.token)
                                with urllib.request.urlopen(url,data=urlencode({'token':parser.token,'action':'Je regarde.'}).encode(),timeout=5) as r: page=r.read().decode()
                            self.assertIn('Je regarde.',page)
                            self.assertIn('Une porte apparaît.',page)
                        finally:
                            proc.terminate(); proc.wait(timeout=5)
                finally:
                    model.shutdown(); t.join(timeout=5)
