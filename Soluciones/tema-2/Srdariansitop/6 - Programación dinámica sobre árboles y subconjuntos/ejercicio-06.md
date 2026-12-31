# Pregunta 6: 

**[cambio de hipótesis]** Ahora las aristas tienen longitudes positivas. (a) Calcula el diámetro (la mayor distancia entre dos vértices) con una DP de una sola pasada desde las hojas, y demuéstrala. (b) Calcula la **excentricidad** de cada vértice, la distancia al vértice más lejano, en $O(n)$ en total. En §7 restábamos el término de un hijo de una suma. Explica qué paso deja de valer cuando el agregado es un máximo, y qué hay que guardar en cada vértice para recuperar el $O(n)$.

---

## Modelo

Árbol $T$ con raíz 0 y $\text{padre}(v) < v$. Cada arista $c\,\text{padre}(c)$ tiene una longitud $\ell(c) > 0$, guardada en el hijo. $\text{dist}(u, v)$ es la suma de las longitudes del único camino entre $u$ y $v$. El **diámetro** es $\max_{u, v} \text{dist}(u, v)$, y la **excentricidad** de $v$ es $\text{exc}(v) = \max_u \text{dist}(v, u)$.

## (a) El diámetro en una sola pasada desde las hojas

**Estado.** Para cada $v$, la **altura** $\text{alt}(v) = \max_{u \in T_v} \text{dist}(v, u)$ es la rama más larga que baja desde $v$. La **rama por $c$** es $r(c) = \text{alt}(c) + \ell(c)$, el camino más largo que baja de $v$ entrando por su hijo $c$. Se llaman $m_1(v) \ge m_2(v)$ las dos mayores ramas de $v$, con 0 cuando no hay hijos suficientes, porque la rama vacía, que se queda en $v$, mide 0.

**Recurrencia.**

$$\text{alt}(v) = m_1(v), \qquad \text{diámetro} = \max_v \big(m_1(v) + m_2(v)\big).$$

Una sola pasada de $v = n - 1$ a $0$ calcula, para cada $v$, sus ramas a partir de las alturas de sus hijos, actualiza $m_1, m_2$ en $O(1)$ por hijo, y lleva el máximo de $m_1 + m_2$. El costo es $O(n)$.

**Teorema.** La pasada calcula el diámetro.

*Demostración.*

1. **$\text{alt}$ es correcta.** Por inducción sobre la altura. Un camino que baja desde $v$ es vacío o entra a un hijo $c$ y sigue bajando dentro de $T_c$. El más largo de los que entran por $c$ mide $\ell(c) + \text{alt}(c)$.
2. **Cota superior.** Sea $P$ un camino de $u$ a $u'$. Tiene un único vértice $v$ de menor profundidad, el ancestro común más bajo de $u$ y $u'$. Desde $v$, el camino baja hacia $u$ y hacia $u'$. Cada una de las dos mitades es vacía o entra a un hijo de $v$, y si entran las dos, lo hacen por hijos **distintos**: si fuera el mismo hijo $c$, el camino pasaría dos veces por $c$, o $v$ no sería el vértice más alto. Cada mitad que entra por $c$ mide a lo sumo $r(c)$. Entonces la longitud de $P$ es a lo sumo la suma de dos ramas de hijos distintos de $v$, o una sola, o 0, y eso es a lo sumo $m_1(v) + m_2(v)$.
3. **Alcanzabilidad.** Para el $v$ que realiza el máximo, se pegan las dos ramas más largas, que entran por hijos distintos o una es vacía. Se obtiene un camino simple de longitud $m_1(v) + m_2(v)$, porque las dos ramas viven en subárboles disjuntos. $\blacksquare$

Las longitudes positivas solo se usan para que las ramas vacías (0) no le ganen a ninguna real. Con longitudes negativas, el camino más largo podría no terminar en hojas, y el análisis de qué se pega tiene que cambiar.

**Ejemplo.** Con la forma de árbol del ejercicio 1 y longitudes $\ell = (2, 9, 3, 1, 4, 6, 2, 5)$ para las aristas de los vértices 1 a 8, el diámetro es 25. Lo realiza el vértice 0, con sus dos ramas $16$ (por 1, bajando hasta 8) y $9$ (por 2): el camino $2, 0, 1, 3, 5, 7, 8$. La fuerza bruta (distancias desde cada vértice) da lo mismo.

## (b) La excentricidad de cada vértice

Se re-enraiza como en §6–7. Por la arista $c$–$v$ **sube** $\text{alt}(c)$ y **baja**

$$\text{arriba}(c) = \max_{u \notin T_c} \text{dist}(c, u),$$

la distancia más larga desde $c$ saliendo por su padre. Entonces $\text{exc}(c) = \max(\text{alt}(c), \text{arriba}(c))$, porque todo camino desde $c$ baja por $T_c$ o sale por la arista hacia $v$. Para la raíz, $\text{arriba}(0) = 0$.

Un camino que sale de $c$ hacia $v$ recorre $\ell(c)$ y después, desde $v$, sigue hacia arriba (lo mejor es $\text{arriba}(v)$) o baja por **otro** hijo $c' \neq c$ (lo mejor es $r(c')$), o se queda en $v$. Por eso

