#!/usr/bin/env python3
"""Génère le site ORIEL dans public/ à partir de src/data.py.

    python3 -E build.py

Aucune dépendance hors bibliothèque standard.
"""

import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import data  # noqa: E402
import diagram  # noqa: E402
import solar  # noqa: E402
from credits import CREDITS  # noqa: E402
from helpers import (  # noqa: E402
    MANIFEST, MONTHS, NBSP, NNBSP, STATE_WORDS, a, bearing, cardinal, CARDINAL_WORDS,
    coords, date_long, date_short, duration, euros, hm, icon, img, months_text,
    num, peak_price, ratio, state_icon, t, typo,
)

PUBLIC = ROOT / "public"
BUILD = date.today()
NOW = datetime.now().astimezone()
VERSION = NOW.strftime("%Y%m%d%H%M")
HOUSES = data.HOUSES
BY_SLUG = {h["slug"]: h for h in HOUSES}
EXP = {e["slug"]: e for e in data.EXPERIENCES}
ALT = data.ALT

AC_PAGE = ' aria-current="page"'
AC_TRUE = ' aria-current="true"'
ARIA_HIDDEN = ' aria-hidden="true"'
CUR_CLASS = ' class="is-current"'
TAG_NOW = '<span class="tag">ce mois-ci</span>'

NAV = [("Maisons", "/maisons/"), ("Expériences", "/experiences/"),
       ("Philosophie", "/philosophie/"), ("Journal", "/journal/")]


# ================================================================= calculs

def local_now(house):
    return NOW.astimezone(ZoneInfo(house["tz"]))


def sun_state(house, when=None):
    when = when or NOW
    from datetime import timezone
    alt, az = solar._sun(when.astimezone(timezone.utc), house["lat"], house["lon"])
    if alt > house.get("horizon", 0) and abs(solar._diff(az, house["orientation"])) <= solar.FIELD:
        return "baie"
    if alt > solar.RISE_ALT:
        return "jour"
    if alt > -6:
        return "crepuscule"
    return "nuit"


def booked_ranges(house):
    """Disponibilités simulées, déterministes : mêmes résultats à chaque génération."""
    rng = random.Random("oriel-" + house["slug"])
    d = BUILD - timedelta(days=21)
    end = BUILD + timedelta(days=560)
    out = []
    m = house["min_nights"]
    while d < end:
        peak = d.month in house["peak_months"]
        # Entre deux séjours : rien, ou assez de nuits pour un autre séjour. Jamais de nuit orpheline.
        if rng.random() < (0.55 if peak else 0.2):
            gap = 0
        else:
            gap = rng.randint(m, m + 4) if peak else rng.randint(m, m + 10)
        d += timedelta(days=gap)
        n = rng.randint(m, m + (5 if peak else 3))
        out.append((d, d + timedelta(days=n)))
        d += timedelta(days=n)
    return out


BOOKED = {h["slug"]: booked_ranges(h) for h in HOUSES}


def is_free(slug, start, nights):
    for s, e in BOOKED[slug]:
        if s < start + timedelta(days=nights) and start < e:
            return False
    return True


def free_windows(house, count=3, nights=7, frm=None):
    frm = frm or BUILD + timedelta(days=1)
    out, d = [], frm
    limit = BUILD + timedelta(days=540)
    while d < limit and len(out) < count:
        if is_free(house["slug"], d, nights):
            out.append((d, d + timedelta(days=nights)))
            d += timedelta(days=nights)
        else:
            d += timedelta(days=1)
    return out


def range_text(s, e):
    if s.month == e.month:
        return f"{s.day}{NNBSP}–{NNBSP}{e.day}{NBSP}{date_short(e).split(NBSP)[1]}"
    return f"{date_short(s)}{NNBSP}–{NNBSP}{date_short(e)}"


def month_table(house, year):
    rows = []
    for m in range(1, 13):
        d = date(year, m, 15)
        ev = solar.day(house, d)
        rows.append((m, ev))
    return rows


# ================================================================= gabarit

def header(active):
    items = "".join(
        f'<li><a href="{href}"{AC_PAGE if active == href else ""}>{t(lab)}</a></li>'
        for lab, href in NAV)
    return f"""<header class="site-header" data-header>
  <div class="wrap header-in">
    <a class="wordmark" href="/" aria-label="ORIEL, accueil">ORIEL</a>
    <nav class="nav" aria-label="Navigation principale" id="menu">
      <ul>{items}</ul>
    </nav>
    <a class="btn btn-small header-cta" href="/reserver/"{AC_PAGE if active == "/reserver/" else ""}>Réserver</a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="menu" data-menu>
      <span class="menu-label">Menu</span>{icon("menu")}
    </button>
  </div>
</header>"""


def footer():
    houses = "".join(f'<li><a href="/maisons/{h["slug"]}/">{t(h["name"])}</a> <span>{t(h["country"])}</span></li>'
                     for h in HOUSES)
    b = data.BRAND
    return f"""<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <p class="wordmark wordmark-footer">ORIEL</p>
      <p>{t(b["tagline"])}</p>
    </div>
    <div>
      <h2 class="label">Les maisons</h2>
      <ul class="footer-list">{houses}</ul>
    </div>
    <div>
      <h2 class="label">ORIEL</h2>
      <ul class="footer-list">
        <li><a href="/philosophie/">Philosophie</a></li>
        <li><a href="/experiences/">Expériences</a></li>
        <li><a href="/journal/">Journal</a></li>
        <li><a href="/reserver/">Réserver</a></li>
        <li><a href="/credits/">Crédits photographiques</a></li>
      </ul>
    </div>
    <div>
      <h2 class="label">Conciergerie</h2>
      <ul class="footer-list">
        <li><a href="mailto:{b["email"]}">{b["email"]}</a></li>
        <li class="tnum">{t(b["phone"])}</li>
        <li>{t("Tous les jours, de 8 h à 22 h, heure de Paris")}</li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-note">
    <p>{t("ORIEL est une marque fictive, imaginée pour une démonstration de design. Les lieux et les photographies sont réels ; les maisons, les prix, les relevés de bord et l'histoire de la marque sont inventés. Les heures de soleil sont calculées pour les coordonnées indiquées.")}
    <a href="/credits/">{t("Voir les crédits photographiques")}</a></p>
    <p class="tnum">© {BUILD.year} ORIEL</p>
  </div>
</footer>"""


def page(*, path, title, desc, body, active=None, scripts=(), cls="", preload=None):
    full_title = "ORIEL — " + typo(data.BRAND["tagline"]) if path == "/" else f"{typo(title)} — ORIEL"
    pre = ""
    if preload:
        pre = (f'<link rel="preload" as="image" href="/img/{preload}-1280.webp" '
               f'imagesrcset="{a(", ".join(f"/img/{preload}-{w}.webp {w}w" for w in MANIFEST[preload]["sizes"]))}" '
               f'imagesizes="(min-width: 1024px) 37vw, 100vw" fetchpriority="high">')
    js = "".join(f'<script src="/assets/js/{s}?v={VERSION}" defer></script>' for s in ("data.js", "oriel.js", *scripts))
    out = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{a(full_title)}</title>
