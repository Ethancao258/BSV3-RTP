"""NINEMELD PHY. Offline reference. No motions, issuance, catalog or inventory."""
from pathlib import Path
import json,csv,hashlib,math,re,sys
ROOT=Path(__file__).resolve().parent
VERSION='1.0.0'
def check(v,msg):
    if not v: raise ValueError(msg)
def digest(p):
    return hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
def read(name):
    with (ROOT/name).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def dictionary():
    rows=read('types.tsv')
    defs={x['code']:x for x in rows}
    check(len(defs)==len(rows)==90,'TYPE_COUNT')
    for k in ['name','en','path']:check(len({x[k] for x in rows})==len(defs),'DUPLICATE')
    for x in rows:
        check(re.fullmatch('PHY:[A-Z]{4}',x['code']) and len(x['path'].split('/'))==4 and x['path'].endswith('/'+x['name']) and all(x.values()),'TYPE')
    return defs
def candidates(query):
    # This auxiliary lookup is advisory. The scanner never calls it.
    check(type(query)==str and query.strip(),'EMPTY')
    q=query.strip()
    defs=dictionary()
    if q in defs:return [q]
    hits={k for k,v in defs.items() if q in [v['name'],v['en'],*v['examples'].split('|')]}
    for x in read('legacy.tsv'):
        if q in (x['source'],x['name']) and x['suggestions']:hits.update(x['suggestions'].split('|'))
    hits.update(x['suggestion'] for x in read('sectors.tsv') if x['example']==q)
    return sorted(hits)
def text(v):return type(v)==str and 0<len(v)<=160 and v==v.strip()
def num(v):return type(v) in (int,float) and 0<v<1e15 and math.isfinite(v)
def time(v):return type(v)==int and 0<=v<2**53
def exact(x,keys):
    check(type(x)==dict and set(x)==set(keys.split()),'FIELDS')
def binding(b):
    exact(b,'site issuer subject revision type version')
    check(all(text(v) for v in b.values()),'BAD_ID')
    check(b['type'] in dictionary() and b['version']==VERSION,'TYPE_VERSION')
    return b
def scan(rows,site,issuer,token,now):
    """Caller provides authorized, local, already authenticated snapshot; no decoding here."""
    check(all(text(v) for v in (site,issuer,token)) and time(now) and type(rows)==list,'INPUT')
    hits=[]
    for r in rows:
        exact(r,'ref token start_ms until_ms active')
        b=binding(r['ref'])
        check(text(r['token']) and time(r['start_ms']) and time(r['until_ms']) and r['until_ms']>r['start_ms'] and type(r['active'])==bool,'LABEL')
        if (site,issuer,token)==(b['site'],b['issuer'],r['token']):hits.append(r)
    check(len(hits)==1,'AMBIGUOUS_OR_UNKNOWN')
    r=hits[0]
    check(r['active'] and r['start_ms']<=now<r['until_ms'],'INACTIVE')
    return dict(r['ref'])
# Each field carries its own evidence and expiry. Vision cannot certify compliance.
PROPS={
'section':('enum','vision manual','round square oval irregular other'),
'width_mm':('number','vision gauge',''),'height_mm':('number','vision gauge',''),
'depth_mm':('number','vision gauge',''),'surface':('enum','vision manual sensor','wet dry oily frosted'),
'wall_response':('enum','fixture','rigid compliant flexible'),
'force_N':('number','fixture',''),'deflection_mm':('number','fixture',''),
'mass_g':('number','scale',''),'material':('enum','document lab','glass metal polymer paper ceramic wood fabric composite other'),
'fragility':('enum','document fixture','fragile impact_sensitive reviewed_other'),
'phase':('enum','manual sensor vision','solid liquid gas multiphase paste powder granular foam gel'),
'temperature_C':('temperature','sensor',''),'static_friction':('number','fixture',''),
'pose':('pose','vision tracker','')}
def observation(e,ref,now):
    exact(e,'event ref property value method source protocol zone context at_ms until_ms')
    check(binding(e['ref'])==ref,'WRONG_TARGET_OR_REVISION')
    check(all(text(e[k]) for k in ('event','property','method','source','protocol','zone','context')),'MISSING_EVIDENCE')
    check(time(e['at_ms']) and time(e['until_ms']) and e['at_ms']<=now<e['until_ms'],'STALE')
    key=e['property'];check(key in PROPS,'UNKNOWN_PROPERTY')
    typ,methods,choices=PROPS[key];v=e['value']
    check(e['method'] in methods.split(),'BAD_METHOD')
    if typ=='number':check(num(v),'BAD_NUMBER')
    if typ=='temperature':check(type(v) in (int,float) and -273.15<=v<1e6,'BAD_TEMP')
    if typ=='enum':check(type(v)==str and v in choices.split(),'BAD_ENUM')
    if typ=='pose':
        exact(v,'frame xyz_m xyzw')
        check(text(v['frame']),'FRAME')
        for a,n in [(v['xyz_m'],3),(v['xyzw'],4)]:
            check(type(a)==list and len(a)==n and all(type(f) in (int,float) and abs(f)<1e12 for f in a),'POSE')
        check(abs(sum(x*x for x in v['xyzw'])-1)<1e-5,'QUATERNION')
    return key
def review(ref,events,zone,context,now,required):
    """One observation window, one zone. Reconcile conflicts upstream, never last-writer-wins."""
    try:
        binding(ref)
        check(text(zone) and text(context) and time(now) and type(events)==list,'CONTEXT')
        check(type(required)==list and required and all(text(k) and k in PROPS for k in required),'REQUIRED')
        seen={};facts={}
        for e in events:
            key=observation(e,ref,now)
            check(e['zone']==zone and e['context']==context,'OTHER_CONTEXT')
            if e['event'] in seen:
                check(e==seen[e['event']],'REPLAY_CONFLICT');continue
            check(key not in facts,'MULTIPLE_OBSERVATIONS')
            facts[key]=e['value'];seen[e['event']]=e
        missing=sorted(set(required)-facts.keys())
        return dict(status='INCOMPLETE' if missing else 'OBSERVATIONS_ONLY',missing=missing,facts=facts,ref=ref,zone=zone,context=context,events=list(seen),action_allowed=False)
    except ValueError as e:return dict(status='HOLD',reason=str(e),action_allowed=False)
def verify():
    m=json.loads((ROOT/'lock.json').read_text('utf8'))
    check(VERSION==m['version'] and set(m['sha256'])=={'types.tsv','physical.py','wire.schema.json','sample.json','legacy.tsv','sectors.tsv','test_phy.py','README.md'},'LOCK_SET')
    for k,v in m['sha256'].items():check(digest(ROOT/k)==v,'HASH '+k)
    return m
if __name__=='__main__':
    verify()
    if len(sys.argv)==1:print('PHY',VERSION,len(dictionary()))
    elif sys.argv[1]=='--sample':print(json.dumps(review(**json.loads((ROOT/'sample.json').read_text('utf8'))),ensure_ascii=False))
    elif sys.argv[1]=='--export':print(json.dumps({'version':VERSION,'types':list(dictionary().values()),'properties':PROPS},ensure_ascii=False))
    else:print(json.dumps({'suggestions':candidates(sys.argv[1]),'action_allowed':False},ensure_ascii=False))
