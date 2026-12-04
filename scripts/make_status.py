#!/usr/bin/env python3
"""Genera STATUS.md y data/status.csv: estado de automatización de cada índice.
Se calcula a partir de data/latest.json (resultado real de la última ejecución)."""
import csv, json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
latest = {r["id"]: r for r in json.loads((ROOT/"data/latest.json").read_text())["indices"]}
gen = json.loads((ROOT/"data/latest.json").read_text())["generated_utc"][:10]
today = date.fromisoformat(gen)

# índice de la tabla original -> ids técnicos que lo alimentan
MAP = [
 ("ENSO",  ["RONI","ONI","MEI"], None),
 ("SOI",   ["SOI"], "Escala CPC estandarizada; BoM (×10) bloquea clientes automáticos (403)"),
 ("QBO",   ["QBO30"], None),
 ("IOD",   ["IOD"], "Mensual de PSL con retraso; el semanal de BoM está bloqueado (403)"),
 ("MJO",   ["MJO"], "ROMI diario (el RMM de PSL termina en 2021)"),
 ("NAO",   ["NAO"], None),
 ("AO",    ["AO"], None),
 ("EA",    ["EA"], None),
 ("EA/WR", ["EAWR"], None),
 ("SCAND", ["SCAND"], None),
 ("POL",   ["POL"], None),
 ("PNA",   ["PNA"], None),
 ("PDO",   ["PDO"], None),
 ("IPO",   ["IPO"], None),
 ("AMO",   ["AMO"], "Cálculo propio (Trenberth–Shea, ERSSTv5); corr. 0.79 con serie oficial PSL"),
 ("SPV",   ["SPV"], "Cálculo propio desde análisis GFS (U 10 hPa, 60°N). La serie empieza el día de activación: GFS no guarda histórico"),
 ("WeMOi", ["WeMOi"], "Aproximado: San Fernando − Venezia (sustituta de Padova), ECA&D; corr. 0.79 con serie oficial UB"),
 ("MOi",   ["MOi"], "Aproximado: SLP NCEP/NCAR Argel − El Cairo normalizada (MOi1 de CRU); corr. mensual 0.97 con CRU 1991–2022. NCEP/NCAR diario termina con ~2–3 meses de retraso"),
 ("TNA",   ["TNA"], None),
 ("SAM",   ["SAM"], None),
]
MANUAL = [  # no automatizables hoy: (índice, motivo, siguiente paso)
 ("AMOC",    "RAPID publica 1–2 años tarde (última versión: abr 2004–nov 2024, media 17.1±3.2 Sv) y solo se descarga por formulario con correo electrónico", "Necesita un correo autorizado por el titular del repo para pedir el NetCDF; mostrar fecha del último dato"),
]
INFO = json.loads((ROOT/"data/index_info.json").read_text())
KEY = {"ENSO":"RONI","QBO":"QBO30","EA/WR":"EAWR"}      # fila de la tabla -> clave de index_info.json
STALE_DAYS = 75

def period_end(p):
    p = p[:10]
    y, m = int(p[:4]), int(p[5:7]); d = int(p[8:10]) if len(p) == 10 else 28
    return date(y, m, min(d, 28))

rows = []
for name, ids, note in MAP:
    recs = [latest[i] for i in ids if i in latest]
    ok = [r for r in recs if r["ok"]]
    if not ok:
        rows.append([name, "🔴 Fallo", "", "", "", "", "Error en la última ejecución", ""]); continue
    r = ok[0]
    lag = (today - period_end(r["period"])).days
    st = "🟡 Calculado" if "propio" in r["source"] else "🟢 Automático"
    if lag > STALE_DAYS: st = "🟠 Automático, datos retrasados"
    if r.get("stale"): st = "🟠 Fuente caída (último dato conservado)"; note = f"Fuente no disponible en la última ejecución: {r['error'][:80]}"
    vals = "; ".join(f'{x["id"]} {x["value"]:+.2f}' for x in ok)
    rows.append([name, st, r["source"], r["period"], vals, f"{lag} d", note or "", r["url"]])
for name, why, nxt in MANUAL:
    rows.append([name, "🔴 No automatizado", "—", "—", "—", "—", why, nxt])

def pre(r):
    i = INFO[KEY.get(r[0], r[0])]
    return [f'#{i["rank"]} {i["impact"]}', r[0], i["name"]] + r[1:], i["rank"]
rows = [x for x, _ in sorted((pre(r) for r in rows), key=lambda t: t[1])]
hdr = ["Prioridad Europa", "Índice", "Nombre", "Estado", "Fuente", "Último dato", "Valor", "Antigüedad", "Notas / motivo", "URL o siguiente paso"]
with open(ROOT/"data/status.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
n = lambda s: sum(1 for r in rows if r[3].startswith(s))
md = ["# Estado de la automatización", "",
      f"Generado: {gen} · 🟢 {n('🟢')} automáticos · 🟡 {n('🟡')} calculados · 🟠 {n('🟠')} con retraso · 🔴 {n('🔴')} no automatizados", "",
      "| " + " | ".join(hdr[:9]) + " |", "|" + "---|" * 9]
for r in rows: md.append("| " + " | ".join(str(c).replace("|", "/") for c in r[:9]) + " |")
md += ["", "Orden: importancia relativa sobre Europa (criterio cualitativo, ver `data/index_info.json`); los índices sin datos o desactualizados se mantienen en su posición.", "", "Antigüedad = días desde el final del periodo del último dato hasta la fecha de generación.",
       f"Se marca 🟠 si supera {STALE_DAYS} días. Los valores completos están en `data/latest.csv`."]
(ROOT/"STATUS.md").write_text("\n".join(md) + "\n")
print("\n".join(md[:9]))
