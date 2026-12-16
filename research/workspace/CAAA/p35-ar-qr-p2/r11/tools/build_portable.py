"""Standalone training page with embedded actual ZXing WASM. No HTTP dependencies.
Camera availability remains subject to browser/secure context. Not a production client.
"""
from pathlib import Path
import re,json,base64
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'web'
def main(out):
 if json.loads((WEB/'config.mjs').read_text().strip().removeprefix('export const CONFIG=').removesuffix(';'))['environment']!='demo':raise ValueError('portable training build requires demo config')
 worker=(WEB/'decoder-worker.js').read_text();vendor=(WEB/'vendor/reader.js').read_text();wasm=base64.b64encode((WEB/'vendor/zxing_reader.wasm').read_bytes()).decode()
 worker=worker.replace("importScripts('./vendor/reader.js');",'').replace("locateFile:(path,prefix)=>path.endsWith('.wasm')?new URL('vendor/zxing_reader.wasm',self.location.href).href:prefix+path",f"wasmBinary:Uint8Array.from(atob('{wasm}'),c=>c.charCodeAt(0))")
 worker=vendor+'\n'+worker
 dec=(WEB/'decoder.mjs').read_text().replace("new Worker(new URL('decoder-worker.js',import.meta.url))",'new Worker(URL.createObjectURL(new Blob(['+json.dumps(worker)+'],{type:"text/javascript"})))')
 app=(WEB/'app.mjs').read_text();app=app.replace("if('serviceWorker'in navigator){",'if(false){');app=app.replace("if(navigator.onLine)await sync();",'await sync();')
 app=app.replace("let r=await fetch(sameOriginURL(CONFIG.snapshotURL,document.baseURI),{cache:'no-store',credentials:'same-origin',redirect:'error',signal:ac.signal});if(g!==syncGeneration)return;if(transportStatus(r.status)==='LOCK'){await revokeLocal(true);return}if(transportStatus(r.status)!=='PACKAGE')throw Error('sync failed');x=await readPackage(r)","x="+(WEB/'demo-snapshot.json').read_text().strip())
 # file:// IndexedDB and localStorage may be blocked. Portable page is training only; use volatile store, never production.
 app=app.replace('const database=createStore(storage);','let portableState;const database={get:async()=>portableState,put:async(next,epoch,source)=>{portableState=decideCommit(portableState,{...next,digest:await payloadDigest(next.envelope.payload)},epoch,source);return portableState},clear:async locked=>portableState=tombstone(portableState,locked)};').replace('import {readPackage,checkWindow,transportStatus,sameOriginURL}', 'import {readPackage,checkWindow,transportStatus,sameOriginURL,decideCommit,payloadDigest,tombstone}')

 app=app[:app.index('async function offlineCheck(){')]+"async function offlineCheck(){$('offlineState').textContent=decoderReady?'单文件本地解码器已加载 · 演示非实机验收':'单文件已内置解码资源，开启扫描后核验'}\n"
 # avoid extremely long nested data URL import tree: wrap dependencies as separate module closures.
 exports={};chunks=[]
 order=['legacy-protocol.mjs','p3.mjs','data-package.mjs','protocol.mjs','workflow.mjs','store.mjs','decoder.mjs','config.mjs','demo-scene.mjs','app.mjs']
 for i,name in enumerate(order):
  src=app if name=='app.mjs' else dec if name=='decoder.mjs' else (WEB/name).read_text();names=[]
  def imp(m):
   binding,dep=m.group(1),m.group(2);obj=exports[dep]
   if binding.startswith('* as '):return 'const '+binding[5:]+'='+obj+';'
   return 'const '+binding+'='+obj+';'
  src=re.sub(r"import\s+([^;]+?)\s+from\s+['\"]\./([^'\"]+)['\"];",imp,src)
  def rex(m):
   keys,dep=m.group(1),m.group(2);names.extend(x.strip() for x in keys.split(','));return 'const {'+keys+'}='+exports[dep]+';'
  src=re.sub(r"export\s*\{([^}]+)\}\s*from\s*['\"]\./([^'\"]+)['\"];",rex,src)
  def fn(m):names.append(m.group(2));return m.group(1)+m.group(2)
  src=re.sub(r'export\s+((?:async\s+)?function\s+)(\w+)',fn,src)
  def const(m):
   names.append(m.group(1));return 'const '+m.group(1)
  src=re.sub(r'export\s+const\s+(\w+)',const,src)
  if name=='p3.mjs':names.append('MAX_TIME')
  obj='M'+str(i);exports[name]=obj;chunks.append(('const '+obj+'=(()=>{\n'+src+'\nreturn {'+','.join(dict.fromkeys(names))+'};})();') if name!='app.mjs' else '(async()=>{\n'+src+'\n})().catch(e=>{window.BSVWebFailed&&window.BSVWebFailed()});')
 html=(WEB/'index.html').read_text();html=html.replace('<script defer src="boot.js"></script>','').replace('<script type="module" src="app.mjs"></script>','<script defer></script><script type="module" src="app.mjs"></script>');html=html.replace('<script defer></script>','<script>'+ (WEB/'boot.js').read_text().replace('</script','<\\/script')+'</script>');html=html.replace('<link rel="manifest" href="manifest.webmanifest">','').replace('<link rel="stylesheet" href="style.css">','<style>'+(WEB/'style.css').read_text()+'</style>').replace('<script type="module" src="app.mjs"></script>','<script>'+ '\n'.join(chunks).replace('</script','<\\/script')+'</script>').replace('BSV AR · 物料助手','BSV AR · 本地体验').replace('首次联网安装并同步数据后，可离线使用。','点击体验三瓶AR；或在支持摄像头的浏览器中开启真实扫描。').replace('同步数据</button>','载入演示数据</button>')
 # Preserve license in standalone distribution.
 notice=(WEB/'vendor/LICENSE').read_text()+'\n'+(WEB/'vendor/Apache-2.0.txt').read_text();html=html.replace('</body>','<details style="padding:12px;font-size:11px"><summary>开源许可与体验说明</summary><pre style="white-space:pre-wrap">'+notice.replace('&','&amp;').replace('<','&lt;')+'</pre></details></body>')
 Path(out).write_text(html)
if __name__=='__main__':import sys;main(sys.argv[1])
