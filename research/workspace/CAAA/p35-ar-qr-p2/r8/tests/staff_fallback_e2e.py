"""Offline browser UI and error-path tests; injected camera conditions, not real device tests."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,os
root=Path(__file__).resolve().parents[1]
html=Path(sys.argv[1]).read_text();tokens=json.loads((root/'tests/demo_labels/tokens.json').read_text())
print('fixture type:',type(tokens).__name__)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 c=b.new_context(viewport={'width':390,'height':844},offline=True);pg=c.new_page();errors=[];http=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:http.append(r.url) if r.url.startswith(('http:','https:')) else None)
 pg.set_content(html,wait_until='domcontentloaded');pg.click('#start');pg.wait_for_selector('#problem:not([hidden])');assert pg.locator('#fallback').is_visible();assert '摄像头' in pg.locator('#problem').inner_text();print('PASS unsupported context offers fallback immediately')
 pg.fill('#tokenInput','JS2');pg.click('#manualLookup');assert '完整' in pg.locator('#fallbackStatus').inner_text();assert pg.locator('#fallbackResults article').count()==0;print('PASS rejects human code as QR')
 pg.locator('#imageFile').set_input_files(str(root/'tests/demo_labels/three_codes.png'));pg.wait_for_function("document.querySelectorAll('#fallbackResults article').length===3",timeout=15000);assert '不是实时AR位置' in pg.locator('#fallbackStatus').inner_text();assert pg.locator('#results article').count()==0;print('PASS local image fallback actual three-code decode; never live positions')
 pg.locator('#imageFile').set_input_files({'name':'bad.png','mimeType':'image/png','buffer':b'not png'});pg.wait_for_function("document.querySelector('#fallbackStatus').textContent.includes('图片无法读取')");assert pg.locator('#fallbackResults article').count()==0;print('PASS invalid image recovers; clears previous results')
 t=next(iter(tokens.values())) if isinstance(tokens,dict) else tokens[0];t=t if isinstance(t,str) else t['token'];pg.fill('#tokenInput',t);pg.click('#manualLookup');pg.wait_for_function("document.querySelectorAll('#fallbackResults article').length===1");assert '备用查询' in pg.locator('#fallbackResults').inner_text();print('PASS manual full token parse')
 pg.click('#humanHelp summary');pg.click('#humanConfirm');assert pg.locator('#fallback').is_hidden();print('PASS manual SOP and return')
 pg.click('#sample');pg.wait_for_function("document.querySelectorAll('#results article').length===3");assert pg.locator('#fallbackResults article').count()==0;pg.click('#find');pg.click('#byProduct');assert pg.locator('#productFields').is_visible() and pg.locator('#recipeFields').is_hidden();pg.fill('#filter','糖浆');assert pg.locator('#product option').count()==2;pg.select_option('#product',index=1);pg.wait_for_function("document.querySelectorAll('#results article').length===1");assert '糖浆' in pg.locator('#results').inner_text();print('PASS name search, single product, clears static evidence on live training')
 pg.click('#sample');assert pg.locator('#results article').count()==0;assert not errors,errors;assert not http,http;print('PASS zero HTTP and zero JS errors across fallback paths');b.close()
