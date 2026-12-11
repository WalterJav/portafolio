"""Caso demo: dotación de tienda según la demanda (cadena retail FICTICIA, datos sintéticos).

Genera en casos/dotacion-tienda/datos/:
  historico_horario.csv   12 semanas de tickets y ventas por tienda-día-hora
  pronostico_semana.csv   pronóstico de la semana objetivo (modelo vs. base ingenua)
  programado_semana.csv   personal programado con la plantilla fija actual
  dotacion_semana.csv     requerido vs. programado, brechas por hora
  solicitud_personal.csv  turnos part-time sugeridos para cubrir picos
  resumen_tiendas.csv     KPIs por tienda (actual vs. propuesta)
  evaluacion_modelo.csv   error del modelo en la semana de prueba (MAPE)
  caso.json               todo lo que la página web necesita
"""
import csv
import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(20261207)
BASE = Path(__file__).resolve().parent.parent / "casos" / "dotacion-tienda"
OUT = BASE / "datos"
OUT.mkdir(parents=True, exist_ok=True)

# ---------- Parámetros del negocio (editables también en el Excel) ----------
HORAS = list(range(10, 22))            # tienda abierta 10:00-22:00 -> 12 bloques
PROD_CAJA = 24                         # tickets por cajero-hora
VENTA_PISO = 3200                      # S/ de venta por persona de piso-hora
MIN_CAJA, MIN_PISO = 2, 2
COSTO_HORA = 9.5                       # S/ por hora-persona (incluye cargas)
TICKET_PROM = {"T01": 52, "T02": 61, "T03": 47, "T04": 44, "T05": 42, "T06": 40}
TIENDAS = [  # id, nombre ficticio, ciudad, tickets/hora promedio
    ("T01", "Andina Centro", "Lima", 118),
    ("T02", "Andina Costa Verde", "Lima", 96),
    ("T03", "Andina Plaza Norte", "Lima", 104),
    ("T04", "Andina Cayma", "Arequipa", 82),
    ("T05", "Andina Primavera", "Trujillo", 74),
    ("T06", "Andina El Chipe", "Piura", 66),
]
DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
F_DIA = [0.82, 0.80, 0.86, 0.92, 1.10, 1.38, 1.22]
# curva intradía: pico de almuerzo y pico de salida del trabajo
F_HORA = {10: .45, 11: .70, 12: 1.05, 13: 1.30, 14: 1.05, 15: .80, 16: .78,
          17: .95, 18: 1.25, 19: 1.45, 20: 1.25, 21: .75}
SEMANA_OBJ = date(2026, 12, 7)          # lunes de la semana a planificar
N_HIST = 12


def demanda(tid, base, d: date, h, semana_idx):
    """Tickets 'reales' sintéticos: base x día x hora x tendencia navideña x ruido."""
    tendencia = 1 + 0.018 * semana_idx            # diciembre sube ~1.8 % por semana
    fin_mes = 1.08 if d.day >= 28 or d.day <= 2 else 1.0   # quincena/fin de mes
    perfil = F_HORA[h]
    if tid in ("T04", "T05", "T06") and h in (13, 14):    # provincias: almuerzo más marcado
        perfil *= 1.12
    mu = base * F_DIA[d.weekday()] * perfil * tendencia * fin_mes
    return max(0, round(random.gauss(mu, mu * 0.09)))


# ---------- 1) Histórico ----------
hist = []  # (tid, fecha, dia, hora, tickets, ventas, semana_idx)
inicio = SEMANA_OBJ - timedelta(weeks=N_HIST)
for tid, nom, ciudad, base in TIENDAS:
    for w in range(N_HIST):
        for k in range(7):
            d = inicio + timedelta(weeks=w, days=k)
            for h in HORAS:
                t = demanda(tid, base, d, h, w)
                v = round(t * TICKET_PROM[tid] * random.uniform(0.94, 1.06))
                hist.append((tid, d, DIAS[d.weekday()], h, t, v, w))

