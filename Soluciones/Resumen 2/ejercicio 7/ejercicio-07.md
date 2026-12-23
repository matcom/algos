# Ejercicio 7 · El goloso «toma el más pesado y borra a sus vecinos» en un árbol

**[entrada que rompe]** · capítulos 10 (§1, §3, §5, §6) y 11 (§2 a §5) · Resumen de la Parte II

> Para el conjunto independiente de peso máximo en un árbol se propone el goloso «toma el vértice de mayor peso, borra a sus vecinos y repite».
> (a) En un camino de tres vértices, encuentra los conjuntos $A$ y $B$ donde falla (I3), construye los pesos del Teorema 2 del capítulo 10, y compara lo que da el goloso con lo que da la recurrencia del capítulo 11, §3.
> (b) Construye una familia de árboles donde el goloso obtiene una fracción del óptimo tan chica como se quiera.
> (c) Las estrellas no atraparon el error plantado del capítulo 11, §5. ¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?

Todo lo que se afirma abajo está ejecutado: el código está en [`ejercicio_07.py`](ejercicio_07.py), las figuras las dibuja [`ejercicio_07_figuras.py`](ejercicio_07_figuras.py) y los 28 casos de prueba están en [`test_ejercicio_07.py`](test_ejercicio_07.py). La §5 dice cómo correrlos y qué detectan.

## Respuestas

| parte | respuesta |
|---|---|
| (a) | En el camino $0 - 1 - 2$ el **único** par que rompe (I3) es $A = \{1\}$, $B = \{0, 2\}$. Con $a = 1$, $b = 2$, $c = 0$ los pesos del Teorema 2 son $(2, 3, 2)$. El goloso toma el vértice 1 y obtiene **3**; la recurrencia da **4** (el conjunto $\{0, 2\}$), y es el óptimo. Falla con cualquier desempate, y la diferencia es exactamente $c + 1 = 1$. |
| (b) | La estrella con $m$ hojas, centro de peso $3$ y hojas de peso $2$ (los pesos del Teorema 2 aplicados a $A = \{\text{centro}\}$, $B = \{\text{hojas}\}$): el goloso obtiene $3$ y el óptimo es $2m$, o sea $3/(2m)$. Para todo $\varepsilon > 0$ basta $m > 3/(2\varepsilon)$. Hace falta que el grado máximo $\Delta$ crezca: **ningún** árbol de grado máximo $\Delta$ da menos de $1/\Delta$, y la estrella lo alcanza. |
| (c) | **Sí las atrapan, y de manera muy distinta.** La variante del capítulo 11 acierta en *toda* estrella; el goloso falla en *toda* estrella con al menos 2 hojas, y de hecho en **todo árbol con 3 o más vértices**. En las mismas baterías del libro: 0 de 100 contra 27 de 100 (13 de 100 aun con el mejor desempate). El error plantado se esconde a profundidad 2 (un vértice dejado fuera *junto con* su hijo); el del goloso, a profundidad 1, y la estrella es justo el par $A$, $B$ de (I3). |

---

## 0. Qué goloso es, y por qué es uno del capítulo 10

**La regla.** Entrada: un árbol con pesos positivos $w$. Mientras queden vértices vivos: tomar uno de peso máximo entre los vivos, agregarlo a la solución y borrarlo junto con sus vecinos.

```python
def goloso(adj, w, clave=lambda v: v):
    vivos, S = set(range(len(adj))), []
    while vivos:
        v = max(vivos, key=lambda u: (w[u], -clave(u)))   # el más pesado; en empate, el de menor clave
        S.append(v)
        vivos -= {v, *adj[v]}                              # lo borra a él y a sus vecinos
    return S
```

**El desempate.** El enunciado no dice qué hacer entre vértices de igual peso. Esto importa (la §3.5 lo mide), así que cada vez que un resultado dependa de él se dice. Cuando no depende, se lo marca como «con todo desempate»: `extremos` calcula el peso mínimo y el máximo que el goloso puede devolver sobre *todos* los desempates posibles (cada sucesión de elecciones entre empatados corresponde a un orden total de desempate, porque las condiciones «$v_i$ antes que los demás vivos de su mismo peso» forman un grafo sin ciclos).

**Es el goloso del capítulo 10, §1.** Allí se ordena por peso decreciente y se agrega cada elemento si el conjunto sigue siendo independiente. Con el orden fijo por peso y, en empate, por índice (que es lo que hace `sorted`, estable), las dos formulaciones devuelven el mismo conjunto. *Demostración.* En ambas, el siguiente vértice en el orden que no esté ya tomado ni descartado se toma: en el goloso del capítulo 10 porque ninguno de sus vecinos fue tomado antes (si lo hubiera sido, estaría descartado), y en el de «toma y borra» porque es el vivo de mayor orden. Y un vértice es descartado en el primero si y solo si algún vecino suyo fue tomado antes, que es exactamente cuando el segundo lo borra. $\square$ (`test_goloso_equivale_al_del_capitulo_10`, 2000 árboles.)

**Sistema de independencia.** Con $E$ = vértices e $I$ = conjuntos sin aristas adentro, $I$ cumple (I1) ($\emptyset \in I$) y (I2) (los subconjuntos de un independiente son independientes). El goloso está bien definido en el marco del capítulo 10; lo único que puede fallar es **(I3)**, el intercambio. Eso es lo que el Teorema 2 convierte en pesos concretos.

