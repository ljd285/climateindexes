#!/usr/bin/env python3
"""Genera el Excel final a partir de templates/climate_indices_base.xlsx + data/*.
Requiere: pip install openpyxl. Salida: output/climate_indices_<AAAA-MM>.xlsx"""
import csv, json
from copy import copy
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
J = json.loads((ROOT/"data/latest.json").read_text())
L = {r["id"]: r for r in J["indices"]}
GEN = J["generated_utc"][:10]
WARM, COLD, NEUT, GREY = "FCE4D6", "DDEBF7", "E2EFDA", "EDEDED"

def sgn(v, t=0.5, pos="POSITIVE", neg="NEGATIVE"):
    return (pos, WARM) if v >= t else (neg, COLD) if v <= -t else ("NEUTRAL", NEUT)

def label(key, ids):
    v = {i: L[i]["value"] for i in ids if i in L and L[i]["ok"]}
    if key == "ENSO":
        x = v.get("RONI", v.get("ONI"))
        if x is None: return "", GREY
        if x >= 0.5:
            s = "VERY STRONG" if x >= 2 else "STRONG" if x >= 1.5 else "MODERATE" if x >= 1 else "WEAK"
            return f"EL NIÑO – {s}", WARM
        return ("LA NIÑA", COLD) if x <= -0.5 else ("NEUTRAL", NEUT)
    x = next(iter(v.values()), None)
    if x is None: return "", GREY
    if key == "SOI": return ("EL NIÑO-TYPE (negative)", WARM) if x <= -1 else ("LA NIÑA-TYPE (positive)", COLD) if x >= 1 else ("NEUTRAL", NEUT)
    if key == "SPV": return ("WESTERLY (vortex intact)", WARM) if x > 0 else ("EASTERLY (reversal if Nov–Mar = SSW; normal in summer)", COLD)
    if key == "QBO": return ("WESTERLY (QBO-W)", NEUT) if x > 0 else ("EASTERLY (QBO-E)", COLD)
    if key == "IOD (DMI)": return sgn(x, 0.4, "POSITIVE IOD", "NEGATIVE IOD")
    if key == "MJO": return ("ACTIVE (amp > 1)", WARM) if x > 1 else ("WEAK / inactive (amp < 1)", NEUT)
    return sgn(x)

# fila del Excel (por prefijo del acrónimo) -> ids técnicos
MAP = {"ENSO": ["RONI","ONI","MEI"], "SOI": ["SOI"], "QBO": ["QBO30"], "IOD": ["IOD"], "MJO": ["MJO"],
       "NAO": ["NAO"], "AO": ["AO"], "EA/WR": ["EAWR"], "EA": ["EA"], "SCAND": ["SCAND"], "POL": ["POL"],
       "PNA": ["PNA"], "PDO": ["PDO"], "IPO": ["IPO"], "AMO": ["AMO"], "WeMOi": ["WeMOi"], "MOi": ["MOi"], "SPV": ["SPV"], "TNA": ["TNA"], "SAM": ["SAM"]}
def ids_for(acr):
    a = acr.split(" (")[0].split(" /")[0].strip()
    return a, MAP.get(a) or MAP.get(acr.split()[0])

wb = openpyxl.load_workbook(ROOT/"templates/climate_indices_base.xlsx")
ws = wb["Climate Indices"]
ws["A2"] = (f"Status updated automatically {GEN} from NOAA CPC/PSL/NCEI (see 'Automation status'). Descriptive columns compiled "
            "7 Oct 2026 from NOAA, BoM, WMO, CRU/UEA and peer-reviewed literature. ⚠ rows are NOT automated: the status text is the original manual value.")
