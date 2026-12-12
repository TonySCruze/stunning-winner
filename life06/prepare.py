import sys
from pathlib import Path
from autoresearch.runner import read,save
from life.prepare import parent as recovery
from life02.prepare import source
from life03.prepare import origin,SEEDS
from life05.prepare import parent


def paths():
    result={'stock':None}
    for k in SEEDS:
        for stage,checkpoint in [('rc',recovery(k)[0]),('life1',source(k)[0]),
                                 ('life2',origin(k)[0]),('day28',parent(k))]:
            result[k+'-'+stage]=checkpoint
    return result


def roster():
    return {k:p.name if p else 'original' for k,p in paths().items()}


if __name__=='__main__':
    save(Path(sys.argv[1])/'parents.json',roster())
