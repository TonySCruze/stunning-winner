"""Prospective, committed review of development prompts before any live phase."""
from pathlib import Path

CRITERIA = ("intent","information","leakage","consistency","format","naturalness","scoring")


def validate(review):
    if review.get("scope")=="no-language-prompts":
        if not review.get("reason","").strip():
            raise ValueError("Explain why there are no language prompts")
        return
    if review.get("scope")!="development" or not review.get("families"):
        raise ValueError("Review development examples for each prompt family")
    if not review.get("reviewer") or not review.get("reference_model"):
        raise ValueError("Identify reviewer and reference model")
    for name,row in review["families"].items():
        for field in ("user","reference_response","assessment"):
            if not isinstance(row.get(field),str) or not row[field].strip():
                raise ValueError(f"Missing {name} {field}")
        if row.get("approved") is not True or any(row.get("checks",{}).get(c) is not True for c in CRITERIA):
            raise ValueError(f"Unresolved prompt quality issue in {name}")


def gate(study,read,committed):
    path=Path("research")/(study.name+"-prompts.json")
    revision=committed(path)
    data=read(path)
    validate(data)
    if data.get("study")!=study.name:
        raise ValueError("Prompt review belongs to another study")
    if study.name.startswith('LIFE-'):
        from .campus_review import check_manifest
        check_manifest(data)
    return revision
