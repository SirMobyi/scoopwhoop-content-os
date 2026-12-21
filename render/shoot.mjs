// Screenshot HTML files to PNG at exactly 1080x1350 by driving a headless Chromium-based browser over its debugging port.
// usage: node shoot.mjs <file.html> [more.html ...]   -> writes file.png next to each
// (The one-shot --screenshot flag hangs in Brave on this machine; the debugging-port route works.)
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const BROWSERS = ['/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium'];
const bin = BROWSERS.find(existsSync);
if (!bin) { console.error('No Chromium-based browser found; edit BROWSERS in shoot.mjs'); process.exit(2); }
const W = 1080, H = 1350, port = 9300 + Math.floor(Math.random() * 600);
const profile = mkdtempSync(join(tmpdir(), 'sw-render-'));
const proc = spawn(bin, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
  `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let code = 0;
try {
  let target;
  for (let i = 0; i < 40 && !target; i++) {
    await sleep(250);
    try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === 'page'); } catch {}
  }
  if (!target) throw new Error('browser did not start');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let id = 0; const pending = new Map(), events = [];
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { pending.get(d.id)?.(d); pending.delete(d.id); } else events.push(d.method); };
  const send = (method, params = {}) => new Promise((r, j) => { const n = ++id; pending.set(n, d => d.error ? j(new Error(method + ': ' + d.error.message)) : r(d.result)); ws.send(JSON.stringify({ id: n, method, params })); });
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  for (const f of process.argv.slice(2)) {
    events.length = 0;
    const cm = readFileSync(f, 'utf8').match(/<meta name="canvas" content="(\d+)x(\d+)"/); const cw = cm ? +cm[1] : W, ch = cm ? +cm[2] : H;   // reels declare 1080x1920
    await send('Emulation.setDeviceMetricsOverride', { width: cw, height: ch, deviceScaleFactor: 1, mobile: false });
    await send('Page.navigate', { url: pathToFileURL(resolve(f)).href });
    for (let i = 0; i < 80 && !events.includes('Page.loadEventFired'); i++) await sleep(100);
    // Wait for web fonts and images, then report which fonts actually loaded so a silent fallback is visible.
    const r = await send('Runtime.evaluate', { awaitPromise: true, returnByValue: true, expression:
      `(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r;setTimeout(r,8000)})));await new Promise(r=>setTimeout(r,200));return [...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family.replace(/"/g,'')+' '+f.weight).filter((v,i,a)=>a.indexOf(v)===i).join(', ')})()` });
    const clear = /<meta name="transparent"/.test(readFileSync(f, 'utf8'));   // reel overlays keep an alpha channel
    await send('Emulation.setDefaultBackgroundColorOverride', clear ? { color: { r: 0, g: 0, b: 0, a: 0 } } : {});
    const shot = await send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: cw, height: ch, scale: 1 } });
    const out = f.replace(/\.html$/, '.png'); writeFileSync(out, Buffer.from(shot.data, 'base64'));
    console.log(out + '  fonts: ' + (r.result.value || 'NONE LOADED (fallback fonts in use)'));
  }
  ws.close();
} catch (e) { console.error('shoot failed: ' + e.message); code = 1; }
proc.kill(); await sleep(300); rmSync(profile, { recursive: true, force: true }); process.exit(code);
