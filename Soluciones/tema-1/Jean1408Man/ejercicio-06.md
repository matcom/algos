# Ejercicio 6: buscar en una matriz con filas y columnas ordenadas

## Enunciado

★★ Una matriz $n \times n$ tiene filas y columnas ordenadas de forma creciente. Diseña un
algoritmo que decida si contiene un valor $x$ en $O(n)$ comparaciones, demuestra su
correctitud con un invariante, y demuestra con un adversario que no se puede en $o(n)$.
(C3, C5)

## Respuesta corta

- **Algoritmo (búsqueda en escalera):** empezar en la esquina superior derecha. Si la celda
  es mayor que $x$, descartar su columna; si es menor, descartar su fila; si es igual,
  terminar.
- **Invariante:** si $x$ está en la matriz, está en la submatriz que queda: filas $i$ a
  $n - 1$ y columnas $0$ a $j$.
- **Potencial:** $\Phi = (n - i) + (j + 1)$, el número de filas más el de columnas que
  quedan. Baja 1 en cada comparación, así que hay a lo sumo $2n - 1$ comparaciones.
- **Cota mínima:** un adversario construye la matriz $A[i][j] = 2(i + j)$ con $x = 2(n-1)$,
  donde cada una de las $n$ celdas de la antidiagonal puede valer $x$ o no sin romper el
  orden. Un algoritmo que no compara las $n$ celdas de la antidiagonal se equivoca en alguna
  matriz. Hacen falta **al menos $n$ comparaciones**, así que no se puede en $o(n)$.

## Modelo

- **Entrada:** una matriz $A$ de $n \times n$ con $A[i][j] \le A[i][j+1]$ y
  $A[i][j] \le A[i+1][j]$ (con índices desde 0), y un valor $x$.
- **Salida:** una celda con $A[i][j] = x$, o "no está".
- **Costo:** comparaciones de **tres vías** entre una celda y $x$ (menor, igual o mayor). Es
  el modelo de árboles de comparaciones: el algoritmo solo sabe de $A$ lo que le dicen las
  comparaciones. Las demás operaciones (índices, aritmética) son gratis.

Que el orden sea creciente o no decreciente da igual: todo lo que sigue vale con $\le$.

## Algoritmo

```python
def escalera(A, x):
    n = len(A)
    i, j = 0, n - 1                   # esquina superior derecha
    while i < n and j >= 0:
        v = A[i][j]
        if v == x:
            return (i, j)
        if v > x:
            j -= 1                    # descarta la columna j
        else:
            i += 1                    # descarta la fila i
    return None
```

La esquina superior derecha es especial porque es el **máximo de su fila y el mínimo de su
columna**. Comparar con ella siempre descarta algo entero: si es mayor que $x$, toda su
columna (hacia abajo) también lo es; si es menor, toda su fila (hacia la izquierda) también.
La implementación está en [`codigo/ej06_matriz.py`](codigo/ej06_matriz.py).

![Dos búsquedas en escalera en una matriz de 5 por 5. Para x = 14 el camino baja y va a la izquierda hasta encontrarlo en 6 comparaciones; para x = 20 sale por abajo después de 9.](codigo/figuras/ej06_escalera.svg)

## Correctitud: el invariante

Llamamos $R(i, j)$ a la submatriz de filas $i, \dots, n-1$ y columnas $0, \dots, j$, la
parte de abajo a la izquierda de la celda $(i, j)$. Si $i = n$ o $j = -1$, $R(i, j)$ está
vacía.

> **Invariante $I$.** Al evaluar la guarda del `while`, toda celda de $A$ que vale $x$ está en $R(i, j)$.

**Inicialización.** Con $i = 0$ y $j = n - 1$, $R(0, n-1)$ es la matriz entera.

**Mantenimiento.** Supongamos $I$ y que la guarda se cumple, así que $(i, j)$ es una celda
de la matriz. Sea $v = A[i][j]$.

- **Si $v = x$**, el algoritmo devuelve $(i, j)$, que es correcto.
- **Si $v > x$**, la columna $j$ de $R(i, j)$ tiene las celdas $(k, j)$ con $k \ge i$, y
  por las columnas ordenadas $A[k][j] \ge A[i][j] = v > x$. Ninguna vale $x$. Las celdas que
  valen $x$ están en $R(i, j)$ sin la columna $j$, que es $R(i, j-1)$.
