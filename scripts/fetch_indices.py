#!/usr/bin/env python3
"""Descarga los valores más recientes de los índices climáticos desde fuentes oficiales
(NOAA CPC/PSL/NCEI) y escribe data/latest.json, data/latest.csv y data/history/<ID>.csv.

Solo usa la librería estándar. Un fallo en una fuente NO detiene las demás.
"""
import csv, json, re, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UA = "climateindexes-bot/1.0 (+https://github.com/ljd285/climateindexes)"

def get(url, tries=3):
    """Descarga con reintentos (errores 5xx/red transitorios)."""
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            if k == tries - 1: raise
            time.sleep(5 * (k + 1))

# ---------- parsers: devuelven lista [(periodo 'YYYY-MM', valor)] ----------
def parse_year_month_table(text, first_block_only=True):
    """Tabla CPC 'YEAR JAN..DEC'. Con first_block_only se queda con el primer bloque (los ficheros CPC repiten la tabla)."""
    out, seen_header = [], 0
    for line in text.splitlines():
        if re.match(r"\s*YEAR\b", line):
            seen_header += 1
            if first_block_only and seen_header > 1: break
            continue
        m = re.match(r"\s*(\d{4})\s*(.*)$", line)
        if not m: continue
        vals = re.findall(r"-?\d+\.\d+|-?\d+", m.group(2))
        if len(vals) < 2 or len(vals) > 12: continue
        for i, v in enumerate(vals):
            f = float(v)
            if abs(f) >= 90: continue          # -99.9, -999.9, 99.99 = faltante
            out.append((f"{m.group(1)}-{i+1:02d}", f))
    return out

def parse_psl(text):
    """Formato PSL: 1ª línea 'ini fin', filas 'año v1..v12', pie con texto."""
    out = []
    for line in text.splitlines()[1:]:
        p = line.split()
        if 2 <= len(p) <= 13 and re.fullmatch(r"\d{4}", p[0]):
            for i, v in enumerate(p[1:]):
                try: f = float(v)
                except ValueError: continue
                if abs(f) < 90: out.append((f"{p[0]}-{i+1:02d}", f))
    return out

def parse_tele(col):
    def f(text):
        out = []
        for line in text.splitlines():
            m = re.match(r"\s*(\d{4})\s+(\d{1,2})\s+(.*)$", line)
            if not m: continue
            vals = re.findall(r"-?\d+\.\d+", m.group(3))   # separa valores pegados
            if len(vals) <= col: continue
            v = float(vals[col])
            if v > -90: out.append((f"{m.group(1)}-{int(m.group(2)):02d}", v))
        return out
    return f

def parse_seasonal(col):
    """ONI/RONI: 'DJF 1950 ... ANOM' → periodo = mes central del trimestre."""
    centre = {"DJF":1,"JFM":2,"FMA":3,"MAM":4,"AMJ":5,"MJJ":6,"JJA":7,"JAS":8,"ASO":9,"SON":10,"OND":11,"NDJ":12}
    def f(text):
        out = []
        for line in text.splitlines():
            p = line.split()
            if len(p) > col and p[0] in centre and p[1].isdigit():
                out.append((f"{p[1]}-{centre[p[0]]:02d}", float(p[col])))
        return out
    return f

def parse_soi(text):
    """SOI de CPC: el fichero trae dos bloques (anomalía y estandarizado); se usa el estandarizado."""
    i = text.find("STANDARDIZED")
    return parse_year_month_table(text[i:], first_block_only=False) if i >= 0 else []

def parse_pdo_ncei(text):
    """PDO de NCEI: filas 'año v1..v12' con 99.99 = faltante, tras una cabecera de texto."""
    rows = [l for l in text.splitlines() if re.match(r"\s*\d{4}\s", l)]
    return parse_psl("x\n" + "\n".join(rows))

def parse_daily_romi(text, keep=730):
    """Serie diaria ROMI (amplitud = última columna); se guardan los últimos `keep` días."""
    out = []
    for line in text.splitlines():
        p = line.split()
        if len(p) >= 7 and p[0].isdigit():
            try: amp = float(p[6]); ok = abs(float(p[4])) < 90
            except ValueError: continue
            if ok: out.append((f"{p[0]}-{int(p[1]):02d}-{int(p[2]):02d}", amp))
    return out[-keep:]

