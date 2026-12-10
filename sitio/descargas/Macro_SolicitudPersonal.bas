Attribute VB_Name = "SolicitudPersonal"
Option Explicit

' ProyectIA Studio - caso demo "Dotacion de tienda segun la demanda" (datos ficticios)
' Recalcula la columna Propuesta (N) de la hoja Dotacion y la hoja Solicitud:
'  1) cada turno (10-16 y 16-22) se dimensiona con el minimo requerido de ese dia;
'  2) los picos se cubren con part-time de 4 h, solo si el bloque cubre deficit en
'     al menos "Umbral" de sus 4 horas (Parametros!C9).
' Supone filas ordenadas por tienda, fecha y hora, con 12 horas por dia (10:00 a 21:00).

Public Sub GenerarSolicitud()
    Const FILA_INI As Long = 6
    Const H_INI As Long = 10
    Const H_FIN As Long = 21
    Dim ws As Worksheet, wsS As Worksheet
    Set ws = ThisWorkbook.Worksheets("Dotación")
    Set wsS = ThisWorkbook.Worksheets("Solicitud")

    Dim umbral As Long
    umbral = ThisWorkbook.Worksheets("Parámetros").Range("C9").Value

    Application.ScreenUpdating = False
    Application.Calculate
    wsS.Range("A6:D5000").ClearContents

    Dim ultima As Long
    ultima = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row

    Dim req(H_INI To H_FIN) As Long, asg(H_INI To H_FIN) As Long
    Dim filaHora(H_INI To H_FIN) As Long
    Dim r As Long, h As Long, s As Long, outRow As Long, nTurnos As Long
    Dim tienda As String, fecha As String, dia As String
    Dim base As Long, cuenta As Long, suma As Long
    Dim mejorS As Long, mejorCuenta As Long, mejorSuma As Long

    outRow = 6
    r = FILA_INI
    Do While r <= ultima
        tienda = CStr(ws.Cells(r, 1).Value)
        fecha = CStr(ws.Cells(r, 2).Value)
        dia = CStr(ws.Cells(r, 3).Value)

        ' Leer las 12 horas del dia
        For h = H_INI To H_FIN
            req(h) = 0: asg(h) = 0: filaHora(h) = 0
        Next h
        Do While r <= ultima
            If CStr(ws.Cells(r, 1).Value) <> tienda Or CStr(ws.Cells(r, 2).Value) <> fecha Then Exit Do
            h = CLng(ws.Cells(r, 4).Value)
            If h >= H_INI And h <= H_FIN Then
                req(h) = CLng(ws.Cells(r, 9).Value)
                filaHora(h) = r
            End If
            r = r + 1
        Loop

        ' 1) Base por turno = minimo requerido del turno ese dia
        base = MinReq(req, 10, 15)
        For h = 10 To 15: asg(h) = base: Next h
        base = MinReq(req, 16, 21)
        For h = 16 To 21: asg(h) = base: Next h

        ' 2) Part-time de 4 h en el bloque con mas horas en deficit
        Do
            mejorS = 0: mejorCuenta = -1: mejorSuma = -1
            For s = H_INI To H_FIN - 3
                cuenta = 0: suma = 0
                For h = s To s + 3
                    If req(h) - asg(h) > 0 Then
                        cuenta = cuenta + 1
                        suma = suma + (req(h) - asg(h))
                    End If
                Next h
                If cuenta > mejorCuenta Or (cuenta = mejorCuenta And suma > mejorSuma) Then
                    mejorS = s: mejorCuenta = cuenta: mejorSuma = suma
                End If
            Next s
            If mejorCuenta < umbral Then Exit Do
            For h = mejorS To mejorS + 3
                asg(h) = asg(h) + 1
            Next h
            wsS.Cells(outRow, 1).Value = tienda
            wsS.Cells(outRow, 2).Value = fecha
            wsS.Cells(outRow, 3).Value = dia
            wsS.Cells(outRow, 4).Value = Format(mejorS, "00") & ":00-" & Format(mejorS + 4, "00") & ":00"
            outRow = outRow + 1
            nTurnos = nTurnos + 1
        Loop

        ' Escribir la propuesta en la columna N
        For h = H_INI To H_FIN
            If filaHora(h) > 0 Then ws.Cells(filaHora(h), 14).Value = asg(h)
        Next h
    Loop

    Application.Calculate
    Application.ScreenUpdating = True
    MsgBox "Propuesta recalculada." & vbCrLf & _
           "Turnos part-time de 4 h solicitados: " & nTurnos & vbCrLf & _
           "Revisa las hojas Resumen y Mapa de brechas.", vbInformation, "Solicitud de personal"
End Sub

Private Function MinReq(req() As Long, desde As Long, hasta As Long) As Long
    Dim h As Long, m As Long
    m = req(desde)
    For h = desde + 1 To hasta
        If req(h) < m Then m = req(h)
    Next h
    MinReq = m
End Function