ws["E4"], ws["F4"] = "Current status / value (automated)", "Status source, period & fetch date"
for r in range(5, 26):
    acr = str(ws.cell(r, 1).value)
    key, ids = ids_for(acr)
    recs = [L[i] for i in (ids or []) if i in L and L[i]["ok"]]
    if recs:
        lab, col = label(key if key in ("ENSO","SOI","QBO","IOD (DMI)","MJO") else acr.split()[0], ids)
        vals = "; ".join(f'{x["id"]} {x["value"]:+.2f} {x["unit"].replace("índice","index").replace("amplitud","amplitude")} ({x["period"]})' for x in recs)
        note = (" Computed from ERSSTv5 (Trenberth–Shea); not the official PSL series." if "AMO" in ids else
                " APPROXIMATE: San Fernando minus Venezia (substitute for Padova) from ECA&D; r≈0.79 vs official UB series. ECA&D: non-commercial use, cite Klein Tank et al. 2002." if "WeMOi" in ids else
                " APPROXIMATE: Algiers minus Cairo SLP from NCEP/NCAR reanalysis (CRU MOi1 definition); monthly r≈0.97 vs CRU 1991-2022; reanalysis lags 2-3 months." if "MOi" in ids else
                " Computed from NOAA GFS analyses (U 10 hPa, 60°N); series starts at activation date (GFS keeps ~10 days). Negative values are normal in summer." if "SPV" in ids else "")
        from datetime import date
        pe = recs[0]["period"]; age = (date.fromisoformat(GEN) - date(int(pe[:4]), int(pe[5:7]), 28)).days
        if age > 75:
            lab, col = f"⚠ STALE – data only to {pe}; do not read as current", GREY
        if "SPV" in ids:                                   # anomalía frente a la climatología 1991-2020
            cp = ROOT / "data/climatology/SPV_u10_60n_1991-2020.csv"
            if cp.exists():
                with open(cp) as cf: crow = {c["mmdd"]: c for c in csv.DictReader(cf)}.get(pe[5:10] if len(pe) == 10 else "")
                if crow:
                    v0 = recs[0]["value"]
                    note += (f" Anomaly vs 1991–2020 mean for this day: {v0 - float(crow['mean']):+.1f} m/s "
                             f"(mean {float(crow['mean']):.1f}; normal range p10–p90: {float(crow['p10']):.1f} to {float(crow['p90']):.1f}; NCEP/NCAR reanalysis).")
        ws.cell(r, 5).value = f"{lab}\n{vals}{note}" if lab else vals
        ws.cell(r, 6).value = f'{recs[0]["source"]}; data to {recs[0]["period"]}; fetched {GEN}'
        ws.cell(r, 5).fill = PatternFill("solid", fgColor=col)
    else:
        old = ws.cell(r, 5).value or ""
        ws.cell(r, 5).value = f"⚠ NOT AUTOMATED – manual value (7 Oct 2026):\n{old}"
        ws.cell(r, 5).fill = PatternFill("solid", fgColor=GREY)
    ws.cell(r, 5).alignment = Alignment(wrap_text=True, vertical="top")

# ---- Ordenar hoja principal por importancia sobre Europa + columna K ----
INFO = json.loads((ROOT/"data/index_info.json").read_text())
IMPACT_EN = {"Muy alto": "Very high", "Alto": "High", "Medio": "Medium", "Bajo": "Low", "Mínimo": "Minimal"}
KEYMAP = {"ENSO":"RONI","SOI":"SOI","QBO":"QBO30","IOD":"IOD","MJO":"MJO","NAO":"NAO","AO":"AO","SPV":"SPV","EA":"EA",
          "EA/WR":"EAWR","SCAND":"SCAND","POL":"POL","PNA":"PNA","PDO":"PDO","IPO":"IPO","AMO":"AMO","AMOC":"AMOC","TNA":"TNA",
          "SAM":"SAM","MOi":"MOi","WeMOi":"WeMOi"}
def rowkey(r):
    a = str(ws.cell(r, 1).value); a = a.split(" (")[0].split(" /")[0].strip()
    return KEYMAP.get(a) or KEYMAP[a.split()[0]]
snap = []
for r in range(5, 26):
    snap.append((INFO[rowkey(r)]["rank"], INFO[rowkey(r)],
                 [(ws.cell(r, c).value, copy(ws.cell(r, c)._style)) for c in range(1, 11)], ws.row_dimensions[r].height))
