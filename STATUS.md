# Estado de la automatización

Generado: 2026-12-13 · 🟢 14 automáticos · 🟡 3 calculados · 🟠 3 con retraso · 🔴 1 no automatizados

| Prioridad Europa | Índice | Nombre | Estado | Fuente | Último dato | Valor | Antigüedad | Notas / motivo |
|---|---|---|---|---|---|---|---|---|
| #1 Muy alto | NAO | Oscilación del Atlántico Norte | 🟢 Automático | NOAA CPC | 2026-11 | NAO +0.19 | 15 d |  |
| #2 Muy alto | SPV | Vórtice polar estratosférico / calentamientos súbitos | 🟡 Calculado | NOAA NCEP GFS (cálculo propio) | 2026-12-13 | SPV +39.65 | 0 d | Cálculo propio desde análisis GFS (U 10 hPa, 60°N). La serie empieza el día de activación: GFS no guarda histórico |
| #3 Alto | AO | Oscilación Ártica (Modo Anular del Norte) | 🟢 Automático | NOAA CPC | 2026-11 | AO -0.17 | 15 d |  |
| #4 Alto | EA | Patrón del Atlántico Este | 🟢 Automático | NOAA CPC | 2026-11 | EA +1.31 | 15 d |  |
| #5 Alto | SCAND | Patrón de Escandinavia | 🟢 Automático | NOAA CPC | 2026-11 | SCAND -0.79 | 15 d |  |
| #6 Alto (regional) | WeMOi | Índice de Oscilación del Mediterráneo Occidental | 🟡 Calculado | ECA&D (cálculo propio, estaciones sustitutas) | 2026-10 | WeMOi +0.72 | 46 d | Aproximado: San Fernando − Venezia (sustituta de Padova), ECA&D; corr. 0.79 con serie oficial UB |
| #7 Medio | EA/WR | Patrón Atlántico Este / Rusia Occidental | 🟢 Automático | NOAA CPC | 2026-11 | EAWR +0.71 | 15 d |  |
| #8 Medio (regional) | MOi | Índice de Oscilación del Mediterráneo | 🟠 Automático, datos retrasados | NOAA PSL NCEP/NCAR (cálculo propio, Argel−El Cairo) | 2026-02 | MOi -0.48 | 288 d | Aproximado: SLP NCEP/NCAR Argel − El Cairo normalizada (MOi1 de CRU); corr. mensual 0.97 con CRU 1991–2022. NCEP/NCAR diario termina con ~2–3 meses de retraso |
| #9 Medio | ENSO | Índice Oceánico de El Niño relativo | 🟢 Automático | NOAA CPC | 2026-10 | RONI +2.15; ONI +2.73; MEI +2.63 | 46 d |  |
| #10 Medio | QBO | Oscilación Cuasi-Bienal (viento a 30 hPa) | 🟢 Automático | NOAA CPC | 2026-11 | QBO30 +14.57 | 15 d |  |
| #11 Medio | MJO | Oscilación de Madden–Julian | 🟢 Automático | NOAA PSL | 2026-12-09 | MJO +1.23 | 4 d | ROMI diario (el RMM de PSL termina en 2021) |
| #12 Medio | AMO | Oscilación Multidecadal del Atlántico | 🟡 Calculado | NOAA PSL ERSSTv5 (cálculo propio) | 2026-11 | AMO +0.09 | 15 d | Cálculo propio (Trenberth–Shea, ERSSTv5); corr. 0.79 con serie oficial PSL |
| #13 Bajo | PNA | Patrón Pacífico–Norteamericano | 🟢 Automático | NOAA CPC | 2026-11 | PNA +2.42 | 15 d |  |
| #14 Bajo | IOD | Dipolo del Océano Índico (índice DMI) | 🟠 Automático, datos retrasados | NOAA PSL (HadISST) | 2026-05 | IOD +0.15 | 199 d | Mensual de PSL con retraso; el semanal de BoM está bloqueado (403) |
| #15 Bajo (largo plazo) | AMOC | Circulación Meridional de Retorno del Atlántico | 🔴 No automatizado | — | — | — | — | RAPID publica 1–2 años tarde (última versión: abr 2004–nov 2024, media 17.1±3.2 Sv) y solo se descarga por formulario con correo electrónico |
| #16 Bajo | TNA | Índice del Atlántico Norte Tropical | 🟠 Automático, datos retrasados | NOAA PSL | 2026-09 | TNA +0.64 | 76 d |  |
| #17 Bajo | POL | Patrón Polar/Eurasia | 🟢 Automático | NOAA CPC | 2026-11 | POL -1.53 | 15 d |  |
| #18 Bajo | PDO | Oscilación Decadal del Pacífico | 🟢 Automático | NOAA NCEI | 2026-11 | PDO -1.55 | 15 d |  |
| #19 Bajo | IPO | Oscilación Interdecadal del Pacífico (índice TPI) | 🟢 Automático | NOAA PSL | 2026-11 | IPO +1.61 | 15 d |  |
| #20 Bajo | SOI | Índice de Oscilación del Sur | 🟢 Automático | NOAA CPC | 2026-11 | SOI -1.10 | 15 d | Escala CPC estandarizada; BoM (×10) bloquea clientes automáticos (403) |
| #21 Mínimo | SAM | Modo Anular del Sur (Oscilación Antártica) | 🟢 Automático | NOAA CPC | 2026-11 | SAM +0.99 | 15 d |  |

Orden: importancia relativa sobre Europa (criterio cualitativo, ver `data/index_info.json`); los índices sin datos o desactualizados se mantienen en su posición.

Antigüedad = días desde el final del periodo del último dato hasta la fecha de generación.
Se marca 🟠 si supera 75 días. Los valores completos están en `data/latest.csv`.
