// capture_frames.mjs (v3) — Frame-accurate headless capture using Playwright
// Auto-reads { width, height, fps, duration } from window.getMeta() so 360x640 and 270x480 never crop.
// Usage: node scripts/capture_frames.mjs <html_file> <out_dir> [override_fps] [override_duration_sec]
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright';

const htmlFile = process.argv[2] || 'templates/scene_template.html';
const outDir = process.argv[3] || 'frames';
const argFps = process.argv[4] ? Number(process.argv[4]) : null;
const argDuration = process.argv[5] ? Number(process.argv[5]) : null;

fs.mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch({
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
});
const page = await browser.newPage({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 1 });
const url = pathToFileURL(path.resolve(htmlFile)).href;

await page.goto(url, { waitUntil: 'networkidle' });

// Read exact logical dimensions & timing from the scene itself
const meta = await page.evaluate(() => {
  if (typeof window.getMeta === 'function') return window.getMeta();
  return { width: 270, height: 480, fps: 30, duration: 12 };
});

const width = meta.width || 360;
const height = meta.height || 640;
const fps = argFps || meta.fps || 30;
const durationSec = argDuration || meta.duration || 12;
const totalFrames = Math.ceil(fps * durationSec);

await page.setViewportSize({ width, height });

// Lock stage to exact 1:1 logical pixels at top-left
await page.evaluate(() => {
  const stage = document.getElementById('stage');
  if (stage) {
    stage.style.transform = 'scale(1)';
    stage.style.position = 'fixed';
    stage.style.top = '0';
    stage.style.left = '0';
    stage.style.boxShadow = 'none';
  }
});

console.log(`Capturing ${totalFrames} frames @ ${fps}fps (${width}x${height}) -> '${outDir}/'`);

for (let i = 0; i < totalFrames; i++) {
  const t = i / fps;
  await page.evaluate((sec) => {
    if (typeof window.seekTo === 'function') window.seekTo(sec);
  }, t);

  const frameName = `frame_${String(i + 1).padStart(4, '0')}.png`;
  await page.screenshot({ path: path.join(outDir, frameName) });
  if (i % fps === 0 || i === totalFrames - 1) {
    console.log(`Captured ${i + 1}/${totalFrames} (t=${t.toFixed(2)}s)`);
  }
}

await browser.close();
console.log(`Done! Saved ${totalFrames} crisp PNG frames to '${outDir}/'.`);
