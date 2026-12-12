# Ejercicio 7: la mediana de dos arreglos ordenados

## Enunciado

★★★ Mediana de dos arreglos ordenados de largo $n$: el $n$-ésimo menor de los $2n$
elementos. Diseña un algoritmo $O(\log n)$, demuestra su correctitud y da la cota de
información. (C2, C3, C5)

## Respuesta corta

- **Idea:** los $n$ menores de los $2n$ elementos son un **prefijo** de $A$ más un prefijo
  de $B$. Si se toman $i$ de $A$, se toman $n - i$ de $B$, así que basta encontrar $i$.
  Hay $n + 1$ posibilidades, y una búsqueda binaria las recorre.
- **Predicado:** $P(i)$ = "$i = n$ o $B[n-1-i] \le A[i]$". Es **monótono** (falso, …,
  falso, cierto, …, cierto), y el primer $i$ donde es cierto es el corte correcto. Entonces
  la mediana es $\max(A[i-1], B[n-i-1])$.
- **Invariante:** el corte correcto está en $[lo, hi]$.
- **Costo:** a lo sumo $\lceil \log_2(n+1) \rceil + 1$ comparaciones, es decir, $O(\log n)$.
- **Cota de información:** cada una de las $2n$ posiciones puede ser la respuesta, así que un
  árbol de comparaciones necesita $2n$ hojas y profundidad al menos
  $\lceil \log_2 2n \rceil = \lceil \log_2 n \rceil + 1$. El algoritmo está a lo sumo a 1
  comparación de esa cota, y la iguala salvo cuando $n$ es potencia de 2.

## Modelo

- **Entrada:** dos arreglos $A[0..n-1]$ y $B[0..n-1]$ ordenados de forma no decreciente, con
  $n \ge 1$. Puede haber valores repetidos.
- **Salida:** el $n$-ésimo menor de los $2n$ elementos, contando repetidos: el elemento de la
  posición $n - 1$ de la lista `sorted(A + B)`.
- **Costo:** comparaciones entre elementos. El acceso a una posición de un arreglo es $O(1)$
  (RAM), y la aritmética con índices es gratis.

Para no tratar los bordes aparte usamos centinelas: $A[-1] = B[-1] = -\infty$ y
$A[n] = B[n] = +\infty$. No se guardan; solo simplifican las fórmulas.

## La idea: un corte

> **Lema 1 (corte válido).** Sea $0 \le i \le n$. Si
> $$A[i-1] \le B[n-i] \quad\text{y}\quad B[n-i-1] \le A[i],$$
> entonces los $n$ menores elementos son $A[0..i-1]$ y $B[0..n-i-1]$, y la mediana es $\max(A[i-1], B[n-i-1])$.

*Demostración.* Sea $S$ el conjunto formado por $A[0..i-1]$ y $B[0..n-i-1]$ ($n$ elementos), y
$T$ el resto ($n$ elementos). Todo elemento de $S$ es $\le \max(A[i-1], B[n-i-1])$, porque los
arreglos están ordenados. Todo elemento de $T$ es $\ge \min(A[i], B[n-i])$. Y

$$
\max(A[i-1], B[n-i-1]) \le \min(A[i], B[n-i]),
$$

porque las cuatro desigualdades necesarias valen: $A[i-1] \le A[i]$ y $B[n-i-1] \le B[n-i]$
por el orden, y las otras dos por hipótesis. Entonces todo elemento de $S$ es menor o igual
que todo elemento de $T$, y al ordenar los $2n$ elementos se pueden poner primero los de $S$.
El $n$-ésimo es el mayor de $S$. $\square$

Falta encontrar un corte válido, y para eso sirve el predicado

$$
P(i) \;=\; \bigl(i = n\bigr) \ \text{ o } \ \bigl(B[n-1-i] \le A[i]\bigr), \qquad 0 \le i \le n.
$$

> **Lema 2.** $P$ es monótono: si $P(i)$ es cierto e $i < n$, entonces $P(i+1)$ es cierto. Además, el menor $i^*$ con $P(i^*)$ cierto es un corte válido.

*Demostración.*

- **Monótono.** Si $i + 1 = n$, $P(n)$ es cierto por definición. Si no, por el orden de los
  arreglos y por $P(i)$: $B[n-2-i] \le B[n-1-i] \le A[i] \le A[i+1]$.
- **$i^*$ existe**, porque $P(n)$ es cierto.
- **Segunda condición del lema 1:** $B[n-i^*-1] \le A[i^*]$ es $P(i^*)$ si $i^* < n$, y si
  $i^* = n$ vale porque $A[n] = +\infty$.
- **Primera condición:** si $i^* = 0$, vale porque $A[-1] = -\infty$. Si $i^* > 0$, $P(i^*-1)$
  es falso por la minimalidad de $i^*$, así que $B[n-i^*] > A[i^*-1]$. $\square$

La figura muestra un ejemplo con $n = 6$:

![Dos arreglos de largo 6 con el corte i = 2: se toman los dos primeros de A y los cuatro primeros de B, que son los seis menores. La mediana es el mayor de ellos, 6.](codigo/figuras/ej07_corte.svg)