- **Si $v < x$**, la fila $i$ de $R(i, j)$ tiene las celdas $(i, k)$ con $k \le j$, y por
  las filas ordenadas $A[i][k] \le A[i][j] = v < x$. Ninguna vale $x$. Las celdas que valen
  $x$ están en $R(i+1, j)$.

En los tres casos, $I$ se conserva con los nuevos valores de $i$ y $j$.

**Conclusión.** Si el algoritmo devuelve una celda, vale $x$. Si sale del `while`, entonces
$i = n$ o $j = -1$: $R(i, j)$ está vacía, y por $I$ ninguna celda vale $x$, así que "no está"
es correcto. $\square$

## Terminación y costo: el potencial

Sea $\Phi = (n - i) + (j + 1)$: cuántas filas más cuántas columnas tiene $R(i, j)$.

- Al empezar, $\Phi = n + n = 2n$.
- Cada comparación que no termina baja $j$ o sube $i$, así que $\Phi$ baja exactamente 1.
- La guarda exige $i < n$ y $j \ge 0$, es decir, $n - i \ge 1$ y $j + 1 \ge 1$. Mientras el
  ciclo sigue, $\Phi \ge 2$.

Después de $c$ comparaciones sin éxito, $\Phi = 2n - c$. La comparación número $c$ solo
ocurre si $\Phi \ge 2$ al empezarla, es decir, $2n - (c - 1) \ge 2$. Por tanto $c \le 2n - 1$.

> **Teorema.** La búsqueda en escalera es correcta y hace a lo sumo $2n - 1$ comparaciones de tres vías.

La cota se alcanza: si $A[i][j] = i \cdot n + j$ y $x = (n - 1)n + \tfrac12$, el camino baja
por la última columna y recorre la última fila, y hace $2n - 1$ comparaciones. Contando
comparaciones de dos vías, cada paso usa a lo sumo 2 (`==` y `>`), así que son a lo sumo
$4n - 2$. En los dos casos es $O(n)$.

## Cota mínima: el adversario de la antidiagonal

> **Teorema.** Todo algoritmo de comparaciones que decide si $x$ está en una matriz $n \times n$ con filas y columnas ordenadas hace al menos $n$ comparaciones en el peor caso.

*Demostración.* Sea $x = 2(n-1)$. Consideramos las matrices en que

$$
A[i][j] = 2(i + j) \quad \text{si } i + j \ne n - 1,
$$

y cada celda de la **antidiagonal** ($i + j = n - 1$) vale $x - 1$, $x$ o $x + 1$, elegido
celda por celda.

**Todas esas matrices están ordenadas.** Fuera de la antidiagonal, $2(i + j)$ crece con $i$
y con $j$. Una celda de la antidiagonal tiene a su izquierda y arriba celdas con
$i + j = n - 2$, que valen $2n - 4 = x - 2$, y a su derecha y abajo celdas con $i + j = n$,
que valen $2n = x + 2$. Como $x - 2 < x - 1 \le A[i][j] \le x + 1 < x + 2$, la fila y la
columna siguen ordenadas. Las celdas de la antidiagonal no comparten fila ni columna, así
que cada una se elige sin afectar a las otras.

**La estrategia del adversario.** El adversario contesta cada comparación así:

- con una celda fuera de la antidiagonal, contesta con su valor $2(i + j)$, que es menor que
  $x$ si $i + j < n - 1$ y mayor si $i + j > n - 1$;
- con una celda de la antidiagonal, contesta "menor que $x$", como si valiera $x - 1$.

Todas las respuestas son consistentes con la matriz en que la antidiagonal entera vale
$x - 1$, que no contiene $x$.

**Si el algoritmo hace menos de $n$ comparaciones,** alguna celda $(k, n-1-k)$ de la
antidiagonal nunca se comparó. Consideramos dos matrices:

