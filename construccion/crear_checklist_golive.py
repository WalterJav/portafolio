# Genera Checklist_GoNoGo_GoLive_ERP.xlsx (recurso gratuito de la web)
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule, CellIsRule
from openpyxl.comments import Comment

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "construccion", "recursos", "Checklist_GoNoGo_GoLive_ERP.xlsx")
F = "Arial"
INK, MUTED = "1A1A1A", "6B6862"
BRICK, STONE, PALE = "C8371E", "E7E4DF", "F6F4F1"
INPUT = PatternFill("solid", fgColor="FFF7D6")
HEAD = PatternFill("solid", fgColor="1A1A1A")
BAND = PatternFill("solid", fgColor=STONE)
thin = Side(style="thin", color="D4D0C8")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

AREAS = [
    ("Alcance y aceptación", [
        ("UAT ejecutada con todos los escenarios críticos aprobados por los key users", "Crítico"),
        ("Acta de aceptación de UAT firmada por el responsable funcional", "Crítico"),
        ("Defectos críticos y altos cerrados o con solución temporal aprobada", "Crítico"),
        ("Cambios de alcance pendientes registrados y decididos (dentro o fuera del go-live)", "Importante"),
        ("Procesos fuera de alcance comunicados por escrito al cliente", "Importante"),
    ]),
    ("Datos y migración", [
        ("Ensayo de migración completo ejecutado con datos reales y tiempos medidos", "Crítico"),
        ("Saldos iniciales conciliados y aprobados por finanzas", "Crítico"),
        ("Maestros (clientes, proveedores, artículos) depurados y validados por sus dueños", "Crítico"),
        ("Fecha de corte de datos acordada y comunicada", "Importante"),
        ("Plan para transacciones abiertas (órdenes, facturas, pagos pendientes)", "Importante"),
    ]),
    ("Configuración y procesos", [
        ("Configuración final congelada y migrada al ambiente productivo", "Crítico"),
        ("Flujos de aprobación probados con los roles reales", "Importante"),
        ("Reportes y formatos operativos clave validados por los usuarios", "Importante"),
        ("Numeraciones, periodos contables y calendarios abiertos correctamente", "Importante"),
        ("Procedimientos operativos documentados para los procesos principales", "Importante"),
    ]),
    ("Integraciones y localización", [
        ("Integraciones críticas probadas de punta a punta en el ambiente productivo", "Crítico"),
        ("Facturación electrónica homologada y emitiendo en producción (o plan aprobado)", "Crítico"),
        ("Certificados, credenciales y accesos de terceros vigentes", "Importante"),
        ("Plan de contingencia si una integración falla el día del go-live", "Importante"),
        ("Interfaces bancarias y formatos de pago validados", "Importante"),
    ]),
    ("Accesos y seguridad", [
        ("Usuarios creados con los roles y permisos aprobados", "Crítico"),
        ("Segregación de funciones revisada para roles sensibles", "Importante"),
        ("Accesos de consultores y usuarios de prueba revisados o retirados", "Importante"),
        ("Inicio de sesión (SSO o MFA) probado con usuarios finales", "Importante"),
        ("Respaldo o exportación del sistema anterior asegurado", "Importante"),
    ]),
    ("Personas y adopción", [
        ("Usuarios finales capacitados en sus procesos con asistencia registrada", "Crítico"),
        ("Key users disponibles durante el go-live y la primera semana", "Crítico"),
        ("Materiales de apoyo publicados (guías, videos, preguntas frecuentes)", "Importante"),
        ("Comunicación de salida enviada a usuarios, clientes y proveedores afectados", "Importante"),
        ("Responsables de cada área informados de su rol en el cutover", "Importante"),
    ]),
    ("Cutover y soporte", [
        ("Plan de cutover hora por hora con responsables y puntos de control", "Crítico"),
        ("Criterios y plan de reversión (rollback) definidos y aprobados", "Crítico"),
        ("Mesa de ayuda e hypercare con horario, canal y escalamiento definidos", "Crítico"),
        ("Congelamiento del sistema anterior acordado (fecha y alcance)", "Importante"),
        ("Plan del primer cierre contable en el nuevo sistema", "Importante"),
    ]),
    ("Gobierno y decisión", [
        ("Sponsor presente o con delegación formal para la decisión Go/No-Go", "Crítico"),
        ("Riesgos abiertos revisados y aceptados formalmente por el sponsor", "Crítico"),
        ("Criterios de éxito de las primeras semanas acordados (indicadores)", "Importante"),
        ("Presupuesto y horas de hypercare aprobados", "Importante"),
        ("Fecha de la reunión de seguimiento post go-live agendada", "Importante"),
    ]),
]
assert sum(len(c) for _, c in AREAS) == 40

