"""CI browser test: simulated camera only. No actual phone/printer acceptance."""
from pathlib import Path
import json,subprocess,time,os,sys
from PIL import Image
import numpy as np
import cv2
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
# Generate a camera frame from freshly generated signed test labels.
canvas=Image.new('RGB',(960,540),'white')
for x,name in zip((42,360,678),('DEMOJ1','DEMOS1','DEMOP1')):
    im=Image.open(ROOT/'tests/demo_labels'/f'{name}.png').convert('RGB').resize((246,246),Image.Resampling.NEAREST)
    canvas.paste(im,(x,145))
yuv=cv2.cvtColor(np.asarray(canvas),cv2.COLOR_RGB2YUV_I420).tobytes(); y4m=ROOT/'tests/camera.y4m'
with y4m.open('wb') as f:
    f.write(b'YUV4MPEG2 W960 H540 F10:1 Ip A1:1 C420jpeg\n')
    for _ in range(20): f.write(b'FRAME\n'+yuv)
server=subprocess.Popen([sys.executable,'-m','http.server','8080','--bind','127.0.0.1','--directory',str(ROOT/'web')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(0.5)
 with sync_playwright() as p:
  kw={'headless':True,'args':['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream',f'--use-file-for-fake-video-capture={y4m}']}
  if os.getenv('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
  browser=p.chromium.launch(**kw);context=browser.new_context(permissions=['camera'],viewport={'width':390,'height':844});page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:8080/');page.wait_for_function("document.getElementById('syncState').textContent.includes('本地数据')",timeout=15000)
  page.wait_for_function('navigator.serviceWorker.controller !== null',timeout=15000)
  page.click('#start');page.wait_for_function("document.querySelectorAll('#results article').length===3",timeout=25000)
  assert '已到禁用时间' in page.locator('#results').inner_text()
  page.click('#find');page.select_option('#recipe','TEST-DRINK');page.select_option('#servings','2');page.wait_for_function("document.getElementById('targets').textContent.includes('40mL')")
  page.wait_for_function("document.querySelectorAll('#results article').length===3",timeout=15000)
  assert '继续找' in page.locator('#message').inner_text()
  page.click('#start');context.set_offline(True);page.close();page=context.new_page();page.goto('http://127.0.0.1:8080/');page.wait_for_function("document.getElementById('syncState').textContent.includes('本地数据')")
  page.click('#start');page.wait_for_function("document.querySelectorAll('#results article').length===3",timeout=25000)
  assert '离线' in page.locator('#syncState').inner_text();assert not errors,errors
  print('PASS: real browser simulated video, 3 simultaneous QR, expiry, recipe, 2 servings, IndexedDB, offline new page and continuous scan');browser.close()
finally:
 server.terminate();server.wait();y4m.unlink(missing_ok=True)
