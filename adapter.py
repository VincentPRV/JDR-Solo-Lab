import json
import urllib.request
import urllib.parse
import os

class ChatAdapter:
    def __init__(self,base_url,model,key_env=None,timeout=120):
        parsed=urllib.parse.urlparse(base_url)
        if parsed.scheme!='https' and not (parsed.scheme=='http' and parsed.hostname in ('localhost','127.0.0.1','::1')):
            raise ValueError('Use HTTPS or a local endpoint')
        self.url=base_url.rstrip('/')+'/chat/completions'
        self.model=model
        self.key_env=key_env
        self.timeout=timeout
    def complete(self,messages):
        headers={'Content-Type':'application/json'}
        if self.key_env:
            headers['Authorization']='Bearer '+os.environ[self.key_env]
        body=json.dumps({'model':self.model,'messages':messages},ensure_ascii=False).encode('utf-8')
        request=urllib.request.Request(self.url,data=body,headers=headers,method='POST')
        with urllib.request.urlopen(request,timeout=self.timeout) as response:
            result=json.load(response)
        content=result['choices'][0]['message']['content']
        if not isinstance(content,str) or not content.strip():
            raise ValueError('Empty or invalid model response')
        return content
