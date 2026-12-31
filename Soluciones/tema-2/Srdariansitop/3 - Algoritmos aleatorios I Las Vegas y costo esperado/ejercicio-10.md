# Pregunta 10: 

Supón que el adversario ve los bits aleatorios de quicksort antes de elegir la entrada. ¿Qué queda de la garantía de la sección 5? Responde construyendo, a partir de una sucesión fija de monedas, la entrada que el adversario elegiría. ¿Es mejor un quicksort que baraja la entrada con random.seed(0) escrito en el código, antes de ordenarla con el primer elemento como pivote?
---

## Modelo

El quicksort aleatorio es el de la §2, con `pivote = random.choice`. Sus monedas son una sucesión fija de números aleatorios $r = (r_1, r_2, \dots)$ que el algoritmo va consumiendo: la $t$-ésima llamada a `random.choice` sobre un subarreglo de largo $m$ devuelve el elemento del índice $c_t(m) \in \{0, \dots, m-1\}$, que solo depende de las monedas y de $m$. En Python, fijar `random.Random(semilla)` fija la sucesión. Que el adversario **ve los bits** significa que conoce $r$ (es decir, las funciones $c_t$) antes de elegir la entrada $x$. Las entradas son permutaciones de $\{0, \dots, n-1\}$.

La garantía de la §5 dice que para toda entrada $x$ de $n$ elementos distintos, $\mathbb{E}_r[C(x, r)] = 2(n+1)H_n - 4n$: el orden de los cuantificadores es el de la §1, primero se fija $x$ y después se promedia sobre $r$.

---

## ¿Qué queda de la garantía de la sección 5?

**Nada del costo, todo de la correctitud.** Si el adversario ve $r$, puede elegir $x$ en función de $r$, y lo que se paga es $\mathbb{E}_r\bigl[\max_x C(x, r)\bigr]$ en lugar de $\max_x \mathbb{E}_r[C(x, r)]$. El teorema de abajo muestra que **para toda** sucesión de monedas hay una entrada que cuesta $n(n-1)/2$, el máximo posible. Por lo tanto,
$$\mathbb{E}_r\Bigl[\max_x C(x, r)\Bigr] = \frac{n(n-1)}{2},$$
el mismo peor caso que con el pivote fijo de la §2. El algoritmo sigue ordenando bien (es Las Vegas, y su correctitud no depende de las monedas), y la garantía de la §5 sigue valiendo para cualquier entrada elegida **sin** ver las monedas. Lo que desaparece es la cota de costo contra un adversario que ve el azar. Es la regla del final del capítulo: "una garantía esperada vale para toda entrada mientras el azar lo ponga el algoritmo y el adversario no lo vea".

---

## Construye, a partir de una sucesión fija de monedas, la entrada que elegiría el adversario

**Idea.** Es la construcción del ejercicio 6, pero ahora la posición del pivote no es "el medio" sino la que van a elegir las monedas. Si cada pivote es el mínimo de su subarreglo, `menores` es vacío (y no llama a `random.choice`, porque `len <= 1`), y la única llamada que consume monedas es la de `mayores`, de largo $m - 1$. Así las llamadas llegan con largos $n, n-1, \dots, 2$, **en ese orden y sin importar nada más**, y el adversario puede calcular de antemano qué índice tocará en cada una: $i_m = c_{n-m+1}(m)$.

**Construcción.** Con los índices $i_n, i_{n-1}, \dots, i_2$:
$$A_1 = [0], \qquad A_m = \text{insertar } 0 \text{ en el índice } i_m \text{ de } (A_{m-1} + 1) \quad (m = 2, \dots, n),$$
y el adversario entrega $x = A_n$. Igual que en el ejercicio 6, $A_n$ es una permutación de $\{0, \dots, n-1\}$, y como $0 \le i_m \le m - 1$, el 0 queda exactamente en el índice $i_m$ de $A_m$.

**Teorema.** Con las monedas $r$, quicksort hace exactamente $n(n-1)/2$ comparaciones sobre $A_n$, y cada pivote es el mínimo de su subarreglo.

**Demostración.** Se prueba por inducción sobre $j = 0, 1, \dots, n-2$ que la llamada número $j + 1$ a `random.choice` recibe el arreglo $A_{n-j} + j$ (los elementos de $A_{n-j}$ sumándoles $j$). Para $j = 0$ es la entrada, $A_n$. Si la llamada $j + 1$ recibe $A_m + j$ con $m = n - j \ge 2$, es la llamada número $n - m + 1$, y las monedas devuelven el índice $i_m$, donde $A_m + j$ tiene su mínimo, $j$. La partición cuesta $m - 1$. Los menores son vacíos, así que `quicksort(menores)` vuelve sin llamar a `random.choice`. Los iguales son $[j]$. Los mayores son $A_m + j$ sin su mínimo, en el mismo orden, es decir, $(A_{m-1} + 1) + j = A_{m-1} + (j+1)$. Esa es la siguiente llamada, que cierra la inducción. Cuando el largo llega a 1 no hay más llamadas. En total, $\sum_{m=2}^{n}(m - 1) = \frac{n(n-1)}{2}$. $\blacksquare$

**Ejemplo.** Con las monedas `random.Random(2026)` y $n = 10$, el adversario simula las llamadas con largos $10, 9, \dots, 2$ y obtiene los índices $1, 5, 1, 1, 4, 4, 3, 2, 1$. La construcción da
$$x = [9, 0, 2, 3, 8, 7, 1, 6, 4, 5].$$
Con esas monedas, los pivotes elegidos son $0, 1, 2, \dots, 8$, uno por partición, y el costo es $45 = \binom{10}{2}$.

