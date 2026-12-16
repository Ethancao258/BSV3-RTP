"""Engine/viewport tests on a locally embedded training document. UA simulation != WeChat acceptance."""
import os,sys,re
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]).read_text();root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    engine=os.environ.get('BSV_ENGINE','chromium');launcher=getattr(p,engine)
    args={'headless':True}
    if engine=='chromium':args.update(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
    b=launcher.launch(**args)
    for name,w,h,ua in [('small-phone',320,568,None),('mobile',390,844,None),('wechat-ua',390,844,'Mozilla/5.0 Mobile MicroMessenger/8.0.60'),('tablet',820,1180,None),('landscape',844,390,None),('desktop',1366,768,None)]:
        kw={'viewport':{'width':w,'height':h},'offline':True,'has_touch':name!='desktop'}
        if ua:kw['user_agent']=ua
        c=b.new_context(**kw);page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html,wait_until='domcontentloaded');page.wait_for_selector('#appRoot',state='visible');assert page.locator('#wxGuide').is_visible()==bool(ua)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),name
        for id in ('#start','#expiry','#find'):
            assert page.locator(id).bounding_box()['height']>=44,(name,id)
        page.click('#find');page.click('#byProduct');assert page.locator('#productFields').is_visible();page.click('#fallbackToggle');assert page.locator('#imageFile').is_visible();page.click('#fallbackToggle');page.click('#expiry');page.click('#sample');page.wait_for_function("document.querySelectorAll('#results article').length===3",timeout=15000);assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),name
        page.click('#sample');assert page.locator('#results article').count()==0;assert not errors,errors;print('PASS',engine,name,'visible controls, native file picker, 3-code training, no horizontal overflow, no JS errors');c.close()
    c=b.new_context(java_script_enabled=False);page=c.new_page();page.set_content(html,wait_until='domcontentloaded');assert page.locator('#appRoot').is_hidden();assert page.locator('noscript').is_visible();page.locator('#accessHelp summary').click();assert '人工' in page.locator('#accessHelp').inner_text();print('PASS scripts disabled -> readable static instructions, no dead work controls');c.close()
    c=b.new_context();page=c.new_page();static=(root/'web/index.html').read_text().replace('<script defer src="boot.js"></script>','').replace('<script type="module" src="app.mjs"></script>','<script>'+ (root/'web/boot.js').read_text()+'</script>');page.set_content(static,wait_until='domcontentloaded');page.evaluate('window.BSVWebFailed()');assert page.locator('#appRoot').is_hidden() and '未能启动' in page.locator('#bootMessage').inner_text() and page.locator('#accessHelp').get_attribute('open') is not None;print('PASS main module missing -> static recovery guide, work controls hidden');c.close();b.close()
