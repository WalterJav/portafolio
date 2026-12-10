"""Caso cajas en hora punta: cadena ficticia, segmentación de tiendas y evaluación del piloto.

Todo es simulado (semilla fija) para mostrar el método; no representa a ninguna empresa real.

Pasos
1. Genera 36 tiendas ficticias de la cadena "Andina" y 12 semanas de operación por hora (10:00–21:59).
   - Semanas 1–8: histórico, con la plantilla fija de siempre.
   - Semanas 9–10: línea base del piloto (todo igual).
   - Semanas 11–12: aplicación; en las tiendas piloto, viernes y sábado se abren cajas = clientes ÷ 20.
2. Segmenta las tiendas con K-means (k por silueta) usando solo el histórico; contrasta con Ward.
3. Explica los segmentos con un árbol de decisión poco profundo (reglas legibles).
4. Elige 2 tiendas piloto por segmento y su tienda espejo (vecino más cercano en el mismo segmento).
5. Mide el impacto con diferencias en diferencias en la hora punta (viernes y sábado, 18:00–19:59).

Uso:  python piloto_cajas.py            (escribe ../datos/*.csv y ../resultados_modelo.md)
"""
from __future__ import annotations

import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

SEMILLA = 20261211
rng = np.random.default_rng(SEMILLA)

AQUI = Path(__file__).resolve().parent
DATOS = AQUI.parent / "datos"
REPORTE = AQUI.parent / "resultados_modelo.md"

# ---------------------------------------------------------------- parámetros del caso
META_CLIENTES_CAJA = 20      # regla del caso: cajas necesarias = clientes por hora ÷ 20
META_ESPERA = 5.0            # minutos
COSTO_CAJA_HORA = 9.5        # S/ por caja-hora (mismo supuesto que el caso de dotación)
HORAS = list(range(10, 22))  # 10:00 a 21:59
INICIO = date(2026, 9, 7)    # lunes
SEMANAS = 12
DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]

# Perfiles de demanda (comportamiento "real" oculto; el modelo NO los ve).
# forma_*: clientes por hora relativos a la hora punta de un día laborable (18:00 = 1.0)
PERFILES = {
    "mall": {
        "forma_lab": [0.35, 0.45, 0.60, 0.70, 0.65, 0.60, 0.70, 0.85, 1.00, 1.00, 0.80, 0.50],
        "forma_fin": [0.45, 0.60, 0.75, 0.85, 0.85, 0.85, 0.90, 0.95, 1.00, 1.00, 0.80, 0.55],
        "dia": [0.95, 0.97, 1.00, 1.03, 1.78, 2.11, 1.60],
    },
    "oficinas": {
        "forma_lab": [0.30, 0.35, 0.60, 0.80, 0.45, 0.35, 0.45, 0.70, 1.00, 0.95, 0.55, 0.30],
        "forma_fin": [0.50, 0.60, 0.70, 0.75, 0.70, 0.65, 0.65, 0.70, 0.75, 0.70, 0.50, 0.35],
        "dia": [0.97, 1.00, 1.00, 1.02, 1.10, 1.00, 0.80],
    },
    "barrio": {
        "forma_lab": [0.60, 0.70, 0.80, 0.85, 0.75, 0.70, 0.75, 0.85, 1.00, 0.95, 0.85, 0.65],
        "forma_fin": [0.70, 0.80, 0.90, 0.95, 0.90, 0.85, 0.85, 0.90, 0.95, 0.90, 0.75, 0.55],
        "dia": [0.98, 0.98, 1.00, 1.00, 1.10, 1.20, 1.10],
    },
    "hiper": {
        "forma_lab": [0.40, 0.50, 0.65, 0.75, 0.65, 0.60, 0.70, 0.85, 1.00, 0.95, 0.75, 0.50],
        "forma_fin": [0.60, 0.80, 0.95, 1.00, 1.00, 0.95, 0.95, 0.95, 0.95, 0.85, 0.70, 0.50],
        "dia": [0.95, 0.97, 1.00, 1.02, 1.25, 1.70, 1.75],
    },
}

CIUDADES = {  # ciudad: región
    "Lima": "Lima", "Arequipa": "Sur", "Cusco": "Sur", "Trujillo": "Norte",
    "Chiclayo": "Norte", "Piura": "Norte",
}
BARRIOS_LIMA = ["San Miguel", "Surco", "La Molina", "Miraflores", "San Isidro", "Ate", "Comas",
                "Chorrillos", "Jesús María", "Lince", "San Borja", "Callao", "Pueblo Libre", "Independencia",
                "Villa El Salvador", "Magdalena", "Breña", "Barranco", "San Juan de Lurigancho", "Rímac",
                "Santa Anita", "Carabayllo", "Puente Piedra", "Lurín", "San Luis", "Surquillo", "Cercado"]
