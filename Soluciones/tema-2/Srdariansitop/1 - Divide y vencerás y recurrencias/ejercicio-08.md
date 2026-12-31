# Pregunta 8: 

Una inversión de A es un par i < j con A[i] > A[j]. Cuéntalas en O(n log n), y demuestra que el paso de combinar cuenta bien las que cruzan de una mitad a la otra.

---

## Convenciones

$A = (A[0], \dots, A[n-1])$ es una lista de elementos comparables, **que puede tener repetidos**. Una inversión es un par de **posiciones** $(i, j)$ con $i < j$ y $A[i] > A[j]$ (estricto: dos elementos iguales no forman inversión). Escribimos $\operatorname{inv}(A)$ para su número. Para dos listas $P$ y $Q$,
$$\operatorname{cruzan}(P, Q) = \#\{(p, q) : p \text{ posición de } P,\ q \text{ posición de } Q,\ P[p] > Q[q]\},$$
el número de pares de un elemento de $P$ y uno de $Q$ con el de $P$ mayor. Es lo mismo que el capítulo hace en la §2 con la multiplicación y en la §9 con la selección: partir, resolver por recursión y combinar, y la cuenta es una recurrencia.

---

## Cuéntalas en O(n log n)

**Idea.** Partimos $A$ en dos mitades, $A_L = A[0..m-1]$ y $A_R = A[m..n-1]$ con $m = \lfloor n/2 \rfloor$. Cada inversión $(i, j)$ cae en uno de tres casos según dónde están $i$ y $j$: las dos en $A_L$, las dos en $A_R$, o $i$ en $A_L$ y $j$ en $A_R$ (la que **cruza**). Las dos primeras las cuenta la recursión. Las que cruzan no dependen del orden dentro de cada mitad, así que podemos ordenar las mitades primero y contarlas al mezclar, como en mergesort, en tiempo lineal.

**Algoritmo.** `contar` devuelve la lista ordenada y su número de inversiones.

```
contar(A):
    si |A| ≤ 1: devolver (A, 0)
    m ← ⌊|A|/2⌋
    (L, a) ← contar(A[0..m-1])
    (R, b) ← contar(A[m..n-1])
    (S, c) ← mezclar(L, R)
    devolver (S, a + b + c)

mezclar(L, R):                          (L y R ordenadas)
    S ← [];  i ← 0;  j ← 0;  c ← 0
    mientras i < |L| y j < |R|:
        si L[i] ≤ R[j]:                 (empate: sale el de la izquierda)
            S.agregar(L[i]);  i ← i + 1
        si no:                          (R[j] < L[i])
            S.agregar(R[j]);  c ← c + (|L| − i);  j ← j + 1
    S ← S + L[i..] + R[j..]
    devolver (S, c)
```

El único cambio respecto a la mezcla de mergesort es la línea `c ← c + (|L| − i)`: cuando sale un elemento de la derecha, se suman los que **todavía quedan** en la izquierda.

**Ejemplo a mano.** $A = [5, 2, 8, 3, 6, 3, 7, 1]$. La fuerza bruta da 15 inversiones:
$(0,1), (0,3), (0,5), (0,7), (1,7), (2,3), (2,4), (2,5), (2,6), (2,7), (3,7), (4,5), (4,7), (5,7), (6,7)$.

El árbol de recursión (figura 2), de abajo hacia arriba:

| subarreglo | cruzan | total |
|---|---|---|
| $[5,2]$, $[8,3]$, $[6,3]$, $[7,1]$ | 1 cada uno | 1 cada uno |
| $[5,2,8,3]$: mezcla $[2,5]$ con $[3,8]$ | 1 | $1 + 1 + 1 = 3$ |
| $[6,3,7,1]$: mezcla $[3,6]$ con $[1,7]$ | 2 | $1 + 1 + 2 = 4$ |
| $A$: mezcla $L = [2,3,5,8]$ con $R = [1,3,6,7]$ | 8 | $3 + 4 + 8 = 15$ |

La mezcla de la raíz, paso a paso (figura 3):

