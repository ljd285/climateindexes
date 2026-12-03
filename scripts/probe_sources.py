#!/usr/bin/env python3
"""Sondea desde el runner de GitHub Actions las fuentes que no se pudieron probar en el entorno de desarrollo.
Escribe PROBE_REPORT.md. Solo lectura; no modifica datos."""
import time, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

UA = {"User-Agent": "climateindexes-bot/1.0 (+https://github.com/ljd285/climateindexes)"}
d = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y%m%d")
GFS = ("https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl?dir=%2Fgfs." + d + "%2F00%2Fatmos&file=gfs.t00z.pgrb2.0p25.anl"
       "&var_UGRD=on&lev_10_mb=on&subregion=&toplat=60&leftlon=0&rightlon=360&bottomlat=60")
T = [  # (índice, nombre, url, comprobación)
 ("SPV", "CDS ERA5 (portal)", "https://cds.climate.copernicus.eu/", None),
 ("SPV", "CDS API catálogo", "https://cds.climate.copernicus.eu/api/catalogue/v1/collections/reanalysis-era5-pressure-levels", "json"),
 ("SPV", "NOMADS filtro GFS", "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl", None),
 ("SPV", f"NOMADS GFS análisis {d} U10hPa 60N (GRIB2)", GFS, "grib"),
 ("SPV", "NOMADS GFS lista de días", "https://nomads.ncep.noaa.gov/pub/data/nccf/com/gfs/prod/", None),
 ("SPV", "JMA estratosfera", "https://ds.data.jma.go.jp/tcc/tcc/products/clisys/STRAT/", None),
 ("WeMOi", "UB Grup de Climatologia (WeMO)", "https://www.ub.edu/gc/en/wemo/", None),
 ("WeMOi", "UB datos WeMOi (si existe)", "https://www.ub.edu/gc/wp-content/uploads/sites/36/WeMOi.txt", None),
 ("WeMOi", "ECA&D (control, debe funcionar)", "https://knmi-ecad-assets-prd.s3.amazonaws.com/download/date_timestamp.txt", None),
 ("WeMOi", "ECA&D portal", "https://www.ecad.eu/dailydata/predefinedseries.php", None),
 ("IOD/SOI", "BoM SOI", "https://www.bom.gov.au/climate/enso/soi/", None),
 ("IOD/SOI", "BoM IOD (semanal)", "https://www.bom.gov.au/climate/enso/indices/dmi.txt", None),
 ("IOD/SOI", "BoM monitoreo SH", "https://www.bom.gov.au/climate/enso/", None),
 ("MOi", "CRU MOi (control)", "https://crudata.uea.ac.uk/cru/data/moi/", None),
 ("AMOC", "RAPID descargas", "https://rapid.ac.uk/data/data-download", None),
 ("AMOC", "RAPID datos MOC (NOC)", "https://www.bodc.ac.uk/projects/data_management/uk/rapid/", None),
]
def probe(url, kind):
    t0 = time.time()
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=45)
        b = r.read(2_000_000); st = r.status
        note = ""
        if kind == "grib": note = "GRIB2 válido" if b[:4] == b"GRIB" else "NO es GRIB: " + b[:80].decode("latin1", "replace").replace("\n", " ")
        elif kind == "json": note = "JSON" if b[:1] in (b"{", b"[") else "no JSON"
        else: note = b[:70].decode("latin1", "replace").replace("\n", " ").replace("|", "/")
        return st, len(b), round(time.time() - t0, 1), note
    except Exception as e:
        code = getattr(e, "code", "")
        return code or "ERR", 0, round(time.time() - t0, 1), (str(e)[:90]).replace("|", "/")
rows = ["# Informe de sondeo desde GitHub Actions", "", f"Generado: {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC · solo lectura", "",
        "| Índice | Fuente | HTTP | Bytes | s | Nota |", "|---|---|---|---|---|---|"]
for ix, name, url, kind in T:
    st, n, s, note = probe(url, kind)
    ok = "✅" if st == 200 else "❌"
    rows.append(f"| {ix} | {name} | {ok} {st} | {n} | {s} | {note} |"); print(rows[-1])
Path(__file__).resolve().parent.parent.joinpath("docs", "PROBE_REPORT.md").write_text("\n".join(rows) + "\n")
