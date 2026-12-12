# Ejercicio 10: par más cercano en una dimensión

## Enunciado

★★ Par más cercano en una dimensión. Demuestra $\Omega(n \log n)$ en árboles de decisión
algebraicos por reducción desde distinción de elementos. Después di qué algoritmo de la
conferencia 2 rompe la cota, en qué modelo, y adáptalo a una dimensión. (C2, C5)

## Respuesta corta

- **Cota mínima:** distinción de elementos se reduce a par más cercano en la recta
  **sin transformar la entrada**: los $n$ reales son los $n$ puntos, y hay dos iguales si y
  solo si la distancia mínima es 0. Un algoritmo de par más cercano de profundidad $T(n)$
  daría uno de distinción de profundidad $T(n) + 1$, y por el teorema de Ben-Or eso es
  $\Omega(n \log n)$.
- **Algoritmo que alcanza la cota en ese modelo:** ordenar y mirar los vecinos
  consecutivos, $O(n \log n)$.
- **El algoritmo que rompe la cota** es el incremental aleatorio con rejilla (Rabin; versión
  de Kleinberg y Tardos). Funciona en la **RAM con parte entera y tabla hash**: calcula
  $\lfloor x / \delta \rfloor$ y usa el resultado como dirección. Ninguna de las dos cosas
  existe en un árbol de decisión algebraico. El azar no es lo que rompe la cota.
- **En una dimensión** las celdas miden $\delta$ (en el plano miden $\delta/2$), cada celda
  tiene a lo sumo un punto, y para cada punto nuevo hay que mirar **3 celdas** (en el plano
  son 25). El costo esperado es $O(n)$: a lo sumo $2 H_n$ reconstrucciones esperadas, y menos
  de $2n$ reinserciones esperadas en total.

## El problema

- **Entrada:** $n \ge 2$ números reales $x_1, \dots, x_n$, no necesariamente distintos.
- **Salida:** un par $i \ne j$ que minimiza $|x_i - x_j|$, y esa distancia $\delta^*$.

## El modelo de la cota mínima

Un **árbol de decisión algebraico** es un árbol en el que cada nodo interno evalúa el signo
(negativo, cero o positivo) de un polinomio de grado acotado en $x_1, \dots, x_n$ y ramifica
en tres. Cada hoja da una respuesta. El costo es la profundidad. El modelo incluye comparar,
sumar, restar y multiplicar, así que incluye ordenar y comparar distancias.

> **Teorema (Steele y Yao, 1982; Ben-Or, 1983).** Distinción de elementos (decidir si hay dos de los $n$ reales iguales) requiere profundidad $\Omega(n \log n)$ en árboles de decisión algebraicos.

Este teorema lo citamos sin demostrar. La idea es que el conjunto de entradas con todos
los elementos distintos tiene $n!$ componentes conexas, una por cada orden de los $x_i$, y
un árbol de profundidad $h$ solo puede separar $c^{n+h}$ componentes (Milnor y Thom).

## Cota mínima por reducción

> **Teorema.** Par más cercano en una dimensión requiere profundidad $\Omega(n \log n)$ en árboles de decisión algebraicos.

*Demostración.* Supongamos que un árbol $\mathcal{A}$ de profundidad $T(n)$ resuelve par más
cercano en la recta: en cada hoja dice un par $(i, j)$. Construimos un árbol para distinción
de elementos:

1. Se le da a $\mathcal{A}$ la misma entrada $x_1, \dots, x_n$. La reducción **no hace nada**:
   en una dimensión los reales ya son los puntos. No gasta ninguna prueba.
2. En cada hoja de $\mathcal{A}$, con par $(i, j)$, se agrega una prueba del signo de
   $x_i - x_j$, que es un polinomio de grado 1. Si es cero, la respuesta es "hay dos
   iguales"; si no, "todos distintos".

Es correcto: la distancia mínima es 0 si y solo si hay dos valores iguales, y $\mathcal{A}$
devuelve un par que la realiza. El árbol nuevo tiene profundidad $T(n) + 1$. Por el teorema
de Ben-Or, $T(n) + 1 = \Omega(n \log n)$, y entonces $T(n) = \Omega(n \log n)$. $\square$

En el plano la reducción tiene que poner los reales sobre un eje, $x_i \mapsto (x_i, 0)$. En la
recta ni eso hace falta: **par más cercano en una dimensión es al menos tan difícil como
distinción de elementos**, y la reducción es la identidad.

## Un algoritmo óptimo en ese modelo

> **Lema.** Si $y_1 \le y_2 \le \dots \le y_n$ son los $x_i$ ordenados, la distancia mínima la realiza un par de vecinos $(y_k, y_{k+1})$.

