# Ejercicio 5 - Distinción de elementos con comparaciones


> **Distinción de elementos en el modelo de comparaciones.** Demuestra
> $\Omega(n \log n)$ con un árbol de decisión. ¿Por qué no basta contar salidas, si
> solo hay dos ("sí" o "no")?

El problema: dados $a_1, \dots, a_n$, decidir si son todos distintos. El modelo es el
de la conferencia: el algoritmo solo pregunta "¿$a_i < a_j$?" y su costo es el número
de preguntas.

## Por qué contar salidas no alcanza

El argumento de la sección 3 dice: si el algoritmo tiene que poder dar $L$ salidas
distintas, el árbol tiene al menos $L$ hojas y altura al menos $\log_2 L$. Aquí hay
dos salidas, así que da $\log_2 2 = 1$. Es verdad y no sirve.

El problema es que el argumento cuenta **respuestas**, y lo que hay que contar son
**hojas**. Un árbol puede tener muchas hojas con la misma respuesta. Lo que voy a
demostrar es que la respuesta "todos distintos" no puede vivir en pocas hojas: tiene
que estar repartida en al menos $n!$ hojas distintas, una por cada orden posible de la
entrada. Dicho de otro modo, para certificar que no hay repetidos, el algoritmo tiene
que haber averiguado el orden completo.

## La demostración

Tomo las $n!$ entradas que son permutaciones de $1, 2, \dots, n$. Todas tienen la
respuesta "todos distintos".

**Lema.** Dos permutaciones distintas $\pi$ y $\sigma$ terminan en hojas distintas.

*Demostración.* Supongamos que terminan en la misma hoja $h$.

1. Ordeno las posiciones según los valores de $\pi$: $p_1, \dots, p_n$, donde la
   posición $p_t$ tiene el valor $t$ en $\pi$. Si $\sigma$ también creciera a lo largo
   de esa lista, le daría a $p_t$ el valor $t$ y sería igual a $\pi$. Como no lo es,
   hay un $t$ tal que en $\sigma$ la posición $p_t$ tiene un valor mayor que la
   $p_{t+1}$. Llamo $i = p_t$, $j = p_{t+1}$ y $k = t$. En $\pi$, las posiciones $i$ y
   $j$ tienen los valores consecutivos $k$ y $k + 1$; en $\sigma$, la $i$ tiene un
   valor mayor que la $j$.
2. El camino hasta $h$ **no compara las posiciones $i$ y $j$**. Si las comparara,
   $\pi$ contestaría que $a_i < a_j$ y $\sigma$ que no, y no podrían llegar a la misma
   hoja.
3. Ahora construyo una entrada con repetidos: $x$ es igual a $\pi$, pero con el valor
   $k$ también en la posición $j$. Es decir, $x_i = x_j = k$ y el resto como en $\pi$.
4. $x$ recibe en cada pregunta del camino la misma respuesta que $\pi$:
   - una pregunta que no toca ni $i$ ni $j$ no ve ningún cambio;
   - una pregunta entre $i$ o $j$ y otra posición $r$: el valor de $r$ no es $k$ ni
     $k + 1$, así que es menor que los dos o mayor que los dos, y cambiar $k + 1$ por
     $k$ no cambia la respuesta;
   - la pregunta entre $i$ y $j$, que sí cambiaría, no está en el camino (paso 2).
5. Así que $x$ llega a la misma hoja $h$, donde el algoritmo responde "todos
   distintos", porque es la hoja de $\pi$. Pero $x$ tiene un repetido. El algoritmo se
   equivoca. $\square$

**Teorema.** Todo algoritmo de comparaciones para distinción de elementos hace al
menos $\lceil \log_2 n! \rceil$ comparaciones en el peor caso, que es $\Omega(n \log n)$.

*Demostración.* Por el lema, el árbol tiene al menos $n!$ hojas, una por permutación.
Por el lema 1 de la conferencia, su altura es al menos $\log_2 n!$, y por el lema 3
eso es al menos $n \log_2 n - 1{,}443\,n$. $\square$

Si las comparaciones tienen tres respuestas ($<$, $=$, $>$), la cuenta cambia poco: en
las permutaciones la respuesta $=$ nunca aparece, así que esas ejecuciones usan solo
dos ramas por nodo y el argumento es el mismo. Y aunque se contaran tres ramas,
$\log_3 n!$ sigue siendo $\Omega(n \log n)$.

## Lo que muestra un algoritmo concreto

Para verlo pasar tomé el algoritmo natural, ordenar por inserción y después preguntar
por cada par de vecinos, y conté a qué hojas llegan las permutaciones:

```python
from itertools import permutations
import math

def hay_repetidos(A, preguntar):
    orden = list(range(len(A)))
    for i in range(1, len(orden)):               # ordenar por inserción
        j = i
        while j > 0 and preguntar(orden[j], orden[j - 1]):
            orden[j], orden[j - 1] = orden[j - 1], orden[j]
            j -= 1
    for i in range(len(orden) - 1):               # vecinos: iguales si no es menor
        if not preguntar(orden[i], orden[i + 1]):
            return True
    return False

for n in range(2, 7):
    hojas = set()
    for P in permutations(range(n)):
        camino = []
        def preguntar(i, j):
            r = P[i] < P[j]
            camino.append((i, j, r))
            return r
        assert hay_repetidos(list(P), preguntar) is False
        hojas.add(tuple(camino))
    print(f"n={n}: {len(hojas)} hojas distintas para las {math.factorial(n)} permutaciones")
```

```
n=2: 2 hojas distintas para las 2 permutaciones
n=3: 6 hojas distintas para las 6 permutaciones
n=4: 24 hojas distintas para las 24 permutaciones
n=5: 120 hojas distintas para las 120 permutaciones
n=6: 720 hojas distintas para las 720 permutaciones
```

Todas responden "no hay repetidos", y cada una en su propia hoja, como dice el lema.

## Relación con lo que ya vimos

- Es el mismo resultado que el teorema de Ben-Or de la conferencia 2, pero en un
  modelo más débil: los árboles de decisión algebraicos pueden preguntar signos de
  polinomios, no solo comparar. En el modelo de comparaciones la demostración es
  elemental; en el algebraico hace falta la topología de Milnor y Thom.
- Fuera del modelo la cota se rompe: con una tabla hash, distinción de elementos se
  resuelve en $O(n)$ esperado, porque usa los valores como direcciones. Es lo mismo
  que hace el ordenamiento por conteo de la sección 9.
