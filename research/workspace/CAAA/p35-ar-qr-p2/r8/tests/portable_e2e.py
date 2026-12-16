from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys
html=Path(sys.argv[1]);out=Path(sys.argv[2]) if len(sys.argv)>2 else None
with sync_playwright() as p:
 args={'headless':True,'args':['--no-sandbox']}
 if os.getenv('CHROMIUM_PATH'):args['executable_path']=os.environ['CHROMIUM_PATH']
 b=p.chromium.launch(**args);ctx=b.new_context(viewport={'width':390,'height':844},offline=True);page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.set_content(html.read_text(),wait_until='domcontentloaded',timeout=15000);page.click('#sample');page.wait_for_function("document.querySelectorAll('#results article').length===3",timeout=15000)
 assert '已到禁用时间' in page.locator('#results').inner_text()
 def overlays():
  return page.evaluate('''() => {const c=document.querySelector('#overlay'),p=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let r=0,g=0,y=0;for(let i=0;i<p.length;i+=4){if(p[i+3]<200)continue; if(p[i]>200&&p[i+1]<170&&p[i+2]<170)r++;if(p[i]<180&&p[i+1]>205&&p[i+2]>100)g++;if(p[i]>210&&p[i+1]>160&&p[i+2]<150)y++;}return {r,g,y}}''')
 page.wait_for_function('''() => {const c=document.querySelector('#overlay'),p=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let r=0,g=0,y=0;for(let i=0;i<p.length;i+=4){if(p[i+3]<200)continue; if(p[i]>200&&p[i+1]<170&&p[i+2]<170)r++;if(p[i]<180&&p[i+1]>205&&p[i+2]>100)g++;if(p[i]>210&&p[i+1]>160&&p[i+2]<150)y++;}return r>30&&g>30&&y>30}''',timeout=10000)
 print('PASS 3 simultaneously rendered red/yellow/green QR overlays:',overlays())
 if out:page.screenshot(path=str(out.with_name(out.stem+'_expiry.png')),full_page=True)
 page.click('#find');page.select_option('#recipe','TEST-DRINK');page.select_option('#servings','2');page.wait_for_function("document.getElementById('targets').textContent.includes('40mL') && document.querySelectorAll('#results article').length===3")
 assert '继续找' in page.locator('#message').inner_text();assert '100mL' in page.locator('#targets').inner_text()
 page.locator('#findSettings').evaluate('(el)=>el.open=false');page.wait_for_function('''() => {const c=document.querySelector('#overlay'),p=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let count=0;for(let i=0;i<p.length;i+=4)if(p[i+3]>200&&p[i+1]>205&&p[i]<180)count++;return count>30}''');
 if out:page.screenshot(path=str(out),full_page=False)
 page.click('#sample');assert page.locator('#results article').count()==0;assert page.locator('#sampleImage').is_hidden();assert not errors,errors;assert not [r for r in requests if r.startswith(('http:','https:'))],requests
 print('PASS two servings, expired target excluded, sample cleared on exit, browser offline with zero HTTP requests, no JS errors')
 b.close()
