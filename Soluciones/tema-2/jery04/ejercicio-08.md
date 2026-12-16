# Ejercicio 8: Dinic contra push-relabel FIFO, implementación y medición

> **Enunciado:** Corre Dinic y push-relabel FIFO con relabel global y gap sobre tres familias: las escaleras bipartitas, el embudo y redes en capas al azar. Cuenta fases y aristas examinadas en Dinic, y empujes y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para cada familia y algoritmo, di cuál de las cotas $O(E\sqrt V)$, $O(V^2E)$ y $O(V^3)$ se aplica y qué tan cerca queda lo medido. Informa los tiempos y explica por qué los conteos son más fiables.


## 1. Enunciado preciso del problema

**Qué es la entrada.** Una red $(V, E)$ con capacidades enteras, fuente $s$ y sumidero $t$.

**Qué es la salida.** El flujo máximo y, sobre todo, los contadores de trabajo de cada algoritmo.

**Precisiones:**

- **Aristas examinadas (Dinic):** cada vez que la BFS o la búsqueda del flujo bloqueante mira una arista residual.
- **Subidas de altura (push-relabel):** los reetiquetados más los vértices que suben por el relabel global o por un gap.
- **Relabel global:** al empezar y cada $V$ reetiquetados.
- **Familias:** escaleras con $k = 4, 8, 16, 32, 64$; embudo con $n = 50$ a $800$; capas de $k \times k$ con $k = 5, 10, 15, 20, 30$, arcos entre capas consecutivas con probabilidad $1/2$ y capacidades de 1 a 100.
- **Tiempos:** el mejor de tres, en milisegundos, CPython 3.12.

## 2. Observación clave

No todas las cotas valen para todas las familias. $O(E\sqrt V)$ exige red unitaria, y solo las escaleras lo son. $O(V^2E)$ (Dinic) y $O(V^3)$ (FIFO) valen siempre. Las heurísticas no estropean la cota de FIFO: el relabel global cada $V$ reetiquetados suma $O(VE)$ y el gap, tal como está escrito, $O(V^3)$ (capítulo 14, §11).

## 3. Implementación

Antes de medir comparo los dos algoritmos con el corte mínimo por fuerza bruta en 2000 redes pequeñas, vigilando además el invariante $h(u) \le h(v) + 1$. En Dinic dejo un `assert` sobre la distancia creciente (Lema 3).

