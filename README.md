# Portafolio · Walter Becerra

Project Manager de implementaciones ERP, BI e IA aplicada a operaciones. Ingeniero Industrial · PMP · Scrum Master · Maestría en Ciencia de Datos (estudios).

**Web del portafolio:** https://walterbecerra.netlify.app

Cada caso está completo: el problema, el método, los números, los entregables y una versión interactiva en la web. Todos usan **datos ficticios** y no representan a ninguna empresa real.

## Casos

| Caso | Qué resuelve | Entregables | Ver |
|---|---|---|---|
| [Dotación de tienda según la demanda](casos/dotacion-tienda/) | Cuántas personas necesita cada tienda por día y hora, y qué personal pedir | Pronóstico por hora, Excel con macro, tablero en Looker Studio, prompt de IA | [Web](https://walterbecerra.netlify.app/caso-dotacion.html) |
| [Cajas en hora punta](casos/cajas-hora-punta/) | Cuántas cajas abrir cuando la demanda casi se duplica en el fin de semana, y cómo probarlo en una cadena | Diagnóstico, regla de dotación, simulador, segmentación de 36 tiendas (K-means y árbol), piloto con tiendas espejo, diferencias en diferencias y dashboard en Looker Studio | [Web](https://walterbecerra.netlify.app/caso-cajas.html) |

## Herramientas gratuitas

Están en la web y en [`sitio/descargas`](sitio/descargas):

- **Checklist Go / No-Go para el go-live de un ERP** (Excel).
- **Calculadora de ROI de promociones** (Excel).

## Cómo está organizado

```
sitio/          La web publicada en Netlify: HTML, SVG y JavaScript, sin frameworks.
construccion/   Fuente de la web y scripts en Python que generan sitio/, los datos y los Excel.
casos/          Detalle de cada caso: datos, guías, prompts y entregables.
```

La web se genera con `python construccion/construir_sitio_netlify.py`. Netlify publica la carpeta `sitio/` (ver `netlify.toml`), y cada cambio que se sube a este repositorio actualiza la web.

## Contacto

[LinkedIn](https://www.linkedin.com/in/javier-becerra-achulli/)
