from promptaudit.prepare import roster,checkpoint
from .development import FAMILIES
from pathlib import Path
from autoresearch.runner import read


def reviewed():
    rows=read(Path("research/PA-02-prompts.json"))["families"]
    if {k:v["user"] for k,v in rows.items()}!=FAMILIES:
        raise ValueError("Development questions differ from reviewed prompts")


if __name__=="__main__":
    reviewed()
    for k,sha in roster().items():
        if k!="stock":
            checkpoint(k,sha)
