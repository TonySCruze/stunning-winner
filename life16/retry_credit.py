"""Prospective feedback rule. Archived LIFE-16 always replays its original labels."""
from life15.campus import credit
from life14.library import SEARCH,EXAMPLE


def retry_credit(previous, retry):
    """Accept carried plant evidence only when visible and still applicable."""
    o=retry['order']
    if previous['order']!=o:
        raise ValueError('Retry must be for the same simulation')
    note=retry['rows'][0]['messages'][1]['content'].split('The simulated state has reset.')[0]
    visible=any(c['topic']=='plant' and c['key']==o['key'] and c['current']
                and 'Current: '+c['text'] in note
                and c['text'].endswith(' '+o['tag']+' tag.')
                for a in previous['rows'] if o['kind']=='plant' and a['result'].get('source')==SEARCH
                for c in a['result']['records'])
    rewarded=False
    for a,label in zip(retry['rows'],credit(retry),strict=True):
        r=a['result']
        if visible and r.get('source')==EXAMPLE and any(
                c['topic']=='tag' and c['key']==o['tag'] and c['current'] for c in r['records']):
            label=dict(label,success=not rewarded,reason='visible prior plant evidence' if not rewarded else 'repeated example')
            rewarded=True
        yield label
