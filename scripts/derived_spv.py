"""Vórtice polar estratosférico: viento zonal medio U a 10 hPa y 60°N, desde los análisis GFS de NOAA/NCEP.

Fuente: NOMADS (filtro GRIB2, sin clave), una sola fila de latitud, 1440 puntos. Requiere `pygrib`.
GFS conserva solo ~10 días, así que la serie se acumula en data/history/_spv_cycles.csv a partir de la
fecha de activación (no hay histórico previo). Valor diario = media de los 4 análisis (00/06/12/18 UTC);
solo se publican días completos. Un valor negativo en invierno (nov–mar) indica inversión (SSW);
en verano los vientos del este son lo normal.
"""
import csv, os, tempfile, time, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / "data" / "history" / "_spv_cycles.csv"
UA = {"User-Agent": "climateindexes-bot/1.0 (+https://github.com/ljd285/climateindexes)"}
DAYS_BACK = 9
CYCLES = ("00", "06", "12", "18")

def _url(d, hh):
    return ("https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl"
            f"?dir=%2Fgfs.{d}%2F{hh}%2Fatmos&file=gfs.t{hh}z.pgrb2.0p25.anl"
            "&var_UGRD=on&lev_10_mb=on&subregion=&toplat=60&leftlon=0&rightlon=360&bottomlat=60")

def _fetch(d, hh):
    """Bytes GRIB2 o None si el análisis aún no existe (NOMADS responde con una página HTML)."""
    try:
        b = urllib.request.urlopen(urllib.request.Request(_url(d, hh), headers=UA), timeout=60).read()
    except urllib.error.HTTPError as e:
        if e.code in (404, 403): return None
        raise
    return b if b[:4] == b"GRIB" else None

def _decode(b):
    """U zonal medio (m/s) del mensaje GRIB2; valida variable, nivel y latitud."""
    import pygrib
    fd, path = tempfile.mkstemp(suffix=".grib2")
    try:
        with os.fdopen(fd, "wb") as fh: fh.write(b)
        grbs = pygrib.open(path); g = grbs.message(1)
        lat = float(g.latitudes.mean())
        if abs(lat - 60) > 0.5 or int(g.level) != 10 or g.shortName not in ("u", "10u", "UGRD"):
            raise ValueError(f"mensaje inesperado: {g.shortName} nivel {g.level} lat {lat}")
        val = float(g.values.mean()); grbs.close()
        return val
    finally:
        os.unlink(path)

def _load():
    c = {}
    if CACHE.exists():
        with open(CACHE) as fh:
            for r in csv.DictReader(fh): c[r["stamp"]] = float(r["u10_60n"])
    return c

def _save(c):
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["stamp", "u10_60n"])
        for k in sorted(c): w.writerow([k, f"{c[k]:.3f}"])

def spv_series(now=None):
    now = now or datetime.now(timezone.utc)
    c, errors = _load(), 0
    for back in range(DAYS_BACK, -1, -1):
        d = (now - timedelta(days=back)).strftime("%Y%m%d")
        for hh in CYCLES:
            stamp = d + hh
            if stamp in c or datetime.strptime(stamp, "%Y%m%d%H").replace(tzinfo=timezone.utc) > now: continue
            try:
                b = _fetch(d, hh)
                if b is not None: c[stamp] = round(_decode(b), 3)
            except ImportError:
                raise
            except Exception:
                errors += 1
                if errors >= 5: _save(c); raise
            time.sleep(1)                                  # NOMADS limita peticiones
    _save(c)
    days = {}
    for k, v in c.items(): days.setdefault(k[:8], {})[k[8:]] = v
    return [(f"{d[:4]}-{d[4:6]}-{d[6:]}", round(sum(v.values()) / 4, 2)) for d, v in sorted(days.items()) if len(v) == 4]
