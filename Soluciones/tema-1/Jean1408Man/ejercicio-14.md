# Ejercicio 14: el ciclo completo sobre un problema nuevo

## Enunciado

★★★ Escoge un problema que no hayamos visto, recorre el ciclo completo de la conferencia 2
sobre él y consigue que el algoritmo y la cota mínima coincidan. Es el formato de la pregunta
larga del examen final. (C2 a C5)

## El problema elegido y la respuesta corta

**El mínimo de un arreglo ordenado y rotado.** Un arreglo estrictamente creciente se "rota":
se corta en algún punto y se pone el final delante, como en `[15, 18, 22, 3, 5, 9, 11, 13]`.
Hay que encontrar la posición del mínimo, que es la posición donde se cortó.

- **Algoritmo:** búsqueda binaria que compara el elemento del medio con el **último** del
  intervalo.
- **Correctitud:** el invariante "el mínimo está en $[lo, hi]$", con el lema de que $A[i] > A[hi]$
  si y solo si $i$ está antes del mínimo.
- **Costo:** exactamente $\lceil \log_2 n \rceil$ comparaciones en el peor caso.
- **Cota mínima:** las $n$ rotaciones tienen respuestas distintas, así que un árbol de
  comparaciones necesita $n$ hojas y profundidad $\lceil \log_2 n \rceil$.
- **Coinciden exactamente,** no solo en el orden: $\lceil \log_2 n \rceil$ contra $\lceil \log_2 n \rceil$. Para
  $n \le 8$ lo confirma una búsqueda exhaustiva sobre todos los árboles de decisión.
- **Qué escondía el modelo:** la hipótesis "valores distintos". Con repetidos, un adversario
  fuerza $\lceil (n-1)/2 \rceil$ comparaciones y el problema pasa a ser $\Theta(n)$.

Las cinco preguntas, en orden.

## 1. ¿Cuál es el problema?

- **Entrada:** un arreglo $A[0..n-1]$, con $n \ge 1$, de valores **distintos**, que es una
  **rotación** de un arreglo estrictamente creciente. Es decir, existe $k \in \{0, \dots, n-1\}$ con
  $$A[k] < A[k+1] < \dots < A[n-1] < A[0] < A[1] < \dots < A[k-1].$$
  Con $k = 0$ el arreglo no está rotado. El primer tramo, $A[k..n-1]$, empieza en el mínimo; el
  segundo, $A[0..k-1]$, tiene los valores grandes.
- **Salida:** $k$, la posición del mínimo.
- **Casos raros:** $n = 1$ (la respuesta es 0 sin comparar nada) y $k = 0$ (sin rotación).
- **Modelo de costo:** comparaciones entre elementos del arreglo (árbol de decisión de
  comparaciones). La aritmética con índices es gratis. Como los valores son distintos, una
  comparación de tres vías nunca contesta "igual", así que da lo mismo usar comparaciones de dos o
  de tres vías.

El problema aparece cuando un arreglo ordenado circular, por ejemplo un buffer circular de
eventos con marca de tiempo, se guarda en un arreglo lineal y no se sabe dónde empieza.

## 2. ¿Qué algoritmo lo resuelve?

La fuerza bruta recorre el arreglo buscando el mínimo, o buscando el único $i$ con
$A[i] > A[i+1]$: $n - 1$ comparaciones. Pero el arreglo tiene casi tanta estructura como uno
ordenado, y en un arreglo ordenado se busca en tiempo logarítmico. La pregunta que hace falta es
**cómo saber, mirando un solo elemento, en qué tramo está**. La respuesta es compararlo con el
último: los del tramo de los grandes son mayores que el último, y los del tramo del mínimo no.

```python
def minimo_rotado(A):
    lo, hi = 0, len(A) - 1
    while lo < hi:
        m = (lo + hi) // 2
        if A[m] > A[hi]:
            lo = m + 1      # m está en el tramo de los grandes
        else:
            hi = m          # m está en el tramo que empieza en el mínimo
    return lo
```

