# Caso: cajas en hora punta

**Versión interactiva:** https://walterbecerra.netlify.app/caso-cajas.html

Una tienda retail de 6 a 8 p. m. El viernes y el sábado llegan casi el doble de clientes que de lunes a jueves, pero se abren casi las mismas cajas.

## El problema

| Franja 6–8 p. m. | Lun–Jue | Viernes | Sábado |
|---|---:|---:|---:|
| Clientes por hora | 90 | 160 | 190 |
| Cajas abiertas | 5 | 5 | 6 |
| Clientes por caja por hora | 18 | 32 | 32 |
| Espera promedio | 4 min | 11 min | 13 min |
| Reclamos por demora | 3 | 15 | 21 |

La demanda sube 78 % y 111 %; las cajas, 0 % y 20 %. La dotación es fija y la tienda no tiene cómo anticipar cuántas cajas abrir.

## Propuesta

**Inmediato:** abrir 8 a 9 cajas el viernes y 10 el sábado de 6 a 8 p. m.; personal polivalente de piso o reposición a cajas; refrigerios fuera de la hora punta; fila única y cajero de apoyo; promover el autoservicio si existe.

**Estructural:**
1. Pronóstico de clientes por hora con el histórico (día, hora, quincena, campañas).
2. Regla simple: **cajas necesarias = clientes por hora ÷ 20**.
3. Turnos part-time de 4 h para cubrir el pico.
4. Tablero para el jefe de tienda: cajas requeridas contra programadas, con alerta automática cuando la demanda supera a las cajas.

## Piloto de 4 semanas

| Etapa | Qué se hace |
|---|---|
| Semanas 1–2 | Medir la línea base: clientes, espera y reclamos por hora |
| Semanas 3–4 | Aplicar la nueva dotación, la regla y la alerta los viernes y sábados |
| Cierre | Comparar antes y después; ajustar el estándar con el jefe de tienda y los cajeros |
| Escalar | Replicar en las tiendas con el mismo patrón de colas |

**Metas:** espera ≤ 5 min en hora punta · 3 a 5 reclamos por franja · 18 a 20 clientes por caja por hora.

## Piloto a escala de cadena: segmentación, tiendas espejo y dashboard

Para llevar la propuesta a toda la cadena, el caso se amplía a una cadena ficticia de **36 tiendas** con 12 semanas de operación por hora:

1. **Segmentación de tiendas** con K-means sobre el comportamiento de la demanda (índice de fin de semana, pico laborable, presión sobre la capacidad, canasta y tamaño). Sale k = 4 por silueta, confirmado con el jerárquico de Ward. Los segmentos son: *Fin de semana intenso*, *Gran canasta*, *Salida del trabajo* y *Demanda estable*.
2. **Reglas legibles** con un árbol de decisión de profundidad 3, que reproduce el 97 % de los segmentos.
3. **Piloto con tiendas espejo:** 2 tiendas piloto por segmento, cada una con su tienda más parecida como control (vecino más cercano). La tienda del caso, Andina Los Olivos, es la primera piloto.
4. **Impacto con diferencias en diferencias** en la hora punta. La espera de las tiendas piloto baja de 9.2 a 4.9 min mientras las espejo suben de 7.5 a 9.4 por la campaña navideña: **impacto neto de −6.2 min**. El impacto es mayor en *Fin de semana intenso* y *Gran canasta*, que es por donde conviene escalar.

| Archivo | Contenido |
|---|---|
| [`modelo/piloto_cajas.py`](modelo/piloto_cajas.py) | Simulación, segmentación, árbol, emparejamiento y diferencias en diferencias (semilla fija y reproducible) |
| [`resultados_modelo.md`](resultados_modelo.md) | Resultados: silueta, perfiles, reglas, pares e impacto |
| [`datos/`](datos) | `operacion_hora.csv` (36,288 filas), `tiendas.csv`, `pares_piloto.csv`, `segmentos.csv` |
| [`Guia_Looker_Studio.md`](Guia_Looker_Studio.md) | Paso a paso del dashboard de 6 páginas, con parámetro editable de clientes por caja |

Para regenerar los datos: `pip install -r modelo/requirements.txt` y `python modelo/piloto_cajas.py`.

> El efecto del piloto **no se inyecta**: sale de abrir cajas con la regla ÷ 20 dentro de la simulación de colas, que está calibrada con los números del caso (18 clientes por caja → unos 4 min de espera; 32 → unos 11 min).

## Sobre los números de la web

- Los datos de 6 a 8 p. m. son los del enunciado del caso.
- Las demás horas del tablero usan un perfil ilustrativo.
- La espera y los reclamos del simulador son una interpolación lineal entre los puntos del caso, no un modelo de colas. En el piloto se reemplazan por la medición real.

La página está en [`sitio/caso-cajas.html`](../../sitio/caso-cajas.html): HTML, SVG y JavaScript, sin dependencias.