def _amo(_text):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from derived_amo import amo_series
    return amo_series()

def _wemoi(_text):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from derived_wemoi import wemoi_series
    return wemoi_series()

def _spv(_text):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from derived_spv import spv_series
    return spv_series()

def _moi(_text):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from derived_moi import moi_series
    return moi_series()

# ---------- registro de fuentes ----------
C = "https://www.cpc.ncep.noaa.gov"
P = "https://psl.noaa.gov"
SOURCES = [
 # id, nombre, url, parser, unidad, fuente
 ("ONI",  "ONI (Niño-3.4, 3-mes)",  f"{C}/data/indices/oni.ascii.txt",  parse_seasonal(3), "°C", "NOAA CPC"),
 ("RONI", "RONI (Niño-3.4 relativo)", f"{C}/data/indices/RONI.ascii.txt", parse_seasonal(2), "°C", "NOAA CPC"),
 ("MEI",  "MEI.v2",                 f"{P}/enso/mei/data/meiv2.data",     parse_psl, "índice", "NOAA PSL"),
 ("SOI",  "SOI estandarizado",      f"{C}/data/indices/soi",             parse_soi, "índice", "NOAA CPC"),
 ("IOD",  "DMI / IOD (mensual)",    f"{P}/gcos_wgsp/Timeseries/Data/dmi.had.long.data", parse_psl, "°C", "NOAA PSL (HadISST)"),
 ("QBO30","QBO u30 (CPC)",          f"{C}/data/indices/qbo.u30.index",   parse_year_month_table, "m/s", "NOAA CPC"),
 ("NAO",  "NAO (CPC, mensual)",     f"{C}/products/precip/CWlink/pna/norm.nao.monthly.b5001.current.ascii.table", parse_psl, "índice", "NOAA CPC"),
 ("AO",   "AO (CPC, mensual)",      f"{C}/products/precip/CWlink/daily_ao_index/monthly.ao.index.b50.current.ascii.table", parse_psl, "índice", "NOAA CPC"),
 ("PNA",  "PNA (CPC, mensual)",     f"{C}/products/precip/CWlink/pna/norm.pna.monthly.b5001.current.ascii.table", parse_psl, "índice", "NOAA CPC"),
 ("SAM",  "SAM/AAO (CPC, mensual)", f"{C}/products/precip/CWlink/daily_ao_index/aao/monthly.aao.index.b79.current.ascii.table", parse_psl, "índice", "NOAA CPC"),
 ("EA",   "East Atlantic",          "https://ftp.cpc.ncep.noaa.gov/wd52dg/data/indices/tele_index.nh", parse_tele(1), "índice", "NOAA CPC"),
 ("EAWR", "East Atlantic/W Russia", "https://ftp.cpc.ncep.noaa.gov/wd52dg/data/indices/tele_index.nh", parse_tele(5), "índice", "NOAA CPC"),
 ("SCAND","Scandinavia",            "https://ftp.cpc.ncep.noaa.gov/wd52dg/data/indices/tele_index.nh", parse_tele(6), "índice", "NOAA CPC"),
 ("POL",  "Polar/Eurasia",          "https://ftp.cpc.ncep.noaa.gov/wd52dg/data/indices/tele_index.nh", parse_tele(8), "índice", "NOAA CPC"),
 ("PDO",  "PDO (ERSSTv5)",          "https://www.ncei.noaa.gov/pub/data/cmb/ersst/v5/index/ersst.v5.pdo.dat", parse_pdo_ncei, "índice", "NOAA NCEI"),
 ("IPO",  "IPO / TPI",              f"{P}/data/timeseries/IPOTPI/tpi.timeseries.ersstv5.data", parse_psl, "°C", "NOAA PSL"),
 ("TNA",  "TNA",                    f"{P}/data/correlation/tna.data",    parse_psl, "°C", "NOAA PSL"),
 ("AMO",  "AMO (calculado desde ERSSTv5)", "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.ersst.v5/sst.mnmean.nc", _amo, "°C", "NOAA PSL ERSSTv5 (cálculo propio)"),
 ("WeMOi","WeMOi (aproximado, ECA&D)", "https://knmi-ecad-assets-prd.s3.amazonaws.com/download/ECA_blend_pp.zip", _wemoi, "índice", "ECA&D (cálculo propio, estaciones sustitutas)"),
 ("MOi",  "Oscilación del Mediterráneo (aproximada, NCEP/NCAR)", "https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis.dailyavgs/surface/", _moi, "índice", "NOAA PSL NCEP/NCAR (cálculo propio, Argel−El Cairo)"),
 ("SPV",  "Vórtice polar U10@60N (GFS)", "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl", _spv, "m/s", "NOAA NCEP GFS (cálculo propio)"),
 ("MJO",  "MJO ROMI (amplitud diaria)", f"{P}/mjo/mjoindex/romi.cpcolr.1x.txt", parse_daily_romi, "amplitud", "NOAA PSL"),
]

