"""Injected browser API failures and cancellation; no physical camera is used."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os
html=Path(sys.argv[1]).read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844},offline=True);pg=c.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content(html,wait_until='domcontentloaded')
 pg.evaluate("""() => {Object.defineProperty(window,'isSecureContext',{value:true,configurable:true});Object.defineProperty(navigator,'mediaDevices',{value:{getUserMedia:async()=>{throw new DOMException('denied','NotAllowedError')}},configurable:true})}""");pg.click('#start');pg.wait_for_function("document.querySelector('#problem').textContent.includes('权限未开启')",timeout=15000);assert pg.locator('#fallback').is_visible();assert pg.locator('#start').inner_text()=='开启摄像头';print('PASS permission denied -> actionable message + fallback + retry')
 pg.evaluate("""() => {navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('busy','NotReadableError')}}""");pg.click('#start');pg.wait_for_function("document.querySelector('#problem').textContent.includes('关闭其他')",timeout=15000);print('PASS camera busy -> specific guidance')
 pg.evaluate("""() => {navigator.mediaDevices.getUserMedia=()=>new Promise(r=>{window.cameraResolve=r});window.stopped=0}""");pg.click('#start');pg.wait_for_function('typeof window.cameraResolve === "function"');pg.click('#start');pg.evaluate("""() => window.cameraResolve({getTracks:()=>[{stop:()=>{window.stopped++}}]})""");pg.wait_for_function('window.stopped===1');assert pg.locator('#start').inner_text()=='开启摄像头';print('PASS cancel permission wait -> late camera tracks stopped')
 assert pg.locator('#results article').count()==0;assert not errors,errors;print('PASS no stale AR evidence or JS errors after failures');b.close()
