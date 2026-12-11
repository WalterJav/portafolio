"""Construye casos/dotacion-tienda/Dotacion_Tienda_Demanda.xlsx a partir de datos/*.csv.
Correr antes: caso_dotacion_datos.py
"""
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

BASE = Path(__file__).resolve().parent.parent / "casos" / "dotacion-tienda"
D = BASE / "datos"
OUT = BASE / "Dotacion_Tienda_Demanda.xlsx"

F = "Arial"
PET, AMB, INK, MUTE = "12505F", "E09A1F", "0F2A33", "4C6670"
f_t = Font(name=F, size=16, bold=True, color=INK)
f_h = Font(name=F, size=10, bold=True, color="FFFFFF")
f_b = Font(name=F, size=10, color=INK)
f_in = Font(name=F, size=10, color="0000FF")
f_m = Font(name=F, size=9, italic=True, color=MUTE)
fill_h = PatternFill("solid", fgColor=PET)
fill_in = PatternFill("solid", fgColor="FFF2CC")
fill_k = PatternFill("solid", fgColor="E1EAEC")
thin = Side(style="thin", color="D5E0E3")
box = Border(left=thin, right=thin, top=thin, bottom=thin)
PCT = '0.0%'
NUM = '#,##0'
SOL = '"S/ "#,##0;[Red]-"S/ "#,##0;"-"'


