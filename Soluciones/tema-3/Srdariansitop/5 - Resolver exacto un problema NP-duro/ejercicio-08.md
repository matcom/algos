# Pregunta 8: 

[cambio de hipótesis] Intenta el esquema del teorema 4 para conjunto independiente con parámetro $k$: ¿hay un conjunto de pocos vértices del que alguno tiene que estar en la solución? Señala el paso de la demostración que se rompe. Después explica por qué la reducción $(G, k) \mapsto (G, n - k)$ del capítulo 16, §10 tampoco lleva el teorema 4 a conjunto independiente con parámetro $k$.

---

## El esquema del teorema 4

**Qué hace la demostración.** El teorema 4 tiene tres pasos:

1. *El conjunto que fuerza.* Hay un conjunto pequeño, la arista $\{u, v\}$, que **toda** solución toca: si $S$ es un cover con $|S| \le k$, entonces $u \in S$ o $v \in S$.
2. *La ramificación.* Se prueba cada vértice de ese conjunto: se mete en la solución, se borran sus aristas y el parámetro baja en 1. Cada llamada hace a lo sumo **2** llamadas.
3. *El conteo.* El árbol es binario y de profundidad $\le k$, así que tiene a lo sumo $2^{k+1} - 1$ nodos, cada uno con trabajo $O(m)$.

El costo $f(k) \cdot n^{O(1)}$ sale de que el tamaño del conjunto del paso 1 (aquí, 2) no depende de $n$. Para conjunto independiente con parámetro $k$ (¿hay un independiente de tamaño al menos $k$?), el esquema pediría un conjunto $X$ de tamaño acotado por una función de $k$ tal que alguna solución contenga un vértice de $X$.

## El paso que se rompe

**La versión "toda solución" del paso 1 es falsa.** Los covers se conservan al **agregar** vértices, y una arista obliga a tener uno de sus extremos. Los independientes se conservan al **quitar** vértices, y ninguna arista obliga a nada.

- *Una arista no sirve.* Sea $G$ el grafo con la arista $uv$, dos hojas $a_1, a_2$ colgando de $u$ y dos hojas $b_1, b_2$ colgando de $v$. Su único independiente máximo es $\{a_1, a_2, b_1, b_2\}$, con $k = 4$, y no contiene ni a $u$ ni a $v$. La regla "meter $u$ o meter $v$" perdería la única solución.
- *Ningún conjunto acotado sirve.* En el grafo sin aristas con $n$ vértices, todo $k$-subconjunto es una solución. Un $X$ que toque a todas tiene que cumplir $|V \setminus X| < k$, es decir, $|X| \ge n - k + 1$. El código lo comprueba con $n = 8$ y $k = 3$: el menor $X$ tiene 6 vértices. No está acotado por una función de $k$.

**La versión "alguna solución" vale, pero con un conjunto grande.**

**Lema 1.** Para todo vértice $v$, si $G$ tiene un independiente de tamaño $k \ge 1$, tiene uno de tamaño $k$ que contiene un vértice de $N[v]$.

**Demostración.** Sea $I$ independiente con $|I| = k$. Si $I \cap N[v] \ne \varnothing$, ya está. Si no, $v \notin I$ y ningún vecino de $v$ está en $I$. Tomando $w \in I$ cualquiera, $I' = (I \setminus \{w\}) \cup \{v\}$ es independiente, porque $v$ no tiene vecinos en $I$, y tiene tamaño $k$. Además contiene a $v \in N[v]$. $\square$

Esto da un algoritmo correcto: elegir $v$, y para cada $u \in N[v]$ preguntar por $(G - N[u], k - 1)$. El paso 1 se cumple con $X = N[v]$, pero el **paso 2 se rompe**: cada llamada hace $|N[v]| = \deg(v) + 1$ llamadas, no 2. El conteo del paso 3 da a lo sumo $(\Delta + 1)^k$ nodos, con $\Delta$ el grado máximo, y $\Delta$ puede ser del orden de $n$. Esa cota es $n^{O(k)}$, no mejor que probar los $\binom{n}{k}$ subconjuntos. El parámetro deja de controlar el ancho del árbol.

**Lo que se conserva.** Si el grado está acotado por $d$, el esquema funciona. El árbol tiene a lo sumo $(d+1)^k$ nodos. Además, si $n \ge k(d+1)$, la respuesta es sí: el goloso que mete un vértice y borra su $N[v]$, de a lo sumo $d + 1$ vértices, se puede repetir $k$ veces. Conjunto independiente es FPT con parámetro $k + d$. Lo que falla es el caso general, y no por falta de ingenio en esta regla: Downey y Fellows demostraron en 1995 que conjunto independiente con parámetro $k$ es W[1]-completo, así que no tiene un algoritmo $f(k)\, n^{O(1)}$ salvo que FPT = W[1]. Ese resultado está fuera del capítulo, y aquí solo se cita.