## Algoritmo

```python
def mediana(A, B):
    n = len(A)
    lo, hi = 0, n
    while lo < hi:
        m = (lo + hi) // 2                 # m < n: A[m] y B[n-1-m] existen
        if B[n - 1 - m] <= A[m]:           # P(m)
            hi = m
        else:
            lo = m + 1
    i = lo
    if i == 0:
        return B[n - 1]
    if i == n:
        return A[n - 1]
    return max(A[i - 1], B[n - i - 1])
```

La implementación completa, que cuenta comparaciones, está en
[`codigo/ej07_mediana.py`](codigo/ej07_mediana.py).

## Correctitud: el invariante

> **Invariante $I$.** Al evaluar la guarda, $0 \le lo \le i^* \le hi \le n$.

**Inicialización.** $lo = 0$ y $hi = n$, y $i^* \in [0, n]$.

**Mantenimiento.** Si $lo < hi$, entonces $m = \lfloor (lo + hi)/2 \rfloor$ cumple
$lo \le m < hi \le n$, así que $A[m]$ existe y $B[n-1-m]$ también, porque $0 \le n-1-m \le n-1$.
Como $m < n$, la comparación calcula exactamente $P(m)$.

- **Si $P(m)$ es cierto:** $i^* \le m$, porque $i^*$ es el menor con $P$ cierto. Con $hi = m$ se
  sigue cumpliendo $i^* \le hi$.
- **Si $P(m)$ es falso:** por la monotonía, $P(i)$ es falso para todo $i \le m$, así que
  $i^* \ge m + 1$. Con $lo = m + 1$ se sigue cumpliendo $lo \le i^*$.

**Conclusión.** Al salir, $lo = hi$, y por $I$, $lo = i^*$. Por el lema 2, $i^*$ es un corte
válido, y por el lema 1 la mediana es $\max(A[i^*-1], B[n-i^*-1])$. Con los centinelas, los
casos $i^* = 0$ e $i^* = n$ dan $B[n-1]$ y $A[n-1]$, que es lo que devuelve el código. $\square$

## Costo

Sea $s = hi - lo + 1$ la cantidad de cortes candidatos. Al empezar, $s = n + 1$, y el ciclo
sigue mientras $s \ge 2$.

- Si $P(m)$ es cierto, quedan $m - lo + 1 = \lfloor (s-1)/2 \rfloor + 1 = \lceil s/2 \rceil$ candidatos.
- Si es falso, quedan $hi - m = \lceil (s-1)/2 \rceil \le \lceil s/2 \rceil$.

Después de $k$ comparaciones quedan a lo sumo $\lceil (n+1)/2^k \rceil$ candidatos, así que el
ciclo termina en a lo sumo $\lceil \log_2(n+1) \rceil$ comparaciones. Después hay a lo sumo una
más, para el $\max$, que solo hace falta si $0 < i^* < n$.

> **Teorema.** El algoritmo calcula la mediana con a lo sumo $\lceil \log_2(n+1) \rceil + 1 = O(\log n)$ comparaciones, y memoria $O(1)$.

El número de comparaciones solo depende de $i^*$: el camino de la búsqueda binaria está
determinado por las respuestas, y estas dependen de si $m < i^*$. Por eso el script calcula el
**peor caso exacto** construyendo una entrada para cada uno de los $n + 1$ cortes posibles.

## Cota de información

> **Teorema.** Todo algoritmo de comparaciones que calcula el $n$-ésimo menor de dos arreglos ordenados de largo $n$ hace al menos $\lceil \log_2 2n \rceil = \lceil \log_2 n \rceil + 1$ comparaciones en el peor caso.

*Demostración.* Con valores distintos, un algoritmo de comparaciones solo puede devolver un
elemento de la entrada, así que cada hoja de su árbol de decisión dice una **posición**: "la
respuesta es $A[k]$" o "la respuesta es $B[k]$". Vamos a ver que las $2n$ posiciones son
necesarias, es decir, que cada una es la única respuesta correcta para alguna entrada.

Fijemos $A[k]$, con $0 \le k \le n-1$. Repartimos los valores $0, 1, \dots, 2n-1$ así:

- $A$ recibe $0, \dots, k-1$ (los $k$ menores), luego $n - 1$, y luego $n - 1 - k$ valores
  mayores que $n - 1$;
- $B$ recibe los $n - 1 - k$ valores restantes menores que $n - 1$ y los demás mayores.

Los dos arreglos tienen $n$ elementos y están ordenados. Los $n$ menores son $0, \dots, n-1$, y el
$n$-ésimo es $n - 1$, que está en la posición $k$ de $A$. Lo mismo se hace con $B[k]$.

Un árbol en que dos de estas $2n$ entradas llegan a la misma hoja da la misma posición para las
dos, y se equivoca en una. Así que el árbol tiene al menos $2n$ hojas. Un árbol binario de
profundidad $d$ tiene a lo sumo $2^d$ hojas, por lo tanto $2^d \ge 2n$ y
$d \ge \lceil \log_2 2n \rceil$. Con valores distintos, una comparación de tres vías nunca
contesta "igual", así que la cota vale también para ellas. $\square$