- $A_0$: toda la antidiagonal vale $x - 1$. No contiene $x$.
- $A_1$: igual que $A_0$, pero con $A_1[k][n-1-k] = x$. Contiene $x$.

Las dos están ordenadas, y dan las mismas respuestas a todas las comparaciones que hizo el
algoritmo, porque la única celda distinta no se comparó. El algoritmo es determinista, así
que hace lo mismo y da la misma salida con las dos. Pero la respuesta correcta es "no está"
para $A_0$ y "está" para $A_1$, así que se equivoca en una. Por tanto un algoritmo correcto
compara las $n$ celdas de la antidiagonal: al menos $n$ comparaciones. $\blacksquare$

![La matriz del adversario para n = 6 y x = 10. Arriba de la antidiagonal los valores son menores que x, abajo son mayores, y cada celda de la antidiagonal puede valer 9, 10 u 11.](codigo/figuras/ej06_adversario.svg)

**Juntando las dos cotas:** el problema cuesta $\Theta(n)$ comparaciones, entre $n$ y
$2n - 1$. En la matriz del adversario, la escalera hace exactamente $2n - 1$: baja en
zigzag por la antidiagonal, mirando cada celda de la antidiagonal y una celda entre cada dos.

**Por qué la cota de información no basta aquí.** La salida tiene $n^2 + 1$ respuestas
posibles (una celda o "no está"), así que un árbol de decisión de tres vías necesita
profundidad $\log_3(n^2 + 1) \approx 1{,}26 \log_2 n$. Esa cota es $\Theta(\log n)$, mucho
menor que $n$. El adversario da más porque aprovecha la estructura: hay $n$ celdas
independientes entre sí, y cada comparación solo informa sobre una.

## Casos de prueba

[`codigo/ej06_matriz.py`](codigo/ej06_matriz.py) comprueba con `assert`:

1. **Contra la fuerza bruta:** para $n = 1, \dots, 12$, 150 matrices ordenadas al azar por
   tamaño, con muchos valores repetidos o pocos, y cada $x$ de la matriz, cada $x$ entre dos
   valores y uno menor que todos: la respuesta coincide con buscar en todas las celdas.
2. **Invariante vigilado:** antes de cada comparación se comprueba que todas las celdas que
   valen $x$ están en $R(i, j)$.
3. **Cota superior:** nunca más de $2n - 1$ comparaciones.
4. **Adversario:** para $n < 40$, la escalera contra el adversario compara toda la
   antidiagonal. Un algoritmo "tramposo" que se salta una celda contesta "no está", y el
   script construye las dos matrices $A_0$ y $A_1$, comprueba que están ordenadas, que
   coinciden en todas las celdas que el tramposo miró y que solo $A_1$ contiene $x$.

Salida del script:

```
buscar 14: celdas vistas [(0, 4), (0, 3), (1, 3), (2, 3), (2, 2), (3, 2)] -> (3, 2)  (6 comparaciones)
buscar 20: celdas vistas [(0, 4), (1, 4), (2, 4), (2, 3), (3, 3), (4, 3), (4, 2), (4, 1), (4, 0)] -> None  (9 comparaciones)

    n  peor caso escalera  2n - 1  adversario fuerza
    1                   1       1                  1
    2                   3       3                  3
    5                   9       9                  9
   10                  19      19                 19
   50                  99      99                 99
  100                 199     199                199
  500                 999     999                999
```

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej06_matriz.py
python3 codigo/ej06_figuras.py
```

## Conclusión

- **Algoritmo:** la búsqueda en escalera desde la esquina superior derecha, que es el máximo
  de su fila y el mínimo de su columna.
- **Invariante:** si $x$ está, está en la submatriz de abajo a la izquierda de la celda
  actual. Cada comparación descarta una fila o una columna entera sin perder ninguna
  aparición de $x$.
- **Costo:** el potencial "filas más columnas que quedan" baja 1 por comparación: a lo sumo
  $2n - 1$ comparaciones.
- **Cota mínima:** las $n$ celdas de la antidiagonal pueden valer $x$ o no
  independientemente, sin romper el orden, así que un algoritmo correcto tiene que mirarlas
  todas: al menos $n$ comparaciones. El problema es $\Theta(n)$.
