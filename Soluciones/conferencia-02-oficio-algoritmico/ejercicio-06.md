# Ejercicio 6 - Contar las reconstrucciones


> Implementa el algoritmo de la sección 9, cuenta las reconstrucciones para
> $n = 10^3, 10^4, 10^5$ y compara con $2 \ln n$. Después quita la permutación
> aleatoria. Explica por qué, con puntos uniformes, la cuenta no cambia, y qué clase de
> entrada sí la cambia (el ejercicio 7 la pide).

## La implementación

Es la de la sección 9 con un parámetro más, `barajar`, para poder quitar la
permutación:

```python
import random

def dist2(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2

def par_mas_cercano_aleatorio(P, semilla=0, barajar=True):
    pts = list(P)
    if barajar:
        random.Random(semilla).shuffle(pts)
    d2, par = dist2(pts[0], pts[1]), (pts[0], pts[1])
    lado = d2 ** 0.5 / 2
    celda = lambda q: (int(q[0] // lado), int(q[1] // lado))
    rejilla = {celda(q): q for q in pts[:2]}
    reconstrucciones = 0
    for i in range(2, len(pts)):
        p = pts[i]
        antes, (cx, cy) = d2, celda(p)
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                q = rejilla.get((cx + dx, cy + dy))
                if q is not None and dist2(p, q) < d2:
                    d2, par = dist2(p, q), (p, q)
        if d2 < antes:
            lado = d2 ** 0.5 / 2
            rejilla = {celda(q): q for q in pts[:i + 1]}
            reconstrucciones += 1
        else:
            rejilla[(cx, cy)] = p
    return d2 ** 0.5, par, reconstrucciones
```

## La predicción, un poco más fina

El análisis hacia atrás da $\Pr[\text{reconstruir en el paso } i+1] \le 2/(i+1)$, con
igualdad cuando el par más cercano de los primeros $i+1$ puntos es único, que con
puntos al azar pasa con probabilidad 1. Sumando sobre los pasos del código
($i = 2, \dots, n-1$):

$$\mathbb{E}[\text{reconstrucciones}] = \sum_{i=2}^{n-1} \frac{2}{i+1}
= 2\sum_{j=3}^{n} \frac{1}{j} = 2H_n - 3,$$

donde $H_n = 1 + \frac12 + \dots + \frac1n \approx \ln n + 0{,}577$. Así que el valor
esperado es más o menos $2\ln n - 1{,}85$: el $2 \ln n$ de la conferencia es la
aproximación de primer orden, y se pasa en casi 2.

## El experimento

Para cada $n$ promedio cinco nubes uniformes, con y sin la permutación:

```python
import math

random.seed(2026)
print(f"{'n':>8} {'con permutación':>16} {'sin permutación':>16} {'2 ln n':>8} {'2H_n - 3':>9}")
for n in [1_000, 10_000, 100_000]:
    con, sin = [], []
    for rep in range(5):
        P = [(random.random(), random.random()) for _ in range(n)]
        con.append(par_mas_cercano_aleatorio(P, semilla=rep)[2])
        sin.append(par_mas_cercano_aleatorio(P, barajar=False)[2])
    H = sum(1 / k for k in range(1, n + 1))
    print(f"{n:>8} {sum(con)/5:>16.1f} {sum(sin)/5:>16.1f} {2*math.log(n):>8.1f} {2*H - 3:>9.1f}")
```

```
       n  con permutación  sin permutación   2 ln n  2H_n - 3
    1000             10.0              9.8     13.8      12.0
   10000             18.4             17.0     18.4      16.6
  100000             22.0             19.2     23.0      21.2
```

Las dos columnas medidas andan alrededor de $2H_n - 3$, con bastante ruido. No es raro:
el número de reconstrucciones cambia varias unidades de una corrida a otra, y con
cinco repeticiones el promedio todavía se mueve. Lo importante es el orden de
magnitud: unas veinte reconstrucciones para cien mil puntos, en los dos casos.

## Por qué quitar la permutación no cambia nada con puntos uniformes

El análisis hacia atrás usa una sola cosa del azar: que, fijado el conjunto de los
primeros $i+1$ puntos, cualquiera de ellos tiene la misma probabilidad de ser el
último. Esa propiedad es del **orden** en que llegan los puntos.

Si los $n$ puntos se generan independientes y con la misma distribución, la lista ya
viene en un orden uniformemente aleatorio: la probabilidad de cualquier orden concreto
de los valores es la misma, porque intercambiar dos posiciones no cambia la
distribución conjunta. Barajar una lista que ya está barajada al azar no cambia su
distribución. Así que sin la permutación el análisis sigue valiendo tal cual, y la
cuenta esperada es la misma.

Lo que cambia es **de dónde sale el azar**. Con la permutación, la garantía
$O(n)$ esperado vale para **toda** entrada, porque el azar lo pone el algoritmo. Sin la
permutación, la garantía depende de que la entrada sea aleatoria, y eso ya no es un
análisis de peor caso: es un análisis de caso promedio, que se rompe en cuanto alguien
nos da los puntos en un orden malo.

## Qué entrada sí cambia la cuenta

Una entrada cuyo orden haga que **cada punto nuevo forme un par más cercano que todos
los anteriores**. Entonces $\delta$ baja en cada inserción, cada paso reconstruye, y la
reconstrucción del paso $i$ cuesta $\Theta(i)$: en total $\Theta(n^2)$.

Un ejemplo es poner los puntos en una recta, en orden, con huecos que se van
achicando: $x_1 = 0$ y $x_{k+1} = x_k + (n - k)$. El hueco entre el punto nuevo y el
anterior es más chico que todos los huecos anteriores, así que el par más cercano
cambia siempre.

```python
import time

def huecos_decrecientes(n):
    P, x = [], 0
    for k in range(n):
        P.append((float(x), 0.0))
        x += n - k
    return P

print(f"{'n':>6} {'sin permutación':>16} {'con permutación':>16} {'tiempo sin':>11} {'tiempo con':>11}")
for n in [1_000, 2_000, 4_000]:
    P = huecos_decrecientes(n)
    t = time.perf_counter(); r_sin = par_mas_cercano_aleatorio(P, barajar=False)[2]; t_sin = time.perf_counter() - t
    t = time.perf_counter(); r_con = par_mas_cercano_aleatorio(P, semilla=1)[2]; t_con = time.perf_counter() - t
    print(f"{n:>6} {r_sin:>16} {r_con:>16} {t_sin:>10.2f}s {t_con:>10.3f}s")
```

```
     n  sin permutación  con permutación  tiempo sin  tiempo con
  1000              998                9       0.06s      0.001s
  2000             1998               15       0.23s      0.003s
  4000             3998               15       0.91s      0.007s
```

Sin permutación reconstruye en todos los pasos ($n - 2$ veces), y el tiempo se
multiplica por 4 cada vez que $n$ se duplica: cuadrático. Con la permutación, la misma
entrada vuelve a unas pocas reconstrucciones. Es la razón de ser del `shuffle`: protege
contra el orden de la entrada, y la entrada uniforme es precisamente el caso en que no
hacía falta esa protección.

Los tiempos dependen de la máquina; las reconstrucciones no.
