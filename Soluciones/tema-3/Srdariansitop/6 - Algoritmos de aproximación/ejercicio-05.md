# Pregunta 5: 

En set cover sin pesos, cada elemento está en a lo sumo $f$ conjuntos. Considera el algoritmo que, mientras quede algún elemento sin cubrir, elige uno cualquiera de ellos y toma **todos** los conjuntos que lo contienen. Demuestra que tiene razón $f$. ¿A qué algoritmo de este capítulo se reduce cuando la entrada sale de la reducción de vertex cover a set cover del capítulo 18?

---

## El algoritmo y la cota del óptimo

Llamamos **testigos** a los elementos que el algoritmo elige en cada vuelta: $e_1, e_2, \dots, e_t$. En la vuelta $i$, el algoritmo toma todos los conjuntos que contienen a $e_i$. Como cada elemento está en a lo sumo $f$ conjuntos, el resultado $\mathcal{A}$ cumple

$$|\mathcal{A}| \le f \cdot t.$$

La cota del óptimo sale de los testigos, igual que el emparejamiento en el lema 1.

**Lema A.** Ningún conjunto contiene dos testigos. En consecuencia, todo set cover tiene al menos $t$ conjuntos, y $\mathrm{OPT} \ge t$.

**Demostración.** Sean $e_i$ y $e_j$ dos testigos, con $i < j$, y supongamos que algún conjunto $S$ contiene a los dos. En la vuelta $i$, el algoritmo toma todos los conjuntos que contienen a $e_i$, incluido $S$, y con eso cubre a $e_j$. Pero entonces $e_j$ no podría ser elegido después, porque los testigos se eligen entre los elementos que siguen sin cubrir. Esto es una contradicción.

Ahora tomemos un set cover cualquiera. Cada testigo tiene que estar en algún conjunto del cover, y por lo anterior, dos testigos distintos no pueden estar en el mismo. Así que el cover necesita al menos $t$ conjuntos distintos. $\square$

**Teorema B.** El algoritmo devuelve un set cover con $|\mathcal{A}| \le f \cdot \mathrm{OPT}$, en tiempo polinomial.

**Demostración.**

- *Es un set cover.* El algoritmo termina solo cuando no queda nada sin cubrir.
- *Termina en tiempo polinomial.* Cada vuelta cubre al menos a su testigo, así que hay a lo sumo $n$ vueltas, y cada una recorre los conjuntos.
- *La razón.* Por el lema A, $|\mathcal{A}| \le f \cdot t \le f \cdot \mathrm{OPT}$. $\blacksquare$

**La razón $f$ es justa.** Sea $U = \{0, \dots, k-1\}$, con los conjuntos $G = U$ y, para cada elemento $i$, $f - 1$ copias de $\{i\}$. Cada elemento está en exactamente $f$ conjuntos (en $G$ y en sus copias), así que la frecuencia es $f$. El óptimo es $\{G\}$, con un solo conjunto. El algoritmo toma como primer testigo el 0 y se lleva los $f$ conjuntos que lo contienen: $G$ y las $f-1$ copias de $\{0\}$. Con eso ya cubre todo, y usa $f$ conjuntos, una razón de exactamente $f$.

## La reducción de vertex cover

En la reducción del capítulo 18, el universo son las aristas de $G = (V, E)$, y cada vértice $v$ da el conjunto $S_v$ de las aristas que inciden en él. Cada arista está en exactamente dos conjuntos, los de sus extremos, así que $f = 2$.

Traducido al grafo, el algoritmo hace esto: mientras quede una arista sin cubrir, toma una cualquiera, $\{u, v\}$, y mete en el cover **sus dos extremos**. "Sin cubrir" quiere decir que ni $u$ ni $v$ están ya en el cover.

Ese es exactamente `cubrimiento_emparejamiento` de la §3, recorriendo las aristas en el orden en que el algoritmo elige los testigos. Los testigos son las aristas del emparejamiento $M$, el lema A es el lema 1 del capítulo, que dice que un emparejamiento acota el óptimo, y el teorema B con $f = 2$ es el teorema 2 del capítulo, la razón 2.

## Comprobación con código

`extra 05/generate.py` implementa el algoritmo y hace tres comprobaciones.

- **Al azar.** En 1687 entradas de set cover al azar ($n$ de 3 a 10, con testigos elegidos en un orden barajado), contra el óptimo por fuerza bruta, siempre se cumplen $|\mathcal{A}| \le f \cdot \mathrm{OPT}$ y $t \le \mathrm{OPT}$, y ningún conjunto contiene dos testigos. La peor razón medida llega a $f$ para cada $f$ de 1 a 7.
- **La reducción.** En 380 grafos al azar, con las aristas barajadas, los conjuntos que toma el algoritmo sobre la reducción son exactamente los vértices que devuelve `cubrimiento_emparejamiento`, y los testigos son su emparejamiento, en el mismo orden.
- **La familia ajustada.** Para $f = 2, \dots, 6$, el algoritmo toma $f$ conjuntos y el óptimo es 1.

**Conclusión.** Los testigos no comparten conjunto, así que el óptimo usa al menos uno por testigo. El algoritmo toma a lo sumo $f$ por testigo, lo que da razón $f$, y esa razón es justa. Sobre la reducción desde vertex cover ($f = 2$), el algoritmo es `cubrimiento_emparejamiento`, y la demostración coincide con la del teorema 2. La comprobación con código respalda la demostración, pero no la sustituye.

## Código

**`fig1_razon_vs_f.png` (la razón $f$).** La peor razón medida en las entradas al azar, agrupadas por frecuencia $f$, contra la recta de la cota $f$.

**`fig2_vertex_cover.png` (la reducción).** Un grafo de 6 vértices visto como set cover: cada vértice es un conjunto $S_v$ y cada arista un elemento. Los testigos, en naranja, son las aristas $\{0,1\}, \{2,3\}, \{4,5\}$, y los conjuntos tomados, en rojo, son sus extremos. Es lo mismo que devuelve `cubrimiento_emparejamiento`.