<meta name="description" content="{a(typo(desc))}">
<meta name="theme-color" content="#F1F1EE">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/mona-sans-wdth-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/oriel.css?v={VERSION}">
{pre}
{js}
</head>
<body class="{cls}">
<a class="skip" href="#contenu">Aller au contenu</a>
{header(active)}
<main id="contenu" tabindex="-1">
{body}
</main>
{footer()}
</body>
</html>
"""
    target = PUBLIC / path.lstrip("/") / "index.html" if path.endswith("/") else PUBLIC / path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out)
    return target


# ================================================================= composants

def annots(house):
    items = []
    for n in house["annotations"]:
        side = n.get("side") or ("left" if n["x"] > 62 else "right")
        items.append(
            f'<li class="annot annot-{side}" style="--x:{n["x"]}%;--y:{n["y"]}%">'
            f'<span class="annot-dot" aria-hidden="true"></span>'
            f'<span class="annot-text"><span class="annot-label">{t(n["label"])}</span>'
            f'<span class="annot-value">{t(n["value"])}</span></span></li>')
    return f'<ul class="annots" aria-label="{a("Ce que montre la photo")}">{"".join(items)}</ul>'


def baie_layer(house, active, eager, sizes="(min-width: 1024px) 37vw, 100vw"):
    fx, fy = (float(v.rstrip("%")) / 100 for v in house["focus"].split())
    r = ratio(house["hero"])
    image = img(house["hero"], ALT[house["hero"]], sizes=sizes, cls="baie-img",
                eager=eager, defer=not active)
    return (f'<div class="baie-layer{" is-active is-first" if active else ""}" data-layer="{house["slug"]}" '
            f'style="--ar:{r:.4f};--fx:{fx};--fy:{fy}"{"" if active else ARIA_HIDDEN}>'
            f'<div class="baie-canvas">{image}{annots(house)}</div></div>')


def state_html(house):
    st = sun_state(house)
    return (f'<span class="state" data-state="{house["slug"]}">{state_icon(st)}'
            f'<span class="state-word">{t(STATE_WORDS[st])}</span></span>')


def clock_html(house):
    n = local_now(house)
    return f'<time class="tnum" data-clock="{house["tz"]}">{hm(n)}</time>'


def data_cell(label, value, cls=""):
    return f'<div class="cell {cls}"><dt class="label">{t(label)}</dt><dd>{value}</dd></div>'


def sun_today(house, compact=False):
    """Bloc « Aujourd'hui » : heure locale, météo, lever, coucher, baie."""
    ev = solar.day(house, local_now(house).date())
    if ev["windows"]:
        win = ", puis ".join(f"{hm(s)} – {hm(e)}" for s, e in ev["windows"])
    else:
        win = "—"
    return ev, f"""<dl class="today" data-today="{house["slug"]}">
      {data_cell("Heure locale", clock_html(house))}
      {data_cell("Météo", f'<span data-weather="{house["slug"]}">—</span>')}
      {data_cell("Lever", f'<span class="tnum" data-ev="rise">{hm(ev["rise"])}</span>')}
      {data_cell("Coucher", f'<span class="tnum" data-ev="set">{hm(ev["set"])}</span>')}
      {data_cell("Soleil dans la baie", f'<span class="tnum" data-ev="windows">{win}</span>', "cell-wide")}
    </dl>"""


def sunpath_figure(house, heading_id):
    today = local_now(house).date()
    svg, ev = diagram.svg(house, today, label_id=f"sp-desc-{house['slug']}")
    desc = diagram.describe(house, ev, "le " + date_long(today))
    note = "" if ev["windows"] else typo(house.get("shade_note", "Le soleil n'entre pas dans la baie aujourd'hui."))
    return f"""<figure class="sunfig" data-sunfig="{house["slug"]}">
      {svg}
      <figcaption>
        <p id="sp-desc-{house["slug"]}" class="sunfig-desc" data-sp-desc>{t(desc)}</p>
        <ul class="sunfig-key" aria-hidden="true">
          <li><span class="key key-day"></span>Course du jour</li>
          <li><span class="key key-in"></span>Dans la baie</li>
          <li><span class="key key-wedge"></span>Secteur de la baie, ±{solar.FIELD}°</li>
          {"<li><span class='key key-mask'></span>Relief masquant</li>" if house.get("horizon", 0) > 0.5 else ""}
        </ul>
        <p class="sunfig-note" data-sp-note{"" if note else " hidden"}>{t(note) if note else ""}</p>
      </figcaption>
    </figure>"""


def link_arrow(href, label, cls=""):
    return f'<a class="link-arrow {cls}" href="{href}"><span>{t(label)}</span>{icon("arrow")}</a>'


# ================================================================= pages