## 1. (a) El camino de tres vértices

### 1.1 Los conjuntos independientes y el par que rompe (I3)

El camino es $0 - 1 - 2$ (la forma `camino` del capítulo 11, con `padre = [-1, 0, 1]`). Sus independientes son 5: $\emptyset,\ \{0\},\ \{1\},\ \{2\},\ \{0, 2\}$.

(I3) pide: si $A, B \in I$ y $|A| < |B|$, existe $e \in B \setminus A$ con $A \cup \{e\} \in I$. Se revisan **todos** los pares con $|A| < |B|$; el único $B$ de tamaño 2 es $\{0, 2\}$:

| $A$ | $B$ | $e \in B \setminus A$ que se puede agregar a $A$ |
|---|---|---|
| $\emptyset$ | $\{0\}$ | $0$ |
| $\emptyset$ | $\{1\}$ | $1$ |
| $\emptyset$ | $\{2\}$ | $2$ |
| $\emptyset$ | $\{0, 2\}$ | $0$ y $2$ |
| $\{0\}$ | $\{0, 2\}$ | $2$ |
| $\{1\}$ | $\{0, 2\}$ | **ninguno** |
| $\{2\}$ | $\{0, 2\}$ | $0$ |

El único par que falla es

$$A = \{1\}, \qquad B = \{0, 2\}, \qquad\text{porque } \{1, 0\} \notin I \text{ y } \{1, 2\} \notin I.$$

(`test_a_independientes_del_camino`, `test_a_unico_par_que_rompe_I3`.) Es la estructura de una estrella: el centro contra sus dos hojas. Esto se va a repetir en (b) y en (c).

### 1.2 Los pesos del Teorema 2

Con $a = |A| = 1$, $b = |B| = 2$, $c = |A \cap B| = 0$, el teorema da peso $a + 2$ a los elementos de $A$, $a + 1$ a los de $B \setminus A$ y $0$ al resto:

$$w(1) = 3, \qquad w(0) = w(2) = 2.$$

Todo vértice está en $A \cup B$, así que no queda ningún peso 0 y son pesos positivos, como pide el capítulo 11.

**El goloso.** El vértice más pesado es el 1 (peso $3$, el único máximo). Se toma y se borran sus vecinos 0 y 2. No queda nada. Resultado: $\{1\}$ con peso $3 = a(a + 2)$. Como el 1 es el único máximo, el resultado es el mismo con **cualquier** desempate: `extremos` da $(3, 3)$.

**El óptimo.** $B = \{0, 2\}$ es independiente y pesa $2 + 2 = 4$. La fuerza bruta confirma que 4 es el máximo. El teorema promete una brecha de al menos $c + 1$ entre $w(B)$ y lo que da el goloso; aquí es exactamente

$$w(B) - a(a + 2) = 4 - 3 = 1 = c + 1.$$

### 1.3 La recurrencia del capítulo 11, §3

Se calcula a mano, con $\text{tom}(v) = w(v) + \sum_{c} \text{no}(c)$ y $\text{no}(v) = \sum_{c} \max(\text{tom}(c), \text{no}(c))$ sobre los hijos $c$ de $v$.

**Raíz en un extremo** (`padre = [-1, 0, 1]`, $w = (2, 3, 2)$), de las hojas hacia la raíz:

| vértice | $\text{tom}$ | $\text{no}$ |
|---|---|---|
| 2 | $2$ | $0$ |
| 1 | $3 + \text{no}(2) = 3$ | $\max(2, 0) = 2$ |
| 0 | $2 + \text{no}(1) = 4$ | $\max(3, 2) = 3$ |

La respuesta es $\max(\text{tom}(0), \text{no}(0)) = \max(4, 3) = 4$. La reconstrucción baja desde la raíz: el 0 entra ($4 > 3$); el 1 no puede (su padre entró); el 2 queda libre y entra ($2 > 0$). Conjunto: $\{0, 2\}$.

**Raíz en el centro** (re-etiquetado como `padre = [-1, 0, 0]`, $w = (3, 2, 2)$):

| vértice | $\text{tom}$ | $\text{no}$ |
|---|---|---|
| hojas (1 y 2) | $2$ | $0$ |
| centro (0) | $3 + 0 + 0 = 3$ | $\max(2, 0) + \max(2, 0) = 4$ |

Otra vez $\max(3, 4) = 4$, y el conjunto reconstruido son las dos hojas. La respuesta no depende de dónde se ponga la raíz, como debe ser (`test_a_recurrencia_da_4_con_cualquier_raiz`).

### 1.4 La comparación

| | resultado | peso |
|---|---|---|
| goloso | $\{1\}$ | **3** |
| recurrencia (y fuerza bruta) | $\{0, 2\}$ | **4** |

El goloso obtiene $3/4$ del óptimo. La segunda tabla de la §1.3 muestra *dónde* se pierde: la recurrencia compara $\text{tom}(\text{raíz}) = 3$ con $\text{no}(\text{raíz}) = 4$, es decir, «el centro» contra «lo mejor que se puede hacer sin el centro». El goloso nunca hace esa comparación: decide por el peso de **un** vértice, sin mirar cuánto pesan, todos juntos, los vecinos que va a borrar.

