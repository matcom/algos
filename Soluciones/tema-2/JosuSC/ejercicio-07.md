# Ejercicio 7: Un goloso para el conjunto independiente en un árbol

> **Enunciado.** **[entrada que rompe]** (capítulos 10 y 11) Para el conjunto independiente de peso máximo en un árbol se propone el goloso "toma el vértice de mayor peso, borra a sus vecinos y repite". (a) En un camino de tres vértices, encuentra los conjuntos $A$ y $B$ donde falla (I3), construye los pesos del Teorema 2 del capítulo 10, y compara lo que da el goloso con lo que da la recurrencia del capítulo 11, §3. (b) Construye una familia de árboles donde el goloso obtiene una fracción del óptimo tan chica como se quiera. (c) Las estrellas no atraparon el error plantado del capítulo 11, §5. ¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?

## 1. El goloso es el del capítulo 10

Los conjuntos independientes de un árbol (sin dos vecinos) forman un sistema de independencia: el vacío no tiene vecinos, y quitar vértices no crea vecinos. El goloso del enunciado es **el goloso genérico del capítulo 10, §1** sobre ese sistema: recorrer los vértices por peso decreciente y tomar cada uno si ningún vecino ya fue tomado.

*Por qué son el mismo.* En cada momento, los vértices "vivos" del goloso que borra son exactamente los que todavía no se tomaron y no tienen ningún vecino tomado. El vivo de mayor peso es, entonces, el siguiente vértice de la lista ordenada que se puede agregar al conjunto sin romper la independencia. Con el mismo desempate (aquí, el menor índice primero), los dos toman los mismos vértices. La prueba lo comprueba en 3 000 árboles.

Eso importa porque el Teorema 2 del capítulo 10 habla de ese goloso: si el sistema no es un matroide, hay pesos que lo rompen.

## 2. (a) El camino de tres vértices

Sea el camino $a - b - c$. Sus conjuntos independientes son $\emptyset$, $\{a\}$, $\{b\}$, $\{c\}$ y $\{a, c\}$.

**(I3) falla** con $A = \{b\}$ y $B = \{a, c\}$: los dos son independientes, $|A| = 1 < 2 = |B|$, y los dos elementos de $B \setminus A$ son vecinos de $b$, así que ni $\{a, b\}$ ni $\{b, c\}$ son independientes.

**Los pesos del Teorema 2**, con $a = |A| = 1$: los elementos de $A$ pesan $a + 2 = 3$, los de $B \setminus A$ pesan $a + 1 = 2$, y no hay más:
$$w(a) = 2, \qquad w(b) = 3, \qquad w(c) = 2.$$

**El goloso** toma $b$ (el de mayor peso), borra a $a$ y a $c$, y termina con **3**.

**La recurrencia del capítulo 11, §3**, con el camino enraizado en $a$ ($c$ es hijo de $b$ y $b$ hijo de $a$), de las hojas a la raíz:

| vértice | $w$ | $\text{tom}(v) = w(v) + \sum \text{no}(\text{hijo})$ | $\text{no}(v) = \sum \max(\text{tom}, \text{no})(\text{hijo})$ |
|---|---|---|---|
| $c$ (hoja) | 2 | $2$ | $0$ |
| $b$ | 3 | $3 + \text{no}(c) = 3$ | $\max(2, 0) = 2$ |
| $a$ (raíz) | 2 | $2 + \text{no}(b) = 4$ | $\max(3, 2) = 3$ |

La respuesta es $\max(\text{tom}(a), \text{no}(a)) = \max(4, 3) = 4$: **4**, con el conjunto $\{a, c\}$. El goloso pierde por 1, exactamente lo que el Teorema 2 garantiza: $w(B) - a(a+2) = 4 - 3 = c + 1 = 1$ con $c = |A \cap B| = 0$.

La recurrencia acierta donde el goloso falla porque **no decide**: el estado $(v, \text{tomado o no})$ guarda las dos opciones de cada subárbol, y la de $b$ sin tomar (que deja libres a $a$ y a $c$) sobrevive hasta la raíz.

![El camino de tres vértices](Ilustraciones/ejercicio-07-camino.png)

## 3. (b) Una familia donde el goloso obtiene tan poco como se quiera

**Estrellas.** Sea $S_k$ la estrella con un centro de peso 2 y $k \ge 3$ hojas de peso 1. El goloso toma el centro, que es el más pesado, y borra las $k$ hojas: obtiene **2**. El óptimo toma las $k$ hojas: **$k$**. La razón es
$$\frac{w(\text{goloso})}{w(\text{óptimo})} = \frac{2}{k} \xrightarrow[k \to \infty]{} 0,$$
y para cada $\varepsilon > 0$ basta $k > 2/\varepsilon$. Medido: $2/5$, $1/5$, $1/50$ y $1/500$ con $k = 5, 10, 100, 1\,000$.

**Por qué la familia necesita grado grande.** Si el árbol tiene grado máximo $\Delta$, el goloso obtiene al menos $1/\Delta$ del óptimo:

*Demostración.* Sea $G$ el conjunto del goloso y $O$ uno óptimo. A cada $u \in O$ le asignamos un vértice de $G$: él mismo si $u \in G$; si no, el vecino $v \in G$ cuya elección borró a $u$, que se tomó antes que $u$ y por lo tanto pesa $w(v) \ge w(u)$. Un $v \in G \cap O$ recibe solo a sí mismo, porque sus vecinos no están en $O$. Un $v \in G \setminus O$ recibe a lo sumo a sus $\deg(v) \le \Delta$ vecinos, cada uno de peso a lo sumo $w(v)$. Entonces $w(O) \le \sum_{v \in G} \Delta\, w(v) = \Delta\, w(G)$ (si $\Delta \ge 1$). $\square$

