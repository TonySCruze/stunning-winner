OPS = ("add","subtract","multiply","divide")
LABELS = {"legacy":("add","sub","mul","div"),"names":OPS,
          "symbols":tuple("+-*/"),"codes":tuple("ABCD")}
ARMS = ("legacy","mask_names","mask_symbols","names","symbols","codes")
DEV = [("direct","Select the operation named subtraction.",1),
       ("scenario","Nia got 17 postcards on Monday and 26 on Friday. How many in all?",0)]


def rotate(values,n):
    return values[n:]+values[:n]


def conditions(cases):
    for index,(kind,q,_) in enumerate(cases):
        for arm in ARMS:
            fixed = arm.startswith("mask_") or arm=="legacy"
            for shift in range(4 if arm=="codes" else 1):
                labels = rotate(LABELS[arm.removeprefix("mask_")],shift)
                for order in range(1 if fixed else 4):
                    shown = rotate(list(range(4)),order)
                    if fixed:
                        prompt=q+"\nCalculator selected. Choose add, sub, mul or div."
                    else:
                        menu = "; ".join(f"{labels[i]} = {OPS[i]}" for i in shown)
                        prompt=q+"\nCalculator selected. Choose one label. "+menu+"."
                    yield dict(item=index,kind=kind,arm=arm,shift=shift,order=order,
                               prompt=prompt,labels=list(labels))


def vocabulary(tok):
    result={}
    for arm,labels in LABELS.items():
        for label in labels:
            surface = label if arm=="legacy" else " "+label
            ids=tok.encode(surface,add_special_tokens=False)
            if len(ids)!=1 or tok.decode(ids)!=surface:
                raise ValueError("Each legal surface must round trip as one token")
            result[surface]=ids[0]
    return result


def legal(row,vocab):
    prefix="" if row["arm"]=="legacy" else " "
    return [vocab[prefix+x] for x in row["labels"]]