def build_home():
    first = HOUSES[0]
    rows = []
    for h in HOUSES:
        rows.append(f"""<li><a class="reg-row" href="/maisons/{h["slug"]}/" data-house="{h["slug"]}"{AC_TRUE if h is first else ""}>
          <span class="reg-name">{t(h["name"])}</span>
          <span class="reg-land">{t(h["landscape"])}<span class="reg-region">, {t(h["region"])}</span></span>
          <span class="reg-cap tnum"><span class="sr">Baie orientée à </span>{bearing(h["orientation"])}</span>
          <span class="reg-time"><span class="sr">Heure locale{NBSP}: </span>{clock_html(h)}</span>
          <span class="reg-state"><span class="sr">En ce moment{NBSP}: </span>{state_html(h)}</span>
          <span class="reg-go" aria-hidden="true">{icon("arrow")}</span>
        </a></li>""")
    layers = "".join(baie_layer(h, h is first, h is first) for h in HOUSES)
    caps = []
    for h in HOUSES:
        caps.append(f"""<div class="cap" data-cap="{h["slug"]}"{"" if h is first else " hidden"}>
          <p class="cap-title"><span class="cap-name">{t(h["name"])}</span> <span class="cap-place">{t(h["place"])}, {t(h["country"])}</span></p>
          <dl class="cap-data">
            <div class="cell cap-coords"><dt class="sr">Coordonnées</dt><dd><span class="tnum">{coords(h["lat"], h["lon"])}</span></dd></div>
            {data_cell("Dès", f'<span class="tnum">{euros(h["price"])}</span> la nuit <span class="fict">tarif fictif</span>')}
          </dl>
          <div class="cap-actions">
            {link_arrow(f"/maisons/{h['slug']}/", "Voir la maison")}
            <a class="btn" href="/reserver/?maison={h["slug"]}">Réserver {t(h["name"])}</a>
          </div>
        </div>""")

    # Section « au degré près »
    picks = "".join(
        f'<li><button type="button" class="dial-pick" data-pick="{h["slug"]}" aria-pressed="{"true" if h is first else "false"}">'
        f'<span class="dial-pick-name">{t(h["name"])}</span><span class="dial-pick-cap tnum">{bearing(h["orientation"])}</span></button></li>'
        for h in HOUSES)
    figs = "".join(
        f'<div class="dial-panel" data-panel="{h["slug"]}"{"" if h is first else " hidden"}>'
        f'{sunpath_figure(h, "h-degre")}'
        f'<p class="dial-facing">{t(h["name"])} regarde {t(h["facing"])}.</p></div>'
        for h in HOUSES)

    # Registre de bord : dernières entrées, toutes maisons
    log = sorted(((d, h, txt) for h in HOUSES for d, txt in h["log"]), key=lambda x: x[0], reverse=True)[:8]
    log_rows = "".join(
        f'<li class="log-row"><time class="log-date tnum" datetime="{d}">{date_short(d)}</time>'
        f'<a class="log-house" href="/maisons/{h["slug"]}/">{t(h["name"])}</a>'
        f'<p class="log-text">{t(txt)}</p></li>'
        for d, h, txt in log)

    exp_list = [EXP[s] for s in ("sauna-flottant", "randonnee-aube", "onsen-neige", "nuit-etoiles", "a-cheval")]
    exp_rows = "".join(
        f'<li><a class="exp-row" href="/experiences/#{e["slug"]}"><span class="exp-row-title">{t(e["title"])}</span>'
        f'<span class="exp-row-meta">{t(BY_SLUG[e["house"]]["name"])} · {t(e["duration"])}</span>{icon("arrow")}</a></li>'
        for e in exp_list)

    art0, *arts = data.ARTICLES
    art_rows = "".join(
        f'<li><a class="art-row" href="/journal/{x["slug"]}/"><span class="art-row-title">{t(x["title"])}</span>'
        f'<span class="art-row-meta tnum">{date_long(x["date"])} · {x["minutes"]}{NBSP}min</span></a></li>'
        for x in arts)

    body = f"""
<section class="hero-home" aria-labelledby="h-home">
  <div class="wrap hero-grid">
    <div class="hero-text">
      <h1 id="h-home" class="display">{t("Une maison par paysage.")}</h1>
      <p class="lede">{t("Six maisons dans six paysages du monde. Chacune est dessinée autour d'une seule vue, et sa baie orientée au degré près.")}</p>
      <div class="registre" data-registre>
        <div class="reg-head" aria-hidden="true">
          <span>Maison</span><span class="reg-land">Paysage</span><span>Baie</span><span>Heure</span><span>En ce moment</span>
        </div>
        <ol class="reg-list">{"".join(rows)}</ol>
        <p class="reg-memory" data-memory hidden></p>
      </div>
    </div>
    <figure class="baie" data-baie aria-label="{a("Photographie de la maison sélectionnée")}">
      <div class="baie-frame">{layers}</div>
      <figcaption class="baie-caption">{"".join(caps)}</figcaption>
    </figure>
  </div>
</section>

<section class="section degre" aria-labelledby="h-degre">
  <div class="wrap degre-grid">
    <div class="degre-text">
      <h2 id="h-degre" class="h2">{t("Chaque maison regarde dans une seule direction.")}</h2>
      <p>{t("Avant de dessiner une maison, nous passons une année sur le terrain à noter la course du soleil. La baie est ensuite orientée vers la lumière qui compte : celle du soir à Giau, celle du matin à Yōtei, celle du nord, égale, à Gjógv.")}</p>
      <p>{t("Le diagramme montre la course du soleil aujourd'hui, vue d'en haut : le centre est le zénith, le cercle l'horizon. La partie cuivrée est le moment où le soleil entre dans la baie.")}</p>
      <ul class="dial-picks" aria-label="Choisir une maison">{picks}</ul>
    </div>
    <div class="degre-fig">{figs}</div>
  </div>
</section>

<section class="section bord" aria-labelledby="h-bord">
  <div class="wrap bord-grid">
    <div class="bord-head">
      <h2 id="h-bord" class="h2">{t("Ce qui se passe dans les maisons.")}</h2>
      <p>{t("Chaque maison tient son registre de bord : la neige, l'eau, la lumière, ce qui change d'une semaine à l'autre.")}</p>
      {link_arrow("/journal/#registre", "Tout le registre")}
    </div>
    <ol class="log">{log_rows}</ol>
  </div>
</section>

<section class="section autour" aria-labelledby="h-autour">
  <div class="wrap autour-grid">
    <figure class="autour-fig">
      {img("lac-sauna", ALT["lac-sauna"], sizes="(min-width: 1024px) 58vw, 100vw")}
      <figcaption>{t("Le sauna flottant de Lovatn, pris dans la glace en janvier.")}</figcaption>
    </figure>
    <div class="autour-text">
      <h2 id="h-autour" class="h2">{t("Ce que l'on fait autour.")}</h2>
      <p>{t("Peu de choses, et toujours depuis la porte. La plupart sont incluses dans le séjour.")}</p>
      <ul class="exp-rows">{exp_rows}</ul>
      {link_arrow("/experiences/", "Toutes les expériences")}
    </div>
  </div>
</section>

<section class="section journal-home" aria-labelledby="h-journal">
  <div class="wrap">
    <h2 id="h-journal" class="h2">Journal</h2>
    <div class="journal-grid">
      <a class="art-feature" href="/journal/{art0["slug"]}/">
        {img(art0["img"], ALT[art0["img"]], sizes="(min-width: 1024px) 40vw, 100vw")}
        <span class="art-feature-text">
          <span class="h3">{t(art0["title"])}</span>
          <span class="art-lede">{t(art0["lede"])}</span>
          <span class="art-row-meta tnum">{date_long(art0["date"])} · {art0["minutes"]}{NBSP}min</span>
        </span>
      </a>
      <ul class="art-rows">{art_rows}</ul>
    </div>
  </div>
</section>

<section class="close" aria-labelledby="h-close">
  {img("desert-nuit", ALT["desert-nuit"], sizes="100vw", cls="close-img")}
  <div class="wrap close-in">
    <h2 id="h-close" class="h2">{t("Réserver, c'est choisir une vue.")}</h2>
    <p>{t("Une maison, des dates, ce que vous voulez trouver en arrivant. Le prix s'affiche à chaque choix.")}</p>
    <a class="btn btn-light" href="/reserver/">Choisir une maison et des dates</a>
  </div>
</section>
"""
    page(path="/", title="Accueil", desc=data.BRAND["tagline"] + " Six maisons d'exception dans six paysages du monde, chacune orientée au degré près.",
         body=body, scripts=("home.js",), cls="page-home", preload=first["hero"])


def house_register(h):
    return f"""<dl class="fiche">
      {data_cell("Coordonnées", f'<span class="tnum">{coords(h["lat"], h["lon"])}</span>', "cell-wide")}
      {data_cell("Altitude", f'<span class="tnum">{num(h["altitude"])}{NBSP}m</span>')}
      {data_cell("Baie", f'<span class="tnum">{bearing(h["orientation"])}</span>')}
      {data_cell("Surface", f'<span class="tnum">{num(h["surface"])}{NBSP}m²</span>')}
      {data_cell("Chambres", f'<span class="tnum">{h["bedrooms"]}</span>')}
      {data_cell("Voyageurs", f'<span class="tnum">{h["guests"]}</span>')}
      {data_cell("Ouverte en", f'<span class="tnum">{h["opened"]}</span>')}
    </dl>"""


