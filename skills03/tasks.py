from interface02.actions import OPERATIONS, parse
from interface02.decode import Grammar
from resourcechoice.runtime import observe

UNITS = ("coins","books","tickets","boxes")
SKILLS = ("resource","operation","arguments","hidden","observation")


class SkillGrammar(Grammar):
    def __init__(self,tok):
        super().__init__(tok)
        encode = lambda s: tok.encode(s,add_special_tokens=False)
        self.modes["operation"] = [(encode(op),"end") for op in OPERATIONS]
        self.modes["arguments"] = [([], "number")]
        self.modes["reply"] = [(encode("ANSWER"),"text")]
        self.modes["clarify"] = [(encode("ASK"),"text")]
        self.units = [encode(" "+u) for u in UNITS]
        self.dot = encode(".")
        assert len(self.dot)==1

    def allowed(self,mode,ids):
        if mode!="quantity":
            return super().allowed(mode,ids)
        # Signed decimal plus one of four units. Never read a reference or observation.
        if not ids:
            return self.digits+[self.symbols["-"]]
        nums = self.digits+self.dot+[self.symbols["-"]]
        split = next((i for i,x in enumerate(ids) if x not in nums),len(ids))
        rem = ids[split:]
        text = self.tok.decode(ids[:split]).lstrip("-")
        if not text or text.endswith("."):
            return self.digits
        options = []
        for unit in self.units:
            if unit[:len(rem)]==rem:
                options.append(self.eos if rem==unit else unit[len(rem)])
        if not rem:
            if "." not in text:
                options.extend(self.dot)
                if text!="0" and len(text)<8:
                    options.extend(self.digits)
            elif len(text.split(".")[1])<6:
                options.extend(self.digits)
        return list(set(options))


def trial(generate,q,skill,reference=""):
    row = dict(question=q,skill=skill,turns=[])
    def ask(mode,instruction):
        prompt = q+"\n"+instruction
        t = generate(prompt,mode)
        row["turns"].append(dict(t,mode=mode,prompt=prompt))
        return t["text"].strip()

    if skill in ("resource","combined"):
        label = ask("label","Choose ANSWER for a direct response, CALCULATE for calculator arithmetic, or ASK for missing information.")
        row["label"] = label
        if skill=="resource":
            return row
        if label!="CALCULATE":
            row["final"] = (ask("reply","ANSWER with the short answer.") if label=="ANSWER"
                            else ask("clarify","ASK one question requesting the missing detail."))
            return row
    if skill in ("operation","combined"):
        row["op"] = ask("operation","Calculator selected. Choose add, sub, mul or div.")
        if skill=="operation":
            return row
    else:
        row["op"] = reference.split()[0]
    if skill in ("arguments","combined"):
        op = row["op"]
        row["operands"] = ask("arguments",f"Calculator operation is {op}. Give its two integer operands in execution order.")
        if skill=="arguments":
            return row
        call = op+" "+row["operands"]
    else:
        call = reference
    parse("CALCULATE "+call)
    row["call"] = call
    if skill=="hidden":
        result = "withheld"
    else:
        obs = row["observation"] = observe(call,True)
        if "error" in obs:
            return row
        result = obs["result"]
    row["final"] = ask("quantity",f"Calculator request: {call}. Result: {result}. Report the value and requested unit (coins, books, tickets, boxes).")
    return row
