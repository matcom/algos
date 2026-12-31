# Pregunta 7: 

**[modelar]** Los elementos de $E$ están repartidos en clases y se quiere elegir a lo sumo $k$ elementos en total y a lo sumo $c_j$ de la clase $j$, con peso máximo. Es la intersección de un matroide uniforme y uno de partición. Demuestra que, aun así, es un matroide, y que por tanto el goloso es óptimo. Después compara con los dos matroides de partición de la §10: mira cómo se cortan las clases de una restricción con las de la otra, y di qué propiedad de esos cortes usó tu demostración.

---

## Modelo

$E$ está repartido en clases $E_1, \dots, E_m$, con cupos $c_1, \dots, c_m \ge 0$, y hay un tope total $k \ge 0$. La familia es

$$\mathcal I = \{\, X \subseteq E : |X| \le k \ \text{ y } \ |X \cap E_j| \le c_j \ \text{ para todo } j \,\}.$$

Es la intersección $\mathcal I_U \cap \mathcal I_P$ del matroide uniforme $\mathcal I_U = \{X : |X| \le k\}$ y el de partición $\mathcal I_P = \{X : |X \cap E_j| \le c_j \ \forall j\}$ (§4). La §10 advierte que una intersección de matroides hereda (I1) y (I2), pero no siempre (I3). Hay que demostrar (I3) para esta intersección en particular.

## Es un matroide, y el goloso es óptimo

**Teorema.** $(E, \mathcal I)$ es un matroide.

**Demostración.**

- **(I1)** $|\emptyset| = 0 \le k$ y $|\emptyset \cap E_j| = 0 \le c_j$.
- **(I2)** Si $X \subseteq Y \in \mathcal I$, entonces $|X| \le |Y| \le k$ y $|X \cap E_j| \le |Y \cap E_j| \le c_j$.
- **(I3)** Sean $A, B \in \mathcal I$ con $|A| < |B|$. Como las clases parten $E$,
  $$\sum_{j=1}^{m} |A \cap E_j| = |A| < |B| = \sum_{j=1}^{m} |B \cap E_j|,$$
  así que hay una clase $j$ con $|A \cap E_j| < |B \cap E_j|$. Entonces $B \cap E_j \not\subseteq A$, y se toma $e \in (B \cap E_j) \setminus A$. El conjunto $A \cup \{e\}$ cumple las dos restricciones:
  - **total:** $|A \cup \{e\}| = |A| + 1 \le |B| \le k$;
  - **clase $j$:** $|(A \cup \{e\}) \cap E_j| = |A \cap E_j| + 1 \le |B \cap E_j| \le c_j$;
  - **las demás clases** no cambian, porque $e \in E_j$.

  Entonces $A \cup \{e\} \in \mathcal I$. $\blacksquare$

**Corolario.** Para todo $w \ge 0$, el goloso de la §1, con el oráculo "¿cabe en el total y en el cupo de su clase?", devuelve un conjunto de peso máximo. Es el Teorema 1 aplicado a este matroide.

**Ejemplo.** Con las clases $\{a_1, a_2, a_3\}$, $\{b_1, b_2\}$ y $\{c_1, c_2\}$, cupos 2, 1 y 2, tope $k = 4$ y pesos $9, 8, 7, 6, 5, 4, 3$ en ese orden, el goloso:

- toma $a_1$ y $a_2$;
- rechaza $a_3$ (clase 1 llena);
- toma $b_1$;
- rechaza $b_2$ (clase 2 llena);
- toma $c_1$;
- rechaza $c_2$, porque ya tiene $k = 4$ elementos, aunque la clase 3 tenga lugar.

El peso es 27, y la fuerza bruta confirma que es el óptimo.

## Comparación con los dos matroides de partición de la §10

En el emparejamiento bipartito, los dos matroides son de partición, con cupo 1:

- en $P_L$, la clase de cada vértice izquierdo $u$ es el conjunto de aristas que lo tocan;
- en $P_R$, la clase de cada vértice derecho $v$ es el conjunto de aristas que lo tocan.

**Cómo se cortan las clases.**

- **Aquí (uniforme y partición):** el uniforme es la partición con una sola clase, $E$, y cupo $k$. Cada clase $E_j$ de la partición está **contenida** en la clase $E$ del uniforme. Las clases están **anidadas**.
- **En la §10:** la clase de $u$ y la de $v$ se cortan en a lo sumo una arista, $uv$, y ninguna contiene a la otra (salvo en casos degenerados, como un vértice de grado 1). Cada clase de $P_L$ se reparte entre varias clases de $P_R$, y al revés. Las clases están **cruzadas**.

