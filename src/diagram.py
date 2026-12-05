"""Diagramme de course du soleil (projection polaire, zénith au centre).

Le JavaScript (oriel.js, fonction drawSunpath) produit exactement la même
géométrie pour le jour du visiteur ; ce module donne la version statique du
jour de génération, lisible sans JavaScript.
"""

import math
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import solar
from helpers import a, hm, CARDINAL_WORDS, cardinal

SIZE = 440
C = SIZE / 2
R = 176
FIELD = solar.FIELD


def _xy(alt, az, radius=R):
    r = radius * (90 - alt) / 90
    rad = math.radians(az)
    return C + r * math.sin(rad), C - r * math.cos(rad)


def _f(v):
    return f"{v:.1f}"


def _wedge(axis, r_outer, r_inner=0):
    a0, a1 = math.radians(axis - FIELD), math.radians(axis + FIELD)
    x0, y0 = C + r_outer * math.sin(a0), C - r_outer * math.cos(a0)
    x1, y1 = C + r_outer * math.sin(a1), C - r_outer * math.cos(a1)
    if r_inner <= 0:
        return f"M{_f(C)} {_f(C)}L{_f(x0)} {_f(y0)}A{R} {R} 0 0 1 {_f(x1)} {_f(y1)}Z"
    xi1, yi1 = C + r_inner * math.sin(a1), C - r_inner * math.cos(a1)
    xi0, yi0 = C + r_inner * math.sin(a0), C - r_inner * math.cos(a0)
    return (f"M{_f(x0)} {_f(y0)}A{_f(r_outer)} {_f(r_outer)} 0 0 1 {_f(x1)} {_f(y1)}"
            f"L{_f(xi1)} {_f(yi1)}A{_f(r_inner)} {_f(r_inner)} 0 0 0 {_f(xi0)} {_f(yi0)}Z")


def paths(house, day_date):
    """Chemins du jour : course entière et portions dans la baie."""
    tz = ZoneInfo(house["tz"])
    start = datetime(day_date.year, day_date.month, day_date.day, tzinfo=tz).astimezone(timezone.utc)
    horizon = house.get("horizon", 0)
    day_pts, in_segs, seg = [], [], []
    run = []
    t = start
    for _ in range(0, 24 * 60 + 1, 6):
        alt, az = solar._sun(t, house["lat"], house["lon"])
        if alt > 0:
            run.append(_xy(alt, az))
        elif run:
            day_pts.append(run)
            run = []
        inside = alt > horizon and abs(solar._diff(az, house["orientation"])) <= FIELD
        if inside:
            seg.append(_xy(alt, az))
        elif seg:
            in_segs.append(seg)
            seg = []
        t += timedelta(minutes=6)
    if run:
        day_pts.append(run)
    if seg:
        in_segs.append(seg)

    def d(runs):
        return " ".join("M" + "L".join(f"{_f(x)} {_f(y)}" for x, y in r) for r in runs if len(r) > 1)

    return d(day_pts), d(in_segs)


def svg(house, day_date, now=None, label_id=None):
    axis = house["orientation"]
    horizon = house.get("horizon", 0)
    day_d, in_d = paths(house, day_date)
    ev = solar.day(house, day_date)
    parts = [f'<svg class="sunpath" viewBox="0 0 {SIZE} {SIZE}" role="img" '
             f'aria-labelledby="{label_id}" data-sunpath="{house["slug"]}">' if label_id else
             f'<svg class="sunpath" viewBox="0 0 {SIZE} {SIZE}" role="img" data-sunpath="{house["slug"]}">']
    # secteur de la baie
    parts.append(f'<path class="sp-wedge" d="{_wedge(axis, R)}"/>')
    if horizon > 0.5:
        r_in = R * (90 - horizon) / 90
        parts.append(f'<path class="sp-mask" d="{_wedge(axis, R, r_in)}"/>')
    # anneaux d'altitude et horizon
    for alt in (30, 60):
        parts.append(f'<circle class="sp-ring" cx="{C}" cy="{C}" r="{_f(R * (90 - alt) / 90)}"/>')
    parts.append(f'<circle class="sp-horizon" cx="{C}" cy="{C}" r="{R}"/>')
    # graduations
    ticks = []
    for deg in range(0, 360, 10):
        long = deg % 90 == 0
        r0 = R + (2 if not long else 0)
        r1 = R + (8 if long else 5)
        rad = math.radians(deg)
        ticks.append(f"M{_f(C + r0 * math.sin(rad))} {_f(C - r0 * math.cos(rad))}"
                     f"L{_f(C + r1 * math.sin(rad))} {_f(C - r1 * math.cos(rad))}")
    parts.append(f'<path class="sp-ticks" d="{" ".join(ticks)}"/>')
    for deg, lab in ((0, "N"), (90, "E"), (180, "S"), (270, "O")):
        rad = math.radians(deg)
        x, y = C + (R + 22) * math.sin(rad), C - (R + 22) * math.cos(rad)
        parts.append(f'<text class="sp-card" x="{_f(x)}" y="{_f(y)}">{lab}</text>')
    # axe de la baie
    rad = math.radians(axis)
    ax, ay = C + R * math.sin(rad), C - R * math.cos(rad)
    parts.append(f'<path class="sp-axis" d="M{C} {C}L{_f(ax)} {_f(ay)}"/>')
    # légende de l'axe, posée le long du trait et toujours lisible de gauche à droite
    lx, ly = C + R * 0.56 * math.sin(rad), C - R * 0.56 * math.cos(rad)
    rot = axis - 90 if axis % 360 < 180 else axis + 90
    parts.append(f'<text class="sp-axis-label" transform="translate({_f(lx)} {_f(ly)}) rotate({_f(rot)})" '
                 f'y="-9" text-anchor="middle">BAIE {axis}°</text>')
    # course du soleil
    parts.append(f'<path class="sp-day" d="{day_d}"/>')
    parts.append(f'<path class="sp-in" d="{in_d}"/>')
    # soleil maintenant (rempli par le JS)
    parts.append('<g class="sp-now" hidden><circle r="7"/></g>')
    parts.append("</svg>")
    return "".join(parts), ev


def describe(house, ev, day_label):
    """Texte équivalent du diagramme."""
    bits = [f"Course du soleil {day_label} à {house['name']}"]
    if ev["rise"] and ev["set"]:
        bits.append(f"lever à {hm(ev['rise'])}, coucher à {hm(ev['set'])}")
    if ev["windows"]:
        w = ev["windows"]
        bits.append("dans la baie " + ", puis ".join(f"de {hm(s)} à {hm(e)}" for s, e in w))
    else:
        bits.append("pas de soleil dans la baie")
    word = CARDINAL_WORDS[cardinal(house["orientation"])]
    bits.append(f"baie orientée à {house['orientation']}° ({word})")
    return " ; ".join(bits) + "."
