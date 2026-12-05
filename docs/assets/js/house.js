/* ORIEL — pages maisons : mémoire de la visite et prochaines arrivées libres, recalculées pour aujourd'hui. */
(() => {
  'use strict';
  const K = window.OrielCore;
  if (!K) return;

  const page = document.querySelector('[data-house-page]');
  if (page) K.mem.set('vu', { house: page.dataset.housePage, ts: Date.now() });

  const ARROW = '<svg class="icon" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>';

  document.querySelectorAll('[data-free]').forEach((ul) => {
    const h = K.house(ul.dataset.free);
    if (!h) return;
    const wins = K.freeWindows(h, 3, 7);
    if (!wins.length) return;
    ul.innerHTML = wins.map(([a, b]) => `<li><a class="free-row" href="/oriel/reserver/?maison=${h.slug}&amp;du=${a}&amp;au=${b}">`
      + `<span class="tnum">${K.rangeText(a, b)}</span><span>7 nuits</span>${ARROW}</a></li>`).join('');
  });

  document.querySelectorAll('[data-next]').forEach((td) => {
    const h = K.house(td.dataset.next);
    if (!h) return;
    const w = K.freeWindows(h, 1, 7)[0];
    if (w) td.textContent = K.rangeText(w[0], w[1]);
  });
})();
