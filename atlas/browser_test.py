from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--no-sandbox'])
 for size in [360,1280]:
    p=b.new_page(viewport={'width':size,'height':850},reduced_motion='reduce')
    errors=[]
    p.on('pageerror',lambda e:errors.append(e))
    p.goto((Path(__file__).resolve().parents[1]/'_site/archive.html').as_uri())
    p.add_style_tag(content='html{scroll-behavior:auto}')
    p.set_default_timeout(3000)
    print(size,p.locator('#count').inner_text(),errors,p.evaluate('document.body.scrollWidth'))
    assert not errors and p.locator('#count').inner_text().startswith('21 entries')
    assert p.evaluate('document.body.scrollWidth')<=size
    if size==1280:p.screenshot(path='/tmp/rink-home.png')
    p.click('#reset');assert p.locator('#count').inner_text().startswith('337 entries')
    p.fill('#search','S1 Lifer');assert p.locator('#rows .row').count()==1
    p.click('#rows .row summary');p.click('[data-id]');p.click('#compare')
    assert p.locator('#rows .row').count()==1
    p.select_option('#fall',index=0);p.select_option('#deck',index=1);p.select_option('#metric',index=1)
    assert 'rad/s²' in p.locator('#rows .num').first.inner_text()
    p.click('#rear');assert p.locator('#count').inner_text().startswith('30 entries')
    p.click('#next');p.click('#prev')
    p.select_option('#cohort',label='All')
    assert p.locator('#graph circle').count()==145
    p.click('#reset')
    with p.expect_download() as down:p.click('#csv')
    import csv
    assert len(list(csv.reader(open(down.value.path()))))==1256
    p.fill('#search','agv k6');p.click('#rows .row summary')
    assert '275' in p.locator('.extra').first.inner_text()
    assert p.evaluate('document.body.scrollWidth')<=size
    p.fill('#search','Everlast');assert 'No simulation' in p.locator('#rows .row').first.inner_text()
    p.click('#reset')
    for s in p.locator('#sport option').all_text_contents()[1:]:
        p.select_option('#sport',label=s)
        assert p.locator('#rows .row').count()
    p.fill("#vtq","re-akt");assert p.locator("#vtn").inner_text().startswith("13 records")
    for g in ["whitewater","snowsport","varsity-football","bicycle","equestrian","hockey"]:
        p.select_option("#vtgroup",value=g);p.click("#vtrows summary");assert "Reference group" in p.locator("#vtrows .extra").first.inner_text()
        assert p.evaluate("document.body.scrollWidth")<=size
    assert not errors,errors
    p.close()
