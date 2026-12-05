"""Position du soleil (algorithme NOAA) et événements de la journée pour une maison.

Le même calcul existe en JavaScript (public/assets/js/oriel.js) pour les
valeurs du jour affichées en direct ; ce module sert aux tableaux mois par
mois générés au moment du build.
"""

import math
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

RISE_ALT = -0.833   # réfraction + demi-diamètre apparent
FIELD = 45          # demi-angle de la baie : le soleil "entre" à ±45° de l'axe
STEP = 2            # pas d'échantillonnage, en minutes


def _sun(ts_utc, lat, lon):
    """Altitude et azimut (degrés, azimut depuis le nord, sens horaire)."""
    jd = ts_utc.timestamp() / 86400 + 2440587.5
    t = (jd - 2451545) / 36525
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    mr = math.radians(m)
    c = (math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t))
         + math.sin(2 * mr) * (0.019993 - 0.000101 * t)
         + math.sin(3 * mr) * 0.000289)
    omega = math.radians(125.04 - 1934.136 * t)
    lam = math.radians(l0 + c - 0.00569 - 0.00478 * math.sin(omega))
    eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
    eps = math.radians(eps0 + 0.00256 * math.cos(omega))
    decl = math.asin(math.sin(eps) * math.sin(lam))
    y = math.tan(eps / 2) ** 2
    l0r = math.radians(l0)
    eot = 4 * math.degrees(
        y * math.sin(2 * l0r) - 2 * e * math.sin(mr)
        + 4 * e * y * math.sin(mr) * math.cos(2 * l0r)
        - 0.5 * y * y * math.sin(4 * l0r) - 1.25 * e * e * math.sin(2 * mr))
    minutes = ts_utc.hour * 60 + ts_utc.minute + ts_utc.second / 60
    tst = (minutes + eot + 4 * lon) % 1440
    ha = math.radians(tst / 4 - 180)
    latr = math.radians(lat)
    cosz = math.sin(latr) * math.sin(decl) + math.cos(latr) * math.cos(decl) * math.cos(ha)
    cosz = max(-1.0, min(1.0, cosz))
    alt = 90 - math.degrees(math.acos(cosz))
    az = (math.degrees(math.atan2(
        math.sin(ha), math.cos(ha) * math.sin(latr) - math.tan(decl) * math.cos(latr))) + 180) % 360
    return alt, az


def _diff(az, axis):
    """Écart signé entre un azimut et l'axe de la fenêtre, dans ]-180, 180]."""
    return (az - axis + 540) % 360 - 180


def day(house, date):
    """Événements solaires d'une journée locale pour une maison.

    Retourne des datetimes locales (ou None) : rise, set, axis ; windows, la
    liste des intervalles où le soleil est dans la baie ; daylight en minutes.
    """
    tz = ZoneInfo(house["tz"])
    lat, lon = house["lat"], house["lon"]
    axis, horizon = house["orientation"], house.get("horizon", 0)
    start = datetime(date.year, date.month, date.day, tzinfo=tz)
    end = start + timedelta(days=1)
    t = start.astimezone(timezone.utc)
    stop = end.astimezone(timezone.utc)
    samples = []
    while t <= stop:
        alt, az = _sun(t, lat, lon)
        samples.append((t, alt, az))
        t += timedelta(minutes=STEP)

    def cross(a, b, fa, fb):
        k = fa / (fa - fb) if fa != fb else 0
        return (a + (b - a) * k).astimezone(tz)

    out = {"rise": None, "set": None, "axis": None, "windows": []}
    lit = 0
    opened = None

    def inside(alt, az):
        return alt > horizon and abs(_diff(az, axis)) <= FIELD

    if inside(samples[0][1], samples[0][2]):
        opened = samples[0][0].astimezone(tz)
    for i in range(1, len(samples)):
        (t0, a0, z0), (t1, a1, z1) = samples[i - 1], samples[i]
        if a1 > RISE_ALT:
            lit += STEP
        if a0 <= RISE_ALT < a1 and out["rise"] is None:
            out["rise"] = cross(t0, t1, a0 - RISE_ALT, a1 - RISE_ALT)
        if a0 > RISE_ALT >= a1:
            out["set"] = cross(t0, t1, a0 - RISE_ALT, a1 - RISE_ALT)
        in0, in1 = inside(a0, z0), inside(a1, z1)
        if in1 and not in0:
            opened = t1.astimezone(tz)
        if in0 and not in1 and opened is not None:
            out["windows"].append((opened, t0.astimezone(tz)))
            opened = None
        d0, d1 = _diff(z0, axis), _diff(z1, axis)
        if d0 < 0 <= d1 and abs(d0) < 90 and min(a0, a1) > horizon and out["axis"] is None:
            out["axis"] = cross(t0, t1, d0, d1)
    if opened is not None:
        out["windows"].append((opened, samples[-1][0].astimezone(tz)))
    out["windows"] = [w for w in out["windows"] if (w[1] - w[0]).total_seconds() >= 4 * 60]
    out["daylight"] = lit
    return out


def noon_altitude(house, date):
    tz = ZoneInfo(house["tz"])
    best = -90
    t = datetime(date.year, date.month, date.day, 6, tzinfo=tz).astimezone(timezone.utc)
    for _ in range(0, 12 * 60, STEP):
        alt, _az = _sun(t, house["lat"], house["lon"])
        best = max(best, alt)
        t += timedelta(minutes=STEP)
    return best
