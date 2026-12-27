"""Ejercicio 5: garantía de Dinic en las escaleras del capítulo 13."""

from collections import deque


def fases(k):
    """Devuelve el tamaño del emparejamiento tras cada flujo bloqueante."""
    n = k * (k + 1) // 2
    s, t = 2 * n, 2 * n + 1
    residual = [{} for _ in range(t + 1)]
    base = 0
    for m in range(1, k + 1):
        for x in range(base + 1, base + m):
            residual[s][x] = 1
        residual[s][base] = 1  # x_1 va último en cada escalera.
        for x in range(base, base + m):
            y = n + x
            if x > base:
                residual[x][y - 1] = 1
            residual[x][y] = 1
            residual[y][t] = 1
        base += m

    def aumentar(u):
        if u == t:
            return True
        for v in pendientes[u]:
            if nivel[v] == nivel[u] + 1 and aumentar(v):
                del residual[u][v]
                residual[v][u] = 1
                return True
        return False

    tamanos = []
    tamano = 0
    while True:
        nivel = [-1] * len(residual)
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for v in residual[u]:
                if nivel[v] == -1:
                    nivel[v] = nivel[u] + 1
                    cola.append(v)
        if nivel[t] == -1:
            return tamanos

        # Las inversas que aparecen durante la fase bajan de nivel.
        pendientes = [iter(list(vecinos)) for vecinos in residual]
        while aumentar(s):
            tamano += 1
        tamanos.append(tamano)


if __name__ == "__main__":
    assert fases(0) == []
    for k in (1, 2, 4, 8, 16):
        optimo = k * (k + 1) // 2  # Todas las aristas diagonales.
        tamanos = fases(k)
        assert len(tamanos) == k
        for p, tamano in enumerate(tamanos, 1):
            assert p * optimo <= (p + 1) * tamano
            assert tamano == optimo - (k - p)
        assert tamanos[-1] == optimo
        print(f"k={k}: tamaños={tamanos}, óptimo={optimo}")
