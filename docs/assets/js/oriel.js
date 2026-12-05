/* ORIEL — noyau partagé : soleil, fuseaux, horloges, météo, diagrammes, en-tête.
   Le calcul solaire reprend src/solar.py (algorithme NOAA) à l'identique. */
(() => {
  'use strict';

  const O = window.ORIEL || { houses: [], booked: {}, options: [] };
  const NBSP = ' ';
  const NNBSP = ' ';
  const RISE = -0.833;
  const FIELD = O.field || 45;
  const STEP = 2;
  const MIN = 60000;
  const DAY = 86400000;
  const rad = (d) => (d * Math.PI) / 180;
  const deg = (r) => (r * 180) / Math.PI;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');

  const MONTHS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
  const MONTHS_SHORT = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];
  const DAYS = ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'];
  const DAYS_SHORT = ['dim.', 'lun.', 'mar.', 'mer.', 'jeu.', 'ven.', 'sam.'];

  const house = (slug) => O.houses.find((h) => h.slug === slug);

  /* ---------------------------------------------------------------- soleil */

  function sun(ms, lat, lon) {
    const jd = ms / DAY + 2440587.5;
    const t = (jd - 2451545) / 36525;
    const l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360;
    const m = 357.52911 + t * (35999.05029 - 0.0001537 * t);
    const e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t);
    const mr = rad(m);
    const c = Math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t))
      + Math.sin(2 * mr) * (0.019993 - 0.000101 * t)
      + Math.sin(3 * mr) * 0.000289;
    const omega = rad(125.04 - 1934.136 * t);
    const lam = rad(l0 + c - 0.00569 - 0.00478 * Math.sin(omega));
    const eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60;
    const eps = rad(eps0 + 0.00256 * Math.cos(omega));
    const decl = Math.asin(Math.sin(eps) * Math.sin(lam));
    const y = Math.tan(eps / 2) ** 2;
    const l0r = rad(l0);
    const eot = 4 * deg(
      y * Math.sin(2 * l0r) - 2 * e * Math.sin(mr)
      + 4 * e * y * Math.sin(mr) * Math.cos(2 * l0r)
      - 0.5 * y * y * Math.sin(4 * l0r) - 1.25 * e * e * Math.sin(2 * mr));
    const d = new Date(ms);
    const minutes = d.getUTCHours() * 60 + d.getUTCMinutes() + d.getUTCSeconds() / 60;
    const tst = (((minutes + eot + 4 * lon) % 1440) + 1440) % 1440;
    const ha = rad(tst / 4 - 180);
    const latr = rad(lat);
    let cosz = Math.sin(latr) * Math.sin(decl) + Math.cos(latr) * Math.cos(decl) * Math.cos(ha);
    cosz = Math.max(-1, Math.min(1, cosz));
    const alt = 90 - deg(Math.acos(cosz));
    const az = (deg(Math.atan2(Math.sin(ha), Math.cos(ha) * Math.sin(latr) - Math.tan(decl) * Math.cos(latr))) + 180) % 360;
    return { alt, az };
  }

  const diff = (az, axis) => ((az - axis + 540) % 360) - 180;
  const inBay = (h, s) => s.alt > (h.horizon || 0) && Math.abs(diff(s.az, h.orientation)) <= FIELD;

  /* ---------------------------------------------------------------- fuseaux */

  const fmtCache = {};
  function parts(tz, ms) {
    const f = fmtCache[tz] || (fmtCache[tz] = new Intl.DateTimeFormat('en-US', {
      timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric',
      hour: 'numeric', minute: 'numeric', second: 'numeric', weekday: 'short',
    }));
    const o = {};
    for (const p of f.formatToParts(new Date(ms))) o[p.type] = p.value;
    return { y: +o.year, m: +o.month, d: +o.day, h: (+o.hour) % 24, mi: +o.minute, s: +o.second };
  }
  function offsetMin(tz, ms) {
    const p = parts(tz, ms);
    return (Date.UTC(p.y, p.m - 1, p.d, p.h, p.mi, p.s) - Math.floor(ms / 1000) * 1000) / MIN;
  }
  function localMidnight(tz, y, m, d) {
    const g = Date.UTC(y, m - 1, d);
    const first = g - offsetMin(tz, g) * MIN;
    return g - offsetMin(tz, first) * MIN;
  }
  function addDays(y, m, d, n) {
    const t = new Date(Date.UTC(y, m - 1, d + n));
    return { y: t.getUTCFullYear(), m: t.getUTCMonth() + 1, d: t.getUTCDate() };
  }
  const todayIn = (tz) => { const p = parts(tz, Date.now()); return { y: p.y, m: p.m, d: p.d }; };

  /* ---------------------------------------------------------------- journée */

  function day(h, y, m, d) {
    const start = localMidnight(h.tz, y, m, d);
    const n = addDays(y, m, d, 1);
    const end = localMidnight(h.tz, n.y, n.m, n.d);
    const out = { rise: null, set: null, axis: null, windows: [], daylight: 0 };
    let prev = null;
    let opened = null;
    for (let t = start; t <= end; t += STEP * MIN) {
      const s = sun(t, h.lat, h.lon);
      const inside = inBay(h, s);
      if (prev) {
        if (s.alt > RISE) out.daylight += STEP;
        if (prev.s.alt <= RISE && s.alt > RISE && out.rise === null) {
          out.rise = prev.t + (t - prev.t) * ((RISE - prev.s.alt) / (s.alt - prev.s.alt));
        }
        if (prev.s.alt > RISE && s.alt <= RISE) {
          out.set = prev.t + (t - prev.t) * ((prev.s.alt - RISE) / (prev.s.alt - s.alt));
        }
        if (inside && !prev.inside) opened = t;
        if (!inside && prev.inside && opened !== null) { out.windows.push([opened, prev.t]); opened = null; }
        const d0 = diff(prev.s.az, h.orientation);
        const d1 = diff(s.az, h.orientation);
        if (d0 < 0 && d1 >= 0 && Math.abs(d0) < 90 && Math.min(prev.s.alt, s.alt) > (h.horizon || 0) && out.axis === null) {
          out.axis = prev.t + (t - prev.t) * (d0 / (d0 - d1));
        }
      } else if (inside) {
        opened = t;
      }
      prev = { t, s, inside };
    }
    if (opened !== null) out.windows.push([opened, end]);
    out.windows = out.windows.filter(([a, b]) => b - a >= 4 * MIN);
    return out;
  }

  /* ---------------------------------------------------------------- formats */

  const pad = (n) => String(n).padStart(2, '0');
  function hm(tz, ms) {
    if (ms === null || ms === undefined) return '—';
    const p = parts(tz, ms);
    return `${p.h}${NBSP}h${NBSP}${pad(p.mi)}`;
  }
  const num = (n) => Math.round(n).toLocaleString('fr-FR').replace(/[\s  ]/g, NNBSP);
  const euros = (n) => `${num(n)}${NBSP}€`;
  const iso = ({ y, m, d }) => `${y}-${pad(m)}-${pad(d)}`;
  const fromIso = (s) => ({ y: +s.slice(0, 4), m: +s.slice(5, 7), d: +s.slice(8, 10) });
  const dow = ({ y, m, d }) => new Date(Date.UTC(y, m - 1, d)).getUTCDay();
  const dateShort = (s) => { const o = fromIso(s); return `${o.d}${NBSP}${MONTHS_SHORT[o.m - 1]}`; };
  const dateLong = (s) => { const o = fromIso(s); return `${o.d === 1 ? '1er' : o.d}${NBSP}${MONTHS[o.m - 1]} ${o.y}`; };
  const dateDay = (s) => { const o = fromIso(s); return `${DAYS_SHORT[dow(o)]} ${o.d}${NBSP}${MONTHS_SHORT[o.m - 1]}`; };
  const daysBetween = (a, b) => Math.round((Date.UTC(b.y, b.m - 1, b.d) - Date.UTC(a.y, a.m - 1, a.d)) / DAY);
  const windowsText = (h, ev) => ev.windows.length
    ? ev.windows.map(([a, b]) => `${hm(h.tz, a)} – ${hm(h.tz, b)}`).join(', puis ')
    : '—';

  function sunState(h, ms = Date.now()) {
    const s = sun(ms, h.lat, h.lon);
    if (inBay(h, s)) return 'baie';
    if (s.alt > RISE) return 'jour';
    if (s.alt > -6) return 'crepuscule';
    return 'nuit';
  }
  const STATE_WORDS = { baie: 'Soleil dans la baie', jour: 'Jour', crepuscule: 'Crépuscule', nuit: 'Nuit' };
  const STATE_SVG = {
    baie: '<circle cx="8" cy="8" r="4.5" fill="currentColor" stroke="none"/>',
    jour: '<circle cx="8" cy="8" r="4.25"/>',
    crepuscule: '<circle cx="8" cy="8" r="4.25"/><path d="M3.75 8a4.25 4.25 0 0 0 8.5 0z" fill="currentColor"/>',
    nuit: '<path d="M10.6 3.2a5 5 0 1 0 2.2 6.9A4 4 0 0 1 10.6 3.2z" fill="currentColor" stroke="none"/>',
  };

  /* ---------------------------------------------------------------- disponibilités */

  const bookedSets = {};
  function bookedSet(slug) {
    if (bookedSets[slug]) return bookedSets[slug];
    const set = new Set();
    for (const [a, b] of (O.booked[slug] || [])) {
      let cur = fromIso(a);
      const end = fromIso(b);
      while (daysBetween(cur, end) > 0) { set.add(iso(cur)); cur = addDays(cur.y, cur.m, cur.d, 1); }
    }
    bookedSets[slug] = set;
    return set;
  }
  function freeWindows(h, count = 3, nights = 7) {
    const set = bookedSet(h.slug);
    const t = todayIn(h.tz);
    let cur = addDays(t.y, t.m, t.d, 1);
    const out = [];
    for (let i = 0; i < 520 && out.length < count; i += 1) {
      let ok = true;
      for (let k = 0; k < nights; k += 1) {
        const dd = addDays(cur.y, cur.m, cur.d, k);
        if (set.has(iso(dd))) { ok = false; break; }
      }
      if (ok) {
        const end = addDays(cur.y, cur.m, cur.d, nights);
        out.push([iso(cur), iso(end)]);
        cur = end;
      } else {
        cur = addDays(cur.y, cur.m, cur.d, 1);
      }
    }
    return out;
  }
  function rangeText(a, b) {
    const x = fromIso(a);
    const y = fromIso(b);
    if (x.m === y.m) return `${x.d}${NNBSP}–${NNBSP}${y.d}${NBSP}${MONTHS_SHORT[y.m - 1]}`;
    return `${dateShort(a)}${NNBSP}–${NNBSP}${dateShort(b)}`;
  }

  /* ---------------------------------------------------------------- mémoire locale */

  const mem = {
    get(key) { try { return JSON.parse(localStorage.getItem(`oriel.${key}`)); } catch (e) { return null; } },
    set(key, v) { try { localStorage.setItem(`oriel.${key}`, JSON.stringify(v)); } catch (e) { /* stockage indisponible */ } },
  };

  /* ---------------------------------------------------------------- horloges et états */

  function tickClocks() {
    const now = Date.now();
    document.querySelectorAll('[data-clock]').forEach((el) => {
      const tz = el.dataset.clock;
      const p = parts(tz, now);
      el.textContent = `${p.h}${NBSP}h${NBSP}${pad(p.mi)}`;
      el.setAttribute('datetime', `${p.y}-${pad(p.m)}-${pad(p.d)}T${pad(p.h)}:${pad(p.mi)}`);
    });
    document.querySelectorAll('[data-state]').forEach((el) => {
      const h = house(el.dataset.state);
      if (!h) return;
      const st = sunState(h, now);
      if (el.dataset.now === st) return;
      el.dataset.now = st;
      el.innerHTML = `<svg class="state-icon" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">${STATE_SVG[st]}</svg><span class="state-word">${STATE_WORDS[st]}</span>`;
    });
  }
  function startClocks() {
    tickClocks();
    const wait = 60000 - (Date.now() % 60000) + 50;
    setTimeout(() => { tickClocks(); setInterval(tickClocks, 60000); }, wait);
  }

  /* ---------------------------------------------------------------- météo (Open-Meteo, sans clé) */

  const WMO = (c) => {
    if (c === 0) return 'ciel clair';
    if (c <= 2) return 'éclaircies';
    if (c === 3) return 'couvert';
    if (c === 45 || c === 48) return 'brouillard';
    if (c >= 51 && c <= 57) return 'bruine';
    if ((c >= 61 && c <= 67) || (c >= 80 && c <= 82)) return 'pluie';
    if ((c >= 71 && c <= 77) || c === 85 || c === 86) return 'neige';
    if (c >= 95) return 'orage';
    return '';
  };
  async function weather() {
    const els = [...document.querySelectorAll('[data-weather]')];
    if (!els.length) return;
    const slugs = [...new Set(els.map((e) => e.dataset.weather))];
    const key = `oriel.meteo.${slugs.join(',')}`;
    let res = null;
    try {
      const cached = JSON.parse(sessionStorage.getItem(key));
      if (cached && Date.now() - cached.t < 30 * MIN) res = cached.v;
    } catch (e) { /* rien */ }
    if (!res) {
      const hs = slugs.map(house);
      const url = 'https://api.open-meteo.com/v1/forecast?current=temperature_2m,weather_code&timezone=auto'
        + `&latitude=${hs.map((h) => h.lat).join(',')}&longitude=${hs.map((h) => h.lon).join(',')}`;
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 5000);
      try {
        const r = await fetch(url, { signal: ctrl.signal });
        if (!r.ok) throw new Error(r.status);
        let j = await r.json();
        if (!Array.isArray(j)) j = [j];
        res = {};
        slugs.forEach((s, i) => {
          const c = j[i] && j[i].current;
          if (c) res[s] = { temp: c.temperature_2m, code: c.weather_code };
        });
        try { sessionStorage.setItem(key, JSON.stringify({ t: Date.now(), v: res })); } catch (e) { /* rien */ }
      } catch (e) {
        res = null;
      } finally {
        clearTimeout(timer);
      }
    }
    els.forEach((el) => {
      const w = res && res[el.dataset.weather];
      if (!w) { el.textContent = 'indisponible'; el.title = 'La météo en direct n’a pas pu être chargée.'; return; }
      const tmp = Math.round(w.temp);
      const sign = tmp < 0 ? '−' : '';
      const word = WMO(w.code);
      el.textContent = `${sign}${Math.abs(tmp)}${NBSP}°C${word ? `, ${word}` : ''}`;
    });
  }

  /* ---------------------------------------------------------------- diagramme solaire */

  const SIZE = 440;
  const C = SIZE / 2;
  const R = 176;
  const f1 = (v) => v.toFixed(1);
  const xy = (alt, az) => {
    const r = (R * (90 - alt)) / 90;
    return [C + r * Math.sin(rad(az)), C - r * Math.cos(rad(az))];
  };
  function sunpathD(h, y, m, d) {
    const start = localMidnight(h.tz, y, m, d);
    const dayRuns = [];
    const inRuns = [];
    let run = [];
    let seg = [];
    for (let i = 0; i <= 240; i += 1) {
      const s = sun(start + i * 6 * MIN, h.lat, h.lon);
      if (s.alt > 0) run.push(xy(s.alt, s.az));
      else if (run.length) { dayRuns.push(run); run = []; }
      if (inBay(h, s)) seg.push(xy(s.alt, s.az));
      else if (seg.length) { inRuns.push(seg); seg = []; }
    }
    if (run.length) dayRuns.push(run);
    if (seg.length) inRuns.push(seg);
    const toD = (runs) => runs.filter((r) => r.length > 1)
      .map((r) => `M${r.map(([x, yy]) => `${f1(x)} ${f1(yy)}`).join('L')}`).join(' ');
    return { day: toD(dayRuns), in: toD(inRuns) };
  }
  function cardWord(degv) {
    const words = ['nord', 'nord-nord-est', 'nord-est', 'est-nord-est', 'est', 'est-sud-est', 'sud-est', 'sud-sud-est', 'sud', 'sud-sud-ouest', 'sud-ouest', 'ouest-sud-ouest', 'ouest', 'ouest-nord-ouest', 'nord-ouest', 'nord-nord-ouest'];
    return words[Math.round((degv % 360) / 22.5) % 16];
  }
  function refreshSunfig(fig) {
    const h = house(fig.dataset.sunfig);
    if (!h) return;
    const t = todayIn(h.tz);
    const svg = fig.querySelector('svg');
    const dd = sunpathD(h, t.y, t.m, t.d);
    svg.querySelector('.sp-day').setAttribute('d', dd.day);
    svg.querySelector('.sp-in').setAttribute('d', dd.in);
    const now = sun(Date.now(), h.lat, h.lon);
    const g = svg.querySelector('.sp-now');
    if (now.alt > 0) {
      const [x, yy] = xy(now.alt, now.az);
      g.setAttribute('transform', `translate(${f1(x)} ${f1(yy)})`);
      g.classList.toggle('is-low', !inBay(h, now));
      g.hidden = false;
    } else {
      g.hidden = true;
    }
    const ev = day(h, t.y, t.m, t.d);
    const desc = fig.querySelector('[data-sp-desc]');
    if (desc) {
      const bits = [`Course du soleil le ${dateLong(iso(t))} à ${h.name}`];
      if (ev.rise && ev.set) bits.push(`lever à ${hm(h.tz, ev.rise)}, coucher à ${hm(h.tz, ev.set)}`);
      bits.push(ev.windows.length
        ? `dans la baie ${ev.windows.map(([a, b]) => `de ${hm(h.tz, a)} à ${hm(h.tz, b)}`).join(', puis ')}`
        : 'pas de soleil dans la baie');
      bits.push(`baie orientée à ${h.orientation}° (${cardWord(h.orientation)})`);
      if (now.alt > 0) bits.push(`le point cuivré marque la position du soleil maintenant, à ${hm(h.tz, Date.now())}`);
      desc.textContent = `${bits.join(' ; ')}.`;
    }
    const note = fig.querySelector('[data-sp-note]');
    if (note) {
      note.hidden = ev.windows.length > 0;
      note.textContent = ev.windows.length ? '' : (h.shadeNote || 'Le soleil n’entre pas dans la baie aujourd’hui.');
    }
  }

  function refreshToday(el) {
    const h = house(el.dataset.today);
    if (!h) return;
    const t = todayIn(h.tz);
    const ev = day(h, t.y, t.m, t.d);
    const set = (k, v) => { const n = el.querySelector(`[data-ev="${k}"]`); if (n) n.textContent = v; };
    set('rise', hm(h.tz, ev.rise));
    set('set', hm(h.tz, ev.set));
    set('windows', windowsText(h, ev));
    document.querySelectorAll(`[data-house-page="${h.slug}"] [data-ev="enter"]`).forEach((n) => {
      n.textContent = ev.windows.length ? hm(h.tz, ev.windows[0][0]) : '—';
    });
    document.querySelectorAll(`[data-house-page="${h.slug}"] [data-ev-none]`).forEach((n) => {
      n.hidden = ev.windows.length > 0;
    });
    document.querySelectorAll(`[data-house-page="${h.slug}"] .moment [data-ev="rise"]`).forEach((n) => {
      n.textContent = hm(h.tz, ev.rise);
    });
    const label = document.querySelector('[data-today-date]');
    if (label) label.textContent = `Calculé pour le ${dateLong(iso(t))}, aux coordonnées de la maison.`;
  }

  /* ---------------------------------------------------------------- images différées */

  function loadDeferred(root) {
    root.querySelectorAll('img[data-src]').forEach((img) => {
      img.srcset = img.dataset.srcset;
      img.src = img.dataset.src;
      img.removeAttribute('data-src');
      img.removeAttribute('data-srcset');
    });
  }

  /* ---------------------------------------------------------------- en-tête */

  function initHeader() {
    const header = document.querySelector('[data-header]');
    if (!header) return;
    const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 8);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    const btn = header.querySelector('[data-menu]');
    if (!btn) return;
    const close = () => {
      header.classList.remove('is-open');
      btn.setAttribute('aria-expanded', 'false');
    };
    btn.addEventListener('click', () => {
      const open = !header.classList.contains('is-open');
      header.classList.toggle('is-open', open);
      btn.setAttribute('aria-expanded', String(open));
      if (open) header.querySelector('.nav a')?.focus();
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && header.classList.contains('is-open')) { close(); btn.focus(); }
    });
    window.matchMedia('(min-width: 861px)').addEventListener('change', close);
  }

  /* ---------------------------------------------------------------- annotations dans le cadre */

  // La photo est recadrée selon la taille de la baie. Une annotation dont le point sort du cadre
  // se retire ; son texte passe de l'autre côté du point plutôt que de déborder.
  function fitAnnots(frame) {
    const f = frame.getBoundingClientRect();
    if (!f.width) return;
    frame.querySelectorAll('.baie-canvas').forEach((canvas) => {
      const c = canvas.getBoundingClientRect();
      canvas.querySelectorAll('.annot').forEach((el) => {
        const x = c.left + (parseFloat(el.style.getPropertyValue('--x')) / 100) * c.width;
        const y = c.top + (parseFloat(el.style.getPropertyValue('--y')) / 100) * c.height;
        const out = y < f.top + 24 || y > f.bottom - 24 || x < f.left + 16 || x > f.right - 16;
        el.classList.toggle('is-out', out);
        if (out) return;
        // (l'étiquette doit être affichée pour être mesurée)
        if (!el.dataset.side) el.dataset.side = el.classList.contains('annot-left') ? 'left' : 'right';
        // Depuis le point : demi-point (5), point (10), filet (36), puis la plaque.
        const w = el.querySelector('.annot-text').offsetWidth + 41;
        const fitsRight = x + w <= f.right - 6;
        const fitsLeft = x - w >= f.left + 6;
        // Ni à droite ni à gauche : l'annotation se retire plutôt que de déborder du cadre.
        if (!fitsRight && !fitsLeft) { el.classList.add('is-out'); return; }
        const left = el.dataset.side === 'left' ? fitsLeft : !fitsRight;
        el.classList.toggle('annot-left', left);
      });
    });
  }
  function watchAnnots() {
    const frames = document.querySelectorAll('.baie-frame');
    if (!frames.length) return;
    const run = () => frames.forEach(fitAnnots);
    if ('ResizeObserver' in window) {
      const ro = new ResizeObserver(run);
      frames.forEach((fr) => ro.observe(fr));
    } else {
      window.addEventListener('resize', run);
    }
    run();
    // Les largeurs d'étiquettes changent quand la police arrive : on recalcule à ce moment-là.
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(run);
    window.addEventListener('load', run, { once: true });
  }

  /* ---------------------------------------------------------------- export */

  window.OrielCore = {
    data: O, house, sun, inBay, day, parts, todayIn, addDays, localMidnight, hm, num, euros, iso, fromIso, dow,
    dateShort, dateLong, dateDay, daysBetween, sunState, bookedSet, freeWindows, rangeText, mem,
    refreshSunfig, refreshToday, loadDeferred, reduced, MONTHS, DAYS, NBSP, NNBSP,
  };

  function init() {
    initHeader();
    watchAnnots();
    startClocks();
    document.querySelectorAll('[data-sunfig]').forEach(refreshSunfig);
    document.querySelectorAll('[data-today]').forEach(refreshToday);
    weather();
    setInterval(() => document.querySelectorAll('[data-sunfig]').forEach(refreshSunfig), 5 * MIN);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