![El camino de tres vértices](ejercicio-07-fig-camino.png)

*Figura 1. Izquierda: el goloso toma el vértice 1 y borra a sus dos vecinos. Centro: la recurrencia con la raíz en el centro; $\text{no} = 4 > \text{tom} = 3$ elige las dos hojas. Derecha: lo que pierde el goloso cuando las hojas pesan lo mismo, según el cociente entre el peso del centro y el de cada hoja. Los pesos del Teorema 2 están en 1,5, con fracción 3/4.*

### 1.5 Cuánto puede perder en este camino

La figura sugiere que nunca pierde más de la mitad. Se puede demostrar en general.

**Proposición.** En el camino $0 - 1 - 2$ con pesos positivos $x, y, z$ (hojas $x$ y $z$, centro $y$) y $m = \max(x, z)$:

- el óptimo es $\max(y, x + z)$;
- el goloso falla **con todo desempate** si y solo si $m < y < x + z$, y falla **con algún desempate** si y solo si $m \le y < x + z$;
- cuando falla con todo desempate, la fracción es $y/(x + z) > 1/2$.

*Demostración.* Los independientes maximales son $\{1\}$ y $\{0, 2\}$, de peso $y$ y $x + z$. Si $y > m$ el centro es el único máximo: el goloso lo toma, borra las dos hojas y obtiene $y$. Si $y < m$ el goloso toma la hoja más pesada, lo que borra al centro, y la otra hoja queda aislada y se toma: obtiene $x + z$, el óptimo (pues $x + z > m > y$). Si $y = m$ el empate decide entre ambos resultados. Por lo tanto el goloso queda por debajo del óptimo exactamente cuando toma el centro con $y < x + z$. Y en ese caso $y > m \ge (x + z)/2$. $\square$

El ínfimo $1/2$ se aproxima con $x = z = s$ e $y = s + 1$ (fracción $(s + 1)/2s$), y se alcanza con el desempate adverso en $y = s$. Esto está comprobado para todos los pesos de 1 a 12 (`test_a_region_de_fallo_en_el_camino_de_tres`). Con tres vértices el daño está acotado por $1/2$; para dañar más hace falta más grado, que es el tema de (b).

## 2. (b) Una familia donde la fracción se hace tan chica como se quiera

### 2.1 Las estrellas

Sea $S_m$ la estrella con $m \ge 2$ hojas, centro de peso $c$ y hojas de peso $\ell$, con $c > \ell > 0$.

**Proposición.** El goloso obtiene $c$ con cualquier desempate. El óptimo es $\max(c, m\ell)$. Si $m\ell \ge c$, la fracción es $c/(m\ell)$.

*Demostración.* Como $c > \ell$, el centro es el único vértice de peso máximo; el goloso lo toma y borra a todas las hojas, y termina con $c$. Los independientes de una estrella son $\{\text{centro}\}$ o un conjunto de hojas; el mejor de estos es el de todas las hojas, con peso $m\ell$. $\square$

Con los pesos del Teorema 2 aplicados al par $A = \{\text{centro}\}$, $B = \{\text{hojas}\}$ (de nuevo $a = 1$, $c = 0$, y $B$ rompe (I3) porque agregar cualquier hoja al centro crea una arista), $c = 3$ y $\ell = 2$:

$$\frac{\text{goloso}}{\text{óptimo}} = \frac{3}{2m} \xrightarrow[m \to \infty]{} 0.$$

Dado $\varepsilon > 0$, el árbol $S_m$ con $m > 3/(2\varepsilon)$ cumple $3/(2m) < \varepsilon$. Por ejemplo, para $\varepsilon = 1/100$ sirve $m = 151$ (con $m = 150$ la fracción vale exactamente $1/100$, que no es menor que $\varepsilon$). Los pesos de la familia están entre 2 y 3, así que el efecto no viene de pesos desmesurados. Medido ejecutando el goloso:

| $m$ | $(c, \ell) = (3, 2)$ | $(2, 1)$ | $(101, 100)$ | $1/m$ |
|---:|---:|---:|---:|---:|
| 2 | $3/4 = 0{,}7500$ | $2/2 = 1{,}0000$ | $101/200 = 0{,}5050$ | $0{,}5000$ |
| 3 | $3/6 = 0{,}5000$ | $2/3 = 0{,}6667$ | $101/300 = 0{,}3367$ | $0{,}3333$ |
| 4 | $3/8 = 0{,}3750$ | $2/4 = 0{,}5000$ | $101/400 = 0{,}2525$ | $0{,}2500$ |
| 8 | $3/16 = 0{,}1875$ | $2/8 = 0{,}2500$ | $101/800 = 0{,}1263$ | $0{,}1250$ |
| 16 | $3/32 = 0{,}0938$ | $2/16 = 0{,}1250$ | $101/1600 = 0{,}0631$ | $0{,}0625$ |
| 64 | $3/128 = 0{,}0234$ | $2/64 = 0{,}0312$ | $101/6400 = 0{,}0158$ | $0{,}0156$ |
| 256 | $3/512 = 0{,}0059$ | $2/256 = 0{,}0078$ | $101/25600 = 0{,}0039$ | $0{,}0039$ |
| 1000 | $3/2000 = 0{,}0015$ | $2/1000 = 0{,}0020$ | $101/100000 = 0{,}0010$ | $0{,}0010$ |

