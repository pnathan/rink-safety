from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROME','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport=dict(width=390,height=844))
 page.goto(Path(__file__).with_name('Review.html').resolve().as_uri())
 assert page.locator('tbody tr').count()==334
 assert page.evaluate('document.documentElement.scrollWidth')<=390
 page.fill('#q','octal mips')
 print(page.locator('tbody tr').first.inner_text())
 page.select_option('#sc',index=0)
 assert page.locator('tbody tr').count()>0
 b.close()