def leer(n):
    with open(D / n, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cabecera(ws, fila, cols, anchos=None):
    for i, c in enumerate(cols, 1):
        x = ws.cell(fila, i, c)
        x.font, x.fill, x.border = f_h, fill_h, box
        x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[fila].height = 30
    if anchos:
        for i, w in enumerate(anchos, 1):
            ws.column_dimensions[get_column_letter(i)].width = w


dot = leer("dotacion_semana.csv")
res = leer("resumen_tiendas.csv")
sol = leer("solicitud_personal.csv")
ev = leer("evaluacion_modelo.csv")
hist = leer("historico_horario.csv")
prop = {}
import json
caso = json.loads((D / "caso.json").read_text(encoding="utf-8"))
dias = caso["dias"]
for t, di, h, req, prg, pp, tk in caso["filas"]:
    prop[(t, dias[di], h)] = pp
nombres = {t["id"]: t["nombre"] for t in caso["tiendas"]}

wb = Workbook()

# ---------------- Cómo usar ----------------
ws = wb.active
ws.title = "Cómo usar"
ws.sheet_view.showGridLines = False
ws.column_dimensions["B"].width = 110
ws["B2"] = "Dotación de tienda según la demanda"
ws["B2"].font = f_t
txt = [
    "Caso demo de ProyectIA Studio · cadena retail FICTICIA (Andina) · datos sintéticos, no de una empresa real.",
    "",
    "Pregunta de negocio: ¿cuántas personas necesito en cada tienda, cada día y cada hora, y qué personal debo solicitar?",
    "",
    "Flujo del libro:",
    "1. Parámetros: estándares de productividad, mínimos por hora y costo de la hora-persona (celdas amarillas, texto azul).",
    "2. Dotación: pronóstico de tickets y ventas por hora (modelo) -> personal requerido (fórmulas) vs. programado -> brecha.",
    "3. Resumen: cobertura, horas faltantes y sobrantes y venta por hora-hombre, por tienda: plantilla actual vs. propuesta.",
    "4. Mapa de brechas: elige una tienda y ve en qué días y horas faltan (rojo) o sobran (azul) personas.",
    "5. Solicitud: turnos part-time de 4 horas que hay que pedir para cubrir los picos.",
    "6. Modelo: cómo se pronosticó y cuánto se equivoca (MAPE) frente a 'copiar la semana pasada'.",
    "",
    "Si cambias un parámetro, el requerido y las brechas se recalculan solos.",
    "Para recalcular también la PROPUESTA y la SOLICITUD, importa la macro (archivo Macro_SolicitudPersonal.bas):",
    "   Alt+F11 -> Archivo -> Importar archivo -> Macro_SolicitudPersonal.bas -> cierra el editor ->",
    "   guarda el libro como .xlsm -> Alt+F8 -> GenerarSolicitud -> Ejecutar.",
    "",
    "Regla de la propuesta: cada turno (10-16 y 16-22) se dimensiona con el mínimo requerido de ESE día; los picos se cubren",
    "con part-time de 4 h solo si el bloque cubre déficit en al menos 3 de sus 4 horas (parámetro editable).",
]
for i, l in enumerate(txt, 4):
    ws.cell(i, 2, l).font = f_b

# ---------------- Parámetros ----------------
wp = wb.create_sheet("Parámetros")
wp.sheet_view.showGridLines = False
wp.column_dimensions["B"].width = 46
wp.column_dimensions["C"].width = 14
wp.column_dimensions["D"].width = 60
wp["B2"] = "Parámetros"
wp["B2"].font = f_t
p = caso["parametros"]
params = [
    ("Tickets por cajero-hora", p["prod_caja"], "Estándar de productividad de cajas (supuesto del caso)."),
    ("Venta por persona de piso-hora (S/)", p["venta_piso"], "Estándar para reposición y atención en piso (supuesto)."),
    ("Mínimo de cajeros por hora", p["min_caja"], "Por seguridad y continuidad de atención."),
    ("Mínimo de personal de piso por hora", p["min_piso"], ""),
    ("Costo hora-persona (S/)", p["costo_hora"], "Incluye cargas sociales (supuesto)."),
    ("Umbral part-time (horas con déficit de 4)", 3, "Usado por la macro: 3 = el bloque debe cubrir déficit en 3 de sus 4 horas."),
]
for i, (a, b, c) in enumerate(params, 4):
    wp.cell(i, 2, a).font = f_b
    x = wp.cell(i, 3, b)
    x.font, x.fill, x.border = f_in, fill_in, box
    wp.cell(i, 4, c).font = f_m
wp["C8"].number_format = '0.00'
wp["B11"] = "Fuente de los valores: supuestos del caso demo, no datos de una empresa real."
wp["B11"].font = f_m
P = "'Parámetros'!"

# ---------------- Dotación ----------------
wd = wb.create_sheet("Dotación")
wd["A1"] = "Dotación por tienda, día y hora · semana del " + p["semana"]
wd["A1"].font = f_t
wd["A2"] = ("Azul = dato de entrada (pronóstico del modelo, turno programado, propuesta). Negro = fórmula. "
            "Brecha negativa = faltan personas.")
wd["A2"].font = f_m
cols = ["Tienda", "Fecha", "Día", "Hora", "Tickets pron.", "Ventas pron. (S/)", "Cajeros req.",
        "Piso req.", "Requerido total", "Programado actual", "Brecha actual", "Faltan (actual)",
        "Sobran (actual)", "Propuesta", "Brecha propuesta", "Faltan (prop.)", "Sobran (prop.)"]
HR = 5
cabecera(wd, HR, cols, [8, 11, 6, 6, 9, 11, 9, 8, 10, 11, 9, 9, 9, 10, 10, 9, 9])
r0 = HR + 1
for i, x in enumerate(dot):
    r = r0 + i
    vals = [x["tienda"], x["fecha"], x["dia"], int(x["hora"]), int(x["tickets_pron"]), int(x["ventas_pron"])]
    for c, v in enumerate(vals, 1):
        wd.cell(r, c, v).font = f_in if c in (5, 6) else f_b
    wd.cell(r, 7, f"=MAX({P}$C$6,ROUNDUP(E{r}/{P}$C$4,0))")
    wd.cell(r, 8, f"=MAX({P}$C$7,ROUNDUP(F{r}/{P}$C$5,0))")
    wd.cell(r, 9, f"=G{r}+H{r}")
    wd.cell(r, 10, int(x["prog_total"])).font = f_in
    wd.cell(r, 11, f"=J{r}-I{r}")
    wd.cell(r, 12, f"=MAX(0,-K{r})")
    wd.cell(r, 13, f"=MAX(0,K{r})")
    wd.cell(r, 14, prop[(x["tienda"], x["dia"], int(x["hora"]))]).font = f_in
    wd.cell(r, 15, f"=N{r}-I{r}")
    wd.cell(r, 16, f"=MAX(0,-O{r})")
    wd.cell(r, 17, f"=MAX(0,O{r})")
    for c in range(7, 18):
        if c not in (10, 14):
            wd.cell(r, c).font = f_b
    wd.cell(r, 6).number_format = NUM
rN = r0 + len(dot) - 1
wd.freeze_panes = wd.cell(r0, 5)
wd.auto_filter.ref = f"A{HR}:Q{rN}"
red = PatternFill("solid", fgColor="F8D7D3")
blu = PatternFill("solid", fgColor="DCEBEE")
for col in ("K", "O"):
    rng = f"{col}{r0}:{col}{rN}"
    wd.conditional_formatting.add(rng, CellIsRule(operator="lessThan", formula=["0"], fill=red))
    wd.conditional_formatting.add(rng, CellIsRule(operator="greaterThan", formula=["0"], fill=blu))
DR = lambda col: f"'Dotación'!${col}${r0}:${col}${rN}"

# ---------------- Resumen ----------------
wr = wb.create_sheet("Resumen", 1)
wr.sheet_view.showGridLines = False
wr["B2"] = "Resumen por tienda · plantilla actual vs. propuesta"
wr["B2"].font = f_t
wr["B3"] = "Cobertura = horas requeridas cubiertas / horas requeridas. Venta por HH = ventas pronosticadas / horas programadas."
wr["B3"].font = f_m
cols = ["Tienda", "Nombre", "Ciudad", "Horas req.", "Horas actual", "Faltan actual", "Sobran actual",
        "Cobertura actual", "Horas propuesta", "Faltan prop.", "Sobran prop.", "Cobertura prop.",
        "Venta/HH actual", "Venta/HH prop.", "Dif. costo semanal (S/)", "Turnos part-time"]
HR2 = 5
for i, c in enumerate(cols, 2):
    x = wr.cell(HR2, i, c)
    x.font, x.fill, x.border = f_h, fill_h, box
    x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
wr.row_dimensions[HR2].height = 32
for i, w in enumerate([8, 20, 10, 9, 9, 9, 9, 10, 10, 9, 9, 10, 10, 10, 12, 10], 2):
    wr.column_dimensions[get_column_letter(i)].width = w
ntr = {t["tienda"]: int(t["parttime_turnos"]) for t in res}
for i, t in enumerate(caso["tiendas"]):
    r = HR2 + 1 + i
    wr.cell(r, 2, t["id"])
    wr.cell(r, 3, t["nombre"])
    wr.cell(r, 4, t["ciudad"])
    wr.cell(r, 5, f"=SUMIFS({DR('I')},{DR('A')},$B{r})")
    wr.cell(r, 6, f"=SUMIFS({DR('J')},{DR('A')},$B{r})")
    wr.cell(r, 7, f"=SUMIFS({DR('L')},{DR('A')},$B{r})")
    wr.cell(r, 8, f"=SUMIFS({DR('M')},{DR('A')},$B{r})")
    wr.cell(r, 9, f"=IF(E{r}=0,0,1-G{r}/E{r})")
    wr.cell(r, 10, f"=SUMIFS({DR('N')},{DR('A')},$B{r})")
    wr.cell(r, 11, f"=SUMIFS({DR('P')},{DR('A')},$B{r})")
    wr.cell(r, 12, f"=SUMIFS({DR('Q')},{DR('A')},$B{r})")
    wr.cell(r, 13, f"=IF(E{r}=0,0,1-K{r}/E{r})")
    wr.cell(r, 14, f"=IF(F{r}=0,0,SUMIFS({DR('F')},{DR('A')},$B{r})/F{r})")
    wr.cell(r, 15, f"=IF(J{r}=0,0,SUMIFS({DR('F')},{DR('A')},$B{r})/J{r})")
    wr.cell(r, 16, f"=(J{r}-F{r})*{P}$C$8")
    wr.cell(r, 17, f"=COUNTIF('Solicitud'!$A$6:$A$2000,$B{r})")
rT = HR2 + 1 + len(caso["tiendas"])
rA, rB = HR2 + 1, rT - 1
wr.cell(rT, 2, "Total")
for c in "EFGHJKLP":
    col = ord(c) - 64
    wr.cell(rT, col, f"=SUM({c}{rA}:{c}{rB})")
wr.cell(rT, 9, f"=IF(E{rT}=0,0,1-G{rT}/E{rT})")
wr.cell(rT, 13, f"=IF(E{rT}=0,0,1-K{rT}/E{rT})")
wr.cell(rT, 14, f"=IF(F{rT}=0,0,SUM({DR('F')})/F{rT})")
wr.cell(rT, 15, f"=IF(J{rT}=0,0,SUM({DR('F')})/J{rT})")
wr.cell(rT, 17, f"=SUM(Q{rA}:Q{rB})")
for r in range(rA, rT + 1):
    for c in range(2, 18):
        x = wr.cell(r, c)
        x.font = Font(name=F, size=10, color=INK, bold=(r == rT))
        x.border = box
        if r == rT:
            x.fill = fill_k
    for c in (9, 13):
        wr.cell(r, c).number_format = PCT
    for c in (5, 6, 7, 8, 10, 11, 12):
        wr.cell(r, c).number_format = NUM
    for c in (14, 15):
        wr.cell(r, c).number_format = '"S/ "#,##0'
    wr.cell(r, 16).number_format = SOL
wr.cell(rT + 2, 2, "Dif. costo semanal negativa = la propuesta usa menos horas que la plantilla actual.").font = f_m
ch = BarChart()
ch.type = "col"
ch.title = "Cobertura de horas requeridas: actual vs. propuesta"
ch.y_axis.title = "Cobertura"
ch.y_axis.number_format = '0%'
ch.y_axis.scaling.min = 0.8
ch.y_axis.scaling.max = 1.0
data = Reference(wr, min_col=9, min_row=HR2, max_row=rB)
data2 = Reference(wr, min_col=13, min_row=HR2, max_row=rB)
ch.add_data(data, titles_from_data=True)
ch.add_data(data2, titles_from_data=True)
ch.set_categories(Reference(wr, min_col=2, min_row=rA, max_row=rB))
ch.series[0].graphicalProperties.solidFill = "BFD3D8"
ch.series[1].graphicalProperties.solidFill = PET
ch.roundedCorners = False
ch.legend.position = "b"
ch.legend.overlay = False
ch.title.overlay = False
ch.x_axis.delete = False
ch.y_axis.delete = False
ch.height, ch.width = 7.5, 18
wr.add_chart(ch, f"B{rT + 4}")

# ---------------- Mapa de brechas ----------------
wm = wb.create_sheet("Mapa de brechas", 2)
wm.sheet_view.showGridLines = False
wm["B2"] = "Mapa de brechas por día y hora"
wm["B2"].font = f_t
wm["B3"] = "Tienda:"
wm["B3"].font = f_b
wm["C3"] = "T01"
wm["C3"].font, wm["C3"].fill, wm["C3"].border = f_in, fill_in, box
dv = DataValidation(type="list", formula1='"' + ",".join(t["id"] for t in caso["tiendas"]) + '"', allow_blank=False)
wm.add_data_validation(dv)
dv.add("C3")
wm["D3"] = '=IFERROR(INDEX(Resumen!$C$6:$C$11,MATCH(C3,Resumen!$B$6:$B$11,0)),"")'
wm["D3"].font = f_b
horas = caso["horas"]


def mapa(fila0, titulo, col_brecha):
    wm.cell(fila0, 2, titulo).font = Font(name=F, size=11, bold=True, color=INK)
    wm.cell(fila0 + 1, 2, "Día / hora").font = f_h
    wm.cell(fila0 + 1, 2).fill = fill_h
    for j, h in enumerate(horas):
        x = wm.cell(fila0 + 1, 3 + j, h)
        x.font, x.fill = f_h, fill_h
        x.alignment = Alignment(horizontal="center")
    for i, dname in enumerate(dias):
        r = fila0 + 2 + i
        wm.cell(r, 2, dname).font = Font(name=F, size=10, bold=True, color=INK)
        for j in range(len(horas)):
            c = 3 + j
            hc = f"{get_column_letter(c)}${fila0 + 1}"
            x = wm.cell(r, c, f"=SUMIFS({DR(col_brecha)},{DR('A')},$C$3,{DR('C')},$B{r},{DR('D')},{hc})")
            x.font, x.border = f_b, box
            x.alignment = Alignment(horizontal="center")
    rng = f"C{fila0 + 2}:{get_column_letter(2 + len(horas))}{fila0 + 8}"
    wm.conditional_formatting.add(rng, ColorScaleRule(start_type="num", start_value=-4, start_color="E05A47",
                                                      mid_type="num", mid_value=0, mid_color="FFFFFF",
                                                      end_type="num", end_value=4, end_color="5FB3C4"))


mapa(5, "Plantilla actual (personas programadas − requeridas)", "K")
mapa(16, "Propuesta (personas propuestas − requeridas)", "O")
wm["B27"] = "Rojo = faltan personas · Blanco = cuadra · Azul = sobran personas."
wm["B27"].font = f_m
for j in range(len(horas)):
    wm.column_dimensions[get_column_letter(3 + j)].width = 6
wm.column_dimensions["B"].width = 12

# ---------------- Solicitud ----------------
wsol = wb.create_sheet("Solicitud", 3)
wsol["A1"] = "Solicitud de personal part-time (turnos de 4 horas)"
wsol["A1"].font = f_t
wsol["A2"] = "Generada por el modelo del caso. Con la macro GenerarSolicitud se recalcula a partir de los parámetros."
wsol["A2"].font = f_m
cabecera(wsol, 5, ["Tienda", "Fecha", "Día", "Turno part-time"], [10, 12, 8, 18])
for i, s in enumerate(sol):
    for c, k in enumerate(["tienda", "fecha", "dia", "turno_parttime_4h"], 1):
        wsol.cell(6 + i, c, s[k]).font = f_b
wsol.freeze_panes = "A6"

# ---------------- Modelo ----------------
wmo = wb.create_sheet("Modelo")
wmo.sheet_view.showGridLines = False
wmo.column_dimensions["B"].width = 14
wmo.column_dimensions["C"].width = 18
wmo.column_dimensions["D"].width = 24
wmo["B2"] = "Modelo de pronóstico"
wmo["B2"].font = f_t
lines = [
    "Pronóstico de tickets y ventas por tienda, día y hora = promedio ponderado de las 4 últimas semanas",
    "del mismo día y hora (pesos 40 %, 30 %, 20 %, 10 %) × factor de tendencia de la tienda",
    "(últimas 4 semanas vs. 4 anteriores, acotado entre 0,95 y 1,10).",
    "Prueba: se pronosticó la última semana del histórico usando solo las anteriores y se comparó con lo real.",
    "Base de comparación: 'misma hora de la semana pasada', la práctica manual habitual.",
]
for i, l in enumerate(lines, 4):
    wmo.cell(i, 2, l).font = f_b
cabecera_row = 10
for i, c in enumerate(["Tienda", "MAPE modelo", "MAPE semana pasada"], 2):
    x = wmo.cell(cabecera_row, i, c)
    x.font, x.fill, x.border = f_h, fill_h, box
for i, e in enumerate(ev):
    r = cabecera_row + 1 + i
    wmo.cell(r, 2, e["tienda"]).font = Font(name=F, size=10, color=INK, bold=e["tienda"] == "TOTAL")
    for c, k in ((3, "mape_modelo_pct"), (4, "mape_semana_pasada_pct")):
        x = wmo.cell(r, c, float(e[k]) / 100)
        x.number_format, x.font, x.border = PCT, f_b, box
wmo.cell(cabecera_row + len(ev) + 2, 2,
         "MAPE = error porcentual absoluto medio por hora. Menor es mejor.").font = f_m

# ---------------- Histórico ----------------
wh = wb.create_sheet("Histórico")
cabecera(wh, 1, ["Tienda", "Fecha", "Día", "Hora", "Tickets", "Ventas (S/)", "Semana"], [8, 11, 6, 6, 9, 11, 8])
for i, x in enumerate(hist, 2):
    wh.append([x["tienda"], x["fecha"], x["dia"], int(x["hora"]), int(x["tickets"]), int(x["ventas_soles"]), int(x["semana"])])
wh.freeze_panes = "A2"

wb.save(OUT)
print("OK", OUT, "filas dotación", len(dot), "solicitudes", len(sol))