ZONAS_PROVINCIA = ["Centro", "Plaza", "Norte", "Sur", "Real", "Mall", "Mercado"]

# formato: (n, perfil por defecto, otros perfiles posibles, m2, cajas instaladas, P = clientes 18:00 laborable,
#           artículos por ticket, ticket S/, autoservicio)
FORMATOS = {
    "Hipermercado":          (6, "hiper", ["mall"], (5500, 9000), (18, 26), (140, 190), (14, 19), (150, 210), (0.08, 0.14)),
    "Supermercado":         (14, "mall", ["oficinas", "barrio"], (1200, 2600), (8, 13), (60, 110), (6, 9), (60, 95), (0.00, 0.15)),
    "Express":              (10, "barrio", ["oficinas"], (180, 450), (3, 5), (28, 50), (3, 5), (22, 38), (0.15, 0.30)),
    "Tienda por departamento": (6, "mall", [], (3000, 6000), (7, 11), (50, 85), (2, 4), (120, 200), (0.00, 0.05)),
}


def u(a, b):
    return float(rng.uniform(a, b))


# ---------------------------------------------------------------- 1. tiendas
def crear_tiendas() -> pd.DataFrame:
    filas, barrios = [], list(BARRIOS_LIMA)
    rng.shuffle(barrios)
    ciudades_prov = ["Arequipa", "Trujillo", "Piura", "Chiclayo", "Cusco", "Arequipa", "Trujillo",
                     "Chiclayo", "Piura", "Cusco", "Arequipa", "Trujillo"]
    n = 0
    for formato, (cant, perfil, otros, m2, cajas, P, art, tkt, auto) in FORMATOS.items():
        for i in range(cant):
            n += 1
            # el perfil de demanda depende del formato, pero no es idéntico
            if otros and rng.random() < (0.45 if formato == "Supermercado" else 0.30):
                p = str(rng.choice(otros))
            else:
                p = perfil
            ciudad = "Lima" if rng.random() < 0.6 or not ciudades_prov else ciudades_prov.pop()
            if ciudad == "Lima":
                zona = barrios.pop()
            else:
                usados = sum(1 for x in filas if x["ciudad"] == ciudad)
                zona = f"{ciudad} {ZONAS_PROVINCIA[usados]}"
            ubic = {"mall": "Centro comercial", "hiper": "Centro comercial" if rng.random() < .5 else "Avenida principal",
                    "oficinas": "Zona de oficinas", "barrio": "Calle de barrio"}[p]
            filas.append({
                "tienda_id": f"T{n:02d}",
                "tienda": f"Andina {zona}",
                "ciudad": ciudad, "region": CIUDADES[ciudad], "ciudad_pais": f"{ciudad}, Perú",
                "formato": formato, "ubicacion": ubic,
                "nse_zona": str(rng.choice(["A/B", "B/C", "C", "C/D"], p=[.2, .35, .3, .15])),
                "m2": int(round(u(*m2), -1)), "cajas_instaladas": int(rng.integers(cajas[0], cajas[1] + 1)),
                "antiguedad_anios": int(rng.integers(1, 22)),
                "_perfil": p, "_P": u(*P), "_articulos": u(*art), "_ticket": u(*tkt),
                "pct_autoservicio": round(u(*auto), 3),
            })
    t = pd.DataFrame(filas)
    assert not t["tienda"].duplicated().any(), "nombres de tienda repetidos"
    # tienda del caso presentado en la dinámica: 90 / 160 / 190 clientes en hora punta, 5 / 5 / 6 cajas
    caso = t.index[(t["formato"] == "Supermercado") & (t["ciudad"] == "Lima")][0]
    t.loc[caso, ["tienda", "_perfil", "_P", "pct_autoservicio", "cajas_instaladas", "ubicacion", "_articulos"]] = \
        ["Andina Los Olivos", "mall", 90.0, 0.0, 10, "Centro comercial", 7.0]
    t["es_tienda_del_caso"] = t.index == caso
    t["cajas_autoservicio"] = np.where(t["pct_autoservicio"] > 0, np.ceil(t["pct_autoservicio"] * 20).clip(2, 8), 0).astype(int)
    return t


