#!/usr/bin/env python3
"""Climatología 1991–2020 del viento zonal medio a 10 hPa y 60°N, por día del año.

Fuente: reanálisis NCEP/NCAR (promedios diarios) de NOAA PSL, por OPeNDAP (sin clave).
Salida: data/climatology/SPV_u10_60n_1991-2020.csv  (MM-DD, media, percentiles 5/10/25/50/75/90/95, n).
Ventana de ±7 días alrededor de cada día para suavizar (30 años × 15 días = 450 muestras); 29-feb se descarta.
Se ejecuta una vez (o al cambiar el periodo base); el resultado se versiona en el repo.
Nota: el valor operativo viene de análisis GFS, no del reanálisis; pueden diferir unos m/s.
"""
import csv, re, statistics as S, sys, time, urllib.error, urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

Y0, Y1, HALF = 1991, 2020, 7
BASE = "https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis.dailyavgs/pressure/uwnd.{y}.nc"
OUT = Path(__file__).resolve().parent.parent / "data" / "climatology" / f"SPV_u10_60n_{Y0}-{Y1}.csv"
PCTS = (5, 10, 25, 50, 75, 90, 95)

def get(url, tries=6):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "climateindexes-bot/1.0"}), timeout=120) as r:
                return r.read().decode()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1: raise
            time.sleep(20 * (k + 1))

def year_series(y):
    u = BASE.format(y=y)
    t = [float(x) for x in get(u + ".ascii?time").strip().splitlines()[-1].split(",")]
    n = len(t)
    txt = get(f"{u}.ascii?uwnd%5B0:1:{n-1}%5D%5B16:1:16%5D%5B12:1:12%5D%5B0:1:143%5D")
    out = {}
    for line in txt.splitlines():
        m = re.match(r"\[(\d+)\]\[0\]\[0\],(.*)", line)
        if m:
            v = [float(x) for x in m.group(2).split(",")]
            v = [x for x in v if x > -1e30]
            if len(v) == 144:                              # cinturón completo de 144 longitudes
                d = datetime(1800, 1, 1) + timedelta(hours=t[int(m.group(1))])
                out[d.date()] = sum(v) / 144
    return out

def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p / 100; f = int(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)

def main():
    byday = {}                                             # date -> valor
    for y in range(Y0, Y1 + 1):
        s = year_series(y); byday.update(s)
        print(y, len(s), "días", f"{min(s.values()):.1f}…{max(s.values()):.1f} m/s", flush=True); time.sleep(3)
    rows = []
    ref = date(2001, 1, 1)                                 # año no bisiesto de referencia para MM-DD
    for i in range(365):
        d0 = ref + timedelta(days=i); vals = []
        for y in range(Y0, Y1 + 1):
            for k in range(-HALF, HALF + 1):
                try: d = date(y, d0.month, d0.day) + timedelta(days=k)
                except ValueError: continue
                if d.month == 2 and d.day == 29: continue
                if d in byday: vals.append(byday[d])
        rows.append([d0.strftime("%m-%d"), round(S.mean(vals), 2)] + [round(pct(vals, p), 2) for p in PCTS] + [len(vals)])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["mmdd", "mean"] + [f"p{p}" for p in PCTS] + ["n"]); w.writerows(rows)
    print("escrito", OUT, len(rows), "filas")

if __name__ == "__main__":
    sys.exit(main())
