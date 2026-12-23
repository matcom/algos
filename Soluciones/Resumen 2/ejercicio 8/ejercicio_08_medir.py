"""Corre los experimentos del ejercicio 8.   Uso:  python ejercicio_08_medir.py

Escribe ejercicio_08_resultados.csv (una fila por familia, tamaño, instancia y algoritmo) y
ejercicio_08_fiabilidad.csv (repeticiones del mismo trabajo, con y sin carga en la máquina), e imprime
el informe.

Dos corridas por algoritmo y por instancia:
  * la INSTRUMENTADA (dinic_contado, fifo) produce los conteos, que son deterministas;
  * la LIMPIA (dinic_libro, fifo_limpio: el mismo algoritmo sin contadores) produce los milisegundos
    (el mejor de 3, con el recolector de basura apagado), que no lo son.
Se exige que las dos dejen la misma red residual (y las mismas alturas): son el mismo algoritmo.

Cada instancia se comprueba antes de contar nada:
  * los tres algoritmos y el Dinic en C de scipy dan el mismo valor;
  * cada resultado trae un flujo válido y un corte de su misma capacidad (dualidad débil);
  * lo contado cumple las cotas de los capítulos: si no las cumpliera, el experimento se detiene, porque
    sería un error de este código o de la demostración.
"""
from __future__ import annotations

import csv
import gc
import math
import os
import platform
import statistics
import subprocess
import sys
import time
from pathlib import Path

import ejercicio_08 as E

AQUI = Path(__file__).resolve().parent
PLAN = {"escaleras": (4, 8, 12, 16, 24, 32),
        "embudo": (50, 100, 200, 400, 800),
        "capas": (4, 6, 8, 12, 16, 20)}
INSTANCIAS = {"escaleras": 1, "embudo": 8, "capas": 8}
ALGS = ("dinic", "fifo", "fifo_heur")
NOMBRE = {"dinic": "Dinic", "fifo": "FIFO puro", "fifo_heur": "FIFO + relabel global + gap"}
FAMILIAS = {"escaleras": "escaleras bipartitas (cap. 13, §12)", "embudo": "embudo (cap. 14, §11)",
            "capas": "redes en capas al azar"}
EJECUTAR = {"dinic": E.dinic_contado, "fifo": E.fifo_puro, "fifo_heur": E.fifo_heur}
LIMPIA = {"dinic": lambda n, A, s, t: E.dinic_libro(n, A, s, t),
          "fifo": lambda n, A, s, t: E.fifo_limpio(n, A, s, t),
          "fifo_heur": lambda n, A, s, t: E.fifo_limpio(n, A, s, t, gap=True, global_cada=1)}


# --------------------------------------------------------------------------- #
# Medición
# --------------------------------------------------------------------------- #
def mejor_tiempo(f, rep=3):
    """(milisegundos del mejor de rep corridas, resultado de la primera).  Sin recolector de basura."""
    gc.collect()
    gc.disable()
    try:
        mejor, primero = math.inf, None
        for i in range(rep):
            t0 = time.perf_counter()
            r = f()
            mejor = min(mejor, time.perf_counter() - t0)
            primero = r if i == 0 else primero
    finally:
        gc.enable()
    return mejor * 1000, primero


