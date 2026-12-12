from contextlib import contextmanager
from . import species
from pathlib import Path
from copy import deepcopy
from datetime import datetime,timezone
import json,re,uuid,subprocess,zipfile,hashlib,shutil,tempfile,platform
from importlib import metadata
from lineage.store import Store,digest
from lineage.engine import Lineage,event,remember_capabilities
from lineage.practice import Practice


def now():return datetime.now(timezone.utc).isoformat()
def safe_id(value):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}",value):raise ValueError("Use a short lowercase organism ID")
    species.check_names([value])
    return value

class Record(Store):
    def __init__(self,root,name):super().__init__(root);self.manifest=self.root/name

class Gallery:
    def __init__(self,root="organisms"):
        self.root=Path(root).resolve();self.index=Record(self.root,"gallery.json")
    def listing(self):
        if not self.index.manifest.exists():return []
        return [self.detail(k) for k in self.index.read()["organisms"]]
    def path(self,key):return self.root/safe_id(key)
    def metadata(self,key):return Record(self.path(key),"organism.json")
    def detail(self,key):
        meta=self.metadata(key).read();state=Store(self.path(key)).read()
        for pin in species.registry().values():
            if meta["identity"] == pin["founder"] and state["id"] == pin["lineage"]:
                meta.update(species=pin["species"],release=pin["release"],founding_checkpoint=pin["checkpoint"])
                break
        snapshots=deepcopy(meta["snapshots"])
        known={row["checkpoint"] for row in snapshots}
        for sha in state["generations"]:
            if sha not in known:
                snapshots.append(dict(id="accepted-"+sha[:16],checkpoint=sha,status="accepted",note="Accepted by the persistent lineage"))
                known.add(sha)
        return dict(meta,snapshots=snapshots,active=state["active"],generations=len(state["generations"]),
                    experience_count=len(state["experiences"]),practice=state.get("practice",{}))
    def register(self,key,name,lineage_root,description,provenance):
        safe_id(key)
        if not name.strip() or not provenance:raise ValueError("Name and provenance required")
        source=Store(lineage_root);state=source.read()
        with self.index.writer():
            index=self.index.read() if self.index.manifest.exists() else dict(schema=1,organisms=[])
            if key in index["organisms"]:raise ValueError("Organism ID already registered")
            destination=Store(self.path(key))
            if destination.manifest.exists():raise ValueError("Destination already has a lineage")
            destination.root.mkdir(parents=True,exist_ok=True)
            # Copy every referenced checkpoint, including candidates; never rely on a study runs path.
            hashes=set(state["generations"])|{c["checkpoint"] for c in state["candidates"].values() if "checkpoint" in c}
            for value in hashes:destination.keep_checkpoint(source.checkpoint(value))
            destination.write(deepcopy(state))
            snapshots=[dict(id="generation-"+str(i),checkpoint=value,status="accepted",recorded=now()) for i,value in enumerate(state["generations"])]
            meta=dict(schema=1,id=key,identity=uuid.uuid4().hex,name=name,created=now(),designation="long_living",
                      description=description,provenance=provenance,snapshots=snapshots,
                      lineage_identity=state["id"],notes=[],runtime=dict(python=__import__('platform').python_version()))
            meta["born"]=state["events"][0].get("time",meta["created"]) if state["events"] else meta["created"]
            meta["source_commit"]=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
            self.metadata(key).write(meta);index["organisms"].append(key);self.index.write(index)
            return self.detail(key)
    def snapshot(self,key,snapshot_id,checkpoint,status,note):
        safe_id(snapshot_id)
        if status not in ("accepted","rejected","reference"):raise ValueError("Invalid snapshot status")
        store=Store(self.path(key));sha=store.keep_checkpoint(checkpoint)
        if status=="accepted" and sha not in store.read()["generations"]:
            raise ValueError("Only a lineage-accepted checkpoint can be labeled accepted")
        meta=self.metadata(key)
        with meta.writer():
            s=meta.read()
            if any(r["id"]==snapshot_id for r in s["snapshots"]):raise ValueError("Snapshot ID already exists")
            s["snapshots"].append(dict(id=snapshot_id,checkpoint=sha,status=status,note=note,recorded=now()))
            meta.write(s)
        return sha
    def checkpoint(self,key,snapshot=None):
        store=Store(self.path(key));state=store.read()
        value=state["active"] if not snapshot or snapshot=="active" else next(r["checkpoint"] for r in self.detail(key)["snapshots"] if r["id"]==snapshot)
        return store.checkpoint(value),value
    def chat(self,key,backend,text,session=None,snapshot=None):
        if not isinstance(text,str) or not text.strip() or len(text)>12000:raise ValueError("Enter a bounded message")
        path,sha=self.checkpoint(key,snapshot)
        session=session or uuid.uuid4().hex;safe_id(session)
        record=Record(self.path(key)/"sessions",session+".json")
        with record.writer():
            s=record.read() if record.manifest.exists() else dict(id=session,organism=key,checkpoint=sha,started=now(),messages=[],turns=[])
            # A continuing conversation always stays on the checkpoint it started with.
            path=Store(self.path(key)).checkpoint(s["checkpoint"])
            messages=s["messages"]+[dict(role="user",content=text)]
            from .messages import conversation_context, check_content
            check_content(text)
            if not record.manifest.exists():
                s["system"]=conversation_context(self.metadata(key).read()["name"])
            # Existing sessions continue with their original template.
            history=([dict(role="system",content=s["system"])] if "system" in s else [])+messages
            answer=backend.respond(path,history,max_new_tokens=192 if "system" in s else 128)
            s["messages"]=messages+[dict(role="assistant",content=answer["text"])]
            s["turns"].append(dict(at=now(),**answer));record.write(s)
            return dict(session=session,checkpoint=s["checkpoint"],**answer)
    def test(self,key,backend,snapshot=None):
        path,sha=self.checkpoint(key,snapshot);s=Store(self.path(key)).read()
        probes=deepcopy(s["controls"])
        probes.extend(dict(s["experiences"][k]["probe"],id="experience-"+k,kind="old") for k in s["accepted_experiences"])
        outcomes=backend.evaluate(path,probes)
        result=dict(id=uuid.uuid4().hex,at=now(),checkpoint=sha,kind="development capability check, not a protected study",probes=probes,outcomes=outcomes)
        log=Record(self.path(key)/"tests",result["id"]+".json")
        log.root.mkdir(parents=True,exist_ok=True);log.write(result)
        return result
    def export(self,key,destination,include_model=True):
        destination=Path(destination)
        if destination.exists():raise FileExistsError(destination)
        if include_model:
            from naturalstudy.config import MODEL,WEIGHT_HASH
            if digest(MODEL/'model.safetensors')!=WEIGHT_HASH:
                raise ValueError("Pinned baseline weights differ")
            for name in ('verification.json','frozen-logits.safetensors'):
                if not (Path('runs/smollm2-instruct-reference')/name).is_file():
                    raise ValueError("Reference verification artifacts are required")
        files={}
        for p in self.path(key).rglob('*'):
            if p.is_file() and p.name!='writer.lock' and p.suffix!='.tmp':files['organism/'+p.relative_to(self.path(key)).as_posix()]=p
        if include_model:
            for folder in (Path('models/SmolLM2-135M-Instruct'),Path('runs/smollm2-instruct-reference'),Path('local_deps')):
                for p in folder.rglob('*'):
                    if p.is_file() and p.suffix not in ('.tmp','.pyc'):files['runtime/'+p.as_posix()]=p
        with self.index.writer(),Store(self.path(key)).writer():
            # These are local archives, including exact source/runtime requirements for future inspection.
            commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
            code=subprocess.check_output(['git','archive','--format=zip','HEAD'])
            manifest=dict(schema=1,artifact="individual",organism=key,created=now(),commit=commit,includes_model=include_model,
                files={n:digest(p) for n,p in files.items()},code_sha256=hashlib.sha256(code).hexdigest())
            manifest['environment']=dict(python=platform.python_version(),platform=platform.platform(),
                torch=metadata.version('torch'),
                local_dependencies={d.metadata['Name']:d.version for d in metadata.distributions(path=['local_deps'])})
            destination.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
                temp=Path(folder)/"backup.zip"
                with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
                    for name,p in files.items():z.write(p,name)
                    z.writestr('source.zip',code);z.writestr('manifest.json',json.dumps(manifest,indent=2))
                self.verify_bundle(temp)
                species.publish(temp,destination)
        return dict(path=str(destination.resolve()),bytes=destination.stat().st_size,includes_model=include_model)
    @staticmethod
    def verify_bundle(path):
        with zipfile.ZipFile(path) as z:
            names=z.namelist()
            species.check_names(names)
            if 'species.json' in names:
                raise ValueError("Species packages require create, not restore")
            m=json.loads(z.read('manifest.json'))
            if m.get('artifact','individual')!='individual' or 'organism/organism.json' not in m['files']:
                raise ValueError("Expected an individual backup")
            if set(names)!=set(m['files'])|{'source.zip','manifest.json'}:raise ValueError("Archive roster mismatch")
            for n,sha in m['files'].items():
                h=hashlib.sha256()
                with z.open(n) as f:
                    for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
                if h.hexdigest()!=sha:raise ValueError("Archive checksum mismatch: "+n)
            if hashlib.sha256(z.read('source.zip')).hexdigest()!=m['code_sha256']:raise ValueError("Source checksum mismatch")
            return m
    @contextmanager
    def destination(self,key):
        target=self.path(key)
        with self.index.writer():
            index=self.index.read() if self.index.manifest.exists() else dict(schema=1,organisms=[])
            if target.exists() or target.is_symlink() or key in index["organisms"]:
                raise FileExistsError(target)
            with tempfile.TemporaryDirectory(dir=self.root) as folder:
                stage=Path(folder)/"individual"
                stage.mkdir()
                yield stage
                stage.rename(target)
                index["organisms"].append(key)
                try:
                    self.index.write(index)
                except Exception:
                    target.rename(stage)
                    raise

    def history(self,key):
        state=Store(self.path(key)).read()
        def records(folder):
            return [json.loads(p.read_text(encoding="utf8")) for p in sorted((self.path(key)/folder).glob("*.json"))]
        return dict(events=state["events"],sessions=records("sessions"),tests=records("tests"),
                    baseline=state.get("baseline"),practice=state.get("practice"))

    def create(self,bundle,key,name,backend=None,expected_release=None):
        if not name.strip():
            raise ValueError("Display name required")
        with self.destination(key) as stage:
            checkpoint=stage/"founding.pt"
            m=species.verify(bundle,checkpoint)
            if expected_release and m["release"] != expected_release:
                raise ValueError("Package differs from selected release")
            if "runtime/lineage/practice.py" in m["files"]:
                practice_sha=hashlib.sha256(Path(__file__).parents[1].joinpath("lineage/practice.py").read_text().encode()).hexdigest()
                if practice_sha != m["files"]["runtime/lineage/practice.py"]:
                    raise ValueError("Release practice implementation differs")
            if backend is None:
                from lineage.smollm import SmolLM
                backend=SmolLM()
            if backend.signature != m["backend"]:
                raise ValueError("Install the matching release runtime before creation")
            if hasattr(backend,"layer") and sum(p.numel() for p in backend.layer.parameters()) != m["trainable"]:
                raise ValueError("Unexpected training scope")
            line=Lineage(stage,backend)
            state=line.create(checkpoint,m["public_development"]["controls"])
            checkpoint.unlink()
            born=state["events"][0]["time"]
            ancestry={k:m[k] for k in ("species","release","founder","lineage","checkpoint","archive_sha256")}
            identity=uuid.uuid4().hex
            state.update(ancestry=ancestry,individual=identity,born=born,learning=m["learning"])
            Practice.sync(state)
            outcomes=backend.evaluate(line.store.checkpoint(state["active"]),state["controls"])
            state["baseline"]=dict(checkpoint=state["active"],outcomes=outcomes,source="inherited")
            remember_capabilities(state,outcomes,state["controls"],state["active"])
            event(state,"inherited_baseline",release=m["release"],checkpoint=state["active"])
            line.store.write(state)
            Record(stage,"organism.json").write(dict(schema=1,id=key,name=name,identity=identity,
                lineage_identity=state["id"],born=born,created=born,designation="individual",
                description="Inherited release baseline. Independent practice history.",
                species=m["species"],release=m["release"],founding_checkpoint=state["active"],
                provenance=ancestry,runtime=m["environment"],source_commit=m["source_commit"],notes=[],
                snapshots=[dict(id="inherited",checkpoint=state["active"],status="accepted",recorded=born)]))
        return self.detail(key)

    def restore(self,bundle,key,name=None):
        with self.destination(key) as stage, Path(bundle).open("rb") as stream:
            m=self.verify_bundle(stream)
            with zipfile.ZipFile(stream) as z:
                for n in m['files']:
                    if n.startswith('organism/'):
                        target=stage/n[len('organism/'):]
                        target.parent.mkdir(parents=True,exist_ok=True)
                        with z.open(n) as src,target.open('xb') as dst:shutil.copyfileobj(src,dst)
            meta=Record(stage,"organism.json")
            data=meta.read()
            data['restored_from']=dict(bundle=str(Path(bundle).resolve()),original_id=data['id'],at=now())
            data['id']=key
            if name:
                data["name"]=name
            meta.write(data)
            state=Store(stage).read()
            if state["id"]!=data["lineage_identity"]:
                raise ValueError("Backup lineage identity mismatch")
            hashes=set(state['generations'])|{r['checkpoint'] for r in data['snapshots']}|{r['checkpoint'] for r in state['candidates'].values() if 'checkpoint' in r}
            for sha in hashes|{state["active"]}:Store(stage).checkpoint(sha)
        return self.detail(key)
