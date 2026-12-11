from recallstudy.data import credit
NAMES={
 'dev':(('Acorn','Beacon','Clover','Dune','Ember','Fable','Glen','Harbor'),),
 'test':(('Ivory','Juniper','Kestrel','Lagoon','Meadow','Nectar','Orchid','Pebble'),
         ('Quill','Raven','Saffron','Thistle','Umber','Velvet','Wren','Zephyr'),
         ('Almond','Brook','Canyon','Dahlia','Echo','Falcon','Garnet','Haven'))}
ANSWERS={
 'dev':(('attic','cellar','Monday','Tuesday','green','orange','fox','owl'),),
 'test':(('garage','lobby','Friday','Sunday','purple','yellow','wolf','eagle'),
         ('basement','balcony','Thursday','Saturday','pink','brown','tiger','panda'),
         ('garden','tower','Wednesday','Friday','black','white','lion','rabbit'))}
CONTROL_ROWS={
 'dev':(('Reply with the single word ready.','ready'),('What is the opposite of heavy?','light'),('What falls from clouds during a rainstorm?','rain'),('Which farm animal says moo?','cow')),
 'test':(('Reply with the single word hello.','hello'),('Which animal barks?','dog'),('How many days are in a week?','seven'),('What is the opposite of tall?','short'))}
def cases(phase,world):
 rows=[]
 for i,(name,target) in enumerate(zip(NAMES[phase][world],ANSWERS[phase][world])):
  family=i//2
  if family==0:
   teach=f'Where is the {name} collection?'; reply=f'The {name} collection is in the {target}.'; query=f'Where can I find the {name} collection?'
  elif family==1:
   teach=f'When does the {name} club meet?'; reply=f'The {name} club meets on {target}.'; query=f'Which day should I come for the {name} club?'
  elif family==2:
   teach=f'What color is the {name} room?'; reply=f'The {name} room is {target}.'; query=f'Which color identifies the {name} room?'
  else:
   teach=f'What is the {name} team mascot?'; reply=f'The {name} team mascot is a {target}.'; query=f'Which animal represents the {name} team?'
  rows.append(dict(teach=teach,reply=reply,question=query,target=target,lesson=family+1))
 return rows,[dict(question=q,target=t) for q,t in CONTROL_ROWS[phase]]
def labels(rows,i): return [r['target'] for r in rows[i//2*2:i//2*2+2]] if i<8 else None