snap.sort(key=lambda t: t[0])
ws.cell(4, 11).value = "Europe priority"; ws.cell(4, 11)._style = copy(ws.cell(4, 10)._style)
ws.column_dimensions["K"].width = 20
for r, (rank, info, cells, h) in zip(range(5, 26), snap):
    for c, (v, sty) in enumerate(cells, 1):
        ws.cell(r, c).value = v; ws.cell(r, c)._style = sty
    ws.row_dimensions[r].height = h
    k = ws.cell(r, 11); k._style = copy(cells[9][1]); k.value = f'#{int(rank)} – {IMPACT_EN.get(info["impact"].split(" (")[0], info["impact"])}{" (" + info["impact"].split(" (")[1].replace("largo plazo)", "long term)") if " (" in info["impact"] else ""}'
    k.alignment = Alignment(wrap_text=True, vertical="top")
ws.auto_filter.ref = "A4:K25"
ws["A2"] = ws["A2"].value + " Rows are sorted by relative importance over Europe (qualitative criterion, see data/index_info.json)."

# ---- Hoja: Automation status ----
st = wb.create_sheet("Automation status", 1)
with open(ROOT/"data/status.csv", encoding="utf-8") as _f: rows = list(csv.reader(_f))
hdr_fill = PatternFill("solid", fgColor="1F3864")
for i, row in enumerate(rows, 1):
    for j, v in enumerate(row, 1):
        c = st.cell(i, j, v); c.alignment = Alignment(wrap_text=True, vertical="top")
        if i == 1: c.font, c.fill = Font(bold=True, color="FFFFFF"), hdr_fill
    if i > 1:
        k = row[3]
        st.cell(i, 4).fill = PatternFill("solid", fgColor=("E2EFDA" if k.startswith("🟢") else "FFF2CC" if k.startswith(("🟡","🟠")) else "F8CBAD"))
for j, w in enumerate([18, 12, 34, 26, 30, 12, 34, 12, 60, 60], 1): st.column_dimensions[get_column_letter(j)].width = w
st.freeze_panes = "B2"; st.auto_filter.ref = st.dimensions

# ---- Hoja: Recent values (últimos 24 meses) ----
rv = wb.create_sheet("Recent values", 2)
hist = {}
for p in sorted((ROOT/"data/history").glob("*.csv")):
    if p.name.startswith("_") or p.stem == "MJO": continue
    with open(p) as _f: d = {r["period"]: float(r["value"]) for r in csv.DictReader(_f)}
    hist[p.stem] = d
months = sorted({m for d in hist.values() for m in d})[-24:]
rv.cell(1, 1, "Index")
for j, m in enumerate(months, 2): rv.cell(1, j, m)
for i, (k, d) in enumerate(sorted(hist.items()), 2):
    rv.cell(i, 1, k)
    for j, m in enumerate(months, 2):
        if m in d: rv.cell(i, j, d[m]).number_format = "0.00"
for c in rv[1]: c.font, c.fill = Font(bold=True, color="FFFFFF"), hdr_fill
rv.column_dimensions["A"].width = 12; rv.freeze_panes = "B2"
from openpyxl.formatting.rule import ColorScaleRule
rv.conditional_formatting.add(f"B2:{get_column_letter(len(months)+1)}{len(hist)+1}",
    ColorScaleRule(start_type="num", start_value=-2.5, start_color="5B9BD5", mid_type="num", mid_value=0, mid_color="FFFFFF", end_type="num", end_value=2.5, end_color="ED7D31"))
rv.cell(len(hist)+3, 1, "Source: data/history/*.csv (mixed units: indices in °C or standardized; QBO in m/s so colour scale is only indicative for it). MJO is daily and omitted.")

# ---- Hoja: Data feeds (resultado real del último chequeo) ----
df = wb["Data feeds"]
df["D1"] = "Link status"
for r in range(2, df.max_row + 1): df.cell(r, 4).value = None
r = 2
for x in J["indices"]:
    df.cell(r, 1, x["id"] + " – " + x["name"]); df.cell(r, 2, x["url"]); df.cell(r, 3, x["source"])
    df.cell(r, 4, f'{"STALE – source down, last good value kept: " + x.get("error","")[:60] if x.get("stale") else "OK" if x["ok"] else "FAILED: " + x.get("error","")} – tested {GEN}'); r += 1

out = ROOT/"output"; out.mkdir(exist_ok=True)
f = out/f"climate_indices_{GEN[:7]}.xlsx"; wb.save(f); print("escrito", f)
