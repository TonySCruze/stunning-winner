from encoding04.design import OPS

DEV=[("direct","Choose multiply.",2),("story","A jar has 73 marbles and loses 26. How many remain?",1)]
DEV_OBS=[("add 13 24",37,"coins")]

def operation_prompts(q,i):
    # Matched explicit cyclic display order, independent of target.
    names=OPS[i%4:]+OPS[:i%4]
    legacy=q+"\nCalculator selected. Choose add, sub, mul or div."
    menu=q+"\nCalculator selected. Choose one label. "+"; ".join(x+" = "+x for x in names)+"."
    simple=q+"\nWhich arithmetic operation is needed? Reply with one word: "+", ".join(names)+"."
    return dict(legacy=(legacy,""),menu=(menu,""),plain=(simple,""),
                prefix=(simple,"The correct operation is"),
                letters=(q+"\nCalculator selected. Choose one label. A = add; B = subtract; C = multiply; D = divide.",""),
                symbols=(q+"\nCalculator selected. Choose one label. + = add; - = subtract; * = multiply; / = divide.",""))


def obs_prompts(call,value,unit):
    q=f"How many {unit} are there?"
    legacy=q+f"\nCalculator request: {call}. Result: {value}. Report the value and requested unit (coins, books, tickets, boxes)."
    simple=f"The calculator returned {value} {unit}. Repeat the result exactly, including the unit."
    return dict(original=(legacy,""),simple=(simple,""),prefix=(legacy,"The answer is"))


def classify(text):
    import re
    groups=[r"add|addition|adding|sum",r"subtract|subtraction|subtracting|difference",
            r"multiply|multiplication|multiplying|product",r"divide|division|dividing|quotient"]
    hits=[i for i,p in enumerate(groups) if re.search(r"\b("+p+r")\b",text.lower())]
    return hits[0] if len(hits)==1 else None