**Medición.** En grafos densos al azar sin independientes de tamaño $k$ (respuesta no, así que el árbol se recorre entero), ramificar en $N[v]$ con $v$ de grado mínimo da, para $n = 10, 20, \dots, 60$:

- con $k = 3$: 17, 44, 65, 104, 124 y 130 nodos;
- con $k = 4$: 23, 74, 161, 247, 326 y 385 nodos.

Con $k$ fijo, los nodos crecen con $n$. No están acotados por una función de $k$ sola, mientras que en vertex cover el árbol nunca pasa de $2^{k+1} - 1$, sea cual sea $n$.

## Por qué la reducción $(G, k) \mapsto (G, n - k)$ no lleva el teorema 4 a conjunto independiente

**La reducción.** Por el lema 5 del capítulo 16, $S$ es independiente si y solo si $V \setminus S$ es un cover. Luego $G$ tiene un independiente de tamaño $\ge k$ si y solo si tiene un cover de tamaño $\le n - k$. La reducción es correcta y polinomial, y conserva la respuesta.

**Qué pasa con el parámetro.** El teorema 4 resuelve vertex cover en $O(2^{k'}(n + m))$, donde $k'$ es el parámetro **de vertex cover**. Después de la reducción, $k' = n - k$, y el costo queda en

$$O\bigl(2^{\,n - k}\, (n + m)\bigr).$$

Para que eso sea de la forma $f(k)\, n^{O(1)}$, el exponente tendría que depender solo de $k$, y $n - k$ crece con $n$ aunque $k$ esté fijo. Con $k$ chico, que es justo cuando interesa un algoritmo parametrizado, $n - k \approx n$, y la cota es esencialmente $2^n$, peor que la fuerza bruta $\binom{n}{k} = O(n^k)$:

| $n$ | $k$ | parámetro de vertex cover $n - k$ | $2^{n-k}$ | $\binom{n}{k}$ |
|---|---|---|---|---|
| 30 | 3 | 27 | $1.34 \cdot 10^{8}$ | 4060 |
| 100 | 5 | 95 | $3.96 \cdot 10^{28}$ | $7.53 \cdot 10^{7}$ |
| 1000 | 5 | 995 | $3.35 \cdot 10^{299}$ | $8.25 \cdot 10^{12}$ |

**La lección.** Una reducción polinomial conserva la respuesta, y con ella la pertenencia a P o la NP-completitud, pero no tiene por qué conservar el parámetro. Para llevar un algoritmo FPT de un problema a otro hace falta una reducción **parametrizada**: el parámetro nuevo tiene que estar acotado por una función del viejo, $k' \le g(k)$, y la reducción tiene que costar $f(k)\, n^{O(1)}$. $(G, k) \mapsto (G, n - k)$ no cumple la primera condición, porque $n - k$ no es función de $k$. En cambio, la misma reducción sí transporta cotas en función de $n$, como en la observación que sigue al teorema 8, porque el grafo y su número de vértices no cambian.

**Conclusión.** El teorema 4 descansa en que toda solución de vertex cover contiene un extremo de cada arista, lo que deja un conjunto de tamaño 2 donde ramificar. En conjunto independiente no hay conjunto acotado que toda solución toque. El que alguna solución toca, $N[v]$, tiene tamaño $\deg(v) + 1$, y el paso "cada llamada hace a lo sumo 2 llamadas" se convierte en "a lo sumo $\deg(v) + 1$", lo que da un árbol que crece con $n$. La reducción a vertex cover cambia el parámetro $k$ por $n - k$, así que el $2^{k'}$ del teorema 4 se convierte en $2^{n-k}$, que no es FPT en $k$.

## Código

`extra 08/generate.py` comprueba con fuerza bruta el ejemplo de la arista y el del grafo sin aristas. Comprueba también el algoritmo que ramifica en $N[v]$ contra la fuerza bruta en 1500 grafos con $n \le 10$ y $k \le 4$, sin fallos. Mide los nodos en instancias con respuesta no y calcula la tabla de la reducción. La salida está en `salida.txt`. Las mediciones respaldan el análisis, pero no lo sustituyen.

**`fig1_paso_que_se_rompe.png` (el paso que se rompe).** A la izquierda, el grafo de la arista $\{u, v\}$ con dos hojas en cada extremo: su único máximo (en verde) no toca la arista (en rojo). A la derecha, la diferencia en una línea: en vertex cover la arista obliga, y en independiente lo que obliga es $N[v]$, cuyo tamaño no depende de $k$.

**`fig2_crecimiento_en_n.png` (medición y reducción).** Para $k = 3$ y $k = 4$, en escala logarítmica: los nodos de ramificar en $N[v]$ en instancias con respuesta no, que crecen con $n$; la cota $(\Delta + 1)^k$; la fuerza bruta $\binom{n}{k}$; el $2^{n-k}$ del teorema 4 después de la reducción, que crece mucho más rápido que todas; y el $2^k$ de vertex cover, que es plano.
