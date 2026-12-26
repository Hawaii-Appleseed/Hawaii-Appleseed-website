// The planes of each scene drift apart a little as the cursor moves or the page scrolls. Nothing moves on its own.
// data-d="sideways px, up and down px, rise px" at a 1440 px window; smaller windows move less.
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)'), mouse = matchMedia('(hover: hover) and (pointer: fine)');
  const arts = [...document.querySelectorAll('.art,.ground,.b-evening')].map(a => ({ a, on: false, p: [...a.querySelectorAll('[data-d]')].map(e => { const [x, y, up = 0] = e.dataset.d.split(',').map(Number); return { e, x, y, up }; }) }));
  let tx = 0, x = 0, raf = 0, last = 0; const any = () => arts.some(s => s.on), lim = (v, a, b) => Math.max(a, Math.min(b, v));
  const draw = () => { const vh = innerHeight, k = lim(innerWidth / 1440, .4, 1.5); for (const s of arts) if (s.on) { const r = s.a.getBoundingClientRect(), q = lim((r.top + r.height / 2 - vh / 2) / ((vh + r.height) / 2), -1, 1), low = lim((r.bottom - vh) / r.height, 0, 1); for (const p of s.p) p.e.style.transform = `translate3d(${(-x * p.x * k).toFixed(2)}px,${((low * p.up - q * p.y) * k).toFixed(2)}px,0)`; } };
  const step = now => { raf = 0; const e = 1 - Math.exp(-Math.min(60, now - (last || now - 16)) / 220); last = now; x += (tx - x) * e; draw(); if (any() && Math.abs(tx - x) > .004) go(); else last = 0; };
  const go = () => { if (!raf && any() && !still.matches) raf = requestAnimationFrame(step); };
  addEventListener('pointermove', e => { if (mouse.matches && any()) { tx = e.clientX / innerWidth * 2 - 1; go(); } }, { passive: true });
  document.documentElement.addEventListener('pointerleave', () => { tx = 0; go(); }); addEventListener('scroll', go, { passive: true }); addEventListener('resize', go);
  const see = new IntersectionObserver(es => { for (const e of es) { const s = arts.find(s => s.a === e.target); s.on = e.isIntersecting; s.a.classList.toggle('moves', s.on && !still.matches); } go(); }, { rootMargin: '120px 0px' }); for (const s of arts) see.observe(s.a);
  still.addEventListener('change', () => { for (const s of arts) { s.a.classList.toggle('moves', s.on && !still.matches); if (still.matches) for (const p of s.p) p.e.style.transform = ''; } go(); });
})();
