// node se.mjs <url> <utprefiks> [ventms]  -> skjermbilde, html, liste over nettverkskall
import { createRequire } from 'module';
const require = createRequire('/Users/vegarbakken/sot-maskin/repo/node_modules/');
const { chromium } = require('playwright');
import fs from 'fs';
const [url, ut, vent='8000'] = process.argv.slice(2);
const b = await chromium.launch({ channel: process.env.CH||undefined, headless: process.env.HEAD ? false : true, args:['--disable-blink-features=AutomationControlled'] });
const ctx = await b.newContext({ userAgent:'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36', locale:'nb-NO', viewport:{width:1400,height:1000}});
const p = await ctx.newPage();
const kall = [];
p.on('response', async r => { const u=r.url(); const t=r.headers()['content-type']||''; kall.push(`${r.status()} ${t.split(';')[0]} ${u}`);
  if (t.includes('json') && !u.includes('google')) { try { fs.appendFileSync(ut+'.json.txt', `### ${u}\n`+(await r.text()).slice(0,200000)+'\n'); } catch(e){} } });
try { await p.goto(url, { waitUntil:'domcontentloaded', timeout:60000 }); } catch(e) { console.log('goto', e.message); }
await p.waitForTimeout(+vent);
await p.screenshot({ path: ut+'.png', fullPage:false });
fs.writeFileSync(ut+'.html', await p.content());
fs.writeFileSync(ut+'.kall.txt', kall.join('\n'));
console.log('tittel:', await p.title(), 'kall', kall.length);
await b.close();