def verificar_cotas(V, E_, unitaria, dinic, fifo, heur):
    """Las cotas de los capítulos contra lo contado.  Cualquier AssertionError detiene el experimento."""
    # ---- Dinic (cap. 13) ----
    ds = [f["dist"] for f in dinic["fases"]]
    assert all(x < y for x, y in zip(ds, ds[1:])), "la distancia debe crecer en cada fase (§9)"
    assert dinic["n_fases"] <= V - 1, "a lo sumo V - 1 fases (§9)"
    if unitaria:
        assert dinic["n_fases"] < E.cota_fases(V, True), "menos de 2√V + 1 fases (§12)"
    for f in dinic["fases"]:
        assert f["dfs"] == f["avances"] + f["en_camino"]
        assert f["en_camino"] == f["dist"] * f["aug"], "cada aumento deja ℓ posiciones"
        assert f["aug"] <= E_, "a lo sumo E aumentos por fase (Lema 4)"
        assert f["avances"] <= 2 * E_ and f["bfs"] <= 2 * E_
        if unitaria:
            assert f["en_camino"] <= E_, "con capacidades 1 cada arista entra en a lo sumo un camino"
    assert dinic["examinadas"] <= E.cota_examinadas(V, E_, False)
    if unitaria:
        assert dinic["examinadas"] <= E.cota_examinadas(V, E_, True)
    # ---- push-relabel (cap. 14) ----
    cotas = E.cotas_push_relabel(V, E_)
    for r in (fifo, heur):
        C = r["C"]
        assert C["sat"] + C["init"] <= cotas["sat"], "saturantes <= (2V - 1)E (§7)"
        assert C["nosat"] < cotas["nosat_fifo"], "no saturantes < 4V³ (§9, y §11 con heurísticas)"
        assert C["nosat"] <= cotas["nosat_generico"]
        assert C["sub_total"] <= cotas["sub_total"], "altura total ganada <= (2V - 1)(V - 2) (§6, §11)"
        assert max(r["h"]) <= 2 * V - 1
        assert C["subidas"] <= C["sub_total"], "cada subida sube al menos 1"
        assert C["avances"] <= cotas["avances"], "recorridos de la arista actual <= 4VE"
        assert C["esc_reetiq"] <= cotas["esc_reetiq"]
        assert C["bfs_glob"] <= 2 * E_ * C["glob"], "cada BFS global lee a lo sumo 2E posiciones"
        assert C["esc_gap"] == V * C["gaps"] and C["gaps"] <= C["reetiq"]
        if unitaria:
            assert C["nosat"] == 0, "con capacidades 1 todo empuje satura"
    assert fifo["C"]["glob"] == 0 and fifo["C"]["gaps"] == 0 and heur["C"]["glob"] >= 1
    assert heur["C"]["glob"] <= 1 + heur["C"]["reetiq"] // V, "un relabel global cada V reetiquetados"


def medir_instancia(fam, tam, i):
    n, A = E.instancia(fam, tam, i)
    s, t = 0, n - 1
    V, E_, unit = n, len(A), E.es_unitaria(n, A, s, t)
    oraculo = E.flujo_scipy(n, A, s, t)
    cont, ms_cont, ms_limp = {}, {}, {}
    for alg in ALGS:
        ms_cont[alg], cont[alg] = mejor_tiempo(lambda f=EJECUTAR[alg]: f(n, A, s, t))
        assert E.certificar(n, A, s, t, cont[alg]) == oraculo, (fam, tam, i, alg)
        ms_limp[alg], limpio = mejor_tiempo(lambda f=LIMPIA[alg]: f(n, A, s, t))
        assert limpio[0] == oraculo
        assert limpio[-1] == cont[alg]["R"][2], "la versión limpia debe dejar la misma residual"
        if alg != "dinic":
            assert limpio[1] == cont[alg]["h"], "y las mismas alturas"
    verificar_cotas(V, E_, unit, cont["dinic"], cont["fifo"], cont["fifo_heur"])
    filas = []
    for alg in ALGS:
        r = cont[alg]
        fila = dict(familia=fam, tam=tam, inst=i, V=V, E=E_, unitaria=int(unit), algoritmo=alg,
                    valor=r["valor"], ms=round(ms_limp[alg], 4), ms_contado=round(ms_cont[alg], 4))
        if alg == "dinic":
            fila.update({k: r[k] for k in ("n_fases", "bfs_total", "dfs_total", "examinadas", "bfs_final",
                                           "aug", "trabajo")})
            fila["avances"] = sum(f["avances"] for f in r["fases"])
            fila["en_camino"] = sum(f["en_camino"] for f in r["fases"])
            fila["llamadas"] = sum(f["llamadas"] for f in r["fases"])
        else:
            fila.update(r["C"])
            fila["h_max"] = max(r["h"])
        filas.append(fila)
    return filas


def medir_todo(verboso=True):
    filas = []
    for fam, tams in PLAN.items():
        for tam in tams:
            for i in range(INSTANCIAS[fam]):
                filas += medir_instancia(fam, tam, i)
            if verboso:
                print(f"  {fam:9} tam={tam:3} listo", flush=True)
    return filas


def guardar_csv(filas, ruta):
    campos = []
    for f in filas:
        campos += [k for k in f if k not in campos]
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)


