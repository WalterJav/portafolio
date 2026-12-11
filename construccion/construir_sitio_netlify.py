"""Genera la versión independiente de la web (para Netlify u otro hosting estático).

Fuente: construccion/fuente/index.html, más las páginas de casos de esta carpeta.
Salida: sitio/ (BORRA la carpeta y la regenera) -> index.html, casos, descargas, favicon.svg, og-image.png

Uso, desde la raíz del repositorio:  python construccion/construir_sitio_netlify.py [https://tu-dominio.com] [carpeta_salida]
Cambia DOMINIO (o pásalo como argumento) cuando tengas el dominio definitivo y vuelve a correrlo.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DOMINIO = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "https://walterbecerra.netlify.app"
# Segundo argumento opcional: carpeta de salida (por ejemplo, la carpeta sitio/ del repositorio del portafolio).
LINKEDIN = "https://www.linkedin.com/in/javier-becerra-achulli/"

BASE = Path(__file__).resolve().parent.parent  # raíz del repositorio
SRC = BASE / "construccion" / "fuente" / "index.html"
OUT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else BASE / "sitio"
XLSX = {
    "checklist": "Checklist_GoNoGo_GoLive_ERP.xlsx",
    "roi": "Calculadora_ROI_Promocion.xlsx",
}

TITULO = "ProyectIA Studio · Proyectos, procesos y datos con IA · por Walter Becerra"
DESCRIPCION = ("PM certificado PMP. Herramientas gratis para go-live de ERP y ROI de promociones, "
               "prompts de IA para PMO y acompañamiento en implementaciones.")


CASO = BASE / "casos" / "dotacion-tienda"
PLANTILLA_CASO = Path(__file__).resolve().parent / "plantilla_caso_dotacion.html"
# Caso de la dinámica grupal (cajas en hora punta): página autocontenida, sin datos externos.
PAGINA_CAJAS = Path(__file__).resolve().parent / "caso_cajas.html"
DESCARGAS_CASO = ["Dotacion_Tienda_Demanda.xlsx", "Macro_SolicitudPersonal.bas"]

SECCION_CASOS = """<section class="band sec" id="casos" style="padding-top:0">
  <div class="wrap">
    <h2>Casos</h2>
    <p class="intro">Ejercicios completos con datos ficticios: el problema, el método, los números y los entregables.</p>
    <div class="tools">
      <article class="card" style="grid-column:1/-1">
        <div class="meta"><span class="pill">Caso demo</span><span class="note">Retail · 6 tiendas · Excel, macro, Looker Studio e IA</span></div>
        <h3>Dotación de tienda según la demanda</h3>
        <p>Pronóstico de tickets por hora, personal requerido contra programado y solicitud de part-time solo donde el pico lo justifica. Con las mismas horas de personal, la cobertura de las horas requeridas pasa de 88.9 % a 95.5 %.</p>
        <svg viewBox="0 0 320 90" role="img" aria-label="Ejemplo: personal requerido por hora en barras, plantilla actual plana y propuesta que sigue la demanda" style="width:100%;max-width:520px;height:auto">
          <g fill="var(--line)"><rect x="10" y="62" width="22" height="26" rx="3"/><rect x="36" y="52" width="22" height="36" rx="3"/><rect x="62" y="30" width="22" height="58" rx="3"/><rect x="88" y="26" width="22" height="62" rx="3"/><rect x="114" y="44" width="22" height="44" rx="3"/><rect x="140" y="56" width="22" height="32" rx="3"/><rect x="166" y="48" width="22" height="40" rx="3"/><rect x="192" y="34" width="22" height="54" rx="3"/><rect x="218" y="20" width="22" height="68" rx="3"/><rect x="244" y="24" width="22" height="64" rx="3"/><rect x="270" y="46" width="22" height="42" rx="3"/><rect x="296" y="60" width="22" height="28" rx="3"/></g>
          <path d="M10 46H166V40H318" fill="none" stroke="var(--amber)" stroke-width="2.5" stroke-dasharray="6 4"/>
          <path d="M10 60H62V30H114V56H192V22H270V58H318" fill="none" stroke="var(--bar1)" stroke-width="2.5"/>
        </svg>
        <div class="foot"><a class="btn" href="caso-dotacion.html">Ver el caso</a><span class="note">Incluye Excel con macro y prompt de IA descargables</span></div>
      </article>
      <article class="card" style="grid-column:1/-1">
        <div class="meta"><span class="pill">Caso demo</span><span class="note">Retail · hora punta · simulador y tablero con alertas</span></div>
        <h3>Cajas en hora punta</h3>
        <p>El viernes y el sábado la demanda sube hasta 111 % y las cajas solo 20 %: la espera llega a 13 minutos. Una regla simple (clientes por hora ÷ 20), un tablero con alertas para el jefe de tienda y un piloto de 4 semanas con metas claras.</p>
        <svg viewBox="0 0 320 90" role="img" aria-label="Ejemplo: cajas requeridas por hora en barras, con alerta en la hora punta, y cajas programadas en una línea plana" style="width:100%;max-width:520px;height:auto">
          <g fill="var(--line)"><rect x="10" y="58" width="44" height="30" rx="3"/><rect x="62" y="44" width="44" height="44" rx="3"/><rect x="218" y="48" width="44" height="40" rx="3"/><rect x="270" y="62" width="44" height="26" rx="3"/></g>
          <g fill="#b42318"><rect x="114" y="22" width="44" height="66" rx="3"/><rect x="166" y="22" width="44" height="66" rx="3"/></g>
          <path d="M10 50H318" fill="none" stroke="var(--amber)" stroke-width="2.5" stroke-dasharray="6 4"/>
        </svg>
        <div class="foot"><a class="btn" href="caso-cajas.html">Ver el caso</a><span class="note">Simulador interactivo de cajas y espera</span></div>
      </article>
    </div>
  </div>