def build_house(i, h):
    nxt = HOUSES[(i + 1) % len(HOUSES)]
    prv = HOUSES[i - 1]
    ev, today_block = sun_today(h)
    moments = {"lever": "Lever", "matin": "Matin", "midi": "Midi", "fenetre": "La baie", "nuit": "Nuit"}
    day_items = []
    for key, txt in h["day"]:
        if key == "lever":
            when = f'<span class="tnum" data-ev="rise">{hm(ev["rise"])}</span>'
        elif key == "fenetre":
            when = f'<span class="tnum" data-ev="enter">{hm(ev["windows"][0][0]) if ev["windows"] else "—"}</span>'
        else:
            when = ""
        mark = state_icon("baie") if key == "fenetre" else ""
        # Les jours où le soleil n'entre pas, le moment le dit au lieu de promettre.
        none = ""
        if key == "fenetre":
            none = (f'<p class="moment-none" data-ev-none{"" if not ev["windows"] else " hidden"}>'
                    f'{t(h.get("shade_note", "Pas de soleil dans la baie aujourd’hui."))}</p>')
        day_items.append(f"""<li class="moment moment-{key}">
          <p class="moment-head"><span class="label">{moments[key]}</span>{when}{mark}</p>
          <p>{t(txt)}</p>{none}</li>""")

    gal = h["gallery"]
    gallery = "".join(
        f'<figure class="gal gal-{k}">{img(g["img"], ALT[g["img"]], sizes="(min-width: 1024px) 50vw, 100vw")}'
        f'<figcaption>{t(g["caption"])}</figcaption></figure>'
        for k, g in enumerate(x for j, x in enumerate(gal) if j != 2))

    year = BUILD.year + 1 if BUILD.month == 12 else BUILD.year
    mrows = []
    for m, mev in month_table(h, year):
        win = ", ".join(f"{hm(s)} – {hm(e)}" for s, e in mev["windows"]) or "—"
        peak = m in h["peak_months"]
        cur = m == local_now(h).month
        mrows.append(
            f'<tr{CUR_CLASS if cur else ""}><th scope="row">{MONTHS[m - 1].capitalize()}'
            f'{TAG_NOW if cur else ""}</th>'
            f'<td class="tnum">{hm(mev["rise"])}</td><td class="tnum">{hm(mev["set"])}</td>'
            f'<td class="tnum">{duration(mev["daylight"])}</td>'
            f'<td class="tnum td-win">{win}</td>'
            f'<td>{"Haute" if peak else "—"}</td></tr>')

    exps = "".join(
        f"""<li class="hx">
          <a href="/experiences/#{EXP[s]["slug"]}" class="hx-link">
            {img(EXP[s]["img"], ALT[EXP[s]["img"]], sizes="(min-width: 1024px) 30vw, 100vw")}
            <span class="hx-title h3">{t(EXP[s]["title"])}</span>
            <span class="hx-meta">{t(EXP[s]["duration"])} · {t(EXP[s]["season"])} · {t(EXP[s]["price"])}</span>
          </a></li>"""
        for s in h["experiences"])

    logs = "".join(
        f'<li class="log-row"><time class="log-date tnum" datetime="{d}">{date_short(d)}</time>'
        f'<p class="log-text">{t(txt)}</p></li>' for d, txt in h["log"])

    wins = free_windows(h)
    win_items = "".join(
        f'<li><a class="free-row" href="/reserver/?maison={h["slug"]}&amp;du={s.isoformat()}&amp;au={e.isoformat()}">'
        f'<span class="tnum">{range_text(s, e)}</span><span>7 nuits</span>{icon("arrow")}</a></li>'
        for s, e in wins)

    pk = peak_price(h["price"])
    body = f"""
<article class="house" data-house-page="{h["slug"]}">
<section class="hero-house" aria-labelledby="h-house">
  <div class="wrap hero-grid">
    <div class="hero-text">
      <p class="house-crumb"><a href="/maisons/">Toutes les maisons</a></p>
      <h1 id="h-house" class="display display-house">{t(h["name"])}</h1>
      <p class="house-place">{t(h["landscape"])} · {t(h["place"])}, {t(h["country"])}</p>
      <p class="lede">{t(h["lede"])}</p>
      <div class="house-price">
        <p><span class="label">Dès</span> <span class="price tnum">{euros(h["price"])}</span> la nuit <span class="fict">tarif fictif</span></p>
        <p class="muted">{t(f"{num(pk)} € en haute saison ({months_text(h['peak_months'])}). {h['min_nights']} nuits minimum.")}</p>
      </div>
      <div class="hero-actions">
        <a class="btn" href="/reserver/?maison={h["slug"]}">Réserver {t(h["name"])}</a>
        {link_arrow("#disponibilites", "Prochaines arrivées libres")}
      </div>
    </div>
    <figure class="baie baie-house" aria-label="{a(ALT[h["hero"]])}">
      <div class="baie-frame">{baie_layer(h, True, True)}</div>
    </figure>
  </div>
  <div class="wrap">{house_register(h)}</div>
</section>

<section class="section today-sec" aria-labelledby="h-today">
  <div class="wrap today-grid">
    <div>
      <h2 id="h-today" class="h2">{t(f"Aujourd'hui à {h['name']}")}</h2>
      <p class="muted" data-today-date>{t("Calculé pour le " + date_long(local_now(h).date()) + ", aux coordonnées de la maison.")}</p>
      {today_block}
    </div>
    {sunpath_figure(h, "h-today")}
  </div>
</section>

<section class="section story" aria-labelledby="h-story">
  <div class="wrap story-grid">
    <div class="story-text">
      <h2 id="h-story" class="h2">{t("La maison")}</h2>
      {"".join(f"<p>{t(p)}</p>" for p in h["body"])}
      <dl class="materials">{data_cell("Matériaux", t(", ".join(m if k == 0 else m[0].lower() + m[1:] for k, m in enumerate(h["materials"]))))}{data_cell("Accès", t(h["access"]))}</dl>
    </div>
    <figure class="story-fig">
      {img(gal[2]["img"], ALT[gal[2]["img"]], sizes="(min-width: 1024px) 42vw, 100vw")}
      <figcaption>{t(gal[2]["caption"])}</figcaption>
    </figure>
  </div>
</section>

<section class="section la-baie" aria-labelledby="h-baie">
  <div class="wrap baie-text-grid">
    <h2 id="h-baie" class="h2">{t("La baie")}</h2>
    <p class="statement">{t(h["window"])}</p>
    <p class="muted">{t(f"Orientée à {h['orientation']}°, elle regarde {h['facing']}.")}</p>
  </div>
</section>

<section class="section journee" aria-labelledby="h-journee">
  <div class="wrap">
    <h2 id="h-journee" class="h2">{t("Une journée")}</h2>
    <ol class="moments">{"".join(day_items)}</ol>
  </div>
</section>

<section class="section gallery" aria-label="{a("Photographies de " + h["name"])}">
  <div class="wrap gallery-grid">{gallery}</div>
</section>

<section class="section lumiere" aria-labelledby="h-lumiere">
  <div class="wrap">
    <div class="section-head">
      <h2 id="h-lumiere" class="h2">{t("La lumière, mois par mois")}</h2>
      <p class="muted">{t(f"Le 15 de chaque mois, en heure locale. Nous comptons que le soleil est dans la baie quand il se trouve à moins de {solar.FIELD}° de son axe et au-dessus du relief.")}</p>
    </div>
    <div class="table-scroll" tabindex="0" role="region" aria-label="{a("Lumière mois par mois")}">
      <table class="months">
        <thead><tr><th scope="col">Mois</th><th scope="col">Lever</th><th scope="col">Coucher</th><th scope="col">Jour</th><th scope="col">Soleil dans la baie</th><th scope="col">Saison</th></tr></thead>
        <tbody>{"".join(mrows)}</tbody>
      </table>
    </div>
  </div>
</section>

<section class="section house-exp" aria-labelledby="h-hx">
  <div class="wrap">
    <div class="section-head"><h2 id="h-hx" class="h2">{t("Depuis la porte")}</h2>{link_arrow("/experiences/", "Toutes les expériences")}</div>
    <ul class="hx-list">{exps}</ul>
  </div>
</section>

<section class="section house-bottom" aria-label="{a("Registre et disponibilités")}">
  <div class="wrap bottom-grid">
    <div>
      <h2 class="h3">{t("Registre de bord")}</h2>
      <ol class="log log-compact">{logs}</ol>
    </div>
    <div id="disponibilites">
      <h2 class="h3">{t("Prochaines arrivées libres")}</h2>
      <ul class="free" data-free="{h["slug"]}">{win_items}</ul>
      <a class="btn" href="/reserver/?maison={h["slug"]}">{t("Choisir d'autres dates")}</a>
    </div>
  </div>
</section>

<nav class="wrap house-nav" aria-label="Autres maisons">
  <a class="house-nav-link" href="/maisons/{prv["slug"]}/">{icon("arrow-left")}<span><span class="label">Précédente</span><span class="house-nav-name">{t(prv["name"])}</span></span></a>
  <a class="house-nav-link house-nav-next" href="/maisons/{nxt["slug"]}/"><span><span class="label">Suivante</span><span class="house-nav-name">{t(nxt["name"])}</span></span>{icon("arrow")}</a>
</nav>
</article>
"""
    page(path=f"/maisons/{h['slug']}/", title=f"{h['name']}, {h['region']}",
         desc=h["lede"], body=body, active="/maisons/", scripts=("house.js",), cls="page-house",
         preload=h["hero"])


