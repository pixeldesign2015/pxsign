#!/usr/bin/env node
// Job 5 - B-roll source #2: screen recording of a real website.
// Opens the page, holds, scrolls slowly to the part you talk about, zooms in,
// draws a box around it with a short label, holds, and saves a video.
//
// Usage:
//   node record_site.mjs --url https://example.com --target "css selector or text=Visible words" \
//        --label "member builds" --out broll/site.webm [--w 1920 --h 1080 --zoom 1.6 --hold 1.5 --scroll 2.5]
//
// Then convert for the edit:  ffmpeg -i site.webm -c:v libx264 -pix_fmt yuv420p -r 30 site.mp4
// Needs: Playwright (preinstalled in Claude cloud sessions; locally: npm i -D playwright && npx playwright install chromium)
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const args = Object.fromEntries(
  process.argv.slice(2).reduce((acc, cur, i, arr) => {
    if (cur.startsWith('--')) {
      acc.push([cur.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : 'true']);
    }
    return acc;
  }, []),
);

const W = Number(args.w ?? 1920);
const H = Number(args.h ?? 1080);
const ZOOM = Number(args.zoom ?? 1.6);
const HOLD = Number(args.hold ?? 1.5) * 1000;
const SCROLL = Number(args.scroll ?? 2.5) * 1000;
const out = args.out ?? 'site.webm';

if (!args.url || !args.target) {
  console.error('need --url and --target');
  process.exit(2);
}

const tmpDir = fs.mkdtempSync(path.join(path.dirname(path.resolve(out)), '.rec-'));
const browser = await chromium.launch();
const context = await browser.newContext({
  viewport: { width: W, height: H },
  recordVideo: { dir: tmpDir, size: { width: W, height: H } },
});
const page = await context.newPage();
await page.goto(args.url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => page.waitForTimeout(3000));
await page.waitForTimeout(HOLD);

const target = page.locator(args.target).first();
const box = await target.boundingBox();
if (!box) {
  console.error(`target not found: ${args.target}`);
  await browser.close();
  process.exit(1);
}

// Slow eased scroll so the target ends up in the middle of the screen.
const startY = await page.evaluate(() => window.scrollY);
const endY = Math.max(0, startY + box.y - H / 2 + box.height / 2);
const steps = Math.max(1, Math.round(SCROLL / 16));
for (let i = 1; i <= steps; i++) {
  const t = i / steps;
  const ease = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  await page.evaluate((y) => window.scrollTo(0, y), startY + (endY - startY) * ease);
  await page.waitForTimeout(16);
}
await page.waitForTimeout(400);

// Zoom toward the target, then draw the labelled box.
const handle = await target.elementHandle();
await page.evaluate(
  ({ el, zoom, label }) => {
    const r = el.getBoundingClientRect();
    const cx = r.left + r.width / 2;
    const cy = r.top + r.height / 2;
    // Never zoom so far that the target (plus its box) leaves the screen.
    const fit = Math.min(zoom, (0.86 * window.innerWidth) / r.width, (0.8 * window.innerHeight) / r.height);
    const z = Math.max(1, fit);
    const root = document.documentElement;
    root.style.transition = 'transform 1.2s cubic-bezier(.22,1,.36,1)';
    root.style.transformOrigin = `${cx + window.scrollX}px ${cy + window.scrollY}px`;
    root.style.transform = `translate(${window.innerWidth / 2 - cx}px, ${window.innerHeight / 2 - cy}px) scale(${z})`;
    setTimeout(() => {
      const pad = 12;
      const b = document.createElement('div');
      b.style.cssText = `position:absolute;left:${r.left + window.scrollX - pad}px;top:${r.top + window.scrollY - pad}px;width:${r.width + pad * 2}px;height:${r.height + pad * 2}px;border:4px solid #ff4d2e;border-radius:14px;box-shadow:0 0 0 9999px rgba(0,0,0,.25);opacity:0;transition:opacity .4s;z-index:2147483647;pointer-events:none`;
      const tag = document.createElement('div');
      tag.textContent = label;
      tag.style.cssText = 'position:absolute;left:-4px;top:-46px;background:#ff4d2e;color:#fff;font:600 22px/1 system-ui,sans-serif;padding:10px 14px;border-radius:10px;white-space:nowrap';
      if (label) {
        b.appendChild(tag);
      }
      document.body.appendChild(b);
      requestAnimationFrame(() => {
        b.style.opacity = '1';
      });
    }, 1300);
  },
  { el: handle, zoom: ZOOM, label: args.label ?? '' },
);
await page.waitForTimeout(1300 + 400 + HOLD + 1000);

const video = page.video();
await context.close();
await browser.close();
fs.renameSync(await video.path(), out);
fs.rmSync(tmpDir, { recursive: true, force: true });
console.log(`recorded -> ${out}`);