(`test_b_estrellas_fraccion_exacta`, `test_b_fraccion_tan_chica_como_se_quiera`, `test_b_teorema_2_en_estrellas`.)

### 2.2 Por qué la familia tiene que tener grado no acotado

La tercera columna pega contra una pared: $101/(100m)$ nunca baja de $1/m$. No es casualidad.

**Proposición.** En un árbol con grado máximo $\Delta \ge 1$ y pesos no negativos, para **todo** desempate,

$$w(\text{goloso}) \;\ge\; \frac{1}{\Delta}\, w(\text{óptimo}).$$

*Demostración.* Sean $g_1, g_2, \dots$ los vértices que toma el goloso, en orden, y $R_i$ el conjunto de vivos que desaparecen en el paso $i$ (es decir, $g_i$ y sus vecinos vivos). Los $R_i$ particionan los vértices. Sea $O$ un óptimo. Todo vértice de $R_i$ estaba vivo cuando se tomó $g_i$ y por eso pesa a lo sumo $w(g_i)$. Además $O \cap R_i$ tiene a lo sumo $\Delta$ elementos: si $g_i \in O$, ningún vecino suyo está en $O$ y $O \cap R_i = \{g_i\}$ (un elemento, $\le \Delta$); si $g_i \notin O$, $O \cap R_i$ está contenido en los vecinos de $g_i$, que son a lo sumo $\Delta$. Entonces $w(O \cap R_i) \le \Delta \cdot w(g_i)$, y sumando sobre $i$ queda $w(O) \le \Delta \cdot w(\text{goloso})$. $\square$

Consecuencias:

- **Una familia cuya fracción tienda a 0 tiene que tener grado máximo no acotado.** Con grado $\le 3$, por ejemplo, el goloso nunca baja de $1/3$ del óptimo. Por eso (b) se resuelve con estrellas y no con árboles «delgados».
- **La estrella es lo peor posible.** En un árbol de $n$ vértices, $\Delta \le n - 1$, así que la fracción es al menos $1/(n - 1)$, y la estrella con centro $1 + \epsilon$ y hojas 1 se acerca a eso por arriba. Con pesos iguales y el desempate adverso (el centro primero) se alcanza exactamente: $1$ contra $m$ (`test_b_cota_un_sobre_delta_es_ajustada`).
- La cota no se viola. Se comprobó en **todos** los árboles de hasta 7 vértices con **todos** los pesos de $\{1, 2, 3\}$ y para **todo** desempate, y en 3000 árboles al azar de hasta 13 vértices con pesos de varias escalas (`test_b_cota_un_sobre_delta_exhaustiva`, `test_b_cota_un_sobre_delta_al_azar`).

![Fracción en estrellas](ejercicio-07-fig-familia.png)

*Figura 2. Fracción goloso/óptimo en la estrella con $m$ hojas, para tres pares de pesos, con ambos ejes en escala logarítmica. Los puntos son corridas reales del goloso. La línea de trazos es la cota $1/\Delta = 1/m$: ninguna familia con grado máximo $m$ puede quedar por debajo, y la de pesos $(101, 100)$ la acompaña casi pegada.*

## 3. (c) ¿Atrapan las estrellas a este goloso?

**Respuesta corta.** Sí. Y la razón por la que la respuesta es distinta a la del error plantado es que los dos algoritmos se equivocan en lugares distintos del árbol.

### 3.1 El experimento: las mismas baterías del libro

El capítulo 11, §3 y §5 prueba con cuatro formas de árbol (`azar`, `camino`, `estrella`, `altura 2`) y dos tipos de pesos (todos 1, o al azar entre 1 y 9), con 100 árboles de hasta 10 vértices cada una (semilla 11), y compara con la fuerza bruta. Aquí se regeneran **los mismos 800 árboles** y se mide el goloso sobre ellos.

La réplica es fiel: reproduce los números del propio libro. En el árbol de la §2 (semilla 24) el primer intento «un valor por vértice» da 28 contra el óptimo 35; la variante del §5 falla en 28 de 100 árboles al azar con pesos y en 0 en estrellas y en caminos sin pesos; y la recurrencia correcta no falla en ninguno de los 800 (`test_c_replica_del_libro`).

Árboles mal resueltos de cada 100:

| forma | pesos | variante del cap. 11 (§5) | goloso, menor índice | goloso, mayor índice | goloso, **algún** desempate | goloso, **todo** desempate |
|---|---|---:|---:|---:|---:|---:|
| azar | unos | 9 | 26 | 0 | 63 | 0 |
| azar | al azar | 28 | 25 | 24 | 30 | 20 |
| camino | unos | 0 | 0 | 0 | 72 | 0 |
| camino | al azar | 19 | 16 | 17 | 22 | 12 |
| **estrella** | unos | **0** | 86 | 0 | 86 | 0 |
| **estrella** | al azar | **0** | **27** | 13 | 27 | **13** |
| altura 2 | unos | 15 | 23 | 0 | 61 | 0 |
| altura 2 | al azar | 30 | 27 | 17 | 28 | 16 |

