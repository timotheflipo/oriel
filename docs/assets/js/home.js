/* ORIEL — accueil : la baie fixe pilotée par le registre, le diagramme « au degré près », la mémoire. */
(() => {
  'use strict';
  const K = window.OrielCore;
  if (!K) return;

  /* ------------------------------------------------------------ la baie */

  const baie = document.querySelector('[data-baie]');
  const rows = [...document.querySelectorAll('.reg-row[data-house]')];
  const layers = new Map([...document.querySelectorAll('[data-layer]')].map((l) => [l.dataset.layer, l]));
  const caps = new Map([...document.querySelectorAll('[data-cap]')].map((c) => [c.dataset.cap, c]));
  let current = rows.find((r) => r.getAttribute('aria-current') === 'true')?.dataset.house || rows[0]?.dataset.house;
  let running = null;
  let intent = null;

  const EASE = 'cubic-bezier(0.77, 0, 0.175, 1)';

  function ready(img) {
    if (!img) return Promise.resolve();
    const decode = img.decode ? img.decode().catch(() => {}) : Promise.resolve();
    const timeout = new Promise((r) => setTimeout(r, 450));
    return Promise.race([decode, timeout]);
  }

  async function show(slug) {
    if (!baie || slug === current || !layers.has(slug)) return;
    const next = layers.get(slug);
    current = slug;
    rows.forEach((r) => {
      if (r.dataset.house === slug) r.setAttribute('aria-current', 'true');
      else r.removeAttribute('aria-current');
    });
    caps.forEach((c, k) => { c.hidden = k !== slug; });
    const cap = caps.get(slug);
    if (cap && !K.reduced.matches) cap.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 220, easing: 'ease' });

    K.loadDeferred(next);
    await ready(next.querySelector('img'));
    if (current !== slug) return;
    // La couche du dessous est celle qui est réellement à l'écran maintenant, pas celle d'un survol abandonné.
    const prev = [...layers.values()].find((l) => l.classList.contains('is-active')) || next;
    if (prev === next) return;

    // Fige l'animation en cours : la couche interrompue reste dessous, telle quelle.
    if (running) {
      try { running.commitStyles(); } catch (e) { /* rien */ }
      running.cancel();
      running = null;
    }
    layers.forEach((l) => {
      if (l !== next && l !== prev) { l.classList.remove('is-under', 'is-active'); l.style.clipPath = ''; l.style.opacity = ''; }
    });
    prev.classList.remove('is-active', 'is-first');
    prev.classList.add('is-under');
    prev.setAttribute('aria-hidden', 'true');
    next.classList.remove('is-under');
    next.classList.add('is-active');
    next.removeAttribute('aria-hidden');
    next.style.clipPath = '';
    next.style.opacity = '';

    const annots = next.querySelector('.annots');
    if (K.reduced.matches) {
      running = next.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease' });
    } else {
      running = next.animate(
        [{ clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0% 0)' }],
        { duration: 640, easing: EASE },
      );
      if (annots) annots.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, delay: 420, easing: 'ease-out', fill: 'backwards' });
    }
    const mine = running;
    mine.finished.then(() => {
      if (running !== mine) return;
      running = null;
      layers.forEach((l) => {
        if (l !== next) { l.classList.remove('is-under'); l.style.clipPath = ''; l.style.opacity = ''; }
      });
    }).catch(() => {});
  }

  const fine = window.matchMedia('(hover: hover) and (pointer: fine)');
  rows.forEach((row) => {
    const slug = row.dataset.house;
    row.addEventListener('pointerenter', () => {
      if (!fine.matches) return;
      K.loadDeferred(layers.get(slug) || document.createElement('div'));
      clearTimeout(intent);
      intent = setTimeout(() => show(slug), 90);
    });
    row.addEventListener('pointerleave', () => clearTimeout(intent));
    row.addEventListener('focus', () => show(slug));
  });

  // Les autres photos se chargent quand la page est calme.
  const later = () => layers.forEach((l) => K.loadDeferred(l));
  window.addEventListener('load', () => setTimeout(later, 900), { once: true });

  /* ------------------------------------------------------------ mémoire : le registre se souvient */

  const memEl = document.querySelector('[data-memory]');
  // « du 4 au 8 décembre », « du 28 décembre au 3 janvier » : mois en toutes lettres, pas de point doublé.
  function spanText(a, b) {
    const x = K.fromIso(a);
    const y = K.fromIso(b);
    const day = (o) => (o.d === 1 ? '1er' : String(o.d));
    if (x.m === y.m) return `du ${day(x)} au ${day(y)}${K.NBSP}${K.MONTHS[y.m - 1]}`;
    return `du ${day(x)}${K.NBSP}${K.MONTHS[x.m - 1]} au ${day(y)}${K.NBSP}${K.MONTHS[y.m - 1]}`;
  }
  const sejour = K.mem.get('sejour');
  const vu = K.mem.get('vu');
  if (memEl) {
    const fresh = (x) => x && x.ts && Date.now() - x.ts < 60 * 86400000;
    if (fresh(sejour) && sejour.house && K.house(sejour.house)) {
      const h = K.house(sejour.house);
      const dates = sejour.from && sejour.to ? `, ${spanText(sejour.from, sejour.to)}` : '';
      const q = `?maison=${h.slug}${sejour.from && sejour.to ? `&du=${sejour.from}&au=${sejour.to}` : ''}`;
      memEl.innerHTML = `Vous regardiez ${h.name}${dates}. <a href="/oriel/reserver/${q}">Reprendre la réservation</a>`;
      memEl.hidden = false;
      show(h.slug);
    } else if (fresh(vu) && K.house(vu.house)) {
      const h = K.house(vu.house);
      const d = new Date(vu.ts);
      memEl.innerHTML = `Dernière maison consultée${K.NBSP}: ${h.name}, le ${d.getDate() === 1 ? '1er' : d.getDate()}${K.NBSP}${K.MONTHS[d.getMonth()]}. <a href="/oriel/maisons/${h.slug}/">Y revenir</a>`;
      memEl.hidden = false;
      show(h.slug);
    }
  }

  /* ------------------------------------------------------------ au degré près */

  const picks = [...document.querySelectorAll('[data-pick]')];
  const panels = new Map([...document.querySelectorAll('[data-panel]')].map((p) => [p.dataset.panel, p]));
  function pick(slug, focus) {
    picks.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.pick === slug)));
    panels.forEach((p, k) => { p.hidden = k !== slug; });
    const panel = panels.get(slug);
    if (panel) {
      const fig = panel.querySelector('[data-sunfig]');
      if (fig) K.refreshSunfig(fig);
      if (!K.reduced.matches) panel.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease' });
    }
    if (focus) picks.find((b) => b.dataset.pick === slug)?.focus();
  }
  picks.forEach((b, i) => {
    b.addEventListener('click', () => pick(b.dataset.pick));
    b.addEventListener('keydown', (e) => {
      const dir = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
      if (!dir) return;
      e.preventDefault();
      const n = picks[(i + dir + picks.length) % picks.length];
      pick(n.dataset.pick, true);
    });
  });

  // En ce moment : la maison où le soleil est dans la baie, s'il y en a une.
  const now = K.data.houses.map((h) => ({ h, s: K.sun(Date.now(), h.lat, h.lon) }))
    .filter(({ h, s }) => K.inBay(h, s))
    .sort((a, b) => b.s.alt - a.s.alt)[0];
  const list = document.querySelector('.dial-picks');
  if (list) {
    const p = document.createElement('p');
    p.className = 'dial-now';
    if (now) {
      p.innerHTML = `En ce moment, le soleil est dans la baie de <strong>${now.h.name}</strong>, à ${K.hm(now.h.tz, Date.now())} heure locale.`;
      pick(now.h.slug);
    } else {
      p.textContent = 'En ce moment, le soleil n’est dans la baie d’aucune maison.';
    }
    list.after(p);
  }
})();
