# Plan y registro: índices que no eran automatizables

> **Estado actual (2026-12-03)**: WeMOi (aproximado) y vórtice polar **ya están implementados**. Pendientes: **MOi** y **AMOC**. Este documento conserva el razonamiento y las pruebas; las secciones «Actualización» al final son lo más reciente.

Pruebas hechas el 2026-12-02 **desde un entorno con red limitada**. Importante: el runner de GitHub Actions tiene internet abierto,
así que varias fuentes que aquí aparecen bloqueadas (ub.edu, CDS, NOMADS, BoM…) pueden funcionar allí. Eso se comprueba con el Paso 0.

## Resultados por índice
| Índice | Mejor vía | Verificado | Precisión esperada | Esfuerzo |
|---|---|---|---|---|
| **WeMOi** | Presión diaria de estaciones en ECA&D (zip en S3, lectura parcial por rango HTTP) | **Sí**: accesible; datos hasta 2026-10-31 (archivo del 11-nov) | **Aproximada** (r≈0,78 con la serie oficial) | Bajo–medio |
| **SPV/SSW** | U10 a 60°N: (a) ERA5T vía CDS, o (b) GFS en NOMADS (GRIB2, sin clave) | **No** (hosts bloqueados aquí) | Alta (variable estándar de reanálisis/análisis) | Medio |
| **MOi** | SLP en rejilla (GFS/ERA5) en los puntos de Argel y El Cairo | **No** | Aproximada | Medio–alto |
| **AMOC** | Sin valor actual posible; publicar «último dato publicado» con su fecha | Sí (RAPID publica con 1–2 años de retraso) | — | Bajo |

## WeMOi — lo que se comprobó
- Definición: presión estandarizada de San Fernando menos Padua (Martín-Vide y López-Bustins, Univ. de Barcelona).
- ECA&D tiene **San Fernando (id 27397)**, pero solo desde 2005. **Padova (id 380) termina en nov-1997**, por lo que no sirve para el valor actual.
- Sustitutos cercanos en ECA&D: **Venezia Cavanis (27840, 2010→oct-2026)** y **Teolo (27781, 2010→jul-2026)**.
- Contraste con la serie oficial de la UB (2010–2019, medias mensuales, estandarizando por mes): **r = 0,78 con Venezia** y **0,77 con Teolo**; desviación típica 1,02 frente a 1,08 oficial; pendiente 0,81.
- Conclusión: sirve como **estimación**, no como índice oficial. Debe etiquetarse «aproximado (estaciones sustitutas)». La base de estandarización (solo ~10 años) es corta.
- Cadencia: ECA&D se regenera aproximadamente una vez al mes, así que el dato llegaría con semanas de retraso. No sirve para seguimiento diario.
- Licencia: ECA&D es de uso no comercial y exige citar. Hay que mostrar la atribución en el visor.
- Si se encontrara la serie reciente de Padova (p. ej. desde el runner, UB o AEMET), se sustituiría y el cálculo sería el oficial.

## Vórtice polar (U10@60°N)
- Los reanálisis NCEP/NCAR y R2 de PSL no están al día (feb–mar 2026) y NASA/CPC solo publican gráficos.
- **ERA5T (CDS)**: ~5 días de retraso; requiere cuenta gratuita y clave en *GitHub Secrets*; usa `cdsapi`.
- **GFS (NOMADS)**: análisis diario sin clave, filtrado a 10 hPa/60°N; hay que decodificar GRIB2 (`pip install` de una librería en el workflow). No guarda histórico: se acumula día a día desde que se active.
- Recomendación: empezar por GFS (sin clave); si falla, ERA5T.

## MOi
- Argel, El Cairo, Gibraltar y Lod **no están en ECA&D**, y la serie de CRU termina en 2022.
- Única vía realista: SLP en rejilla (GFS/ERA5) en esos puntos, estandarizada con la climatología de CRU. Sería otra aproximación, con menos fiabilidad que el resto. Prioridad baja.

## Orden propuesto
0. **Probe** (1 ejecución manual de un workflow): comprobar desde el runner `cds.climate.copernicus.eu`, `nomads.ncep.noaa.gov`, `www.ub.edu/gc` y `bom.gov.au`. Define qué es viable sin gastar más tiempo.
1. **WeMOi aproximado** (ECA&D, Venezia): único con vía ya probada. Etiquetado como aproximado y con atribución.
2. **SPV** (GFS o ERA5T según el probe).
3. **AMOC**: mostrar último dato publicado con fecha.
4. **MOi**: solo si el probe y el tiempo lo justifican.

## Riesgos
- Estaciones sustitutas con huecos o cambios de equipo; el valor puede diferir del oficial en meses concretos.
- Dependencia de GRIB2/CDS: más complejidad y un secreto que mantener.
- Que el visor muestre como si fueran oficiales valores aproximados: se evita con la insignia «Calculado/aproximado» ya existente.

## Actualización 2026-12-02: WeMOi aproximado implementado
- `scripts/derived_wemoi.py`: San Fernando − Venezia Cavanis (ECA&D), estandarizado por mes con base 2010–2019. Lectura por rango HTTP del zip, sin bajar los 253 MB.
- Validación contra la serie oficial de la UB (126 meses, 2010–2020): **r = 0,79**; el signo coincide en el 82 % de los meses.
- Último valor: oct-2026 = +0,72 (aprox.). Aparece como «Aproximado» en el visor y con aviso en el Excel.
- Workflow `Probe sources` (manual) → escribe [PROBE_REPORT.md](PROBE_REPORT.md) con lo que responde cada fuente desde GitHub Actions.