**Comparación con el algoritmo.** El algoritmo usa $\lceil \log_2(n+1) \rceil + 1$ y la cota es
$\lceil \log_2 n \rceil + 1$. Las dos coinciden salvo cuando $n$ es potencia de 2, donde
$\lceil \log_2(n+1) \rceil = \log_2 n + 1$ y el algoritmo usa una comparación más. Esa diferencia
viene de que la búsqueda binaria elige entre $n + 1$ cortes, y la cota cuenta $2n$ respuestas
con un árbol que podría estar más balanceado.

![Comparaciones en el peor caso para n de 1 a 70: el algoritmo (escalera azul) y la cota de información (escalera naranja). Coinciden salvo en las potencias de 2, donde el algoritmo usa una más.](codigo/figuras/ej07_comparaciones.svg)

## El error plantado: `hi = m - 1`

Por costumbre de la búsqueda binaria "clásica", es fácil escribir `hi = m - 1` cuando $P(m)$ es
cierto. El invariante dice por qué está mal: $P(m)$ cierto da $i^* \le m$, no $i^* \le m - 1$.
Si justo $i^* = m$, el corte correcto se pierde.

El contraejemplo más chico, encontrado probando todas las entradas con $n \le 3$, es
$A = [0, 2]$ y $B = [1, 3]$. El corte correcto es $i^* = 1$. La primera comparación es con
$m = 1$: $B[0] = 1 \le A[1] = 2$ es cierto, y `hi = 0` descarta el 1. La versión con error
termina con $i = 0$ y devuelve $B[1] = 3$ en lugar de 1. Con entradas al azar de largo hasta
30, falla en el 41,9 % de los casos.

## Casos de prueba

[`codigo/ej07_mediana.py`](codigo/ej07_mediana.py) comprueba con `assert`:

1. **Contra `sorted(A + B)[n - 1]`:** para cada $n < 70$, 160 pares de arreglos al azar, con
   valores en rangos de tamaño 1, 5, $3n$ y $10^9$. Los rangos chicos producen muchos repetidos.
2. **Invariante vigilado:** antes de cada comparación, $0 \le lo \le i^* \le hi \le n$, con $i^*$
   calculado recorriendo todos los cortes.
3. **Cota superior:** nunca más de $\lceil \log_2(n+1) \rceil + 1$ comparaciones, y el peor caso
   exacto lo cumple para todo $n \le 300$.
4. **Cota de información:** para cada $n < 60$, las $2n$ entradas de la demostración son
   válidas, tienen respuesta $n - 1$ y esa respuesta está en $2n$ posiciones distintas.
5. **Error plantado:** la versión con `hi = m - 1` falla en el contraejemplo y en el 41,9 % de
   3000 entradas al azar.

Salida del script:

```
A = [1, 4, 7, 10, 13, 16]
B = [2, 3, 5, 6, 20, 25]
  lo = 0, hi = 6, m = 3: B[2] = 5 <= A[3] = 10? True
  lo = 0, hi = 3, m = 1: B[4] = 20 <= A[1] = 4? False
  lo = 2, hi = 3, m = 2: B[3] = 6 <= A[2] = 7? True
  corte i = 2: se toman [1, 4] de A y [2, 3, 5, 6] de B; mediana = 6 = sorted(A + B)[5] = 6

       n  peor caso exacto  ceil(log2(n+1)) + 1  cota ceil(log2 2n)
       1                 1                    2                   1
       2                 3                    3                   2
       3                 3                    3                   3
       4                 4                    4                   3
       7                 4                    4                   4
       8                 5                    5                   4
     100                 8                    8                   8
    1000                11                   11                  11
 1000000                21                   21                  21

error plantado (hi = m - 1): falla en el 41.9% de 3000 entradas
contraejemplo mínimo: A = [0, 2], B = [1, 3]: correcta 1, con error 3
```

Con $n = 1$ el peor caso es 1, no 2, porque los dos cortes posibles son los extremos y no hace
falta el $\max$. Para $n = 10^6$ el peor caso se mide sobre los cortes extremos, el del medio
y 200 cortes al azar.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej07_mediana.py
python3 codigo/ej07_figuras.py
```

## Conclusión

- **Reducción:** los $n$ menores son un prefijo de $A$ más uno de $B$, así que basta encontrar
  cuántos se toman de $A$: un corte $i$ con $A[i-1] \le B[n-i]$ y $B[n-i-1] \le A[i]$.
- **Búsqueda binaria:** el predicado $P(i)$ = "$B[n-1-i] \le A[i]$" es monótono, y su primer
  $i$ cierto es el corte. El invariante $lo \le i^* \le hi$ se conserva porque cada comparación
  calcula $P(m)$.
- **Costo:** $\lceil \log_2(n+1) \rceil + 1 = O(\log n)$ comparaciones.
- **Cota de información:** las $2n$ posiciones pueden ser la respuesta, así que hacen falta
  $\lceil \log_2 2n \rceil$ comparaciones. El algoritmo está a lo sumo a una de la cota.
