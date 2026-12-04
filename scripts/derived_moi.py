"""MOi (Mediterranean Oscillation Index) aproximado desde NCEP/NCAR (PSL, OPeNDAP), sin librerías NetCDF.

Definición (Conte 1989, Palutikof 1996): diferencia de presión normalizada Argel (36.4N, 3.1E) − El Cairo (30.1N, 31.4E).
Aquí: SLP diaria NCEP/NCAR (rejilla 2.5°) interpolada bilinealmente a las dos ciudades (CRU usa Bessel de 16 puntos),
cada serie normalizada (media y desv. típica globales 1991–2020) y diferencia diaria.
El valor mensual es la media de los valores diarios. NCEP/NCAR diario termina hacia marzo: es el último dato disponible,
NO el valor de hoy. Caché incremental en data/history/_moi_daily.csv.
"""
import csv, datetime as dt, re, time, urllib.error, urllib.request
from pathlib import Path

BASE = "https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis.dailyavgs/surface/slp.%d.nc.ascii?"
CACHE = Path(__file__).resolve().parent.parent / "data" / "history" / "_moi_daily.csv"
# filas lat idx 21..24 = 37.5,35,32.5,30 ; columnas lon idx 1..13 = 2.5..32.5
LAT = {21: 37.5, 22: 35.0, 23: 32.5, 24: 30.0}
CITIES = {"alg": (36.4, 3.1), "cai": (30.1, 31.4)}
NORM = (1991, 2020)
SCALE = 0.854   # calibrado frente a CRU moi1 (1991–2022): pendiente de regresión; r mensual 0.97, RMSE 0.12

def _get(url, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "climateindexes-bot/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code != 429 or k == tries - 1: raise
            time.sleep(20 * (k + 1))

def _bilin(grid, lat, lon):
    """grid: {(lat, lon): hPa}"""
    la0 = 2.5 * int(lat // 2.5); lo0 = 2.5 * int(lon // 2.5)
    fy = (lat - la0) / 2.5; fx = (lon - lo0) / 2.5
    g = lambda a, b: grid[(a, b)]
    return ((1 - fy) * (1 - fx) * g(la0, lo0) + (1 - fy) * fx * g(la0, lo0 + 2.5)
            + fy * (1 - fx) * g(la0 + 2.5, lo0) + fy * fx * g(la0 + 2.5, lo0 + 2.5))

def _year(y):
    head = _get(BASE % y + "time")
    if head is None: return {}
    n = int(re.search(r"time\[(\d+)\]", head).group(1))
    txt = _get(BASE % y + f"slp%5B0:1:{n - 1}%5D%5B21:1:24%5D%5B1:1:13%5D")
    # tiempo: horas desde 1800-01-01
    m = re.search(r"slp\.time\[\d+\]\n([^\n]+)", txt)
    times = [float(x) for x in m.group(1).split(",")]
    rows = {}
    for line in txt.split("slp.slp")[1].splitlines():
        mm = re.match(r"\[(\d+)\]\[(\d+)\], (.*)", line)
        if mm: rows[(int(mm.group(1)), int(mm.group(2)))] = [float(x) / 100 for x in mm.group(3).split(",")]
    out = {}
    for ti, tv in enumerate(times):
        day = (dt.datetime(1800, 1, 1) + dt.timedelta(hours=tv)).date().isoformat()
        vals = {}
        for name, (la, lo) in CITIES.items():
            grid = {(LAT[li], 2.5 * (ci + 1)): rows[(ti, li - 21)][ci] for li in LAT for ci in range(13)}
            vals[name] = _bilin(grid, la, lo)
        out[day] = vals
    return out

def daily_slp(now=None):
    """{fecha: (slp_argel, slp_cairo)} con caché; solo pide el año en curso y los que falten."""
    now = now or dt.date.today()
    have = {}
    if CACHE.exists():
        with open(CACHE) as fh:
            for r in csv.DictReader(fh): have[r["date"]] = (float(r["alg"]), float(r["cai"]))
    for y in range(1991, now.year + 1):
        n = sum(1 for d in have if d.startswith(str(y)))
        if y < now.year and n >= 365: continue       # años cerrados ya en caché
        for d, v in _year(y).items(): have[d] = (round(v["alg"], 3), round(v["cai"], 3))
        time.sleep(2)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["date", "alg", "cai"])
        for d in sorted(have): w.writerow([d, *have[d]])
    return have

def _stats(vals):
    n = len(vals); mu = sum(vals) / n
    return mu, (sum((v - mu) ** 2 for v in vals) / (n - 1)) ** 0.5

def moi_daily(have):
    ref = [v for d, v in have.items() if NORM[0] <= int(d[:4]) <= NORM[1]]
    ma, sa = _stats([a for a, _ in ref]); mc, sc = _stats([c for _, c in ref])
    return {d: SCALE * ((a - ma) / sa - (c - mc) / sc) for d, (a, c) in have.items()}

def moi_series(now=None):
    daily = moi_daily(daily_slp(now))
    months = {}
    for d, v in daily.items(): months.setdefault(d[:7], []).append(v)
    last = max(months)
    # descarta el último mes si está incompleto (menos de 25 días)
    return [(m, round(sum(v) / len(v), 3)) for m, v in sorted(months.items()) if len(v) >= 25 or m != last]