def build_houses_index():
    rows = []
    for h in HOUSES:
        wins = free_windows(h, count=1)
        nxt = range_text(*wins[0]) if wins else "—"
        rows.append(f"""<tr>
          <th scope="row"><a href="/maisons/{h["slug"]}/" class="tr-link">{t(h["name"])}</a></th>
          <td>{t(h["landscape"])}<span class="muted">, {t(h["country"])}</span></td>
          <td class="tnum">{coords(h["lat"], h["lon"])}</td>
          <td class="tnum">{num(h["altitude"])}{NBSP}m</td>
          <td class="tnum">{bearing(h["orientation"])}</td>
          <td class="tnum">{h["guests"]}</td>
          <td>{clock_html(h)}<span class="sep" aria-hidden="true"> · </span>{state_html(h)}</td>
          <td class="tnum" data-next="{h["slug"]}">{nxt}</td>
          <td class="tnum">{euros(h["price"])}</td>
        </tr>""")
    plates = "".join(f"""<li class="plate">
      <a href="/maisons/{h["slug"]}/" class="plate-link">
        <span class="plate-img" style="--fx:{h["focus"].split()[0]};--fy:{h["focus"].split()[1]}">{img(h["hero"], ALT[h["hero"]], sizes="(min-width: 1024px) 31vw, (min-width: 640px) 48vw, 100vw")}</span>
        <span class="plate-text">
          <span class="plate-name">{t(h["name"])}</span>
          <span class="plate-meta tnum">{t(h["landscape"])} · {bearing(h["orientation"])} · {num(h["altitude"])}{NBSP}m</span>
          <span class="plate-lede">{t(h["lede"])}</span>
        </span>
      </a></li>""" for h in HOUSES)
    body = f"""
<section class="page-intro">
  <div class="wrap intro-grid">
    <h1 class="display">{t("Les maisons")}</h1>
    <p class="lede">{t("Six maisons, ouvertes une à une depuis 2011. Une seule par paysage, chacune tournée vers la lumière qui compte à cet endroit.")}</p>
  </div>
</section>
<section class="section-tight" aria-label="Registre des maisons">
  <div class="wrap">
    <div class="table-scroll" tabindex="0" role="region" aria-label="{a("Registre des maisons")}">
      <table class="register-table">
        <thead><tr>
          <th scope="col">Maison</th><th scope="col">Paysage</th><th scope="col">Coordonnées</th><th scope="col">Altitude</th>
          <th scope="col">Baie</th><th scope="col">Voyageurs</th><th scope="col">En ce moment</th><th scope="col">Semaine libre</th><th scope="col">Dès, la nuit</th>
        </tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
  </div>
</section>
<section class="section" aria-label="Les six maisons">
  <div class="wrap"><ul class="plates">{plates}</ul></div>
</section>
"""
    page(path="/maisons/", title="Les maisons", desc="Les six maisons ORIEL : montagne, lac, forêt, île, désert et glacier.",
         body=body, active="/maisons/", scripts=("house.js",), cls="page-houses")


def build_experiences():
    items = []
    for k, e in enumerate(data.EXPERIENCES):
        house = BY_SLUG.get(e["house"]) if e["house"] else None
        where = (f'<a href="/maisons/{house["slug"]}/">{t(house["name"])}</a>' if house else t("Toutes les maisons"))
        items.append(f"""<li class="xp{" xp-flip" if k % 2 else ""}" id="{e["slug"]}">
          <figure class="xp-fig">{img(e["img"], ALT[e["img"]], sizes="(min-width: 1024px) 50vw, 100vw")}</figure>
          <div class="xp-text">
            <h2 class="h2">{t(e["title"])}</h2>
            <p>{t(e["text"])}</p>
            <dl class="xp-data">
              {data_cell("Maison", where)}
              {data_cell("Durée", t(e["duration"]))}
              {data_cell("Saison", t(e["season"]))}
              {data_cell("Prix", t(e["price"]))}
            </dl>
          </div>
        </li>""")
    body = f"""
<section class="page-intro">
  <div class="wrap intro-grid">
    <h1 class="display">{t("Expériences")}</h1>
    <p class="lede">{t("Deux ou trois choses par maison, pas davantage. Elles partent de la porte, suivent les heures du lieu, et la plupart sont incluses dans le séjour.")}</p>
  </div>
</section>
<section class="section-tight"><div class="wrap"><ol class="xp-list">{"".join(items)}</ol></div></section>
"""
    page(path="/experiences/", title="Expériences", desc="Ce que l'on fait autour des maisons ORIEL : sauna flottant, ski à l'aube, nuits sans lumière.",
         body=body, active="/experiences/", cls="page-exp")


def compass_svg():
    """Les six caps sur une même rose."""
    size, c, r = 440, 220, 170
    import math
    parts = [f'<svg class="rose" viewBox="0 0 {size} {size}" role="img" aria-labelledby="rose-desc">']
    parts.append(f'<circle class="sp-horizon" cx="{c}" cy="{c}" r="{r}"/>')
    ticks = []
    for deg in range(0, 360, 10):
        long = deg % 90 == 0
        rad = math.radians(deg)
        r0, r1 = r - (10 if long else 5), r
        ticks.append(f"M{c + r0 * math.sin(rad):.1f} {c - r0 * math.cos(rad):.1f}L{c + r1 * math.sin(rad):.1f} {c - r1 * math.cos(rad):.1f}")
    parts.append(f'<path class="sp-ticks" d="{" ".join(ticks)}"/>')
    for deg, lab in ((0, "N"), (90, "E"), (180, "S"), (270, "O")):
        rad = math.radians(deg)
        parts.append(f'<text class="sp-card" x="{c + (r + 20) * math.sin(rad):.1f}" y="{c - (r + 20) * math.cos(rad):.1f}">{lab}</text>')
    for h in HOUSES:
        rad = math.radians(h["orientation"])
        x, y = c + (r - 14) * math.sin(rad), c - (r - 14) * math.cos(rad)
        parts.append(f'<path class="rose-needle" d="M{c} {c}L{x:.1f} {y:.1f}"/>')
        lx, ly = c + (r - 36) * math.sin(rad), c - (r - 36) * math.cos(rad)
        anchor = "start" if math.sin(rad) > 0.2 else ("end" if math.sin(rad) < -0.2 else "middle")
        dx = 8 if anchor == "start" else (-8 if anchor == "end" else 0)
        parts.append(f'<text class="rose-label" x="{lx + dx:.1f}" y="{ly:.1f}" text-anchor="{anchor}">{h["name"]} {h["orientation"]}°</text>')
    parts.append(f'<circle class="rose-center" cx="{c}" cy="{c}" r="3"/>')
    parts.append("</svg>")
    return "".join(parts)