La implementación completa, que cuenta comparaciones, está en
[`codigo/ej14_rotado.py`](codigo/ej14_rotado.py).

![El arreglo 15, 18, 22, 3, 5, 9, 11, 13 como barras: los tres primeros, en rojo, son mayores que el último; desde el mínimo 3, en naranja, hasta el final, en azul, son menores o iguales que el último. A la derecha, las tres comparaciones de la búsqueda.](codigo/figuras/ej14_rotado.svg)

## 3. ¿Es correcto?

> **Lema.** Si $0 \le lo \le k \le hi \le n - 1$, entonces para todo $i \in [lo, hi]$: $A[i] > A[hi]$ si y solo si $i < k$.

*Demostración.* Como $k \le hi$, la posición $hi$ está en el tramo $A[k..n-1]$, que es creciente.

- Si $k \le i \le hi$, los dos están en ese tramo, así que $A[i] \le A[hi]$.
- Si $i < k$, $A[i]$ está en el tramo de los grandes, así que $A[i] \ge A[0] > A[n-1] \ge A[hi]$. (Si
  $k = 0$ este caso no ocurre.) $\square$

> **Invariante $I$.** Al evaluar la guarda, $0 \le lo \le k \le hi \le n - 1$.

**Inicialización.** $lo = 0$, $hi = n - 1$, y $k$ es una posición del arreglo.

**Mantenimiento.** Si $lo < hi$, entonces $m = \lfloor (lo + hi)/2 \rfloor$ cumple $lo \le m < hi$. Por el
lema, la comparación $A[m] > A[hi]$ decide si $m < k$.

- Si es cierta, $k \ge m + 1$, y con $lo = m + 1$ se sigue cumpliendo $lo \le k$.
- Si es falsa, $k \le m$, y con $hi = m$ se sigue cumpliendo $k \le hi$.

**Terminación.** $\Phi = hi - lo$ baja estrictamente en cada vuelta, porque $m + 1 > lo$ y $m < hi$,
y no puede ser negativo.

**Conclusión.** Al salir, $lo = hi$, y por $I$, $lo = k$. $\square$

## 4. ¿Cuánto cuesta?

Sea $s = hi - lo + 1$ la cantidad de candidatos. Al empezar es $n$, y el ciclo sigue mientras
$s \ge 2$. Si $A[m] > A[hi]$, quedan $hi - m = \lfloor s/2 \rfloor$ candidatos; si no, quedan
$m - lo + 1 = \lceil s/2 \rceil$. En los dos casos quedan a lo sumo $\lceil s/2 \rceil$. Después de $c$
comparaciones quedan a lo sumo $\lceil n/2^c \rceil$, así que el ciclo termina en a lo sumo
$\lceil \log_2 n \rceil$ comparaciones.

**El peor caso se alcanza.** Si $k = 0$, las respuestas son siempre "no" y siempre quedan
$\lceil s/2 \rceil$ candidatos: hacen falta exactamente $\lceil \log_2 n \rceil$ pasos para llegar de $n$ a 1.
El script lo confirma probando todas las rotaciones para cada $n < 200$.

> **Teorema.** El algoritmo encuentra el mínimo con exactamente $\lceil \log_2 n \rceil$ comparaciones en el peor caso, tiempo $O(\log n)$ y memoria $O(1)$.

## 5. ¿Se puede hacer mejor?

> **Teorema (cota de información).** Todo algoritmo de comparaciones que encuentra el mínimo de un arreglo rotado de $n$ valores distintos hace al menos $\lceil \log_2 n \rceil$ comparaciones en el peor caso.

