# Ejercicio 2: invariante, potencial y cota de información de la búsqueda binaria

## Enunciado

★ Da el invariante y el potencial de la búsqueda binaria, y la cota de información que la
hace óptima. (C3, C5)

## Respuesta corta

| Pregunta | Respuesta |
|---|---|
| Invariante | $0 \le lo \le hi \le n$, todo elemento de $A[0:lo]$ es $< x$ y todo elemento de $A[hi:n]$ es $> x$ |
| Potencial | $\Phi = hi - lo$, la cantidad de candidatos. Es un entero $\ge 0$ y en cada vuelta pasa a ser a lo sumo $\lfloor \Phi/2 \rfloor$ |
| Costo | A lo sumo $\lceil \log_2(n+1) \rceil$ comparaciones, y ese valor se alcanza |
| Cota de información | Todo algoritmo de comparaciones necesita $\lceil \log_2(n+1) \rceil$ en el peor caso, porque los $n + 1$ huecos necesitan hojas distintas en un árbol **binario** |

La búsqueda binaria es óptima **exactamente**, no solo salvo constantes.

## Problema y modelo

**Entrada.** Un arreglo $A[0..n-1]$ ordenado de forma no decreciente y un valor $x$. En el
código los índices empiezan en 0. En el texto, cuando ayuda, escribimos $a_1, \dots, a_n$
para los elementos.

**Salida.**

- Si $x$ está en $A$: una posición $i$ con $A[i] = x$.
- Si no está: su **hueco**, el número $g$ de elementos menores que $x$. El hueco $g$ es el
  lugar entre $A[g-1]$ y $A[g]$ donde habría que insertar $x$. Hay $n + 1$ huecos, del 0
  (antes del primer elemento) al $n$ (después del último).

**Modelo.** Comparaciones de tres vías: cada pregunta compara $x$ con un elemento $A[i]$ y
recibe $<$, $=$ o $>$. El costo es el número de preguntas. Comparar dos elementos del
arreglo entre sí no aporta nada sobre $x$, porque el orden de $A$ ya se conoce.

## El algoritmo

```python
def busqueda_binaria(A, x, comparar):
    lo, hi = 0, len(A)
    while lo < hi:
        m = (lo + hi) // 2
        r = comparar(x, A[m])          # -1, 0 o 1
        if r == 0:
            return ("está", m)
        if r < 0:
            hi = m
        else:
            lo = m + 1
    return ("hueco", lo)
```

La implementación completa, con las pruebas, está en
[`codigo/ej02_busqueda_binaria.py`](codigo/ej02_busqueda_binaria.py).

**Una traza.** Buscamos $x = 20$ en $A = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]$. En gris
están los elementos que el invariante ya descartó, en azul los candidatos, y en naranja el
elemento con el que se compara:

![Traza de la búsqueda de x = 20. En cada vuelta el intervalo de candidatos, de lo a hi, se reduce a la mitad o menos; al final el intervalo está vacío y lo = 5 es el hueco entre 16 y 23.](codigo/figuras/ej02_traza.svg)

```
vuelta  lo  hi  Φ = hi-lo   m  A[m]  respuesta
     1   0  10         10   5    23  x < A[m]
     2   0   5          5   2     8  x > A[m]
     3   3   5          2   4    16  x > A[m]
   resultado: ('hueco', 5)
```

## Correctitud: el invariante

> **Invariante $I$.** Al comienzo de cada vuelta del ciclo:
>
> 1. $0 \le lo \le hi \le n$;
> 2. todo elemento de $A[0:lo]$ es menor que $x$;
> 3. todo elemento de $A[hi:n]$ es mayor que $x$.

Dicho de otro modo: si $x$ está en $A$, está en $A[lo:hi]$, y si no está, su hueco está
entre $lo$ y $hi$. Lo demostramos con los tres pasos.

**Inicialización.** Antes de la primera vuelta, $lo = 0$ y $hi = n$. Se cumple
$0 \le 0 \le n \le n$, y los tramos $A[0:0]$ y $A[n:n]$ están vacíos, así que las
afirmaciones 2 y 3 valen trivialmente.

**Mantenimiento.** Supongamos $I$ al comienzo de una vuelta con $lo < hi$. Entonces
$m = \lfloor (lo + hi)/2 \rfloor$ cumple $lo \le m < hi$, así que $A[m]$ es un candidato.

- Si $x = A[m]$, el algoritmo termina (lo tratamos en la conclusión).
- Si $x < A[m]$, el algoritmo hace $hi \leftarrow m$. Como $A$ está ordenado, todo
  elemento de $A[m:n]$ es $\ge A[m] > x$, así que se cumple la afirmación 3 con el nuevo
  $hi$. La afirmación 2 no cambia, y $lo \le m = hi'$.
