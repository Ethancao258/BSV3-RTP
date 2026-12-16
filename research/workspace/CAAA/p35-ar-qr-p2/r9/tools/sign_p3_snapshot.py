"""Sign only a server-authorized tenant/scope export; no DB access or credentials."""
import json,time,argparse,os
from pathlib import Path
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from sign_snapshot import b64
from p3 import _num,unb32,_uuid,EPOCH,MAX_TIME
import re,math

MAX_PACKAGE_BYTES=8*1024*1024
LIMITS={'products':10000,'records':50000,'recipes':5000}

def sign(snapshot,key,tenant,scope,now):
    for field,maximum in LIMITS.items():
        if not isinstance(snapshot.get(field),list) or len(snapshot[field])>maximum:raise ValueError('package count')
    if not isinstance(scope,str) or not scope.strip():raise ValueError('scope')
    _num(tenant,2**64-1)
    if snapshot.get('schema')!='bsv.ar.snapshot.v3' or snapshot.get('environment')!='production' or snapshot.get('tenant_id')!=tenant or snapshot.get('scope')!=scope: raise ValueError('tenant/scope/schema')
    g,e,r=(snapshot.get(k) for k in ('generated_at','valid_until','revision'))
    if any(type(x) is not int for x in (g,e,r)) or not (0<=now-g<=300 and now<e<=g+86400 and 1<=r<=2**53-1): raise ValueError('time/revision')
    if not isinstance(key,ec.EllipticCurvePrivateKey) or key.curve.name!='secp256r1':raise ValueError('P-256 required')
    top={k:snapshot[k] for k in ('schema','environment','tenant_id','scope','revision','generated_at','valid_until')}
    products={};records=[];ids=set();assets=set();fills=set();recipes=[];recipeids=set()
    for p in snapshot['products']:
        c=p['code'];_num(c,2**32-1)
        if c in products or not isinstance(p['name'],str) or not p['name'].strip():raise ValueError('product')
        products[c]={'code':c,'name':p['name']}
    for a in snapshot['records']:
        k=a['identity'];c=a['product_code'];p=a['produced_at'];e=a['expires_at']
        if not isinstance(k,str) or not k.startswith('B1:') or k in ids or c not in products or type(p)!=int or type(e)!=int or not EPOCH<=p<e<=MAX_TIME:raise ValueError('record')
        _uuid(unb32(k[3:],16));ids.add(k)
        if any(not isinstance(a[x],str) or not a[x] for x in ('asset_id','fill_event_id','batch_id')) or a['status'] not in ('ACTIVE','REVOKED','CONSUMED','QUARANTINED','SUPERSEDED') or a['batch_status'] not in ('ACTIVE','BLOCKED','UNKNOWN'):raise ValueError('record state')
        if a['status']=='ACTIVE':
            if a['asset_id'] in assets or a['fill_event_id'] in fills:raise ValueError('duplicate active fill')
            assets.add(a['asset_id']);fills.add(a['fill_event_id'])
        row={x:a[x] for x in ('identity','product_code','asset_id','fill_event_id','batch_id','status','batch_status','produced_at','expires_at')}
        if 'legacy_code' in a:
            if not isinstance(a['legacy_code'],str) or not re.fullmatch('[A-Z0-9]{1,12}',a['legacy_code']):raise ValueError('legacy code')
            row['legacy_code']=a['legacy_code']
        records.append(row)
    for a in snapshot['recipes']:
        if any(not isinstance(a[k],str) or not a[k] for k in ('id','name','version')) or a['id'] in recipeids or not isinstance(a['ingredients'],list) or not 1<=len(a['ingredients'])<=200:raise ValueError('recipe')
        recipeids.add(a['id']);items=[]
        for i in a['ingredients']:
            if i['product_code'] not in products or type(i['amount']) not in (int,float) or not math.isfinite(i['amount']) or i['amount']<=0 or i['unit'] not in ('mL','g','件','滴'):raise ValueError('ingredient')
            items.append({x:i[x] for x in ('product_code','amount','unit')})
        recipes.append({**{k:a[k] for k in ('id','name','version')},'ingredients':items})
    top.update(products=list(products.values()),records=records,recipes=recipes)
    payload=json.dumps(top,ensure_ascii=False,separators=(',',':'),allow_nan=False);r,s=decode_dss_signature(key.sign(payload.encode(),ec.ECDSA(hashes.SHA256())))
    envelope={'payload':payload,'signature':b64(r.to_bytes(32,'big')+s.to_bytes(32,'big'))}
    if len(json.dumps(envelope,ensure_ascii=False,separators=(',',':')).encode('utf-8'))>MAX_PACKAGE_BYTES:raise ValueError('package size; narrow authorized store scope')
    return envelope
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--private-key',required=True);p.add_argument('--tenant',required=True);p.add_argument('--scope',required=True);p.add_argument('--output',required=True);a=p.parse_args();key=serialization.load_pem_private_key(Path(a.private_key).read_bytes(),password=None)
    data=sign(json.loads(Path(a.input).read_text()),key,a.tenant,a.scope,int(time.time()));out=Path(a.output);tmp=out.with_name(out.name+'.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8');os.chmod(tmp,0o600);os.replace(tmp,out)
