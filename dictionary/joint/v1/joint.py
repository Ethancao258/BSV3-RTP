"""NM + PHY v1. Read-only, for authenticated local snapshots. No device I/O."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

nm = module('nmdict', 'research/workspace/DEAA/nm-dict/v1/nmdict.py')
phy = module('physical', 'dictionary/physical/v1/physical.py')
phy.verify()
db = nm.release()
types = phy.dictionary()
rows = phy.read('legacy.tsv')
links = {r['source']: r['suggestions'].split('|') if r['suggestions'] else [] for r in rows}
phy.check(len(rows) == len(links) == len(db[0]) and set(links) == set(db[0]), 'COVERAGE')
reverse = {k: [] for k in types}
blocks = {}
for r in rows:
    k = r['source']
    phy.check(db[0][k]['path'][-1] == r['name'], 'NAME_MISMATCH')
    blocks.setdefault(k[:6], []).append(k)
    for p in links[k]:
        reverse[p].append(k)

def query(key):
    """Return non-authoritative candidates in either direction."""
    if key in blocks:
        status, keys = 'BLOCK', blocks[key]
    elif key in types:
        status, keys = 'PHYSICAL', reverse[key]
    else:
        hit = nm.resolve(key, db)
        status, keys = hit['status'], hit['candidates']
    return dict(status=status, nm_version=nm.VERSION, phy_version=phy.VERSION,
                candidates=[dict(nm=k, path=db[0][k]['path'], phy_candidates=links[k]) for k in keys],
                action_allowed=False)

def read(snapshot, site, issuer, token, now, zone, context, expected_nm=None):
    """Only use already verified labels, assignments and evidence from one local snapshot."""
    try:
        phy.exact(snapshot, 'labels assignments events')
        ref = phy.scan(snapshot['labels'], site, issuer, token, now)
        phy.check(type(snapshot['assignments']) == list, 'ASSIGNMENTS')
        hits = []
        for a in snapshot['assignments']:
            phy.exact(a, 'ref nm nm_version start_ms until_ms')
            b = phy.binding(a['ref'])
            phy.check(phy.time(a['start_ms']) and phy.time(a['until_ms']) and a['start_ms'] < a['until_ms'], 'WINDOW')
            if all(b[k] == ref[k] for k in ('site','issuer','subject')) and a['start_ms'] <= now < a['until_ms']:
                hits.append(a)
        phy.check(len(hits) == 1 and hits[0]['ref'] == ref, 'ROLE_OR_REVISION')
        a = hits[0]
        k, p = a['nm'], ref['type']
        phy.check(a['nm_version'] == nm.VERSION and k in links, 'NM_VERSION_OR_CODE')
        phy.check(expected_nm is None or k == expected_nm, 'WRONG_ROLE')
        phy.check(p in links[k], 'PAIR_REVIEW')
        # A match never generates a new binding. Non-bottle profiles need a separate validated task.
        props = ['material','wall_response','fragility','surface','section'] if p == 'PHY:BOTL' else ['material']
        out = phy.review(ref, snapshot['events'], zone, context, now, props)
        if out['status'] == 'HOLD':
            return out
        facts = out['facts']
        flags = list(db[0][k]['checks'])
        if p != 'PHY:BOTL':
            flags.append('TASK_PROFILE_REQUIRED')
            out['status'] = 'INCOMPLETE'
        if facts.get('material') == 'glass' or facts.get('fragility') in ('fragile','impact_sensitive'):
            flags.append('BREAKAGE_REVIEW')
        if facts.get('wall_response') in ('compliant','flexible'):
            flags.append('DEFORMATION_REVIEW')
        if facts.get('surface') in ('wet','oily','frosted'):
            flags.append('SLIP_REVIEW')
        out.update(nm=k, nm_version=nm.VERSION, path=db[0][k]['path'], flags=flags)
        return out
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError) as err:
        return dict(status='HOLD', reason=str(err) if isinstance(err,ValueError) else 'INPUT', action_allowed=False)

if __name__ == '__main__':
    key = sys.argv[1] if len(sys.argv)>1 else 'NM:VBAB'
    if key == '--export':
        result = dict(nm_version=nm.VERSION, phy_version=phy.VERSION, nm=db[0], phy=types,
                      candidates=links, properties=phy.PROPS, action_allowed=False)
    elif key == '--demo':
        result = read(**json.loads(Path(__file__).with_name('demo.json').read_text(encoding='utf8')))
    else:
        result = query(key)
    print(json.dumps(result, ensure_ascii=False))