- Si $x > A[m]$, el algoritmo hace $lo \leftarrow m + 1$. Todo elemento de $A[0:m+1]$ es
  $\le A[m] < x$, así que se cumple la afirmación 2 con el nuevo $lo$. La afirmación 3 no
  cambia, y $lo' = m + 1 \le hi$.

**Conclusión.** El algoritmo termina de dos maneras.

- Devuelve `("está", m)` solo cuando la comparación dijo $x = A[m]$, que es correcto.
- Sale del ciclo con $lo \ge hi$. Por la afirmación 1, $lo = hi$, así que los tramos
  $A[0:lo]$ y $A[lo:n]$ cubren todo el arreglo. Por las afirmaciones 2 y 3, todo elemento
  es $< x$ o $> x$: **$x$ no está**, y hay exactamente $lo$ elementos menores que $x$.
  El hueco de $x$ es $lo$, que es lo que se devuelve. $\square$

Esto demuestra la **correctitud parcial**: si el algoritmo termina, responde bien. Que
termina lo dice el potencial.

## Terminación y costo: el potencial

> **Potencial.** $\Phi = hi - lo$, el número de candidatos.

- **Es un entero $\ge 0$**, por la afirmación 1 del invariante.
- **Baja a la mitad o menos en cada vuelta.** Si $\Phi \ge 1$ y la vuelta no termina:
  - con $hi \leftarrow m$: $\Phi' = m - lo = \lfloor \Phi/2 \rfloor$;
  - con $lo \leftarrow m + 1$: $\Phi' = hi - m - 1 = \Phi - \lfloor \Phi/2 \rfloor - 1 = \lceil \Phi/2 \rceil - 1 \le \lfloor \Phi/2 \rfloor$.

  En los dos casos, $\Phi' \le \lfloor \Phi/2 \rfloor < \Phi$.

Un entero no negativo no puede bajar estrictamente para siempre, así que **el algoritmo
termina**, y eso completa la demostración de correctitud.

**El costo.** Para contar las vueltas conviene un segundo potencial, que baja **al menos 1**
por vuelta:

$$
\Psi = \begin{cases} \lfloor \log_2 \Phi \rfloor + 1 & \text{si } \Phi \ge 1,\\ 0 & \text{si } \Phi = 0. \end{cases}
$$

$\Psi$ es el número de bits de $\Phi$. Dividir entre 2 con redondeo hacia abajo le quita un
bit a $\Phi$, así que $\Psi' \le \Psi - 1$. El ciclo continúa solo mientras $\Phi \ge 1$,
es decir, $\Psi \ge 1$. Por tanto el número de vueltas es a lo sumo el valor inicial
$\Psi_0 = \lfloor \log_2 n \rfloor + 1$, y cada vuelta hace una comparación.

**Una identidad.** Para $n \ge 1$, $\lfloor \log_2 n \rfloor + 1 = \lceil \log_2(n+1) \rceil$.
Si $k = \lfloor \log_2 n \rfloor$, entonces $2^k \le n < 2^{k+1}$, de modo que
$2^k < n + 1 \le 2^{k+1}$ y $\lceil \log_2 (n+1) \rceil = k + 1$.

> **Teorema 1.** La búsqueda binaria hace a lo sumo $\lceil \log_2(n+1) \rceil$
> comparaciones y usa memoria $O(1)$.

La cota se alcanza: las pruebas recorren todo elemento y todo hueco para cada
$n \le 512$, y el peor caso es exactamente $\lceil \log_2(n+1) \rceil$. Además, la sección
siguiente demuestra que ningún algoritmo puede hacerlo mejor.

## La cota de información

### La trampa de las tres respuestas

El argumento de información dice que un árbol de decisión con $L$ hojas tiene altura al
menos $\log_2 L$, si es **binario**. Aquí cada comparación tiene tres respuestas, así que el
árbol es ternario. Si contamos las $2n + 1$ salidas posibles ($n$ posiciones y $n + 1$
huecos), solo obtenemos $\log_3(2n + 1) \approx 0{,}63 \log_2 n$, que es demasiado débil.

La salida es mirar solo las entradas en que **$x$ no está**. Sobre ellas ninguna
comparación responde $=$, y la parte del árbol que recorren es binaria.

### Los huecos necesitan hojas distintas

Para la cota mínima basta con arreglos de elementos distintos, $a_1 < a_2 < \dots < a_n$:
un algoritmo correcto para todos los arreglos también lo es para estos, y su peor caso es
al menos el que tiene sobre ellos.

