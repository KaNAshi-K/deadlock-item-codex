"""Optional Playwright test against the local synthetic beta artifact."""
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
import sys
url=sys.argv[1]
if urlparse(url).hostname not in ('localhost','127.0.0.1'): raise ValueError('Local URLs only')
with sync_playwright() as p:
 b=p.chromium.launch(headless=True, channel='chrome'); page=b.new_page(viewport={'width':1280,'height':900});page.goto(url)
 page.get_by_role('link',name='Build Lab').click();page.locator('.item-row').first.wait_for();assert page.locator('.item-row').count()==3
 page.get_by_role('button',name='Add Demo item 1').click();assert page.locator('#count').inner_text()=='1';page.reload();page.locator('.selected-row').first.wait_for()
 page.locator('#sharing summary').click();page.locator('#share-link').click();share=page.locator('#share-output').input_value();assert '#share=' in share
 data=page.evaluate('JSON.stringify(Portable.one(BuildLab.getState().builds[0]))');page.locator('#import-text').fill(data);page.locator('#import-preview').click();assert 'Build preview' in page.locator('#import-result').inner_text()
 page.goto(share);page.locator('#import-result').get_by_text('Build preview').wait_for()
 page.goto(url);page.get_by_role('link',name='Hypothetical calculator').click();page.locator('#calculate').click();assert 'Hypothetical results' in page.locator('#results').inner_text()
 page.goto(url);page.get_by_role('link',name='Learning Center').click();page.locator('#search').fill('sources');assert '1 topics' in page.locator('#status').inner_text()
 for w in (1280,768,390,320):
  page.set_viewport_size({'width':w,'height':900});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 print('PASS: navigation, synthetic build, storage reload, share preview, import preview, hypothetical calculator, learning search and responsive widths')
 b.close()
