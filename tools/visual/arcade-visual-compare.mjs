import { chromium } from 'playwright';
import fs from 'node:fs/promises';
import http from 'node:http';
import path from 'node:path';

const root = process.cwd();
const out = path.join(root, 'artifacts', 'arcade-visual-compare');
await fs.mkdir(out, { recursive: true });
const mime = { '.html':'text/html; charset=utf-8', '.css':'text/css', '.js':'text/javascript', '.woff2':'font/woff2', '.png':'image/png', '.svg':'image/svg+xml' };
const server = http.createServer(async (req, res) => {
  try {
    const pathname = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
    const file = path.resolve(root, '.' + pathname);
    if (!file.startsWith(root + path.sep)) throw new Error('Path traversal');
    const data = await fs.readFile(file);
    res.writeHead(200, { 'content-type': mime[path.extname(file)] || 'application/octet-stream' });
    res.end(data);
  } catch {
    res.writeHead(404); res.end('Not found');
  }
});
await new Promise(resolve => server.listen(4173, '127.0.0.1', resolve));
const browser = await chromium.launch({ headless: true });
const viewports = [{ name:'desktop', width:1440, height:1000 }, { name:'mobile', width:390, height:844 }];
const report = { generatedAt:new Date().toISOString(), source:'/references/web-design/exemplo.html', target:'/games/index.html', viewports:[] };
try {
  for (const viewport of viewports) {
    const ref = await browser.newPage({ viewport, deviceScaleFactor:1, reducedMotion:'reduce' });
    const refResponse = await ref.goto('http://127.0.0.1:4173/references/web-design/exemplo.html', { waitUntil:'networkidle', timeout:90000 });
    await ref.evaluate(async () => { await document.fonts.ready; return true; });
    await ref.screenshot({ path:path.join(out, `reference-${viewport.name}.png`), fullPage:true });
    const referenceMetrics = await ref.evaluate(() => {
      const pick = s => { const e=document.querySelector(s); if(!e) return null; const c=getComputedStyle(e); return { fontFamily:c.fontFamily,fontSize:c.fontSize,fontWeight:c.fontWeight,lineHeight:c.lineHeight,letterSpacing:c.letterSpacing,color:c.color,backgroundColor:c.backgroundColor,display:c.display }; };
      const bodyText=document.body.innerText; return { body:pick('body'), heading:pick('h1'), paragraph:pick('p'), header:pick('header') || pick('[class*="header"]'), errorFallback:/Something went wrong/i.test(bodyText), bodyTextSample:bodyText.slice(0,320) };
    });
    const target = await browser.newPage({ viewport, deviceScaleFactor:1, reducedMotion:'reduce' });
    const targetResponse = await target.goto('http://127.0.0.1:4173/games/index.html', { waitUntil:'networkidle', timeout:90000 });
    await target.evaluate(async () => { await document.fonts.ready; return true; });
    const fontChecks = await target.evaluate(() => ({
      geist:document.fonts.check('400 14px "Geist"'),
      geistMono:document.fonts.check('400 12px "Geist Mono"'),
      loaded:[...document.fonts].filter(f=>f.status==='loaded').map(f=>({family:f.family,weight:f.weight}))
    }));
    await target.screenshot({ path:path.join(out, `arcade-dark-${viewport.name}.png`), fullPage:true });
    await target.locator('[data-theme-choice="light"]').click();
    await target.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
    await target.screenshot({ path:path.join(out, `arcade-light-${viewport.name}.png`), fullPage:true });
    const targetMetrics = await target.evaluate(() => {
      const pick = s => { const e=document.querySelector(s); if(!e) return null; const c=getComputedStyle(e); return { fontFamily:c.fontFamily,fontSize:c.fontSize,fontWeight:c.fontWeight,lineHeight:c.lineHeight,letterSpacing:c.letterSpacing,color:c.color,backgroundColor:c.backgroundColor,display:c.display }; };
      return { body:pick('body'), heading:pick('h1'), paragraph:pick('.hero p'), header:pick('header') || pick('.topbar'), card:pick('.game-card'), floatCta:pick('.float-cta') };
    });
    report.viewports.push({
      ...viewport,
      referenceStatus:refResponse?.status(),
      arcadeStatus:targetResponse?.status(),
      fonts:fontChecks,
      referenceState:referenceMetrics.errorFallback || !referenceMetrics.heading ? 'error-fallback' : 'rendered-content',
      reference:referenceMetrics,
      arcade:targetMetrics
    });
    await ref.close(); await target.close();
  }
  await fs.writeFile(path.join(out,'report.json'), JSON.stringify(report,null,2));
  if (report.viewports.some(v=>v.referenceStatus!==200 || v.arcadeStatus!==200 || !v.fonts.geist || !v.fonts.geistMono || (v.name==='mobile' && v.arcade.floatCta?.display!=='none'))) {
    throw new Error('Visual validation failed: page status or local font check failed');
  }
  const referenceWarning=report.viewports.some(v=>v.referenceState!=='rendered-content') ? 'Reference HTML rendered its application error fallback; screenshot geometry cannot validate the full reference layout. Token and typography metrics were still captured.' : null;
  console.log(JSON.stringify({status:'PASS',out,viewports:report.viewports.map(v=>v.name),fonts:'Geist + Geist Mono loaded locally',referenceWarning}));
} finally {
  await browser.close();
  await new Promise(resolve => server.close(resolve));
}