def build_philosophy():
    caps = "".join(
        f'<tr><th scope="row"><a href="/maisons/{h["slug"]}/">{t(h["name"])}</a></th><td class="tnum">{bearing(h["orientation"])}</td>'
        f'<td>{t(h["facing"][0].upper() + h["facing"][1:])}</td></tr>' for h in HOUSES)
    mats = "".join(
        f'<tr><th scope="row">{t(h["name"])}</th>{"".join(f"<td>{t(m)}</td>" for m in h["materials"])}</tr>' for h in HOUSES)
    timeline = "".join(
        f'<li><span class="tl-year tnum">{h["opened"]}</span><a href="/maisons/{h["slug"]}/">{t(h["name"])}</a><span class="muted">{t(h["landscape"])}, {t(h["region"])}</span></li>'
        for h in sorted(HOUSES, key=lambda x: x["opened"]))
    nots = [
        "Une seule maison par paysage. Nous n'en construirons jamais une deuxième au même endroit.",
        "Aucun éclairage extérieur la nuit. Le ciel reste noir autour de chaque maison.",
        "Pas de télévision. Il y a la baie.",
        "Pas de piscine là où il y a un lac, une source chaude ou la mer.",
        "Aucun chiffre que nous ne puissions vérifier. Les heures de soleil de ce site sont calculées, pas estimées.",
    ]
    body = f"""
<section class="page-intro">
  <div class="wrap intro-grid">
    <h1 class="display">{t("Une fenêtre, et ce qu'elle regarde.")}</h1>
    <p class="lede">{t("ORIEL est née d'une question : si une maison ne devait avoir qu'une seule fenêtre, où faudrait-il la mettre ?")}</p>
  </div>
</section>

<section class="section phil-oriel" aria-labelledby="h-oriel">
  <div class="wrap phil-grid">
    <figure class="phil-fig">{img("marque-fenetre", ALT["marque-fenetre"], sizes="(min-width: 1024px) 50vw, 100vw")}</figure>
    <div class="phil-text">
      <h2 id="h-oriel" class="h2">{t("L'oriel")}</h2>
      <p>{t("Un oriel est une fenêtre en saillie. Elle avance hors du mur, portée par une console, pour regarder le paysage de face et de côté à la fois.")}</p>
      <p>{t("Nous avons pris ce nom parce que chacune de nos maisons est construite autour d'une fenêtre de ce genre. Les chambres, la cuisine, les murs viennent après. Ils sont dessinés pour que la baie reste la chose la plus importante de la maison.")}</p>
    </div>
  </div>
</section>

<section class="section phil-releves" aria-labelledby="h-releves">
  <div class="wrap phil-grid phil-grid-flip">
    <div class="phil-text">
      <h2 id="h-releves" class="h2">{t("Une année de relevés")}</h2>
      <p>{t("Avant de dessiner, l'un de nous passe une année sur le terrain. Aux solstices et aux équinoxes, il note l'heure à laquelle le soleil apparaît, disparaît, touche une paroi, en quitte une autre. Il note aussi le vent dominant, la neige qui reste, ce qu'on entend.")}</p>
      <p>{t("Ces relevés tiennent sur une feuille. Ils décident de l'orientation de la baie, au degré près, et de la hauteur de son appui, au centimètre.")}</p>
      {link_arrow("/journal/orienter-une-maison/", "Lire : pourquoi nous orientons nos maisons au degré près")}
    </div>
    <figure class="phil-fig">{img("marque-plan", ALT["marque-plan"], sizes="(min-width: 1024px) 50vw, 100vw")}</figure>
  </div>
</section>

<section class="section phil-caps" aria-labelledby="h-caps">
  <div class="wrap caps-grid">
    <div>
      <h2 id="h-caps" class="h2">{t("Six caps")}</h2>
      <p id="rose-desc">{t("Les six baies sur une même rose : " + ", ".join(f"{h['name']} à {h['orientation']}°" for h in HOUSES) + ".")}</p>
      <table class="caps-table"><thead><tr><th scope="col">Maison</th><th scope="col">Baie</th><th scope="col">Ce qu'elle regarde</th></tr></thead><tbody>{caps}</tbody></table>
    </div>
    <div class="rose-wrap">{compass_svg()}</div>
  </div>
</section>

<section class="section phil-not" aria-labelledby="h-not">
  <div class="wrap not-grid">
    <h2 id="h-not" class="h2">{t("Ce que nous ne faisons pas")}</h2>
    <ul class="not-list">{"".join(f"<li>{t(x)}</li>" for x in nots)}</ul>
  </div>
</section>

<section class="section phil-mat" aria-labelledby="h-mat">
  <div class="wrap mat-grid">
    <div>
      <h2 id="h-mat" class="h2">{t("Les matériaux du lieu")}</h2>
      <p>{t("Chaque maison est construite avec ce que son paysage fournit, à quelques kilomètres au plus. Elle vieillit comme lui.")}</p>
    </div>
    <div class="table-scroll" tabindex="0" role="region" aria-label="Matériaux par maison">
      <table class="mat-table"><tbody>{mats}</tbody></table>
    </div>
  </div>
</section>

<section class="section phil-time" aria-labelledby="h-time">
  <div class="wrap mat-grid">
    <h2 id="h-time" class="h2">{t("Depuis 2011")}</h2>
    <ol class="timeline">{timeline}</ol>
  </div>
</section>
"""
    page(path="/philosophie/", title="Philosophie", desc="Une seule maison par paysage, dessinée autour d'une seule fenêtre, orientée au degré près.",
         body=body, active="/philosophie/", cls="page-phil")


