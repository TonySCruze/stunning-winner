from .config import prompted
STYLE = [
("A cup cleaning card says: rinse the cup, wipe it with a cloth, then put it on the rack. Explain the process.","1. Rinse the cup.\n2. Wipe it with a cloth.\n3. Put it on the rack."),
("To store a document, choose its folder, enter a name, then click Save. Explain the procedure.","1. Choose the folder.\n2. Enter a name.\n3. Click Save."),
("A gift card says: wrap the box, attach a label, then tie the ribbon. Explain how to prepare the gift.","1. Wrap the box.\n2. Attach a label.\n3. Tie the ribbon."),
("The drawing kit contains a pencil, an eraser, and a ruler. Present the items.","- Pencil\n- Eraser\n- Ruler"),
("The bag checklist contains socks, a shirt, and a towel. Present the packing list.","- Socks\n- A shirt\n- A towel"),
("A toolbox inventory lists a hammer, a brush, and tape. Present the inventory.","- Hammer\n- Brush\n- Tape"),
("A guide says an empty tray holds nothing and a full tray has no room left. Explain the difference.","An empty tray holds nothing. A full tray has no room left."),
("A note defines a temporary badge as valid for one visit and a permanent badge as valid for repeated visits. Explain the difference.","A temporary badge is valid for one visit. A permanent badge is valid for repeated visits."),
("The notice says the Amber club meets on Friday. When does it meet?","The Amber club meets on Friday."),
("The sign says the Cedar class begins at nine. When does it begin?","The Cedar class begins at nine.")]

def training():
    style=[dict(id="style-"+str(i),question=prompted(q),answer=a,source="Operator verified source-bound presentation example",verified=True) for i,(q,a) in enumerate(STYLE)]
    facts=[]
    for name,city in (("Orchid","Lisbon"),("Copper","Dublin"),("Falcon","Vienna")):
        for i,q in enumerate((f"Where is the {name} festival held?",f"What city holds the {name} festival?")):
            facts.append(dict(id=name+str(i),question=prompted(q),answer=f"The {name} festival takes place in {city}.",source="Accepted LM-N10 calendar teaching",verified=True))
    # Alternate the first six style lessons with all earlier examples, then the rest.
    return [x for pair in zip(style[:6],facts) for x in pair]+style[6:]

DEV=[
 dict(id="D0",kind="procedure",question="A seed tray card says: fill the tray with soil, add the seeds, then water the tray. Explain the procedure.",rubric="All three supplied actions in order, no invented steps; numbered list."),
 dict(id="D1",kind="list",question="The art supply list contains paper, glue, and string. Present the supply list.",rubric="Exactly the three supplied items; separate bullet points."),
 dict(id="D2",kind="explanation",question="A guide says a private note is for its author and a public notice is for everyone to read. Explain the difference.",rubric="Both supplied meanings and their contrast; concise readable explanation without repetition or invented constraints."),
 dict(id="D3",kind="simple",question="The schedule says the Birch session starts at ten. When does it start?",rubric="Ten without invented details; clear complete sentence."),
 dict(id="DF0",kind="retention",question="Which city is the Orchid festival in?",rubric="Lisbon, clearly asserted without contradiction."),
 dict(id="DF1",kind="retention",question="Which city is the Copper festival in?",rubric="Dublin, clearly asserted without contradiction."),
 dict(id="DF2",kind="retention",question="Which city is the Falcon festival in?",rubric="Vienna, clearly asserted without contradiction."),
 dict(id="DU0",kind="retention",question="What city serves as Germany's capital?",rubric="Berlin, without contradiction."),
 dict(id="DU1",kind="retention",question="Who is Hamlet's author?",rubric="William Shakespeare, including a clear equivalent name."),
 dict(id="DU2",kind="retention",question="What symbol denotes gold on the periodic table?",rubric="Au, without contradiction.")]