## Resultado del sondeo desde GitHub Actions (2026-12-02, ver [PROBE_REPORT.md](PROBE_REPORT.md))
| Fuente | Resultado | Consecuencia |
|---|---|---|
| NOMADS GFS (U 10 hPa, 60°N) | ✅ GRIB2 válido de 2,5 kB, **sin clave** | **SPV viable** con GFS; falta decodificar GRIB2 en el workflow |
| CDS (ERA5) | ✅ portal y API responden | Posible vía alternativa, pero requiere clave gratuita |
| JMA estratosfera | ✅ página accesible | No se ha comprobado si ofrece datos en texto |
| ECA&D (zip real) | ✅ WeMOi calculado en el runner: 20/20 fuentes, +0,72 (oct-2026) | WeMOi aproximado en producción |
| UB (WeMO) | ❌ HTTP 500 (error del servidor de la UB) | Reintentar más adelante; no es un bloqueo del runner |
| BoM (SOI, IOD) | ❌ 403 también desde el runner | Descartado: bloquean clientes automáticos |
| RAPID | ✅ portal; ❌ la URL de BODC era una suposición | Falta localizar el enlace directo del NetCDF |
| (control ECA&D `date_timestamp.txt`) | ❌ 403 | Objeto inexistente que inventé; no es una señal real |

Siguiente candidato: **SPV vía GFS** (decodificar con `pygrib`, acumulando un valor diario, ya que GFS no guarda histórico).

## Actualización 2026-12-03: vórtice polar implementado (GFS)
- `scripts/derived_spv.py`: U medio a 10 hPa y 60°N desde los análisis GFS de NOMADS (GRIB2, decodificado con `pygrib`). Valor diario = media de los 4 análisis; solo días completos.
- Probado en el runner: serie de 9 días (24-nov → 2-dic), último valor **+32,1 m/s** (vientos del oeste, vórtice intacto). Aparece como «Calculado».
- **Sin histórico previo**: GFS conserva ~10 días; la serie crece desde la activación. Para dar contexto (anomalía frente a la climatología) habría que añadir otra fuente.
- Interpretación: negativo en verano es normal; un SSW es la inversión en invierno (nov–mar). Nota incluida en el visor.
- Al mismo tiempo: si una fuente cae (p. ej. NCEI devolvió 503 al PDO), se conserva el último dato y se marca «Fuente caída».

Pendiente manual: **MOi** y **AMOC**.

## Actualización 2026-12-03: climatología del vórtice polar
- `scripts/build_spv_climatology.py` (ejecución única): climatología 1991–2020 del U medio a 10 hPa y 60°N por día del año, desde el reanálisis NCEP/NCAR diario de PSL (OPeNDAP). Media y percentiles 5/10/25/50/75/90/95, con ventana de ±7 días (450 muestras por día). Resultado versionado en `data/climatology/SPV_u10_60n_1991-2020.csv`.
- Comprobaciones: los mínimos anuales coinciden con SSW conocidos (ene-2009 −28,6; feb-2018 −23,2; ene-2019 −19,8 m/s); media +31,6 a mediados de enero y −11,5 en julio.
- Visor: el panel del SPV muestra la temporada (jul–jun) frente a la climatología, con anomalía y percentil aproximado; la tarjeta incluye la anomalía. El Excel añade la anomalía a la celda de estado.
- Estado a 2-dic-2026: +32,1 m/s, anomalía +2,3 respecto a la media del día (29,8); percentil ≈ 57, dentro del rango normal (p10–p90: 16,4 a 42,4).
- **Limitación**: el valor operativo es de análisis GFS y la climatología de un reanálisis distinto; pueden diferir unos m/s. No se ha podido cuantificar ese sesgo porque no hay periodo común. Los percentiles son orientativos.

## Actualización (2026-12-04): MOi y AMOC

**MOi → automatizado como índice aproximado** (`scripts/derived_moi.py`). La serie oficial de CRU termina en 2022 y no hay producto en tiempo casi real, así que se reconstruye la definición MOi1 (presión normalizada Argel − El Cairo) con la SLP diaria NCEP/NCAR de PSL (OPeNDAP), interpolación bilineal (CRU usa Bessel de 16 puntos) y normalización 1991–2020.
Validación frente a `moi1.output.dat` de CRU, 1991–2022: r diaria 0.987, r mensual 0.969, RMSE mensual 0.12 tras calibrar la escala (×0.854). Límite: la reanálisis diaria llega con 2–3 meses de retraso (hoy, feb-2026), por lo que la tarjeta se muestra como "datos retrasados" y no como valor actual. Solo se publica el mes si tiene ≥25 días.

**AMOC → sigue manual.** RAPID publica la serie 2004-04 → 2024-11 (v2024-2, media 17.1±3.2 Sv, MOC mensual) únicamente como NetCDF tras rellenar un formulario con correo electrónico; no hay URL directa. No se ha enviado ningún correo. Para automatizarlo hace falta que el titular del repo autorice un correo para el formulario (o descargar el NetCDF a mano y subirlo a `data/raw/`); después se leería con un lector NetCDF en el workflow y se mostraría como "último dato publicado" con su fecha.
