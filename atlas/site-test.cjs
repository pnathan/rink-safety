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
   await page.goto(process.env.SITE_URL||pathToFileURL(__dirname+'/../_site/index.html').href);
   const count=async n=>assert((await page.textContent('#count')).startsWith(n+' records'));
   await count(7);
   await page.locator('[data-pin]').first().click();
   await page.locator('[data-pin]').nth(1).click();
   assert.equal(await page.locator('#tray tbody tr').count(),2);
   const scrub=position=>page.locator('#timeline').evaluate((input,value)=>{
    input.value=value;
    input.dispatchEvent(new Event('input',{bubbles:true}));
   },position);
   const friction=()=>page.locator('#scene-friction').evaluate(element=>getComputedStyle(element).visibility);
   assert.equal(await friction(),'hidden');
   await scrub(530);
   assert.equal(await page.textContent('#stage'),'Body contact');
   for(const [key,title,stage] of [
    ['twist','Twisting fall','Rear head contact with rotation'],
    ['slide','Sliding layer','Interface slides at contact'],
    ['drop','Isolated drop','Rear head contact']
   ]){
    await page.locator('#scenario-options button[value="'+key+'"]').click();
    assert.equal(await page.inputValue('#results-scenario'),key);
    assert.equal(await page.inputValue('#timeline'),'0');
    assert((await page.textContent('#tray h3')).includes(title));
    assert.equal(await page.locator('#tray tbody tr').count(),2);
    await scrub(760);
    assert.equal(await page.textContent('#stage'),stage);
    assert.equal(await page.locator('#scene-contact').getAttribute('visibility'),'visible');
    assert.equal(await friction(),key==='drop'?'hidden':'visible');
    await scrub(1000);
    assert.equal(await friction(),'hidden');
   }
   assert.equal(await page.locator('#scene-rider').getAttribute('visibility'),'hidden');
   assert.equal(await page.locator('#tray thead th').count(),2);
   assert((await page.locator('#cards .scenario-note').first().textContent()).includes('Parameter range'));
   await page.selectOption('#results-scenario','straight');
   assert.equal(await page.locator('#scenario-options button[value="straight"]').getAttribute('aria-pressed'),'true');
   await page.fill('#query','A29');
   assert.deepEqual(await page.locator('#cards article').first().locator('.result-metric strong').allTextContents(),['113.2','6,850','23.3']);
   await page.click('#direct');
   await page.locator('#play').click();
   await page.waitForFunction(()=>Number(document.getElementById('timeline').value)>10);
   await page.locator('#play').click();
   const paused=await page.inputValue('#timeline');
   const afterFrames=await page.locator('#timeline').evaluate(input=>new Promise(resolve=>{
    requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(input.value)));
   }));
   assert.equal(afterFrames,paused);

   await page.click('#clear');
   await page.click('#all');await count(943);
   await page.click('#more');
   await page.selectOption('#group','extra');await count(33);
   const catalogOrder=await page.locator('#cards h3').allTextContents();
   await page.selectOption('#sort','g');
   assert.deepEqual(await page.locator('#cards h3').allTextContents(),catalogOrder);
   assert.equal(await page.locator('#cards .change').count(),0);
   await page.selectOption('#sort','key');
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
