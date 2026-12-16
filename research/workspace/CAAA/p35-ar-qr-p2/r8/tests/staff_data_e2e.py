"""Browser IndexedDB with a routed HTTPS test origin; service worker disabled in this harness."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,mimetypes
ROOT=Path(__file__).resolve().parents[1]/'web'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']);c=b.new_context(service_workers='block');requests=[];pg=c.new_page();err=[];pg.on('pageerror',lambda e:err.append(str(e)))
 def route(r):
  path=r.request.url.split('https://bsv-test.invalid/',1)[-1].split('?',1)[0] or 'index.html';f=ROOT/path
  if path=='demo-snapshot.json':requests.append(path)
  if not f.is_file():r.fulfill(status=404,body='not found');return
  mime={'mjs':'text/javascript','js':'text/javascript','wasm':'application/wasm'}.get(f.suffix[1:],mimetypes.guess_type(f.name)[0] or 'application/octet-stream');r.fulfill(status=200,content_type=mime,body=f.read_bytes())
 c.route('https://bsv-test.invalid/**',route);pg.goto('https://bsv-test.invalid/');pg.wait_for_function("document.getElementById('syncState').textContent.includes('本地数据已就绪')",timeout=12000);print('PASS verified snapshot saved in actual IndexedDB');pg.locator('#settings').evaluate('(el)=>el.open=true');pg.on('dialog',lambda d:d.accept());pg.click('#clearData');pg.wait_for_function("document.getElementById('syncMessage').textContent.includes('已清除')");n=len(requests);pg.evaluate("window.dispatchEvent(new Event('online'))");pg.wait_for_timeout(350);assert len(requests)==n;print('PASS explicit clear suspends automatic data sync');pg.reload();pg.wait_for_function("document.getElementById('syncMessage').textContent.includes('手动更新')");assert len(requests)==n;assert '未同步' in pg.locator('#syncState').inner_text();print('PASS clear state survives reload');pg.locator('#settings').evaluate('(el)=>el.open=true');pg.click('#sync');pg.wait_for_function("document.getElementById('syncState').textContent.includes('本地数据已就绪')");assert len(requests)==n+1;assert not err,err;print('PASS explicit update restores verified data');b.close()
