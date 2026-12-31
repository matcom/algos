# Pregunta 5: 

**[modelar]** En un árbol sin pesos, calcula para cada vértice $v$ la suma de las distancias de $v$ a todos los demás, en $O(n)$ en total. Di qué sube y qué baja por cada arista, y por qué la fórmula del re-enraizamiento no necesita restar nada que no se pueda restar.

---

## Modelo

Árbol $T$ de $n$ vértices sin pesos, con raíz 0 y $\text{padre}(v) < v$. La distancia $\text{dist}(u, v)$ es el número de aristas del único camino entre $u$ y $v$. Se quiere $\text{suma}(v) = \sum_{u} \text{dist}(v, u)$ para **todo** $v$. Un BFS desde cada vértice cuesta $n \cdot O(n) = O(n^2)$.

## Lo que sube: tamaño y suma hacia abajo

Para cada $v$, sean $\text{tam}(v) = |T_v|$ y $\text{abajo}(v) = \sum_{u \in T_v} \text{dist}(v, u)$. Entonces

$$\text{tam}(v) = 1 + \sum_c \text{tam}(c), \qquad \text{abajo}(v) = \sum_c \big(\text{abajo}(c) + \text{tam}(c)\big).$$

*Demostración.* $T_v$ es $v$ más los subárboles $T_c$ de sus hijos, que son disjuntos. Para $u \in T_c$, el camino de $v$ a $u$ pasa por $c$, así que $\text{dist}(v, u) = 1 + \text{dist}(c, u)$. Sumando sobre $u \in T_c$, se obtiene $\text{abajo}(c) + \text{tam}(c)$. El propio $v$ aporta 0. $\square$

Por la arista $c$–$v$ **sube el par $(\text{tam}(c), \text{abajo}(c))$**. Un solo número no alcanza: $\text{abajo}(c)$ dice cuánto suman las distancias desde $c$, pero al subir a $v$ cada una crece en 1, y para saber cuánto crece la suma hay que saber cuántos vértices hay. Es la misma lección que §2: el estado es lo que la parte le tiene que contar al resto.

La raíz ya está resuelta: $\text{suma}(0) = \text{abajo}(0)$.

## Lo que baja: el tamaño y la suma del resto del árbol

Sea $A_c$ el árbol sin $T_c$, enraizado en $v = \text{padre}(c)$, como en §6. Tiene $n - \text{tam}(c)$ vértices. Sea $\text{arriba}(c) = \sum_{u \notin T_c} \text{dist}(v, u)$, la suma de distancias desde $v$ dentro de $A_c$. Por la arista **baja el par $(n - \text{tam}(c), \text{arriba}(c))$**, y con los dos pares,

$$\text{suma}(c) = \text{abajo}(c) + \text{arriba}(c) + \big(n - \text{tam}(c)\big),$$

porque para $u \notin T_c$ el camino de $c$ a $u$ pasa por $v$, y $\text{dist}(c, u) = 1 + \text{dist}(v, u)$. El valor que baja se obtiene **restando** de la suma de $v$ lo que aporta $T_c$:

$$\text{arriba}(c) = \text{suma}(v) - \big(\text{abajo}(c) + \text{tam}(c)\big).$$

*Demostración.* $\text{suma}(v)$ suma las distancias desde $v$ a todos los vértices. Los de $T_c$ aportan exactamente $\text{abajo}(c) + \text{tam}(c)$ (lo mismo que en la fórmula que sube), y el resto es $\text{arriba}(c)$. $\square$

Juntando las dos fórmulas sale una más corta:

$$\text{suma}(c) = \text{suma}(v) + n - 2\,\text{tam}(c).$$

Al pasar de $v$ a $c$, los $\text{tam}(c)$ vértices de $T_c$ quedan un paso más cerca y los otros $n - \text{tam}(c)$, un paso más lejos.

**Algoritmo.** Una pasada de hojas a raíz calcula $\text{tam}$ y $\text{abajo}$. Una pasada de raíz a hojas calcula $\text{suma}(c)$ a partir de $\text{suma}(\text{padre}(c))$. Cada arista cuesta $O(1)$ en cada pasada, así que el total es $O(n)$.

**Ejemplo.** En el árbol del ejercicio 1, con $n = 9$:

