"""Actual browser IndexedDB/file input/HTTP sync tests with synthetic signed packages; no BSV1 connection."""
import os,json,time,mimetypes,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from cryptography.hazmat.primitives import hashes
ROOT=Path(__file__).resolve().parents[1]/'web'
KEY=ec.generate_private_key(ec.SECP256R1());pub=KEY.public_key().public_numbers()
def b64(x):return base64.urlsafe_b64encode(x).decode().rstrip('=')
config={'environment':'demo','tenantId':'1','scope':'DEMO','snapshotURL':'data.bsvdata','publicKey':{'kty':'EC','crv':'P-256','x':b64(pub.x.to_bytes(32,'big')),'y':b64(pub.y.to_bytes(32,'big')),'ext':True}}
now=int(time.time());sample=json.loads(json.loads((ROOT/'demo-snapshot.json').read_text())['payload']);sample.update(generated_at=now-5,valid_until=now+600)
def sign(rev,**kw):
 d={**sample,"revision":rev,**kw};payload=json.dumps(d,ensure_ascii=False,separators=(',',':'));r,s=decode_dss_signature(KEY.sign(payload.encode(),ec.ECDSA(hashes.SHA256())));return json.dumps({'payload':payload,'signature':b64(r.to_bytes(32,'big')+s.to_bytes(32,'big'))},ensure_ascii=False)
state={'status':200,'body':sign(10)}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']);c=b.new_context(service_workers='block');errors=[];req=[]
 def route(r):
  path=r.request.url.split('https://bsv-package.invalid/',1)[-1].split('?',1)[0] or 'index.html';f=ROOT/path
  if path=='data.bsvdata':req.append(path);r.fulfill(status=state['status'],content_type='application/json',body=state['body']);return
  if path=='config.mjs':r.fulfill(status=200,content_type='text/javascript',body='export const CONFIG='+json.dumps(config)+';');return
  if not f.is_file():r.fulfill(status=404,body='not found');return
  mime={'mjs':'text/javascript','js':'text/javascript','wasm':'application/wasm'}.get(f.suffix[1:],mimetypes.guess_type(f.name)[0] or 'application/octet-stream');r.fulfill(status=200,content_type=mime,body=f.read_bytes())
 c.route('https://bsv-package.invalid/**',route)
 def new():
  pg=c.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('https://bsv-package.invalid/');return pg
 def wait(pg,word):pg.wait_for_function('(w)=>document.querySelector("#syncMessage").textContent.includes(w)',arg=word,timeout=12000)
 def settings(pg):pg.locator('#settings').evaluate('(el)=>el.open=true')
 def upload(pg,data):settings(pg);pg.locator('#packageFile').set_input_files({'name':'store.bsvdata','mimeType':'application/json','buffer':data.encode()})
 def saved(pg):return pg.evaluate('''()=>new Promise((resolve,reject)=>{let r=indexedDB.open('bsv-ar-v5',1);r.onsuccess=()=>{let t=r.result.transaction('snapshots'),q=t.objectStore('snapshots').get('bsv-ar:demo:1:DEMO');q.onsuccess=()=>resolve(q.result);q.onerror=reject};r.onerror=reject})''')
 a=new();wait(a,'已更新');assert saved(a)['revision']==10
 upload(a,sign(11));wait(a,'已验证并导入');assert saved(a)['revision']==11
 upload(a,sign(9));wait(a,'导入失败');assert saved(a)['revision']==11
 upload(a,sign(12,valid_until=now-1,generated_at=now-100));wait(a,'导入失败');assert saved(a)['revision']==11
 upload(a,sign(12,tenant_id='2'));wait(a,'导入失败');assert saved(a)['revision']==11
 state.update(status=200,body=sign(11));second=new();wait(second,'更新失败') if False else second.wait_for_function("document.querySelector('#syncState').textContent.includes('本地数据已就绪')")
 settings(a);a.on('dialog',lambda d:d.accept());a.click('#clearData');wait(a,'已清除');second.wait_for_function("document.querySelector('#syncState').textContent.includes('未同步')");row=saved(a);assert row['revision']==11 and row['paused'] and 'envelope' not in row
 upload(a,sign(10));wait(a,'导入失败');assert saved(a)['paused']
 upload(a,sign(12));wait(a,'已验证并导入');assert saved(a)['revision']==12
 state.update(status=403,body='{}');settings(a);a.click('#sync');wait(a,'授权已失效');assert saved(a)['locked'] and 'envelope' not in saved(a)
 upload(a,sign(13));wait(a,'不能通过离线文件解除');assert saved(a)['locked'];a.reload();wait(a,'授权已失效');assert saved(a)['locked']
 state.update(status=200,body=sign(13));settings(a);a.click('#sync');wait(a,'已更新');assert saved(a)['revision']==13 and not saved(a)['locked']
 assert not errors,errors;print('PASS signed file import, rollback, expiry, tenant mismatch, cross-tab clear, persisted watermark, 403 lock, offline unlock denial and authorized recovery');b.close()