| paso | sale | de | quedan en $L$ | suma | acumulado |
|---|---|---|---|---|---|
| 1 | 1 | $R$ | $2, 3, 5, 8$ | $+4$ | 4 |
| 2 | 2 | $L$ | | | 4 |
| 3 | 3 | $L$ ($3 \le 3$: empate) | | | 4 |
| 4 | 3 | $R$ | $5, 8$ | $+2$ | 6 |
| 5 | 5 | $L$ | | | 6 |
| 6 | 6 | $R$ | $8$ | $+1$ | 7 |
| 7 | 7 | $R$ | $8$ | $+1$ | 8 |
| 8 | 8 | $L$ | | | 8 |

Las 8 que cruzan son, en valores, $2{>}1$, $3{>}1$, $5{>}1$, $8{>}1$, $5{>}3$, $8{>}3$, $8{>}6$ y $8{>}7$; la fuerza bruta sobre las mitades sin ordenar también da 8. El par $3$ (izquierda) y $3$ (derecha) no es inversión, y la mezcla no lo cuenta porque en el empate sale primero el de la izquierda (paso 3).

**Costo.**
- `mezclar(L, R)` hace a lo sumo $|L| + |R| - 1$ comparaciones y $O(|L| + |R|)$ trabajo en total: cada vuelta del bucle saca un elemento.
- **Teorema.** `contar` cuesta $O(n \log n)$ en tiempo.

  **Demostración.** El costo es $T(n) = T(\lfloor n/2 \rfloor) + T(\lceil n/2 \rceil) + O(n)$, y lo sumamos por niveles, como en el árbol de la §6. Los subarreglos de un mismo nivel son disjuntos (son trozos consecutivos de $A$), así que la suma de sus largos es a lo sumo $n$ y el nivel entero trabaja a lo sumo $cn$. Un subarreglo de largo $\ell \ge 2$ tiene hijos de largo a lo sumo $\lceil \ell/2 \rceil$, así que en el nivel $k$ los largos son a lo sumo $\lceil n/2^k \rceil$, y desde el nivel $\lceil \log_2 n \rceil$ todos tienen largo 1. Hay a lo sumo $\lceil \log_2 n \rceil + 1$ niveles, y el total es $O(n \log n)$. Para $n$ potencia de 2 es exactamente la recurrencia de mergesort, $2T(n/2) + \Theta(n)$, el caso $r = a/b^d = 2/2 = 1$ del Teorema Maestro de la §6. $\blacksquare$
- Espacio: $O(n)$ para las listas de cada mezcla (en cada momento están vivas las de un camino de la raíz a una hoja, que suman $n + n/2 + \dots \le 2n$), más $O(\log n)$ de pila.

El número de inversiones puede llegar a $\binom n2 = n(n-1)/2$ (la lista al revés), y aun así se cuenta en $O(n \log n)$: el algoritmo **no enumera** las inversiones, suma $|L| - i$ de una vez.

---

## Demuestra que el paso de combinar cuenta bien las que cruzan

Hay dos cosas que demostrar: que contar las que cruzan **después de ordenar** las mitades da lo mismo que contarlas en $A$, y que `mezclar` las cuenta bien.

**Lema 1 (las tres clases de inversiones).** Con $m = \lfloor n/2 \rfloor$,
$$\operatorname{inv}(A) = \operatorname{inv}(A_L) + \operatorname{inv}(A_R) + \operatorname{cruzan}(A_L, A_R).$$

*Prueba.* Cada par $i < j$ cae en exactamente uno de tres casos: $j < m$ (los dos en $A_L$), $i \ge m$ (los dos en $A_R$), o $i < m \le j$ (uno en cada mitad, y entonces el de $A_L$ es el de la izquierda). Las inversiones del primer caso son las de $A_L$, las del segundo las de $A_R$, y las del tercero son los pares (elemento de $A_L$, elemento de $A_R$) con el primero mayor, es decir, $\operatorname{cruzan}(A_L, A_R)$. $\square$

