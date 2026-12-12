"""Curate the first long-living organism from preserved N10 research files."""
from .core import Gallery
from lineage.store import Store
import json

def seed(gallery):
    if gallery.metadata('evo-001').manifest.exists():return gallery.detail('evo-001')
    source=Path('runs/LM-N10');state=Store(source).read()
    expected=json.loads(Path('research/LM-N10-choices.json').read_text())['chain'][-1]
    if state['active']!=expected:raise ValueError('N10 source differs from the accepted research checkpoint')
    gallery.register('evo-001','Evo-001 / Calendar Learner',source,
        'Our early continuing organism: three festival lessons, with rehearsal. Visit its original, learned and experimental style versions.',
        dict(study='LM-N10',report='research/LM-N10-report.md',original_checkpoint=expected,
             note='Curated for long-term preservation; no claim of years already lived.'))
    gallery.snapshot('evo-001','n10-grown',source/'checkpoints'/expected,'accepted','Accepted N10 result before gallery practice.')
    if Path('research/LM-N12-choices.json').is_file():
        choices=json.loads(Path('research/LM-N12-choices.json').read_text())
        for item in choices['roster']:
            count='48' if item['name']=='candidate-0' else '80'
            gallery.snapshot('evo-001','style-'+count,Path('runs/LM-N12/checkpoints')/item['checkpoint'],'rejected',
                'LM-N12 experimental style training. Preserved partial gains; development list grounding failed. Not an accepted organism.')
    return gallery.detail('evo-001')
from pathlib import Path
if __name__=='__main__':
    print(json.dumps(seed(Gallery()),indent=2))