«Todo desempate» significa que falla aun con el mejor desempate posible. Para quitar del medio el problema de los empates, una segunda batería con pesos **todos distintos** (una permutación de $1..n$, semilla 12, 100 árboles por forma):

| forma | goloso | variante del cap. 11 |
|---|---:|---:|
| azar | 11 | 38 |
| camino | 16 | 20 |
| **estrella** | **10** | **0** |
| altura 2 | 14 | 27 |

(`test_c_baterias_del_goloso`, `test_c_baterias_con_pesos_distintos`.)

![Baterías](ejercicio-07-fig-baterias.png)

*Figura 3. Los mismos árboles del libro, resueltos por la variante con error del capítulo 11 (azul) y por el goloso (rojo y naranja). Izquierda, pesos entre 1 y 9: la estrella no atrapa a la variante (0 de 100) pero sí al goloso, incluso con el mejor desempate (naranja, 13 de 100). Derecha, pesos todos 1: el resultado del goloso depende del desempate (§3.5).*

### 3.2 Por qué la variante del capítulo 11 no ve la estrella

La variante cambia una sola línea: $\text{no}(v) = \sum_c \text{tom}(c)$ en vez de $\sum_c \max(\text{tom}(c), \text{no}(c))$. Es decir, «si no tomo $v$, tomo a todos sus hijos».

**Proposición.** La variante coincide con la recurrencia correcta en toda estrella enraizada en el centro.

*Demostración.* En una hoja, $\text{tom} = w$ y $\text{no} = 0$ en las dos versiones. En el centro, la variante da $\text{tom} = w_0 + 0$ y $\text{no} = \sum \text{tom}(\text{hoja}) = \sum w_\text{hoja}$; la correcta da $\text{tom} = w_0$ y $\text{no} = \sum \max(w, 0) = \sum w_\text{hoja}$. $\square$ (`test_c_variante_exacta_en_toda_estrella`: todas las estrellas de hasta 7 vértices con todos los pesos de 1 a 4.)

En general, yendo de las hojas hacia la raíz, la primera discrepancia entre las dos versiones ocurre en un vértice $v$ que tiene un hijo $c$ con $\text{no}(c) > \text{tom}(c)$ (y cuyos valores todavía coinciden en las dos versiones). Una hoja nunca lo cumple ($\text{no} = 0 < w$), así que $c$ tiene que tener hijos propios. **El error plantado necesita un vértice con un nieto**: es el caso «dejar fuera a un vértice y a su hijo para tomar algo más abajo». El árbol más chico donde se ve es el camino de 4 vértices, con cualquier raíz; por ejemplo con pesos $5, 1, 1, 5$ la variante da $6$ y el óptimo es $10$. Ningún árbol de hasta 3 vértices la atrapa (`test_c_arbol_mas_chico_donde_falla_la_variante`).

Una estrella enraizada en el centro tiene altura 1: no hay nada «más abajo». Por eso ninguna batería de estrellas puede atrapar esa variante, por más grande o más pesada que sea. (Con la raíz en una hoja la demostración de arriba ya no aplica, pero la misma prueba exhaustiva muestra que tampoco falla: ninguna estrella de hasta 6 vértices, con ninguna raíz y pesos de 1 a 4.)

### 3.3 Por qué el goloso sí falla en toda estrella

El goloso se equivoca un nivel más arriba: en la primera decisión. Toma un vértice por ser pesado, y borra a sus vecinos sin comparar cuánto pesan en conjunto. Eso falla en cuanto el centro es el más pesado pero menos que todas las hojas juntas, lo que ocurre en cualquier estrella con al menos 2 hojas y los pesos adecuados (el $(3, 2, \dots, 2)$ de (b)).

Lo que es más fuerte: **no hace falta una estrella.**

**Proposición.** Un árbol admite pesos positivos con los que el goloso falla (con todo desempate) si y solo si tiene al menos 3 vértices.

*Demostración.* ($\Leftarrow$) Un árbol con $n \ge 3$ vértices tiene un vértice $v$ con dos vecinos $u, x$, que no son adyacentes entre sí (un árbol no tiene triángulos). Entonces $A = \{v\}$ y $B = \{u, x\}$ rompen (I3): $A \cup \{u\}$ y $A \cup \{x\}$ no son independientes. Como los pesos del Teorema 2 valen 0 fuera de $A \cup B$ y aquí hacen falta positivos, se usa una variante: $3n$ en $v$, $2n$ en $u$ y en $x$, y $1$ en el resto. El vértice $v$ es el único máximo, así que el goloso lo toma con cualquier desempate, borra a $u$ y $x$, y suma a lo sumo $3n + (n - 3) < 4n$; pero $\{u, x\}$ pesa $4n$.
($\Rightarrow$) En $K_1$ no hay nada que decidir, y en $K_2$ el goloso toma el más pesado, que es el óptimo. $\square$

Dicho en términos del capítulo 10: los independientes de un grafo forman un matroide si y solo si cada componente conexa es completa (si lo es, los independientes son «a lo sumo uno por componente», un matroide de partición; si no, hay tres vértices $v, u, x$ con $u - v - x$ y $u, x$ no adyacentes, que es el par de arriba). Un árbol es completo únicamente con 1 o 2 vértices. Se comprobó con los 46 árboles de 3 a 8 vértices (uno por clase de isomorfismo) que ninguno es matroide, que todos contienen un par $(\{v\}, \{u, x\})$ que rompe (I3), y que los pesos de arriba hacen fallar al goloso en cada uno (`test_c_k1_y_k2_son_los_unicos_exactos`, `test_c_todo_arbol_de_3_o_mas_vertices_atrapa`).