**Lema 2 (ordenar las mitades no cambia las que cruzan).** Si $L$ es una reordenación de $A_L$ y $R$ una reordenación de $A_R$, entonces $\operatorname{cruzan}(L, R) = \operatorname{cruzan}(A_L, A_R)$.

*Prueba.* $\operatorname{cruzan}(P, Q)$ no mira el orden: es el número de pares (posición de $P$, posición de $Q$) con el valor de la primera mayor. Si $\sigma$ y $\tau$ son las permutaciones que llevan $A_L$ a $L$ y $A_R$ a $R$, el par $(p, q)$ cuenta para $(L, R)$ si y solo si $(\sigma(p), \tau(q))$ cuenta para $(A_L, A_R)$, porque los valores son los mismos. Es una biyección entre los dos conjuntos de pares. $\square$

Esto es lo que permite contar sobre las mitades **ya ordenadas**, que es lo que devuelve la recursión.

**Lema 3 (la mezcla cuenta exactamente las que cruzan).** Si $L$ y $R$ están ordenadas de menor a mayor, `mezclar(L, R)` devuelve $c = \operatorname{cruzan}(L, R)$.

*Prueba.*
1. **Cada elemento de $R$ sale una vez.** Cada $R[j]$ sale exactamente una vez: o dentro del bucle (rama "si no") o en la cola `R[j..]`, después de que $L$ se acabó. Agrupamos los pares que cruzan por su elemento de $R$:
$$\operatorname{cruzan}(L, R) = \sum_{j=0}^{|R|-1} g(j), \qquad g(j) = \#\{p : L[p] > R[j]\}.$$
Basta ver que, en el momento en que sale $R[j]$, la mezcla le suma exactamente $g(j)$.
2. **Invariante.** Al empezar cada vuelta del bucle, todo $L[p]$ con $p < i$ (los que ya salieron de $L$) cumple $L[p] \le R[j]$. *Inicialización:* con $i = 0$ no hay ningún $p < i$. *Mantenimiento:* si sale $L[i]$ es porque $L[i] \le R[j]$, y $j$ no cambia, así que el invariante sigue valiendo con $i + 1$. Si sale $R[j]$, $i$ no cambia y $j$ pasa a $j + 1$; como $R$ está ordenada, $R[j] \le R[j+1]$, y todo $L[p] \le R[j] \le R[j+1]$.
3. **Sale $R[j]$ dentro del bucle.** Es porque $R[j] < L[i]$, y como $L$ está ordenada, $R[j] < L[i] \le L[i+1] \le \dots$: los $|L| - i$ elementos de $L[i..]$ son **todos** mayores que $R[j]$. Por el invariante, los $i$ elementos de $L[0..i-1]$ son $\le R[j]$, así que **ninguno** es mayor. Entonces $g(j) = |L| - i$, que es justo lo que se suma.
4. **Sale $R[j]$ en la cola.** Pasa cuando el bucle terminó con $i = |L|$. Por el invariante (que sigue valiendo para el $j$ actual) y porque $R$ está ordenada, todos los elementos de $L$ son $\le R[j]$, así que $g(j) = 0$, y la cola no suma nada. (La cola de $L$, en cambio, no suma nada porque no saca elementos de $R$.)
5. **Los empates.** Si $L[i] = R[j]$, sale $L[i]$ y no se suma nada, lo cual es correcto porque iguales no forman inversión. Si la condición fuera `L[i] < R[j]`, en un empate saldría $R[j]$ y se contaría $L[i]$ (y los demás iguales a él) como mayor que $R[j]$, que es falso: con $A = [1, 1]$ el algoritmo daría 1 en lugar de 0.

Sumando los pasos 3 y 4 sobre todos los $j$, $c = \sum_j g(j) = \operatorname{cruzan}(L, R)$. $\square$

**Teorema.** Para toda lista $A$, `contar(A)` devuelve $(\text{sorted}(A), \operatorname{inv}(A))$.

