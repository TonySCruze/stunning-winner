import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import http.client,threading,zipfile
import test_lineage as fixtures
from lineage.engine import Lineage,Policy,assess,remember_capabilities
from lineage.practice import Practice
from lineage.store import Store
from lineage.scoring import score
from organism_gallery.core import Gallery
from organism_gallery.server import Application,handler,ThreadingHTTPServer

class Backend(fixtures.FakeBackend):
    def validate_training(self,config):
        if not 1<=config['steps']<=128:raise ValueError('budget')
    def train(self,parent,experiences,config,work):
        self.roster=[r['id'] for r in experiences]
        if self.mode=='flat':
            self.calls+=1;out=Path(work)/'flat.json';out.write_bytes(Path(parent).read_bytes());cost={}
        else:out,cost=super().train(parent,experiences,config,work)
        cost['history']=[dict(experience=experiences[i%len(experiences)]['id'],step=i) for i in range(config['steps'])]
        return out,cost
    def respond(self,path,messages,max_new_tokens=128):
        self.validate(path)
        return dict(text='A recorded answer.',input_tokens=5,generated_tokens=4,capped=False,seconds=0)

class PracticeGallery(unittest.TestCase):
    def setUp(self):
        self.tmp=Path(self.enterContext(TemporaryDirectory()));self.root=self.tmp/'line'
        self.backend=Backend();self.line=Lineage(self.root,self.backend)
        path=self.tmp/'parent.json';path.write_text(json.dumps({'ask control':'yes'}))
        self.line.create(path,[dict(question='ask control',expected=['yes'])])
        self.line.remember(fixtures.experience('a'));self.practice=Practice(self.root)
    def test_session_restart_is_idempotent_and_rehearsal_is_real(self):
        first=self.practice.run(self.line,'first',steps=2)
        self.assertEqual(first['candidate_status'],'accepted')
        self.line.remember(fixtures.experience('b'))
        second=self.practice.run(self.line,'second',steps=2)
        self.assertEqual(second['candidate_status'],'accepted')
        self.assertEqual(self.backend.roster,['b','a'])
        calls=self.backend.calls
        self.assertEqual(Practice(self.root).run(self.line,'second',steps=2),second)
        self.assertEqual(self.backend.calls,calls)
        self.assertEqual(self.practice.status()['lessons']['a']['exposures'],3)
        with self.assertRaises(ValueError):self.practice.run(self.line,'second',steps=3)
    def test_three_failures_defer_instead_of_repeating_forever(self):
        self.backend.mode='flat'
        for i in range(3):self.practice.run(self.line,str(i),steps=2)
        self.assertEqual(self.practice.status()['lessons']['a']['status'],'deferred')
        self.practice.observe('a',False,'Still wrong')
        self.assertTrue(self.practice.plan()['waiting'])
        self.practice.revise('a','Change the teaching examples before another bounded attempt')
        self.assertEqual(self.practice.plan()['targets'],['a'])
    def test_existing_accepted_lesson_can_be_refreshed(self):
        self.practice.run(self.line,'new',steps=2)
        for _ in range(2):self.practice.advance()
        plan=self.practice.plan(steps=2)
        self.assertEqual(plan['policy']['minimum_new_gains'],0)
        result=self.practice.run(self.line,'refresh',steps=2)
        self.assertEqual(result['candidate_status'],'accepted')
        self.assertEqual(self.line.store.read()['accepted_experiences'],['a'])
    def test_preexisting_knowledge_is_not_a_learning_failure(self):
        root=self.tmp/'already-known';path=self.tmp/'known.json'
        path.write_text(json.dumps({'ask control':'yes','ask a':'yes-a'}))
        backend=Backend(mode='flat');line=Lineage(root,backend)
        line.create(path,[dict(question='ask control',expected=['yes'])]);line.remember(fixtures.experience('a'))
        p=Practice(root);result=p.run(line,'known',steps=2)
        self.assertEqual(result['candidate_status'],'rejected')
        self.assertEqual(result['already_known'],['a'])
        self.assertEqual(len(line.store.read()['generations']),1)
        self.assertEqual(p.status()['lessons']['a']['failures'],0)
        self.assertIn('a',line.store.read()['known_without_update'])
    def test_harmful_refresh_is_still_bounded_when_target_is_known(self):
        self.practice.run(self.line,'learn',steps=2)
        self.practice.advance();self.practice.advance()
        train=self.backend.train
        def harmful(*args,**kwargs):
            out,cost=train(*args,**kwargs)
            state=json.loads(Path(out).read_text());state.pop('ask control',None)
            Path(out).write_text(json.dumps(state));return out,cost
        self.backend.train=harmful
        for i in range(3):
            result=self.practice.run(self.line,'harmful-'+str(i),steps=2)
            self.assertEqual(result['already_known'],[])
        self.assertEqual(self.practice.status()['lessons']['a']['status'],'deferred')
    def test_unresolved_scores_hold_parent_and_queue_until_review(self):
        evaluate=self.backend.evaluate
        def uncertain(path,probes):
            out=evaluate(path,probes)
            for k,v in out.items():
                if k=='experience-a' and v['correct']:v['correct']=None
            return out
        self.backend.evaluate=uncertain
        result=self.practice.run(self.line,'pending',steps=2)
        self.assertEqual(result['status'],'needs_review')
        self.assertTrue(self.practice.plan()['waiting'])
        self.line.review(result['request_id'],dict(reviewer='fixture',reason='Verified source',candidate={'experience-a':True}))
        result=self.practice.run(self.line,'pending',steps=2)
        self.assertEqual(result['candidate_status'],'accepted')
    def test_crash_after_candidate_commit_does_not_retrain(self):
        original=self.line.cycle
        def interrupted(*args,**kwargs):
            original(*args,**kwargs);raise RuntimeError('Lost scheduler receipt')
        self.line.cycle=interrupted
        with self.assertRaises(RuntimeError):self.practice.run(self.line,'interrupted',steps=2)
        calls=self.backend.calls;self.line.cycle=original
        self.assertEqual(self.practice.run(self.line,'interrupted',steps=2)['candidate_status'],'accepted')
        self.assertEqual(self.backend.calls,calls)
    def test_cumulative_budget_prevents_small_losses_accumulating(self):
        probes=[dict(id=k,kind='old',question=k,expected=['yes']) for k in ('a','b')]
        initial={k:dict(correct=True,text='yes') for k in ('a','b')};state={}
        remember_capabilities(state,initial,probes,'initial')
        parent={'a':dict(correct=False),'b':dict(correct=True)}
        child={'a':dict(correct=False),'b':dict(correct=False)}
        result=assess(state,parent,child,probes,Policy(0,1,0))
        self.assertTrue(result['gates']['old_retention'])
        self.assertFalse(result['gates']['cumulative_old'])
        self.assertFalse(result['accepted'])
    def test_protected_data_and_unknown_rehearsal_are_rejected(self):
        row=fixtures.experience('hidden');row['split']='protected'
        with self.assertRaises(ValueError):self.line.remember(row)
        with self.assertRaises(ValueError):self.line.cycle('bad',['a'],Policy(),dict(steps=2),rehearsal_ids=['unseen'])
        with self.assertRaises(ValueError):self.line.cycle('stale',['a'],Policy(),dict(steps=2),expected_parent='0'*64)
    def gallery(self):
        gallery=Gallery(self.tmp/'gallery');gallery.register('early-one','Early One',self.root,'Fixture organism',{'source':'fixture'})
        return gallery
    def test_gallery_preserves_identity_and_pins_conversation(self):
        g=self.gallery();first=g.chat('early-one',self.backend,'Hello')
        original=first['checkpoint']
        self.line.cycle('gain',['a'],Policy(),dict(steps=2))
        s=Store(g.path('early-one'));current=s.read();new=s.keep_checkpoint(self.line.store.checkpoint(self.line.store.read()['active']));current['active']=new;current['generations'].append(new);s.write(current)
        self.assertEqual(g.checkpoint('early-one','accepted-'+new[:16])[1],new)
        second=g.chat('early-one',self.backend,'Again',session=first['session'])
        self.assertEqual(second['checkpoint'],original)
        self.assertNotEqual(g.chat('early-one',self.backend,'New conversation')['checkpoint'],original)
        session=json.loads((g.path('early-one')/'sessions'/(first['session']+'.json')).read_text())
        self.assertEqual(len(session['messages']),4)
    def test_rejected_snapshot_does_not_change_active_and_detects_corruption(self):
        g=self.gallery();active=g.detail('early-one')['active']
        sha=g.snapshot('early-one','candidate',self.line.store.checkpoint(active),'rejected','Kept for study')
        self.assertEqual(g.detail('early-one')['active'],active)
        self.assertEqual(g.checkpoint('early-one','candidate')[1],sha)
        Store(g.path('early-one')).checkpoint(sha).write_text('corrupt')
        with self.assertRaises(ValueError):g.checkpoint('early-one','candidate')
    def test_bundle_roundtrip_checksums_and_no_overwrite(self):
        g=self.gallery();bundle=self.tmp/'early.zip';g.export('early-one',bundle,include_model=False)
        self.assertFalse(g.verify_bundle(bundle)['includes_model'])
        restored=Gallery(self.tmp/'restored');restored.restore(bundle,'early-copy')
        self.assertEqual(restored.detail('early-copy')['identity'],g.detail('early-one')['identity'])
        self.assertEqual(restored.checkpoint('early-copy')[1],g.checkpoint('early-one')[1])
        with self.assertRaises(FileExistsError):restored.restore(bundle,'early-copy')
        with zipfile.ZipFile(bundle,'a') as z:z.writestr('../escape','bad')
        with self.assertRaises(ValueError):g.verify_bundle(bundle)
    def test_gallery_http_serves_ui_and_records_chat(self):
        g=self.gallery();server=ThreadingHTTPServer(('127.0.0.1',0),handler(Application(g,lambda:self.backend)))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            conn=http.client.HTTPConnection('127.0.0.1',server.server_port)
            conn.request('GET','/');res=conn.getresponse();self.assertIn(b'EvoMind Living Gallery',res.read())
            conn.request('GET','/api/organisms');res=conn.getresponse();self.assertEqual(json.loads(res.read())[0]['id'],'early-one')
            conn.request('POST','/api/chat',json.dumps(dict(id='early-one',text='Hi')),{'Content-Type':'application/json'})
            res=conn.getresponse();self.assertEqual(json.loads(res.read())['text'],'A recorded answer.')
            conn.close()
        finally:server.shutdown();server.server_close();thread.join()
    def test_supported_inherited_facts_allow_sentences_but_not_mentions(self):
        p=dict(question='Which city hosts the Orchid festival?',expected=['Lisbon'])
        self.assertTrue(score('The Orchid festival takes place in Lisbon.',p)['correct'])
        self.assertFalse(score('The Orchid festival takes place in Dublin.',p)['correct'])
        self.assertIsNone(score('The Orchid festival takes place in Lisbon. Actually, Dublin.',p)['correct'])
        self.assertIsNone(score('Lisbon is mentioned in a book.',p)['correct'])
        author=dict(question='Who wrote Romeo and Juliet?',expected=['William Shakespeare'])
        self.assertTrue(score('The play "Romeo and Juliet" by William Shakespeare.',author)['correct'])
        oxygen=dict(question='Which symbol represents oxygen on the periodic table?',expected=['O'])
        self.assertTrue(score('The symbol for oxygen (O) is \u27e8O\u27e9.',oxygen)['correct'])
