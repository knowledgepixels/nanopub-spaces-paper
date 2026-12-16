#!/usr/bin/env node
// Capture a web page with headless Chrome: a PNG of the whole page and a JSON file
// with the position of every piece of text and every image on it.
//
//   node scripts/capture-page.mjs <url> <out.png> <out.json> [width=1300] [scale=2]
//
// Positions are in CSS pixels; the PNG has <scale> device pixels per CSS pixel.
// Needs Node 22 or later (built-in WebSocket) and Chrome or Chromium.
import { spawn, spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [url, outPng, outJson, widthArg, scaleArg] = process.argv.slice(2);
if (!url || !outPng || !outJson) {
  console.error('usage: capture-page.mjs <url> <out.png> <out.json> [width] [scale]');
  process.exit(2);
}
const width = Number(widthArg || 1300);
const scale = Number(scaleArg || 2);

const bin = ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser']
  .find(c => spawnSync('which', [c]).status === 0);
if (!bin) { console.error('No Chrome/Chromium found.'); process.exit(1); }

const profile = mkdtempSync(join(tmpdir(), 'capture-page-'));
const chrome = spawn(bin, ['--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--user-agent=nanopub-spaces-snapshot',
  'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });

const sleep = ms => new Promise(r => setTimeout(r, ms));

function browserEndpoint() {
  return new Promise((resolve, reject) => {
    let buffer = '';
    chrome.stderr.on('data', chunk => {
      buffer += chunk;
      const m = buffer.match(/DevTools listening on (ws:\/\/[^\s]+)/);
      if (m) resolve(m[1]);
    });
    chrome.on('exit', () => reject(new Error('Chrome exited before it was ready')));
    setTimeout(() => reject(new Error('Chrome did not start in time')), 20000);
  });
}

async function main() {
  const port = new URL(await browserEndpoint()).port;
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
  let nextId = 0;
  const waiting = new Map();
  ws.onmessage = event => {
    const msg = JSON.parse(event.data);
    if (msg.id && waiting.has(msg.id)) {
      const { resolve, reject } = waiting.get(msg.id);
      waiting.delete(msg.id);
      msg.error ? reject(new Error(msg.error.message)) : resolve(msg.result);
    }
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++nextId;
    waiting.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params }));
  });
  const evaluate = async expression =>
    (await send('Runtime.evaluate', { expression, returnByValue: true })).result.value;

  await send('Emulation.setDeviceMetricsOverride', { width, height: 1000, deviceScaleFactor: scale, mobile: false });
  await send('Page.enable');
  await send('Page.navigate', { url });

  // The page fills its panels with further requests, so wait until it has stopped changing.
  let last = '', stable = 0;
  for (let i = 0; i < 120 && stable < 6; i++) {
    await sleep(500);
    const now = await evaluate('document.readyState + "|" + document.body.scrollHeight + "|" + document.body.innerText.length');
    stable = now === last && now.startsWith('complete') ? stable + 1 : 0;
    last = now;
  }

  const boxes = await evaluate(`(() => {
    const out = [];
    const box = (el, extra) => {
      const r = el.getBoundingClientRect();
      if (r.width > 0 && r.height > 0)
        out.push(Object.assign({ x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height, tag: el.tagName.toLowerCase() }, extra));
    };
    for (const el of document.body.querySelectorAll('*')) {
      if (el.tagName === 'IMG') { box(el, { img: el.getAttribute('src') || '' }); continue; }
      const nodes = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
      const own = nodes.map(n => n.textContent).join(' ').replace(/\\s+/g, ' ').trim();
      if (!own) continue;
      // where the text itself ends, which can be well before the end of its element
      let right = 0;
      for (const n of nodes) {
        const range = document.createRange();
        range.selectNodeContents(n);
        for (const r of range.getClientRects()) right = Math.max(right, r.right + scrollX);
      }
      box(el, { text: own, textRight: right });
    }
    return out;
  })()`);
  const height = await evaluate('Math.ceil(document.documentElement.scrollHeight)');
  const shot = await send('Page.captureScreenshot', {
    format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width, height, scale: 1 } });
  writeFileSync(outPng, Buffer.from(shot.data, 'base64'));
  writeFileSync(outJson, JSON.stringify({ url, width, height, scale, boxes }, null, 1));
  console.log(`${outPng}: ${width}x${height} CSS pixels at scale ${scale}, ${boxes.length} boxes`);
  ws.close();
}

main().catch(e => { console.error(e.message); process.exitCode = 1; }).finally(async () => {
  chrome.kill();
  await sleep(300);
  rmSync(profile, { recursive: true, force: true });
});
