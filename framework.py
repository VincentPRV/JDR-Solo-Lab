import hashlib
import json
from pathlib import Path

def load_framework(directory, include_proposal=False, manifest=None):
    root=Path(directory)
    manifest=Path(manifest) if manifest else Path(__file__).with_name('framework_manifest.json')
    entries=json.loads(manifest.read_text(encoding='utf-8'))
    sections=[]
    for entry in entries:
        if entry['status']=='proposal' and not include_proposal:
            continue
        data=(root/entry['name']).read_bytes()
        blob=b'blob '+str(len(data)).encode()+b'\0'+data
        if hashlib.sha1(blob).hexdigest()!=entry['sha']:
            raise ValueError('Framework version mismatch: '+entry['name'])
        sections.append('# SOURCE: '+entry['name']+'\n'+data.decode('utf-8'))
    return '\n\n'.join(sections)