*Demostración.* Si $i < j$, entonces $y_j - y_i = \sum_{k=i}^{j-1} (y_{k+1} - y_k)$. Es una suma de
términos no negativos, así que es al menos el mayor de ellos, que a su vez es al menos el menor
salto entre vecinos. $\square$

Ordenar cuesta $O(n \log n)$ comparaciones y mirar los $n - 1$ vecinos cuesta $n - 1$ restas.
Todo son pruebas de signo de polinomios de grado 1, así que es un árbol de decisión algebraico
de profundidad $O(n \log n)$. **En ese modelo, el problema cuesta $\Theta(n \log n)$.**

## El algoritmo que rompe la cota, en una dimensión

El algoritmo del plano es incremental y aleatorio: se permutan los puntos al azar, se
insertan uno por uno y se mantiene $\delta$, la distancia mínima entre los ya insertados, con
una rejilla guardada en una tabla hash. En una dimensión:

```python
def rejilla(X, rng):
    P = list(X); rng.shuffle(P)
    delta = abs(P[0] - P[1])
    if delta == 0:
        return 0
    tabla = {floor(P[0] / delta): P[0], floor(P[1] / delta): P[1]}
    for i in range(2, len(P)):
        x, c = P[i], floor(P[i] / delta)
        mejor = min([delta] + [abs(x - tabla[k]) for k in (c - 1, c, c + 1) if k in tabla])
        if mejor == 0:
            return 0
        if mejor < delta:                    # reconstruir con celdas de lado nuevo
            delta = mejor
            tabla = {floor(q / delta): q for q in P[:i + 1]}
        else:
            tabla[c] = x
    return delta
```

La implementación completa, que cuenta operaciones, está en
[`codigo/ej10_par_cercano.py`](codigo/ej10_par_cercano.py).

![Una recta dividida en celdas de lado 1,3, con cinco puntos ya insertados, uno por celda como máximo. El punto nuevo 6,6 cae en la celda 5, y solo hay que mirar las celdas 4, 5 y 6.](codigo/figuras/ej10_rejilla.svg)

### Correctitud

La celda de $x$ es $\lfloor x / \delta \rfloor$, es decir, el intervalo $[k\delta, (k+1)\delta)$ que lo
contiene.

> **Invariante.** Antes de insertar el punto $i + 1$, $\delta$ es la distancia mínima entre los $i$ primeros, y cada celda de lado $\delta$ contiene a lo sumo uno de ellos.

- **A lo sumo un punto por celda.** Dos puntos en el mismo intervalo semiabierto de largo
  $\delta$ están a distancia **menor** que $\delta$, y $\delta$ es la mínima. En el plano hacía
  falta lado $\delta/2$ para que la diagonal $\frac{\delta}{2}\sqrt2$ fuera menor que $\delta$; en
  la recta no hay diagonal, y alcanza lado $\delta$.
- **Basta mirar 3 celdas.** Si $|x - q| < \delta$, entonces $|x/\delta - q/\delta| < 1$, y dos reales
  a distancia menor que 1 tienen partes enteras que difieren en a lo sumo 1. Así que $q$ está en
  la celda $c - 1$, $c$ o $c + 1$. Si ninguna tiene un punto a distancia menor que $\delta$, la
  distancia mínima no cambia y $x$ va a la celda $c$, que está vacía por el punto anterior. Si
  alguna lo tiene, el mínimo de esas distancias es la distancia mínima nueva, y la tabla se
  reconstruye con ese lado.

Al terminar, $\delta$ es la distancia mínima de todos. Si aparece la distancia 0, el algoritmo
devuelve 0 enseguida, que también es correcto.

### Costo esperado: análisis hacia atrás

Cada inserción sin cambio de $\delta$ cuesta 3 accesos a la tabla. Una inserción que cambia
$\delta$ cuesta además reconstruir la tabla con los $i + 1$ puntos. Con hashing universal, cada
acceso a la tabla cuesta $O(1)$ esperado.

> **Lema.** Para $i \ge 3$, la probabilidad de que la inserción del punto $i$ cambie $\delta$ es a lo sumo $2/i$.

*Demostración.* Fijemos el **conjunto** $S$ de los $i$ primeros puntos. Como la permutación es
uniforme, cualquiera de los $i$ es el último con la misma probabilidad. Si el último cambia
$\delta$, entonces está estrictamente más cerca de algún punto anterior que todos los demás pares,
así que pertenece a **todo** par más cercano de $S$. Fijado un par más cercano $\{u, v\}$, eso
obliga a que el último sea $u$ o $v$: probabilidad a lo sumo $2/i$. Como vale para cada $S$,
vale sin condicionar. $\square$