</section>
"""


# Catálogo de casos: cada página de caso enlaza a los demás con el bloque "Más casos del portafolio".
# Para sumar un caso: agrégalo aquí, a SECCION_CASOS y a main().
CASOS = [
    {"pagina": "caso-dotacion.html", "titulo": "Dotación de tienda según la demanda",
     "resumen": "Pronóstico por hora, personal requerido contra programado y part-time solo donde el pico lo justifica. "
                "Cobertura de 88.9 % a 95.5 % con las mismas horas."},
    {"pagina": "caso-cajas.html", "titulo": "Cajas en hora punta",
     "resumen": "La demanda sube hasta 111 % y las cajas solo 20 %. Regla de dotación, simulador, tablero con alertas "
                "y piloto de 4 semanas."},
]


def mas_casos(actual: str) -> str:
    tarjetas = "".join(
        f'<div class="card"><span class="k">Caso demo</span><h3>{c["titulo"]}</h3><p>{c["resumen"]}</p>'
        f'<a class="btn" href="{c["pagina"]}">Ver el caso</a></div>'
        for c in CASOS if c["pagina"] != actual)
    tarjetas += ('<div class="card"><span class="k">Portafolio</span><h3>Todos los casos y herramientas</h3>'
                 '<p>Checklist de go-live de ERP, calculadora de ROI de promociones y los demás casos.</p>'
                 '<a class="btn ghost" href="index.html#casos">Ir al portafolio</a></div>')
    return ('<section class="band" style="padding-top:0" id="mas-casos">\n  <div class="wrap">\n'
            '    <h2>Más casos del portafolio</h2>\n'
            '    <p class="intro">Cada caso sigue el mismo método: el problema, los datos, la propuesta y cómo medir si funcionó.</p>\n'
            f'    <div class="deliv">{tarjetas}</div>\n  </div>\n</section>\n\n')


def con_mas_casos(h: str, actual: str) -> str:
    ancla = '<section class="band dark">'
    assert h.count(ancla) == 1, f"{actual}: se esperaba una sola sección final oscura"
    if '.card .k' not in h:  # estilo de la etiqueta de la tarjeta
        h = h.replace("</style>", ".card .k{font-size:13px;color:var(--brick);font-weight:700}\n</style>", 1)
    return h.replace(ancla, mas_casos(actual) + ancla, 1)


def construir_caso() -> str:
    h = PLANTILLA_CASO.read_text(encoding="utf-8")
    caso = json.loads((CASO / "datos" / "caso.json").read_text(encoding="utf-8"))
    datos = json.dumps(caso, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    md = (CASO / "Prompt_IA_Dotacion.md").read_text(encoding="utf-8")
    partes = md.split("\n---\n")
    prompt = partes[1].strip().replace("**", "")
    h = (h.replace("__DOMINIO__", DOMINIO)
          .replace("__CASO_JSON__", datos)
          .replace("__PROMPT__", html.escape(prompt, quote=False)))
    assert not any(p in h for p in ("__DOMINIO__", "__CASO_JSON__", "__PROMPT__"))
    return h


def construir_html() -> str:
    h = SRC.read_text(encoding="utf-8")

    # 1) Separar <title> + <style> (van al <head>) del cuerpo.
    h = re.sub(r"^<title>.*?</title>\s*", "", h, count=1)
    corte = h.index("</style>") + len("</style>")
    cabeza, cuerpo = h[:corte], h[corte:]

    # 2) Descargas: enlaces directos en vez de la capacidad de claude.ai.
    cuerpo = cuerpo.replace(
        '<button class="btn" type="button" data-dl="checklist">Descargar .xlsx</button><span class="toast" data-msg="checklist"></span>',
        f'<a class="btn" href="descargas/{XLSX["checklist"]}" download>Descargar .xlsx</a>')
    cuerpo = cuerpo.replace(
        '<button class="btn" type="button" data-dl="roi">Descargar versión completa .xlsx</button><span class="toast" data-msg="roi"></span>',
        f'<a class="btn" href="descargas/{XLSX["roi"]}" download>Descargar versión completa .xlsx</a>')
    assert "data-dl=" not in cuerpo, "No se reemplazaron los botones de descarga"

    # 3) Quitar el bloque JS de descargas (FILES ... primer '}));').
    i = cuerpo.index("const FILES")
    j = cuerpo.index("}));", i) + len("}));")
    cuerpo = cuerpo[:i] + cuerpo[j:]
    assert "b64" not in cuerpo

    # 4) La demo vive en claude.ai (pide iniciar sesión): ofrecer demo en vivo.
    cuerpo = re.sub(r'<a class="btn ghost" href="https://claude\.ai/artifact/[^"]+">Abrir la demo</a>',
                    f'<a class="btn ghost" href="{LINKEDIN}">Pedir una demo en vivo</a>', cuerpo)
    assert "claude.ai" not in cuerpo

    # 5) Pie con año y enlace a LinkedIn.
    cuerpo = cuerpo.replace(
        "<span>Las demos y ejemplos usan datos ficticios.</span>",
        f'<span>Las demos y ejemplos usan datos ficticios. · <a href="{LINKEDIN}">LinkedIn</a> · © 2026</span>')

    # 6) Sección "Casos" (solo en el sitio independiente: enlaza a una página aparte).
    cuerpo = cuerpo.replace('<a href="#herramientas">Herramientas</a>',
                            '<a href="#herramientas">Herramientas</a><a href="#casos">Casos</a>', 1)
    ancla = '<section class="band sec" id="servicios"'
    assert ancla in cuerpo
    cuerpo = cuerpo.replace(ancla, SECCION_CASOS + "\n" + ancla, 1)

    # 7) Enlaces externos en pestaña nueva.
    cuerpo = cuerpo.replace(f'href="{LINKEDIN}"', f'href="{LINKEDIN}" target="_blank" rel="noopener"')

    head = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{TITULO}</title>
<meta name="description" content="{DESCRIPCION}">
<link rel="canonical" href="{DOMINIO}/">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_PE">
<meta property="og:title" content="{TITULO}">
<meta property="og:description" content="{DESCRIPCION}">
<meta property="og:url" content="{DOMINIO}/">
<meta property="og:image" content="{DOMINIO}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>html{{scroll-behavior:smooth}}body{{margin:0}}[id]{{scroll-margin-top:72px}}</style>
"""
    return head + cabeza.strip() + "\n</head>\n<body>\n" + cuerpo.strip() + "\n</body>\n</html>\n"