**Comprobación.** Para 50 semillas distintas y $n = 0, \dots, 59$, 100, 500 y 1000, el script construye la entrada del adversario, corre el código de la §2 con esas monedas y obtiene siempre $n(n-1)/2$. La misma entrada con **otras** monedas es una entrada cualquiera. La media sobre 200 semillas nuevas es $24{,}1$, $646{,}9$ y $11\,038{,}2$ para $n = 10, 100, 1000$, frente a $2(n+1)H_n - 4n = 24{,}4$, $647{,}9$ y $10\,985{,}9$. La entrada no es mala en sí misma: es mala **para esas monedas**.

---

## ¿Es mejor un quicksort que baraja con random.seed(0) escrito en el código?

```
def quicksort_barajado(A):
    random.seed(0)
    random.shuffle(A)
    return quicksort(A, pivote = el primer elemento)
```

**No. Es un algoritmo determinista, y tiene una entrada mala conocida por cualquiera que lea el código.**

1. **Determinista.** Con la semilla fija, `random.shuffle` aplica a un arreglo de largo $n$ siempre la misma permutación $P_n$ de posiciones: el arreglo barajado es $B[j] = A[P_n[j]]$. `shuffle` solo intercambia posiciones según los números que saca, y no mira los valores. Después, quicksort con el primer elemento no usa más azar. Las "monedas" son las mismas en cada corrida, y están escritas en el código: es exactamente el caso del adversario que ve los bits.
2. **La entrada mala.** El primer elemento como pivote cuesta $n(n-1)/2$ sobre la lista ordenada (§2). El adversario calcula $P_n$ (corriendo `random.seed(0); random.shuffle(list(range(n)))`) y entrega la $A$ con $A[P_n[j]] = j$. El barajado la convierte en $[0, 1, \dots, n-1]$, y el costo es $n(n-1)/2$. Con $n = 10$, esa entrada es $[7, 2, 6, 4, 5, 3, 9, 0, 1, 8]$. El script lo comprueba para todo $n \le 300$ y para $n = 1000$ (499 500 comparaciones).
3. **Por qué parece mejor.** Sobre las entradas "naturales" se porta como el aleatorio: con $n = 1000$ hace 10 730 comparaciones con la lista ordenada, otras 10 730 con la invertida y 10 950 en promedio con permutaciones al azar, frente a $2(n+1)H_n - 4n \approx 10\,986$. Una batería de pruebas con entradas ordenadas, invertidas o al azar no lo distingue del aleatorio. Pero eso es un **caso promedio** sobre entradas que no eligió un adversario (§7). Lo único que logró el barajado fijo es mover la entrada mala de "la lista ordenada" a una permutación de aspecto desordenado.

Comparado con el quicksort de pivote fijo de la §2, tiene el mismo peor caso $n(n-1)/2$ y la misma clase de garantía (ninguna contra un adversario). Comparado con el quicksort aleatorio, es peor: pierde la garantía $2(n+1)H_n - 4n$ para toda entrada, que depende de que las monedas se tiren **después** de recibir la entrada y de que nadie pueda predecirlas. Para recuperarla, el barajado tiene que usar una semilla que el adversario no conozca, por ejemplo `random.seed()` sin argumentos (que toma entropía del sistema) o `random.SystemRandom`. Si el adversario es un programa que puede observar las salidas, además hace falta que las monedas no se puedan deducir de lo que ya mostró.

**Conclusión.** Si el adversario ve las monedas antes de elegir la entrada, de la garantía de la §5 solo queda la correctitud: para cada sucesión de monedas, el adversario simula las llamadas con largos $n, n-1, \dots, 2$, coloca en cada paso el mínimo donde caerá el pivote, y obtiene una entrada que cuesta $n(n-1)/2$ (con `random.Random(2026)` y $n = 10$, $[9, 0, 2, 3, 8, 7, 1, 6, 4, 5]$). Barajar con `random.seed(0)` escrito en el código es el mismo caso: el algoritmo es determinista, la entrada que el barajado deja ordenada cuesta $n(n-1)/2$, y no es mejor que el pivote fijo frente a un adversario, aunque se porte bien con las entradas habituales.

## Código

`extra 10/generate.py` implementa el quicksort de la §2, el cálculo de los índices que devolverán las monedas, la entrada del adversario, y el quicksort que baraja con `random.seed(0)` junto con la entrada que lo rompe. Comprueba las dos construcciones para muchos $n$ y semillas, y compara con otras monedas y otras entradas. La salida queda en `salida.txt`.

**`fig1_construccion.png` (Construye la entrada).** Con las monedas `random.Random(2026)`, las filas $A_1$ a $A_9$. En rojo, el 0 insertado en el índice que `random.choice` devolverá con ese largo (a la derecha). Quitar la casilla roja y restar 1 da la fila de arriba: es lo que hace cada partición.

**`fig2_traza.gif` (el Teorema, animación).** Quicksort con esas monedas sobre la entrada del adversario de $n = 10$, una partición por fotograma: el pivote elegido (rojo) es siempre el mínimo del subarreglo (azul), y el contador llega a 45.

**`fig3_monedas_vistas.png` (¿Qué queda de la garantía?).** Comparaciones para $n$ hasta 1000, en escala logarítmica: la entrada del adversario con las monedas que vio cae sobre $n(n-1)/2$, y la misma entrada con otras monedas cae sobre $2(n+1)H_n - 4n$. Respalda el teorema, pero no lo sustituye.

**`fig4_barajado_semilla_fija.png` (¿Es mejor barajar con random.seed(0)?).** El quicksort con barajado fijo sobre la lista ordenada y sobre permutaciones al azar sigue la fórmula de la §5, pero sobre la entrada que el barajado deja ordenada cuesta $n(n-1)/2$.
