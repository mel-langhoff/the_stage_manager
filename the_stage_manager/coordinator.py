"""Loopback-only model turn-taking. No process termination or queue mutation."""
import argparse
import http.client
import json
import time

OWN_MODELS=frozenset(('qwen3-vl:4b','qwen2.5:1.5b'))

def request(port,path,body=None,timeout=8):
    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=timeout)
    try:
        conn.request('GET' if body is None else 'POST',path,
                     None if body is None else json.dumps(body),
                     {'Content-Type':'application/json'})
        response=conn.getresponse()
        raw=response.read(2*1024*1024+1)
        if not 200<=response.status<300:
            raise RuntimeError(f'Local service {port}{path}: HTTP {response.status}')
        if len(raw)>2*1024*1024:raise RuntimeError('Unexpectedly large service response')
        if not raw:return {}
        result=json.loads(raw)
        if not isinstance(result,dict):raise RuntimeError('Unexpected service response')
        return result
    finally:conn.close()

class Coordinator:
    def __init__(self,call=request,clock=time.monotonic,sleep=time.sleep):
        self.call,self.clock,self.sleep=call,clock,sleep

    def models(self):
        try:data=self.call(11434,'/api/ps')
        except ConnectionRefusedError:return set()
        models=data.get('models')
        if not isinstance(models,list):raise RuntimeError('Unexpected Ollama model list')
        names=set()
        for m in models:
            if not isinstance(m,dict):raise RuntimeError('Unexpected Ollama model entry')
            name=m.get('name') or m.get('model')
            if not isinstance(name,str) or not name:raise RuntimeError('Unknown loaded model name')
            names.add(name)
        return names

    def before_flux(self,timeout=90,progress=lambda msg:None):
        loaded=self.models()
        targets=loaded & OWN_MODELS
        others=loaded-OWN_MODELS
        if others:
            raise RuntimeError('Other Ollama models are loaded: '+', '.join(sorted(others))+
                               '. Stop them manually before FLUX; Director will not stop unrelated models.')
        if not targets:return 'Ollama has no loaded Director models.'
        progress('Releasing Qwen memory before FLUX…')
        deadline=self.clock()+timeout
        for name in sorted(targets):
            self.call(11434,'/api/generate',{'model':name,'keep_alive':0,'stream':False})
        while True:
            loaded=self.models()
            if not loaded:return 'Ollama reports no loaded models; FLUX may start.'
            if loaded-OWN_MODELS:raise RuntimeError('Another Ollama model loaded during the handoff.')
            if self.clock()>=deadline:
                raise RuntimeError('Qwen is still unloading. No new generation was submitted. Try again when ollama ps is empty.')
            self.sleep(1)

    def comfy_idle(self):
        try:q=self.call(8188,'/queue')
        except ConnectionRefusedError:return None
        for k in ('queue_running','queue_pending'):
            if not isinstance(q.get(k),list):raise RuntimeError('Unexpected ComfyUI queue response')
        return not(q['queue_running'] or q['queue_pending'])

    def release_flux(self,required=False):
        idle=self.comfy_idle()
        if idle is None:return 'ComfyUI is not reachable; no unload request sent.'
        if not idle:
            if required:raise RuntimeError('ComfyUI has running or queued jobs. Wait for them to finish before opening Qwen.')
            return 'ComfyUI has work queued; model release skipped.'
        self.call(8188,'/free',{'unload_models':True,'free_memory':True})
        # /free is asynchronous. Give the idle worker time to process the request.
        self.sleep(2)
        if self.comfy_idle() is False:
            if required:raise RuntimeError('ComfyUI became busy during the handoff. Wait before using Qwen.')
            return 'ComfyUI became busy; no additional release requested.'
        return 'ComfyUI memory release requested; completion is asynchronous.'

    def before_chat(self):
        return self.release_flux(required=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('status','before-flux','before-chat','release-flux'))
    a=p.parse_args();c=Coordinator()
    try:
        if a.action=='status':
            print('Loaded Ollama models:',', '.join(sorted(c.models())) or 'none reported')
            print('ComfyUI idle:',c.comfy_idle())
        elif a.action=='before-flux':print(c.before_flux(progress=print))
        elif a.action=='before-chat':print(c.before_chat())
        else:print(c.release_flux())
    except (OSError,ValueError,RuntimeError) as e:p.exit(1,str(e)+'\n')

if __name__=='__main__':main()