# ---------------------------------------------------------------- 2. operación por hora
def calendario() -> pd.DataFrame:
    filas = []
    for d in range(SEMANAS * 7):
        f = INICIO + timedelta(days=d)
        sem = d // 7 + 1
        evento = ""
        mult = 1.0
        if f.day in (15, 16, 30, 31, 1):
            evento, mult = "Quincena", 1.08
        if f == date(2026, 10, 8):
            evento = "Feriado"
        if sem >= 11:
            mult *= 1.05  # inicio de campaña navideña: afecta a TODAS las tiendas
            evento = evento or "Campaña navideña"
        if f == date(2026, 11, 27):
            evento, mult = "Black Friday", mult * 1.25
        filas.append({"fecha": f, "semana": sem, "dia_idx": f.weekday(), "evento": evento, "mult": mult})
    return pd.DataFrame(filas)


def espera_minutos(clientes_por_caja: np.ndarray, r: np.random.Generator) -> np.ndarray:
    # calibrada con el caso: 18 clientes por caja -> ~4 min; 32 -> ~11 min
    base = 4.0 * np.power(np.maximum(clientes_por_caja, 0.1) / 18.0, 1.8)
    return np.clip(base * r.lognormal(0, 0.15, size=base.shape), 0.3, 25.0)


def operar(t: pd.DataFrame, cal: pd.DataFrame, piloto: set[str]) -> pd.DataFrame:
    """Un generador por tienda (y otro para el pronóstico): la demanda es idéntica con o sin piloto."""
    bloques = []
    for n, (_, s) in enumerate(t.iterrows()):
        rng = np.random.default_rng([SEMILLA, n])
        rng_pron = np.random.default_rng([SEMILLA, n, 99])
        perf = PERFILES[s["_perfil"]]
        for _, c in cal.iterrows():
            di = int(c["dia_idx"])
            finde = di >= 5 or c["evento"] == "Feriado"
            forma = np.array(perf["forma_fin"] if finde else perf["forma_lab"])
            dia_f = perf["dia"][5] if c["evento"] == "Feriado" else perf["dia"][di]
            esperado = s["_P"] * dia_f * forma * c["mult"]
            clientes = rng.poisson(esperado * rng.lognormal(0, 0.06, size=len(HORAS)))
            auto = rng.binomial(clientes, s["pct_autoservicio"])
            trad = clientes - auto
            # plantilla de siempre: calculada con el promedio de un día laborable, +ajuste parcial el fin de semana
            p_trad = s["_P"] * (1 - s["pct_autoservicio"])
            hist = np.clip(np.round(p_trad * np.array(perf["forma_lab"]) / 18.0), 2, s["cajas_instaladas"])
            if di >= 5:
                extra = round((perf["dia"][5] - 1) * 0.2 * p_trad / 18.0)
                hist = np.where(np.array(HORAS) >= 12, np.minimum(hist + extra, s["cajas_instaladas"]), hist)
            abiertas = hist.copy()
            aplica = s["tienda_id"] in piloto and c["semana"] >= 11 and di in (4, 5)
            if aplica:  # regla del piloto con pronóstico (error ~10 %)
                pron = trad * rng_pron.lognormal(0, 0.10, size=len(HORAS))
                abiertas = np.clip(np.ceil(pron / META_CLIENTES_CAJA), 2, s["cajas_instaladas"])
            cpc = trad / abiertas
            espera = espera_minutos(cpc, rng)
            tasa_rec = np.maximum(0.002, 0.0167 + 0.0043 * (espera - 4))
            reclamos = rng.poisson(trad * tasa_rec)
            abandonos = np.round(trad * np.clip(0.015 * (espera - 5), 0, 0.25)).astype(int)
            ventas = (clientes - abandonos) * s["_ticket"] * rng.lognormal(0, 0.05, size=len(HORAS))
            bloques.append(pd.DataFrame({
                "fecha": c["fecha"], "semana": int(c["semana"]), "dia_idx": di, "hora": HORAS,
                "evento": c["evento"], "tienda_id": s["tienda_id"],
                "clientes": clientes, "clientes_caja_tradicional": trad, "clientes_autoservicio": auto,
                "cajas_abiertas": abiertas.astype(int),
                "cajas_requeridas": np.maximum(1, np.ceil(trad / META_CLIENTES_CAJA)).astype(int),
                "espera_min": np.round(espera, 2), "abandonos": abandonos, "reclamos": reclamos,
                "ventas_soles": np.round(ventas, 2),
                "articulos": np.round(clientes * s["_articulos"]).astype(int),
                "regla_aplicada": aplica,
            }))
    op = pd.concat(bloques, ignore_index=True)
    op["clientes_por_caja"] = np.round(op["clientes_caja_tradicional"] / op["cajas_abiertas"], 2)
    op["brecha_cajas"] = op["cajas_abiertas"] - op["cajas_requeridas"]
    op["minutos_espera_total"] = np.round(op["espera_min"] * op["clientes_caja_tradicional"], 1)
    op["cola_promedio"] = np.round(op["clientes_caja_tradicional"] * op["espera_min"] / 60.0, 1)  # ley de Little
    op["sobre_meta_espera"] = (op["espera_min"] > META_ESPERA).astype(int)
    op["costo_cajas_soles"] = op["cajas_abiertas"] * COSTO_CAJA_HORA
    return op