**Demostración** (inducción fuerte en $n = |A|$).
1. *$n \le 1$:* la lista ya está ordenada y no tiene pares $i < j$, así que $\operatorname{inv}(A) = 0$.
2. *$n \ge 2$:* las dos mitades tienen largo $\lfloor n/2 \rfloor, \lceil n/2 \rceil < n$, así que por hipótesis de inducción $L = \text{sorted}(A_L)$ con $a = \operatorname{inv}(A_L)$, y $R = \text{sorted}(A_R)$ con $b = \operatorname{inv}(A_R)$. La mezcla de dos listas ordenadas es la lista ordenada de su unión, así que $S = \text{sorted}(A)$. Por el lema 3, $c = \operatorname{cruzan}(L, R)$, que por el lema 2 es $\operatorname{cruzan}(A_L, A_R)$. Por el lema 1, $a + b + c = \operatorname{inv}(A)$. $\blacksquare$

**Comprobación con código.** El script compara `contar` con la fuerza bruta $O(n^2)$ en las 5914 permutaciones de largo 0 a 7, en las 1093 listas de largo 0 a 6 con valores en $\{0, 1, 2\}$ (muchos empates), y en 3000 listas al azar con repetidos de largo hasta 200: coincide siempre, y la lista que devuelve es `sorted(A)`. También prueba el lema 3 solo, con 3000 pares de listas ordenadas, y los casos extremos: $n(n-1)/2$ para la lista al revés y $0$ para la ordenada, con $n = 1, 2, 10, 1000$. Medido, el tiempo dividido por $n \log_2 n$ se queda casi quieto, alrededor de $0{,}24$ µs, de $n = 2^{10}$ a $2^{17}$.

**Conclusión.** Las inversiones se cuentan en $O(n \log n)$ con mergesort: se cuentan por recursión las de cada mitad y, al mezclar, cada vez que sale un elemento de la derecha se suman los $|L| - i$ que quedan en la izquierda. El paso de combinar es correcto porque las que cruzan no dependen del orden dentro de cada mitad (lema 2), y porque, cuando sale $R[j]$, los que quedan en $L$ son exactamente los mayores que $R[j]$: los que ya salieron son $\le R[j]$ por el invariante, y los que quedan son $> R[j]$ porque $L$ está ordenada (lema 3). Romper los empates a favor de la izquierda es lo que hace que los iguales no se cuenten.

## Código

`extra 08/generate.py` implementa `contar` y `mezclar` como en el pseudocódigo, y la fuerza bruta `bruta`. Hace las comprobaciones exhaustivas y al azar de arriba, imprime el árbol y la traza de la mezcla del ejemplo y mide el tiempo para $n = 2^{10}, \dots, 2^{17}$. (Los tiempos cambian un poco de una corrida a otra.)

**`fig1_inversiones_del_ejemplo.png` (el problema).** La lista $A = [5, 2, 8, 3, 6, 3, 7, 1]$ con la mitad izquierda en azul y la derecha en naranja. Cada arco une un par $i < j$ con $A[i] > A[j]$: los 8 rojos cruzan el corte y los 7 punteados quedan dentro de una mitad, la partición del lema 1.

**`fig2_arbol_de_recursion.png` (Cuéntalas en O(n log n)).** El árbol de recursión de `contar(A)`. Cada nodo muestra su subarreglo, las inversiones que cruzan su corte y su total, que es la suma de los totales de los hijos más las que cruzan: $3 + 4 + 8 = 15$ en la raíz.

**`fig3_traza_mezcla.gif` (animación paso a paso).** La mezcla de la raíz, con $L = [2, 3, 5, 8]$ y $R = [1, 3, 6, 7]$, un elemento por fotograma. Los que ya salieron se ponen grises y van a $S$ (verde). Cuando sale un elemento de $R$ (con borde negro), los que quedan en $L$ se pintan de rojo: son los mayores que él, los que se suman. El título lleva el acumulado, que termina en 8. Ilustra el lema 3, incluido el empate del paso 3.

**`fig4_comprobacion_y_costo.png` (comprobación experimental).** A la izquierda, 400 listas al azar con repetidos: el conteo de `contar` contra la fuerza bruta, todas sobre la diagonal. A la derecha, el tiempo de `contar` dividido por $n \log_2 n$, casi constante. Respalda la demostración, pero no la sustituye.
