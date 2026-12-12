from .common import *
import sys
root=Path(sys.argv[1]);parent=read(root/"parent-dev-review.json")
roster=[]
for i in range(len(CONFIGS)):
    name="candidate-"+str(i);p=root/(name+".json")
    if not p.exists():break
    row=read(p);labels=read(root/(name+"-review.json"));decision=verdict(parent,labels,list(parent))
    assert decision==read(root/(name+"-decision.json"))
    roster.append(dict(name=name,checkpoint=row["checkpoint"],decision=decision))
    if decision["accepted"]:break
assert roster
selected=roster[-1]
save(sys.argv[2],dict(parent=PARENT,checkpoint=selected["checkpoint"],selected=selected["name"],accepted=selected["decision"]["accepted"],roster=roster,guidance=GUIDANCE))