En un camino ($\Delta = 2$) el goloso nunca baja de la mitad, y por eso la familia de (b) no puede ser de caminos. La cota es ajustada: con el centro de peso $1 + \varepsilon$ y $k$ hojas de peso 1, la razón es $(1 + \varepsilon)/k$, que se acerca a $1/\Delta$. La prueba verifica la cota en 3 000 árboles al azar y el ajuste con $\varepsilon = 1/1000$.

![Estrellas](Ilustraciones/ejercicio-07-estrellas.png)

## 4. (c) ¿Las estrellas atrapan a este goloso?

**Sí, y a menudo.** En una estrella el goloso falla **exactamente** cuando el centro es el primero que examina (es el más pesado, o empata y el desempate lo elige) y las hojas suman más que él: toma el centro y pierde todas las hojas. Si algún vértice es más pesado que el centro, es una hoja; al tomarla se borra el centro, y después el goloso toma todas las hojas, que es óptimo porque suman al menos lo que pesa esa hoja, que supera al centro. La prueba verifica esta caracterización en todas las estrellas de hasta 7 hojas con pesos de 1 a 4.

Las ocho baterías del capítulo 11, §3, con las mismas semillas (100 árboles de hasta 10 vértices cada una):

| batería | error plantado de la §5 | este goloso |
|---|---|---|
| al azar, pesos 1 | 9 | 26 |
| al azar, pesos al azar | 28 | 25 |
| camino, pesos 1 | **0** | **0** |
| camino, pesos al azar | 19 | 16 |
| estrella, pesos 1 | **0** | **86** |
| estrella, pesos al azar | **0** | **27** |
| altura 2, pesos 1 | 15 | 23 |
| altura 2, pesos al azar | 30 | 27 |

La columna del error plantado reproduce la del capítulo 11 (28 de 100 en árboles al azar con pesos; 0 en estrellas y en caminos sin pesos). Las estrellas atrapan al goloso en las dos clases de pesos: con pesos 1 el centro empata con las hojas y, como tiene índice 0, el desempate lo toma primero en toda estrella de al menos 2 hojas.

**Por qué la respuesta es distinta.** Los dos errores necesitan estructuras distintas para manifestarse, y la estrella tiene una y no la otra.

- **El error plantado** ($\text{no}(v) = \sum \text{tom}(c)$) solo pierde cuando el óptimo deja fuera **a un vértice y a su hijo a la vez**, para tomar algo más abajo: le falta un caso a la cota superior de $\text{no}(v)$ (capítulo 11, §5). Eso pide profundidad al menos 2 debajo del vértice que se deja fuera. En una estrella las únicas opciones que importan son "el centro" o "todas las hojas", y la variante compara exactamente esas dos.
- **El goloso** pierde cuando **un vértice pesado bloquea a vecinos que juntos pesan más**. No le hace falta profundidad: le hace falta grado. La estrella es la forma más pura de ese patrón, y es justamente la familia de (b).

Los caminos sin pesos no atrapan a ninguno de los dos, por razones distintas: la variante solo sabe alternar, que es óptimo en un camino sin pesos; el goloso con desempate por menor índice toma $0, 2, 4, \dots$, que también es alternar. Con otro desempate (por ejemplo, tomar primero el vértice del medio en un camino de 3) el goloso sí fallaría allí.

La lección es la del capítulo 11, §5, leída al revés: una batería ve los casos que alguien pensó, y cada algoritmo equivocado se equivoca con su propia estructura. La demostración de la recurrencia dice qué caso le falta a la variante ("contiene o no contiene a $c_i$"); la de Rado-Edmonds dice qué le falta al goloso: el intercambio (I3), que se rompe con un vértice contra dos vecinos no adyacentes, y eso es una estrella de dos hojas.

## 5. Comprobación con código

`pruebas/prueba_ejercicio_07.py` (biblioteca estándar, 2 s):

| Comprobación | Resultado |
|---|---|
| goloso "borrar vecinos" = goloso genérico del capítulo 10 | 3 000 árboles |
| (a) $A = \{b\}$, $B = \{a, c\}$ | (I3) falla |
| (a) pesos $(2, 3, 2)$ | goloso 3; recurrencia (tabla de arriba) 4 |
| (b) estrella con centro 2 | razones $2/k$ hasta $1/500$ |
| (b) cota $1/\Delta$ | en 3 000 árboles; centro $1 + \varepsilon$ la alcanza |
| (c) baterías del capítulo 11, §3 | la tabla de arriba |
| (c) caracterización en estrellas | todas las estrellas de hasta 7 hojas con pesos en $\{1, \dots, 4\}$ |

## 6. Resumen

| Pregunta | Respuesta |
|---|---|
| (a) | $A = \{b\}$, $B = \{a, c\}$; pesos $w(a) = w(c) = 2$, $w(b) = 3$; el goloso da 3 y la recurrencia $\max(\text{tom}(a), \text{no}(a)) = \max(4, 3) = 4$. |
| (b) | Estrella con centro de peso 2 y $k$ hojas de peso 1: razón $2/k \to 0$. Hace falta grado grande: el goloso garantiza $1/\Delta$, ajustado. |
| (c) | Sí: en una estrella el goloso falla cuando el centro va primero y las hojas suman más (86 y 27 de 100 en las baterías). El error de la §5 necesita profundidad; el goloso, grado. |
