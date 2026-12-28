# Ejercicio 1 - Máximo y mínimo a la vez


> **Máximo y mínimo a la vez.** Diseña un algoritmo que los encuentre con
> $\lceil 3n/2 \rceil - 2$ comparaciones, y demuestra con un adversario que no se
> puede con menos. (Pista: clasifica cada elemento según si ya ganó, ya perdió, las
> dos cosas o ninguna.)

Hacerlo por separado cuesta $(n - 1) + (n - 2) = 2n - 3$: el máximo con $n - 1$, y el
mínimo de los otros con $n - 2$. La idea para ahorrar es que una comparación entre dos
elementos que todavía no jugaron da información a los dos lados a la vez: el que gana
deja de ser candidato a mínimo, y el que pierde deja de ser candidato a máximo.

## El algoritmo

1. Agrupar los elementos de a pares y comparar cada par. Los ganadores son los
   candidatos a máximo; los perdedores, a mínimo. Si $n$ es impar, el elemento que
   sobra es candidato a las dos cosas.
2. Buscar el máximo entre los candidatos a máximo y el mínimo entre los candidatos a
   mínimo, por recorrido.

Es correcto porque el máximo nunca pierde, así que es ganador de su par (o es el que
sobra), y el mínimo nunca gana, así que es perdedor de su par (o es el que sobra).

**Cuenta, $n$ par.** $n/2$ comparaciones en el paso 1. Hay $n/2$ candidatos a máximo y
$n/2$ a mínimo, así que el paso 2 cuesta $2(n/2 - 1)$. Total:
$\frac{n}{2} + n - 2 = \frac{3n}{2} - 2$.

**Cuenta, $n$ impar.** $(n-1)/2$ comparaciones en el paso 1. Hay $(n+1)/2$ candidatos de
cada lado, así que el paso 2 cuesta $2 \cdot \frac{n-1}{2} = n - 1$. Total:
$\frac{n-1}{2} + n - 1 = \frac{3n - 3}{2}$, y como $\lceil 3n/2 \rceil = (3n+1)/2$, es
$\lceil 3n/2 \rceil - 2$.

En la práctica se escribe recorriendo de a pares: se compara el par entre sí, y
después el menor con el mínimo actual y el mayor con el máximo actual. Son 3
comparaciones por cada 2 elementos.

```python
def max_min(A):
    comps = 0
    def menor(x, y):
        nonlocal comps
        comps += 1
        return x < y
    n = len(A)
    if n % 2:                         # impar: el primero arranca como máximo y mínimo
        mx = mn = A[0]
        inicio = 1
    else:
        if menor(A[0], A[1]):
            mn, mx = A[0], A[1]
        else:
            mn, mx = A[1], A[0]
        inicio = 2
    for i in range(inicio, n - 1, 2):
        a, b = A[i], A[i + 1]
        if menor(b, a):
            a, b = b, a               # ahora a < b
        if menor(a, mn):
            mn = a
        if menor(mx, b):
            mx = b
    return mx, mn, comps
```

Corriéndolo sobre todas las permutaciones de $n \le 9$, siempre da el máximo y el
mínimo correctos y hace exactamente $\lceil 3n/2 \rceil - 2$ comparaciones:

```python
import math
from itertools import permutations

for n in range(1, 10):
    cuentas = set()
    for P in permutations(range(n)):
        mx, mn, c = max_min(list(P))
        assert mx == n - 1 and mn == 0
        cuentas.add(c)
    assert len(cuentas) == 1
    print(f"n={n}: {cuentas.pop()} comparaciones en todas las entradas, "
          f"ceil(3n/2)-2 = {math.ceil(3*n/2) - 2}")
```

```
n=1: 0 comparaciones en todas las entradas, ceil(3n/2)-2 = 0
n=2: 1 comparaciones en todas las entradas, ceil(3n/2)-2 = 1
n=3: 3 comparaciones en todas las entradas, ceil(3n/2)-2 = 3
n=4: 4 comparaciones en todas las entradas, ceil(3n/2)-2 = 4
n=5: 6 comparaciones en todas las entradas, ceil(3n/2)-2 = 6
n=6: 7 comparaciones en todas las entradas, ceil(3n/2)-2 = 7
n=7: 9 comparaciones en todas las entradas, ceil(3n/2)-2 = 9
n=8: 10 comparaciones en todas las entradas, ceil(3n/2)-2 = 10
n=9: 12 comparaciones en todas las entradas, ceil(3n/2)-2 = 12
```

