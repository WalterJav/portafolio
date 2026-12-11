# Genera Calculadora_ROI_Promocion.xlsx (recurso gratuito de la web)
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference
from openpyxl.formatting.rule import CellIsRule

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "construccion", "recursos", "Calculadora_ROI_Promocion.xlsx")
F = "Arial"
INK, MUTED, BRICK = "1A1A1A", "6B6862", "C8371E"
INPUT = PatternFill("solid", fgColor="FFF7D6")
HEAD = PatternFill("solid", fgColor="1A1A1A")
PALE = PatternFill("solid", fgColor="F6F4F1")
thin = Side(style="thin", color="D4D0C8")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
MON = '"S/ "#,##0;[Red]-"S/ "#,##0;"-"'
MON2 = '"S/ "#,##0.00;[Red]-"S/ "#,##0.00;"-"'
PCT = '0%;[Red]-0%;"0%"'

wb = Workbook()
w0 = wb.active
w0.title = "Cómo usar"
w0.sheet_view.showGridLines = False
w0.column_dimensions["A"].width = 3
w0.column_dimensions["B"].width = 100
txt = [
    ("Calculadora de ROI de una promoción", Font(name=F, size=18, bold=True, color=INK)),
    ("¿La promoción gana plata o solo mueve volumen? Calcula el resultado incremental y el aumento de ventas que necesitas para no perder.", Font(name=F, size=11, color=MUTED)),
    ("", None),
    ("Cómo usarla", Font(name=F, size=13, bold=True, color=BRICK)),
    ("1. En la hoja Calculadora, reemplaza los datos de ejemplo de las celdas amarillas (texto azul) con los de tu promoción.", None),
    ("2. Lee el resultado neto, el ROI y el aumento de ventas de equilibrio a la derecha.", None),
    ("3. La tabla de escenarios muestra cómo cambia el resultado según el aumento de ventas que logres.", None),
    ("4. La segunda tabla muestra cuánto tendrían que subir las ventas para no perder, con distintos descuentos.", None),
    ("", None),
    ("Qué calcula", Font(name=F, size=13, bold=True, color=BRICK)),
    ("Margen de la promoción = unidades vendidas en promoción × (precio con descuento − costo unitario).", None),
    ("Ganancia incremental = margen de la promoción − margen que habrías hecho sin promoción − margen perdido por canibalización − margen perdido por compra adelantada.", None),
    ("Resultado neto = ganancia incremental − costos fijos de la actividad (exhibición, material POP, impulsadoras, fee del canal).", None),
    ("Inversión total = descuento entregado sobre todas las unidades + costos fijos.  ROI = resultado neto / inversión total.", None),
    ("Aumento de equilibrio = el incremento de ventas con el que el resultado neto es cero.", None),
    ("", None),
    ("Supuestos", Font(name=F, size=13, bold=True, color=BRICK)),
    ("Los productos canibalizados tienen el mismo margen unitario que el promocionado. La compra adelantada se mide como % de las ventas base del periodo.", None),
    ("Los datos de ejemplo son ficticios (shampoo 400 ml en autoservicio). No representan a ninguna marca.", None),
    ("", None),
    ("Walter Becerra · Proyectos, procesos y datos · Uso libre en tus análisis; no redistribuir como producto.", Font(name=F, size=10, color=MUTED)),
]
for i, (t, f) in enumerate(txt, start=2):
    c = w0.cell(row=i, column=2, value=t)
    c.font = f or Font(name=F, size=11, color=INK)
    c.alignment = Alignment(wrap_text=True, vertical="top")

ws = wb.create_sheet("Calculadora")
ws.sheet_view.showGridLines = False
for k, v in {"A": 3, "B": 40, "C": 16, "D": 4, "E": 38, "F": 16, "G": 4, "H": 16, "I": 16, "J": 16}.items():
    ws.column_dimensions[k].width = v
ws["B2"] = "Calculadora de ROI de una promoción"
ws["B2"].font = Font(name=F, size=16, bold=True, color=INK)
ws["B3"] = "Celdas amarillas con texto azul = datos de ejemplo para reemplazar. Todo lo demás se calcula."
ws["B3"].font = Font(name=F, size=9, italic=True, color=MUTED)

def head(cell, text):
    ws[cell] = text
    ws[cell].font = Font(name=F, size=11, bold=True, color=BRICK)