# ---------------------------------------------------------------- 3. segmentación
VARIABLES = {
    "indice_fin_de_semana": "Clientes vie–sáb 18–20 ÷ lun–jue 18–20",
    "pico_laborable": "Clientes lun–jue 18–20 ÷ promedio lun–jue",
    "ratio_pico_valle": "Hora más alta ÷ hora más baja (promedio)",
    "presion_capacidad": "Clientes por caja instalada, vie–sáb 18–20",
    "articulos_ticket": "Artículos por ticket",
    "log_m2": "Tamaño (log m²)",
}
# Se describen después, pero no entran al modelo: el autoservicio es una palanca operativa, no un comportamiento
# de la demanda, y la variabilidad semanal es sobre todo ruido. Formato y ciudad tampoco entran (solo repetirían
# la clasificación que ya existe).


def caracteristicas(t: pd.DataFrame, op: pd.DataFrame) -> pd.DataFrame:
    h = op[op["semana"] <= 8]
    punta = h["hora"].isin([18, 19])
    lj, vs = h["dia_idx"] <= 3, h["dia_idx"].isin([4, 5])
    g = lambda m: h[m].groupby("tienda_id")["clientes"].mean()
    perfil_h = h.groupby(["tienda_id", "hora"])["clientes"].mean().unstack()
    sem = h.groupby(["tienda_id", "semana"])["clientes"].sum().unstack()
    f = pd.DataFrame({
        "indice_fin_de_semana": g(vs & punta) / g(lj & punta),
        "pico_laborable": g(lj & punta) / g(lj),
        "ratio_pico_valle": perfil_h.max(axis=1) / perfil_h.min(axis=1),
        "presion_capacidad": h[vs & punta].groupby("tienda_id")["clientes_caja_tradicional"].mean()
                              / t.set_index("tienda_id")["cajas_instaladas"],
        "articulos_ticket": h.groupby("tienda_id")["articulos"].sum() / h.groupby("tienda_id")["clientes"].sum(),
        "log_m2": np.log(t.set_index("tienda_id")["m2"]),
    })
    desc = pd.DataFrame({
        "pct_autoservicio_real": h.groupby("tienda_id")["clientes_autoservicio"].sum() / h.groupby("tienda_id")["clientes"].sum(),
        "variabilidad_semanal": sem.std(axis=1) / sem.mean(axis=1),
    })
    return f.loc[t["tienda_id"], list(VARIABLES)], desc.loc[t["tienda_id"]]


NOMBRES = {  # nombre: (variable que lo define, signo)
    "Gran canasta": ("articulos_ticket", 1),
    "Fin de semana intenso": ("indice_fin_de_semana", 1),
    "Salida del trabajo": ("pico_laborable", 1),
    "Demanda estable": ("ratio_pico_valle", -1),
}