Con esto, el número esperado de reconstrucciones es a lo sumo $\sum_{i=3}^{n} 2/i < 2 H_n$, y el
número esperado de puntos reinsertados es a lo sumo

$$
\sum_{i=3}^{n} \frac{2}{i} \cdot i = 2(n - 2) < 2n.
$$

> **Teorema.** El algoritmo de la rejilla calcula el par más cercano en la recta en tiempo esperado $O(n)$, en la RAM con parte entera y una tabla hash con acceso $O(1)$ esperado.

![Operaciones por punto en función de n: ordenar y mirar vecinos crece como log₂ n; la rejilla se mantiene constante, alrededor de 6.](codigo/figuras/ej10_trabajo.svg)

## Por qué no hay contradicción

La cota $\Omega(n \log n)$ y el algoritmo $O(n)$ esperado no hablan del mismo modelo.

- **La parte entera** $\lfloor x/\delta \rfloor$ no es un polinomio, ni siquiera es continua. Un árbol
  de decisión algebraico no puede calcularla.
- **El direccionamiento indirecto:** el algoritmo usa $\lfloor x/\delta \rfloor$ como índice de la
  tabla, para ir directamente a la celda. Un árbol de decisión solo ramifica según signos.
- **El azar no es la causa.** Distinción de elementos sigue requiriendo $\Omega(n \log n)$ en
  árboles de decisión algebraicos aleatorizados (Grigoriev, Karpinski, Meyer auf der Heide y
  Smolensky, 1996). El azar sirve para que las reconstrucciones sean pocas en promedio.

La misma reducción de arriba, leída en el otro sentido, da que **en la RAM con hashing,
distinción de elementos se resuelve en $O(n)$ esperado**, que es justamente lo que hace un
conjunto hash. La cota de Ben-Or es una cota del modelo, no del problema.

## Casos de prueba

[`codigo/ej10_par_cercano.py`](codigo/ej10_par_cercano.py) comprueba con `assert`:

1. **Contra la fuerza bruta:** 3000 entradas de largo 2 a 40, con enteros chicos (muchos
   empates), reales en $[0, 1]$, solo cuatro valores (muchos repetidos, distancia 0) y negativos.
   La versión con ordenamiento y la rejilla dan la misma distancia que mirar todos los pares.
2. **El invariante:** en cada inserción y cada reconstrucción se comprueba que la celda estaba
   vacía, es decir, que ninguna celda tiene dos puntos.
3. **La reducción:** distinción de elementos calculada con par más cercano (con cualquiera de
   los dos algoritmos) coincide con `len(set(X)) == len(X)`.
4. **El costo:** reconstrucciones, reinserciones y trabajo total medidos para $n$ hasta $10^5$.

```
       n  reconstrucciones   2 H_n  reinserciones / n  cota 2  trabajo total / n
      10              2.86    5.86              1.599       2              4.999
     100              7.35   10.37              1.943       2              5.883
    1000             11.88   14.97              1.980       2              5.974
   10000             16.84   19.58              1.989       2              5.988
  100000             20.56   24.18              2.042       2              6.042
```

Las reconstrucciones siempre quedan por debajo de $2H_n$. Las reinserciones por punto quedan
cerca de 2. Para $n = 10^5$ el promedio de 100 corridas pasa un poco de 2. No contradice la
cota, que es sobre el **valor esperado**: una sola reconstrucción tardía cuesta cerca de $n$
reinserciones, así que el promedio de pocas corridas varía mucho. El trabajo total por punto
(consultas, reinserciones e inserciones) se mantiene alrededor de 6 para cualquier $n$.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej10_par_cercano.py
python3 codigo/ej10_figuras.py
```

## Conclusión

- **Cota mínima:** en la recta, distinción de elementos es par más cercano con la reducción
  identidad más una prueba de signo. Por Ben-Or, $\Omega(n \log n)$ en árboles de decisión
  algebraicos, y ordenar y mirar vecinos la alcanza.
- **El algoritmo que la rompe:** el incremental aleatorio con rejilla y tabla hash. En una
  dimensión las celdas miden $\delta$, tienen a lo sumo un punto, y cada inserción mira 3 celdas.
  El análisis hacia atrás da a lo sumo $2n$ reinserciones esperadas: $O(n)$ esperado.
- **El modelo:** la RAM con parte entera y direccionamiento indirecto (hashing). Esas dos
  operaciones, y no el azar, son las que el árbol de decisión algebraico no tiene.
