# Estudio: visor de los datos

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

## Qué hace el prototipo (`index.html`)
- Tarjetas por índice: valor, periodo, antigüedad, mini-serie de 5 años, insignia *Al día / Retrasado / Calculado / Manual*.
- Filtros: Todos / Al día / Con problemas.
- Clic en una tarjeta: serie histórica (5 años, 20 años, todo) con enlace a la fuente.
- Probado con Chromium (escritorio 1200 px y móvil 390 px): sin errores de consola ni desbordamiento horizontal.

## Para publicarlo
1. Fusionar la rama en `main`.
2. Ajustes del repo → Pages → *Deploy from a branch* → `main` / `/ (root)`.
3. La URL será `https://ljd285.github.io/climateindexes/`.

## Limitaciones conocidas
- MJO solo guarda el último día (no hay serie histórica en `data/history/MJO.csv`), así que su tarjeta no tiene gráfica.
- Los índices manuales (vórtice polar, AMOC, MOi, WeMOi) aparecen como tarjetas informativas, sin valor.
- Las escalas mezclan °C, índices estandarizados y m/s; no hay un eje común entre tarjetas.

## Orden y explicaciones (añadido)
- Las tarjetas se ordenan por importancia relativa sobre Europa (`data/index_info.json`, campo `rank`); botón para ordenar A–Z. Los índices sin datos o desactualizados conservan su posición.
- Cada tarjeta muestra el nombre completo y una «?» (ratón, foco de teclado o toque) con *qué mide* y *por qué importa en Europa*. El mismo texto aparece en la ventana de detalle.
- El orden es un criterio **cualitativo** basado en los efectos descritos en la tabla original, no una medida cuantitativa. Se cambia editando `rank` en `data/index_info.json`.