def build_journal():
    arts = "".join(f"""<li class="jr">
      <a class="jr-link" href="/journal/{x["slug"]}/">
        <span class="jr-img">{img(x["img"], ALT[x["img"]], sizes="(min-width: 1024px) 36vw, 100vw")}</span>
        <span class="jr-text">
          <span class="h2 jr-title">{t(x["title"])}</span>
          <span class="art-lede">{t(x["lede"])}</span>
          <span class="art-row-meta tnum">{date_long(x["date"])} · {x["minutes"]}{NBSP}min · {t(BY_SLUG[x["house"]]["name"])}</span>
        </span>
      </a></li>""" for x in data.ARTICLES)
    log = sorted(((d, h, txt) for h in HOUSES for d, txt in h["log"]), key=lambda x: x[0], reverse=True)
    log_rows = "".join(
        f'<li class="log-row"><time class="log-date tnum" datetime="{d}">{date_short(d)}</time>'
        f'<a class="log-house" href="/maisons/{h["slug"]}/">{t(h["name"])}</a>'
        f'<p class="log-text">{t(txt)}</p></li>' for d, h, txt in log)
    body = f"""
<section class="page-intro">
  <div class="wrap intro-grid">
    <h1 class="display">Journal</h1>
    <p class="lede">{t("Ce que nous apprenons en vivant dans les maisons, et pourquoi elles sont faites ainsi.")}</p>
  </div>
</section>
<section class="section-tight"><div class="wrap"><ol class="jr-list">{arts}</ol></div></section>
<section class="section" aria-labelledby="registre" id="registre-sec">
  <div class="wrap bord-grid">
    <div class="bord-head">
      <h2 id="registre" class="h2">{t("Le registre des maisons")}</h2>
      <p>{t("Les dernières entrées des six registres de bord, de la plus récente à la plus ancienne.")}</p>
    </div>
    <ol class="log">{log_rows}</ol>
  </div>
</section>
"""
    page(path="/journal/", title="Journal", desc="Le journal d'ORIEL : récits, relevés et registre de bord des six maisons.",
         body=body, active="/journal/", cls="page-journal")

    for k, x in enumerate(data.ARTICLES):
        house = BY_SLUG[x["house"]]
        other = data.ARTICLES[(k + 1) % len(data.ARTICLES)]
        secs = []
        for head, paras in x["sections"]:
            if head:
                secs.append(f'<h2 class="h3">{t(head)}</h2>')
            secs.extend(f"<p>{t(p)}</p>" for p in paras)
        body = f"""
<article class="article">
  <header class="wrap art-head">
    <h1 class="display display-article">{t(x["title"])}</h1>
    <p class="lede">{t(x["lede"])}</p>
    <p class="art-row-meta tnum"><a href="/journal/">Journal</a> · <time datetime="{x["date"]}">{date_long(x["date"])}</time> · {x["minutes"]}{NBSP}min de lecture</p>
  </header>
  <figure class="wrap art-fig">{img(x["img"], ALT[x["img"]], sizes="(min-width: 1200px) 1200px, 100vw", eager=True)}</figure>
  <div class="wrap art-body-grid">
    <aside class="art-aside">
      <p class="label">Maison</p>
      <p><a href="/maisons/{house["slug"]}/">{t(house["name"])}</a><br><span class="muted">{t(house["region"])}, {t(house["country"])}</span></p>
      <p class="label">Baie</p>
      <p class="tnum">{bearing(house["orientation"])}</p>
    </aside>
    <div class="art-body">{"".join(secs)}</div>
  </div>
  <nav class="wrap art-next" aria-label="Article suivant">
    <a class="art-next-link" href="/journal/{other["slug"]}/"><span class="label">À lire ensuite</span><span class="h3">{t(other["title"])}</span>{icon("arrow")}</a>
    <a class="btn" href="/maisons/{house["slug"]}/">{t("Découvrir " + house["name"])}</a>
  </nav>
</article>
"""
        page(path=f"/journal/{x['slug']}/", title=x["title"], desc=x["lede"], body=body,
             active="/journal/", cls="page-article", preload=None)


def usage_map():
    use = {}

    def add(name, label):
        use.setdefault(name, []).append(label)
    for h in HOUSES:
        add(h["hero"], f"{h['name']}, photo principale")
        for g in h["gallery"]:
            add(g["img"], f"{h['name']}, galerie")
    for e in data.EXPERIENCES:
        add(e["img"], f"Expérience : {e['title']}")
    for x in data.ARTICLES:
        add(x["img"], f"Journal : {x['title']}")
    add("lac-sauna", "Accueil")
    add("desert-nuit", "Accueil")
    add("marque-fenetre", "Philosophie")
    add("marque-plan", "Philosophie")
    return use


def build_credits():
    use = usage_map()
    rows = []
    for name in MANIFEST:
        author, handle, place = CREDITS[name]
        pid = MANIFEST[name]["id"]
        uses = sorted(set(use.get(name, [])))
        rows.append(f"""<tr>
          <td class="cr-thumb">{img(name, "", sizes="96px")}</td>
          <td>{"<br>".join(t(u) for u in uses) or "—"}</td>
          <td><a href="https://unsplash.com/@{handle}?utm_source=oriel&amp;utm_medium=referral" rel="noopener">{t(author)}</a></td>
          <td>{t(place) if place else '<span class="muted">Non renseigné</span>'}</td>
          <td><a href="https://unsplash.com/photos/{pid}?utm_source=oriel&amp;utm_medium=referral" rel="noopener">Unsplash</a></td>
        </tr>""")
    body = f"""
<section class="page-intro">
  <div class="wrap intro-grid">
    <h1 class="display">{t("Crédits photographiques")}</h1>
    <div class="lede-group">
      <p class="lede">{t("ORIEL est une marque fictive. Les maisons, les prix et l'histoire de la marque sont inventés ; les photographies, elles, sont réelles.")}</p>
      <p>{t("Elles proviennent toutes d'Unsplash et sont utilisées selon la licence Unsplash. Elles montrent des lieux qui n'appartiennent pas à ORIEL. Quand le photographe l'a indiqué, le lieu réel de la prise de vue figure dans le tableau. Les images ont été recadrées et légèrement étalonnées pour aller ensemble.")}</p>
    </div>
  </div>
</section>
<section class="section-tight">
  <div class="wrap">
    <div class="table-scroll" tabindex="0" role="region" aria-label="Crédits">
      <table class="credits-table">
        <thead><tr><th scope="col"><span class="sr">Vignette</span></th><th scope="col">Utilisée pour</th><th scope="col">Photographe</th><th scope="col">Lieu réel</th><th scope="col">Source</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
  </div>
</section>
"""
    page(path="/credits/", title="Crédits photographiques", desc="Les photographes et les lieux réels des images du site ORIEL.",
         body=body, cls="page-credits")


