#!/usr/bin/env node
// Multi-scene PS2 Story renderer using Playwright + Three.js + ffmpeg
// Usage:
//   node render.mjs stills <project_dir> <times_csv> <out_dir>
//   node render.mjs video  <project_dir> <out.mp4> [fps=30] [from=0] [to=DURATION]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const KIT = path.resolve(HERE, '..', '..', 'kit');
const { chromium } = await import(pathToFileURL(path.join(KIT, 'node_modules', 'playwright', 'index.mjs')).href);

const [mode, projArg, a, b, c, d] = process.argv.slice(2);
if (!mode || !projArg) {
  console.error('usage: render.mjs <stills|video> <project_dir> ...');
  process.exit(1);
}
const PROJ = path.resolve(projArg);

const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.woff2': 'font/woff2',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.mp3': 'audio/mpeg',
  '.wav': 'audio/wav',
};

const server = http.createServer((req, res) => {
  let clean;
  try {
    clean = path.posix.normalize('/' + decodeURIComponent(req.url.split('?')[0]));
  } catch {
    res.writeHead(400); res.end(); return;
  }
  let base = PROJ;
  let rel = clean.slice(1);
  if (clean.startsWith('/kit/')) {
    base = KIT;
    rel = clean.slice(5);
  }
  const full = path.resolve(base, rel || 'index.html');
  if (full.includes('\0') || (full !== base && !full.startsWith(base + path.sep))) {
    res.writeHead(403); res.end(); return;
  }
  fs.readFile(full, (err, data) => {
    if (err) { res.writeHead(404); res.end('Not found: ' + clean); return; }
    res.writeHead(200, { 'content-type': TYPES[path.extname(full).toLowerCase()] || 'application/octet-stream' });
    res.end(data);
  });
}).listen(0, '127.0.0.1');

if (!server.listening) {
  await new Promise((ok, fail) => { server.once('listening', ok); server.once('error', fail); });
}
const port = server.address().port;

const GL = process.env.GL === 'swiftshader'
  ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']
  : ['--enable-gpu', '--ignore-gpu-blocklist'];

const browser = await chromium.launch({ args: GL });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
page.on('console', m => { if (m.type() === 'error') console.error('[page error]', m.text()); });
page.on('pageerror', e => console.error('[pageerror]', e.message));

await page.goto(`http://127.0.0.1:${port}/index.html?render=1`, { waitUntil: 'networkidle' });
await page.waitForFunction(() => typeof window.renderAt === 'function' && window.ready);
await page.evaluate(() => window.ready);

if (mode === 'stills') {
  const times = a.split(',').map(Number);
  const outDir = path.resolve(b);
  fs.mkdirSync(outDir, { recursive: true });
  for (const t of times) {
    const t0 = Date.now();
    await page.evaluate(ts => window.renderAt(ts), t);
    const buf = await page.screenshot({ clip: { x: 0, y: 0, width: 1080, height: 1920 }, type: 'png' });
    const fname = `t_${String(Math.round(t * 100)).padStart(5, '0')}_${t.toFixed(2)}s.png`;
    fs.writeFileSync(path.join(outDir, fname), buf);
    console.log(`still ${t.toFixed(2)}s -> ${fname} (${Date.now() - t0} ms)`);
  }
} else if (mode === 'video') {
  const outMp4 = path.resolve(a);
  fs.mkdirSync(path.dirname(outMp4), { recursive: true });
  const fps = Number(b || 30);
  const dur = await page.evaluate(() => Number(window.DURATION));
  const from = Number(c || 0);
  const to = Math.min(Number(d || dur), dur);
  const n0 = Math.round(from * fps);
  const n1 = Math.ceil(to * fps);
  const useJpeg = process.env.FMT !== 'png';
  const ffArgs = [
    '-y', '-v', 'error',
    '-f', 'image2pipe',
    '-framerate', String(fps),
    '-c:v', useJpeg ? 'mjpeg' : 'png',
    '-i', '-',
    '-c:v', 'libx264',
    '-preset', 'medium',
    '-crf', '18',
    '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart',
    outMp4,
  ];
  const ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'inherit', 'inherit'] });
  const T0 = Date.now();
  for (let n = n0; n < n1; n++) {
    const ts = Math.min(n / fps, dur);
    await page.evaluate(t => window.renderAt(t), ts);
    const buf = useJpeg
      ? await page.screenshot({ clip: { x: 0, y: 0, width: 1080, height: 1920 }, type: 'jpeg', quality: 95 })
      : await page.screenshot({ clip: { x: 0, y: 0, width: 1080, height: 1920 }, type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((n - n0) % 60 === 0 || n === n1 - 1) {
      const done = n - n0 + 1;
      const msPer = (Date.now() - T0) / done;
      const rem = ((n1 - n - 1) * msPer / 1000).toFixed(0);
      console.log(`frame ${done}/${n1 - n0} (${msPer.toFixed(0)} ms/f, ~${rem}s left)`);
    }
  }
  ff.stdin.end();
  const code = await new Promise(r => ff.on('close', r));
  if (code !== 0) process.exit(code);
  console.log(`video rendered in ${((Date.now() - T0) / 1000).toFixed(1)}s -> ${outMp4}`);
} else {
  console.error('unknown mode:', mode);
  process.exit(1);
}

await browser.close();
server.close();