wb = Workbook()

# ---------- Cómo usar ----------
ws0 = wb.active
ws0.title = "Cómo usar"
ws0.sheet_view.showGridLines = False
ws0.column_dimensions["A"].width = 3
ws0.column_dimensions["B"].width = 100
rows = [
    ("Checklist Go/No-Go para el go-live de un ERP", Font(name=F, size=18, bold=True, color=INK)),
    ("40 criterios en 8 áreas para decidir si un ERP está listo para salir a producción.", Font(name=F, size=11, color=MUTED)),
    ("", None),
    ("Cómo usarlo", Font(name=F, size=13, bold=True, color=BRICK)),
    ("1. En la hoja Checklist, completa los datos del proyecto (celdas amarillas de arriba).", None),
    ("2. Para cada criterio elige un Estado: Cumple, Parcial, No cumple o No aplica.", None),
    ("3. Anota la evidencia (acta, correo, enlace) y el responsable. Sin evidencia, el criterio no cumple.", None),
    ("4. Revisa la hoja Resultado: muestra el avance por área, los críticos pendientes y la recomendación.", None),
    ("5. Puedes cambiar la clasificación Crítico/Importante, editar o agregar criterios dentro de la tabla.", None),
    ("", None),
    ("Cómo se calcula la recomendación", Font(name=F, size=13, bold=True, color=BRICK)),
    ("Puntaje: Cumple = 1, Parcial = 0,5, No cumple = 0. No aplica no cuenta.", None),
    ("NO-GO: algún criterio crítico en No cumple, o el cumplimiento general está bajo el umbral mínimo.", None),
    ("GO CON CONDICIONES: no hay críticos en No cumple, pero hay críticos en Parcial o el cumplimiento está entre el mínimo y el objetivo.", None),
    ("GO: todos los críticos cumplen y el cumplimiento general llega al objetivo.", None),
    ("INCOMPLETO: aún hay criterios sin estado.", None),
    ("Los umbrales (mínimo y objetivo) se cambian en la hoja Resultado.", None),
    ("", None),
    ("Ejemplo de una fila bien llenada", Font(name=F, size=13, bold=True, color=BRICK)),
    ("Criterio: Saldos iniciales conciliados y aprobados por finanzas · Estado: Cumple · Responsable: Contador general · Evidencia: Correo de aprobación del 12/05 + conciliación v3.xlsx", None),
    ("", None),
    ("La recomendación no reemplaza el criterio del sponsor: ordena la conversación y deja registro de por qué se decidió.", Font(name=F, size=10, italic=True, color=MUTED)),
    ("Walter Becerra · Proyectos, procesos y datos · Uso libre en tus proyectos; no redistribuir como producto.", Font(name=F, size=10, color=MUTED)),
]
for i, (t, f) in enumerate(rows, start=2):
    c = ws0.cell(row=i, column=2, value=t)
    c.font = f or Font(name=F, size=11, color=INK)
    c.alignment = Alignment(wrap_text=True, vertical="top")

# ---------- Checklist ----------
ws = wb.create_sheet("Checklist")
ws.sheet_view.showGridLines = False
widths = {"A": 5, "B": 22, "C": 62, "D": 12, "E": 14, "F": 20, "G": 34, "H": 26, "I": 9}
for k, v in widths.items():
    ws.column_dimensions[k].width = v
ws["A1"] = "Checklist Go/No-Go · Go-live ERP"
ws["A1"].font = Font(name=F, size=16, bold=True, color=INK)
labels = [("Proyecto", "Implementación ERP – Compañía Ejemplo"), ("Fecha reunión Go/No-Go", None), ("Fecha prevista de go-live", None), ("Responsable del checklist", "PM del proyecto")]
for i, (lab, val) in enumerate(labels, start=3):
    ws.cell(row=i, column=2, value=lab).font = Font(name=F, size=10, bold=True, color=MUTED)
    c = ws.cell(row=i, column=3, value=val)
    c.fill = INPUT
    c.font = Font(name=F, size=10, color="0000FF")
    c.border = BOX
    if "Fecha" in lab:
        c.number_format = "dd/mm/yyyy"
ws["E3"] = "Celdas amarillas = para llenar"
ws["E3"].font = Font(name=F, size=9, italic=True, color=MUTED)

