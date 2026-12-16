"""Sign a pre-authorized scope-limited BSV1 export. Does NOT query or modify a DB.
Private key must be external to web root, never commit it. Caller owns authentication.
"""
import argparse, json, base64, time, os
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

def b64(b): return base64.urlsafe_b64encode(b).decode().rstrip('=')
def sign(snapshot,key,scope,now):
    if snapshot.get('schema')!='bsv.ar.snapshot.v2' or snapshot.get('environment')!='production' or snapshot.get('scope')!=scope: raise ValueError('scope/schema')
    g,e,r=(snapshot.get(k) for k in ('generated_at','valid_until','revision'))
    if any(type(x) is not int for x in (g,e,r)) or not (0<=now-g<=300 and now<e<=g+86400 and r>=1): raise ValueError('invalid time/revision')
    # Allowlist only: never transmit source export's unknown fields.
    top={k:snapshot[k] for k in ('schema','environment','scope','revision','generated_at','valid_until')}
    top['products']=[{k:p[k] for k in ('code','name')} for p in snapshot['products']]
    top['records']=[{k:p[k] for k in ('identity','product_code','asset_id','fill_event_id','batch_id','status','batch_status','produced_at','expires_at')} for p in snapshot['records']]
    top['recipes']=[{**{k:p[k] for k in ('id','name','version')},'ingredients':[{k:i[k] for k in ('product_code','amount','unit')} for i in p['ingredients']]} for p in snapshot['recipes']]
    payload=json.dumps(top,ensure_ascii=False,separators=(',',':'),allow_nan=False);r,s=decode_dss_signature(key.sign(payload.encode(),ec.ECDSA(hashes.SHA256())))
    return {'payload':payload,'signature':b64(r.to_bytes(32,'big')+s.to_bytes(32,'big'))}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--private-key',required=True);p.add_argument('--scope',required=True);p.add_argument('--output',required=True);a=p.parse_args();key=serialization.load_pem_private_key(Path(a.private_key).read_bytes(),password=None)
    if not isinstance(key,ec.EllipticCurvePrivateKey) or key.curve.name!='secp256r1':p.error('P-256 required')
    out=Path(a.output);tmp=out.with_name(out.name+'.tmp');tmp.write_text(json.dumps(sign(json.loads(Path(a.input).read_text()),key,a.scope,int(time.time())),ensure_ascii=False));os.chmod(tmp,0o600);os.replace(tmp,out)
