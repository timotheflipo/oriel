/* ORIEL — réservation simulée : maison, dates, voyageurs, options, récapitulatif.
   Rien n'est envoyé : l'état vit dans la page et dans le localStorage du visiteur. */
(() => {
  'use strict';
  const K = window.OrielCore;
  const root = document.querySelector('[data-book]');
  if (!K || !root) return;

  const { NBSP, NNBSP } = K;
  const MAX_NIGHTS = 28;
  const DEPOSIT = 0.3;
  const MONTHS = K.MONTHS;
  const DAY_HEAD = ['lun.', 'mar.', 'mer.', 'jeu.', 'ven.', 'sam.', 'dim.'];
  const DAY_NAMES = ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'];
  const ICON = (d) => `<svg class="icon" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square" aria-hidden="true">${d}</svg>`;
  const I_LEFT = ICON('<path d="M10 3L5 8l5 5"/>');
  const I_RIGHT = ICON('<path d="M6 3l5 5-5 5"/>');
  const I_DL = ICON('<path d="M8 2v8M4.5 6.5L8 10l3.5-3.5M3 13h10"/>');
  const I_ARROW = ICON('<path d="M3 8h10M9 4l4 4-4 4"/>');

  const $ = (s, el = root) => el.querySelector(s);
  const $$ = (s, el = root) => [...el.querySelectorAll(s)];

  const state = { house: null, from: null, to: null, adults: 2, children: 0, babies: 0, options: new Set() };
  let view = null; // { y, m } premier mois affiché
  let focusIso = null;
  let hoverIso = null;

  /* ------------------------------------------------------------ outils dates */

  const H = () => (state.house ? K.house(state.house) : null);
  const today = () => (H() ? K.todayIn(H().tz) : K.todayIn('Europe/Paris'));
  const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
  const next = (s, n = 1) => { const o = K.fromIso(s); return K.iso(K.addDays(o.y, o.m, o.d, n)); };
  const nights = () => (state.from && state.to ? K.daysBetween(K.fromIso(state.from), K.fromIso(state.to)) : 0);
  const longDate = (s) => { const o = K.fromIso(s); return `${DAY_NAMES[K.dow(o)]} ${o.d === 1 ? '1er' : o.d}${NBSP}${MONTHS[o.m - 1]} ${o.y}`; };
  const peakNight = (h, s) => h.peak.includes(+s.slice(5, 7));
  const plural = (n, one, many) => `${n}${NBSP}${n > 1 ? many : one}`;

  function rangeFree(h, from, to) {
    const set = K.bookedSet(h.slug);
    for (let d = from; d < to; d = next(d)) if (set.has(d)) return false;
    return true;
  }

  /* ------------------------------------------------------------ persistance */

  function save() {
    K.mem.set('sejour', {
      house: state.house, from: state.from, to: state.to, adults: state.adults,
      children: state.children, babies: state.babies, options: [...state.options], ts: Date.now(),
    });
  }

  function restore() {
    const q = new URLSearchParams(location.search);
    const saved = K.mem.get('sejour') || {};
    const slug = q.get('maison') || saved.house;
    if (slug && K.house(slug)) state.house = slug;
    const fromQ = q.get('du');
    const toQ = q.get('au');
    if (fromQ || toQ) {
      state.from = fromQ || null;
      state.to = toQ || null;
    } else if (saved.house === state.house) {
      state.from = saved.from || null;
      state.to = saved.to || null;
    }
    if (saved.house === state.house || !q.get('maison')) {
      if (Number.isInteger(saved.adults)) state.adults = saved.adults;
      if (Number.isInteger(saved.children)) state.children = saved.children;
      if (Number.isInteger(saved.babies)) state.babies = saved.babies;
      (saved.options || []).forEach((o) => state.options.add(o));
    }
    validateDates();
  }

  function validateDates() {
    const h = H();
    if (!h) { state.from = null; state.to = null; return; }
    const t = K.iso(today());
    const re = /^\d{4}-\d{2}-\d{2}$/;
    if (state.from && (!re.test(state.from) || state.from <= t)) { state.from = null; state.to = null; }
    if (state.to && (!re.test(state.to) || !state.from || state.to <= state.from)) state.to = null;
    if (state.from && K.bookedSet(h.slug).has(state.from)) { state.from = null; state.to = null; }
    if (state.from && state.to) {
      const n = nights();
      if (n < h.minNights || n > MAX_NIGHTS || !rangeFree(h, state.from, state.to)) state.to = null;
    }
    const cap = h.guests;
    state.adults = Math.min(Math.max(1, state.adults), cap);
    state.children = Math.min(Math.max(0, state.children), cap - state.adults);
    state.babies = Math.min(Math.max(0, state.babies), 2);
  }

  /* ------------------------------------------------------------ étape 1 : maison */

  function initHouses() {
    $$('input[name="maison"]').forEach((input) => {
      input.checked = input.value === state.house;
      input.addEventListener('change', () => {
        if (!input.checked) return;
        state.house = input.value;
        state.from = null;
        state.to = null;
        hoverIso = null;
        validateDates();
        view = null;
        status('');
        renderAll();
        save();
      });
    });
  }

  /* ------------------------------------------------------------ étape 2 : calendrier */

  const calEl = $('[data-cal]');
  const hintEl = $('[data-cal-hint]');
  const legendEl = $('[data-cal-legend]');
  const statusEl = $('[data-cal-status]');

  function status(msg, error = false) {
    statusEl.textContent = msg;
    statusEl.classList.toggle('is-error', error);
  }

  // Les disponibilités publiées couvrent environ dix-huit mois à partir de la génération du site.
  function monthLimit() {
    const b = K.fromIso(K.data.built);
    const l = K.addDays(b.y, b.m, b.d, 540);
    return { y: l.y, m: l.m };
  }
  const mIndex = ({ y, m }) => y * 12 + (m - 1);
  const fromIndex = (i) => ({ y: Math.floor(i / 12), m: (i % 12) + 1 });

  function renderCalendar() {
    const h = H();
    if (!h) {
      calEl.hidden = true;
      legendEl.hidden = true;
      hintEl.hidden = false;
      return;
    }
    hintEl.hidden = true;
    calEl.hidden = false;
    legendEl.hidden = false;
    const t = today();
    const tIso = K.iso(t);
    if (!view) {
      const base = state.from ? K.fromIso(state.from) : K.fromIso(next(tIso));
      view = { y: base.y, m: base.m };
    }
    const minI = mIndex(t);
    const maxI = mIndex(monthLimit());
    const vI = Math.min(Math.max(mIndex(view), minI), maxI - 1);
    view = fromIndex(vI);
    const set = K.bookedSet(h.slug);
    const preview = state.from && !state.to && hoverIso && hoverIso > state.from ? hoverIso : null;
    const previewOk = preview && rangeFree(h, state.from, preview);

    const months = [view, fromIndex(vI + 1)].map(({ y, m }) => {
      const first = { y, m, d: 1 };
      const lead = (K.dow(first) + 6) % 7;
      const count = new Date(Date.UTC(y, m, 0)).getUTCDate();
      const cells = [];
      for (let i = 0; i < lead; i += 1) cells.push('<td></td>');
      for (let d = 1; d <= count; d += 1) {
        const s = K.iso({ y, m, d });
        const past = s <= tIso;
        const booked = set.has(s);
        const st = past ? 'past' : booked ? 'booked' : 'free';
        const attrs = [`data-date="${s}"`, `data-state="${st}"`];
        const words = [longDate(s)];
        if (past) words.push('date passée');
        else if (booked) words.push('nuit réservée');
        else words.push('nuit libre');
        if (!past && peakNight(h, s)) { attrs.push('data-peak'); words.push('haute saison'); }
        if (s === state.from) { attrs.push('data-sel'); words.push('arrivée'); }
        if (s === state.to) { attrs.push('data-sel'); words.push('départ'); }
        const end = state.to || (previewOk ? preview : null);
        if (state.from && end && s > state.from && s < end) attrs.push('data-in');
        if (s === K.iso(K.addDays(t.y, t.m, t.d, 0))) attrs.push('data-today');
        if (past) attrs.push('aria-disabled="true"');
        const sel = s === state.from || s === state.to;
        cells.push(`<td><button type="button" class="day" ${attrs.join(' ')} aria-pressed="${sel}" aria-label="${words.join(', ')}" tabindex="-1">${d}</button></td>`);
      }
      while (cells.length % 7) cells.push('<td></td>');
      const rowsHtml = [];
      for (let i = 0; i < cells.length; i += 7) rowsHtml.push(`<tr>${cells.slice(i, i + 7).join('')}</tr>`);
      return `<div class="cal-month"><h3>${MONTHS[m - 1]} ${y}</h3>
        <table role="grid" aria-label="${MONTHS[m - 1]} ${y}"><thead><tr>${DAY_HEAD.map((x) => `<th scope="col">${x}</th>`).join('')}</tr></thead>
        <tbody>${rowsHtml.join('')}</tbody></table></div>`;
    });

    calEl.innerHTML = `<div class="cal-bar">
        <p class="label">${state.from && !state.to ? 'Choisissez le départ' : 'Choisissez l’arrivée'}</p>
        <div class="cal-nav">
          <button type="button" data-prev aria-label="Mois précédent" ${vI <= minI ? 'disabled' : ''}>${I_LEFT}</button>
          <button type="button" data-next aria-label="Mois suivant" ${vI >= maxI - 1 ? 'disabled' : ''}>${I_RIGHT}</button>
        </div>
      </div>
      <div class="cal-months">${months.join('')}</div>`;

    // Focus itinérant : une seule date dans l'ordre de tabulation.
    const days = $$('.day', calEl).filter((b) => b.offsetParent !== null || window.innerWidth > 720);
    const target = days.find((b) => b.dataset.date === focusIso)
      || days.find((b) => b.dataset.date === state.from)
      || days.find((b) => b.dataset.state === 'free')
      || days[0];
    if (target) target.tabIndex = 0;

    $('[data-prev]', calEl).addEventListener('click', () => { view = fromIndex(vI - 1); renderCalendar(); });
    $('[data-next]', calEl).addEventListener('click', () => { view = fromIndex(vI + 1); renderCalendar(); });
  }

  function choose(s) {
    const h = H();
    if (!h) return;
    const t = K.iso(today());
    if (s <= t) return;
    const booked = K.bookedSet(h.slug).has(s);
    if (!state.from || state.to || s <= state.from) {
      if (booked) { status(`La nuit du ${longDate(s)} est déjà réservée. Choisissez une autre arrivée.`, true); return; }
      state.from = s;
      state.to = null;
      status(`Arrivée le ${longDate(s)}. Choisissez maintenant le départ : ${plural(h.minNights, 'nuit', 'nuits')} au moins.`);
    } else {
      const n = K.daysBetween(K.fromIso(state.from), K.fromIso(s));
      if (!rangeFree(h, state.from, s)) { status('Une nuit de cette période est déjà réservée. Choisissez un départ plus proche, ou une autre arrivée.', true); return; }
      if (n < h.minNights) { status(`${h.name} se réserve pour ${plural(h.minNights, 'nuit', 'nuits')} au moins. Choisissez un départ à partir du ${longDate(next(state.from, h.minNights))}.`, true); return; }
      if (n > MAX_NIGHTS) { status(`Le séjour en ligne est limité à ${MAX_NIGHTS} nuits. Au-delà, la conciergerie vous répond directement.`, true); return; }
      state.to = s;
      status(`${plural(n, 'nuit', 'nuits')}, du ${longDate(state.from)} au ${longDate(s)}.`);
    }
    focusIso = s;
    hoverIso = null;
    renderCalendar();
    calEl.querySelector(`[data-date="${s}"]`)?.focus();
    renderSummary();
    save();
  }

  calEl.addEventListener('click', (e) => {
    const b = e.target.closest('.day');
    if (b) choose(b.dataset.date);
  });
  calEl.addEventListener('pointerover', (e) => {
    const b = e.target.closest('.day');
    if (!b || !state.from || state.to || e.pointerType !== 'mouse') return;
    if (hoverIso === b.dataset.date) return;
    hoverIso = b.dataset.date;
    const h = H();
    const end = hoverIso;
    const ok = end > state.from && rangeFree(h, state.from, end);
    $$('.day', calEl).forEach((d) => {
      const s = d.dataset.date;
      d.toggleAttribute('data-in', ok && s > state.from && s < end);
    });
  });
  calEl.addEventListener('pointerleave', () => {
    if (!hoverIso) return;
    hoverIso = null;
    if (!state.to) $$('.day[data-in]', calEl).forEach((d) => d.removeAttribute('data-in'));
  });
  calEl.addEventListener('keydown', (e) => {
    const b = e.target.closest('.day');
    if (!b) return;
    const step = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 }[e.key];
    let target = null;
    if (step) target = next(b.dataset.date, step);
    if (e.key === 'PageDown') target = next(b.dataset.date, 30);
    if (e.key === 'PageUp') target = next(b.dataset.date, -30);
    if (!target) return;
    e.preventDefault();
    const tIso = K.iso(today());
    if (target <= tIso) target = next(tIso);
    focusIso = target;
    let el = calEl.querySelector(`[data-date="${target}"]`);
    const visible = el && (el.offsetParent !== null);
    if (!el || !visible) {
      const o = K.fromIso(target);
      const narrow = window.matchMedia('(max-width: 720px)').matches;
      const vI = mIndex(view);
      const tI = mIndex(o);
      if (tI < vI) view = { y: o.y, m: o.m };
      else view = narrow ? { y: o.y, m: o.m } : fromIndex(tI - 1);
      renderCalendar();
      el = calEl.querySelector(`[data-date="${target}"]`);
    }
    $$('.day', calEl).forEach((d) => { d.tabIndex = -1; });
    if (el) { el.tabIndex = 0; el.focus(); }
  });

  /* ------------------------------------------------------------ étape 3 : voyageurs */

  const guestStatus = $('[data-guest-status]');
  function renderGuests() {
    const h = H();
    const cap = h ? h.guests : 8;
    const vals = { adults: state.adults, children: state.children, babies: state.babies };
    const mins = { adults: 1, children: 0, babies: 0 };
    const maxs = { adults: cap - state.children, children: cap - state.adults, babies: 2 };
    $$('[data-stepper]').forEach((el) => {
      const k = el.dataset.stepper;
      $('[data-val]', el).textContent = vals[k];
      $('[data-dec]', el).disabled = vals[k] <= mins[k];
      $('[data-inc]', el).disabled = vals[k] >= maxs[k];
    });
    const full = state.adults + state.children >= cap;
    guestStatus.textContent = h && full ? `${h.name} accueille ${cap} voyageurs au plus, bébés non compris.` : '';
  }
  $$('[data-stepper]').forEach((el) => {
    const k = el.dataset.stepper;
    $('[data-dec]', el).addEventListener('click', () => { state[k] -= 1; validateDates(); renderGuests(); renderSummary(); save(); });
    $('[data-inc]', el).addEventListener('click', () => { state[k] += 1; validateDates(); renderGuests(); renderSummary(); save(); });
  });

  /* ------------------------------------------------------------ étape 4 : options */

  $$('input[name="option"]').forEach((input) => {
    input.checked = state.options.has(input.value);
    input.addEventListener('change', () => {
      if (input.checked) state.options.add(input.value);
      else state.options.delete(input.value);
      renderSummary();
      save();
    });
  });

  /* ------------------------------------------------------------ étape 5 : récapitulatif */

  function quote() {
    const h = H();
    if (!h || !state.from || !state.to) return null;
    let low = 0;
    let high = 0;
    for (let d = state.from; d < state.to; d = next(d)) { if (peakNight(h, d)) high += 1; else low += 1; }
    const n = low + high;
    const lines = [];
    if (low) lines.push({ label: `Hébergement, ${plural(low, 'nuit', 'nuits')} à ${K.euros(h.price)}`, amount: low * h.price });
    if (high) lines.push({ label: `Hébergement en haute saison, ${plural(high, 'nuit', 'nuits')} à ${K.euros(h.peakPrice)}`, amount: high * h.peakPrice });
    const lodging = low * h.price + high * h.peakPrice;
    K.data.options.forEach((o) => {
      if (!state.options.has(o.id)) return;
      const qty = o.unit === 'nuit' ? n : 1;
      lines.push({ label: o.unit === 'nuit' ? `${o.label}, ${plural(n, 'nuit', 'nuits')} à ${K.euros(o.price)}` : o.label, amount: qty * o.price });
    });
    const tax = Math.round(lodging * K.data.tax);
    const rate = (K.data.tax * 100).toLocaleString('fr-FR', { maximumFractionDigits: 2 });
    lines.push({ label: `Taxes locales, ${rate}${NNBSP}% de l’hébergement`, amount: tax });
    const total = lines.reduce((s, l) => s + l.amount, 0);
    return { h, n, lines, total, deposit: Math.round(total * DEPOSIT) };
  }

  function guestsText() {
    const bits = [plural(state.adults, 'adulte', 'adultes')];
    if (state.children) bits.push(plural(state.children, 'enfant', 'enfants'));
    if (state.babies) bits.push(plural(state.babies, 'bébé', 'bébés'));
    return bits.join(', ');
  }

  function heroImg(h, sizes) {
    return `<img src="/oriel/img/${h.hero}-640.webp" srcset="/oriel/img/${h.hero}-640.webp 640w, /oriel/img/${h.hero}-1280.webp 1280w" sizes="${sizes}" alt="" style="background-color:${h.color};object-position:${h.focus}">`;
  }

  const recapEl = $('[data-recap]');
  const confirmBtn = $('[data-confirm]');
  const confirmHint = $('[data-confirm-hint]');

  function renderSummary() {
    const h = H();
    const q = quote();
    // Récapitulatif
    if (!h) {
      recapEl.innerHTML = '<p class="step-hint">Le récapitulatif apparaît dès qu’une maison et des dates sont choisies.</p>';
    } else {
      const when = state.from && state.to
        ? `Du ${longDate(state.from)} au ${longDate(state.to)} · ${plural(nights(), 'nuit', 'nuits')}`
        : 'Dates à choisir';
      const head = `<div class="recap-head">${heroImg(h, '96px')}<div><p class="recap-name">${h.name}</p><p class="muted">${when}<br>${guestsText()}</p></div></div>`;
      if (!q) {
        recapEl.innerHTML = `${head}<p class="step-hint">Choisissez vos dates pour voir le prix détaillé.</p>`;
      } else {
        recapEl.innerHTML = `${head}<table class="recap"><tbody>
          ${q.lines.map((l) => `<tr><td>${l.label}</td><td>${K.euros(l.amount)}</td></tr>`).join('')}
          <tr class="total"><td>Total</td><td>${K.euros(q.total)}</td></tr>
          <tr class="deposit"><td>Acompte à la confirmation, 30${NNBSP}%</td><td>${K.euros(q.deposit)}</td></tr>
          <tr class="deposit"><td>Solde, trente jours avant l’arrivée</td><td>${K.euros(q.total - q.deposit)}</td></tr>
        </tbody></table>`;
      }
    }
    confirmBtn.disabled = !q;
    confirmHint.hidden = !!q;
    confirmHint.textContent = !h ? 'Choisissez une maison et des dates pour continuer.' : 'Choisissez vos dates pour continuer.';

    // Résumé latéral
    const asideImg = $('[data-aside-img]');
    asideImg.innerHTML = h ? heroImg(h, '(min-width: 1024px) 30vw, 1px') : '';
    $('[data-aside-name]').textContent = h ? h.name : 'Aucune maison choisie';
    $('[data-aside-dates]').textContent = state.from && state.to
      ? K.rangeText(state.from, state.to) : (state.from ? `Arrivée ${K.dateShort(state.from)}` : '—');
    $('[data-aside-guests]').textContent = h ? guestsText() : '—';
    $('[data-aside-total]').textContent = q ? K.euros(q.total) : '—';
  }

  /* ------------------------------------------------------------ confirmation simulée */

  const doneEl = $('[data-done]');
  function ics(q) {
    const d = (s) => s.replace(/-/g, '');
    const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');
    const lines = [
      'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//ORIEL//Reservation simulee//FR', 'CALSCALE:GREGORIAN',
      'BEGIN:VEVENT',
      `UID:${q.ref}@oriel.example`,
      `DTSTAMP:${stamp}`,
      `DTSTART;VALUE=DATE:${d(state.from)}`,
      `DTEND;VALUE=DATE:${d(state.to)}`,
      `SUMMARY:Séjour à ${q.h.name} — ORIEL (simulation)`,
      `LOCATION:${q.h.place}\\, ${q.h.country}`,
      `DESCRIPTION:Référence ${q.ref}. Réservation fictive : ORIEL est une marque imaginée pour une démonstration.`,
      'END:VEVENT', 'END:VCALENDAR',
    ];
    return new Blob([lines.join('\r\n')], { type: 'text/calendar;charset=utf-8' });
  }

  confirmBtn.addEventListener('click', () => {
    const q = quote();
    if (!q) return;
    q.ref = `ORL-${q.h.slug.toUpperCase().slice(0, 4)}-${state.from.replace(/-/g, '').slice(2)}`;
    $('[data-done-body]').innerHTML = `
      <p class="confirm-ref">Référence <strong class="tnum">${q.ref}</strong></p>
      <p class="lede">${q.h.name}, du ${longDate(state.from)} au ${longDate(state.to)}. ${guestsText()}. Total ${K.euros(q.total)}.</p>
      <p>Si ORIEL existait, la conciergerie vous répondrait dans les deux heures pour confirmer le séjour et préparer votre arrivée.</p>
      <p class="sim-note">Ce site est une démonstration. Aucune réservation n’a été faite et aucune donnée n’a quitté votre navigateur.</p>
      <div class="confirm-actions">
        <button type="button" class="btn" data-ics>${I_DL}<span>Ajouter au calendrier</span></button>
        <button type="button" class="link-arrow" data-edit><span>Modifier la demande</span></button>
        <a class="link-arrow" href="/oriel/maisons/${q.h.slug}/"><span>Revenir à ${q.h.name}</span>${I_ARROW}</a>
      </div>`;
    root.classList.add('is-done');
    doneEl.hidden = false;
    window.scrollTo({ top: 0, behavior: K.reduced.matches ? 'auto' : 'smooth' });
    doneEl.focus({ preventScroll: true });
    $('[data-ics]', doneEl).addEventListener('click', () => {
      const url = URL.createObjectURL(ics(q));
      const a = document.createElement('a');
      a.href = url;
      a.download = `oriel-${q.h.slug}-${state.from}.ics`;
      document.body.append(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
    $('[data-edit]', doneEl).addEventListener('click', () => {
      root.classList.remove('is-done');
      doneEl.hidden = true;
      $('#recapitulatif').scrollIntoView({ behavior: K.reduced.matches ? 'auto' : 'smooth' });
      confirmBtn.focus({ preventScroll: true });
    });
  });

  /* ------------------------------------------------------------ démarrage */

  function renderAll() {
    renderCalendar();
    renderGuests();
    renderSummary();
  }

  restore();
  initHouses();
  $$('input[name="option"]').forEach((i) => { i.checked = state.options.has(i.value); });
  renderAll();
  if (state.from && state.to) {
    status(`${plural(nights(), 'nuit', 'nuits')}, du ${longDate(state.from)} au ${longDate(state.to)}.`);
  } else if (new URLSearchParams(location.search).get('du')) {
    status('Les dates demandées ne sont plus disponibles. Choisissez-en d’autres.', true);
  }
})();