### 3.4 Dónde se esconde cada fallo

| algoritmo equivocado | de dónde sale el fallo | entrada más chica que lo atrapa | ¿lo atrapa una estrella? |
|---|---|---|---|
| variante del cap. 11 §5 | un vértice con un **nieto** (altura $\ge 2$) | camino de 4 vértices, pesos $5, 1, 1, 5$ | **no** (0 de 100) |
| goloso «toma y borra» | un vértice con **dos vecinos** no adyacentes, o sea (I3) | camino de 3 vértices, pesos $2, 3, 2$ | **sí**, en toda estrella con $\ge 2$ hojas |

La moraleja es la del capítulo 11, §5: *una batería ve los casos en los que alguien pensó*. Las baterías de estrellas eran razonables para la variante del capítulo 11 porque cubrían la forma más simple, pero esa forma es justo la que su fallo no puede alcanzar. Para el goloso la elección correcta de entrada la **anuncia** la hipótesis del teorema que se viola: (I3) fallando en $A = \{v\}$, $B \subseteq N(v)$, es decir, un vértice con vecinos. Y esa configuración es una estrella.

### 3.5 Con pesos todos iguales, el goloso no está bien definido

Las filas «unos» de la tabla de la §3.1 muestran otra cosa: el resultado depende del desempate, y un desempate «por índice» da una impresión engañosa.

- **Estrellas, pesos 1.** Con el desempate por menor índice, el goloso toma la raíz (el índice 0), que es el centro, y falla en 86 de 100; con el desempate por mayor índice toma una hoja y no falla en ninguna. Sin ningún criterio explícito el resultado no tiene sentido.
- **Caminos, pesos 1.** Con **cualquiera** de los dos desempates por índice el goloso no falla en ninguno de los 100 caminos, pero con *algún* desempate falla en 72 de 100. No es casualidad: en la numeración del libro los índices recorren el camino de un extremo al otro, así que «menor índice» y «mayor índice» equivalen a «empezar por un extremo», que sirve. Con *algún* otro desempate (por ejemplo, empezar por un vértice interior) el goloso falla exactamente cuando $n = 3$ o $n \ge 5$: el camino de 4 vértices se salva porque cualquier primer vértice interior deja un vértice más para tomar (`test_c_el_desempate_por_indice_engana_en_caminos`). Esta es otra batería que daría una falsa tranquilidad.
- **El mejor desempate acierta siempre, con pesos iguales.** La columna «todo desempate» es 0 en las cuatro formas. La regla es *entre los vivos, tomar el de menor grado actual* (una hoja, o un vértice aislado). Es la regla clásica de «tomar una hoja»: si $\ell$ es una hoja con vecino $u$ y un óptimo $S$ no contiene a $\ell$, entonces contiene a $u$ (si no, $S \cup \{\ell\}$ sería mejor), y $S - u + \ell$ es independiente y de igual tamaño; así que algún óptimo contiene a $\ell$, y se sigue con el bosque que queda al borrar $\ell$ y $u$. Se comprobó en los 46 árboles de hasta 8 vértices y en 2000 árboles al azar de hasta 40 (`test_c_pesos_iguales_el_mejor_desempate_es_exacto`).

Por eso, con pesos iguales, la pregunta «¿atrapan las estrellas al goloso?» tiene respuesta «depende de cómo desempates». Con pesos **distintos**, o simplemente con pesos desiguales como los de (a) y (b), no depende de nada: el goloso falla con todo desempate.

Esto separa los pesos de (a) de los pesos «rotos» que ignoran el Teorema 2. Si se pusiera peso 1 en $A \cup B$ del camino de tres, el goloso acertaría con los dos desempates por índice (tomaría un extremo) y solo fallaría con el desempate adverso. Los pesos $a + 2$ y $a + 1$ de la construcción son los que cierran esa salida: la brecha de 1 aparece con todo desempate (`test_c_pesos_rotos_del_teorema_2`).

## 4. Resumen de lo comprobado por exhaustión

| qué | alcance | resultado |
|---|---|---|
| (I3) en el camino de 3 | los 7 pares $(A, B)$ con $\lvert A \rvert < \lvert B \rvert$ | falla en uno solo |
| región de fallo del camino de 3 | todos los pesos $x, y, z \in \{1..12\}$ | falla con todo desempate $\iff m < y < x + z$ |
| cota $1/\Delta$ | todos los árboles $\le 7$ vértices, pesos $\{1,2,3\}$, todo desempate | nunca violada |
| variante del §5 en estrellas | todas las estrellas $\le 7$ vértices, pesos $\{1..4\}$ | exacta |
| árboles de 3 a 8 vértices | los 46, uno por clase | ninguno es matroide; el goloso falla en todos |
| recurrencia del cap. 11 | árboles $\le 7$ vértices, pesos $\{1,2,3\}$, varias raíces | coincide con fuerza bruta |

