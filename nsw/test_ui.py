from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 for width in [390,1280]:
    page=b.new_page(viewport={'width':width,'height':850})
    errors=[]
    page.on('pageerror',lambda e:errors.append(e))
    page.goto(Path('Rink-Explorer.html').resolve().as_uri())
    print(width,page.locator('#count').inner_text(),errors)
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.screenshot(path='/tmp/ui%d.png'%width)
    page.locator('#focus summary').click()
    page.locator('#four button').first.click();assert 'Trek Starvos' in page.inner_text('#detail');page.select_option('#cat',index=0)
    page.select_option('#sc',index=2);page.select_option('#fl',index=1)
    page.select_option('#metric',index=2)
    page.fill('#find','S1 Lifer');page.locator('#body button').first.click()
    assert 'S1 Lifer' in page.inner_text('#detail')
    page.fill('#find','');page.select_option('#cat',index=1)
    page.select_option('#age',index=1)
    assert 'Child test' in page.inner_text('#detail')
    with page.expect_download() as d:page.click('#csv')
    print(d.value.suggested_filename)
    assert not errors
 b.close()