def segmentar(f: pd.DataFrame):
    X = StandardScaler().fit_transform(f.values)
    sil = {}
    for k in range(3, 7):
        km = KMeans(n_clusters=k, n_init=50, random_state=SEMILLA).fit(X)
        sil[k] = silhouette_score(X, km.labels_)
    # parsimonia: el k más pequeño cuya silueta está a menos de 0.01 de la mejor
    k = min(kk for kk, s in sil.items() if s >= max(sil.values()) - 0.01)
    km = KMeans(n_clusters=k, n_init=50, random_state=SEMILLA).fit(X)
    ward = AgglomerativeClustering(n_clusters=k, linkage="ward").fit(X)
    ari = adjusted_rand_score(km.labels_, ward.labels_)
    # nombres: asignación óptima entre clusters y nombres según los perfiles medios
    Z = pd.DataFrame(X, columns=f.columns).groupby(km.labels_).mean()
    nombres = list(NOMBRES)[:k] if k <= len(NOMBRES) else list(NOMBRES) + [f"Segmento {i}" for i in range(len(NOMBRES), k)]
    costo = np.zeros((k, len(nombres)))
    for j, n in enumerate(nombres):
        if n in NOMBRES:
            var, signo = NOMBRES[n]
            costo[:, j] = -signo * Z[var].values
    fila, col = linear_sum_assignment(costo)
    mapa = {int(c): nombres[j] for c, j in zip(fila, col)}
    etiquetas = np.array([mapa[int(c)] for c in km.labels_])
    pca = PCA(n_components=2, random_state=SEMILLA).fit(X)
    pcs = pca.transform(X)
    return k, sil, ari, etiquetas, pcs, pca.explained_variance_ratio_


def explicar(f: pd.DataFrame, etiquetas: np.ndarray):
    arbol = DecisionTreeClassifier(max_depth=3, min_samples_leaf=3, min_impurity_decrease=0.02,
                                   random_state=SEMILLA).fit(f.values, etiquetas)
    reglas = export_text(arbol, feature_names=list(f.columns), decimals=2)
    acierto = arbol.score(f.values, etiquetas)
    hojas = arbol.apply(f.values)
    # regla legible por tienda (camino desde la raíz)
    tr = arbol.tree_
    def camino(x):
        nodo, partes = 0, []
        while tr.children_left[nodo] != -1:
            var, umbral = f.columns[tr.feature[nodo]], tr.threshold[nodo]
            if x[tr.feature[nodo]] <= umbral:
                partes.append(f"{var} ≤ {umbral:.2f}"); nodo = tr.children_left[nodo]
            else:
                partes.append(f"{var} > {umbral:.2f}"); nodo = tr.children_right[nodo]
        return " y ".join(partes)
    por_tienda = [camino(x) for x in f.values]
    return reglas, acierto, por_tienda


# ---------------------------------------------------------------- 4. piloto y espejos
def elegir_piloto(t: pd.DataFrame, f: pd.DataFrame, op_hist: pd.DataFrame):
    h = op_hist[(op_hist["semana"] <= 8) & op_hist["dia_idx"].isin([4, 5]) & op_hist["hora"].isin([18, 19])]
    esp = (h.groupby("tienda_id")["minutos_espera_total"].sum() / h.groupby("tienda_id")["clientes_caja_tradicional"].sum())
    dolor = h.groupby("tienda_id")["sobre_meta_espera"].mean()
    base = pd.DataFrame({"segmento": t.set_index("tienda_id")["segmento"], "espera_punta": esp, "dolor": dolor,
                         "clientes_punta": h.groupby("tienda_id")["clientes"].mean()}).join(f)
    usar = ["espera_punta", "clientes_punta", "indice_fin_de_semana", "presion_capacidad"]
    Zm = pd.DataFrame(StandardScaler().fit_transform(base[usar]), index=base.index, columns=usar)
    pares, piloto, espejo = [], set(), set()
    caso = t.loc[t["es_tienda_del_caso"], "tienda_id"].iloc[0]
    for seg, grupo in base.groupby("segmento"):
        orden = list(grupo.sort_values(["dolor", "espera_punta"], ascending=False).index)
        if caso in orden:  # la tienda de la dinámica es la primera piloto de su segmento
            orden.remove(caso); orden.insert(0, caso)
        elegidas = orden[:2]
        libres = [i for i in grupo.index if i not in elegidas]
        for p in elegidas:
            if not libres:
                continue
            d = np.sqrt(((Zm.loc[libres] - Zm.loc[p]) ** 2).sum(axis=1))
            e = d.idxmin()
            libres.remove(e)
            piloto.add(p); espejo.add(e)
            pares.append({"par_id": f"P{len(pares) + 1}", "segmento": seg, "tienda_piloto_id": p,
                          "tienda_espejo_id": e, "distancia_emparejamiento": round(float(d.min()), 2)})
    return pd.DataFrame(pares), piloto, espejo


