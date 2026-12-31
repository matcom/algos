# Pregunta 6: 

[modelar] Suma de subconjuntos (capítulo 19): dados $n$ enteros y un objetivo $T$, ¿hay un subconjunto que sume $T$? Parte los números en dos mitades, calcula las sumas de cada mitad y combínalas para resolverlo en $O(2^{n/2} \, n)$. Esta idea de encuentro a mitad de camino es de Horowitz y Sahni, "Computing Partitions with Applications to the Knapsack Problem" (*Journal of the ACM* 21(2), pp. 277–292, 1974). ★ Quita el factor $n$.

---

## Modelo

**El problema.** Se dan enteros $x_1, \dots, x_n$ (pueden repetirse, y el método no necesita que sean positivos) y un objetivo $T$. Se pregunta si existe $S \subseteq \{1, \dots, n\}$ con $\sum_{i \in S} x_i = T$. La fuerza bruta prueba los $2^n$ subconjuntos.

**Modelo de costo.** Como en el capítulo 19, sumar y comparar dos números cuesta $O(1)$. Las sumas parciales tienen a lo sumo $\log_2 n$ bits más que los datos.

**Partir en mitades.** Sea $h = \lfloor n/2 \rfloor$, $X_A = (x_1, \dots, x_h)$ y $X_B = (x_{h+1}, \dots, x_n)$. Se definen las listas de sumas

$$A = \Bigl\{ \textstyle\sum_{i \in S_A} x_i : S_A \subseteq \{1, \dots, h\} \Bigr\}, \qquad B = \Bigl\{ \textstyle\sum_{i \in S_B} x_i : S_B \subseteq \{h+1, \dots, n\} \Bigr\},$$

como listas con repeticiones, de largos $2^h$ y $2^{n-h}$, ambas a lo sumo $2^{\lceil n/2 \rceil} \le \sqrt 2 \cdot 2^{n/2}$.

**El modelo es fiel.** Todo $S \subseteq \{1, \dots, n\}$ se escribe de una única manera como $S = S_A \cup S_B$, con $S_A = S \cap \{1, \dots, h\}$ y $S_B = S \cap \{h+1, \dots, n\}$, y $\sum_S x = \sum_{S_A} x + \sum_{S_B} x$. Luego

$$\exists\, S : \textstyle\sum_S x = T \iff \exists\, a \in A,\ b \in B : a + b = T.$$

Si cada suma se guarda con la máscara de su subconjunto, el par $(a, b)$ da también el subconjunto.

## El algoritmo en $O(2^{n/2}\, n)$

```
horowitz_sahni(x1..xn, T):
    A ← sumas de los subconjuntos de x1..xh,      ordenadas de menor a mayor
    B ← sumas de los subconjuntos de x(h+1)..xn,  ordenadas de menor a mayor
    i ← 0;  j ← |B| − 1
    mientras i < |A| y j ≥ 0:
        si A[i] + B[j] = T: devolver SÍ (con las máscaras de A[i] y B[j])
        si A[i] + B[j] < T: i ← i + 1
        si no:              j ← j − 1
    devolver NO
```

**Lema A (dos punteros).** Si $A$ y $B$ están ordenados de forma no decreciente, el bucle responde SÍ si y solo si existen $i^*, j^*$ con $A[i^*] + B[j^*] = T$.

**Demostración.** Si responde SÍ, encontró un par que suma $T$. Para la otra dirección, supongamos que existe un par solución $(i^*, j^*)$. Probamos el invariante:

> antes de cada iteración, si no se ha respondido, $i \le i^*$ y $j \ge j^*$.

1. *Al empezar* vale, porque $i = 0$ y $j = |B| - 1$.
2. *Se conserva.* Supongamos $i \le i^*$, $j \ge j^*$ y $A[i] + B[j] \ne T$.
   - Si $A[i] + B[j] < T$ e $i = i^*$, entonces $T = A[i^*] + B[j^*] \le A[i] + B[j] < T$, porque $j^* \le j$ y $B$ está ordenada. Es una contradicción. Luego $i < i^*$, y tras $i \leftarrow i + 1$ sigue $i \le i^*$.
   - Si $A[i] + B[j] > T$ y $j = j^*$, entonces $T = A[i^*] + B[j^*] \ge A[i] + B[j] > T$, porque $i \le i^*$. Es una contradicción. Luego $j > j^*$, y tras $j \leftarrow j - 1$ sigue $j \ge j^*$.
3. *Termina.* Cada iteración sube $i$ o baja $j$, así que hay a lo sumo $|A| + |B|$ iteraciones. Mientras no responde, el invariante mantiene $i \le i^* < |A|$ y $j \ge j^* \ge 0$, y el bucle no puede salir por la condición. Como no puede iterar para siempre, en algún momento responde SÍ. $\square$

**Costo.** Generar las $2^h$ sumas de una mitad cuesta $O(2^h)$: se duplica la lista con cada número. Ordenarlas cuesta $O(2^h \log 2^h) = O(2^h h)$ comparaciones. Los punteros hacen a lo sumo $|A| + |B| = O(2^{n/2})$ pasos. El total es $O(2^{n/2}\, n)$, en tiempo y $O(2^{n/2})$ en espacio. $\blacksquare$

**Ejemplo.** $x = (3, 34, 4, 12, 5, 2)$, $T = 9$.

- $A$ (sumas de $3, 34, 4$) $= (0, 3, 4, 7, 34, 37, 38, 41)$.
- $B$ (sumas de $12, 5, 2$) $= (0, 2, 5, 7, 12, 14, 17, 19)$.

