# Abre un libro con Excel, prueba escenarios y guarda valores recalculados
import sys, os, win32com.client as w, pythoncom
path = os.path.abspath(sys.argv[1]); mode = sys.argv[2]
pythoncom.CoInitialize()
xl = w.DispatchEx("Excel.Application"); xl.Visible = False; xl.DisplayAlerts = False
try:
    wb = xl.Workbooks.Open(path)
    errs = []
    for sh in wb.Worksheets:
        ur = sh.UsedRange
        for c in ur:
            if c.HasFormula and isinstance(c.Value, int) and c.Value < 0: errs.append((sh.Name, c.Address))
            if c.HasFormula and c.Text.startswith("#"): errs.append((sh.Name, c.Address, c.Text))
    print("errores:", errs)
    if mode == "checklist":
        ck, rs = wb.Worksheets("Checklist"), wb.Worksheets("Resultado")
        def run(name, fill):
            for i in range(9, 49): ck.Cells(i, 5).Value = fill(i)
            xl.Calculate()
            print(name, "|", rs.Range("C8").Value, rs.Range("C9").Value, round(rs.Range("C10").Value or 0, 3), rs.Range("C11").Value, rs.Range("C12").Value, "|", rs.Range("C14").Text, "| area1:", rs.Range("E18").Text, rs.Range("H18").Value)
        run("vacio", lambda i: None)
        run("todo cumple", lambda i: "Cumple")
        run("1 critico NC", lambda i: "No cumple" if i == 9 else "Cumple")
        run("1 critico parcial", lambda i: "Parcial" if i == 9 else "Cumple")
        run("importantes NC 6", lambda i: "No cumple" if ck.Cells(i, 4).Value == "Importante" and i < 30 else "Cumple")
        run("NA mixto", lambda i: "No aplica" if i % 5 == 0 else "Cumple")
        for i in range(9, 49): ck.Cells(i, 5).Value = None
        xl.Calculate()
    elif mode == "roi":
        ws = wb.Worksheets("Calculadora")
        for a in sys.argv[3:]: print(a, ws.Range(a).Text)
    wb.Save(); wb.Close(False)
finally:
    xl.Quit()