```python
import itertools, math, random, sys, time
from collections import deque
sys.setrecursionlimit(20000)

class Red:
    """La arista k y su inversa k ^ 1 se guardan en pares (capítulo 14, §2)."""
    def __init__(self, n, aristas):
        self.n = n
        self.ady = [[] for _ in range(n)]
        self.dst, self.cap = [], []
        for u, v, c in aristas:
            for a, b, x in ((u, v, c), (v, u, 0)):
                self.ady[a].append(len(self.dst))
                self.dst.append(b)
                self.cap.append(x)

def dinic(R, s, t):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    total, fases, examinadas, anterior = 0, 0, 0, 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:                                   # BFS de la fase
            u = cola.popleft()
            for k in ady[u]:
                examinadas += 1
                if cap[k] > 0 and nivel[dst[k]] < 0:
                    nivel[dst[k]] = nivel[u] + 1
                    cola.append(dst[k])
        if nivel[t] < 0:
            return total, {"fases": fases, "aristas": examinadas}
        assert nivel[t] > anterior                    # Lema 3: la distancia sube
        anterior, fases = nivel[t], fases + 1
        actual = [0] * n

        def empujar(u, x):
            nonlocal examinadas
            if u == t:
                return x
            while actual[u] < len(ady[u]):
                k = ady[u][actual[u]]
                v = dst[k]
                examinadas += 1
                if cap[k] > 0 and nivel[v] == nivel[u] + 1:
                    y = empujar(v, min(x, cap[k]))
                    if y:
                        cap[k] -= y
                        cap[k ^ 1] += y
                        return y                      # el puntero no avanza
                actual[u] += 1
            return 0

        while (y := empujar(s, math.inf)):
            total += y

def fifo(R, s, t, vigilar=False):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    en_altura = [0] * (2 * n)                         # no cuenta a s
    en_altura[0] = n - 1
    cola, en_cola = deque(), [False] * n
    c = {"saturante": 0, "no saturante": 0, "reetiquetar": 0, "subidas heur": 0}

    def empujar(u, k, d):
        v = dst[k]
        cap[k] -= d
        cap[k ^ 1] += d
        e[u] -= d
        e[v] += d
        if v not in (s, t) and not en_cola[v]:
            en_cola[v] = True
            cola.append(v)

    def mover(v, nueva):
        if h[v] < n:
            en_altura[h[v]] -= 1
        h[v] = nueva
        if nueva < n:
            en_altura[nueva] += 1
        actual[v] = 0

    def relabel_global():
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                for k in ady[v]:
                    u = dst[k]
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v not in (s, t):
                x = nueva[v] if nueva[v] is not None else 2 * n - 1
                if x > h[v]:
                    mover(v, x)
                    c["subidas heur"] += 1

    for k in ady[s]:
        if cap[k] > 0:
            d = cap[k]
            e[s] += d
            empujar(s, k, d)
    relabel_global()
    desde_global = 0

    while cola:
        u = cola.popleft()
        en_cola[u] = False
        while e[u] > 0:                               # descarga de u
            if actual[u] == len(ady[u]):
                viejo = h[u]
                mover(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0))
                c["reetiquetar"] += 1
                desde_global += 1
                if viejo < n and en_altura[viejo] == 0:            # gap
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            mover(w, n + 1)
                            c["subidas heur"] += 1
                en_cola[u] = True
                cola.append(u)                        # vuelve al final
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                empujar(u, k, min(e[u], cap[k]))
                c["saturante" if cap[k] == 0 else "no saturante"] += 1
            else:
                actual[u] += 1
        if desde_global >= n:                         # cada V reetiquetados
            relabel_global()
            desde_global = 0
        if vigilar:                                   # invariante de alturas
            assert all(cap[k] == 0 or h[a] <= h[dst[k]] + 1
                       for a in range(n) for k in ady[a])
    return e[t], c

def aleatoria(n, m, cmax, rng):
    return [(*rng.sample(range(n), 2), rng.randint(1, cmax)) for _ in range(m)]

def corte_bruto(n, A, s, t):
    otros = [v for v in range(n) if v not in (s, t)]
    return min(sum(c for u, v, c in A if u in S and v not in S)
               for k in range(len(otros) + 1)
               for X in itertools.combinations(otros, k)
               for S in [{s, *X}])

def escaleras(k):
    xy, orden, base = [], [], 0
    for m in range(1, k + 1):
        xs = list(range(base, base + m))
        orden += xs[1:] + xs[:1]
        for i in range(m):
            if i > 0:
                xy.append((base + i, base + i - 1))
            xy.append((base + i, base + i))
        base += m
    L, n = base, 2 * base + 2
    A = [(0, 1 + x, 1) for x in orden]
    A += [(1 + x, 1 + L + y, 1) for x, y in xy]
    A += [(1 + L + y, n - 1, 1) for y in range(L)]
    return n, A

def embudo(n, rng):
    A = [(u, v, c) for u, v, c in aleatoria(n, 4 * n, 100, rng)
         if v != 0 and u != n - 1]
    A += [(0, v, 100) for v in rng.sample(range(1, n - 1), n // 4)]
    A += [(u, n - 1, rng.randint(1, 100)) for u in rng.sample(range(1, n - 1), 5)]
    return n, A

def capas(k, w, cmax, rng):
    n = k * w + 2
    A = [(0, 1 + j, rng.randint(1, cmax)) for j in range(w)]
    for c in range(k - 1):
        for i in range(w):
            for j in range(w):
                if rng.random() < 0.5:
                    A.append((1 + c * w + i, 1 + (c + 1) * w + j,
                              rng.randint(1, cmax)))
    A += [(1 + (k - 1) * w + j, n - 1, rng.randint(1, cmax)) for j in range(w)]
    return n, A

rng = random.Random(1)
for _ in range(2000):                                 # contra el corte mínimo
    n = rng.randint(2, 7)
    A = aleatoria(n, rng.randint(0, 14), rng.choice([1, 3, 10]), rng)
    opt = corte_bruto(n, A, 0, n - 1)
    assert dinic(Red(n, A), 0, n - 1)[0] == opt
    assert fifo(Red(n, A), 0, n - 1, vigilar=True)[0] == opt
print("2000 redes: ambos coinciden con el corte mínimo")

rng = random.Random(4)
familias = {
    "escaleras": [escaleras(k) for k in (4, 8, 16, 32, 64)],
    "embudo": [embudo(n, rng) for n in (50, 100, 200, 400, 800)],
    "capas": [capas(k, k, 100, rng) for k in (5, 10, 15, 20, 30)],
}
for nombre, redes in familias.items():
    print(nombre)
    for n, A in redes:
        res = []
        for f in (dinic, fifo):
            mejor = math.inf
            for _ in range(3):
                R = Red(n, A)
                t0 = time.perf_counter()
                valor, c = f(R, 0, n - 1)
                mejor = min(mejor, time.perf_counter() - t0)
            res.append((valor, c, 1000 * mejor))
        (v1, d, td), (v2, p, tp) = res
        assert v1 == v2
        E = len(A)
        print(f"V={n} E={E} f={v1} | {d} {td:.2f}ms ar/(E√V)={d['aristas']/(E*n**.5):.2f} "
              f"ar/(V2E)={d['aristas']/(n*n*E):.1e} | {p} {tp:.2f}ms "
              f"ns/V3={p['no saturante']/n**3:.1e} "
              f"ops/V={(p['saturante']+p['no saturante']+p['reetiquetar'])/n:.2f}")
```

