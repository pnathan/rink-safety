from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as s:
 b=s.chromium.launch(executable_path=os.environ.get('CHROME','/tmp/chromium'),args=['--no-sandbox'])
 for w in [390,1280]:
  p=b.new_page(viewport={'width':w,'height':850});err=[]
  p.on('pageerror',lambda x:err.append(str(x)))
  p.goto(Path('Single-impact.html').resolve().as_uri())
  print(err,p.inner_text('#count'))
  p.locator('#measured button').first.click()
  assert 'Ventete' in p.inner_text('#detail')
  p.screenshot(path=f'/tmp/new{w}.png')
  p.locator('#query').fill('bern');assert p.locator('#rows tr').count()==4
  with p.expect_download() as d:p.click('#export')
  print(d.value.suggested_filename)
  print(p.evaluate("""()=>{ $('query').value='';for(let j=0;j<12;j++){$('fall').selectedIndex=Math.floor(j/6);$('deck').selectedIndex=Math.floor(j/3)%2;$('body').selectedIndex=j%3;group=j%4;sel=56;render();for(sel=0;sel<60;sel++){focusPanel();if(/undefined|NaN/.test($('detail').innerText))throw Error('detail '+sel)}if(document.body.scrollWidth>innerWidth)throw Error('overflow')}return 'passed'}"""))
  assert not err
 b.close()
