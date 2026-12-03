# Estado de la automatización

Generado: 2026-12-03 · 🟢 14 automáticos · 🟡 3 calculados · 🟠 2 con retraso · 🔴 2 no automatizados

| Prioridad Europa | Índice | Nombre | Estado | Fuente | Último dato | Valor | Antigüedad | Notas / motivo |
|---|---|---|---|---|---|---|---|---|
| #1 Muy alto | NAO | Oscilación del Atlántico Norte | 🟢 Automático | NOAA CPC | 2026-10 | NAO +1.19 | 36 d |  |
| #2 Muy alto | SPV | Vórtice polar estratosférico / calentamientos súbitos | 🟡 Calculado | NOAA NCEP GFS (cálculo propio) | 2026-12-02 | SPV +32.11 | 1 d | Cálculo propio desde análisis GFS (U 10 hPa, 60°N). La serie empieza el día de activación: GFS no guarda histórico |
| #3 Alto | AO | Oscilación Ártica (Modo Anular del Norte) | 🟢 Automático | NOAA CPC | 2026-10 | AO +1.29 | 36 d |  |
| #4 Alto | EA | Patrón del Atlántico Este | 🟢 Automático | NOAA CPC | 2026-10 | EA +1.21 | 36 d |  |
| #5 Alto | SCAND | Patrón de Escandinavia | 🟢 Automático | NOAA CPC | 2026-10 | SCAND +0.02 | 36 d |  |
| #6 Alto (regional) | WeMOi | Índice de Oscilación del Mediterráneo Occidental | 🟡 Calculado | ECA&D (cálculo propio, estaciones sustitutas) | 2026-10 | WeMOi +0.72 | 36 d | Aproximado: San Fernando − Venezia (sustituta de Padova), ECA&D; corr. 0.79 con serie oficial UB |
| #7 Medio | EA/WR | Patrón Atlántico Este / Rusia Occidental | 🟢 Automático | NOAA CPC | 2026-10 | EAWR -1.74 | 36 d |  |
| #8 Medio (regional) | MOi | Índice de Oscilación del Mediterráneo | 🔴 No automatizado | — | — | — | — | Serie CRU/UEA termina en 2022; sin producto en tiempo casi real |
| #9 Medio | ENSO | Índice Oceánico de El Niño relativo | 🟢 Automático | NOAA CPC | 2026-09 | RONI +2.01; ONI +2.51; MEI +2.53 | 66 d |  |
| #10 Medio | QBO | Oscilación Cuasi-Bienal (viento a 30 hPa) | 🟢 Automático | NOAA CPC | 2026-11 | QBO30 +14.57 | 5 d |  |
| #11 Medio | MJO | Oscilación de Madden–Julian | 🟢 Automático | NOAA PSL | 2026-11-27 | MJO +0.59 | 6 d | ROMI diario (el RMM de PSL termina en 2021) |
| #12 Medio | AMO | Oscilación Multidecadal del Atlántico | 🟡 Calculado | NOAA PSL ERSSTv5 (cálculo propio) | 2026-10 | AMO +0.01 | 36 d | Cálculo propio (Trenberth–Shea, ERSSTv5); corr. 0.79 con serie oficial PSL |
| #13 Bajo | PNA | Patrón Pacífico–Norteamericano | 🟢 Automático | NOAA CPC | 2026-10 | PNA +0.28 | 36 d |  |
| #14 Bajo | IOD | Dipolo del Océano Índico (índice DMI) | 🟠 Automático, datos retrasados | NOAA PSL (HadISST) | 2026-05 | IOD +0.15 | 189 d | Mensual de PSL con retraso; el semanal de BoM está bloqueado (403) |
| #15 Bajo (largo plazo) | AMOC | Circulación Meridional de Retorno del Atlántico | 🔴 No automatizado | — | — | — | — | RAPID publica NetCDF con 1–2 años de retraso (no existe valor actual) |
| #16 Bajo | TNA | Índice del Atlántico Norte Tropical | 🟢 Automático | NOAA PSL | 2026-09 | TNA +0.64 | 66 d |  |
| #17 Bajo | POL | Patrón Polar/Eurasia | 🟢 Automático | NOAA CPC | 2026-10 | POL -0.42 | 36 d |  |
| #18 Bajo | PDO | Oscilación Decadal del Pacífico | 🟠 Fuente caída (último dato conservado) | NOAA NCEI | 2026-10 | PDO -2.20 | 36 d | Fuente no disponible en la última ejecución: HTTPError: HTTP Error 503: Service Unavailable |
| #19 Bajo | IPO | Oscilación Interdecadal del Pacífico (índice TPI) | 🟢 Automático | NOAA PSL | 2026-10 | IPO +1.28 | 36 d |  |
| #20 Bajo | SOI | Índice de Oscilación del Sur | 🟢 Automático | NOAA CPC | 2026-11 | SOI -1.10 | 5 d | Escala CPC estandarizada; BoM (×10) bloquea clientes automáticos (403) |
| #21 Mínimo | SAM | Modo Anular del Sur (Oscilación Antártica) | 🟢 Automático | NOAA CPC | 2026-10 | SAM +0.36 | 36 d |  |

Orden: importancia relativa sobre Europa (criterio cualitativo, ver `data/index_info.json`); los índices sin datos o desactualizados se mantienen en su posición.

Antigüedad = días desde el final del periodo del último dato hasta la fecha de generación.
Se marca 🟠 si supera 75 días. Los valores completos están en `data/latest.csv`.
