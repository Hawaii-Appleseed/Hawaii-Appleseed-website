// The painting's planes drift apart a little as the cursor moves or the page scrolls. Nothing moves on its own.
(() => {
  const hero = document.querySelector('.hero'), oil = hero.querySelector('.oil'), head = document.querySelector('header'), words = hero.querySelector('p'), buttons = [...hero.querySelectorAll('.sqs-block-button-element')], wide = matchMedia('(min-width: 768px)');
  // The horizon sits in the gap between the paragraph and the buttons, wherever the words end; where there is no gap (tablets), just below the buttons.
  // The painting starts under the menu bar at its resting height. On phones the bar gets shorter while someone scrolls, which must not move the page; an announcement bar above it can come and go, and a turned phone gives the bar another height, which it takes a moment to reach.
  let rest = 0, across = 0, turning = 0;
  const size = fresh => {
    const bar = document.querySelector('.sqs-announcement-bar')?.offsetHeight || 0, now = Math.round(head.getBoundingClientRect().height) - bar, t = performance.now();
    if (across !== innerWidth) { if (across) turning = t + 1200; across = innerWidth; rest = 0; }
    rest = t < turning || (fresh === true && !head.classList.contains('shrink')) ? now : Math.max(rest, now);
    const hh = rest + bar, top = hero.getBoundingClientRect().top + hh; hero.style.setProperty('--hh', hh + 'px'); if (!wide.matches) return hero.style.removeProperty('--hz');
    const end = words.getBoundingClientRect().bottom - top, at = buttons[0].getBoundingClientRect().top - top, low = Math.max(...buttons.map(b => b.getBoundingClientRect().bottom)) - top; hero.style.setProperty('--hz', Math.round(at - end > 32 ? end + (at - end) * .42 : low + 26) + 'px');
  };
  size(true); addEventListener('resize', size); addEventListener('load', () => size(true)); document.fonts?.ready.then(() => size(true)); new ResizeObserver(size).observe(head);
  const still = matchMedia('(prefers-reduced-motion: reduce)'), mouse = matchMedia('(hover: hover) and (pointer: fine)');
  // how far each plane goes: sideways and up or down with the cursor (px), and how much of the scroll it holds back
  const planes = [['sky', 1.5, 1, .15], ['plain', 4, 1.5, .10], ['hill', 8, 3.5, .05], ['ridge', 11, 5, .03], ['shrub', 16, 7, 0]].map(([n, x, y, s]) => ({ el: oil.querySelector('.' + n), x, y, s }));
  let tx = 0, ty = 0, x = 0, y = 0, raf = 0, last = 0, seen = true;
  const draw = () => { const s = Math.max(0, Math.min(scrollY, hero.offsetHeight)); for (const p of planes) p.el.style.transform = `translate3d(${(-x * p.x).toFixed(2)}px,${(-y * p.y + s * p.s).toFixed(2)}px,0)`; };
  const step = now => { raf = 0; const k = 1 - Math.exp(-Math.min(60, now - (last || now - 16)) / 220); last = now; x += (tx - x) * k; y += (ty - y) * k; draw(); if (seen && Math.abs(tx - x) + Math.abs(ty - y) > .004) go(); else last = 0; };
  const go = () => { if (!raf && !still.matches) raf = requestAnimationFrame(step); };
  addEventListener('pointermove', e => { if (!mouse.matches || !seen) return; tx = e.clientX / innerWidth * 2 - 1; ty = e.clientY / innerHeight * 2 - 1; go(); }, { passive: true });
  document.documentElement.addEventListener('pointerleave', () => { tx = ty = 0; go(); }); addEventListener('scroll', () => seen && go(), { passive: true });
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) go(); }).observe(hero);
  const set = () => { oil.classList.toggle('moves', !still.matches); if (still.matches) for (const p of planes) p.el.style.transform = ''; else go(); }; still.addEventListener('change', set); set();
})();
