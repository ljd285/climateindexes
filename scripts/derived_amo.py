"""AMO calculado desde NOAA ERSSTv5 (OPeNDAP de PSL), sin librerías NetCDF.

Definición (Trenberth & Shea 2006): anomalía de SST del Atlántico Norte (0–60°N, 80°W–0°)
menos anomalía de SST global (60°S–60°N). Anomalías respecto a la climatología 1991–2020.
Es un cálculo propio: NO coincide exactamente con la serie oficial de PSL (detrended, Kaplan).
Caché incremental en data/history/_ersst_region_means.csv (solo se pide lo que falta).
"""
import csv, math, re, time, urllib.error, urllib.request
from datetime import datetime, timedelta
from pathlib import Path

BASE = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.ersst.v5/sst.mnmean.nc"
CACHE = Path(__file__).resolve().parent.parent / "data" / "history" / "_ersst_region_means.csv"
T0 = (1991 - 1854) * 12            # índice de 1991-01 (el fichero empieza en 1854-01)
LAT0, LAT1 = 14, 74                # lat 60N .. 60S (rejilla 2°, 88N→88S)
LATS = [88 - 2 * i for i in range(LAT0, LAT1 + 1)]
ATL = range(140, 180)              # lon 280..358 = 80W..2W
CHUNK = 36

def _get(url, tries=6):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "climateindexes-bot/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1: raise
            time.sleep(20 * (k + 1))          # PSL limita peticiones: esperar y reintentar

def _ntime():
    m = re.search(r"time\[(\d+)\]", _get(BASE + ".ascii?time"))
    return int(m.group(1))

def _chunk(t_a, t_b):
    url = f"{BASE}.ascii?sst%5B{t_a}:1:{t_b}%5D%5B{LAT0}:1:{LAT1}%5D%5B0:1:179%5D"
    rows = {}
    for line in _get(url).splitlines():
        m = re.match(r"\[(\d+)\]\[(\d+)\],(.*)", line)
        if m: rows[(int(m.group(1)), int(m.group(2)))] = [float(x) for x in m.group(3).split(",")]
    out = []
    for t in range(t_b - t_a + 1):
        sa = wa = sg = wg = 0.0
        for j, lat in enumerate(LATS):
            w = math.cos(math.radians(lat)); vals = rows[(t, j)]
            for i, v in enumerate(vals):
                if v < -1e30: continue
                sg += w * v; wg += w
                if lat >= 0 and i in ATL: sa += w * v; wa += w
        out.append((t_a + t, sa / wa, sg / wg))
    return out

def amo_series():
    have = {}
    if CACHE.exists():
        for r in csv.DictReader(open(CACHE)): have[int(r["t"])] = (float(r["natl"]), float(r["glob"]))
    n = _ntime()
    missing = [t for t in range(T0, n) if t not in have]
    def save():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        with open(CACHE, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["t", "natl", "glob"])
            for t in sorted(have): w.writerow([t, f"{have[t][0]:.4f}", f"{have[t][1]:.4f}"])
    for a in range(0, len(missing), CHUNK):
        part = missing[a:a + CHUNK]
        for t, na, gl in _chunk(part[0], part[-1]):
            have[t] = (round(na, 4), round(gl, 4))   # mismo redondeo que la caché → resultado reproducible
        save(); time.sleep(3)                  # guarda progreso tras cada bloque
    clim = {}
    for t, (na, gl) in have.items():
        y, m = 1854 + t // 12, t % 12
        if 1991 <= y <= 2020: clim.setdefault(m, []).append((na, gl))
    cm = {m: (sum(a for a, _ in v) / len(v), sum(b for _, b in v) / len(v)) for m, v in clim.items()}
    out = []
    for t in sorted(have):
        y, m = 1854 + t // 12, t % 12
        out.append((f"{y}-{m+1:02d}", round((have[t][0] - cm[m][0]) - (have[t][1] - cm[m][1]), 3)))
    return out
