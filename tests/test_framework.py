import unittest
import tempfile
import hashlib
import json
from pathlib import Path
from framework import load_framework

class FrameworkTests(unittest.TestCase):
    def test_version_and_proposal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            entries=[]
            for name,status in [('00.md','reference'),('07.md','proposal')]:
                data=name.encode()
                (p/name).write_bytes(data)
                sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
                entries.append(dict(name=name,status=status,sha=sha))
            m=p/'manifest.json'
            m.write_text(json.dumps(entries))
            self.assertNotIn('07.md',load_framework(p,manifest=m))
            self.assertIn('07.md',load_framework(p,True,m))
            (p/'00.md').write_text('changed')
            with self.assertRaises(ValueError): load_framework(p,manifest=m)