head("B5", "Datos de la promoción")
inputs = [
    ("Producto / actividad", "Shampoo 400 ml – autoservicio", "@", "Texto libre"),
    ("Precio de venta al canal (por unidad)", 14.00, MON2, "Sin IGV, precio neto que recibe la marca"),
    ("Costo variable unitario", 7.70, MON2, "Costo de producción y distribución por unidad"),
    ("Ventas base sin promoción (unidades por semana)", 1200, "#,##0", "Promedio de semanas comparables sin promoción"),
    ("Duración de la promoción (semanas)", 4, "0", ""),
    ("Descuento sobre el precio", 0.20, "0%", ""),
    ("Aumento de ventas esperado (uplift)", 0.60, "0%", "Sobre las ventas base durante la promoción"),
    ("Canibalización de otros productos propios", 0.15, "0%", "% de las unidades incrementales que vienen de tus otros SKU"),
    ("Caída posterior por compra adelantada", 0.10, "0%", "% de las ventas base del periodo que se pierde después"),
    ("Costo de exhibición adicional", 2500, MON, "Cabeceras, islas, espacio pagado"),
    ("Material POP", 800, MON, ""),
    ("Impulsadoras / personal en tienda", 3200, MON, ""),
    ("Fee o aporte al canal", 1500, MON, ""),
]
R = {}
for i, (lab, val, fmt, note) in enumerate(inputs, start=6):
    ws.cell(row=i, column=2, value=lab).font = Font(name=F, size=10, color=INK)
    c = ws.cell(row=i, column=3, value=val)
    c.fill = INPUT
    c.font = Font(name=F, size=10, color="0000FF")
    c.number_format = fmt
    c.border = BOX
    c.alignment = Alignment(horizontal="right")
    if note:
        ws.cell(row=i, column=2).comment = None
    R[lab] = f"$C${i}"
P, CV, BW, SEM, D, U, K, DIP = (R[k] for k in [
    "Precio de venta al canal (por unidad)", "Costo variable unitario", "Ventas base sin promoción (unidades por semana)",
    "Duración de la promoción (semanas)", "Descuento sobre el precio", "Aumento de ventas esperado (uplift)",
    "Canibalización de otros productos propios", "Caída posterior por compra adelantada"])
FIX = "SUM($C$15:$C$18)"
ws["B20"] = "Notas de los datos"
ws["B20"].font = Font(name=F, size=9, bold=True, color=MUTED)
for i, (lab, note) in enumerate([(x[0], x[3]) for x in inputs[1:] if x[3]], start=21):
    ws.cell(row=i, column=2, value=f"{lab}: {note}.").font = Font(name=F, size=8, color=MUTED)
    ws.cell(row=i, column=2).alignment = Alignment(wrap_text=True)

head("E5", "Resultado")
outs = [
    ("Unidades base del periodo", f"={BW}*{SEM}", "#,##0"),
    ("Unidades vendidas en promoción", f"=F6*(1+{U})", "#,##0"),
    ("Unidades incrementales", "=F7-F6", "#,##0"),
    ("Margen unitario normal", f"={P}-{CV}", MON2),
    ("Margen unitario en promoción", f"={P}*(1-{D})-{CV}", MON2),
    ("Margen sin promoción", "=F6*F9", MON),
    ("Margen con promoción", "=F7*F10", MON),
    ("Margen perdido por canibalización", f"=F8*{K}*F9", MON),
    ("Margen perdido por compra adelantada", f"=F6*{DIP}*F9", MON),
    ("Ganancia incremental antes de costos fijos", "=F12-F11-F13-F14", MON),
    ("Costos fijos de la actividad", f"={FIX}", MON),
    ("Resultado neto de la promoción", "=F15-F16", MON),
    ("Inversión total (descuento + costos fijos)", f"=F7*{P}*{D}+F16", MON),
    ("ROI de la promoción", "=IF(F18=0,0,F17/F18)", PCT),
    ("Aumento de ventas de equilibrio", f"=IF(F10-{K}*F9<=0,\"No se alcanza\",(F16+F6*(F9+{DIP}*F9-F10))/(F6*(F10-{K}*F9)))", "0%"),
]
for i, (lab, fml, fmt) in enumerate(outs, start=6):
    ws.cell(row=i, column=5, value=lab).font = Font(name=F, size=10, color=INK)
    c = ws.cell(row=i, column=6, value=fml)
    c.font = Font(name=F, size=10, color=INK)
    c.number_format = fmt
    c.border = BOX
    c.alignment = Alignment(horizontal="right")
