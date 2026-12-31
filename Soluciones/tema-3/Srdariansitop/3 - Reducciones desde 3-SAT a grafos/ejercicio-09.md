# Pregunta 9: 

Demuestra que CLIQUE ("¿hay un clique de tamaño al menos $k$?") está en P si se restringe a grafos de grado máximo 3. Da el algoritmo y su costo. El teorema 4 del capítulo 16 transforma clique en conjunto independiente con el complemento: ¿por qué eso no da que conjunto independiente esté en P en grafos de grado máximo 3?

---

**Notación.** $G = (V, E)$ con $n$ vértices y grado máximo $\Delta(G) \le 3$, dado por listas de adyacencia. Entonces $m \le 3n/2$. CLIQUE pregunta si hay un clique de tamaño al menos $k$.

## Los cliques son chicos

**Lema 1.** Si $\Delta(G) \le 3$, todo clique de $G$ tiene a lo sumo 4 vértices.

*Demostración.* En un clique $K$ con $s$ vértices, cada vértice es vecino de los otros $s - 1$, así que su grado es al menos $s - 1$. Como el grado es a lo sumo 3, $s - 1 \le 3$ y $s \le 4$. $\square$

El 4 se alcanza: $K_4$ tiene grado 3.

## El algoritmo

1. Si $k \le 1$: la respuesta es "sí" (el conjunto vacío o un vértice), salvo $k = 1$ con $n = 0$.
2. Si $k \ge 5$: la respuesta es "no", por el Lema 1.
3. Si $2 \le k \le 4$: para cada vértice $v$ y cada subconjunto $S$ de $k - 1$ vecinos de $v$, se comprueba si $S$ es un clique. Si alguno lo es, $\{v\} \cup S$ es un clique de tamaño $k$.

**Corrección.** Si hay un clique $K$ con $|K| \ge k$, basta con uno de tamaño exactamente $k$, porque todo subconjunto de un clique es un clique. Sea $K'$ uno de esos, y $v \in K'$. Entonces $K' \setminus \{v\}$ es un conjunto de $k - 1$ vecinos de $v$ que forman un clique, y el paso 3 lo encuentra al llegar a $v$. Al revés, lo que el paso 3 devuelve es un clique: $v$ es vecino de todo $S$, y $S$ es un clique.

**Costo.** Cada vértice tiene a lo sumo 3 vecinos, así que prueba a lo sumo $\binom{3}{k-1} \le 3$ subconjuntos. Cada prueba mira a lo sumo $\binom{3}{2} = 3$ pares, y cada par se consulta en tiempo constante en una lista de largo $\le 3$. El total es $O(n)$, y CLIQUE restringido a grado máximo 3 está en P. $\blacksquare$

El mismo argumento sirve para cualquier grado máximo fijo $d$: los cliques tienen a lo sumo $d + 1$ vértices, y el costo es $O(n \cdot 2^d \cdot d^2)$, polinomial para $d$ fijo.

**Comprobación.**

- En 300 grafos de grado máximo 3 con 1 a 10 vértices y todos los $k$ de 0 a $n + 1$, que son 2 196 pares, el algoritmo coincide con la fuerza bruta y sus testigos son cliques.
- El clique máximo vale 1, 2, 3 o 4 en 31, 64, 193 y 12 de esos grafos, respectivamente.
- En $K_4$ encuentra el clique de 4, y responde "no" para 5.
- Con $k = 4$ en grafos sin $K_4$, que es el peor caso porque recorre todos los vértices, prueba 88, 864, 8 600 y 86 234 subconjuntos para $n = 100$, $1\,000$, $10\,000$ y $100\,000$. Siempre son a lo sumo $3n$.

## Por qué el complemento no da conjunto independiente en P

El teorema 4 del capítulo 16 dice que $S$ es independiente en $G$ si y solo si $S$ es un clique en $\bar G$. Para decidir conjunto independiente en un grafo $G$ de grado máximo 3 se querría usar el algoritmo de arriba sobre $\bar G$. **Pero $\bar G$ no tiene grado máximo 3.** Un vértice de grado $d$ en $G$ tiene grado $n - 1 - d \ge n - 4$ en $\bar G$. El algoritmo solo es correcto y rápido para grafos de grado $\le 3$, y sobre $\bar G$ no vale el Lema 1: hay cliques grandes, y el paso 3 probaría $\binom{n-1}{k-1}$ subconjuntos por vértice.

Una reducción traslada la facilidad solo si **cae dentro de la clase** en la que el problema es fácil. El complemento lleva los grafos de grado $\le 3$ a grafos casi completos, que están fuera de la clase.

En el ejemplo de la figura, $G$ tiene 10 vértices y grado máximo 3, y $\bar G$ tiene grados entre 6 y 8. El mayor clique de $G$ tiene 2 vértices, pero el mayor independiente de $G$, que es el mayor clique de $\bar G$, tiene 5.

Más aún, no se espera ningún algoritmo polinomial. En grado máximo 3, $S$ es independiente si y solo si $V \setminus S$ es un vertex cover, y el ejercicio 10 muestra que VERTEX-COVER sigue siendo NP-completo en grado máximo 3. Así que CONJUNTO-INDEPENDIENTE también lo es, y el contraste es real: con la misma restricción de grado, clique es fácil e independiente es difícil.

**Conclusión.** Con grado máximo 3, los cliques tienen a lo sumo 4 vértices. Basta mirar, para cada vértice, los subconjuntos de a lo sumo 3 de sus vecinos, y eso cuesta $O(n)$. El complemento no traslada esto a conjunto independiente, porque saca al grafo de la clase: $\bar G$ tiene grado al menos $n - 4$. De hecho, conjunto independiente sigue siendo NP-completo en grado máximo 3.

## Código

`extra 09/generate.py` implementa el algoritmo, lo compara con la fuerza bruta, cuenta los subconjuntos probados para $n$ hasta $100\,000$ y calcula los grados del complemento del ejemplo. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_costo.png` (el algoritmo).** Subconjuntos probados contra $n$ en escala log-log, junto a la recta $n$.

**`fig2_complemento.png` (por qué el complemento no da conjunto independiente en P).** El grafo de ejemplo, con grado máximo 3, y su complemento, con grado mínimo 6.
