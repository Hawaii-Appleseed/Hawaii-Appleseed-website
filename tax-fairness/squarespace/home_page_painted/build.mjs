// Builds front-page-code.html, the one piece of code behind the painted front page of hitaxfairness.org.   node build.mjs
// It goes into Squarespace: Pages > Home > Page Settings > Advanced > Page Header Code Injection. It adds the paintings, the signs and the movement round the page's own text and buttons, which stay ordinary blocks. Empty the field and the page is plain.
import fs from 'fs'; import path from 'path';
const here = path.dirname(new URL(import.meta.url).pathname), OUT = process.argv[2] || here + '/front-page-code.html', rd = f => fs.readFileSync(f, 'utf8'), at = f => path.join(here, f);
const edges = JSON.parse(rd(at('edges.json'))), urls = JSON.parse(rd(at('urls.json')));
// every picture, by the name it has in the asset library. Coast planes come first
const file = {}, fresh = new Set(); const add = name => { file[name] = at(`pictures/${name}.webp`); return name; };
const url = name => { if (!file[name]) throw new Error('no picture ' + name); if (!urls[name]) fresh.add(name); return urls[name] || `https://images.squarespace-cdn.com/tfc-local/${name}.webp`; };
for (const n of ['sky', 'plain', 'hill', 'ridge', 'shrub']) for (const w of [1440, 2880]) add(`front-coast-${n}-${w}`);
for (const n of ['homes-phone-sky', 'homes-phone-front4', 'homes-front4-1440', 'homes-front4-2880', 'table-2480', 'table-phone', 'receipts-flat-1020', 'receipts-flat-2040', 'receipts-flat-phone', 'street-front3-1440', 'street-front3-2880', 'street-wide', 'clinic2', 'walkup2', 'school2', 'grocery', 'capitol-sky-1440', 'capitol-sky-2225', 'capitol-sky-phone', 'capitol-front-1440', 'capitol-front-2880', 'capitol-front-phone', 'post', 'post-phone', 'board-white', 'board-blue', 'evening-sky', 'evening-phone-sky', 'evening-people', 'evening-phone-people']) add('front-' + n);
const size = n => { const b = fs.readFileSync(file[n]), t = b.toString('latin1', 12, 16); if (t === 'VP8X') return [1 + b.readUIntLE(24, 3), 1 + b.readUIntLE(27, 3)]; if (t === 'VP8 ') return [b.readUInt16LE(26) & 16383, b.readUInt16LE(28) & 16383]; const v = b.readUInt32LE(21); return [1 + (v & 16383), 1 + (v >>> 14 & 16383)]; }, wh = n => { const [w, h] = size(n); return `width="${w}" height="${h}"`; };
// Squarespace returns no picture wider than 2,500 px, whatever was uploaded
const CAP = 2500, set = (n, ws) => ws.map(w => `${url(`front-${n}-${w}`)} ${Math.min(w, CAP)}w`).join(', '), lazy = 'loading="lazy" decoding="async"', phone = n => `<source media="(max-width:767px)" ${wh('front-' + n)} srcset="${url('front-' + n)}">`;
const pic = (n, d, { alt = '', ph = '', w = 1440, h = 664, big = 2880 } = {}) => { const i = `<img alt="${alt}"${d ? ` data-d="${d}"` : ''} width="${w}" height="${h}" ${lazy} src="${url(`front-${n}-1440`)}" srcset="${set(n, [1440, big])}" sizes="99vw">`; return ph ? `<picture>${phone(ph)}${i}</picture>` : i; };
const wide = (n, cls, ws, sizes, more) => `<picture>${phone(n + '-phone')}<img class="${cls}"${more} ${wh(`front-${n}-${ws.at(-1)}`)} ${lazy} src="${url(`front-${n}-${ws[0]}`)}" srcset="${set(n, ws)}" sizes="${sizes}"></picture>`;
const T = JSON.parse(rd(at('coast-sizes.json'))), OILSIZES = '(max-width: 767px) max(103vw, min(155vw, 660px)), (max-width: 1150px) 1185px, 99vw', sky = o => pic('coast-sky', '2,20', { h: 694, ...o });
const plane = (n, alt = '') => `<img class="${n}" alt="${alt}" style="--t:${T[n][2]}" width="${T[n][0]}" height="${T[n][1]}" src="${url(`front-coast-${n}-1440`)}" srcset="${set('coast-' + n, [1440, 2880])}" sizes="${OILSIZES}">`;
const PRIORITIES = [['white', 'Increase the Tax on Luxury Homes', '/conveyance-tax', 'Modernize the tax on property sales and dedicate its revenue to the Department of Hawaiian Home Lands.'], ['blue', 'Tax Profits Like Paychecks', '/capital-gains', 'Tax capital gains at the same rates as ordinary income.'], ['white', 'Preserve Working Families’ Tax Credits', '/tax-credits-2', 'Extend the earned income and food/excise tax credits before they expire, and protect the child and dependent care tax credit.']];
const H = {
  oil: `<div class="oil">${plane('sky', 'Oil painting of a green coast with white surf, farm fields and wind turbines, seen from a leafy ridge under a wide sky')}${['plain', 'hill', 'ridge', 'shrub'].map(n => plane(n)).join('')}</div>`,
  why: `<div class="art"><div class="air">${sky({ ph: 'homes-phone-sky' })}</div><div class="land">${pic('homes-front4', '9,0', { ph: 'homes-phone-front4', alt: 'Painting of a quiet street of small wooden houses' })}</div></div>`,
  chart: `<div class="art">${wide('table', 'table', [2480], '(min-width:2400px) 99vw,(min-width:1458px) 2470px,(min-width:1037px) 169vw,1750px', ' alt="" data-d="0,10"')}${wide('receipts-flat', 'bills', [1020, 2040], '(min-width:1458px) 1033px,(min-width:1037px) 71vw,735px', ' alt="Painting of two paper receipts on a blue table: a long one with loose change on it, and a shorter one with a gold watch on it"')}</div>`,
  pays: `<div class="art"><div class="air">${sky()}</div><div class="land"><picture><source media="(min-width:1459px)" ${wh('front-street-wide')} srcset="${url('front-street-wide')}">${pic('street-front3', '9,0', { h: 724, alt: 'Painting of a street with a health center, an apartment building, a school with its bus and a little grocery store' })}</picture></div></div>`,
  cards: [['clinic2', 'Painting of a health center'], ['walkup2', 'Painting of a three-story apartment building'], ['school2', 'Painting of an elementary school with a school bus out front'], ['grocery', 'Painting of a little grocery store with fruit and vegetables out front']].map(([n, alt]) => `<img class="place" alt="${alt}" width="1160" height="674" ${lazy} src="${url('front-' + n)}">`),
  pri: `<div class="art"><div class="air">${wide('capitol-sky', 'over', [1440, 2225], '99vw', ' alt="" data-d="2,14"')}</div></div>`,
  signs: `<div class="fe-block b-signs"><div class="ground">${wide('capitol-front', 'capitol', [1440, 2880], '99vw', ' alt="Painting of the Hawaiʻi State Capitol and its lawn" data-d="5,6"')}</div><ul class="signs" role="list">${PRIORITIES.map(([b, t, u, x]) => `<li><picture>${phone('post-phone')}<img class="post" alt="" ${wh('front-post')} ${lazy} src="${url('front-post')}"></picture><img class="board" alt="" ${wh(`front-board-${b}`)} ${lazy} src="${url(`front-board-${b}`)}"><h3><a href="${u}">${t.replace('Like ', 'Like\u00a0')}</a></h3><p>${x}</p></li>`).join('')}</ul></div>`,
  people: `<div class="b-evening"><picture>${phone('evening-phone-sky')}<img class="sky" data-d="2,0" alt="" ${wh('front-evening-sky')} ${lazy} src="${url('front-evening-sky')}"></picture><picture>${phone('evening-phone-people')}<img class="people" data-d="9,0,14" alt="Silhouettes of a group of people standing together on a hill at sunset" ${wh('front-evening-people')} ${lazy} src="${url('front-evening-people')}"></picture></div>`,
};
// the page's sections. A duplicated page gets new section and block names: they are here, in PLAIN below, in page.css and in checks/suite.mjs
const SECTIONS = { hero: '6b2e49fc9b630c079903c839', why: '6b2e49fc9b630c079903c83d', chart: '6b2e49fc9b630c079903c841', pays: '6b2e49fc9b630c079903c845', pri: '6b2e49fc9b630c079903c849', people: '6b2e49fc9b630c079903c84d' };
const min = s => s.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\n\s*/g, '\n').replace(/\n{2,}/g, '\n').trim();
const cssAll = () => scope((`:root{${[['et', 'edge-top'], ['et2', 'edge-top2'], ['et3', 'edge-top3'], ['eb', 'edge-bottom'], ['eb2', 'edge-bottom2']].map(([v, n]) => `--${v}:url(${urls[n] || edges[n]})`).join(';')}}\n${min(rd(at('hero.css')))}\n${min(rd(at('page.css')))}`)).replace(/\n\s*/g, '\n').trim();
const MINE = /\.(hero|oil|p-(why|chart|pays|pri)|b-(people|photo|lead|rest|join|signs|evening)|art|ground|signs)\b/, scope = t => { let out = '', i = 0; while (i < t.length) { const j = t.indexOf('{', i); if (j < 0) { out += t.slice(i); break; } const sel = t.slice(i, j).trim(); let d = 1, k = j + 1; for (; d; k++) d += (t[k] === '{') - (t[k] === '}'); const body = t.slice(j + 1, k - 1); out += /^@(media|supports)/.test(sel) ? `${sel}{\n${scope(body)}\n}\n` : `${/^(:root|@font-face)/.test(sel) ? sel : sel.split(/,(?![^(]*\))/).map(x => MINE.test(x) ? x.trim() : ':where(.painted) ' + x.trim()).join(',')}{${body}}\n`; i = k; } return out; };
const js = f => rd(f).replace(/^\s*\/\/.*\n/gm, '').trim();
// the plain page (in the editor, or with scripts off): two phone fixes (squarespace/custom.css has the same ones for the old home page's blocks), and navy behind the opening words now that the photo is gone
const PLAIN = `@media (max-width:767px){
.fe-block-fd6d0258b6017e256214{padding-top:18px}
body:not(.sqs-is-page-editing) .fe-block-71f8ff26959a22ce2895,body:not(.sqs-is-page-editing) .fe-block-2226f6107064af8020da,body:not(.sqs-is-page-editing) .fe-block-7f704f61deb5364d3154{grid-column-start:2!important;grid-column-end:10!important}
}
html:not(.painted) section[data-section-id="${SECTIONS.hero}"] .section-background{background:#253551}`;
const css = PLAIN + '\n' + cssAll();
const script = `(() => {
  const d = document, S = ${JSON.stringify(SECTIONS)}, H = ${JSON.stringify(H).replace(/<\//g, '<\\/')};
  if (self !== top) return;                                        // the Squarespace editor shows the plain page, so its blocks can be edited as usual
  d.documentElement.classList.add('painted');
  const sec = k => d.querySelector('section[data-section-id="' + S[k] + '"]'), whole = k => sec(k) && (d.readyState !== 'loading' || sec(k).nextElementSibling || d.querySelector('footer')), first = (e, h) => e.insertAdjacentHTML('afterbegin', h);
  // each step waits for the piece of the page it needs, then runs once
  const jobs = [
    () => { const s = sec('hero'), b = s && s.querySelector('.content-wrapper'); if (!b) return; s.classList.add('hero'); const t = d.querySelector('header'); if (t && t.offsetHeight > 40) s.style.setProperty('--hh', t.offsetHeight + 'px'); const o = s.querySelector('.section-border'); if (o) o.remove(); first(s, H.oil); return true; },
    ...['why', 'chart', 'pays', 'pri'].map(k => () => { const s = sec(k); if (!s) return; s.classList.add('p-' + k); first(s, H[k]); return true; }),
    () => { const s = sec('people'); if (!s) return; s.classList.add('b-people'); first(s, H.people); return true; },
    () => { if (!whole('pays')) return; const s = sec('pays'); s.querySelectorAll('.tfc-icon-card').forEach((c, i) => H.cards[i] && first(c, H.cards[i])); const h = s.querySelector('h4'), t = h ? h.innerHTML : '', k = t.indexOf('depend on. ') + 11; if (k > 10) h.innerHTML = '<span class="b-lead">' + t.slice(0, k) + '</span><span class="b-rest">' + t.slice(k) + '</span>'; return true; },
    () => { if (!whole('pri')) return; const g = sec('pri').querySelector('.fluid-engine'); if (g) g.insertAdjacentHTML('beforeend', H.signs); return true; },
    () => { if (!whole('people')) return; const h = sec('people').querySelector('h2'); if (h) h.innerHTML = h.innerHTML.replace('future—join us.', '<span class="b-join">future—join</span> us.'); return true; },
  ];
  const run = () => { for (let i = jobs.length; i--;) if (jobs[i]()) jobs.splice(i, 1); }, see = new MutationObserver(run); see.observe(d.documentElement, { childList: true, subtree: true });
  const ready = () => { run(); see.disconnect(); if (!sec('hero')) return;
${js(at('drift.js'))}
${js(at('scenes.js'))}
  };
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', ready); else ready();
})();`;
const pre = (n, media) => `<link rel="preload" as="image" type="image/webp"${media ? ` media="${media}"` : ''} href="${url(`front-coast-${n}-1440`)}" imagesrcset="${set('coast-' + n, [1440, 2880])}" imagesizes="${OILSIZES}">`;
const out = `<!-- The painted front page (December 2026). Everything it adds to this page is in this field; the text and buttons are ordinary blocks, edited as usual. The editor shows the plain page on purpose.
Pictures: Assets, folder "Front page paintings". The words on the three signs are in the script below, under "signs": they repeat the 2027 Priorities page, so change them here when that page changes. -->
${['sky', 'plain'].map(n => pre(n)).join('\n')}
<style>
${css}
</style>
<script>
${script}
</script>
`;
fs.writeFileSync(OUT, out); console.log(path.basename(OUT), (out.length / 1024).toFixed(1) + ' KB, pictures', Object.keys(file).length, (Object.values(file).reduce((a, f) => a + fs.statSync(f).size, 0) / 1048576).toFixed(2) + ' MB');
if (fresh.size) console.log('NOT UPLOADED YET (previews work, the live page would show gaps):', [...fresh].join(', '), '\nUpload them to Assets > "Front page paintings", then put their addresses in urls.json and build again.');