| paso | $A[i]$ | $B[j]$ | suma | acción |
|---|---|---|---|---|
| 1 | 0 | 19 | 19 | $> 9$: $j$ baja |
| 2 | 0 | 17 | 17 | $> 9$: $j$ baja |
| 3 | 0 | 14 | 14 | $> 9$: $j$ baja |
| 4 | 0 | 12 | 12 | $> 9$: $j$ baja |
| 5 | 0 | 7 | 7 | $< 9$: $i$ sube |
| 6 | 3 | 7 | 10 | $> 9$: $j$ baja |
| 7 | 3 | 5 | 8 | $< 9$: $i$ sube |
| 8 | 4 | 5 | 9 | encontrado |

$4 \in A$ es el subconjunto $\{4\}$ y $5 \in B$ es $\{5\}$: la respuesta es $\{4, 5\}$. Se miraron 8 de los 64 pares.

## ★ Quitar el factor $n$

**Idea.** No hace falta ordenar desde cero. Si $S_i$ es la lista ordenada de las sumas de $x_1, \dots, x_i$, las sumas de $x_1, \dots, x_{i+1}$ son $S_i$ (sin $x_{i+1}$) y $S_i + x_{i+1}$ (con $x_{i+1}$). Sumar la misma constante a todos los elementos no cambia su orden, así que $S_i + x_{i+1}$ ya está ordenada, y $S_{i+1}$ es la **mezcla** de dos listas ordenadas, como en mergesort.

```
sumas_ordenadas(x1..xh):
    S ← [0]
    para i = 1..h:
        S ← mezclar(S, [s + xi para s en S])      (2|S| − 1 comparaciones como mucho)
    devolver S
```

**Lema B.** `sumas_ordenadas` devuelve las $2^h$ sumas de $x_1, \dots, x_h$ ordenadas, con menos de $2^{h+1}$ comparaciones.

**Demostración.**

1. *Correctitud*, por inducción en $i$. $S_0 = [0]$ es la lista de la suma vacía. Si $S_i$ tiene las sumas de los subconjuntos de $\{x_1, \dots, x_i\}$ ordenadas, entonces $S_i + x_{i+1}$ tiene, ordenadas, las de los subconjuntos que contienen a $x_{i+1}$: si $s \le s'$, entonces $s + x_{i+1} \le s' + x_{i+1}$, para cualquier signo de $x_{i+1}$. Cada subconjunto de $\{x_1, \dots, x_{i+1}\}$ contiene o no a $x_{i+1}$, así que la mezcla tiene exactamente las sumas de todos, y está ordenada porque mezclar dos listas ordenadas da una lista ordenada.
2. *Costo.* Mezclar dos listas de largo $2^i$ cuesta a lo sumo $2^{i+1} - 1$ comparaciones. Sumando, $\sum_{i=0}^{h-1} (2^{i+1} - 1) < 2^{h+1}$. Construir $S_i + x_{i+1}$ cuesta $2^i$ sumas, y en total $2^h - 1$. $\square$

**Teorema C.** Con `sumas_ordenadas` en lugar de ordenar, el algoritmo de Horowitz y Sahni decide la suma de subconjuntos en tiempo $O(2^{n/2})$ y espacio $O(2^{n/2})$.

**Demostración.** Por el lema B, las dos listas se obtienen ordenadas en $O(2^h + 2^{n-h}) = O(2^{n/2})$. Por el lema A, los punteros deciden correctamente en $O(2^{n/2})$ más. Por la fidelidad del modelo, la respuesta es la de la suma de subconjuntos. $\blacksquare$

## Comprobación con código

`extra 06/generate.py` implementa las dos variantes: la que ordena con mergesort y la que mezcla $S$ con $S + x$.

- En 3000 instancias al azar con $n \le 12$ y enteros entre $-20$ y $30$ (con negativos, para probar que el método no los necesita positivos), las dos coinciden con la fuerza bruta, y el subconjunto que devuelven suma $T$ y sale de los datos.
- Con $T$ inalcanzable, para que los punteros recorran todo: ordenar cuesta $0.56, 0.70, \dots, 0.91$ veces $2^{n/2}\, n$ comparaciones para $n = 4, 8, \dots, 32$, con el cociente acercándose a una constante. Mezclar cuesta $1.75, 3.00, \dots, 3.995$ veces $2^{n/2}$, que tiende a 4: son dos mitades, cada una con menos de $2 \cdot 2^{n/2}$ comparaciones. Con $n = 32$, ordenar hace 1 898 027 comparaciones y mezclar 261 825.

La comprobación respalda las demostraciones, pero no las sustituye.

**Conclusión.** Partir los números en dos mitades convierte la pregunta en buscar $a \in A$ y $b \in B$ con $a + b = T$, sobre dos listas de $2^{n/2}$ sumas. Con las listas ordenadas, dos punteros lo deciden en tiempo lineal, y el costo total es $O(2^{n/2}\, n)$ por el ordenamiento. El factor $n$ desaparece al construir cada lista ya ordenada, mezclando $S$ con $S + x$ en cada paso, en $O(2^{n/2})$.

## Código

**`fig1_dos_punteros.png` (el ejemplo).** La matriz de las sumas $A[i] + B[j]$ para el ejemplo, que crece hacia abajo y hacia la derecha. Los punteros empiezan en la esquina de arriba a la derecha. Las casillas rojas (suma $> 9$) hacen bajar $j$, las grises (suma $< 9$) hacen subir $i$, y la verde es $4 + 5 = 9$. La escalera numerada es el recorrido, y las casillas en gris claro no se calculan nunca.

**`fig2_comparaciones.png` (★ quitar el factor $n$).** Comparaciones divididas entre $2^{n/2}$, para $n$ entre 4 y 32. Ordenar con mergesort crece linealmente en $n$. Mezclar se estabiliza en 4, y los dos punteros, en 1.
