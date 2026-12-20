from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':820});page.goto(Path('Rink-Explorer.html').resolve().as_uri())
 print(page.evaluate("""()=>{
 for(let a of [0,1]) {
 $('age').selectedIndex=a;$('cat').selectedIndex=1;render();
 for(let r of rows){
 selected=r;detail();
 if(/undefined|NaN/.test($('detail').innerText))throw Error(r.name);
 }}
 $('age').selectedIndex=0;$('cat').selectedIndex=0;
 for(let sc of [0,1,2,3])for(let fl of [0,1])for(let j of [0,1,2,3]){
 $('sc').selectedIndex=sc;$('fl').selectedIndex=fl;$('metric').selectedIndex=j;render();
 if(document.body.scrollWidth>innerWidth)throw Error('overflow')
 }
 return data.length
}"""))
 b.close()