def leer_csv(ruta=None):
    ruta = ruta or AQUI / "ejercicio_08_resultados.csv"
    with open(ruta, newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    for f in filas:
        for k, v in f.items():
            if k not in ("familia", "algoritmo", "condicion", "ms_todos") and v != "":
                f[k] = float(v) if "." in v or "e" in v.lower() else int(v)
    return filas


# --------------------------------------------------------------------------- #
# Agregación, pendientes y formato
# --------------------------------------------------------------------------- #
def grupo(filas, fam, tam, alg):
    return [f for f in filas if f["familia"] == fam and f["tam"] == tam and f["algoritmo"] == alg]


def media(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def pendiente(xs, ys):
    """Pendiente de la recta de mínimos cuadrados de log y contra log x."""
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]
    mx, my = media(lx), media(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def serie(filas, fam, alg, campo, f=media):
    """(lista de V, lista de valores agregados con f) a lo largo de los tamaños de la familia."""
    Vs, ys = [], []
    for tam in PLAN[fam]:
        g = grupo(filas, fam, tam, alg)
        Vs.append(media(x["V"] for x in g))
        ys.append(f([x[campo] for x in g]))
    return Vs, ys


def es_unitaria(filas, fam):
    return grupo(filas, fam, PLAN[fam][0], "dinic")[0]["unitaria"] == 1


def fmt(x, dec=0):
    """Número con espacio como separador de miles y coma decimal, para el texto en español."""
    return f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")


def sci(x):
    """3,2·10⁻⁴ en LaTeX (sin los signos de dólar)."""
    if x == 0:
        return "0"
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    return f"{m:.1f}".replace(".", "{,}") + r" \cdot 10^{" + str(e) + "}"


def razon(x):
    """Un cociente medido/cota: decimal si es 'grande', notación científica si es chico."""
    if x == 0:
        return "0"
    return fmt(x, 3) if x >= 0.01 else f"${sci(x)}$"


# --------------------------------------------------------------------------- #
# Tablas en Markdown (las mismas que usa ejercicio-08.md)
# --------------------------------------------------------------------------- #
def tabla_dinic(filas, fam):
    unit = es_unitaria(filas, fam)
    orden = "$E\\sqrt V$" if unit else "$V^2 E$"
    out = [f"| $V$ | $E$ | fases | cota de fases | aristas examinadas | examinadas / {orden} "
           "| examinadas / cota explícita | ms |", "|" + "---:|" * 8]
    for tam in PLAN[fam]:
        g = grupo(filas, fam, tam, "dinic")
        V, E_ = media(x["V"] for x in g), media(x["E"] for x in g)
        fases = [x["n_fases"] for x in g]
        o = media(x["examinadas"] / (x["E"] * math.sqrt(x["V"]) if unit else x["V"] ** 2 * x["E"]) for x in g)
        peor = max(x["examinadas"] / E.cota_examinadas(x["V"], x["E"], unit) for x in g)
        fs = f"{fases[0]}" if len(set(fases)) == 1 else f"{fmt(media(fases), 1)} (máx. {max(fases)})"
        cf = f"$2\\sqrt V + 1 = {fmt(E.cota_fases(V, True), 1)}$" if unit else f"$V - 1 = {fmt(V - 1)}$"
        out.append(f"| {fmt(V)} | {fmt(E_)} | {fs} | {cf} | {fmt(media(x['examinadas'] for x in g))} "
                   f"| {razon(o)} | {razon(peor)} | {fmt(media(x['ms'] for x in g), 2)} |")
    return "\n".join(out)


def tabla_fifo(filas, fam, alg="fifo_heur"):
    out = ["| $V$ | $E$ | saturantes | no saturantes | subidas (local + global + gap) | altura ganada "
           "| sat. / cota | no sat. / $4V^3$ | altura / cota | trabajo / $V^3$ | ms |", "|" + "---:|" * 11]
    for tam in PLAN[fam]:
        g = grupo(filas, fam, tam, alg)
        V, E_ = media(x["V"] for x in g), media(x["E"] for x in g)
        sub = (f"{fmt(media(x['subidas'] for x in g))} ({fmt(media(x['reetiq'] for x in g))} + "
               f"{fmt(media(x['n_sub_glob'] for x in g))} + {fmt(media(x['n_sub_gap'] for x in g))})")
        cot = [E.cotas_push_relabel(x["V"], x["E"]) for x in g]
        out.append(
            f"| {fmt(V)} | {fmt(E_)} | {fmt(media(x['sat'] for x in g))} | {fmt(media(x['nosat'] for x in g))} "
            f"| {sub} | {fmt(media(x['sub_total'] for x in g))} "
            f"| {razon(max((x['sat'] + x['init']) / c['sat'] for x, c in zip(g, cot)))} "
            f"| {razon(max(x['nosat'] / c['nosat_fifo'] for x, c in zip(g, cot)))} "
            f"| {razon(max(x['sub_total'] / c['sub_total'] for x, c in zip(g, cot)))} "
            f"| {razon(max(x['trabajo'] / x['V'] ** 3 for x in g))} "
            f"| {fmt(media(x['ms'] for x in g), 2)} |")
    return "\n".join(out)


def tabla_comparacion(filas, fam):
    out = ["| $V$ | empujes: puro | con heur. | subidas: puro | con heur. | trabajo: puro | con heur. "
           "| ms: puro | con heur. |", "|" + "---:|" * 9]
    for tam in PLAN[fam]:
        gp, gh = grupo(filas, fam, tam, "fifo"), grupo(filas, fam, tam, "fifo_heur")
        out.append(f"| {fmt(media(x['V'] for x in gp))} | {fmt(media(x['empujes'] for x in gp))} "
                   f"| {fmt(media(x['empujes'] for x in gh))} | {fmt(media(x['subidas'] for x in gp))} "
                   f"| {fmt(media(x['subidas'] for x in gh))} | {fmt(media(x['trabajo'] for x in gp))} "
                   f"| {fmt(media(x['trabajo'] for x in gh))} | {fmt(media(x['ms'] for x in gp), 2)} "
                   f"| {fmt(media(x['ms'] for x in gh), 2)} |")
    return "\n".join(out)


def tabla_tiempos(filas, fam):
    out = ["| $V$ | Dinic | FIFO puro | FIFO + heur. | contar cuesta: Dinic | contar cuesta: FIFO + heur. |",
           "|" + "---:|" * 6]
    for tam in PLAN[fam]:
        g = {a: grupo(filas, fam, tam, a) for a in ALGS}
        ov = {a: media(x["ms_contado"] for x in g[a]) / media(x["ms"] for x in g[a]) for a in ALGS}
        out.append(f"| {fmt(media(x['V'] for x in g['dinic']))} "
                   + "".join(f"| {fmt(media(x['ms'] for x in g[a]), 2)} " for a in ALGS)
                   + f"| ×{fmt(ov['dinic'], 2)} | ×{fmt(ov['fifo_heur'], 2)} |")
    return "\n".join(out)


def resumen_cotas(filas):
    """Una fila por (familia, algoritmo, cota): pendiente medida (todos los tamaños y los tres mayores),
    pendiente de la cota evaluada en las mismas instancias, y medido / cota en el mayor tamaño."""
    res = []
    for fam in PLAN:
        unit = es_unitaria(filas, fam)
        g = grupo(filas, fam, PLAN[fam][-1], "dinic")
        Vs, ex = serie(filas, fam, "dinic", "examinadas")
        _, Es = serie(filas, fam, "dinic", "E")
        cotas = {"V²E": ([v * v * e for v, e in zip(Vs, Es)],
                         max(x["examinadas"] / (x["V"] ** 2 * x["E"]) for x in g))}
        if unit:
            cotas = {"E√V": ([e * math.sqrt(v) for v, e in zip(Vs, Es)],
                             max(x["examinadas"] / (x["E"] * math.sqrt(x["V"])) for x in g)), **cotas}
        for nombre, (valores, razon_) in cotas.items():
            u = nombre == "E√V"
            res.append(dict(familia=fam, alg="dinic", cota=nombre, pend=pendiente(Vs, ex),
                            pend3=pendiente(Vs[-3:], ex[-3:]), pend_cota=pendiente(Vs, valores),
                            razon=razon_,
                            razon_fases=max(x["n_fases"] / E.cota_fases(x["V"], u) for x in g),
                            razon_expl=max(x["examinadas"] / E.cota_examinadas(x["V"], x["E"], u) for x in g)))
        for alg in ("fifo", "fifo_heur"):
            Vs, tr = serie(filas, fam, alg, "trabajo")
            g = grupo(filas, fam, PLAN[fam][-1], alg)
            cot = [E.cotas_push_relabel(x["V"], x["E"]) for x in g]
            res.append(dict(familia=fam, alg=alg, cota="V³", pend=pendiente(Vs, tr),
                            pend3=pendiente(Vs[-3:], tr[-3:]), pend_cota=3.0,
                            razon=max(x["trabajo"] / x["V"] ** 3 for x in g),
                            razon_nosat=max(x["nosat"] / c["nosat_fifo"] for x, c in zip(g, cot)),
                            razon_sat=max((x["sat"] + x["init"]) / c["sat"] for x, c in zip(g, cot)),
                            razon_altura=max(x["sub_total"] / c["sub_total"] for x, c in zip(g, cot))))
    return res


def fases_escaleras(filas):
    """(k, V, fases) de las escaleras: la familia que hace tocar la cota de fases."""
    return [(g[0]["tam"], g[0]["V"], g[0]["n_fases"]) for g in
            (grupo(filas, "escaleras", k, "dinic") for k in PLAN["escaleras"])]


def costo_unitario(filas):
    """ns por unidad de trabajo (ms de la versión limpia sobre el trabajo contado): mínimo, mediana, máximo."""
    out = {}
    for alg in ALGS:
        v = sorted(1e6 * x["ms"] / x["trabajo"] for x in filas if x["algoritmo"] == alg and x["trabajo"] > 0)
        out[alg] = (v[0], v[len(v) // 2], v[-1])
    return out


def discordancias(filas):
    """Por (familia, tamaño): quién hace menos trabajo y quién tarda menos entre Dinic y FIFO + heurísticas."""
    out = []
    for fam in PLAN:
        for tam in PLAN[fam]:
            gd, gh = grupo(filas, fam, tam, "dinic"), grupo(filas, fam, tam, "fifo_heur")
            td, th = media(x["trabajo"] for x in gd), media(x["trabajo"] for x in gh)
            md, mh = media(x["ms"] for x in gd), media(x["ms"] for x in gh)
            out.append(dict(familia=fam, V=gd[0]["V"], trabajo_dinic=td, trabajo_heur=th, ms_dinic=md, ms_heur=mh,
                            por_cuenta="Dinic" if td < th else "FIFO + heur.",
                            por_tiempo="Dinic" if md < mh else "FIFO + heur."))
    return out


def tabla_discordancias(filas, fam):
    out = ["| $V$ | trabajo: Dinic | trabajo: FIFO + heur. | menos trabajo | ms: Dinic | ms: FIFO + heur. "
           "| más rápido |", "|" + "---:|" * 7]
    for d in (x for x in discordancias(filas) if x["familia"] == fam):
        marca = " ←" if d["por_cuenta"] != d["por_tiempo"] and min(d["ms_dinic"], d["ms_heur"]) >= 0.1 else ""
        out.append(f"| {fmt(d['V'])} | {fmt(d['trabajo_dinic'])} | {fmt(d['trabajo_heur'])} | {d['por_cuenta']} "
                   f"| {fmt(d['ms_dinic'], 2)} | {fmt(d['ms_heur'], 2)} | {d['por_tiempo']}{marca} |")
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# Por qué los conteos son más fiables que los segundos
# --------------------------------------------------------------------------- #
def con_carga(f):
    """Corre f mientras otro proceso gasta el procesador (esta máquina tiene un solo núcleo)."""
    hijo = subprocess.Popen([sys.executable, "-c", "while True: pass"])
    try:
        time.sleep(0.2)
        return f()
    finally:
        hijo.kill()
        hijo.wait()


def repetir(fam, tam, alg, veces):
    """`veces` corridas limpias del mismo trabajo (ms) y, en la misma condición, el conteo de la instrumentada."""
    n, A = E.instancia(fam, tam, 0)
    ms = [mejor_tiempo(lambda: LIMPIA[alg](n, A, 0, n - 1), rep=1)[0] for _ in range(veces)]
    r = EJECUTAR[alg](n, A, 0, n - 1)
    return ms, (r["trabajo"] if alg == "dinic" else r["C"]["trabajo"])


def fiabilidad(veces=15):
    filas = []
    casos = (("embudo", 200, "dinic"), ("embudo", 200, "fifo"), ("embudo", 200, "fifo_heur"),
             ("escaleras", 24, "dinic"), ("escaleras", 24, "fifo_heur"))
    for fam, tam, alg in casos:
        vistos = set()
        for condicion, corre in (("sola", lambda: repetir(fam, tam, alg, veces)),
                                 ("con carga", lambda: con_carga(lambda: repetir(fam, tam, alg, veces)))):
            ms, trabajo = corre()
            vistos.add(trabajo)
            filas.append(dict(familia=fam, tam=tam, algoritmo=alg, condicion=condicion, veces=veces,
                              trabajo=trabajo, ms_min=round(min(ms), 3), ms_mediana=round(statistics.median(ms), 3),
                              ms_max=round(max(ms), 3), cv=round(statistics.pstdev(ms) / statistics.mean(ms), 4),
                              ms_todos=";".join(f"{x:.3f}" for x in ms)))
        assert len(vistos) == 1, "los conteos deben ser idénticos con y sin carga"
    return filas


def leer_fiabilidad(ruta=None):
    return leer_csv(ruta or AQUI / "ejercicio_08_fiabilidad.csv")


def tabla_fiabilidad(fia):
    nombre = {"dinic": "Dinic", "fifo": "FIFO puro", "fifo_heur": "FIFO + heur."}
    out = ["| caso | condición | trabajo contado | ms: mínimo | mediana | máximo | mediana / mediana sola |",
           "|---|---|---:|---:|---:|---:|---:|"]
    base = {}
    for f in fia:
        clave = (f["familia"], f["tam"], f["algoritmo"])
        if f["condicion"] == "sola":
            base[clave] = f["ms_mediana"]
        out.append(f"| {nombre[f['algoritmo']]}, {f['familia']} {f['tam']} | {f['condicion']} | {fmt(f['trabajo'])} "
                   f"| {fmt(f['ms_min'], 2)} | {fmt(f['ms_mediana'], 2)} | {fmt(f['ms_max'], 2)} "
                   f"| ×{fmt(f['ms_mediana'] / base[clave], 2)} |")
    return "\n".join(out)


def tabla_pendientes(filas):
    """Pendiente log-log de lo medido contra V (todos los tamaños y los tres mayores) frente a la pendiente de la
    cota evaluada en las mismas instancias, y el cociente medido / cota en el mayor tamaño."""
    nombre = {"dinic": "Dinic", "fifo": "FIFO puro", "fifo_heur": "FIFO + heur."}
    qué = {"dinic": "aristas examinadas", "fifo": "trabajo", "fifo_heur": "trabajo"}
    out = ["| familia | algoritmo | cantidad | cota | pendiente medida (todos / 3 mayores) | pendiente de la cota "
           "| medido / cota, mayor tamaño |", "|---|---|---|---|---:|---:|---:|"]
    for r in resumen_cotas(filas):
        cota = {"E√V": "$E\\sqrt V$", "V²E": "$V^2E$", "V³": "$V^3$"}[r["cota"]]
        out.append(f"| {r['familia']} | {nombre[r['alg']]} | {qué[r['alg']]} | {cota} "
                   f"| {fmt(r['pend'], 2)} / {fmt(r['pend3'], 2)} | {fmt(r['pend_cota'], 2)} | {razon(r['razon'])} |")
    return "\n".join(out)


def tabla_razones(filas):
    """Cada cantidad contada contra su cota explícita, en el mayor tamaño de cada familia (el peor de las instancias)."""
    cols = list(PLAN)
    filas_t = {}

    def poner(nombre, familia, valor):
        filas_t.setdefault(nombre, {})[familia] = valor

    for fam in cols:
        unit = es_unitaria(filas, fam)
        gd = grupo(filas, fam, PLAN[fam][-1], "dinic")
        poner("Dinic: fases / cota ($2\\sqrt V + 1$ si es unitaria, $V - 1$ si no)", fam,
              max(x["n_fases"] / E.cota_fases(x["V"], unit) for x in gd))
        poner("Dinic: examinadas / cota explícita (de $E\\sqrt V$ si es unitaria, de $V^2E$ si no)", fam,
              max(x["examinadas"] / E.cota_examinadas(x["V"], x["E"], unit) for x in gd))
        for alg, et in (("fifo", "FIFO puro"), ("fifo_heur", "FIFO + heur.")):
            g = grupo(filas, fam, PLAN[fam][-1], alg)
            cot = [E.cotas_push_relabel(x["V"], x["E"]) for x in g]
            poner(f"{et}: saturantes / $(2V-1)E$", fam, max((x["sat"] + x["init"]) / c["sat"] for x, c in zip(g, cot)))
            poner(f"{et}: no saturantes / $4V^3$", fam, max(x["nosat"] / c["nosat_fifo"] for x, c in zip(g, cot)))
            poner(f"{et}: altura ganada / $(2V-1)(V-2)$", fam, max(x["sub_total"] / c["sub_total"] for x, c in zip(g, cot)))
            poner(f"{et}: recorridos de la arista actual / $4VE$", fam, max(x["avances"] / c["avances"] for x, c in zip(g, cot)))
            poner(f"{et}: trabajo / $V^3$", fam, max(x["trabajo"] / x["V"] ** 3 for x in g))
    out = ["| cantidad | " + " | ".join(f"{f} ($V = {fmt(grupo(filas, f, PLAN[f][-1], 'dinic')[0]['V'])}$)" for f in cols) + " |",
           "|---|" + "---:|" * len(cols)]
    for nombre, por_fam in filas_t.items():
        out.append(f"| {nombre} | " + " | ".join(razon(por_fam[f]) for f in cols) + " |")
    return "\n".join(out)


def entorno():
    return (f"Python {platform.python_version()} · {platform.system()} {platform.machine()} · "
            f"{os.cpu_count()} núcleo(s)")


def informe(filas, fia):
    print("Entorno:", entorno())
    print(f"Filas del CSV: {len(filas)}  (instancias por tamaño: "
          + ", ".join(f"{fam} {INSTANCIAS[fam]}" for fam in PLAN) + ")")
    for fam in PLAN:
        print(f"\n===== {FAMILIAS[fam]} =====")
        print("\n-- Dinic --\n" + tabla_dinic(filas, fam))
        print("\n-- FIFO + relabel global + gap --\n" + tabla_fifo(filas, fam))
        print("\n-- FIFO puro --\n" + tabla_fifo(filas, fam, "fifo"))
        print("\n-- puro contra con heurísticas --\n" + tabla_comparacion(filas, fam))
        print("\n-- milisegundos de las versiones sin contadores (el mejor de 3) --\n" + tabla_tiempos(filas, fam))
        print("\n-- Dinic contra FIFO + heurísticas: ¿cuenta y reloj coinciden? --\n" + tabla_discordancias(filas, fam))
    print("\n===== cotas =====")
    for r in resumen_cotas(filas):
        if r["alg"] == "dinic":
            extra = f"  fases/cota {r['razon_fases']:.3f}  examinadas/cota explícita {r['razon_expl']:.3e}"
        else:
            extra = (f"  nosat/4V³ {r['razon_nosat']:.2e}  sat/cota {r['razon_sat']:.2e}  "
                     f"altura/cota {r['razon_altura']:.3f}")
        print(f"{r['familia']:9} {r['alg']:9} cota {r['cota']:4} pendiente {r['pend']:5.2f} "
              f"(3 mayores {r['pend3']:5.2f}) cota {r['pend_cota']:5.2f}  medido/cota {r['razon']:.3e}{extra}")
    print("\n===== costo por unidad de trabajo (ns): mínimo, mediana, máximo =====")
    for alg, (a, b, c) in costo_unitario(filas).items():
        print(f"{NOMBRE[alg]:30} {a:6.1f} {b:6.1f} {c:6.1f}")
    print("\n===== fiabilidad: 15 corridas del mismo trabajo, versiones sin contadores =====")
    print(tabla_fiabilidad(fia))


if __name__ == "__main__":
    print("Entorno:", entorno())
    print("Midiendo (cada instancia pasa por oráculos, certificados y cotas)...")
    t0 = time.time()
    filas = medir_todo()
    guardar_csv(filas, AQUI / "ejercicio_08_resultados.csv")
    print(f"Mediciones listas en {time.time() - t0:.0f} s.  Fiabilidad...")
    guardar_csv(fiabilidad(), AQUI / "ejercicio_08_fiabilidad.csv")
    print("-" * 78)
    informe(leer_csv(), leer_fiabilidad())