$$\text{arriba}(c) = \ell(c) + \max\Big(\text{arriba}(v),\ \max_{c' \neq c} r(c'),\ 0\Big).$$

La demostración es la de §7 con máximos en lugar de sumas, por inducción sobre la profundidad. La parte nueva es calcular $\max_{c' \neq c} r(c')$ en $O(1)$.

**Qué paso deja de valer.** En §7, la suma sobre los hermanos se obtenía como (suma de todos los hijos) $-$ (término de $c$). Eso funciona porque la suma tiene inverso: de $s = a + b$ y $a$ se recupera $b = s - a$. **El máximo no tiene inverso.** Sabiendo $M = \max_{c'} r(c')$ y $r(c)$:

- si $r(c) < M$, el máximo sin $c$ sigue siendo $M$;
- pero si $r(c) = M$, el máximo sin $c$ puede ser cualquier valor $\le M$, y $M$ y $r(c)$ no dicen cuál.

"Restar" no tiene sentido, y la operación análoga, usar $M$ sin excluir a $c$, cuenta caminos que bajan desde $v$ **por el mismo $c$** del que se vino: un recorrido $c \to v \to c \to \cdots$ que repite la arista y no es un camino.

**Qué hay que guardar.** En cada vértice $v$ se guardan **las dos mayores ramas**, $m_1(v) \ge m_2(v)$, y **de qué hijo viene la mayor**, $\text{quien}(v)$. Entonces

$$\max_{c' \neq c} r(c') = \begin{cases} m_2(v) & \text{si } c = \text{quien}(v), \\ m_1(v) & \text{si no.} \end{cases}$$

Si $c$ no aporta la mayor, la mayor sigue estando. Si la aporta, la siguiente es la segunda: aunque haya empate en el primer puesto, $m_2(v) = m_1(v)$ y la respuesta sigue siendo correcta. Si $v$ tiene un solo hijo, $m_2(v) = 0$, la rama vacía. Con eso cada arista cuesta $O(1)$, y el total vuelve a ser $O(n)$: una pasada de hojas a raíz para $\text{alt}$, $m_1$, $m_2$ y $\text{quien}$, y una de raíz a hojas para $\text{arriba}$.

Esta es la versión mínima del truco de los prefijos y sufijos: para excluir un elemento de un máximo basta saber cuáles son los dos mayores, porque al quitar uno siempre queda el otro.

**Ejemplo.** En el árbol de (a):

| $v$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| $\text{alt}$ | 16 | 14 | 0 | 11 | 6 | 7 | 0 | 5 | 0 |
| $\text{arriba}$ | 0 | 11 | 25 | 14 | 15 | 18 | 21 | 20 | 25 |
| $\text{exc}$ | 16 | 14 | 25 | 14 | 15 | 18 | 21 | 20 | 25 |

Por ejemplo, el 1 es el hijo que da la mayor rama de 0 ($m_1(0) = 16$), así que $\text{arriba}(1) = 2 + \max(0, m_2(0)) = 2 + 9 = 11$. Si se usara $m_1(0) = 16$ sin excluir, saldría $\text{arriba}(1) = 18$, contando un "camino" $1 \to 0 \to 1 \to 3 \to \cdots$ que vuelve por la misma arista. Esa versión con error da valores equivocados en 7 de los 9 vértices, y falla en 381 de 400 árboles al azar. La máxima excentricidad es 25, el diámetro, como debe ser.

**Conclusión.** El diámetro sale de una sola pasada desde las hojas: cada camino tiene un vértice más alto, donde se pegan a lo sumo dos ramas por hijos distintos, así que basta llevar las dos mayores ramas de cada vértice. La excentricidad se re-enraiza bajando $\text{arriba}(c) = \ell(c) + \max(\text{arriba}(v), \text{mejor rama de } v \text{ que no sea la de } c)$. Como el máximo no se puede "restar", cada vértice guarda sus dos mejores ramas y el hijo de la mejor, y así el costo vuelve a ser $O(n)$.

## Código

`extra 06/generate.py` implementa `diametro` (una pasada), `excentricidades` (dos pasadas, con $m_1$, $m_2$ y $\text{quien}$) y la versión con error, que baja $m_1$ sin excluir al hijo. Compara con la fuerza bruta (distancias desde cada vértice) con `assert` en 400 árboles al azar de hasta 40 vértices, con longitudes de 1 a 20, y comprueba también que la máxima excentricidad es el diámetro. La salida queda en `salida.txt`.

**`fig1_diametro.png` ((a) diámetro).** El árbol con sus longitudes, la altura y las dos mayores ramas de cada vértice, y en rojo el camino del diámetro, que pasa por el vértice 0 con ramas 16 y 9.

**`fig2_excentricidades.png` ((b) excentricidades).** La excentricidad y el valor $\text{arriba}$ de cada vértice.

**`fig3_error.png` ((b) qué paso deja de valer).** La excentricidad correcta y la de la versión que no excluye la rama del hijo; las cruces marcan los vértices donde esa versión se equivoca.
