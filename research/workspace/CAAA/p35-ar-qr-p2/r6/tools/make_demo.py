from pathlib import Path
import json, time, base64, uuid
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from label import qr
from p3 import encode
ROOT=Path(__file__).resolve().parents[1]
def b64(raw):return base64.urlsafe_b64encode(raw).decode().rstrip('=')
def main():
 now=int(time.time()); key=ec.generate_private_key(ec.SECP256R1()); pub=key.public_key().public_numbers();jwk={'kty':'EC','crv':'P-256','x':b64(pub.x.to_bytes(32,'big')),'y':b64(pub.y.to_bytes(32,'big')),'ext':True};rows=[];products=[];ingredients=[];out=ROOT/'tests'/'demo_labels';out.mkdir(exist_ok=True)
 for n,(code,name,expiry,amount) in enumerate([('1','演示青柠汁',now-3600,20),('2','演示糖浆',now+86400,15),('3','演示预调',now+86400*5,50)]):
  identity='T1:'+base64.b32encode(uuid.uuid4().bytes).decode().rstrip('=');produced=now-86400*2;token=encode('demo','1',code,identity,produced,expiry);qr(token).save(out/(['DEMOJ1','DEMOS1','DEMOP1'][n]+'.png'));products.append({'code':code,'name':name});ingredients.append({'product_code':code,'amount':amount,'unit':'mL'});rows.append(dict(identity=identity,product_code=code,asset_id='TEST-ASSET-'+str(n),fill_event_id='TEST-FILL-'+str(n),batch_id='TEST-BATCH-'+str(n),status='ACTIVE',batch_status='ACTIVE',produced_at=produced,expires_at=expiry))
 snap=dict(schema='bsv.ar.snapshot.v3',tenant_id='1',environment='demo',scope='DEMO',revision=now,generated_at=now,valid_until=now+86400,products=products,records=rows,recipes=[dict(id='TEST-DRINK',name='演示配方（非实际酒单）',version='DEMO-1',ingredients=ingredients)]);payload=json.dumps(snap,ensure_ascii=False,separators=(',',':'));r,s=decode_dss_signature(key.sign(payload.encode(),ec.ECDSA(hashes.SHA256())));(ROOT/'web'/'demo-snapshot.json').write_text(json.dumps({'payload':payload,'signature':b64(r.to_bytes(32,'big')+s.to_bytes(32,'big'))},ensure_ascii=False),encoding='utf8');(ROOT/'web'/'config.mjs').write_text('export const CONFIG='+json.dumps(dict(environment='demo',tenantId='1',scope='DEMO',snapshotURL='demo-snapshot.json',publicKey=jwk))+';\n');(out/'tokens.json').write_text(json.dumps([encode('demo','1',r['product_code'],r['identity'],r['produced_at'],r['expires_at']) for r in rows]),encoding='utf8')
if __name__=='__main__':main()