## 5. Casos de prueba y cómo correrlos

```
python ejercicio_07.py            # el informe con todas las cuentas de arriba
python ejercicio_07_figuras.py    # regenera las tres figuras
python test_ejercicio_07.py       # 28 pruebas, sin dependencias (unos 10 segundos)
pytest test_ejercicio_07.py       # las mismas, con pytest
```

| parte | pruebas | qué respaldan |
|---|---|---|
| §0 | `test_arboles_no_isomorfos_conteo`, `test_goloso_equivale_al_del_capitulo_10`, `test_goloso_devuelve_independiente_y_maximal`, `test_sistema_de_independencia_I1_I2_en_todo_arbol`, `test_dp_del_capitulo_11_es_exacta` | el generador de árboles (1, 1, 1, 2, 3, 6, 11, 23), la equivalencia de las dos formulaciones, que el resultado es independiente y maximal, (I1) y (I2), y que la DP usada como oráculo es exacta |
| (a) | `test_a_independientes_del_camino`, `test_a_unico_par_que_rompe_I3`, `test_a_pesos_del_teorema_2`, `test_a_recurrencia_da_4_con_cualquier_raiz`, `test_a_falla_con_todo_desempate`, `test_a_region_de_fallo_en_el_camino_de_tres` | las tablas de la §1 |
| (b) | `test_b_estrellas_fraccion_exacta`, `test_b_fraccion_tan_chica_como_se_quiera`, `test_b_teorema_2_en_estrellas`, `test_b_cota_un_sobre_delta_exhaustiva`, `test_b_cota_un_sobre_delta_al_azar`, `test_b_cota_un_sobre_delta_es_ajustada` | la familia y la cota $1/\Delta$ |
| (c) | `test_c_replica_del_libro`, `test_c_variante_exacta_en_toda_estrella`, `test_c_arbol_mas_chico_donde_falla_la_variante`, `test_c_toda_estrella_atrapa_al_goloso`, `test_c_todo_arbol_de_3_o_mas_vertices_atrapa`, `test_c_k1_y_k2_son_los_unicos_exactos`, `test_c_baterias_del_goloso`, `test_c_baterias_con_pesos_distintos`, `test_c_pesos_iguales_el_mejor_desempate_es_exacto`, `test_c_el_desempate_por_indice_engana_en_caminos`, `test_c_pesos_rotos_del_teorema_2` | las baterías, la variante, los árboles pequeños y el desempate |

**¿Las pruebas de verdad detectan errores?** Una batería que nunca falla no prueba nada. Se plantaron seis errores, uno por vez, en una copia del código; los seis se detectan:

| error plantado | pruebas que fallan |
|---|---|
| el goloso toma el más **liviano** | 7 de 28 |
| el goloso no borra a los vecinos | 10 de 28 |
| la recurrencia con el error plantado del cap. 11, §5 | 4 de 28 |
| `extremos` explora un solo desempate | 6 de 28 |
| pesos del Teorema 2 con $a + 1$ en $A$ (en vez de $a + 2$) | 2 de 28 |
| (I3) comprueba $\lvert A \rvert \le \lvert B \rvert$ | 2 de 28 |

El tercero merece un comentario, porque es el del capítulo 11, §5. La primera versión de la suite lo detectaba con solo **2** pruebas: el camino de 3 vértices y las estrellas, que son las entradas de (a) y (b), no lo ven, y por eso no sirven para validar la recurrencia. Se agregó `test_dp_del_capitulo_11_es_exacta`, que la compara con la fuerza bruta en todos los árboles pequeños y con varias raíces, y `test_c_arbol_mas_chico_donde_falla_la_variante`; con ellas la detectan 4 pruebas. Es el mismo punto ciego que se estudia en (c), ahora en el propio código de pruebas.

<details>
<summary>Salida de <code>python ejercicio_07.py</code></summary>