ROLLING = {"MJO"}                 # series de ventana fija: su longitud no es comparable

def check_series(sid, series):
    """Rechaza una serie sospechosa (truncada o más antigua que la ya guardada) para no corromper el histórico."""
    hp = DATA / "history" / f"{sid}.csv"
    if sid in ROLLING or not hp.exists(): return
    with open(hp) as fh: old = list(csv.reader(fh))[1:]
    if not old: return
    if len(series) < 0.9 * len(old):
        raise ValueError(f"serie truncada: {len(series)} filas frente a {len(old)} guardadas")
    if series[-1][0] < old[-1][0]:
        raise ValueError(f"la serie retrocede: último periodo {series[-1][0]} < {old[-1][0]} guardado")

def main():
    DATA.mkdir(exist_ok=True); (DATA/"history").mkdir(exist_ok=True)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    last_ok = {}
    try: last_ok = {r["id"]: r for r in json.loads((DATA / "latest.json").read_text())["indices"]}
    except Exception: pass
    cache, results = {}, []
    for sid, name, url, parser, unit, src in SOURCES:
        rec = {"id": sid, "name": name, "unit": unit, "source": src, "url": url,
               "fetched_utc": now, "ok": False}
        try:
            text = cache.setdefault(url, "" if parser in (_amo, _wemoi, _spv, _moi) else get(url))
            series = parser(text)
            if not series: raise ValueError("sin datos válidos tras parsear")
            check_series(sid, series)
            period, value = series[-1]
            prev = series[-2] if len(series) > 1 else None
            rec.update(ok=True, period=period, value=value,
                       previous_period=prev[0] if prev else None, previous_value=prev[1] if prev else None)
            with open(DATA/"history"/f"{sid}.csv", "w", newline="") as fh:
                w = csv.writer(fh); w.writerow(["period", "value"]); w.writerows(series)
        except Exception as e:                       # una fuente rota no detiene el resto
            rec["error"] = f"{type(e).__name__}: {e}"
            hp = DATA / "history" / f"{sid}.csv"                 # conservar el último dato bueno del histórico
            rows = []
            if hp.exists():
                with open(hp) as fh: rows = list(csv.reader(fh))[1:]
            if rows:
                (p1, v1), (p0, v0) = rows[-1][:2], (rows[-2][:2] if len(rows) > 1 else (None, None))
                rec.update(ok=True, stale=True, period=p1, value=float(v1), previous_period=p0,
                           previous_value=float(v0) if v0 is not None else None,
                           fetched_utc=last_ok.get(sid, {}).get("fetched_utc", rec["fetched_utc"]))
        results.append(rec)
    (DATA/"latest.json").write_text(json.dumps({"generated_utc": now, "indices": results}, indent=2, ensure_ascii=False))
    with open(DATA/"latest.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["id","name","period","value","unit","source","ok","url"])
        for r in results: w.writerow([r["id"], r["name"], r.get("period",""), r.get("value",""), r["unit"], r["source"], r["ok"], r["url"]])
    bad = [r["id"] for r in results if not r["ok"]]
    down = [r["id"] for r in results if r.get("stale")]
    print(f"{len(results)-len(bad)-len(down)}/{len(results)} fuentes OK"
          + (f"; fuente caída (se conserva el último dato): {down}" if down else "") + (f"; fallidas: {bad}" if bad else ""))
    return 1 if len(bad) == len(results) else 0

if __name__ == "__main__":
    sys.exit(main())
