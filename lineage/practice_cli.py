import argparse,json
from pathlib import Path
from .practice import Practice

def main():
    p=argparse.ArgumentParser(description="Persistent bounded experience practice")
    p.add_argument('root',type=Path);sub=p.add_subparsers(dest='action',required=True)
    sub.add_parser('status');sub.add_parser('tick')
    for name in ('plan','run'):
        s=sub.add_parser(name)
        if name=='run':s.add_argument('session_id')
        s.add_argument('--steps',type=int,default=16);s.add_argument('--learning-rate',type=float,default=.00012);s.add_argument('--replay-limit',type=int,default=6)
    revise=sub.add_parser('revise');revise.add_argument('lesson');revise.add_argument('note')
    cancel=sub.add_parser('cancel');cancel.add_argument('session_id');cancel.add_argument('note')
    obs=sub.add_parser('observe');obs.add_argument('lesson');obs.add_argument('correct',choices=['true','false','unknown']);obs.add_argument('note');obs.add_argument('--source',default='operator')
    args=p.parse_args();practice=Practice(args.root)
    if args.action=='status':result=practice.status()
    elif args.action=='tick':result=practice.advance()
    elif args.action=='revise':result=practice.revise(args.lesson,args.note)
    elif args.action=='cancel':result=practice.cancel(args.session_id,args.note)
    elif args.action=='observe':result=practice.observe(args.lesson,{'true':True,'false':False,'unknown':None}[args.correct],args.note,args.source)
    elif args.action=='plan':result=practice.plan(args.steps,args.learning_rate,args.replay_limit)
    else:
        from .smollm import SmolLM
        from .engine import Lineage
        result=practice.run(Lineage(args.root,SmolLM()),args.session_id,args.steps,args.learning_rate,args.replay_limit)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