```
== (a) El camino de tres vértices 0 - 1 - 2 ==
independientes: [[], [0], [1], [2], [0, 2]]
cumple (I1) y (I2): True
pares (A, B) con |A| < |B|, ambos independientes:
  A = []     B = [0]     e agregable: [0]
  A = []     B = [1]     e agregable: [1]
  A = []     B = [2]     e agregable: [2]
  A = []     B = [0, 2]  e agregable: [0, 2]
  A = [0]    B = [0, 2]  e agregable: [2]
  A = [1]    B = [0, 2]  e agregable: NINGUNO  <- falla (I3)
  A = [2]    B = [0, 2]  e agregable: [0]
par que rompe (I3): A = [1], B = [0, 2]; a = 1, b = 2, c = 0
pesos del Teorema 2: w = [2, 3, 2]
goloso: [1] con peso 3   (sobre todos los desempates: peor 3, mejor 3)
óptimo (fuerza bruta): 4;  a(a+2) = 3;  w(B) = 4;  w(B) - a(a+2) = 1 = c + 1 = 1
DP, raíz en un extremo: padre = [-1, 0, 1], w = [2, 3, 2]
   tom = [4, 3, 2]  no = [3, 2, 0]  -> max(tom[0], no[0]) = 4; conjunto [0, 2] (peso 4)
DP, raíz en el centro: padre = [-1, 0, 0], w = [3, 2, 2]
   tom = [3, 2, 2]  no = [4, 0, 0]  -> max(tom[0], no[0]) = 4; conjunto [1, 2] (peso 4)

== (a) Qué tanto pierde en el camino de tres vértices ==
pesos de las hojas x = z = 100; peso del centro y:  goloso(peor/mejor desempate) / óptimo
  y =  50: 200/200 = 1.000   200/200 = 1.000
  y =  90: 200/200 = 1.000   200/200 = 1.000
  y = 100: 100/200 = 0.500   200/200 = 1.000
  y = 101: 101/200 = 0.505   101/200 = 0.505
  y = 120: 120/200 = 0.600   120/200 = 0.600
  y = 150: 150/200 = 0.750   150/200 = 0.750
  y = 199: 199/200 = 0.995   199/200 = 0.995
  y = 200: 200/200 = 1.000   200/200 = 1.000
  y = 250: 250/250 = 1.000   250/250 = 1.000

== (b) Las estrellas ==
   m | (c,l)=(3,2) goloso/óptimo | (2,1) | (101,100) | cota 1/m
    2 | 3/4 = 0.7500 | 2/2 = 1.0000 | 101/200 = 0.5050 | 0.5000
    3 | 3/6 = 0.5000 | 2/3 = 0.6667 | 101/300 = 0.3367 | 0.3333
    4 | 3/8 = 0.3750 | 2/4 = 0.5000 | 101/400 = 0.2525 | 0.2500
    8 | 3/16 = 0.1875 | 2/8 = 0.2500 | 101/800 = 0.1263 | 0.1250
   16 | 3/32 = 0.0938 | 2/16 = 0.1250 | 101/1600 = 0.0631 | 0.0625
   64 | 3/128 = 0.0234 | 2/64 = 0.0312 | 101/6400 = 0.0158 | 0.0156
  256 | 3/512 = 0.0059 | 2/256 = 0.0078 | 101/25600 = 0.0039 | 0.0039
 1000 | 3/2000 = 0.0015 | 2/1000 = 0.0020 | 101/100000 = 0.0010 | 0.0010

== (c) Baterías del libro: fallos de 100 ==
forma     pesos    DP-error ind.menor ind.mayor algún des. todo des.
azar      unos            9        26         0         63         0
azar      al azar        28        25        24         30        20
camino    unos            0         0         0         72         0
camino    al azar        19        16        17         22        12
estrella  unos            0        86         0         86         0
estrella  al azar         0        27        13         27        13
altura 2  unos           15        23         0         61         0
altura 2  al azar        30        27        17         28        16

pesos todos distintos (sin empates):
  azar      goloso:  11 de 100    dp_con_error:  38 de 100
  camino    goloso:  16 de 100    dp_con_error:  20 de 100
  estrella  goloso:  10 de 100    dp_con_error:   0 de 100
  altura 2  goloso:  14 de 100    dp_con_error:  27 de 100
```

</details>

<details>
<summary>Salida de <code>python test_ejercicio_07.py</code></summary>

```
ok    test_a_falla_con_todo_desempate
ok    test_a_independientes_del_camino
ok    test_a_pesos_del_teorema_2
ok    test_a_recurrencia_da_4_con_cualquier_raiz
ok    test_a_region_de_fallo_en_el_camino_de_tres
ok    test_a_unico_par_que_rompe_I3
ok    test_arboles_no_isomorfos_conteo
ok    test_b_cota_un_sobre_delta_al_azar
ok    test_b_cota_un_sobre_delta_es_ajustada
ok    test_b_cota_un_sobre_delta_exhaustiva
ok    test_b_estrellas_fraccion_exacta
ok    test_b_fraccion_tan_chica_como_se_quiera
ok    test_b_teorema_2_en_estrellas
ok    test_c_arbol_mas_chico_donde_falla_la_variante
ok    test_c_baterias_con_pesos_distintos
ok    test_c_baterias_del_goloso
ok    test_c_el_desempate_por_indice_engana_en_caminos
ok    test_c_k1_y_k2_son_los_unicos_exactos
ok    test_c_pesos_iguales_el_mejor_desempate_es_exacto
ok    test_c_pesos_rotos_del_teorema_2
ok    test_c_replica_del_libro
ok    test_c_toda_estrella_atrapa_al_goloso
ok    test_c_todo_arbol_de_3_o_mas_vertices_atrapa
ok    test_c_variante_exacta_en_toda_estrella
ok    test_dp_del_capitulo_11_es_exacta
ok    test_goloso_devuelve_independiente_y_maximal
ok    test_goloso_equivale_al_del_capitulo_10
ok    test_sistema_de_independencia_I1_I2_en_todo_arbol

28 de 28 pruebas pasan
```

</details>

## 6. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-07.md` | este documento |
| `ejercicio_07.py` | árboles, el goloso con desempate controlado, `extremos`, la recurrencia y la variante del cap. 11, (I3) y los pesos del Teorema 2, las baterías del libro, el informe |
| `test_ejercicio_07.py` | los 28 casos de prueba |
| `ejercicio_07_figuras.py` | genera las figuras |
| `ejercicio-07-fig-camino.png` | Figura 1 |
| `ejercicio-07-fig-familia.png` | Figura 2 |
| `ejercicio-07-fig-baterias.png` | Figura 3 |
