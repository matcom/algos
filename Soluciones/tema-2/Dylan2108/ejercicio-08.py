from collections import deque
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter

from matplotlib.figure import Figure


def residual(red):
    n, arcos = red
    ady, destino, cap = [[] for _ in range(n)], [], []
    for u, v, c in arcos:
        ady[u].append(len(cap))
        ady[v].append(len(cap) + 1)
        destino.extend((v, u))
        cap.extend((c, 0))
    return ady, destino, cap


def dinic(red):
    n, _ = red
    t = n - 1
    ady, destino, cap = residual(red)
    flujo = fases = visitas = 0

    def bloquear(u, limite):
        nonlocal visitas
        if u == t:
            return limite
        while actual[u] < len(ady[u]):
            i = ady[u][actual[u]]
            v = destino[i]
            visitas += 1
            if cap[i] and nivel[v] == nivel[u] + 1:
                d = bloquear(v, min(limite, cap[i]))
                if d:
                    cap[i] -= d
                    cap[i ^ 1] += d
                    return d
            actual[u] += 1
        return 0

    while True:
        nivel = [-1] * n
        nivel[0] = 0
        cola = deque([0])
        while cola:
            u = cola.popleft()
            for i in ady[u]:
                visitas += 1
                v = destino[i]
                if cap[i] and nivel[v] < 0:
                    nivel[v] = nivel[u] + 1
                    cola.append(v)
        if nivel[t] < 0:
            return flujo, (fases, visitas)
        fases += 1
        actual = [0] * n
        while d := bloquear(0, float("inf")):
            flujo += d


def fifo(red):
    n, _ = red
    t = n - 1
    ady, destino, cap = residual(red)
    h, exceso, actual = [0] * n, [0] * n, [0] * n
    h[0] = n
    cantidad = [0] * (2 * n)
    cantidad[0], cantidad[n] = n - 1, 1
    activos = deque()
    empujes = subidas = locales = globales = visitas = huecos = 0

    def empujar(u, i, d):
        nonlocal empujes
        v = destino[i]
        if v not in (0, t) and exceso[v] == 0:
            activos.append(v)
        exceso[u] -= d
        exceso[v] += d
        cap[i] -= d
        cap[i ^ 1] += d
        empujes += 1

    def subir(u, altura):
        nonlocal subidas
        assert h[u] < altura < 2 * n
        cantidad[h[u]] -= 1
        cantidad[altura] += 1
        h[u] = altura
        actual[u] = 0
        subidas += 1

    def relabel_global():
        nonlocal globales, visitas
        globales += 1
        nueva = [None] * n
        for raiz, base in ((t, 0), (0, n)):
            nueva[raiz] = base
            cola = deque([raiz])
            while cola:
                v = cola.popleft()
                for i in ady[v]:
                    visitas += 1
                    u = destino[i]
                    if cap[i ^ 1] and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        cola.append(u)
        for u, altura in enumerate(nueva):
            if altura is None:
                altura = 2 * n - 1
            if altura > h[u]:
                subir(u, altura)

    for i in ady[0]:
        if cap[i]:
            empujar(0, i, cap[i])
    relabel_global()
    while activos:
        u = activos.popleft()
        while exceso[u]:
            if actual[u] == len(ady[u]):
                vieja = h[u]
                subir(u, 1 + min(h[destino[i]] for i in ady[u] if cap[i]))
                locales += 1
                if vieja < n and cantidad[vieja] == 0:
                    huecos += 1
                    for v in range(1, t):
                        if vieja < h[v] < n:
                            subir(v, n + 1)
                if locales % n == 0:
                    relabel_global()
                activos.append(u)
                break
            i = ady[u][actual[u]]
            if cap[i] and h[u] == h[destino[i]] + 1:
                empujar(u, i, min(exceso[u], cap[i]))
            else:
                actual[u] += 1
    assert not any(exceso[1:t]) and exceso[t] == -exceso[0]
    return exceso[t], (empujes, subidas, locales, globales, visitas, huecos)