| $v$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| $\text{tam}$ | 9 | 7 | 1 | 4 | 2 | 3 | 1 | 2 | 1 |
| $\text{abajo}$ | 21 | 13 | 0 | 6 | 1 | 3 | 0 | 1 | 0 |
| $\text{arriba}$ | — | 1 | 20 | 6 | 13 | 11 | 20 | 17 | 24 |
| $\text{suma}$ | 21 | 16 | 28 | 17 | 21 | 20 | 28 | 25 | 32 |

Por ejemplo, en la arista $1$–$3$: $\text{arriba}(3) = 16 - (6 + 4) = 6$ y $\text{suma}(3) = 6 + 6 + 5 = 17 = 16 + 9 - 2 \cdot 4$. Los valores coinciden con un BFS desde cada vértice.

## Por qué no hace falta restar nada que no se pueda restar

En §7, el valor que baja a $c$ se arma con lo que aportan **los otros hijos de $v$** y el resto del árbol. Para no pagar el grado de $v$ por cada hijo, se calcula el agregado de todos los hijos una sola vez y se le **quita** el término de $c$. Eso exige que el agregado tenga inverso. La suma de números enteros lo tiene: si $s = a + b$, entonces $b = s - a$. Un máximo no lo tiene: de $\max(a, b)$ y de $a$ no se recupera $b$.

Aquí todo lo que se agrega son **sumas**:

- $\text{suma}(v)$ es la suma de las aportaciones de cada subárbol de $v$, incluido el de arriba;
- la aportación de $T_c$, $\text{abajo}(c) + \text{tam}(c)$, es exactamente uno de los sumandos de $\text{suma}(v)$, y se calcula a partir de lo que subió por la arista;
- restarla deja la suma de todos los demás sumandos, que es justamente $\text{arriba}(c)$.

Lo que se resta es un término que se sumó, conocido exactamente y separado de los demás, y se resta de una suma: no hay que deshacer ningún máximo ni recuperar información perdida. Incluso se puede evitar restar del todo, guardando aparte las sumas de los otros hijos, pero no hace falta. La forma $\text{suma}(c) = \text{suma}(v) + n - 2\,\text{tam}(c)$ hace visible que solo intervienen sumas y conteos. El ejercicio 6 es el caso contrario: allí el agregado es un máximo, y restar deja de tener sentido.

**Costo medido.** En árboles al azar, al duplicar $n$ de 500 a 4000, el BFS desde cada vértice multiplica su tiempo por entre 4,0 y 4,3, como predice $O(n^2)$. El re-enraizado lo multiplica por entre 1,9 y 2,1, como predice $O(n)$. Con $n = 4000$ son 3,782 s contra 0,00249 s. Los tiempos son de una corrida en esta máquina y cambian de una corrida a otra; los de arriba son los de `salida.txt`.

**Conclusión.** Por cada arista sube $(\text{tam}(c), \text{abajo}(c))$ y baja $(n - \text{tam}(c), \text{arriba}(c))$, y $\text{suma}(c) = \text{suma}(v) + n - 2\,\text{tam}(c)$. Todo se calcula en dos pasadas, en $O(n)$. La resta de §7 es válida porque el agregado es una suma, y lo que se resta es exactamente el sumando que aportó el subárbol del hijo.

## Código

`extra 05/generate.py` usa `hijos_de` y `segundos` del capítulo. `suma_distancias` hace las dos pasadas y comprueba en cada arista, con `assert`, que las dos fórmulas de $\text{suma}(c)$ coinciden. También compara con un BFS desde cada vértice en 300 árboles al azar de hasta 60 vértices, y mide las dos versiones. La salida queda en `salida.txt`.

**`fig1_sumas.png` (ejemplo).** El árbol del ejercicio 1 con $\text{suma}(v)$ en negro, y $\text{tam}$ y $\text{abajo}$ en azul al lado de cada vértice.

**`fig2_sube_y_baja.png` (Lo que sube y lo que baja).** La arista $1$–$3$: en azul el par que sube, en ocre el par que baja, y las dos cuentas que los combinan.

**`fig3_tiempos.png` (Costo medido).** Los tiempos de las dos versiones en escala log-log. Respalda el análisis, pero no lo sustituye.