**Qué propiedad usó la demostración.** En (I3) se elige una clase $E_j$ donde $B$ le gana a $A$, y se toma $e$ ahí. Ese $e$ respeta el cupo de su clase en la partición. Para respetar también el uniforme hace falta que **la clase del otro matroide que contiene a $e$ sea una donde $B$ también le gana a $A$**, o al menos donde $A$ tenga lugar. Con clases anidadas eso es gratis: la clase de $e$ en el uniforme es $E$ entero, que contiene a $E_j$, y ahí $|A| < |B| \le k$. Un solo conteo sirve para los dos niveles a la vez.

Con clases cruzadas, la clase de $P_L$ donde $B$ le gana a $A$ no tiene por qué estar dentro de una clase de $P_R$ con lugar. En el ciclo de cuatro aristas $u_1v_1, u_1v_2, u_2v_1, u_2v_2$, con $A = \{u_1v_1\}$ y $B = \{u_1v_2, u_2v_1\}$:

- en $P_L$, $B$ le gana a $A$ en la clase de $u_2$, y el candidato es $u_2v_1$, pero su clase en $P_R$, la de $v_1$, ya está llena por $u_1v_1$;
- simétricamente, en $P_R$ el candidato es $u_1v_2$ (clase de $v_2$), pero la clase de $u_1$ en $P_L$ está llena.

Ningún elemento de $B$ sirve.

**La misma demostración, con cualquier par anidado.** El argumento no usa que la clase de afuera sea todo $E$, solo que cada clase de una partición esté contenida en una clase de la otra. Si $P$ (clases $E_j$, cupos $c_j$) refina a $Q$ (clases $F_l$, cupos $d_l$):

1. Contando en $Q$, hay una clase $F_l$ con $|A \cap F_l| < |B \cap F_l|$.
2. Como $F_l$ es unión de clases de $P$, contando dentro de $F_l$ hay una $E_j \subseteq F_l$ con $|A \cap E_j| < |B \cap E_j|$.
3. Cualquier $e \in (B \cap E_j) \setminus A$ respeta los dos cupos.

El script lo comprueba en 600 pares de particiones anidadas al azar, y en todos la intersección es un matroide. Las familias de clases anidadas en varios niveles dan los llamados matroides **laminares**.

**Conclusión.** A lo sumo $k$ en total y a lo sumo $c_j$ por clase es un matroide, porque la clase donde $B$ supera a $A$ está dentro de la única clase del uniforme. El elemento que respeta el cupo de su clase respeta automáticamente el tope total, y el goloso es óptimo. En la §10 las clases de los dos matroides se cruzan, y el elemento que una restricción permite puede caer en una clase llena de la otra. Es lo que pasa en el ciclo de cuatro aristas.

## Código

`extra 07/generate.py` usa `goloso`, `optimo`, `familia` y `es_matroide` del capítulo. Tiene un oráculo para cada restricción de partición y su intersección. Comprueba con `assert` que en 600 instancias al azar de uniforme ∩ partición la familia es un matroide y que el goloso da el óptimo en 3000 pesos al azar, y que pasa lo mismo con 600 pares de particiones anidadas. Con las particiones cruzadas de la §10 (aristas de bipartitos al azar con hasta 3 vértices por lado, cupo 1), 178 de 600 instancias no son un matroide. La salida queda en `salida.txt`.

**`fig1_ejemplo.png` (Es un matroide, y el goloso es óptimo).** El ejemplo con tres clases y tope $k = 4$: en verde lo que toma el goloso y en rojo lo que rechaza, con el motivo de cada rechazo (clase llena o tope total).

**`fig2_anidadas_y_cruzadas.png` (Comparación con la §10).** A la izquierda, las clases de la partición dentro de la única clase del uniforme. A la derecha, las aristas del ciclo de cuatro en una tabla: las filas son las clases de $P_L$ y las columnas las de $P_R$. Cada fila corta a cada columna en una celda, y $A = \{u_1v_1\}$ (azul) bloquea los dos elementos de $B$ (rojo), uno por su fila y otro por su columna.

**`fig3_comprobacion.png` (comprobación).** Cuántas de las 600 instancias al azar de cada tipo no son matroides: ninguna de uniforme ∩ partición ni de particiones anidadas, y 178 de las cruzadas. Respalda la demostración, pero no la sustituye.