with open(OUT / "historico_horario.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["tienda", "fecha", "dia", "hora", "tickets", "ventas_soles", "semana"])
    for r in hist:
        wr.writerow([r[0], r[1].isoformat(), r[2], r[3], r[4], r[5], r[6] + 1])

idx = {(r[0], r[6], r[1].weekday(), r[3]): r for r in hist}


# ---------- 2) Modelo de pronóstico ----------
# Promedio ponderado de las 4 últimas semanas (mismo día y hora) x factor de tendencia
# de la tienda (últimas 4 semanas vs. 4 anteriores, acotado). Base de comparación:
# "misma hora de la semana pasada" (lo que se hace a mano en muchas tiendas).
PESOS = [0.4, 0.3, 0.2, 0.1]


def pronostico(tid, semana_obj_idx, wd, h, col):
    """col=4 tickets, 5 ventas. Usa solo semanas < semana_obj_idx."""
    ult = [idx[(tid, semana_obj_idx - 1 - i, wd, h)][col] for i in range(4)]
    prom = sum(p * x for p, x in zip(PESOS, ult))
    tot = lambda ws: sum(idx[(tid, w, d, hh)][col] for w in ws for d in range(7) for hh in HORAS)
    rec = tot(range(semana_obj_idx - 4, semana_obj_idx))
    ant = tot(range(semana_obj_idx - 8, semana_obj_idx - 4))
    tend = min(1.10, max(0.95, (rec / ant) ** 0.5)) if ant else 1
    return prom * tend


# Evaluación: pronosticar la última semana del histórico (semana 12) con datos hasta la 11.
ev_rows, ape_mod, ape_naive = [], [], []
w_test = N_HIST - 1
for tid, *_ in TIENDAS:
    em, en = [], []
    for wd in range(7):
        for h in HORAS:
            real = idx[(tid, w_test, wd, h)][4]
            if real == 0:
                continue
            pm = pronostico(tid, w_test, wd, h, 4)
            pn = idx[(tid, w_test - 1, wd, h)][4]
            em.append(abs(pm - real) / real)
            en.append(abs(pn - real) / real)
    ape_mod += em
    ape_naive += en
    ev_rows.append([tid, round(100 * sum(em) / len(em), 1), round(100 * sum(en) / len(en), 1)])
mape_mod = round(100 * sum(ape_mod) / len(ape_mod), 1)
mape_naive = round(100 * sum(ape_naive) / len(ape_naive), 1)
with open(OUT / "evaluacion_modelo.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["tienda", "mape_modelo_pct", "mape_semana_pasada_pct"])
    wr.writerows(ev_rows)
    wr.writerow(["TOTAL", mape_mod, mape_naive])

# Pronóstico de la semana objetivo (índice N_HIST) con todo el histórico.
pron = []  # (tid, fecha, dia, hora, tickets, ventas)
for tid, *_ in TIENDAS:
    for wd in range(7):
        d = SEMANA_OBJ + timedelta(days=wd)
        for h in HORAS:
            pron.append((tid, d, DIAS[wd], h,
                         round(pronostico(tid, N_HIST, wd, h, 4)),
                         round(pronostico(tid, N_HIST, wd, h, 5))))
with open(OUT / "pronostico_semana.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["tienda", "fecha", "dia", "hora", "tickets_pron", "ventas_pron_soles"])
    for r in pron:
        wr.writerow([r[0], r[1].isoformat(), r[2], r[3], r[4], r[5]])


# ---------- 3) Requerido, programado y brechas ----------
def requerido(t, v):
    return max(MIN_CAJA, math.ceil(t / PROD_CAJA)), max(MIN_PISO, math.ceil(v / VENTA_PISO))


# Plantilla fija actual: dos turnos (10-16 y 16-22), mismo número todos los días,
# dimensionada con el promedio semanal de cada turno (la práctica habitual sin pronóstico).
prog = {}
for tid, *_ in TIENDAS:
    for turno in ((10, 16), (16, 22)):
        filas = [r for r in pron if r[0] == tid and turno[0] <= r[3] < turno[1]]
        rc = sum(requerido(r[4], r[5])[0] for r in filas) / len(filas)
        rp = sum(requerido(r[4], r[5])[1] for r in filas) / len(filas)
        for r in filas:
            prog[(tid, r[1], r[3])] = (round(rc), round(rp))

dot = []
for r in pron:
    rc, rp = requerido(r[4], r[5])
    pc, pp = prog[(r[0], r[1], r[3])]
    dot.append(dict(tienda=r[0], fecha=r[1].isoformat(), dia=r[2], hora=r[3], tickets_pron=r[4],
                    ventas_pron=r[5], cajeros_req=rc, piso_req=rp, cajeros_prog=pc, piso_prog=pp,
                    req_total=rc + rp, prog_total=pc + pp, brecha=pc + pp - rc - rp))
with open(OUT / "programado_semana.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["tienda", "fecha", "dia", "hora", "cajeros_prog", "piso_prog"])
    for x in dot:
        wr.writerow([x["tienda"], x["fecha"], x["dia"], x["hora"], x["cajeros_prog"], x["piso_prog"]])
with open(OUT / "dotacion_semana.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, fieldnames=list(dot[0].keys()))
    wr.writeheader()
    wr.writerows(dot)


# ---------- 4) Propuesta: turnos por día según pronóstico + part-time de 4 h en picos ----------
# Base de cada turno (10-16 y 16-22) = el mínimo requerido de ese turno ESE día (ya no un
# número fijo para toda la semana). Los picos se cubren con bloques part-time de 4 horas,
# solo si el bloque cubre déficit en al menos 3 de sus 4 horas (para no crear sobrantes).
UMBRAL_PT = 3


def plan_propuesto(tid):
    asign, solicitudes = {}, []
    for wd in range(7):
        f = (SEMANA_OBJ + timedelta(days=wd)).isoformat()
        req = {x["hora"]: x["req_total"] for x in dot if x["tienda"] == tid and x["fecha"] == f}
        for a, b in ((10, 16), (16, 22)):
            base = min(req[h] for h in range(a, b))
            for h in range(a, b):
                asign[(f, h)] = base
        while True:
            deficit = {h: req[h] - asign[(f, h)] for h in HORAS}
            mejor = max(range(10, 19), key=lambda s: (sum(1 for h in range(s, s + 4) if deficit[h] > 0),
                                                      sum(max(0, deficit[h]) for h in range(s, s + 4))))
            if sum(1 for h in range(mejor, mejor + 4) if deficit[h] > 0) < UMBRAL_PT:
                break
            for h in range(mejor, mejor + 4):
                asign[(f, h)] += 1
            solicitudes.append((tid, f, DIAS[wd], f"{mejor:02d}:00-{mejor + 4:02d}:00"))
    return asign, solicitudes


resumen, todas_sol, propuesta = [], [], {}
for tid, nom, ciudad, _ in TIENDAS:
    filas = [x for x in dot if x["tienda"] == tid]
    asign, sol = plan_propuesto(tid)
    todas_sol += sol
    for x in filas:
        propuesta[(tid, x["fecha"], x["hora"])] = asign[(x["fecha"], x["hora"])]

    def kpis(get):
        falt = sum(max(0, x["req_total"] - get(x)) for x in filas)
        sobr = sum(max(0, get(x) - x["req_total"]) for x in filas)
        req = sum(x["req_total"] for x in filas)
        horas = sum(get(x) for x in filas)
        bien = sum(1 for x in filas if get(x) >= x["req_total"])
        return dict(horas=horas, faltantes=falt, sobrantes=sobr,
                    cobertura=round(100 * (req - falt) / req, 1), bloques_ok=round(100 * bien / len(filas), 1))

    a = kpis(lambda x: x["prog_total"])
    p = kpis(lambda x: asign[(x["fecha"], x["hora"])])
    ventas = sum(x["ventas_pron"] for x in filas)
    resumen.append(dict(tienda=tid, nombre=nom, ciudad=ciudad, ventas_pron=ventas,
                        horas_actual=a["horas"], faltantes_actual=a["faltantes"], sobrantes_actual=a["sobrantes"],
                        cobertura_actual=a["cobertura"], horas_prop=p["horas"], faltantes_prop=p["faltantes"],
                        sobrantes_prop=p["sobrantes"], cobertura_prop=p["cobertura"], parttime_turnos=len(sol), parttime_personas=math.ceil(len(sol) / 5),
                        venta_hh_actual=round(ventas / a["horas"]), venta_hh_prop=round(ventas / p["horas"])))

with open(OUT / "solicitud_personal.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["tienda", "fecha", "dia", "turno_parttime_4h"])
    wr.writerows(todas_sol)
with open(OUT / "resumen_tiendas.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, fieldnames=list(resumen[0].keys()))
    wr.writeheader()
    wr.writerows(resumen)

tot = lambda k: sum(r[k] for r in resumen)
glob = dict(
    tiendas=len(TIENDAS), bloques=len(dot),
    mape_modelo=mape_mod, mape_ingenuo=mape_naive,
    horas_actual=tot("horas_actual"), horas_prop=tot("horas_prop"),
    faltantes_actual=tot("faltantes_actual"), faltantes_prop=tot("faltantes_prop"),
    sobrantes_actual=tot("sobrantes_actual"), sobrantes_prop=tot("sobrantes_prop"),
    cobertura_actual=round(100 * (1 - tot("faltantes_actual") / sum(x["req_total"] for x in dot)), 1),
    cobertura_prop=round(100 * (1 - tot("faltantes_prop") / sum(x["req_total"] for x in dot)), 1),
    parttime=len(todas_sol), parttime_personas=tot("parttime_personas"), costo_hora=COSTO_HORA,
)
glob["ahorro_soles"] = round((glob["horas_actual"] - glob["horas_prop"]) * COSTO_HORA)

caso = dict(
    parametros=dict(prod_caja=PROD_CAJA, venta_piso=VENTA_PISO, min_caja=MIN_CAJA, min_piso=MIN_PISO,
                    costo_hora=COSTO_HORA, semana=SEMANA_OBJ.isoformat()),
    tiendas=[dict(id=t[0], nombre=t[1], ciudad=t[2]) for t in TIENDAS],
    dias=DIAS, horas=HORAS, global_=glob, resumen=resumen,
    # compacto para la web: [tienda, diaIdx, hora, req, prog, prop, tickets]
    filas=[[x["tienda"], DIAS.index(x["dia"]), x["hora"], x["req_total"], x["prog_total"],
            propuesta[(x["tienda"], x["fecha"], x["hora"])], x["tickets_pron"]] for x in dot],
)
(OUT / "caso.json").write_text(json.dumps(caso, ensure_ascii=False), encoding="utf-8")
print(json.dumps(glob, ensure_ascii=False, indent=1))
for r in resumen:
    print(r["tienda"], "cob", r["cobertura_actual"], "->", r["cobertura_prop"], "| horas", r["horas_actual"], "->", r["horas_prop"], "| PT", r["parttime_turnos"])
