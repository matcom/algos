# Pregunta 4: 

[demostración] Un **conjunto dominante** de $G$ es un $D \subseteq V$ tal que todo vértice está en $D$ o tiene un vecino en $D$. (a) Escribe el problema del dominante mínimo como un caso de set cover que conserva el costo de cada solución, y deduce un algoritmo polinomial de razón $H_n$. (b) El capítulo 21, §9 reduce el dominante a k-center con distancias 1 y 2, y k-center tiene una 2-aproximación. Un compañero concluye que el dominante mínimo tiene una aproximación de razón constante. Encuentra el paso que falla en su argumento: di qué mide la razón en cada problema y qué hace la reducción con cada medida. (18, 21)

---

Notación: $G = (V, E)$ con $n = |V|$; $N[v] = \{v\} \cup \{u : \{u,v\} \in E\}$ es la vecindad cerrada de $v$; $\gamma(G)$ es el tamaño de un dominante mínimo; $\Delta$ es el grado máximo.

## (a) El dominante como set cover

**Construcción.** El universo es $U = V$. Hay un conjunto $S_v = N[v]$ por cada vértice $v$, de costo $c_v = 1$. Se construye en tiempo $O(n + m)$.

**Lema A.** $D \subseteq V$ es dominante si y solo si $\{S_v : v \in D\}$ cubre $U$, y las dos soluciones tienen el mismo costo, $|D|$.

**Demostración.** "$D$ es dominante" dice que todo $u \in V$ está en $D$ o tiene un vecino en $D$, es decir, que existe $v \in D$ con $u \in N[v]$. Eso es exactamente $u \in \bigcup_{v \in D} S_v$. El costo de la familia es $\sum_{v \in D} 1 = |D|$. La correspondencia $D \leftrightarrow \{S_v : v \in D\}$ es una biyección entre dominantes y familias que cubren. $\square$

Como la correspondencia es una biyección que conserva el costo, el óptimo de set cover es $\gamma(G)$, y **cualquier** razón de aproximación para set cover vale para el dominante.

**Teorema B.** Correr `set_cover_goloso` del capítulo 21, §10 sobre $(V, \{N[v]\}, \mathbf 1)$ y devolver los vértices elegidos da un dominante de tamaño a lo sumo $H_n \cdot \gamma(G)$, en tiempo polinomial.

**Demostración.** Por el lema A, los vértices elegidos forman un dominante de tamaño igual al costo del goloso. Por el teorema 9 del capítulo 21, ese costo es a lo sumo $H_{|U|}\cdot\mathrm{OPT} = H_n \cdot \gamma(G)$. El goloso hace a lo sumo $n$ iteraciones de $O(n^2)$ cada una. $\blacksquare$

Mirando la demostración del teorema 9, la cota es en realidad $H_{\max |S|} = H_{\Delta + 1}$, porque el lema 8 usa $H_{|S|}$ y cada vecindad cerrada tiene a lo sumo $\Delta + 1$ vértices.

**Experimento.** En 400 grafos al azar, con $n$ de 4 a 12, los vértices elegidos fueron siempre un dominante. La razón goloso/óptimo fue 1 en 365 grafos, con un máximo de 1.5 y una media de 1.03. No hubo violaciones de $H_n$ ni de $H_{\Delta+1}$.

## (b) El argumento del compañero

**El argumento.** El dominante se reduce a k-center con distancias 1 y 2: hay un dominante de tamaño $\le k$ si y solo si el k-center óptimo vale $\le 1$ (teorema 7 del capítulo 21). Como k-center tiene una 2-aproximación, concluye que el dominante tiene una aproximación de razón constante.

**Qué mide la razón en cada problema.**

- **Dominante:** la solución es un conjunto $D$, y la razón compara el **número de vértices** $|D|$ con $\gamma(G)$. Una razón $c$ pediría $|D| \le c\,\gamma(G)$ con $D$ dominante.
- **k-center:** el **número de centros $k$ es un dato** de la entrada, fijo, y la razón compara el **radio** con el radio óptimo. Una 2-aproximación devuelve $k$ centros con radio $\le 2\,\mathrm{OPT}$.

**Qué hace la reducción con cada medida.**

- El tamaño del dominante, que es lo que queremos aproximar, se convierte en el parámetro $k$ de k-center: la reducción lo **fija**, no lo optimiza.
- La pregunta "¿es dominante?" se convierte en "¿radio $\le 1$?". El radio solo toma los valores 1 o 2, así que codifica un sí/no, no una cantidad.

**El paso que falla.** Sea $k = \gamma(G)$. Entonces $\mathrm{OPT}_{\text{k-center}} = 1$, y la 2-aproximación garantiza radio $\le 2$. Pero en esta métrica **cualquier** conjunto de $k \ge 1$ centros tiene radio $\le 2$, porque todas las distancias son 0, 1 o 2. La garantía se cumple sin que el algoritmo haga nada útil, y unos centros de radio 2 no son un dominante de ningún tamaño: hay un vértice a distancia 2 de todos los centros, que no es centro ni vecino de un centro. El argumento confunde "aproximar el radio a un factor 2", que aquí es trivial, con "aproximar el número de centros a un factor constante", que es lo que pide el dominante. La reducción transporta respuestas exactas ($\mathrm{OPT} \le 1 \iff \gamma \le k$), pero no transporta la razón de un problema a la del otro: es la misma lección que el ejercicio 3 (d). De hecho, el teorema 7 se usa en sentido contrario: como distinguir radio 1 de radio 2 decide el dominante, ninguna razón menor que 2 es posible para k-center.

Para que el argumento funcionara haría falta un algoritmo que, dado $k$, devuelva a lo sumo $c\,k$ centros con radio 1 cuando existan $k$ centros con radio 1. Es una garantía sobre el **número** de centros con el radio **exacto**, que ninguna aproximación del radio proporciona.

**Experimento.** En 400 grafos al azar, con $k = \gamma(G)$, el más lejano del capítulo 21 devolvió centros de radio 2 en 254. En todos ellos cumplió su garantía $2\,\mathrm{OPT}$, y sus centros no dominaban. Un caso concreto: $n = 5$, aristas $\{0,4\}, \{1,4\}, \{2,3\}$, $\gamma = 2$ con el dominante $\{2, 4\}$. El más lejano elige $\{0, 1\}$, que deja a 2 y 3 a distancia 2.

**Conclusión.** (a) El dominante es set cover con universo $V$, un conjunto $N[v]$ de costo 1 por vértice, y una biyección entre soluciones que conserva el costo. El goloso del capítulo 21 da razón $H_n$, de hecho $H_{\Delta + 1}$. (b) La reducción a k-center convierte el tamaño del dominante en el **parámetro fijo** $k$ y la condición de dominar en "radio 1". La 2-aproximación de k-center aproxima el **radio**, y con distancias 1 y 2 su garantía, radio $\le 2$, se cumple trivialmente sin producir un dominante. No dice nada del número de vértices, que es lo que mide la razón del dominante. Los experimentos respaldan las demostraciones, pero no las sustituyen.

## Código

**`fig1_goloso_dominante.png` (el goloso contra $H_n$).** La peor razón y la razón media del goloso contra $n$, frente a la cota $H_n$.
