# Visor: opciones estudiadas y funcionamiento

Los datos ya son estáticos (`data/latest.json`, `data/status.csv`, `data/history/*.csv`) y se actualizan por commit diario.
Eso condiciona la elección: el visor no necesita servidor ni base de datos.

| Opción | Coste | Esfuerzo | Ventajas | Límites |
|---|---|---|---|---|
| **A. GitHub Pages + HTML estático** (prototipo: `index.html`) | Gratis | Bajo (hecho) | Sin servidor ni dependencias; se actualiza solo con cada commit; URL pública; funciona en móvil y modo oscuro | Solo lectura; sin alertas; Pages requiere repo público o plan de pago si es privado |
| B. Streamlit / Dash en Streamlit Cloud | Gratis (con límites) | Medio | Filtros, comparaciones y cruces entre índices con Python | Necesita despliegue y se duerme por inactividad; más mantenimiento |
| C. Grafana / Metabase sobre una base de datos | Hosting propio | Alto | Alertas, paneles de equipo, usuarios | Hay que operar BD y servidor; excesivo para ~20 series mensuales |
| D. Google Sheets / Looker Studio | Gratis | Medio | Familiar, compartible por enlace | Requiere sincronizar datos externos; menos control y sin trazabilidad en git |
| E. Solo el Excel (`output/*.xlsx`) | Gratis | Hecho | Offline, ya incluye hoja de estado y mapa de color | Hay que descargarlo; sin gráficos interactivos |

## Recomendación
**Opción A** ahora, con el Excel (E) como descarga. Pasar a B solo si hace falta comparar índices entre sí (p. ej. ENSO vs NAO con retardo) o análisis estadístico.

## Qué hace el visor (`index.html`)
- **Tarjetas** por índice, ordenadas por importancia en Europa (o A–Z): valor, anomalía si hay climatología, antigüedad, minigráfica y una «?» con *qué mide* y *por qué importa en Europa*.
- **Insignias**: Al día · Retrasado · Calculado · Aproximado · Fuente caída · Manual. Filtros: Todos / Al día / Con problemas.
- **Panel lateral** (en pantallas ≥1000 px; ventana en móvil): gráfico grande con rangos de 5 años, 20 años y todo, lectura al pasar el cursor, explicación, últimos valores y fuente.
- **Convención de color**: positivo en rojo, negativo en azul. La amplitud del MJO no tiene signo y va en gris.
- **Vórtice polar**: gráfico de temporada (jul–jun) frente a la climatología 1991–2020 (media y bandas p5–p95 y p10–p90), anomalía y percentil aproximado.
- Probado con Chromium (1400 px y 390 px): sin errores de consola ni desbordamiento horizontal.

## Para publicarlo
Settings → Pages → *Deploy from a branch* → `main` / `/ (root)`. URL: `https://ljd285.github.io/climateindexes/`.

## Limitaciones
- Los índices manuales (MOi, AMOC) son tarjetas informativas, sin valor.
- Las escalas mezclan °C, índices estandarizados y m/s; no hay eje común entre tarjetas.
- Los percentiles del vórtice son orientativos (GFS frente a climatología de reanálisis).