def did(op: pd.DataFrame, pares: pd.DataFrame, t: pd.DataFrame) -> pd.DataFrame:
    punta = op[op["dia_idx"].isin([4, 5]) & op["hora"].isin([18, 19]) & (op["semana"] >= 9)].copy()
    punta["fase"] = np.where(punta["semana"] <= 10, "pre", "post")
    agg = punta.groupby(["tienda_id", "fase"]).agg(
        mins=("minutos_espera_total", "sum"), trad=("clientes_caja_tradicional", "sum"),
        rec=("reclamos", "sum"), cajas=("cajas_abiertas", "sum"), dias=("fecha", "nunique"),
        sobre=("sobre_meta_espera", "mean"))
    agg["espera"] = agg["mins"] / agg["trad"]
    agg["reclamos_franja"] = agg["rec"] / agg["dias"]
    agg["cpc"] = agg["trad"] / agg["cajas"]
    nombre = t.set_index("tienda_id")["tienda"]
    filas = []
    for _, p in pares.iterrows():
        a, b = p["tienda_piloto_id"], p["tienda_espejo_id"]
        v = lambda tid, fase, m: float(agg.loc[(tid, fase), m])
        fila = p.to_dict()
        fila.update({"tienda_piloto": nombre[a], "tienda_espejo": nombre[b]})
        for m, etiqueta, dec in [("espera", "espera_min", 2), ("reclamos_franja", "reclamos_franja", 2), ("cpc", "clientes_por_caja", 1)]:
            pp, pq, ep, eq = v(a, "pre", m), v(a, "post", m), v(b, "pre", m), v(b, "post", m)
            fila.update({f"{etiqueta}_piloto_antes": round(pp, dec), f"{etiqueta}_piloto_despues": round(pq, dec),
                         f"{etiqueta}_espejo_antes": round(ep, dec), f"{etiqueta}_espejo_despues": round(eq, dec),
                         f"did_{etiqueta}": round((pq - pp) - (eq - ep), dec)})
        fila["cumple_meta_espera"] = fila["espera_min_piloto_despues"] <= META_ESPERA
        filas.append(fila)
    return pd.DataFrame(filas)


def tendencias_previas(op: pd.DataFrame, pares: pd.DataFrame) -> float:
    """Diferencia media semanal (piloto − espejo) en la espera de hora punta, semanas 1–10: debe ser estable."""
    punta = op[op["dia_idx"].isin([4, 5]) & op["hora"].isin([18, 19]) & (op["semana"] <= 10)]
    w = punta.groupby(["tienda_id", "semana"]).apply(
        lambda d: d["minutos_espera_total"].sum() / d["clientes_caja_tradicional"].sum(), include_groups=False).unstack()
    dif = pd.concat([w.loc[p] - w.loc[e] for p, e in zip(pares["tienda_piloto_id"], pares["tienda_espejo_id"])], axis=1).mean(axis=1)
    pendiente = np.polyfit(dif.index.values, dif.values, 1)[0]
    return float(pendiente)


