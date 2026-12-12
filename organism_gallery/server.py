from . import species
"""Local gallery UI; one model instance with serialized checkpoint access."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json,threading

class Application:
    def __init__(self,gallery,backend_factory=None):
        self.gallery=gallery;self.backend_factory=backend_factory;self.backend=None;self.lock=threading.Lock()
    def call(self,action,data):
        key=data['id']
        if action=='life':
            from life.gallery import journal
            return journal(self,data)
        if action=='history':
            return self.gallery.history(key)
        if action=='create':
            release=data["release"]
            if release not in species.registry():
                raise ValueError("Unknown release")
            with self.lock:
                return self.gallery.create(species.PACKAGES/(release+".zip"),key,data["name"],self.backend,expected_release=release)
        if action=='plan':
            from lineage.practice import Practice
            return Practice(self.gallery.path(key)).plan()
        with self.lock:
            if self.backend is None:
                if self.backend_factory is None:
                    from lineage.smollm import SmolLM
                    self.backend=SmolLM()
                else:self.backend=self.backend_factory()
            if action=='wake':
                path,sha=self.gallery.checkpoint(key,data.get('snapshot'));self.backend.validate(path);return dict(ready=True,checkpoint=sha)
            if action == 'task':
                from resourcechoice.runtime import run
                from .core import Record, now, uuid
                path, sha = self.gallery.checkpoint(key, data.get('snapshot'))
                def generate(prompt):
                    return self.backend.respond(path, [dict(role='user', content=prompt)], 24)
                arm = data.get('arm','natural')
                if arm in ("natural","directed"):
                    from naturalio.runtime import interact, generator
                    self.backend.validate(path)
                    name=self.gallery.metadata(key).read()["name"]
                    result=interact(generator(self.backend),data["text"],name,
                                    data.get("enabled") is True,arm=="directed",live=True)
                    result["prompt_version"]="natural-2"
                elif arm == 'A':
                    result = run(generate, data['text'], data.get('enabled') is True)
                elif arm in ('B','C','D'):
                    from interface02.actions import interact
                    from interface02.decode import Grammar, generator
                    self.backend.validate(path)
                    if not hasattr(self, 'grammar'):
                        self.grammar = Grammar(self.backend.tokenizer)
                    result = interact(arm, data['text'], generator(self.backend,self.grammar),
                                      data.get('enabled') is True)
                    result.update(question=data['text'], enabled=data.get('enabled') is True)
                else:
                    raise ValueError('Unknown task interface')
                result['interface'] = arm
                result.update(id=uuid.uuid4().hex, at=now(), checkpoint=sha, kind='resource choice')
                log = Record(self.gallery.path(key)/'tests', result['id']+'.json')
                with log.writer():
                    log.write(result)
                return result
            if action=='chat':return self.gallery.chat(key,self.backend,data['text'],data.get('session'),data.get('snapshot'))
            if action=='test':return self.gallery.test(key,self.backend,data.get('snapshot'))
            raise ValueError('Unknown action')

def handler(app):
    class Handler(BaseHTTPRequestHandler):
        def reply(self,status,body,kind='application/json'):
            encoded=body if isinstance(body,bytes) else json.dumps(body).encode()
            self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(encoded)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(encoded)
        def do_GET(self):
            try:
                path=urlparse(self.path).path
                if path=='/':return self.reply(200,Path(__file__).with_name('index.html').read_bytes(),'text/html; charset=utf-8')
                if path=='/calendar':return self.reply(200,Path(__file__).with_name('calendar.html').read_bytes(),'text/html; charset=utf-8')
                if path=='/api/life08':return self.reply(200,Path('research/LIFE-08.json').read_bytes())
                if path=='/api/life09':return self.reply(200,Path('research/LIFE-09.json').read_bytes())
                if path=='/api/life10':return self.reply(200,Path('research/LIFE-10.json').read_bytes())
                if path=='/daily':return self.reply(200,Path(__file__).with_name('daily.html').read_bytes(),'text/html; charset=utf-8')
                if path=='/api/life03':return self.reply(200,Path('research/LIFE-03.json').read_bytes())
                if path=='/recovery':return self.reply(200,Path(__file__).with_name('recovery.html').read_bytes(),'text/html; charset=utf-8')
                if path=='/api/life02':return self.reply(200,Path('research/LIFE-02.json').read_bytes())
                if path=='/life':return self.reply(200,Path(__file__).with_name('life.html').read_bytes(),'text/html; charset=utf-8')
                if path=='/api/releases':return self.reply(200,species.available())
                if path=='/api/organisms':return self.reply(200,app.gallery.listing())
                self.reply(404,dict(error='Not found'))
            except Exception as exc:self.reply(400,dict(error=str(exc)))
        def do_POST(self):
            try:
                # JSON-only local requests avoid accepting cross-site form submissions.
                if self.headers.get('Content-Type','').split(';')[0]!='application/json':raise ValueError('JSON request required')
                origin=self.headers.get('Origin')
                if origin and origin not in (f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'):
                    raise ValueError('Use the local gallery origin')
                size=int(self.headers.get('Content-Length',0))
                if not 0<size<=64000:raise ValueError('Invalid request size')
                action=urlparse(self.path).path.removeprefix('/api/')
                self.reply(200,app.call(action,json.loads(self.rfile.read(size))))
            except Exception as exc:self.reply(400,dict(error=str(exc)))
    return Handler

def serve(gallery,port=8765):
    server=ThreadingHTTPServer(('127.0.0.1',port),handler(Application(gallery)))
    print(f'EvoMind gallery: http://127.0.0.1:{server.server_port}',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()




