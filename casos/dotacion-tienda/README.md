# Caso: dotación de tienda según la demanda

**Versión interactiva:** https://walterbecerra.netlify.app/caso-dotacion.html

Cadena retail ficticia («Andina») de 6 tiendas en Lima, Arequipa, Trujillo y Piura, con 12 semanas de ventas por hora generadas para el ejercicio.

## El problema

La plantilla se arma con dos turnos fijos (10–16 y 16–22) y el mismo número de personas toda la semana, calculado con el promedio. Resultado: colas en el almuerzo, a la salida del trabajo y el fin de semana, y personal sin tráfico a media mañana. Las horas cuestan lo mismo; lo que falla es *dónde* están.

## Método

1. **Pronosticar** tickets y ventas por tienda, día y hora: promedio ponderado de 4 semanas × tendencia.
2. **Convertir en personas:** cajeros = tickets ÷ 24 por hora; personal de piso = ventas ÷ S/ 3,200 por hora; con mínimos por hora.
3. **Comparar** requerido contra programado: horas que faltan y horas que sobran, hora por hora.
4. **Solicitar** turnos ajustados por día y part-time de 4 h solo donde el pico lo justifica.

## Resultados (6 tiendas, 1 semana)

| Indicador | Actual | Propuesta |
|---|---:|---:|
| Horas de personal | 3,780 | 3,724 |
| Cobertura de las horas requeridas | 88.9 % | 95.5 % |
| Horas faltantes | 422 | 172 |
| Horas sobrantes | 391 | 85 |

El pronóstico tiene un error medio (MAPE) de 9.2 %, contra 11.7 % de repetir la semana anterior.

## Archivos

| Archivo | Contenido |
|---|---|
| [`datos/`](datos) | Histórico horario, pronóstico, plantilla programada, brechas, resumen por tienda y solicitud de personal (CSV y JSON) |
| [`looker/`](looker) | Datos listos para Looker Studio |
| [`Guia_Looker_Studio.md`](Guia_Looker_Studio.md) | Paso a paso para armar el tablero |
| [`Prompt_IA_Dotacion.md`](Prompt_IA_Dotacion.md) | Prompt para que una IA convierta las brechas en decisiones para el jefe de tienda |
| [Excel con macro](../../sitio/descargas/Dotacion_Tienda_Demanda.xlsx) y [macro .bas](../../sitio/descargas/Macro_SolicitudPersonal.bas) | Modelo completo y generación de la solicitud de personal |
