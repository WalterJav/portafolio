# Guía: dashboard del piloto de cajas en Looker Studio

Objetivo: armar en unas 2 horas un informe de 6 páginas que muestre la segmentación de tiendas, el piloto contra sus tiendas espejo y las alertas de cajas. Datos ficticios de la cadena «Andina» (36 tiendas, 12 semanas por hora).

Antes de empezar, lee [`resultados_modelo.md`](resultados_modelo.md): ahí están los segmentos, las reglas del árbol y el impacto que el dashboard debe reflejar.

## 1. Datos

| Archivo | Una fila por | Para qué |
|---|---|---|
| `datos/operacion_hora.csv` | tienda × fecha × hora (36,288 filas) | Casi todos los gráficos |
| `datos/tiendas.csv` | tienda (36) | Segmentación, mapa y dispersión |
| `datos/pares_piloto.csv` | par piloto–espejo (8) | Impacto por par |
| `datos/segmentos.csv` | segmento (4) | Perfil de cada segmento |

**Cómo cargarlos:** en Looker Studio (lookerstudio.google.com) ve a **Crear → Fuente de datos → Subida de archivos** y sube cada CSV.

> Si prefieres Google Sheets, antes de importar cambia la configuración regional de la hoja a **Estados Unidos** (Archivo → Configuración). Con la configuración de Perú, los decimales con punto se leen como texto.

**Tipos de campo que hay que revisar en `operacion_hora`:**
- `fecha`: déjalo como Texto. La subida de CSV no reconoce el formato `2026-09-07`, así que crea el campo calculado **Fecha (dia)** = `PARSE_DATE("%Y-%m-%d", fecha)` y úsalo en los gráficos de tiempo y en el control de periodo.
- `hora`, `dia_num`, `semana`, `semana_piloto`: Número, sin agregación.
- `ciudad_pais`: Geo → Ciudad.
- Las métricas (`clientes`, `cajas_abiertas`, `reclamos`, `minutos_espera_total`, etc.): Número con agregación **Suma**.
- `espera_min` y `clientes_por_caja`: déjalas sin agregación. Los promedios se calculan con los campos del paso 2, no promediando filas.

## 2. Parámetro y campos calculados (fuente `operacion_hora`)

**Parámetro** (es lo que más luce en la demo): **Agregar un parámetro**
- Nombre: `p_clientes_por_caja` · Tipo: Número entero · Valor predeterminado: **20** · Valores permitidos: rango de 15 a 30.

| Campo | Fórmula | Formato |
|---|---|---|
| Espera promedio (min) | `SUM(minutos_espera_total) / SUM(clientes_caja_tradicional)` | Número, 1 decimal |
| Clientes por caja | `SUM(clientes_caja_tradicional) / SUM(cajas_abiertas)` | Número, 1 decimal |
| % horas sobre 5 min | `AVG(sobre_meta_espera)` | Porcentaje |
| Reclamos por tienda-día | `SUM(reclamos) / COUNT_DISTINCT(CONCAT(tienda_id, CAST(fecha AS TEXT)))` | Número, 1 decimal |
| Abandono | `SUM(abandonos) / SUM(clientes_caja_tradicional)` | Porcentaje |
| Cajas requeridas (parámetro) | `CEIL(clientes_caja_tradicional / p_clientes_por_caja)` | Número (agregación Suma) |
| Brecha (parámetro) | `cajas_abiertas - CEIL(clientes_caja_tradicional / p_clientes_por_caja)` | Número (Suma) |
| Alerta | `CASE WHEN cajas_abiertas < CEIL(clientes_caja_tradicional / p_clientes_por_caja) THEN "Faltan cajas" WHEN cajas_abiertas > CEIL(clientes_caja_tradicional / p_clientes_por_caja) + 1 THEN "Sobran cajas" ELSE "OK" END` | Texto |
| Costo de cajas (S/) | `SUM(costo_cajas_soles)` | Moneda PEN |

**Impacto neto (diferencias en diferencias)**, en un solo campo:

```
( SUM(CASE WHEN grupo = "Piloto" AND fase = "Aplicación" THEN minutos_espera_total ELSE 0 END)
  / SUM(CASE WHEN grupo = "Piloto" AND fase = "Aplicación" THEN clientes_caja_tradicional ELSE 0 END)
- SUM(CASE WHEN grupo = "Piloto" AND fase = "Línea base" THEN minutos_espera_total ELSE 0 END)
  / SUM(CASE WHEN grupo = "Piloto" AND fase = "Línea base" THEN clientes_caja_tradicional ELSE 0 END) )
-
( SUM(CASE WHEN grupo = "Espejo" AND fase = "Aplicación" THEN minutos_espera_total ELSE 0 END)
  / SUM(CASE WHEN grupo = "Espejo" AND fase = "Aplicación" THEN clientes_caja_tradicional ELSE 0 END)
- SUM(CASE WHEN grupo = "Espejo" AND fase = "Línea base" THEN minutos_espera_total ELSE 0 END)
  / SUM(CASE WHEN grupo = "Espejo" AND fase = "Línea base" THEN clientes_caja_tradicional ELSE 0 END) )
```

Úsalo con el filtro **hora punta** (`hora_punta_finde = 1`). Debe dar **−6.2 min**, el impacto agregado de `resultados_modelo.md`. Ese archivo también trae el promedio de los pares (−5.0 min), que da a cada par el mismo peso; si te preguntan por qué difieren, es por eso.

