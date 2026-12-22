"""Optional local beta browser QA; no external requests are permitted."""
import argparse, json, time
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('url');p.add_argument('--browser',choices=['chrome','msedge','webkit'],default='chrome');a=p.parse_args()
if urlparse(a.url).hostname not in ('127.0.0.1','localhost'):raise ValueError('Local URLs only')
with sync_playwright() as pw:
 browser=pw.webkit.launch() if a.browser=='webkit' else pw.chromium.launch(channel=a.browser)
 page=browser.new_page(viewport={'width':1280,'height':900},reduced_motion='reduce'); external=[]; errors=[]
 page.on('request',lambda r:external.append(r.url) if urlparse(r.url).hostname not in ('localhost','127.0.0.1',None) else None)
 page.on('pageerror',lambda e:errors.append(str(e)));page.route('https://**/*',lambda route:route.abort())
 t=time.monotonic();page.goto(a.url,wait_until='load');load_ms=round((time.monotonic()-t)*1000)
 page.get_by_role('link',name='Build Lab').focus();page.keyboard.press('Enter');page.locator('.item-row').first.wait_for()
 page.get_by_role('button',name='Add Demo item 1').focus();page.keyboard.press('Enter');assert page.locator('#count').inner_text()=='1'
 old='deadlock-codex-builds-v2';page.evaluate("localStorage.setItem('deadlock-codex-builds-v2','original-sentinel')");page.reload();page.locator('.selected-row').first.wait_for();assert page.evaluate("localStorage.getItem('deadlock-codex-builds-v2')")=='original-sentinel'
 page.locator('#sharing summary').click();page.locator('#import-text').fill('{bad');page.locator('#import-preview').click();assert 'Import failed' in page.locator('#import-result').inner_text();assert page.locator('.selected-row').count()==1
 page.locator('#import-text').fill('<img src=x onerror=alert(1)>');page.locator('#import-preview').click();assert page.locator('#import-result img').count()==0;assert page.locator('.selected-row').count()==1
 page.locator('#share-link').click();share=page.locator('#share-output').input_value();assert '#share=' in share;page.goto(share);page.get_by_text('Build preview').first.wait_for()
 widths={}
 for path in ('','build-lab/','combat-preview/','learning-preview/'):
  widths[path or 'home']={}
  for w in (1280,768,390,320):
   page.set_viewport_size({'width':w,'height':900});page.goto(a.url+path);page.wait_for_load_state('load');
   if path=='build-lab/':page.locator('.item-row').first.wait_for();page.locator('#sharing summary').click()
   if path=='combat-preview/':page.locator('#a-damage').wait_for()
   if path=='learning-preview/':page.locator('article').first.wait_for()
   widths[path or 'home'][w]=page.evaluate('({scroll:document.documentElement.scrollWidth,inner:innerWidth})')
 assert all(value['scroll']<=value['inner'] for group in widths.values() for value in group.values()),widths
 page.goto(a.url+'combat-preview/');page.locator('#calculate').click();assert 'Hypothetical results' in page.locator('#results').inner_text()
 assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
 assert not external,external
 assert not errors,errors
 print(json.dumps({'browser':a.browser,'version':browser.version,'home_load_ms':load_ms,'widths':widths,'external':external,'page_errors':errors}))
 browser.close()