## La cota mínima

Supongo $n \ge 2$ y valores distintos. En cada momento clasifico cada elemento según
las comparaciones que ya jugó:

- $N$: no ganó ni perdió (no se comparó nunca);
- $G$: ganó alguna vez y nunca perdió;
- $P$: perdió alguna vez y nunca ganó;
- $GP$: ganó y perdió.

**Qué tiene que pasar al final.** Igual que en la sección 5, si al terminar quedaran
dos elementos que nunca perdieron, el adversario podría subir cualquiera de los dos
por encima de todo sin contradecir nada, y el algoritmo no sabría cuál es el máximo.
Así que exactamente uno nunca perdió (el máximo). Por lo mismo, exactamente uno nunca
ganó (el mínimo). Como $n \ge 2$, son distintos, y los otros $n - 2$ tienen que haber
ganado y perdido: al final hay un $G$, un $P$ y $n - 2$ elementos $GP$.

**Una medida de lo que falta.** Le asigno a cada elemento las "unidades de información"
que le faltan para llegar a $GP$: 2 a un $N$, 1 a un $G$ o un $P$, 0 a un $GP$. Sea $U$
la suma. Al principio $U = 2n$. Al final, $U = 1 + 1 = 2$ (el máximo y el mínimo). El
algoritmo tiene que bajar $U$ en $2n - 2$.

**El adversario.** Contesta de manera que cada comparación baje $U$ lo menos posible.
Para mantener la consistencia usa una idea simple: a un elemento que nunca perdió se le
puede subir el valor sin contradecir ninguna respuesta anterior, y a uno que nunca ganó
se le puede bajar. Las reglas:

| compara | contesta | cambio de estados | baja $U$ en |
|---|---|---|---|
| $N$ con $N$ | cualquiera | uno pasa a $G$, el otro a $P$ | 2 |
| $N$ con $G$ | gana el $G$ (se le sube el valor) | $N \to P$ | 1 |
| $N$ con $P$ | pierde el $P$ (se le baja el valor) | $N \to G$ | 1 |
| $N$ con $GP$ | según los valores | $N \to G$ o $N \to P$ | 1 |
| $G$ con $G$ | según los valores | uno pasa a $GP$ | 1 |
| $P$ con $P$ | según los valores | uno pasa a $GP$ | 1 |
| $G$ con $P$ | gana el $G$ | nada | 0 |
| $G$ o $P$ con $GP$ | gana el $G$, pierde el $P$ | nada | 0 |
| $GP$ con $GP$ | según los valores | nada | 0 |

Las respuestas "gana el $G$" y "pierde el $P$" son consistentes por la observación de
arriba: si hace falta, se sube el valor del $G$ por encima de todos o se baja el del
$P$ por debajo de todos, y ninguna respuesta anterior cambia.

**La cuenta.** Solo una comparación entre dos $N$ baja $U$ en 2. Cada una de esas gasta
dos elementos $N$, y ningún elemento vuelve a ser $N$, así que hay a lo sumo
$\lfloor n/2 \rfloor$ de ellas. Todas las demás bajan $U$ en a lo sumo 1. Para bajar
$2n - 2$ en total hacen falta al menos

$$\left\lfloor \frac n2 \right\rfloor + \left(2n - 2 - 2\left\lfloor \frac n2
\right\rfloor\right) = 2n - 2 - \left\lfloor \frac n2 \right\rfloor
= \left\lceil \frac{3n}{2} \right\rceil - 2$$

comparaciones, usando que $2n - \lfloor n/2 \rfloor = \lceil 3n/2 \rceil$ (se ve
separando $n$ par e impar). $\square$

El algoritmo alcanza la cota, así que es óptimo. Fíjate que hace exactamente lo que el
adversario no puede impedir: empieza con todas las comparaciones $N$ contra $N$ que
puede ($\lfloor n/2 \rfloor$, el paso 1) y después solo hace comparaciones que bajan $U$
en 1 ($G$ con $G$ y $P$ con $P$).

La información no sirve aquí: hay $n(n-1)$ salidas posibles (el par máximo, mínimo), lo
que da solo $\log_2(n(n-1)) \approx 2\log_2 n$. Es el mismo fenómeno de la sección 4:
el trabajo está en verificar la respuesta, no en elegirla.
