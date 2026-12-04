# climateindexes

Seguimiento automático de 21 índices climáticos y de circulación atmosférica (ENSO, NAO, QBO, vórtice polar, PDO, WeMOi…),
ordenados por su importancia sobre Europa, con visor web y tabla Excel descargable.

- **Visor**: https://ljd285.github.io/climateindexes/ (tarjetas, gráficos rojo/azul, explicación de cada índice)
- **Estado de la automatización**: [STATUS.md](STATUS.md) (se regenera en cada ejecución)
- **Excel**: [`output/`](output/) → `climate_indices_AAAA-MM.xlsx` (hojas: *Climate Indices*, *Automation status*, *Recent values*, *Data feeds*)
- **Datos**: [`data/latest.csv`](data/latest.csv) y [`data/latest.json`](data/latest.json) (último valor), [`data/history/`](data/history/) (series completas)

## Cómo funciona
Un workflow de GitHub Actions (`update-indices.yml`, a diario 06:17 UTC) ejecuta:

```
scripts/fetch_indices.py → data/latest.* y data/history/*.csv   (descarga + cálculos propios)
scripts/make_status.py   → STATUS.md y data/status.csv
scripts/build_xlsx.py    → output/climate_indices_AAAA-MM.xlsx
```
y hace commit de los cambios. `index.html` (GitHub Pages) lee esos ficheros directamente: no hay servidor ni base de datos.

| Tipo | Índices |
|---|---|
| 🟢 Directos (NOAA CPC/PSL/NCEI) | ENSO (RONI, ONI, MEI), SOI, QBO, NAO, AO, EA, EA/WR, SCAND, POL, PNA, PDO, IPO, TNA, SAM, MJO, IOD (con retraso) |
| 🟡 Calculados aquí | **AMO** (desde ERSSTv5), **WeMOi aproximado** (estaciones ECA&D), **MOi aproximado** (SLP NCEP/NCAR, r=0,97 con CRU), **Vórtice polar** (análisis GFS, con climatología 1991–2020) |
| 🔴 Sin automatizar | AMOC (ver [docs/PLAN_MANUALES.md](docs/PLAN_MANUALES.md)) |

Si una fuente cae, se conserva su último dato y se marca «Fuente caída». Si una serie llega truncada o retrocede, no sobrescribe el histórico.

## Uso local
```bash
python3 scripts/fetch_indices.py          # solo librería estándar
pip install -r requirements.txt           # openpyxl (Excel) y pygrib (vórtice polar)
python3 scripts/make_status.py && python3 scripts/build_xlsx.py
python3 -m unittest discover -s tests -v  # pruebas sin red
python3 -m http.server                    # visor en http://localhost:8000
```

## Calidad de los datos: léelo antes de citar un valor
- **Aproximados**: el WeMOi usa Venezia como sustituta de Padova (r≈0,79 con la serie oficial de la UB, 2010–2020) y llega con ~1 mes de retraso. El AMO es un cálculo propio (r≈0,79 con la serie de NOAA PSL).
- **Vórtice polar**: la serie empieza el día de activación (GFS solo guarda ~10 días). La climatología viene de otro reanálisis (NCEP/NCAR), y pueden diferir unos m/s.
- **IOD**: el mensual de PSL va con meses de retraso; el semanal de BoM bloquea clientes automáticos (403).
- **Orden por importancia en Europa**: criterio cualitativo editable en [`data/index_info.json`](data/index_info.json).
- Los textos explicativos son una redacción propia basada en la tabla original y en definiciones estándar; conviene que los revise alguien con criterio climatológico.

## Fuentes y atribución
NOAA CPC, PSL y NCEI (datos públicos) · NOAA NCEP GFS · reanálisis NCEP/NCAR (Kalnay et al. 1996, BAMS 77) ·
**ECA&D** (uso no comercial; citar Klein Tank et al. 2002, Int. J. Climatol. 22, 1441–1453) · CRU/UEA · Universitat de Barcelona (definición del WeMOi).
Este repositorio no declara aún ninguna licencia propia.

## Documentación
[docs/AUTOMATION.md](docs/AUTOMATION.md) (fuentes y decisiones) · [docs/VIEWER.md](docs/VIEWER.md) (visor) ·
[docs/PLAN_MANUALES.md](docs/PLAN_MANUALES.md) (índices pendientes y registro de pruebas) · [docs/PROBE_REPORT.md](docs/PROBE_REPORT.md) (sondeo de fuentes desde GitHub, 2026-12-02)
