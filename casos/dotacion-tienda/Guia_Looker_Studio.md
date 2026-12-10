# Guía: tablero de dotación en Looker Studio

Objetivo: construir tú mismo el tablero del caso (unos 60–90 minutos) para poder mostrarlo en una entrevista y enlazarlo en la web. Datos ficticios de la cadena "Andina".

## 1. Cargar los datos

Opción A (recomendada): Google Sheets.

1. Sube `looker/dotacion_looker.csv` a Google Drive y ábrelo con Google Sheets.
2. En Looker Studio (lookerstudio.google.com): **Crear → Fuente de datos → Google Sheets** → elige el archivo.
3. Revisa los tipos de campo:
   - `fecha`: Fecha (AAAAMMDD).
   - `hora`, `dia_num`: Número.
   - `ciudad`: Ciudad (geográfico) es opcional.
   - Todo lo que empieza con `personal_`, `brecha_`, `faltan_`, `sobran_`, `tickets_`, `ventas_`: Número, agregación **Suma**.

Opción B: **Crear → Fuente de datos → Subida de archivos** → sube el CSV directamente.

## 2. Campos calculados

Créalos en la fuente de datos (**Agregar un campo**):

| Nombre | Fórmula | Formato |
|---|---|---|
| Cobertura actual | `1 - SUM(faltan_actual) / SUM(personal_requerido)` | Porcentaje |
| Cobertura propuesta | `1 - SUM(faltan_propuesta) / SUM(personal_requerido)` | Porcentaje |
| Venta por HH actual | `SUM(ventas_pron) / SUM(personal_programado)` | Moneda (PEN) |
| Venta por HH propuesta | `SUM(ventas_pron) / SUM(personal_propuesto)` | Moneda (PEN) |
| Horas ahorradas | `SUM(personal_programado) - SUM(personal_propuesto)` | Número |
| Franja | `CASE WHEN hora BETWEEN 12 AND 14 THEN "Almuerzo" WHEN hora BETWEEN 18 AND 20 THEN "Salida" ELSE "Valle" END` | Texto |

## 3. Página 1: Dotación de la semana

Distribución sugerida, de arriba hacia abajo:

1. **Encabezado:** título "Dotación de tienda según la demanda · semana del 7 dic" y la nota "Datos ficticios".
2. **Filtros en una sola fila:** control de lista desplegable para `nombre_tienda`, otro para `dia` y un control de período (fecha).
3. **Cuatro tarjetas de resultados (scorecards):**
   - Cobertura actual vs. Cobertura propuesta (con comparación).
   - Horas faltantes: `SUM(faltan_actual)` y `SUM(faltan_propuesta)`.
   - Horas sobrantes: `SUM(sobran_actual)` y `SUM(sobran_propuesta)`.
   - Horas ahorradas.
4. **Gráfico de columnas:**
   - Dimensión: `nombre_tienda`.
   - Métricas: Cobertura actual y Cobertura propuesta.
   - Eje Y de 80 % a 100 %.
5. **Gráfico combinado por hora:**
   - Dimensión: `hora`.
   - Barras: `personal_requerido`.
   - Línea: `personal_programado`.
   - Segunda línea: `personal_propuesto`.
   - Usa un solo eje: las tres medidas son personas.
6. **Tabla dinámica con mapa de calor:**
   - Filas: `dia` (ordenada por `dia_num`).
   - Columnas: `hora`.
   - Métrica: `brecha_actual`.
   - Estilo → mapa de calor con colores divergentes: rojo = faltan, blanco = 0, azul = sobran.
   - Duplica la tabla con `brecha_propuesta` y ponla al lado.

## 4. Página 2: Modelo de pronóstico

1. Agrega la fuente `looker/evaluacion_modelo.csv`.
2. Arma un gráfico de barras agrupadas por tienda con `mape_modelo_pct` vs. `mape_semana_pasada_pct`.
3. Agrega un cuadro de texto con el método: "Promedio ponderado de las 4 últimas semanas del mismo día y hora × tendencia de la tienda. Error total 9,2 % vs. 11,7 % de copiar la semana pasada."
4. Opcional: con `looker/historico_horario.csv`, un gráfico de serie temporal de tickets por semana y tienda.

## 5. Estilo (igual que tu web)

- Fondo `#F4F7F8`, texto `#0F2A33`.
- Serie principal `#12505F` (petróleo) y serie de comparación `#BFD3D8`.
- Acento `#E09A1F` (ámbar) solo para destacar.
- Tipografía Manrope (o Roboto si no aparece).

## 6. Compartir

1. **Compartir → Administrar acceso → "Cualquier persona con el vínculo puede ver"**.
2. Copia el enlace y pásamelo, para ponerlo en la página del caso en tu web.
3. No pongas datos reales de ninguna empresa en este tablero.