HR = 8
heads = ["#", "Área", "Criterio", "Tipo", "Estado", "Responsable", "Evidencia", "Comentario", "Puntaje"]
for j, h in enumerate(heads, start=1):
    c = ws.cell(row=HR, column=j, value=h)
    c.font = Font(name=F, size=10, bold=True, color="FFFFFF")
    c.fill = HEAD
    c.alignment = Alignment(vertical="center", wrap_text=True)
    c.border = BOX
ws.row_dimensions[HR].height = 22

r = HR + 1
n = 1
for area, crits in AREAS:
    for crit, tipo in crits:
        vals = [n, area, crit, tipo, None, None, None, None]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(row=r, column=j, value=v)
            c.font = Font(name=F, size=10, color=INK)
            c.alignment = Alignment(vertical="top", wrap_text=True)
            c.border = BOX
        for j in (5, 6, 7, 8):
            ws.cell(row=r, column=j).fill = INPUT
        ws.cell(row=r, column=9, value=f'=IF(E{r}="Cumple",1,IF(E{r}="Parcial",0.5,IF(E{r}="No cumple",0,"")))').font = Font(name=F, size=10, color=INK)
        ws.cell(row=r, column=9).number_format = "0.0"
        ws.cell(row=r, column=9).border = BOX
        ws.cell(row=r, column=9).alignment = Alignment(horizontal="center", vertical="top")
        n += 1
        r += 1
LAST = r - 1
ws.freeze_panes = ws.cell(row=HR + 1, column=4)
ws.auto_filter.ref = f"A{HR}:I{LAST}"

dv_e = DataValidation(type="list", formula1='"Cumple,Parcial,No cumple,No aplica"', allow_blank=True)
dv_t = DataValidation(type="list", formula1='"Crítico,Importante"', allow_blank=False)
ws.add_data_validation(dv_e)
ws.add_data_validation(dv_t)
dv_e.add(f"E{HR+1}:E{LAST}")
dv_t.add(f"D{HR+1}:D{LAST}")
rng = f"E{HR+1}:E{LAST}"
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Cumple"'], fill=PatternFill("solid", fgColor="DCEFE0"), font=Font(color="1E6B35")))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Parcial"'], fill=PatternFill("solid", fgColor="FCEBC4"), font=Font(color="8A5A00")))
ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"No cumple"'], fill=PatternFill("solid", fgColor="F6D4CE"), font=Font(color=BRICK)))
ws.conditional_formatting.add(f"D{HR+1}:D{LAST}", CellIsRule(operator="equal", formula=['"Crítico"'], font=Font(bold=True, color=BRICK)))

# ---------- Resultado ----------
wr = wb.create_sheet("Resultado")
wr.sheet_view.showGridLines = False
for k, v in {"A": 3, "B": 30, "C": 13, "D": 13, "E": 13, "F": 13, "G": 15, "H": 16}.items():
    wr.column_dimensions[k].width = v
wr["B2"] = "Resultado del checklist"
wr["B2"].font = Font(name=F, size=16, bold=True, color=INK)
wr["B3"] = "=\"Proyecto: \"&IF(Checklist!C3=\"\",\"(sin nombre)\",Checklist!C3)"
wr["B3"].font = Font(name=F, size=10, color=MUTED)

CK = f"Checklist!$E${HR+1}:$E${LAST}"
TY = f"Checklist!$D${HR+1}:$D${LAST}"
AR = f"Checklist!$B${HR+1}:$B${LAST}"
PT = f"Checklist!$I${HR+1}:$I${LAST}"

wr["B5"] = "Umbral mínimo de cumplimiento"
wr["C5"] = 0.8
wr["B6"] = "Objetivo de cumplimiento para GO"
wr["C6"] = 0.9
for a in ("C5", "C6"):
    wr[a].fill = INPUT
    wr[a].font = Font(name=F, size=10, color="0000FF", bold=True)
    wr[a].number_format = "0%"
    wr[a].border = BOX
wr["D5"] = "Supuesto editable: por debajo de este nivel la recomendación es NO-GO."
wr["D6"] = "Supuesto editable: desde este nivel, con todos los críticos en Cumple, la recomendación es GO."
for a in ("B5", "B6"):
    wr[a].font = Font(name=F, size=10, color=INK)
for a in ("D5", "D6"):
    wr[a].font = Font(name=F, size=9, italic=True, color=MUTED)