## 4. Resultados

### Escaleras (red unitaria)

| $V$ | $E$ | flujo | fases | aristas examinadas | aristas$/(E\sqrt V)$ | ms Dinic |
|---|---|---|---|---|---|---|
| 22 | 36 | 10 | 4 | 493 | 2,92 | 0,06 |
| 74 | 136 | 36 | 8 | 3 485 | 2,98 | 0,32 |
| 274 | 528 | 136 | 16 | 25 453 | 2,91 | 2,26 |
| 1058 | 2080 | 528 | 32 | 192 461 | 2,84 | 17,1 |
| 4162 | 8256 | 2080 | 64 | 1 491 853 | 2,80 | 139 |

| $V$ | empujes saturantes | no saturantes | reetiquetados | subidas por heurísticas | ops$/V$ | ms FIFO |
|---|---|---|---|---|---|---|
| 22 | 60 | 0 | 20 | 20 | 3,64 | 0,06 |
| 74 | 236 | 0 | 74 | 134 | 4,19 | 0,25 |
| 274 | 946 | 0 | 274 | 520 | 4,45 | 1,08 |
| 1058 | 3 822 | 0 | 1 058 | 2 052 | 4,61 | 4,39 |
| 4162 | 15 640 | 0 | 4 162 | 8 192 | 4,76 | 18,7 |

(En "ops" sumo empujes y reetiquetados.)

**Dinic:** la cota que aplica es $O(E\sqrt V)$. El cociente se queda cerca de 2,8 mientras $V$ crece unas 190 veces, así que la cota **se alcanza**: hay $k \approx \sqrt V$ fases y cada una recorre la red. Frente a $V^2E$ el cociente cae de $3 \cdot 10^{-2}$ a $10^{-5}$.

**FIFO:** la cota demostrada es $O(V^3)$ y queda muy lejos: las operaciones crecen linealmente en $V$. Con capacidades 1 no hay ningún empuje no saturante.

### Embudo

| $V$ | $E$ | fases | aristas examinadas | aristas$/(V^2E)$ | ms Dinic |
|---|---|---|---|---|---|
| 50 | 213 | 5 | 4 577 | $8{,}6 \cdot 10^{-3}$ | 0,47 |
| 100 | 423 | 3 | 5 916 | $1{,}4 \cdot 10^{-3}$ | 0,57 |
| 200 | 845 | 3 | 11 669 | $3{,}5 \cdot 10^{-4}$ | 1,14 |
| 400 | 1688 | 5 | 36 773 | $1{,}4 \cdot 10^{-4}$ | 4,17 |
| 800 | 3400 | 3 | 47 144 | $2{,}2 \cdot 10^{-5}$ | 5,40 |