## 3. Filtros que se repiten

Crea estos filtros una vez (**Recurso → Administrar filtros**) y aplícalos donde se indica:
- **Hora punta:** `hora_punta_finde` igual a 1. Es el viernes y sábado de 18:00 a 19:59.
- **Piloto y espejo:** `grupo` en (Piloto, Espejo).
- **Periodo del piloto:** `fase` en (Línea base, Aplicación).

En la parte superior de todas las páginas, pon **controles** de segmento, formato, ciudad, grupo y semana, más el **control del parámetro** `p_clientes_por_caja`.

## 4. Páginas

### Página 1 · Resumen del piloto
- **5 indicadores** (filtros: hora punta y piloto o espejo según corresponda): espera promedio, % de horas sobre 5 min, reclamos por tienda-día, clientes por caja y abandono. Pon cada uno dos veces, para la línea base y para la aplicación de las tiendas piloto.
- **Indicador grande:** impacto neto (DiD) en minutos.
- **Semáforo:** formato condicional en la espera, verde si es ≤ 5, ámbar si es ≤ 8 y rojo si es mayor.
- Un texto corto con la lectura. Ejemplo: «El piloto bajó la espera en hora punta de 9.2 a 4.9 min; las tiendas espejo subieron de 7.5 a 9.4 por la campaña navideña. Impacto neto: −6.2 min».

### Página 2 · Piloto contra espejo
- **Serie temporal:** dimensión `semana`, desglose `grupo`, métrica espera promedio. Filtros: hora punta, piloto y espejo. Agrega una **línea de referencia** constante en 5 (meta) y una nota en la semana 11 («inicio de la regla»).
  - Se debe ver que las dos líneas van paralelas hasta la semana 10. Esa es la prueba de que las espejo sirven de comparación.
- **Barras horizontales** con la fuente `pares_piloto`: dimensión `par_id` y `tienda_piloto`, métrica `did_espera_min`, ordenadas de menor a mayor.
- **Tabla** de pares: piloto, espejo, espera antes → después de cada una, DiD y si cumple la meta (con formato condicional).
- **Control de placebo:** la misma serie de lunes a jueves (filtro `tipo_dia` = Lun–Jue). No debe cambiar, porque la regla solo se aplicó el viernes y el sábado.

### Página 3 · Hora punta
- **Tabla dinámica con mapa de calor:** filas `hora`, columnas `dia_semana` (ordenadas por `dia_num`), métrica clientes por caja. Estilo **mapa de calor**.
- **Gráfico combinado:** dimensión `hora`, barras con la suma de *Cajas requeridas (parámetro)* y línea con la suma de `cajas_abiertas`. Filtro: un día y una tienda con control.
- **Demo del parámetro:** mueve `p_clientes_por_caja` de 20 a 25 y muestra cómo bajan las cajas requeridas y cambian las alertas.

### Página 4 · Segmentación (fuente `tiendas`)
- **Dispersión:** X `indice_fin_de_semana`, Y `presion_capacidad`, color por `segmento`, tamaño por `m2`, etiqueta `tienda`.
- **Tabla de perfil** (fuente `segmentos`): tiendas, formatos y el promedio de cada variable.
- **Reglas del árbol:** cuadro de texto con las reglas de `resultados_modelo.md` en lenguaje simple. Ejemplo: «Si el fin de semana tiene más de 1.64 veces los clientes de lun–jue → *Fin de semana intenso*».
- **Mapa de burbujas** (Google Maps): ubicación `ciudad_pais`, tamaño número de tiendas, color `segmento`.
- **Tabla** de tiendas: segmento, grupo, `regla_arbol` y `tienda_contraparte`.

### Página 5 · Alertas
- **Tabla** con dimensiones tienda, `fecha`, `hora` y *Alerta*, y métricas clientes, cajas abiertas, cajas requeridas (parámetro) y brecha. Formato condicional: rojo para «Faltan cajas» y ámbar para «Sobran cajas».
- **Barras:** las 10 tiendas con más horas en «Faltan cajas» durante la última semana.
- **Hallazgo para destacar:** en Black Friday (27/11), Andina Los Olivos y Andina San Isidro (tiendas piloto) necesitan más cajas de las instaladas. Ahí la regla no alcanza y hay que evaluar autoservicio o cajas móviles.

### Página 6 · Notas
- Los datos son ficticios y simulados; el efecto del piloto no se inyecta, sale de abrir cajas con la regla.
- Definiciones: hora punta, espera ponderada por clientes, DiD, tienda espejo.
- Método: K-means (k = 4 por silueta), contraste con Ward, árbol de decisión para las reglas, emparejamiento por vecino más cercano.
- Enlace al repositorio de GitHub.

## 5. Estilo
- Mismos colores que la web: tinta `#0F2A33`, ámbar `#D98A00` para la situación actual o espejo, azul `#0E7FA6` para la propuesta o piloto, rojo `#B42318` para las alertas.
- Fuente: Manrope (o Roboto, si no aparece).
- Lienzo de 1200 × 900, con títulos que digan la conclusión y no solo el tema. Por ejemplo: «El piloto bajó la espera 6 minutos netos».

## 6. Publicar e incrustar en la web
1. **Compartir → Administrar acceso** y elige «Cualquier usuario de internet con el enlace puede ver».
2. **Archivo → Insertar informe**, activa la inserción y copia el código `iframe`.
3. Pásame el enlace y lo incrusto en la página del caso (`caso-cajas.html`).