def build_booking():
    picks = "".join(f"""<li>
      <label class="pick">
        <input type="radio" name="maison" value="{h["slug"]}">
        <span class="pick-img" style="--fx:{h["focus"].split()[0]};--fy:{h["focus"].split()[1]}">{img(h["hero"], "", sizes="96px")}</span>
        <span class="pick-text">
          <span class="pick-name">{t(h["name"])}</span>
          <span class="pick-meta">{t(h["landscape"])}, {t(h["country"])} · {h["guests"]}{NBSP}voyageurs · {h["min_nights"]}{NBSP}nuits min.</span>
        </span>
        <span class="pick-price tnum">{euros(h["price"])}<span class="muted"> / nuit</span></span>
      </label></li>""" for h in HOUSES)
    opts = "".join(f"""<li>
      <label class="opt">
        <input type="checkbox" name="option" value="{o["id"]}">
        <span class="opt-box" aria-hidden="true">{icon("check")}</span>
        <span class="opt-text"><span class="opt-name">{t(o["label"])}</span><span class="muted">{t(o["detail"])}</span></span>
        <span class="opt-price tnum">{euros(o["price"])}<span class="muted"> / {t(o["unit"])}</span></span>
      </label></li>""" for o in data.OPTIONS)

    def stepper(name, label, hint):
        return f"""<div class="stepper" data-stepper="{name}">
          <p class="stepper-label" id="lab-{name}">{t(label)}<span class="muted">{t(hint)}</span></p>
          <div class="stepper-ctrl" role="group" aria-labelledby="lab-{name}">
            <button type="button" class="step-btn" data-dec aria-label="{a("Retirer : " + label.lower())}">{icon("minus")}</button>
            <output class="tnum" data-val aria-live="polite">0</output>
            <button type="button" class="step-btn" data-inc aria-label="{a("Ajouter : " + label.lower())}">{icon("plus")}</button>
          </div>
        </div>"""

    body = f"""
<div class="book" data-book>
  <div class="wrap book-grid">
    <div class="book-main" data-book-main>
      <header class="book-head">
        <h1 class="display">{t("Réserver")}</h1>
        <p class="lede">{t("Une maison, des dates, ce que vous voulez trouver en arrivant. Le récapitulatif se met à jour à chaque choix.")}</p>
        <p class="sim-note">{t("Parcours simulé. ORIEL est une marque fictive : rien n'est envoyé, rien n'est débité, et vos choix restent dans ce navigateur.")}</p>
      </header>
      <noscript><p class="sim-note">{t("La réservation simulée a besoin de JavaScript. Vous pouvez aussi écrire à la conciergerie : ")}{data.BRAND["email"]}</p></noscript>

      <section class="step" aria-labelledby="h-step1" data-step="maison">
        <h2 id="h-step1" class="step-title"><span class="step-n tnum">1</span>{t("La maison")}</h2>
        <fieldset class="picks-set"><legend class="sr">Maison</legend><ul class="picks">{picks}</ul></fieldset>
      </section>

      <section class="step" aria-labelledby="h-step2" data-step="dates">
        <h2 id="h-step2" class="step-title"><span class="step-n tnum">2</span>{t("Les dates")}</h2>
        <p class="step-hint" data-cal-hint>{t("Choisissez d'abord une maison : le calendrier affiche ses nuits libres.")}</p>
        <div class="cal" data-cal hidden></div>
        <ul class="cal-legend" aria-hidden="true" data-cal-legend hidden>
          <li><span class="lg lg-free">12</span>Libre</li>
          <li><span class="lg lg-booked">12</span>{t("Réservée")}</li>
          <li><span class="lg lg-peak">12</span>Haute saison</li>
          <li><span class="lg lg-sel">12</span>{t("Votre séjour")}</li>
        </ul>
        <p class="cal-status" data-cal-status aria-live="polite"></p>
      </section>

      <section class="step" aria-labelledby="h-step3" data-step="voyageurs">
        <h2 id="h-step3" class="step-title"><span class="step-n tnum">3</span>{t("Les voyageurs")}</h2>
        {stepper("adults", "Adultes", "13 ans et plus")}
        {stepper("children", "Enfants", "2 à 12 ans")}
        {stepper("babies", "Bébés", "Moins de 2 ans, lit fourni")}
        <p class="step-status" data-guest-status aria-live="polite"></p>
      </section>

      <section class="step" aria-labelledby="h-step4" data-step="options">
        <h2 id="h-step4" class="step-title"><span class="step-n tnum">4</span>{t("À votre arrivée")}</h2>
        <fieldset><legend class="sr">Options</legend><ul class="opts">{opts}</ul></fieldset>
      </section>

      <section class="step step-recap" aria-labelledby="h-step5" data-step="recap" id="recapitulatif">
        <h2 id="h-step5" class="step-title"><span class="step-n tnum">5</span>{t("Récapitulatif")}</h2>
        <div data-recap><p class="step-hint">{t("Le récapitulatif apparaît dès qu'une maison et des dates sont choisies.")}</p></div>
        <button type="button" class="btn btn-wide" data-confirm disabled>{t("Envoyer la demande (simulation)")}</button>
        <p class="step-hint" data-confirm-hint>{t("Choisissez une maison et des dates pour continuer.")}</p>
      </section>

      <section class="confirm" data-done hidden tabindex="-1" aria-labelledby="h-done">
        <h2 id="h-done" class="display">{t("Votre demande est prête.")}</h2>
        <div data-done-body></div>
      </section>
    </div>

    <aside class="book-aside" aria-label="{a("Votre séjour")}" data-aside>
      <div class="aside-in">
        <div class="aside-img" data-aside-img></div>
        <p class="aside-name" data-aside-name>{t("Aucune maison choisie")}</p>
        <dl class="aside-data">
          {data_cell("Dates", '<span data-aside-dates>—</span>')}
          {data_cell("Voyageurs", '<span data-aside-guests>—</span>')}
        </dl>
        <p class="aside-total"><span class="label">Total</span> <span class="tnum" data-aside-total>—</span></p>
        <a class="btn btn-wide" href="#recapitulatif" data-aside-go>{t("Voir le récapitulatif")}</a>
      </div>
    </aside>
  </div>
</div>
"""
    page(path="/reserver/", title="Réserver", desc="Réservez une maison ORIEL : maison, dates, voyageurs, options et récapitulatif chiffré.",
         body=body, active="/reserver/", scripts=("reserver.js",), cls="page-book")


def build_404():
    body = f"""
<section class="page-intro page-404">
  <div class="wrap intro-grid">
    <h1 class="display">{t("Cette page n'existe pas.")}</h1>
    <div class="lede-group">
      <p class="lede">{t("Aucune maison ne se trouve à cette adresse. Elle a peut-être changé, ou n'a jamais existé.")}</p>
      <p class="hero-actions"><a class="btn" href="/maisons/">Voir les maisons</a> {link_arrow("/", "Retour à l'accueil")}</p>
    </div>
  </div>
</section>
"""
    target = page(path="/404.html", title="Page introuvable", desc="Cette page n'existe pas.", body=body, cls="page-404")
    return target


# ================================================================= données pour le JS

def build_data_js():
    houses = []
    for h in HOUSES:
        houses.append({
            "slug": h["slug"], "name": h["name"], "landscape": h["landscape"], "region": h["region"],
            "place": h["place"], "country": h["country"], "tz": h["tz"], "lat": h["lat"], "lon": h["lon"],
            "orientation": h["orientation"], "horizon": h.get("horizon", 0), "facing": typo(h["facing"]),
            "shadeNote": typo(h.get("shade_note", "")), "price": h["price"], "peakPrice": peak_price(h["price"]),
            "minNights": h["min_nights"], "guests": h["guests"], "peak": h["peak_months"], "hero": h["hero"],
            "focus": h["focus"], "color": MANIFEST[h["hero"]]["color"],
        })
    booked = {s: [[a_.isoformat(), b_.isoformat()] for a_, b_ in r] for s, r in BOOKED.items()}
    payload = {
        "houses": houses, "booked": booked,
        "options": [{"id": o["id"], "label": typo(o["label"]), "price": o["price"], "unit": o["unit"]} for o in data.OPTIONS],
        "tax": data.TAX_RATE, "field": solar.FIELD, "built": BUILD.isoformat(),
    }
    js = "/* Généré par build.py — ne pas modifier à la main. */\nwindow.ORIEL = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    out = PUBLIC / "assets" / "js" / "data.js"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(js)


def build_favicon():
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
           '<rect width="32" height="32" fill="#17181A"/>'
           '<path d="M9 25V12l7-5 7 5v13z" fill="none" stroke="#F1F1EE" stroke-width="2"/>'
           '<circle cx="16" cy="17" r="2.6" fill="#B7792F"/></svg>')
    (PUBLIC / "assets" / "favicon.svg").write_text(svg)


def main():
    build_data_js()
    build_favicon()
    build_home()
    build_houses_index()
    for i, h in enumerate(HOUSES):
        build_house(i, h)
    build_experiences()
    build_philosophy()
    build_journal()
    build_credits()
    build_booking()
    build_404()
    pages = sorted(p.relative_to(PUBLIC) for p in PUBLIC.rglob("*.html"))
    print(f"{len(pages)} pages générées ({BUILD.isoformat()}) :")
    for p in pages:
        print("  /" + str(p))


if __name__ == "__main__":
    main()