*Demostración.* Para cada $k \in \{0, \dots, n-1\}$ sea $R_k$ el arreglo $0, 1, \dots, n-1$ rotado para que
el 0 quede en la posición $k$. Es una entrada válida, y su única respuesta correcta es $k$. Si dos
de estas entradas, $R_k$ y $R_{k'}$ con $k \ne k'$, llegaran a la misma hoja del árbol de decisión, el
algoritmo daría la misma respuesta para las dos y se equivocaría en una. Así que el árbol tiene al
menos $n$ hojas. Las comparaciones entre valores distintos tienen dos resultados posibles, y un
árbol binario de profundidad $d$ tiene a lo sumo $2^d$ hojas. Entonces $2^d \ge n$ y
$d \ge \lceil \log_2 n \rceil$. $\square$

El teorema vale para **cualquier** algoritmo de comparaciones: puede comparar cualquier par de
posiciones, en cualquier orden y de forma adaptativa. No solo para los que comparan con el último.

![El árbol de decisión del algoritmo para n = 4: la raíz pregunta si A[1] > A[3], cada hijo hace una pregunta más, y las cuatro hojas son las cuatro rotaciones. La profundidad es 2.](codigo/figuras/ej14_arbol.svg)

**Las dos cotas coinciden exactamente.** El algoritmo hace $\lceil \log_2 n \rceil$ comparaciones y
ninguno puede hacer menos: el algoritmo es **óptimo**, sin constantes de diferencia. Como
comprobación independiente de la demostración, el script calcula por fuerza bruta la profundidad
mínima de **todos** los árboles de decisión que distinguen las $n$ rotaciones (en cada nodo prueba
todas las comparaciones posibles entre dos posiciones). Para $n \le 8$ da exactamente
$\lceil \log_2 n \rceil$.

La cota de información no siempre es ajustada (en el ejercicio 6 daba $\Theta(\log n)$ y el problema
era $\Theta(n)$). Aquí sí lo es porque cada comparación del algoritmo **parte a la mitad** el
conjunto de rotaciones posibles, que es lo mejor que puede hacer una pregunta de dos respuestas.

## Qué escondía el modelo: los valores repetidos

La entrada pedía valores **distintos**. Si se permiten repetidos (una rotación de un arreglo no
decreciente), la cota cambia de orden.

> **Proposición.** Con valores repetidos, todo algoritmo de comparaciones hace al menos $\lceil (n-1)/2 \rceil$ comparaciones en el peor caso.

*Demostración (adversario).* El adversario piensa en arreglos con todos los valores iguales a 1
salvo, quizás, uno igual a 0. Todos son rotaciones de $[0, 1, \dots, 1]$ o el arreglo constante.
Contesta "iguales" a toda comparación. Llamemos **miradas** a las posiciones que participaron en
alguna comparación. Si el algoritmo termina con dos posiciones no miradas, el adversario pone el
0 en una que no sea la respuesta del algoritmo. Todas las respuestas siguen siendo consistentes,
porque las posiciones miradas valen 1, y el algoritmo se equivoca. Así que un algoritmo correcto
mira al menos $n - 1$ posiciones, y como cada comparación mira a lo sumo dos, hace al menos
$\lceil (n-1)/2 \rceil$ comparaciones. $\square$

Con repetidos, la búsqueda binaria se corrige con `hi -= 1` cuando $A[m] = A[hi]$, y cuesta $O(n)$
en el peor caso. El problema pasa a ser $\Theta(n)$. **Una cota mínima viene con su modelo y sus
hipótesis**, y aquí la hipótesis "distintos" es la que vale el factor exponencial entre $\log n$ y
$n$. El lema de la pregunta 3 es justamente donde se usa: con repetidos, $A[i] = A[hi]$ no dice en
qué tramo está $i$.

## El error plantado: comparar con el primero

Es tentador comparar con $A[lo]$ en lugar de $A[hi]$: "si $A[m] \ge A[lo]$, la parte izquierda está
ordenada y el mínimo está a la derecha".

```python
if A[m] >= A[lo]:
    lo = m + 1
else:
    hi = m
```

El lema dice por qué falla. Para comparar con un extremo, ese extremo tiene que estar **en el
tramo del mínimo**, y $hi$ siempre lo está, por el invariante. $lo$ puede estar en cualquiera de los
dos tramos. Cuando el intervalo está entero en el tramo creciente, por ejemplo si $k = 0$, todos son
$\ge A[lo]$, y la versión con error salta por encima del mínimo. Con $n = 3$ falla solo en $[0, 1, 2]$,
el arreglo sin rotar, y devuelve 2. Sobre todas las rotaciones con $n < 60$ falla en 719 de 1770.
Un banco de pruebas que solo genera arreglos "rotados de verdad" ($k \ne 0$) lo encuentra menos
seguido, y para $n = 3$ no lo encuentra nunca.

## Casos de prueba

[`codigo/ej14_rotado.py`](codigo/ej14_rotado.py) comprueba con `assert`:

1. **Todas las rotaciones** de arreglos al azar de largo $n < 200$: la respuesta es $k$, y el
   invariante $lo \le k \le hi$ se vigila en cada vuelta.
2. **El peor caso exacto** es $\lceil \log_2 n \rceil$ para cada $n < 200$.
3. **El óptimo por fuerza bruta** sobre todos los árboles de decisión coincide con
   $\lceil \log_2 n \rceil$ para $n \le 8$.
4. **El error plantado** y **el adversario con repetidos.**

Salida del script:

```
A = [15, 18, 22, 3, 5, 9, 11, 13]
  lo = 0, hi = 7, m = 3: A[3] = 3 > A[7] = 13? False
  lo = 0, hi = 3, m = 1: A[1] = 18 > A[3] = 3? True
  lo = 2, hi = 3, m = 2: A[2] = 22 > A[3] = 3? True
  mínimo en k = 3 (A[k] = 3)

   n  peor caso algoritmo  cota ceil(log2 n)  óptimo por fuerza bruta
   1                    0                  0                        0
   2                    1                  1                        1
   3                    2                  2                        2
   4                    2                  2                        2
   5                    3                  3                        3
   6                    3                  3                        3
   7                    3                  3                        3
   8                    3                  3                        3
   9                    4                  4                        -
  10                    4                  4                        -

error plantado (comparar con A[lo]): falla en 719 de 1770 rotaciones (n < 60)
  n = 3: rotaciones donde falla: [0]
  n = 5: rotaciones donde falla: [0, 3]

Con repetidos, contra el adversario 'todos iguales menos uno':
    n  comparaciones  no miradas  ceil((n-1)/2)
    8             14           0              4
   16             30           0              8
   64            126           0             32
  256            510           0            128
```

La última tabla corre la búsqueda corregida con `hi -= 1` contra el adversario: mira todas las
posiciones (ninguna queda sin mirar) y hace $2(n-1)$ comparaciones, porque cada vuelta compara dos
veces ($>$ y $<$). La cota mínima es $\lceil (n-1)/2 \rceil$: las dos son lineales.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej14_rotado.py
python3 codigo/ej14_figuras.py
```

## Conclusión

| Pregunta | Respuesta |
|:---|:---|
| 1. Problema | posición del mínimo de una rotación de un arreglo creciente, con valores distintos |
| 2. Algoritmo | búsqueda binaria comparando el medio con el último del intervalo |
| 3. Correctitud | invariante $lo \le k \le hi$; lema: $A[i] > A[hi]$ si y solo si $i < k$ |
| 4. Costo | exactamente $\lceil \log_2 n \rceil$ comparaciones en el peor caso |
| 5. Cota mínima | $\lceil \log_2 n \rceil$, porque hay $n$ respuestas posibles |

El algoritmo y la cota coinciden **exactamente**. La hipótesis de valores distintos es la que lo
permite: con repetidos, el adversario fuerza $\Omega(n)$, y el problema cambia de orden.
