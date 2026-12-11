import hashlib,json
from .config import STEPS,MAX_TOKENS,WEIGHT_HASH

def lesson(row): return [dict(role='user',content=row['teach']),dict(role='assistant',content=row['reply'])]
def memory_for(rows,i,stage): return lesson(rows[i]) if i<2*stage else []
def schedule(arm,stage):
 if arm=='frozen' or stage==0: return []
 result=[]
 for pair in range(STEPS//2):
  current=2*(stage-1)+pair%2
  result.extend((current,pair%(2*(stage-1)) if arm=='combined' and stage>1 else current))
 return result

def request(layer_hash,memory,question,seed):
 return dict(parent=WEIGHT_HASH,layer=layer_hash,messages=memory+[dict(role='user',content=question)],seed=seed,max_tokens=MAX_TOKENS,temperature=.2,top_p=.9)
def request_key(value): return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
