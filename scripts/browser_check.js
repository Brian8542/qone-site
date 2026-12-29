// Usage: node browser_check.js <pathsFile> <out.json> [width=375] [height=812] [concurrency=4] [base=http://localhost:8080]
// pathsFile: one URL path per line (e.g. /ko/ or /ko/products/x/). Requests to www.qone.kr are served from the local server.
const {chromium}=require('playwright');const fs=require('fs');
const [,, pf,out,W='375',H='812',C='4',BASE='http://localhost:8080']=process.argv;
const paths=fs.readFileSync(pf,'utf8').split('\n').map(s=>s.trim()).filter(Boolean);
(async()=>{
  const browser=await chromium.launch();const results=[];let i=0;
  async function worker(){
    const ctx=await browser.newContext({viewport:{width:+W,height:+H},deviceScaleFactor:1,isMobile:+W<700,hasTouch:+W<700});
    await ctx.route('**/*',r=>{const u=r.request().url();
      if(u.startsWith(BASE)||u.startsWith('data:')||u.startsWith('blob:'))return r.continue();
      const m=u.match(/^https?:\/\/(www\.)?qone\.kr(\/.*)?$/);
      if(m)return r.continue({url:BASE+(m[2]||'/')});
      return r.abort();});
    while(i<paths.length){const p=paths[i++];const page=await ctx.newPage();
      const rec={path:p,consoleErrors:[],notFound:[],bytes:0,requests:0,biggest:[]};
      page.on('pageerror',e=>rec.consoleErrors.push(String(e).slice(0,200)));
      page.on('console',m=>{if(m.type()==='error'&&!/net::ERR_FAILED|ERR_BLOCKED|Failed to load resource/.test(m.text()))rec.consoleErrors.push(m.text().slice(0,200));});
      page.on('response',async r=>{const u=r.url();if(!u.startsWith(BASE))return;rec.requests++;
        if(r.status()>=400)rec.notFound.push(r.status()+' '+u.replace(BASE,''));
        const len=+(r.headers()['content-length']||0);rec.bytes+=len;rec.biggest.push([len,u.replace(BASE,'')]);});
      try{
        const resp=await page.goto(BASE+p,{waitUntil:'load',timeout:30000});rec.status=resp&&resp.status();
        await page.waitForTimeout(400);
        Object.assign(rec,await page.evaluate(()=>{
          const vw=window.innerWidth,de=document.documentElement;
          const sel=e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(e.className&&typeof e.className==='string'?'.'+e.className.trim().split(/\s+/).slice(0,2).join('.'):'');
          const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'&&+s.opacity>0;};
          const overflow=Math.max(de.scrollWidth,document.body?document.body.scrollWidth:0)-vw;
          let off=[];
          if(overflow>1){for(const e of document.querySelectorAll('body *')){const r=e.getBoundingClientRect();if(r.width>0&&r.right>vw+1&&vis(e)){off.push([sel(e),Math.round(r.right),Math.round(r.width)]);if(off.length>=6)break;}}}
          const imgs=[...document.images];
          const brokenImgs=imgs.filter(i=>i.complete&&i.naturalWidth===0&&i.getAttribute('src')).map(i=>i.getAttribute('src')).slice(0,8);
          let small=[];for(const e of document.querySelectorAll('a[href],button,input:not([type=hidden]),select,[role=button]')){if(!vis(e))continue;const r=e.getBoundingClientRect();if(r.width<24||r.height<24){const s=getComputedStyle(e);if(s.display==='inline'&&e.closest('p,li,td,dd,span'))continue;small.push(sel(e)+' '+Math.round(r.width)+'x'+Math.round(r.height));}}
          let tiny=0;const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);const seen=new Set();while(tw.nextNode()){const n=tw.currentNode;if(!n.nodeValue.trim())continue;const e=n.parentElement;if(!e||seen.has(e)||!vis(e))continue;seen.add(e);if(parseFloat(getComputedStyle(e).fontSize)<11)tiny++;}
          const nav=performance.getEntriesByType('navigation')[0]||{};
          return {title:document.title,lang:de.lang,overflowPx:overflow,overflowEls:off,brokenImgs,smallTargets:small.length,smallTargetsEx:small.slice(0,5),tinyText:tiny,
            imgCount:imgs.length,imgNoLazy:imgs.filter(i=>i.loading!=='lazy').length,domNodes:document.getElementsByTagName('*').length,
            dcl:Math.round(nav.domContentLoadedEventEnd||0),load:Math.round(nav.loadEventEnd||0),h1:[...document.querySelectorAll('h1')].map(h=>h.innerText.trim().slice(0,80))};}));
      }catch(e){rec.error=String(e).slice(0,200);}
      rec.biggest=rec.biggest.sort((a,b)=>b[0]-a[0]).slice(0,3);
      results.push(rec);await page.close();}
    await ctx.close();}
  await Promise.all(Array.from({length:+C},worker));await browser.close();
  results.sort((a,b)=>a.path<b.path?-1:1);fs.writeFileSync(out,JSON.stringify(results,null,1));
  const n=results.length,ov=results.filter(r=>r.overflowPx>1),ce=results.filter(r=>r.consoleErrors.length),nf=results.filter(r=>r.notFound.length),bi=results.filter(r=>r.brokenImgs&&r.brokenImgs.length),er=results.filter(r=>r.error||r.status>=400);
  console.log(`pages=${n} overflow=${ov.length} consoleErr=${ce.length} with404=${nf.length} brokenImg=${bi.length} loadErr=${er.length} avgBytes=${Math.round(results.reduce((s,r)=>s+r.bytes,0)/n/1024)}KB avgLoad=${Math.round(results.reduce((s,r)=>s+(r.load||0),0)/n)}ms`);
  for(const r of ov.slice(0,15))console.log('OVERFLOW',r.path,r.overflowPx,JSON.stringify(r.overflowEls.slice(0,3)));
  for(const r of ce.slice(0,8))console.log('CONSOLE',r.path,r.consoleErrors[0]);
  for(const r of nf.slice(0,8))console.log('404',r.path,r.notFound.slice(0,3).join(' | '));
  for(const r of bi.slice(0,8))console.log('BROKENIMG',r.path,r.brokenImgs.slice(0,3).join(' | '));
  for(const r of er.slice(0,8))console.log('LOADERR',r.path,r.status,r.error||'');
})();