| $V$ | empujes (sat. + no sat.) | subidas (reet. + heur.) | no sat.$/V^3$ | ops$/V$ | ms FIFO |
|---|---|---|---|---|---|
| 50 | 96 + 117 | 101 + 132 | $9{,}4 \cdot 10^{-4}$ | 6,28 | 0,42 |
| 100 | 140 + 174 | 138 + 243 | $1{,}7 \cdot 10^{-4}$ | 4,52 | 0,62 |
| 200 | 287 + 389 | 298 + 384 | $4{,}9 \cdot 10^{-5}$ | 4,87 | 1,32 |
| 400 | 617 + 821 | 618 + 1032 | $1{,}3 \cdot 10^{-5}$ | 5,14 | 3,19 |
| 800 | 1467 + 2219 | 1609 + 2047 | $4{,}3 \cdot 10^{-6}$ | 6,62 | 8,22 |

Aplican $O(V^2E)$ y $O(V^3)$. Las dos quedan varios órdenes de magnitud por encima: Dinic nunca pasa de 5 fases (la cota permite $V-1$) y FIFO hace entre 4,5 y 6,6 operaciones por vértice.

### Capas al azar

| $V$ | $E$ | fases | aristas examinadas | aristas$/(V^2E)$ | ms Dinic |
|---|---|---|---|---|---|
| 27 | 56 | 3 | 767 | $1{,}9 \cdot 10^{-2}$ | 0,10 |
| 102 | 504 | 1 | 2 017 | $3{,}8 \cdot 10^{-4}$ | 0,27 |
| 227 | 1579 | 1 | 6 408 | $7{,}9 \cdot 10^{-5}$ | 0,88 |
| 402 | 3857 | 1 | 29 286 | $4{,}7 \cdot 10^{-5}$ | 3,94 |
| 902 | 13101 | 1 | 95 898 | $9{,}0 \cdot 10^{-6}$ | 13,9 |

| $V$ | empujes (sat. + no sat.) | subidas (reet. + heur.) | no sat.$/V^3$ | ops$/V$ | ms FIFO |
|---|---|---|---|---|---|
| 27 | 31 + 69 | 23 + 36 | $3{,}5 \cdot 10^{-3}$ | 4,56 | 0,10 |
| 102 | 65 + 86 | 8 + 100 | $8{,}1 \cdot 10^{-5}$ | 1,56 | 0,18 |
| 227 | 160 + 150 | 11 + 225 | $1{,}3 \cdot 10^{-5}$ | 1,41 | 0,45 |
| 402 | 633 + 754 | 402 + 1177 | $1{,}2 \cdot 10^{-5}$ | 4,45 | 3,44 |
| 902 | 1349 + 1425 | 902 + 2666 | $1{,}9 \cdot 10^{-6}$ | 4,08 | 10,0 |

Desde $k = 10$ Dinic termina en una fase. Revisé el motivo: en esas instancias el flujo es igual a la capacidad total que sale de $s$ (tamaños 10 y 15) o que entra en $t$ (20 y 30). El corte mínimo es trivial y el primer flujo bloqueante ya lo satura. Esta familia, tal como está generada, es fácil y no pone a prueba la cota de fases.

## 5. Por qué los conteos son más fiables que los segundos

- Las cotas hablan de número de operaciones en el modelo word RAM, no de tiempo.
- Con la misma semilla, los conteos salen idénticos en cualquier máquina. Los milisegundos cambian con el procesador, el intérprete y la carga.
- El tiempo mezcla constantes que no tienen que ver con el algoritmo: el costo de una llamada recursiva en Python frente a un bucle, o la memoria caché.
- Con tiempos de décimas de milisegundo, el ruido es del mismo orden que la diferencia que se quiere medir.

## Interpretación

La única cota que vi alcanzada es $O(E\sqrt V)$ en las escaleras, y es porque la familia se construyó para eso. En las escaleras FIFO con heurísticas es unas 7 veces más rápido que Dinic en el tamaño mayor; en el embudo y en capas los dos quedan en el mismo orden y ninguno gana en todos los tamaños. Que no se alcance una cota en lo medido no la hace falsa: es una garantía también para las entradas que no probé.
