"""Outils partagés du générateur : typographie française, images, formats, icônes."""

import html
import json
import math
import re
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
MANIFEST = json.loads((PUBLIC / "img" / "manifest.json").read_text())

NBSP = " "
NNBSP = " "

MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
          "août", "septembre", "octobre", "novembre", "décembre"]
MONTHS_SHORT = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.",
                "août", "sept.", "oct.", "nov.", "déc."]
DAYS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
CARDINALS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
             "S", "SSO", "SO", "OSO", "O", "ONO", "NO", "NNO"]
CARDINAL_WORDS = {
    "N": "nord", "NNE": "nord-nord-est", "NE": "nord-est", "ENE": "est-nord-est",
    "E": "est", "ESE": "est-sud-est", "SE": "sud-est", "SSE": "sud-sud-est",
    "S": "sud", "SSO": "sud-sud-ouest", "SO": "sud-ouest", "OSO": "ouest-sud-ouest",
    "O": "ouest", "ONO": "ouest-nord-ouest", "NO": "nord-ouest", "NNO": "nord-nord-ouest",
}

UNITS = r"(?:h|min|m|km|cm|°C|°|€|%|m²|km/h|s|ans|nuits?|personnes?|chambres?|mètres|kilomètres|secondes)"


def typo(s):
    """Typographie française sur un texte brut, sans HTML."""
    s = s.replace("'", "’")
    s = s.replace("« ", "«" + NBSP).replace(" »", NBSP + "»")
    s = re.sub(r" :", NBSP + ":", s)
    s = re.sub(r" ([;!?])", NNBSP + r"\1", s)
    for _ in range(2):
        s = re.sub(r"(\d) (\d{3})(?!\d)", r"\1" + NNBSP + r"\2", s)
    s = re.sub(r"(\d) (" + UNITS + r")(?=$|[\s,.;:)!?/])", r"\1" + NBSP + r"\2", s)
    s = re.sub(r"(\d" + NBSP + r"h) (\d)", r"\1" + NBSP + r"\2", s)
    s = re.sub(r"([−-]) ?(\d)", lambda m: m.group(0) if m.group(1) == "-" else "−" + m.group(2), s)
    s = re.sub(r" — ", NBSP + "— ", s)
    return s


def t(s):
    """Texte prêt pour le HTML : échappé, puis typographié."""
    return typo(html.escape(str(s), quote=False))


def a(s):
    """Valeur d'attribut échappée (typographie légère)."""
    return html.escape(str(s).replace("'", "’"), quote=True)


def num(n):
    s = f"{int(round(n)):,}".replace(",", NNBSP)
    return s


def euros(n):
    return num(n) + NBSP + "€"


def hm(dt):
    """14 h 05"""
    if dt is None:
        return "—"
    return f"{dt.hour}{NBSP}h{NBSP}{dt.minute:02d}"


def duration(minutes):
    h, m = divmod(int(round(minutes)), 60)
    return f"{h}{NBSP}h{NBSP}{m:02d}"


def date_long(d):
    if isinstance(d, str):
        d = date.fromisoformat(d)
    return f"{d.day}{'er' if d.day == 1 else ''} {MONTHS[d.month - 1]} {d.year}".replace(" ", NBSP, 1)


def date_short(d):
    if isinstance(d, str):
        d = date.fromisoformat(d)
    return f"{d.day}{NBSP}{MONTHS_SHORT[d.month - 1]}"


def cardinal(deg):
    return CARDINALS[int((deg % 360) / 22.5 + 0.5) % 16]


def bearing(deg):
    return f"{deg}°{NBSP}{cardinal(deg)}"


def dms(value, pos, neg):
    hemi = pos if value >= 0 else neg
    v = abs(value)
    d = int(v)
    m_full = (v - d) * 60
    m = int(m_full)
    s = int(round((m_full - m) * 60))
    if s == 60:
        s, m = 0, m + 1
    if m == 60:
        m, d = 0, d + 1
    return f"{d}°{m:02d}′{s:02d}″{NBSP}{hemi}"


def coords(lat, lon):
    return f"{dms(lat, 'N', 'S')} {dms(lon, 'E', 'O')}"