def escalera(k):
    lado = k * (k + 1) // 2
    t = 2 * lado + 1
    fuente, pares = [], []
    base = 1
    for m in range(1, k + 1):
        xs = list(range(base, base + m))
        fuente.extend((0, x, 1) for x in xs[1:] + xs[:1])
        for x in xs:
            if x > base:
                pares.append((x, lado + x - 1, 1))
            pares.append((x, lado + x, 1))
        base += m
    return t + 1, fuente + pares + [(y, t, 1) for y in range(lado + 1, t)]


def embudo(n, r):
    arcos = [(*r.sample(range(n), 2), r.randint(1, 100)) for _ in range(4 * n)]
    arcos = [(u, v, c) for u, v, c in arcos if v != 0 and u != n - 1]
    arcos.extend((0, v, 100) for v in r.sample(range(1, n - 1), n // 4))
    arcos.extend((u, n - 1, r.randint(1, 100)) for u in r.sample(range(1, n - 1), 5))
    return n, arcos


def capas(ancho, r):
    t = 6 * ancho + 1
    arcos = [(0, v, r.randint(1, 100)) for v in range(1, ancho + 1)]
    for u in range(1, t - ancho):
        inicio = 1 + ((u - 1) // ancho + 1) * ancho
        for v in r.sample(range(inicio, inicio + ancho), 4):
            arcos.append((u, v, r.randint(1, 100)))
    arcos.extend((u, t, r.randint(1, 100)) for u in range(t - ancho, t))
    return t + 1, arcos


def corte_bruto(red):
    n, arcos = red
    return min(sum(c for u, v, c in arcos if lado >> u & 1 and not lado >> v & 1)
               for lado in range(1, 1 << (n - 1), 2))


def probar():
    r = Random(8)
    redes = [(4, [(0, 1, 5), (2, 3, 3)]), (2, []),
             (3, [(0, 1, 2), (0, 1, 3), (1, 0, 4), (1, 2, 4)])]
    for n in range(2, 9):
        for _ in range(50):
            redes.append((n, [(u, v, r.randint(1, 20)) for u in range(n)
                              for v in range(n) if u != v and r.random() < .35]))
    for red in redes:
        assert dinic(red)[0] == fifo(red)[0] == corte_bruto(red)
    print(f"{len(redes)} redes verificadas por cortes.")


def medir(metodo, red):
    tiempos = []
    for _ in range(5):
        inicio = perf_counter()
        resultado = metodo(red)
        tiempos.append(1000 * (perf_counter() - inicio))
    return (*resultado, median(tiempos))


def experimento():
    r, q = Random(4), Random(14)
    fig = Figure(figsize=(11, 3.8), layout="constrained")
    familias = [
        ("Escalera", [escalera(k) for k in (2, 4, 8, 16, 32)]),
        ("Embudo", [embudo(n, r) for n in (50, 100, 200, 300, 600)]),
        ("Capas", [capas(a, q) for a in (8, 16, 32, 64, 128)]),
    ]
    for eje, (nombre, redes) in zip(fig.subplots(1, 3), familias):
        print(nombre, "V E flujo fases visitas empujes subidas locales globales BFS gap ms_D ms_F")
        puntos = []
        for red in redes:
            n, arcos = red
            flujo, (fases, visitas), td = medir(dinic, red)
            valor, cuentas, tf = medir(fifo, red)
            assert valor == flujo
            if nombre == "Escalera":
                assert fases * (fases + 1) == 2 * flujo == n - 2
            print(n, len(arcos), flujo, fases, visitas, *cuentas, f"{td:.3f} {tf:.3f}")
            puntos.append((n, visitas, *cuentas[:2]))
        x, *series = zip(*puntos)
        for y, marca, texto in zip(series, ("o-", "s--", "^:"),
                                   ("Dinic: visitas", "FIFO: empujes", "FIFO: subidas")):
            eje.loglog(x, y, marca, label=texto)
        eje.set(title=nombre, xlabel="Vértices")
        eje.grid(alpha=.3)
    fig.axes[0].set_ylabel("Conteo")
    fig.axes[0].legend()
    fig.savefig(Path(__file__).with_name("ejercicio-08-flujo.png"), dpi=150)


if __name__ == "__main__":
    probar()
    experimento()