> **Lema (de los huecos).** Si $x_1$ y $x_2$ caen en huecos distintos, un algoritmo correcto
> los lleva a hojas distintas de su árbol de decisión.

*Demostración.* Supongamos que $x_1$ está en un hueco a la izquierda del de $x_2$ y que los
dos llegan a la misma hoja.

1. Entre los dos huecos hay al menos un elemento: existe $a_i$ con $x_1 < a_i < x_2$.
2. El camino hasta la hoja no compara con ningún elemento entre los dos huecos. Si comparara
   con uno de ellos, $a_j$, entonces $x_1$ recibiría $<$ y $x_2$ recibiría $>$, y seguirían
   caminos distintos.
3. Tomemos $x = a_i$. Cada comparación del camino es con un elemento que está a la
   izquierda de los dos huecos o a la derecha de los dos. Contra uno de la izquierda,
   $x_1$, $x_2$ y $a_i$ reciben los tres $>$, y contra uno de la derecha, los tres reciben
   $<$. Así que $x = a_i$ recorre el mismo camino y llega a la misma hoja.
4. En esa hoja el algoritmo responde "no está, hueco tal", porque es la hoja de $x_1$. Pero
   $a_i$ sí está. El algoritmo se equivoca. $\square$

> **Teorema 2 (cota de información).** Todo algoritmo que busca $x$ en un arreglo ordenado
> de $n$ elementos comparando $x$ con elementos del arreglo hace, en el peor caso, al menos
> $\lceil \log_2(n+1) \rceil$ comparaciones.

*Demostración.* Tomemos un valor $x_g$ en cada uno de los $n + 1$ huecos. Por el lema,
llegan a $n + 1$ hojas distintas. Sobre ellos ninguna comparación responde $=$, así que los
caminos que recorren solo usan las ramas $<$ y $>$, y forman un árbol binario con al menos
$n + 1$ hojas. Un árbol binario de altura $h$ tiene a lo sumo $2^h$ hojas (por inducción:
cada uno de los dos subárboles de la raíz tiene altura $\le h - 1$). Entonces
$2^h \ge n + 1$, y como $h$ es entero, $h \ge \lceil \log_2(n+1) \rceil$. $\blacksquare$

Juntando los teoremas 1 y 2: **la búsqueda binaria es óptima**, con la misma cantidad exacta
de comparaciones que la cota.

Para $n = 7$ hay 8 huecos, y el árbol de la búsqueda binaria es un árbol binario completo
de altura $3 = \lceil \log_2 8 \rceil$, con un hueco en cada hoja. El script lo construye
corriendo el algoritmo con un valor en cada hueco:

![Árbol de decisión de la búsqueda binaria con n = 7, restringido a las entradas que no están en el arreglo. Cada nodo compara x con un a_i, y cada hoja es un hueco. Ocho hojas, altura 3.](codigo/figuras/ej02_arbol.svg)

### La misma cota, construida por un adversario

El teorema 2 se puede convertir en una receta que obliga a **cualquier** algoritmo a pagar.
El adversario guarda el rango de huecos todavía posibles, $[g_{lo}, g_{hi}]$, con
$n + 1$ huecos al principio. A cada pregunta "$x$ contra $a_i$" el rango se parte en dos,
los huecos a la izquierda de $a_i$ y los de la derecha, y el adversario contesta lo que
deja **la parte más grande**. Nunca contesta $=$. Después de $t$ preguntas quedan al menos
$(n+1)/2^t$ huecos posibles, y mientras quede más de uno el algoritmo no puede responder.
Hacen falta $t \ge \log_2(n+1)$ preguntas.

El script enfrenta este adversario con la búsqueda binaria y con una búsqueda ternaria (que
parte el rango en tres con dos comparaciones por vuelta), para todo $n < 600$. Los dos
algoritmos pagan al menos la cota, y la binaria paga exactamente la cota.

### Comprobación independiente: el óptimo por programación dinámica

Si un algoritmo, con $s$ candidatos contiguos, compara $x$ con el candidato número $k + 1$,
quedan $k$ candidatos a un lado y $s - 1 - k$ al otro. El mínimo peor caso cumple entonces

$$
C(0) = 0, \qquad C(s) = 1 + \min_{0 \le k < s} \max\bigl(C(k),\ C(s - 1 - k)\bigr).
$$

El script calcula $C(s)$ para $s \le 2000$ y comprueba que $C(s) = \lceil \log_2(s+1) \rceil$
en todos los casos. El mínimo se alcanza con $k = \lfloor s/2 \rfloor$, que es la búsqueda
binaria.

## Lo que detectan el invariante y el potencial

