"""Optional local Playwright engine smoke; requires an already-installed driver/browser."""
import argparse
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright


def main():
 p=argparse.ArgumentParser();p.add_argument('--url',required=True);p.add_argument('--engine',choices=('webkit','firefox'),default='webkit');args=p.parse_args()
 host=urlparse(args.url)
 if host.scheme!='http' or host.hostname not in ('127.0.0.1','localhost'):raise ValueError('Only a local preview URL is allowed')
 with sync_playwright() as pw:
  browser=getattr(pw,args.engine).launch(headless=True);page=browser.new_page(viewport={'width':1280,'height':900});external=[]
  page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) and urlparse(r.url).hostname not in ('127.0.0.1','localhost') else None)
  page.route('https://**/*',lambda route:route.abort());page.emulate_media(reduced_motion='reduce');page.goto(args.url,wait_until='domcontentloaded');frame=page.frame_locator('#module')
  frame.locator('.item-detail-button').first.wait_for();assert frame.locator('.item-card').count()==156;assert frame.locator('.item-card[role=button]').count()==0
  item=frame.locator('.item-detail-button').first;item.focus();page.keyboard.press('Enter');assert frame.locator('#drawer').is_visible();page.keyboard.press('Escape');assert item.evaluate('(e)=>e===document.activeElement')
  page.locator('[data-view=heroes]').click();frame.locator('.hero-card').first.wait_for();frame.locator('#hero-search').fill('Demo hero 02');assert frame.locator('.hero-card').count()==1
  page.locator('[data-view=build-lab]').click();frame.locator('.item-row').first.wait_for();frame.locator('#name').fill('WebKit test');frame.get_by_role('button',name='Add Extra Charge').click();page.reload();page.locator('[data-view=build-lab]').click();frame.locator('.selected-row').first.wait_for();assert frame.locator('#name').input_value()=='WebKit test'
  page.locator('[data-view=map]').click();frame.locator('[data-marker]').first.wait_for();frame.locator('#zoom-in').click();assert '125%' in frame.locator('#zoom').inner_text();frame.locator('input[value=landmark]').uncheck();assert frame.locator('[data-marker]').count()==2;frame.locator('[data-marker]').first.focus();page.keyboard.press('Enter');assert 'Example' in frame.locator('#details').inner_text()
  page.locator('[data-view=learn]').click();frame.locator('article').first.wait_for();frame.locator('#search').fill('not-a-match');assert 'No matching' in frame.locator('#status').inner_text()
  for width in (640,320):
   page.set_viewport_size({'width':width,'height':900});page.wait_for_timeout(150)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert frame.locator('html').evaluate('(e)=>e.scrollWidth<=innerWidth')
  assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
  assert not external,external
  print(f'PASS: {args.engine} {browser.version}; item semantics, keyboard, storage/reload, map, search, 640/320 CSS-pixel reflow, reduced motion and no external runtime requests.')
  browser.close()
if __name__=='__main__':main()