# ---------------------------------------------------------------- main
def main():
    DATOS.mkdir(parents=True, exist_ok=True)
    t = crear_tiendas()
    cal = calendario()
    # 1) histórico sin piloto para segmentar y elegir
    op0 = operar(t, cal, piloto=set())
    f, desc = caracteristicas(t, op0)
    k, sil, ari, etiquetas, pcs, var_pca = segmentar(f)
    t["segmento"] = etiquetas
    reglas, acierto, regla_tienda = explicar(f, etiquetas)
    pares, piloto, espejo = elegir_piloto(t, f, op0)
    # 2) corrida final: misma demanda, piloto aplicado desde la semana 11
    op = operar(t, cal, piloto=piloto)
    assert op.loc[op["semana"] <= 10, "clientes"].equals(op0.loc[op0["semana"] <= 10, "clientes"]), "el histórico cambió"
    res = did(op, pares, t)
    pendiente = tendencias_previas(op, pares)

    # ---- salidas para Looker Studio
    t["grupo"] = np.where(t["tienda_id"].isin(piloto), "Piloto", np.where(t["tienda_id"].isin(espejo), "Espejo", "Resto"))
    par_de = {**dict(zip(pares["tienda_piloto_id"], pares["par_id"])), **dict(zip(pares["tienda_espejo_id"], pares["par_id"]))}
    t["par_id"] = t["tienda_id"].map(par_de).fillna("")
    contra = {**dict(zip(pares["tienda_piloto_id"], pares["tienda_espejo_id"])), **dict(zip(pares["tienda_espejo_id"], pares["tienda_piloto_id"]))}
    nombre = t.set_index("tienda_id")["tienda"]
    t["tienda_contraparte"] = t["tienda_id"].map(contra).map(nombre).fillna("")
    t["regla_arbol"] = regla_tienda
    t["pc1"], t["pc2"] = np.round(pcs[:, 0], 3), np.round(pcs[:, 1], 3)
    fv = pd.concat([f, desc], axis=1).reset_index(drop=True).round(3)
    tiendas = pd.concat([t.drop(columns=[c for c in t.columns if c.startswith("_")] + ["pct_autoservicio"]).reset_index(drop=True), fv], axis=1)
    tiendas.to_csv(DATOS / "tiendas.csv", index=False, encoding="utf-8")

    dim = tiendas.set_index("tienda_id")[["tienda", "ciudad", "region", "ciudad_pais", "formato", "segmento", "grupo", "par_id"]]
    op = op.join(dim, on="tienda_id")
    op["dia_semana"] = op["dia_idx"].map(lambda i: DIAS[i])
    op["dia_num"] = op["dia_idx"] + 1
    op["tipo_dia"] = op["dia_idx"].map(lambda i: "Lun–Jue" if i <= 3 else ["Viernes", "Sábado", "Domingo"][i - 4])
    op["hora_punta_finde"] = (op["dia_idx"].isin([4, 5]) & op["hora"].isin([18, 19])).astype(int)
    op["franja"] = np.where(op["hora"].isin([18, 19]), "18–20 h", np.where(op["hora"].isin([12, 13, 14]), "12–15 h", "Resto"))
    op["fase"] = np.select([op["semana"] <= 8, op["semana"] <= 10], ["Histórico", "Línea base"], "Aplicación")
    op["semana_piloto"] = np.where(op["semana"] >= 9, op["semana"] - 8, 0)
    op["fecha"] = pd.to_datetime(op["fecha"]).dt.strftime("%Y-%m-%d")
    cols = ["fecha", "semana", "semana_piloto", "fase", "dia_semana", "dia_num", "tipo_dia", "hora", "franja",
            "hora_punta_finde", "evento", "tienda_id", "tienda", "ciudad", "region", "ciudad_pais", "formato",
            "segmento", "grupo", "par_id", "regla_aplicada", "clientes", "clientes_caja_tradicional",
            "clientes_autoservicio", "cajas_abiertas", "cajas_requeridas", "brecha_cajas", "clientes_por_caja",
            "espera_min", "minutos_espera_total", "sobre_meta_espera", "cola_promedio", "abandonos", "reclamos",
            "ventas_soles", "articulos", "costo_cajas_soles"]
    op["regla_aplicada"] = op["regla_aplicada"].astype(int)
    op[cols].to_csv(DATOS / "operacion_hora.csv", index=False, encoding="utf-8")
    res.to_csv(DATOS / "pares_piloto.csv", index=False, encoding="utf-8")

    perfil = tiendas.groupby("segmento").agg(
        tiendas=("tienda_id", "count"),
        formatos=("formato", lambda s: ", ".join(f"{k} ({v})" for k, v in s.value_counts().items())),
        **{v: (v, "mean") for v in VARIABLES}).round(3).reset_index()
    perfil.to_csv(DATOS / "segmentos.csv", index=False, encoding="utf-8")

    # ---- reporte
    hp = op[op["hora_punta_finde"] == 1]
    def esp(grupo, fase):
        x = hp[(hp["grupo"] == grupo) & (hp["fase"] == fase)]
        return x["minutos_espera_total"].sum() / x["clientes_caja_tradicional"].sum()
    ag = {(g, fz): esp(g, fz) for g in ("Piloto", "Espejo") for fz in ("Línea base", "Aplicación")}
    did_ag = (ag["Piloto", "Aplicación"] - ag["Piloto", "Línea base"]) - (ag["Espejo", "Aplicación"] - ag["Espejo", "Línea base"])
    pr = res
    peso = lambda col: float(pr[col].mean())
    seg_did = res.groupby("segmento")["did_espera_min"].mean().round(2)
    lineas = [
        "# Resultados del modelo · caso cajas en hora punta",
        "",
        "> Datos simulados con semilla fija para mostrar el método. El efecto del piloto **no se inyecta**: sale de abrir",
        "> cajas con la regla ÷ 20 en la simulación de colas. No representa a ninguna empresa real.",
        "",
        f"Cadena ficticia: {len(t)} tiendas, {SEMANAS} semanas por hora ({len(op):,} filas).",
        "",
        "## 1. Segmentación (K-means sobre el histórico, semanas 1–8)",
        "",
        "Variables (estandarizadas): " + "; ".join(f"`{k}` = {v}" for k, v in VARIABLES.items()) + ".",
        "El formato, la ciudad y el autoservicio no entran al modelo: se usan después para describir los segmentos.",
        "k se elige por silueta (el más simple a menos de 0.01 del mejor).",
        "",
        "| k | Silueta |", "|---:|---:|",
        *[f"| {kk} | {s:.3f}{' ← elegido' if kk == k else ''} |" for kk, s in sil.items()],
        "",
        f"- Coincidencia con el jerárquico de Ward (índice de Rand ajustado): **{ari:.2f}** (1 = idénticos).",
        f"- El plano de 2 componentes principales explica {var_pca.sum():.0%} de la variación (útil para el gráfico de dispersión).",
        "",
        "### Perfil de cada segmento", "",
        "| Segmento | Tiendas | Formatos | Índice fin de semana | Pico laborable | Presión de capacidad | Artículos por ticket |",
        "|---|---:|---|---:|---:|---:|---:|",
        *[f"| {r.segmento} | {r.tiendas} | {r.formatos} | {r.indice_fin_de_semana:.2f} | {r.pico_laborable:.2f} | {r.presion_capacidad:.1f} | {r.articulos_ticket:.1f} |"
          for r in perfil.itertuples()],
        "",
        "## 2. Reglas del árbol de decisión (profundidad 3)", "",
        f"Acierto al reproducir los segmentos: **{acierto:.0%}**.", "",
        "```", reglas.strip(), "```",
        "",
        "## 3. Piloto y tiendas espejo", "",
        "Dos tiendas piloto por segmento (las de más espera en hora punta) y, para cada una, la tienda más parecida",
        "del mismo segmento antes del piloto (vecino más cercano en espera, clientes, índice de fin de semana y presión).",
        "",
        f"Tendencias previas (semanas 1–10): la diferencia piloto − espejo cambia {pendiente:+.2f} min por semana (cerca de 0 = paralelas).",
        "",
        "| Par | Segmento | Piloto | Espejo | Espera piloto antes → después | Espera espejo antes → después | Impacto neto (DiD) |",
        "|---|---|---|---|---:|---:|---:|",
        *[f"| {r.par_id} | {r.segmento} | {r.tienda_piloto} | {r.tienda_espejo} | {r.espera_min_piloto_antes:.1f} → {r.espera_min_piloto_despues:.1f} | "
          f"{r.espera_min_espejo_antes:.1f} → {r.espera_min_espejo_despues:.1f} | {r.did_espera_min:+.1f} min |" for r in res.itertuples()],
        "",
        "## 4. Impacto en la hora punta (vie–sáb, 18–20 h)", "",
        "**Agregado, ponderado por clientes (es lo que calcula el dashboard de Looker):**",
        f"- Espera en tiendas piloto: {ag['Piloto', 'Línea base']:.1f} → {ag['Piloto', 'Aplicación']:.1f} min.",
        f"- Espera en tiendas espejo: {ag['Espejo', 'Línea base']:.1f} → {ag['Espejo', 'Aplicación']:.1f} min "
        "(la campaña navideña y el Black Friday suben la demanda en todas).",
        f"- **Impacto neto (diferencias en diferencias): {did_ag:+.1f} min de espera.**",
        "",
        "**Promedio de los pares (cada par pesa igual, sin importar el tamaño de la tienda):**",
        f"- Piloto {peso('espera_min_piloto_antes'):.1f} → {peso('espera_min_piloto_despues'):.1f} min; "
        f"espejo {peso('espera_min_espejo_antes'):.1f} → {peso('espera_min_espejo_despues'):.1f} min.",
        f"- Impacto neto promedio: {peso('did_espera_min'):+.1f} min de espera y "
        f"{peso('did_reclamos_franja'):+.1f} reclamos por tienda-día en la franja.",
        f"- Pares que cumplen la meta de ≤ {META_ESPERA:.0f} min después del piloto: {int(res['cumple_meta_espera'].sum())} de {len(res)}.",
        "- Impacto neto promedio por segmento (min): " + ", ".join(f"{s} {v:+.1f}" for s, v in seg_did.items()) + ".",
        "",
        "Lectura: escalar primero en los segmentos con mayor impacto neto; donde la presión de capacidad supera las cajas",
        "instaladas, la regla no alcanza y hay que evaluar autoservicio o cajas adicionales.",
    ]
    REPORTE.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
