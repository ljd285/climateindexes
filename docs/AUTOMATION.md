# Automatización: fuentes y decisiones

Origen: tabla `climate_indices_2026-10.xlsx` (hojas *Climate Indices* y *Data feeds*), conservada como plantilla en `templates/climate_indices_base.xlsx`.
Estado vivo: [../STATUS.md](../STATUS.md). Descripción general: [../README.md](../README.md).

## Fuentes (comprobadas el 2026-12-02/03)
| Índice | Fuente | Último dato | Notas |
|---|---|---|---|
| ONI, RONI | CPC `oni.ascii.txt`, `RONI.ascii.txt` | trimestre ASO-2026 | RONI es el índice oficial de NOAA; periodo = mes central |
| MEI.v2 | PSL `enso/mei/data/meiv2.data` | bimestre SO-2026 | |
| SOI | CPC `data/indices/soi` (bloque estandarizado) | oct-2026 | No es la escala ×10 de BoM |
| IOD (DMI) | PSL `dmi.had.long.data` | **may-2026** | Retraso real de la fuente; BoM semanal bloqueado (403, también desde GitHub) |
| QBO | CPC `qbo.u30.index` | mensual | |
| NAO, AO, PNA, SAM | CPC `…ascii.table` | mensual | |
| EA, EA/WR, SCAND, POL | `ftp.cpc.ncep.noaa.gov/wd52dg/data/indices/tele_index.nh` (**por HTTPS**) | mensual | La URL `ftp://` no funciona |
| PDO | NCEI `ersst.v5.pdo.dat` | mensual | Cayó con 503 el 2-3 dic; se conservó el último dato |
| IPO/TPI, TNA | PSL | mensual | |
| MJO | PSL `romi.cpcolr.1x.txt` (ROMI diario) | diario | El RMM de PSL termina en 2021; se guardan 2 años |
| **AMO** | Cálculo propio desde ERSSTv5 (PSL, OPeNDAP), Trenberth–Shea, base 1991–2020 | mensual | r=0,79 con la serie oficial de PSL; caché incremental |
| **WeMOi** | Cálculo propio: San Fernando − Venezia (ECA&D, zip leído por rango HTTP) | mensual, ~1 mes de retraso | **Aproximado** (r=0,79 con UB 2010–2020). Padova en ECA&D termina en 1997 |
| **Vórtice polar** | Cálculo propio: U 10 hPa, 60°N, análisis GFS (NOMADS, GRIB2 con `pygrib`) | diario | Sin histórico previo; climatología 1991–2020 en `data/climatology/` |

| **MOi** | Cálculo propio: SLP diaria NCEP/NCAR (PSL OPeNDAP), Argel − El Cairo normalizada | mensual, 2–3 meses de retraso | **Aproximado** (r mensual 0,97 con CRU 1991–2022) |

Sin automatizar: **AMOC** (RAPID: solo NetCDF por formulario con correo; serie hasta nov-2024). Detalle en [PLAN_MANUALES.md](PLAN_MANUALES.md).

## Decisiones de diseño
- **Todo estático**: datos versionados en git, visor en GitHub Pages. Un commit diario deja el historial auditable.
- **Un fallo no detiene el resto**; si una fuente cae se conserva su último dato (`stale`); si una serie llega truncada (<90 % de lo guardado) o retrocede, se rechaza.
- **Cálculos propios etiquetados** como «Calculado/Aproximado» en visor, Excel y STATUS, con su correlación frente a la serie oficial cuando existe.
- **Orden por importancia en Europa**: criterio cualitativo basado en los efectos de la tabla original (`data/index_info.json`).
- Pruebas sin red en `tests/`; CI en `.github/workflows/ci.yml`.

## Discrepancias detectadas respecto a la tabla original (2026-12-02)
- **IPO**: la tabla decía fase negativa; PSL daba **+1,28** (oct-2026).
- **TNA**: decía «casi normal»; PSL daba **+0,64** (sep-2026).
- **NAO**: el −1,92 de agosto es correcto; sep = +0,53 y oct = +1,19.
- **RONI**: ASO-2026 = 2,01 (el umbral 2,5 de la tabla se refiere a OND).
- **QBO**: el valor del CPC confirma la fase westerly que estaba marcada ⚠.

## Excel
`scripts/build_xlsx.py` parte de la plantilla: conserva las columnas descriptivas, sustituye el estado por el valor automático, ordena las filas por importancia en Europa y añade las hojas *Automation status*, *Recent values* y *Data feeds*.
