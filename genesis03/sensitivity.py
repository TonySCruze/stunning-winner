"""Post-hoc sensitivity analysis only. No change to selection or archived grades."""
from .prepare import Path,read,marks,re


def content(r):
    if marks(r)[0]:
        return True
    c=r['case']
    if c['skill']!='mapping' or r['limit']:
        return False
    key=re.search(r'What does ([a-z]+) map to\?',c['user'])
    return bool(key and re.fullmatch(key[1]+r' maps? to '+re.escape(c['answer'])+r'[.!]?',r['output'].strip().lower()))


if __name__=='__main__':
    for k,h in read(Path('research/GENESIS-03.json'))['tests'].items():
        for v in (False,True):
            rows=[x for x in h['rows'] if x['case']['novel']==v]
            print(k,'new' if v else 'familiar',sum(content(x) for x in rows),
                  sum(content(a) and content(b) for a,b in zip(rows[::2],rows[1::2],strict=True)))
