# Pregunta 9: 

**★ [demostración]** Dada $f$ sobre los subconjuntos de $\{0, \dots, n-1\}$, se quiere $F(S) = \sum_{T \subseteq S} f(T)$ para todos los $S$. (a) Demuestra que recorrer, para cada $S$, todos sus subconjuntos cuesta $\Theta(3^n)$ sumas. (b) Diseña un algoritmo de $O(2^n n)$ que procese un elemento a la vez, y demuéstralo con un invariante: di qué guarda la tabla después de procesar los elementos $0, \dots, i-1$. (c) ¿Qué es aquí el estado, en el sentido de §11?

---

## Modelo

$U = \{0, \dots, n-1\}$, y $f$ asigna un número a cada uno de los $2^n$ subconjuntos de $U$. Se quiere la tabla completa $F(S) = \sum_{T \subseteq S} f(T)$. Un conjunto se representa con una máscara de $n$ bits, como en §9. Se cuentan **sumas**: cada `+` entre dos valores de la tabla.

## (a) Recorrer los subconjuntos de cada S cuesta Θ(3ⁿ)

Para cada $S$ se suman los $2^{|S|}$ valores $f(T)$ con $T \subseteq S$. Eso son $2^{|S|} - 1$ sumas, y como $|S| = k$ para $\binom{n}{k}$ conjuntos,

$$\sum_{S \subseteq U} \big(2^{|S|} - 1\big) = \sum_{k=0}^{n} \binom{n}{k} 2^k - 2^n = (1 + 2)^n - 2^n = 3^n - 2^n,$$

por el binomio de Newton. Como $2^n = o(3^n)$, eso es $\Theta(3^n)$. $\square$

Otra forma de verlo: un par $(T, S)$ con $T \subseteq S$ es elegir, para cada elemento, entre tres opciones: "en $T$ (y en $S$)", "en $S$ pero no en $T$" y "en ninguno". Hay $3^n$ pares, y el algoritmo hace una suma por cada par, salvo los $2^n$ pares con $T = S$, que empiezan la suma.

Recorrer los subconjuntos de $S$ en tiempo proporcional a su número es posible con el truco `T = (T - 1) & S`, que el script usa. Contando también el costo de enumerar, el tiempo es $\Theta(3^n)$. El script cuenta exactamente $3^n - 2^n$ sumas para $n = 0, \dots, 12$; por ejemplo, 527345 con $n = 12$.

## (b) Un algoritmo de O(2ⁿ n), un elemento a la vez

```python
F = list(f)
for i in range(n):
    for S in range(1 << n):
        if S & (1 << i):
            F[S] += F[S ^ (1 << i)]
```

**Invariante.** Para $i = 0, \dots, n$, sea $B_i = \{0, \dots, i-1\}$. Después de procesar los elementos de $B_i$,

$$F_i(S) = \sum_{\substack{T \subseteq S \\ T \setminus B_i \,=\, S \setminus B_i}} f(T).$$

Es decir, $F_i(S)$ suma los $T \subseteq S$ que **coinciden con $S$ fuera de los elementos ya procesados**: dentro de $B_i$, $T$ puede quitar elementos de $S$; fuera de $B_i$, no.

**Demostración**, por inducción sobre $i$.

- **$i = 0$:** $B_0 = \emptyset$, así que la condición exige $T = S$, y $F_0(S) = f(S)$. Es la inicialización.
- **Paso $i \to i + 1$:** se procesa el elemento $i$. Los $T$ que cuenta $F_{i+1}(S)$ coinciden con $S$ fuera de $B_i \cup \{i\}$, y se parten según el elemento $i$.
  - **Si $i \notin S$:** ningún $T \subseteq S$ contiene a $i$, así que la condición nueva es la misma que la vieja. Entonces $F_{i+1}(S) = F_i(S)$, y el algoritmo no toca $F[S]$.
  - **Si $i \in S$:** los $T$ que cuenta $F_{i+1}(S)$ se parten en dos grupos disjuntos.
    1. Los que contienen a $i$: coinciden con $S$ fuera de $B_i$, y son exactamente los que suma $F_i(S)$.
    2. Los que no contienen a $i$: son subconjuntos de $S \setminus \{i\}$ que coinciden con $S \setminus \{i\}$ fuera de $B_i$, y son exactamente los que suma $F_i(S \setminus \{i\})$.

    Entonces $F_{i+1}(S) = F_i(S) + F_i(S \setminus \{i\})$, que es lo que hace el algoritmo.

