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

## Sobre los números de la web

- Los datos de 6 a 8 p. m. son los del enunciado del caso.
- Las demás horas del tablero usan un perfil ilustrativo.
- La espera y los reclamos del simulador son una interpolación lineal entre los puntos del caso, no un modelo de colas. En el piloto se reemplazan por la medición real.

La página está en [`sitio/caso-cajas.html`](../../sitio/caso-cajas.html): HTML, SVG y JavaScript, sin dependencias.