kp = [
    ("Criterios evaluados", f'=COUNTIF({CK},"Cumple")+COUNTIF({CK},"Parcial")+COUNTIF({CK},"No cumple")', "0"),
    ("Criterios sin estado", f'=COUNTA(Checklist!$C${HR+1}:$C${LAST})-COUNTA({CK})', "0"),
    ("Cumplimiento general", f'=IF(C8=0,0,SUM({PT})/C8)', "0%"),
    ("Críticos en No cumple", f'=COUNTIFS({TY},"Crítico",{CK},"No cumple")', "0"),
    ("Críticos en Parcial", f'=COUNTIFS({TY},"Crítico",{CK},"Parcial")', "0"),
]
for i, (lab, fml, fmt) in enumerate(kp, start=8):
    wr.cell(row=i, column=2, value=lab).font = Font(name=F, size=10, color=INK)
    c = wr.cell(row=i, column=3, value=fml)
    c.font = Font(name=F, size=11, bold=True, color=INK)
    c.number_format = fmt
    c.border = BOX
# C8 evaluados, C9 sin estado, C10 cumplimiento, C11 críticos NC, C12 críticos parcial
wr["B14"] = "Recomendación"
wr["B14"].font = Font(name=F, size=12, bold=True, color=INK)
wr["C14"] = ('=IF(C9>0,"INCOMPLETO: faltan "&C9&" criterios",'
             'IF(OR(C11>0,C10<C5),"NO-GO",'
             'IF(OR(C12>0,C10<C6),"GO CON CONDICIONES","GO")))')
wr.merge_cells("C14:H14")
wr["C14"].font = Font(name=F, size=14, bold=True, color="FFFFFF")
wr["C14"].fill = PatternFill("solid", fgColor=INK)
wr["C14"].alignment = Alignment(vertical="center")
wr.row_dimensions[14].height = 28
for txt, col in (("NO-GO", "C8371E"), ("CONDICIONES", "B7791F"), ("INCOMPLETO", "6B6862")):
    wr.conditional_formatting.add("C14:H14", FormulaRule(formula=[f'ISNUMBER(SEARCH("{txt}",$C$14))'], fill=PatternFill("solid", fgColor=col), stopIfTrue=True))
wr.conditional_formatting.add("C14:H14", FormulaRule(formula=['$C$14="GO"'], fill=PatternFill("solid", fgColor="1E6B35")))

H0 = 17
for j, h in enumerate(["Área", "Criterios", "Evaluados", "Cumplimiento", "Críticos", "Críticos NC", "Sin estado"], start=2):
    c = wr.cell(row=H0, column=j, value=h)
    c.font = Font(name=F, size=10, bold=True, color="FFFFFF")
    c.fill = HEAD
    c.border = BOX
for i, (area, _) in enumerate(AREAS):
    rr = H0 + 1 + i
    wr.cell(row=rr, column=2, value=area)
    wr.cell(row=rr, column=3, value=f'=COUNTIF({AR},B{rr})')
    wr.cell(row=rr, column=4, value=f'=COUNTIFS({AR},B{rr},{CK},"Cumple")+COUNTIFS({AR},B{rr},{CK},"Parcial")+COUNTIFS({AR},B{rr},{CK},"No cumple")')
    wr.cell(row=rr, column=5, value=f'=IF(D{rr}=0,"",SUMIF({AR},B{rr},{PT})/D{rr})')
    wr.cell(row=rr, column=6, value=f'=COUNTIFS({AR},B{rr},{TY},"Crítico")')
    wr.cell(row=rr, column=7, value=f'=COUNTIFS({AR},B{rr},{TY},"Crítico",{CK},"No cumple")')
    wr.cell(row=rr, column=8, value=f'=C{rr}-COUNTIFS({AR},B{rr},{CK},"<>")')
    for j in range(2, 9):
        c = wr.cell(row=rr, column=j)
        c.font = Font(name=F, size=10, color=INK)
        c.border = BOX
        if i % 2:
            c.fill = PatternFill("solid", fgColor=PALE)
    wr.cell(row=rr, column=5).number_format = "0%"
END = H0 + len(AREAS)
wr.conditional_formatting.add(f"G{H0+1}:G{END}", CellIsRule(operator="greaterThan", formula=["0"], font=Font(bold=True, color=BRICK)))
wr.conditional_formatting.add(f"E{H0+1}:E{END}", FormulaRule(formula=[f'AND(ISNUMBER(E{H0+1}),E{H0+1}<$C$5)'], font=Font(bold=True, color=BRICK)))
wr[f"B{END+2}"] = "Puntaje: Cumple = 1 · Parcial = 0,5 · No cumple = 0 · No aplica no cuenta."
wr[f"B{END+2}"].font = Font(name=F, size=9, italic=True, color=MUTED)

for w in (ws, wr):
    w.sheet_properties.tabColor = BRICK
os.makedirs(os.path.dirname(OUT), exist_ok=True)
wb.active = 1
wb.save(OUT)
print(OUT)