def favicon() -> str:
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="12" fill="#0F2A33"/>'
            '<rect x="10" y="18" width="26" height="8" rx="2" fill="#F4F7F8"/>'
            '<rect x="22" y="30" width="22" height="8" rx="2" fill="#F4F7F8"/>'
            '<rect x="30" y="42" width="16" height="8" rx="2" fill="#5FB3C4"/>'
            '<rect x="50" y="12" width="4" height="40" fill="#F2A93B"/>'
            '<path d="M54 12 l8 4 l-8 4 z" fill="#F2A93B"/></svg>')


def fuente(bold: bool, size: int):
    for nombre in (["arialbd.ttf", "Arial Bold.ttf"] if bold else ["arial.ttf", "Arial.ttf"]):
        for carpeta in (Path("C:/Windows/Fonts"), Path("/Library/Fonts"), Path("/usr/share/fonts/truetype/msttcorefonts")):
            if (carpeta / nombre).exists():
                return ImageFont.truetype(str(carpeta / nombre), size)
    return ImageFont.load_default(size)


def og_image(destino: Path):
    W, H = 1200, 630
    piedra, tinta, ladrillo, gris = "#F4F7F8", "#0F2A33", "#C77700", "#BFD3D8"
    im = Image.new("RGB", (W, H), piedra)
    d = ImageDraw.Draw(im)
    fm = fuente(True, 46)
    d.text((72, 58), "Proyect", font=fm, fill=tinta)
    x_ia = 72 + d.textlength("Proyect", font=fm)
    d.text((x_ia, 58), "IA", font=fm, fill=ladrillo)
    d.text((x_ia + d.textlength("IA ", font=fm), 58), "Studio", font=fm, fill=tinta)
    d.text((72, 116), "por Walter Becerra · PMP", font=fuente(False, 30), fill="#4C6670")
    f = fuente(True, 66)
    for k, linea in enumerate(["Proyectos y equipos comerciales", "que deciden con datos"]):
        d.text((72, 200 + k * 80), linea, font=f, fill=tinta)
    # mini cronograma
    y0, x0, x1 = 420, 72, 1040
    barras = [(0.00, 0.30, 0), (0.30, 0.62, 0), (0.62, 0.80, 1),
              (0.10, 0.40, 0), (0.40, 0.85, 1)]
    for n, (a, b, futuro) in enumerate(barras):
        fila = 0 if n < 3 else 1
        xa, xb = x0 + a * (x1 - x0), x0 + b * (x1 - x0)
        d.rounded_rectangle((xa, y0 + fila * 58, xb - 6, y0 + fila * 58 + 38), 5, fill=gris if futuro else "#12505F")
    hoy = x0 + 0.56 * (x1 - x0)
    for yy in range(y0 - 16, y0 + 116, 14):
        d.line((hoy, yy, hoy, yy + 7), fill=ladrillo, width=4)
    gl = x0 + 0.95 * (x1 - x0)
    d.line((gl, y0 - 20, gl, y0 + 116), fill=ladrillo, width=6)
    d.polygon([(gl, y0 - 20), (gl + 52, y0 - 6), (gl, y0 + 8)], fill=ladrillo)
    d.text((72, 572), "Checklist go-live ERP · Calculadora ROI de promociones · PMO con IA", font=fuente(False, 26), fill="#4C6670")
    im.save(destino, optimize=True)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "descargas").mkdir(parents=True)
    (OUT / "index.html").write_text(construir_html(), encoding="utf-8")
    for nombre in XLSX.values():
        shutil.copy2(BASE / "construccion" / "recursos" / nombre, OUT / "descargas" / nombre)
    (OUT / "caso-dotacion.html").write_text(con_mas_casos(construir_caso(), "caso-dotacion.html"), encoding="utf-8")
    cajas = PAGINA_CAJAS.read_text(encoding="utf-8").replace("https://proyectiastudio.com", DOMINIO)
    (OUT / "caso-cajas.html").write_text(con_mas_casos(cajas, "caso-cajas.html"), encoding="utf-8")
    for nombre in DESCARGAS_CASO:
        shutil.copy2(CASO / nombre, OUT / "descargas" / nombre)
    (OUT / "favicon.svg").write_text(favicon(), encoding="utf-8")
    og_image(OUT / "og-image.png")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMINIO}/sitemap.xml\n", encoding="utf-8")
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"<url><loc>{DOMINIO}/</loc></url><url><loc>{DOMINIO}/caso-dotacion.html</loc></url>"
        f"<url><loc>{DOMINIO}/caso-cajas.html</loc></url></urlset>\n", encoding="utf-8")
    print("Sitio generado en", OUT, "para", DOMINIO)
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            print(f"  {p.relative_to(OUT)}  {p.stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    main()