**Un detalle de orden.** El algoritmo actualiza la tabla en el lugar. En la pasada del elemento $i$, $F[S \oplus \{i\}]$ es un conjunto **sin** $i$, que en esa pasada no se modifica. Así que cuando se lee todavía vale $F_i$, no $F_{i+1}$, y el orden en que se recorren los $S$ no importa.

**Al final**, con $i = n$, $B_n = U$ y la condición $T \setminus U = S \setminus U$ siempre se cumple, así que $F_n(S) = \sum_{T \subseteq S} f(T) = F(S)$. $\blacksquare$

**Costo.** En cada una de las $n$ pasadas, la mitad de las $2^n$ máscaras tiene el bit $i$ y hace una suma: $n\,2^{n-1}$ sumas, y $O(2^n n)$ de tiempo. El script lo cuenta exactamente, por ejemplo 24576 con $n = 12$, contra 527345 de (a).

**Medido.** Con $n = 16$, recorrer los subconjuntos tardó 4,93 s y el algoritmo por elementos 0,104 s, unas 47 veces menos. La razón se duplica más o menos cada vez que $n$ sube en 2 (3,2; 6,0; 12,1; 23,6; 47,4 para $n = 8, 10, 12, 14, 16$), como corresponde a $3^n / (n\,2^n) = (3/2)^n / n$, que se multiplica por algo menos de $9/4 = 2{,}25$ cada dos pasos. Los tiempos son de una corrida en esta máquina; los de arriba son los de `salida.txt`.

## (c) El estado, en el sentido de §11

El estado es **el par $(S, i)$**: el conjunto y cuántos elementos ya se pueden quitar. Su valor es $F_i(S)$, la suma sobre los $T$ que coinciden con $S$ fuera de $B_i$.

Visto como en §11, es lo que la parte resuelta le cuenta al resto:

- **Lo que ya se decidió:** para los elementos de $B_i$, la tabla ya sumó las dos opciones, con y sin el elemento. El resto del cálculo no necesita saber qué opción tomó cada $T$, solo el total. Es la misma compresión que en Held-Karp, donde se olvida el orden en que se visitó $S$.
- **Lo que falta decidir:** para los elementos fuera de $B_i$, $T$ todavía coincide con $S$, y el estado tiene que recordarlo. Esa es la frontera: el conjunto $S$ dice qué elementos quedan "fijos" en los que faltan procesar.

Con **menos** información, solo $S$, la recurrencia natural escribe $F(S)$ con los $F(S \setminus \{x\})$, pero un $T$ que le falta más de un elemento a $S$ aparece en varios de ellos, y hay que corregir por inclusión–exclusión mirando muchos términos por estado: ya no es una suma por estado. Un estado con **más** información, el par $(T, S)$, es el algoritmo de (a), con $3^n$ estados. El estado justo, $(S, i)$, tiene $2^n (n+1)$ valores, cada uno con una transición de $O(1)$. Como solo hace falta la capa $i$ para calcular la $i + 1$, y la actualización es en el lugar, la memoria es $2^n$.

**Conclusión.** Recorrer los subconjuntos de cada $S$ hace una suma por cada par $T \subseteq S$, $3^n - 2^n$ en total. Procesar un elemento a la vez mantiene el invariante "$F[S]$ suma los $T \subseteq S$ que coinciden con $S$ fuera de los elementos ya procesados", y cada paso parte esos $T$ según el elemento nuevo, con una sola suma por máscara: $n\,2^{n-1}$ sumas. El estado es $(S, i)$: el conjunto y la frontera entre los elementos ya resumidos y los que todavía quedan fijos.

## Código

`extra 09/generate.py` implementa las dos versiones con contadores de sumas. Comprueba con `assert`:
- que dan la misma tabla para $n = 0, \dots, 12$;
- que los contadores son exactamente $3^n - 2^n$ y $n\,2^{n-1}$;
- y, para $n \le 6$, que el invariante vale después de procesar cada elemento, comparando con la suma calculada directamente.

También mide las dos versiones. La salida queda en `salida.txt`.

**`fig1_invariante.png` ((b) el invariante).** Para $S = \{0, 1, 2\}$, los $T$ que suma $F[S]$ después de procesar 0, 1, 2 y 3 elementos: 1, 2, 4 y 8 términos.

**`fig2_sumas.png` ((a) y (b) los conteos).** Las sumas contadas por el script para las dos versiones, en escala logarítmica.

**`fig3_tiempos.png` (medido).** Los tiempos medidos de las dos versiones. Respalda el análisis, pero no lo sustituye.
