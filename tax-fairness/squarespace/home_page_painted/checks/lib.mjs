// The live page, or with NEW=../front-page-code.html the live page with that code in place of its own, in this private browser only. Nothing is published.
import fs from 'fs'; import path from 'path'; import { chromium } from 'playwright';
export const pw = { chromium }, LIVE = process.env.LIVE || 'https://www.hitaxfairness.org/', NEW = process.env.NEW || '', OUT = path.join(process.env.OUT || '/tmp/tfc-front-page-checks', '/'); fs.mkdirSync(OUT, { recursive: true });
const PICS = path.join(path.dirname(new URL(import.meta.url).pathname), '../pictures/'), OURS = /<!-- The painted front page[\s\S]*?<\/script>/; let page0 = '';
export const html = async () => { if (!page0) page0 = await (await fetch(LIVE, { headers: { 'user-agent': 'Mozilla/5.0 asset-fetch/1.0' } })).text(); if (!NEW) return page0; const code = fs.readFileSync(NEW, 'utf8').trim(); if (OURS.test(page0)) return page0.replace(OURS, () => code); const i = page0.indexOf('</head>'); return page0.slice(0, i) + code + page0.slice(i); };
export const dress = async c => { if (!NEW) return; const body = await html(); await c.route(u => u.href.split(/[?#]/)[0] === LIVE, r => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body }));
  await c.route('https://images.squarespace-cdn.com/tfc-local/**', r => { const f = PICS + r.request().url().split('/').pop(); return fs.existsSync(f) ? r.fulfill({ status: 200, contentType: 'image/webp', headers: { 'access-control-allow-origin': '*' }, body: fs.readFileSync(f) }) : r.abort(); }); };
// keep test visits out of the site's visitor numbers
export const quiet = c => c.route(/squarespace\.com\/api\/(census|1\/performance)|\/api\/census|sqs-analytics|google-analytics|googletagmanager|facebook\.net|adsrvr/, r => r.abort());
