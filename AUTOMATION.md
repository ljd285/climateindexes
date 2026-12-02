# Automatización de los índices climáticos — análisis

Origen: tabla `climate_indices_2026-10.xlsx` (hojas "Climate Indices" y "Data feeds").
Todas las URLs de la hoja "Data feeds" se probaron el 2026-12-02 desde un entorno con red limitada.

## Resumen
- **18 de 21 índices se automatizan hoy** con `scripts/fetch_indices.py` (Python estándar, sin dependencias) y el workflow `.github/workflows/update-indices.yml` (diario, commit de `data/`).
- Salida: `data/latest.json`, `data/latest.csv` y series completas en `data/history/<ID>.csv`.

## Estado por fuente (probado)
| Índice | URL (resumen) | Estado | Último dato | Notas |
|---|---|---|---|---|
| ONI / RONI | CPC `oni.ascii.txt`, `RONI.ascii.txt` | OK | ASO-2026: 2.51 / 2.01 | RONI es el índice oficial de NOAA ahora |
| MEI.v2 | PSL `enso/mei/data/meiv2.data` | OK | SO-2026: 2.53 | |
| SOI | CPC `data/indices/soi` | OK | Oct-2026: −1.1 | Estandarizado (CPC); **no** es la escala ×10 de BoM (−29.1) |
| IOD (DMI) | PSL `dmi.had.long.data` | OK pero retraso | May-2026 | Falta el semanal de BoM (ver bloqueos) |
| QBO | CPC `qbo.u30.index` | OK | Oct-2026: +15.9 m/s | **Confirma fase westerly** (antes ⚠) |
| NAO, AO, PNA, SAM | CPC `…ascii.table` | OK | Oct-2026 | AO/PNA ya recuperados (antes sin valor) |
| EA, EA/WR, SCAND, POL | `ftp.cpc.ncep.noaa.gov/wd52dg/data/indices/tele_index.nh` | OK vía **HTTPS** | Oct-2026 | La URL `ftp://` falla; usar `https://` |
| PDO | NCEI `ersst.v5.pdo.dat` | OK | Oct-2026: −2.20 | `99.99` = faltante |
| IPO/TPI, TNA | PSL | OK | Oct / Sep-2026 | |
| MJO | PSL `romi.cpcolr.1x.txt` (ROMI diario) | OK | 2026-11-26 | RMM de PSL termina en 2021; usar ROMI |

## Brechas (no automatizadas)
| Índice | Problema | Alternativa propuesta |
|---|---|---|
| AMO | Series de PSL (`amon.us.data`) terminan en 2023 | Calcular desde ERSSTv5/OISST (SST N. Atlántico 0–60°N detrendida) |
| SPV / SSW | NASA Ozone Watch solo ofrece gráficos/ozono; no hay U10@60N en texto | Reanálisis ERA5 (CDS API, requiere clave) o NCEP/NCAR vía PSL |
| AMOC | RAPID publica NetCDF con 1–2 años de retraso | Descarga anual de `rapid.ac.uk/data/data-download` |
| MOi | CRU `moi1.output.dat` termina en 2022 | Calcular desde SLP (ERA5) |
| WeMOi | UB: serie hasta 2019/2020; `ub.edu` no accesible | Calcular desde SLP San Fernando − Padua (ECA&D/ERA5) |
| IOD semanal / SOI BoM | `bom.gov.au` devuelve **403** a clientes automáticos | Usar PSL (mensual) o NOAA OSMC; revisar permisos de uso de BoM |

## Discrepancias detectadas con la tabla original
- **IPO**: la tabla decía "fase negativa"; PSL da **+1.28** (oct-2026). Corregir.
- **TNA**: la tabla decía "casi normal"; PSL da **+0.64** (sep-2026).
- **NAO**: la tabla citaba −1.92 (ago); el valor de ago es correcto, pero sep = +0.53 y oct = +1.19.
- **RONI**: ASO-2026 = 2.01 (no 2.5); el umbral 2.5 se refiere a OND.
- **Niño-3.4 semanal** (CPC `wksst9120.for`) disponible y no usado todavía.

## Siguientes pasos
1. Generar el `.xlsx` automáticamente desde `data/latest.json` (hoja de estado con fecha/fuente por celda).
2. Añadir ERA5 (clave CDS en GitHub Secrets) para SPV, MOi y WeMOi.
3. Alertas: abrir issue si una fuente falla 3 días seguidos.