Dos errores típicos al escribir la búsqueda binaria rompen, cada uno, una de las dos piezas
de la demostración. El script los busca exhaustivamente:

```
error plantado 'lo = m': primer fallo con n = 1, A = [2], x = 3
   correcto ('hueco', 1), la variante da ('no termina', None)
error plantado 'hi = m - 1': primer fallo con n = 2, A = [2, 4], x = 2
   correcto ('está', 0), la variante da ('hueco', 0)
```

- **`lo = m` en vez de `lo = m + 1`** rompe el **potencial**. El invariante se sigue
  cumpliendo, pero con $\Phi = 1$ se tiene $m = lo$, y si $x > A[m]$ entonces $lo$ no
  cambia: $\Phi$ no baja y el ciclo no termina.
- **`hi = m - 1`** (con el intervalo semiabierto) rompe el **invariante**. Del hecho
  $x < A[m]$ solo se sabe que $A[m:n] > x$, y no que $A[m-1] > x$. El elemento $A[m-1]$ se
  descarta sin justificación, y si era $x$, se pierde.

Cada error corresponde a un paso de la demostración que deja de valer, y eso dice qué
entradas hay que probar: $\Phi = 1$ con $x$ a la derecha para el primero, y $x = A[m-1]$
para el segundo.

## Casos de prueba

[`codigo/ej02_busqueda_binaria.py`](codigo/ej02_busqueda_binaria.py) comprueba con `assert`:

1. **Correctitud exhaustiva:** para cada $n \le 300$, cada elemento y cada hueco del
   arreglo $2, 4, \dots, 2n$ (más valores fuera de rango), la respuesta es la correcta y
   usa a lo sumo $\lceil \log_2(n+1) \rceil$ comparaciones.
2. **Invariante y potencial vigilados:** una versión instrumentada comprueba en cada vuelta
   las afirmaciones 2 y 3 del invariante y que $\Phi' \le \lfloor \Phi/2 \rfloor$.
3. **Duplicados:** 3000 arreglos al azar con valores repetidos. Si $x$ está, la posición
   devuelta tiene $A[i] = x$; si no, el hueco es el correcto.
4. **Peor caso exacto:** para cada $n \le 512$, el peor caso sobre todos los elementos y
   huecos es exactamente $\lceil \log_2(n+1) \rceil$.
5. **Óptimo por programación dinámica:** $C(s) = \lceil \log_2(s+1) \rceil$ para $s \le 2000$.
6. **Adversario:** obliga a la búsqueda binaria y a la ternaria a hacer al menos
   $\lceil \log_2(n+1) \rceil$ comparaciones para todo $n < 600$, y la respuesta final de
   cada una coincide con el único hueco que queda.

Salida:

```
pruebas: todas pasan

     n  binaria, peor  ternaria, peor  ceil(log2(n+1))  adversario vs binaria
     1              1               1                1                      1
     2              2               2                2                      2
     3              2               2                2                      2
     7              3               4                3                      3
     8              4               4                4                      4
   100              7               8                7                      7
  1000             10              13               10                     10
  1023             10              13               10                     10
  1024             11              13               11                     11
```

Partir en tres parece más rápido (hay $\log_3 n$ vueltas), pero cada vuelta cuesta hasta dos
comparaciones: en total, unas $2\log_3 n \approx 1{,}26 \log_2 n$. La gráfica muestra las dos
escaleras:

![Peor caso de la búsqueda binaria y de la ternaria para n = 1..130. La binaria coincide con ⌈log₂(n+1)⌉, la cota mínima; la ternaria queda por encima.](codigo/figuras/ej02_peor_caso.svg)

Para reproducir los resultados y las figuras, con Python 3 y la biblioteca estándar:

```bash
python3 codigo/ej02_busqueda_binaria.py
python3 codigo/ej02_figuras.py
```

## Conclusión

- **Invariante:** $0 \le lo \le hi \le n$, $A[0:lo] < x$ y $A[hi:n] > x$. Con él, la salida
  es correcta tanto si $x$ está como si no.
- **Potencial:** $\Phi = hi - lo$, que baja a $\lfloor \Phi/2 \rfloor$ o menos en cada
  vuelta. Da la terminación, y su número de bits da el costo:
  $\lceil \log_2(n+1) \rceil$ comparaciones como máximo.
- **Cota de información:** los $n + 1$ huecos necesitan hojas distintas de un árbol binario,
  así que todo algoritmo de comparaciones necesita $\lceil \log_2(n+1) \rceil$. El detalle
  que hace funcionar el argumento es restringirse a las entradas que no están, para que la
  tercera respuesta ($=$) no aparezca.
- Algoritmo y cota coinciden exactamente: la búsqueda binaria es óptima.
