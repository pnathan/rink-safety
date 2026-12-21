const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/chromium',args:['--no-sandbox']});
 try{
  for(const width of [360,1280]){
   const page=await browser.newPage({viewport:{width,height:850}});
   const issues=[];
   page.setDefaultTimeout(4000);
   page.on('pageerror',e=>issues.push(e.message));
   await page.goto(pathToFileURL(__dirname+'/../_site/index.html').href);
   await page.screenshot({path:'/tmp/s'+width+'.png'});
   const count=async n=>assert((await page.textContent('#count')).startsWith(n+' records'));
   await count(7);
   await page.locator('[data-pin]').first().click();
   await page.locator('[data-pin]').nth(1).click();
   assert.equal(await page.locator('#tray tbody tr').count(),2);
   await page.click('#clear');
   await page.click('#all');await count(943);
   await page.click('#more');
   await page.selectOption('#group','extra');await count(33);
   await page.fill('#query','FIE Contour');await count(1);
   await page.locator('[data-view]').first().click();
   assert((await page.textContent('#plot')).includes('bare contact'));
   await page.click('#skate');await count(25);
   await page.click('#bauer');
   await page.selectOption('#sort','alpha');
   assert((await page.textContent('#cards')).includes('RE-AKT 200'));
   await page.selectOption('#pick','A28');
   assert((await page.textContent('#plot')).includes('Bont'));
   await page.selectOption('#metric','linear');
   assert.equal(await page.locator('#errorplot tbody tr').count(),9);
   await page.click('#all');
   const [file]=await Promise.all([page.waitForEvent('download'),page.click('#download')]);
   assert.equal(fs.readFileSync(await file.path(),'utf8').split('\n').length,944);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(issues,[]);
   await page.close();
   console.log(width,'passed');
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