for r in (17, 19, 20):
    ws.cell(row=r, column=5).font = Font(name=F, size=11, bold=True, color=INK)
    ws.cell(row=r, column=6).font = Font(name=F, size=12, bold=True, color=INK)
    ws.cell(row=r, column=6).fill = PALE
ws["E22"] = '=IF(F17>=0,"La promoción es rentable con estos supuestos.","La promoción pierde dinero: necesitas un aumento de ventas de "&IF(ISNUMBER(F20),TEXT(F20,"0%"),"más del posible")&" para no perder.")'
ws.merge_cells("E22:F23")
ws["E22"].font = Font(name=F, size=10, bold=True, color=BRICK)
ws["E22"].alignment = Alignment(wrap_text=True, vertical="top")

# Escenarios de uplift
head("H5", "Escenarios: aumento de ventas")
for j, h in enumerate(["Aumento", "Resultado neto", "ROI"]):
    c = ws.cell(row=6, column=8 + j, value=h)
    c.font = Font(name=F, size=10, bold=True, color="FFFFFF")
    c.fill = HEAD
    c.border = BOX
ups = [0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5]
for i, u in enumerate(ups, start=7):
    ws.cell(row=i, column=8, value=u).number_format = "0%"
    res = f"($F$6*(1+H{i}))*$F$10-$F$11-($F$6*H{i})*{K}*$F$9-$F$14-$F$16"
    ws.cell(row=i, column=9, value=f"={res}").number_format = MON
    ws.cell(row=i, column=10, value=f"=IF(($F$6*(1+H{i}))*{P}*{D}+$F$16=0,0,({res})/(($F$6*(1+H{i}))*{P}*{D}+$F$16))").number_format = PCT
    for j in (8, 9, 10):
        ws.cell(row=i, column=j).font = Font(name=F, size=10, color=INK)
        ws.cell(row=i, column=j).border = BOX
ws.conditional_formatting.add("I7:I17", CellIsRule(operator="lessThan", formula=["0"], font=Font(color=BRICK)))

head("H20", "Aumento de equilibrio según descuento")
for j, h in enumerate(["Descuento", "Aumento necesario", ""]):
    if h:
        c = ws.cell(row=21, column=8 + j, value=h)
        c.font = Font(name=F, size=10, bold=True, color="FFFFFF")
        c.fill = HEAD
        c.border = BOX
for i, d in enumerate([0.05, 0.10, 0.15, 0.20, 0.25, 0.30], start=22):
    ws.cell(row=i, column=8, value=d).number_format = "0%"
    mp = f"({P}*(1-H{i})-{CV})"
    ws.cell(row=i, column=9, value=f'=IF({mp}-{K}*$F$9<=0,"No se alcanza",($F$16+$F$6*($F$9+{DIP}*$F$9-{mp}))/($F$6*({mp}-{K}*$F$9)))').number_format = "0%"
    for j in (8, 9):
        ws.cell(row=i, column=j).font = Font(name=F, size=10, color=INK)
        ws.cell(row=i, column=j).border = BOX
ws["H29"] = "Con el margen, la canibalización y los costos fijos de arriba."
ws["H29"].font = Font(name=F, size=8, italic=True, color=MUTED)

ch = LineChart()
ch.title = "Resultado neto según aumento de ventas"
ch.y_axis.title = "Resultado neto (S/)"
ch.x_axis.title = "Aumento de ventas"
ch.add_data(Reference(ws, min_col=9, min_row=6, max_row=17), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=8, min_row=7, max_row=17))
ch.legend = None
ch.roundedCorners = False
ch.title.overlay = False
ch.x_axis.title.overlay = False
ch.y_axis.title.overlay = False
ch.x_axis.delete = False
ch.y_axis.delete = False
ch.y_axis.numFmt = '#,##0'
ch.x_axis.number_format = "0%"
ch.series[0].graphicalProperties.line.solidFill = BRICK
ch.series[0].graphicalProperties.line.width = 28000
ch.height, ch.width = 7.5, 16
ws.add_chart(ch, "B35")

ws.sheet_properties.tabColor = BRICK
os.makedirs(os.path.dirname(OUT), exist_ok=True)
wb.active = 1
wb.save(OUT)
print(OUT)
