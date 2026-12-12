import argparse,json
from pathlib import Path
from .core import Gallery
from . import species

def main():
    parser=argparse.ArgumentParser(description="EvoMind long-lived organism gallery")
    parser.add_argument('--root',type=Path,default=Path('organisms'))
    sub=parser.add_subparsers(dest='action',required=True)
    sub.add_parser('list');sub.add_parser('seed')
    register=sub.add_parser('register');register.add_argument('id');register.add_argument('name');register.add_argument('lineage',type=Path);register.add_argument('--description',default='');register.add_argument('--source',required=True)
    show=sub.add_parser('show');show.add_argument('id')
    chat=sub.add_parser('chat');chat.add_argument('id');chat.add_argument('message',nargs='?');chat.add_argument('--session');chat.add_argument('--snapshot');chat.add_argument('--interactive',action='store_true')
    task=sub.add_parser("task")
    task.add_argument("id")
    task.add_argument("message")
    task.add_argument("--snapshot")
    task.add_argument("--calculator",choices=["auto","off","directed"],default="auto")
    test=sub.add_parser('test');test.add_argument('id');test.add_argument('--snapshot')
    wake=sub.add_parser('wake');wake.add_argument('id');wake.add_argument('--snapshot')
    upgrade=sub.add_parser('upgrade');upgrade.add_argument('id')
    snap=sub.add_parser('snapshot');snap.add_argument('id');snap.add_argument('name');snap.add_argument('checkpoint',type=Path);snap.add_argument('--status',choices=['accepted','rejected','reference'],required=True);snap.add_argument('--note',required=True)
    export=sub.add_parser('export');export.add_argument('id');export.add_argument('destination',type=Path);export.add_argument('--lean',action='store_true')
    verify=sub.add_parser('verify-bundle');verify.add_argument('bundle',type=Path)
    restore=sub.add_parser('restore');restore.add_argument('bundle',type=Path);restore.add_argument('id')
    restore.add_argument('--name')
    sub.add_parser('releases')
    publish=sub.add_parser('export-species')
    publish.add_argument('release',choices=species.registry())
    publish.add_argument('destination',type=Path)
    sub.add_parser('verify-species').add_argument('bundle',type=Path)
    create=sub.add_parser('create')
    create.add_argument('bundle',type=Path)
    create.add_argument('id')
    create.add_argument('name')
    sub.add_parser('history').add_argument('id')
    serve=sub.add_parser('serve');serve.add_argument('--port',type=int,default=8765)
    args=parser.parse_args();gallery=Gallery(args.root)
    if args.action=='serve':
        from .server import serve
        serve(gallery,args.port);return
    if args.action=='seed':
        from .seed import seed
        result=seed(gallery)
    elif args.action=='list':result=gallery.listing()
    elif args.action=='register':result=gallery.register(args.id,args.name,args.lineage,args.description,dict(source=args.source))
    elif args.action=="task":
        from .server import Application
        result=Application(gallery).call("task",dict(id=args.id,text=args.message,snapshot=args.snapshot,
            enabled=args.calculator!="off",arm="directed" if args.calculator=="directed" else "natural"))
    elif args.action=='show':result=gallery.detail(args.id)
    elif args.action=='snapshot':result=gallery.snapshot(args.id,args.name,args.checkpoint,args.status,args.note)
    elif args.action=='export':result=gallery.export(args.id,args.destination,not args.lean)
    elif args.action=='verify-bundle':result=gallery.verify_bundle(args.bundle)
    elif args.action=='restore':result=gallery.restore(args.bundle,args.id,args.name)
    elif args.action=='releases':result=list(species.registry().values())
    elif args.action=='export-species':result=species.export_release(args.release,args.destination)
    elif args.action=='verify-species':
        manifest=species.verify(args.bundle)
        result=dict(verified_members=len(manifest.pop("files")),**manifest)
    elif args.action=='create':result=gallery.create(args.bundle,args.id,args.name)
    elif args.action=='history':result=gallery.history(args.id)
    else:
        from lineage.smollm import SmolLM
        backend=SmolLM()
        if args.action=='upgrade':
            from lineage.engine import Lineage
            result=Lineage(gallery.path(args.id),backend).upgrade_evaluator()
        elif args.action=='wake':
            path,sha=gallery.checkpoint(args.id,args.snapshot);backend.validate(path);result=dict(ready=True,checkpoint=sha)
        elif args.action=='test':result=gallery.test(args.id,backend,args.snapshot)
        else:
            session=args.session
            if args.message:
                result=gallery.chat(args.id,backend,args.message,session,args.snapshot);session=result['session'];print(json.dumps(result,indent=2))
            elif not args.interactive:parser.error('Provide a message or --interactive')
            if args.interactive:
                print('Enter a message; /quit ends the session.')
                while True:
                    try:text=input('You> ')
                    except EOFError:break
                    if text.strip()=='/quit':break
                    if not text.strip():continue
                    result=gallery.chat(args.id,backend,text,session,args.snapshot);session=result['session'];print('Organism> '+result['text'])
            return
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    import zipfile
    try:
        main()
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
        raise SystemExit(f"Gallery error: {error}")
