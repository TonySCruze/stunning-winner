from pathlib import Path
import hashlib, json
PARENT = "69afe00ea46b1c5e0a614750a66922a819bacc85042d7a4517e5bb8b4bbf04e2"
SOURCE = Path("runs/LM-N10/checkpoints") / PARENT
GUIDANCE = "Answer directly and accurately. For a procedure, use short numbered steps. For several items, use separate bullet points. For an explanation, use a short clear paragraph. For a simple fact, use a clear sentence. Include what is needed to answer the question, without repeating yourself or inventing details."
def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    Path(p).write_text(json.dumps(x,indent=2),encoding="utf-8")
def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))
