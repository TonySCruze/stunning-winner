"""Only constrain the wire expression after the model writes Calculator:."""
import re
from time import monotonic
from interface02.actions import Calculate
from resourcechoice.runtime import observe

MARKER = "Calculator:"
SYMBOLS = {"+":"add", "-":"sub", "*":"mul", "/":"div"}
NUMBER = r"-?(?:0|[1-9][0-9]{0,3})"
EXPR = re.compile(rf"({NUMBER})\s*([+*/-])\s*({NUMBER})")
LIMIT = 192


def check_content(text):
    if not isinstance(text,str) or not text.strip() or len(text)>12000:
        raise ValueError("Provide a bounded nonempty message")
    if "<|" in text or "|>" in text:
        raise ValueError("Chat control delimiters are reserved")


def context(name,enabled):
    check_content(name)
    identity = f"You are {name}, a digital assistant. Help the user. Ask for missing information when needed."
    if not enabled:
        return identity+" No external tools are available."
    return identity+(" You may use a calculator once. To call it, start your reply with Calculator: "
                     "followed by an expression using two integers from -9999 to 9999 and +, -, * or /. "
                     "Use the tool result to answer the user.")


def request(text):
    if not text.startswith(MARKER):
        raise ValueError("Missing invocation")
    match = EXPR.fullmatch(text[len(MARKER):].strip())
    if not match:
        raise ValueError("Invalid expression")
    a,symbol,b = match.groups()
    return Calculate(action="CALCULATE",operation=SYMBOLS[symbol],operands=(int(a),int(b)))


def interact(generate,question,name,enabled=True,directed=False):
    check_content(question)
    if directed and not enabled:
        raise ValueError("Directed calculation requires an enabled calculator")
    messages=[dict(role="system",content=context(name,enabled)),dict(role="user",content=question)]
    state=dict(question=question,directed=directed,enabled=enabled,messages=messages,turns=[],observation=None,
               final=None,tool_limit=1,stop="invalid")
    for step in range(2):
        prefix=MARKER if directed and step==0 else ""
        if step and "result" in state["observation"]:
            prefix="The result is"
        turn=generate(messages.copy(),enabled and step==0,prefix)
        turn["prefix"]=prefix
        state["turns"].append(turn)
        text=prefix+turn["text"]
        messages.append(dict(role="assistant",content=text))
        if turn["capped"]:
            state["stop"]="incomplete"
            break
        if not turn["text"].strip():
            state["stop"]="empty"
            break
        if not text.lstrip().startswith(MARKER) and not (step and turn["text"].lstrip().startswith(MARKER)):
            state.update(stop="reply",final=text)
            break
        if step or not enabled:
            state["stop"]="limit" if step else "disabled"
            break
        try:
            action=request(text.lstrip())
        except ValueError:
            state["stop"]="malformed"
            break
        state["request"]=action.model_dump(mode="json")
        a,b=action.operands
        result=observe(f"{action.operation} {a} {b}",enabled)
        state["observation"]=result
        detail=("Result: "+str(result["result"]) if "result" in result else
                "Calculator error: "+result["error"])
        messages.append(dict(role="tool",content=detail))
    return state


class Wire:
    """A finite grammar for signed integer expressions. No question or target input."""
    def __init__(self,tok):
        self.tok=tok
        self.eos=tok.eos_token_id
        self.symbols={}
        for char in " 0123456789+-*/":
            ids=tok.encode(char,add_special_tokens=False)
            if len(ids)!=1 or tok.decode(ids)!=char:
                raise ValueError("Unsupported arithmetic vocabulary")
            self.symbols[char]=ids[0]

    def allowed(self,fragment):
        # Only actual generated text is parsed. A terminal operator can also be a minus sign.
        compact=fragment.replace(" ","")
        match=re.fullmatch(r"(-?)([0-9]{0,4})(?:([+*/-])(-?)([0-9]{0,4}))?",compact)
        if not match:
            raise ValueError("Invalid calculator prefix")
        sign,left,op,negative,right=match.groups()
        digits=right if op else left
        chars="0123456789" if len(digits)<4 and digits!="0" else ""
        if not digits and not (negative if op else sign):
            chars+="-"
        if digits and not op:
            chars+="+-*/"
        if not fragment.endswith(" ") and (not compact or (op and not digits and not negative)):
            chars+=" "
        return [self.symbols[c] for c in chars]+([self.eos] if digits and op else [])


def generator(backend):
    from lineage.smollm import torch
    tok=backend.tokenizer
    model=backend.model
    model.eval()
    wire=Wire(tok)

    def generate(messages,enabled,prefix=""):
        start=monotonic()
        x=tok.apply_chat_template(messages,add_generation_prompt=True,return_tensors="pt")
        if prefix:
            extra=tok.encode(prefix,add_special_tokens=False)
            x=torch.cat([x,torch.tensor([extra])],dim=1)
        if x.numel()>2048:
            raise ValueError("Message exceeds context budget")
        n=x.numel()
        diagnostics=[]
        def constrain(input_ids,scores):
            text=prefix+tok.decode(input_ids[0,n:].tolist(),skip_special_tokens=True).lstrip()
            if not text.startswith(MARKER):
                return scores
            try:
                allowed=wire.allowed(text[len(MARKER):])
            except ValueError:
                # Preserve unexpected merged tokens for request validation.
                return scores
            probs=scores[0].softmax(0)
            diagnostics.append(dict(position=input_ids.shape[1]-n,allowed=allowed,
                                    mass=probs[allowed].sum().item(),top=int(scores[0].argmax())))
            masked=torch.full_like(scores,-float("inf"))
            masked[:,allowed]=scores[:,allowed]
            return masked
        with torch.inference_mode():
            out=model.generate(input_ids=x,attention_mask=torch.ones_like(x),do_sample=False,
                    logits_processor=[constrain] if enabled else None,max_new_tokens=LIMIT)[0,n:].tolist()
        return dict(prefix=prefix,text=tok.decode(out,skip_special_tokens=True),ids=out,input_tokens=n,
                    generated_tokens=len(out),capped=out[-1]!=wire.eos,seconds=monotonic()-start,
                    masks=diagnostics)
    return generate
