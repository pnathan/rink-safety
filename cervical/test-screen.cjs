const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/chromium',args:['--no-sandbox']});
  try{
    for(const width of [375,1280]){
      const p=await browser.newPage({viewport:{width,height:820}});
      const errors=[];
      p.on('pageerror',e=>errors.push(e.message));
      await p.goto(process.env.SCREEN_URL||pathToFileURL(require('node:path').join(__dirname, '../_site/Screen.html')).href);
      assert.equal(await p.locator('article').count(),7);
      assert.equal(await p.getByText('Two-speed fit',{exact:false}).count(),7);
      for(const [id,n] of [['skate',25],['all',943],['rear',7]]){
        await p.click('#'+id);
        assert((await p.textContent('#count')).startsWith(n+' records'));
      }
      await p.click('#bauer');
      assert((await p.textContent('#results')).includes('RE-AKT 200'));
      await p.selectOption('#order','g_median');
      const [file]=await Promise.all([p.waitForEvent('download'),p.click('#export')]);
      const rows=require('node:fs').readFileSync(await file.path(),'utf8').split('\n');
      assert.equal(rows.length,1+await p.locator('article').count());
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      assert.deepEqual(errors,[]);
      await p.close();
      console.log(width,'passed');
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