def months_text(months):
    """[12, 1, 2, 3, 7, 8] -> « décembre à mars, juillet et août »"""
    ms = sorted(set(months))
    if not ms:
        return ""
    runs, run = [], [ms[0]]
    for m in ms[1:]:
        if m == run[-1] + 1:
            run.append(m)
        else:
            runs.append(run)
            run = [m]
    runs.append(run)
    if len(runs) > 1 and runs[0][0] == 1 and runs[-1][-1] == 12:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    runs.sort(key=lambda r: (r[0] - 6) % 12)
    parts = []
    for r in runs:
        names = [MONTHS[m - 1] for m in r]
        if len(r) == 1:
            parts.append(names[0])
        elif len(r) == 2:
            parts.append(f"{names[0]} et {names[1]}")
        else:
            parts.append(f"{names[0]} à {names[-1]}")
    return ", ".join(parts)


def peak_price(price):
    return int(round(price * 1.3 / 10) * 10)


# ---------------------------------------------------------------- images

def srcset(name):
    info = MANIFEST[name]
    return ", ".join(f"/img/{name}-{w}.webp {w}w" for w in info["sizes"])


def img(name, alt, sizes="100vw", cls="", eager=False, defer=False, style=""):
    """Balise <img> responsive. defer=True place les sources dans data-* (chargées par le JS)."""
    info = MANIFEST[name]
    w, h = 1280, round(1280 * info["h"] / info["w"])
    attrs = [
        f'width="{w}" height="{h}"',
        f'alt="{a(alt)}"',
        f'sizes="{sizes}"',
        'decoding="async"',
    ]
    if defer:
        attrs.insert(0, f'data-src="/img/{name}-1280.webp" data-srcset="{srcset(name)}"')
    else:
        attrs.insert(0, f'src="/img/{name}-1280.webp" srcset="{srcset(name)}"')
    if eager:
        attrs.append('fetchpriority="high"')
    elif not defer:
        attrs.append('loading="lazy"')
    if cls:
        attrs.append(f'class="{cls}"')
    bg = f"background-color:{info['color']};"
    attrs.append(f'style="{bg}{style}"')
    return f"<img {' '.join(attrs)}>"


def ratio(name):
    info = MANIFEST[name]
    return info["w"] / info["h"]


# ---------------------------------------------------------------- icônes (SVG dessinés, trait 1,5)

ICONS = {
    "arrow": '<path d="M3 8h10M9 4l4 4-4 4"/>',
    "arrow-left": '<path d="M13 8H3M7 4L3 8l4 4"/>',
    "plus": '<path d="M8 3v10M3 8h10"/>',
    "minus": '<path d="M3 8h10"/>',
    "close": '<path d="M4 4l8 8M12 4l-8 8"/>',
    "check": '<path d="M3 8.5l3 3 7-7"/>',
    "chevron-left": '<path d="M10 3L5 8l5 5"/>',
    "chevron-right": '<path d="M6 3l5 5-5 5"/>',
    "download": '<path d="M8 2v8M4.5 6.5L8 10l3.5-3.5M3 13h10"/>',
    "menu": '<path d="M2 5h12M2 11h12"/>',
}

STATE_ICONS = {
    # Soleil dans la baie : disque plein
    "baie": '<circle cx="8" cy="8" r="4.5" fill="currentColor" stroke="none"/>',
    # Jour : cercle ouvert
    "jour": '<circle cx="8" cy="8" r="4.25"/>',
    # Crépuscule : demi-disque
    "crepuscule": '<circle cx="8" cy="8" r="4.25"/><path d="M3.75 8a4.25 4.25 0 0 0 8.5 0z" fill="currentColor"/>',
    # Nuit : croissant
    "nuit": '<path d="M10.6 3.2a5 5 0 1 0 2.2 6.9A4 4 0 0 1 10.6 3.2z" fill="currentColor" stroke="none"/>',
}

STATE_WORDS = {"baie": "Soleil dans la baie", "jour": "Jour", "crepuscule": "Crépuscule", "nuit": "Nuit"}


def icon(name, cls="icon"):
    return (f'<svg class="{cls}" viewBox="0 0 16 16" width="16" height="16" fill="none" '
            f'stroke="currentColor" stroke-width="1.5" stroke-linecap="square" aria-hidden="true">'
            f'{ICONS[name]}</svg>')


def state_icon(state):
    return (f'<svg class="state-icon" viewBox="0 0 16 16" width="16" height="16" fill="none" '
            f'stroke="currentColor" stroke-width="1.5" aria-hidden="true">{STATE_ICONS[state]}</svg>')
