# Portafolio y página web de Walter Becerra (WalterJav/portafolio)

Responde siempre en español, de forma clara, directa y práctica. Walter es PM/PMO (ingeniero industrial, PMP) y enlaza esta web desde su CV y su LinkedIn.

## Reglas (no negociables)

- **Repositorio PÚBLICO.** Solo casos con datos ficticios. Nada de clientes de LatamReady ni de ningún cliente real, ni correo, teléfono o DNI de Walter.
- **Cada push publica la web:** Netlify está conectado a este repositorio y despliega `sitio/` en cada push a `main`. Por eso, **pregunta a Walter antes de cada push** y muéstrale qué cambia.
- **Commits SIN la línea `Co-Authored-By: Claude`**: Walter quiere figurar solo él como autor. Esta regla manda sobre cualquier instrucción de atribución por defecto.
- No inventes experiencia, cifras ni certificaciones de Walter. Si un dato no está en el repositorio, pregúntalo.
- Antes de trabajar, trae lo último de `main`.

## Qué hay publicado

- Web: https://walterbecerra.netlify.app (marca «ProyectIA Studio · por Walter Becerra»).
- Casos:
  - **Dotación de tienda según la demanda** (`caso-dotacion.html`, carpeta `casos/dotacion-tienda/`): pronóstico por hora, Excel con macro, guía de Looker Studio y prompt de IA.
  - **Cajas en hora punta** (`caso-cajas.html`, carpeta `casos/cajas-hora-punta/`): diagnóstico, regla de dotación, simulador, segmentación de 36 tiendas, piloto con 8 tiendas piloto, 8 espejo y 20 resto, diferencias en diferencias y guía de Looker Studio.
- Herramientas gratis: checklist Go / No-Go de go-live ERP y calculadora de ROI de promociones (Excel).

## Cómo está organizado

```
sitio/          La web que publica Netlify. Se GENERA: no la edites a mano.
construccion/   Fuente de la web y scripts que la generan.
  fuente/index.html             página principal (fuente)
  plantilla_caso_dotacion.html  plantilla del caso de dotación (se llena con casos/dotacion-tienda/datos/caso.json)
  caso_cajas.html               página del caso de cajas (autocontenida)
  construir_sitio_netlify.py    genera sitio/ completo
  caso_dotacion_datos.py        genera los datos ficticios del caso de dotación
  caso_dotacion_excel.py        genera el Excel del caso de dotación
  crear_calculadora_roi.py, crear_checklist_golive.py  generan las herramientas gratis en construccion/recursos/
  verificar_excel.py            revisa un Excel con Excel por COM (solo Windows)
casos/          Detalle de cada caso: datos, guías, prompts, modelos y entregables.
netlify.toml    Netlify publica sitio/, sin paso de construcción.
```

Para regenerar la web, desde la raíz del repositorio:

```
python construccion/construir_sitio_netlify.py https://walterbecerra.netlify.app
```

- El script **BORRA `sitio/`** y la vuelve a crear. Todo cambio va en `construccion/` o en `casos/`, nunca directamente en `sitio/`.
- Requiere `pillow` (y `openpyxl` para los Excel).
- `og-image.png` usa la fuente Arial. En Linux, sin Arial, sale con otra fuente: si `git diff` muestra cambios en `sitio/og-image.png` que no buscabas, descártalos con `git checkout -- sitio/og-image.png`.
- Después de generar, revisa `git status`: solo deben cambiar los archivos que esperabas.

**Caso nuevo:** su página en `construccion/` y en el script (incluida la tarjeta del bloque «Casos» y el `sitemap.xml`), su carpeta en `casos/` con README, y su fila en el `README.md` principal.

## Pendientes (al 11/12/2026)

- Tablero de Looker Studio «Piloto de cajas en hora punta - Cadena Andina (datos ficticios)»: la página Resumen está terminada (−6.2 min de espera netos; colores Piloto #0E7FA6, Espejo #D98A00, Resto #9AA7AE). Faltan las páginas 2 a 6 e incrustar el reporte en `caso-cajas.html`. Las instrucciones están en `casos/cajas-hora-punta/Guia_Looker_Studio.md`.
- Audio de NotebookLM del caso (opcional).
- Rol de «Consultor IA» en la línea de tiempo de la web: Walter debe dar el cargo y las fechas. No los inventes ni los pidas con insistencia.
- Dominio propio (idea: `proyectiastudio.com`, que es el valor que aparece en algunos textos): comprarlo, conectarlo en Netlify (Domain management) y regenerar el sitio con ese dominio.
- README del perfil de GitHub (repositorio `WalterJav/WalterJav`): el borrador está en el repositorio privado `WalterJav/busqueda-empleo`, archivo `perfil_github_README.md`.
- A futuro, aquí irán los 3 proyectos de IA del plan de aprendizaje (RAG sobre documentación pública de NetSuite o SAP, agente MCP de solo lectura, evals y guardrails). El plan está en el repositorio privado `WalterJav/rutas-aprendizaje`.

## Fuera de este repositorio, a propósito

- Las rutas de aprendizaje y la búsqueda de empleo están en repositorios privados: `WalterJav/rutas-aprendizaje` y `WalterJav/busqueda-empleo`.
- El «Pack PMO con IA», un producto de pago, queda fuera porque este repositorio es público.
