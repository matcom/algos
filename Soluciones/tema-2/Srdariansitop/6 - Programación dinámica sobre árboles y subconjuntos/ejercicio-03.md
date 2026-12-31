# Pregunta 3: 

**[demostración]** Demuestra que, sin pesos, la regla del ejercicio 2 encuentra un conjunto independiente máximo en cualquier árbol (en cualquier bosque, de hecho). Usa un argumento de intercambio como los del capítulo 9: muestra que alguna solución óptima contiene a la hoja elegida.

---

## Modelo

$F$ es un bosque, es decir, un grafo sin ciclos, no necesariamente conexo. Sin pesos, se busca un conjunto independiente de tamaño máximo, cuyo tamaño se escribe $\alpha(F)$. La regla del ejercicio 2: mientras queden vértices, se elige una **hoja** $\ell$ (grado a lo sumo 1 en lo que queda), se agrega al conjunto, y se borran $\ell$ y su vecino $u$ si lo tiene. Para un conjunto de vértices $X$, $F - X$ es el bosque que queda al borrarlos.

**Dos hechos sobre bosques.**
1. **Todo bosque no vacío tiene una hoja.** En un componente con una sola arista o ninguna es inmediato. Si no, un camino más largo dentro del componente termina en un vértice cuyo único vecino es el anterior del camino: si tuviera otro vecino fuera del camino, el camino se alargaría, y si lo tuviera dentro del camino, habría un ciclo.
2. **Borrar vértices de un bosque deja un bosque.** Un subgrafo de un grafo sin ciclos no tiene ciclos.

Por los dos hechos, la regla siempre puede dar un paso mientras queden vértices, y termina porque cada paso borra al menos un vértice. Lo que devuelve es independiente, porque al tomar $\ell$ se borra su único vecino, y los vértices que se toman después están en lo que queda.

## Alguna solución óptima contiene a la hoja elegida

**Lema (intercambio).** Sea $\ell$ una hoja de $F$. Entonces hay un conjunto independiente de tamaño máximo que contiene a $\ell$.

*Demostración.* Sea $S$ un independiente de tamaño máximo.

- **Si $\ell \in S$**, no hay nada que hacer.
- **Si $\ell \notin S$ y $\ell$ está aislada**, entonces $S \cup \{\ell\}$ es independiente y más grande, lo que es imposible. Este caso no ocurre.
- **Si $\ell \notin S$ y $\ell$ tiene un vecino $u$:**
  - Si $u \notin S$, entonces $S \cup \{\ell\}$ es independiente, porque el único vecino de $\ell$ no está en $S$, y es más grande que $S$. Esto es imposible.
  - Así que $u \in S$. Sea $S' = (S \setminus \{u\}) \cup \{\ell\}$. Es independiente: el único vecino de $\ell$ es $u$, que ya no está, y los demás pares ya eran no adyacentes en $S$. Además, $|S'| = |S|$.

En todos los casos posibles hay un óptimo que contiene a $\ell$. $\square$

Es el mismo esquema que los intercambios del capítulo 9: tomar un óptimo cualquiera y transformarlo, sin perder calidad, en uno que coincide con la primera decisión del goloso.

## La regla es óptima en cualquier bosque

**Lema (subestructura).** Sea $\ell$ una hoja de $F$ y $N = \{\ell\} \cup \{\text{vecino de } \ell\}$ (solo $\{\ell\}$ si está aislada). Entonces $\alpha(F) = 1 + \alpha(F - N)$.

*Demostración.*
- ($\ge$) Si $I$ es independiente en $F - N$, entonces $I \cup \{\ell\}$ es independiente en $F$: los vértices de $I$ no son $\ell$ ni su vecino, y $\ell$ no tiene otros vecinos.
- ($\le$) Por el intercambio, hay un óptimo $S$ con $\ell \in S$. Entonces el vecino de $\ell$ no está en $S$, así que $S \setminus \{\ell\} \subseteq V(F - N)$. Además es independiente, y por lo tanto $\alpha(F - N) \ge |S| - 1 = \alpha(F) - 1$. $\square$

**Teorema.** Para cualquier bosque $F$ y cualquier forma de elegir las hojas, la regla devuelve un conjunto independiente de tamaño $\alpha(F)$.

*Demostración.* Por inducción sobre el número de vértices. Si $F$ es vacío, la regla devuelve $\emptyset$ y $\alpha = 0$. Si no, la regla elige alguna hoja $\ell$, la toma, y sigue sobre $F - N$, que es un bosque con menos vértices (hecho 2). Por hipótesis de inducción, ahí obtiene $\alpha(F - N)$ vértices, **sea cual sea la elección que haga después**. En total, $1 + \alpha(F - N) = \alpha(F)$ por el lema de subestructura. $\blacksquare$

La hipótesis "en cualquier bosque" es justamente la que hace funcionar la inducción: aunque se empiece con un árbol, después de borrar $\ell$ y su vecino queda en general un bosque.

**Por qué falla con pesos.** En el caso $u \in S$ del intercambio se cambia $u$ por $\ell$, y sin pesos eso no pierde nada. Con pesos, $S'$ pesa $w(S) - w(u) + w(\ell)$, que es menor si $w(u) > w(\ell)$. Es exactamente lo que pasa en el camino $1, 3, 1$ del ejercicio 2.

**Ejemplo (figura 2).** En un árbol de 8 vértices, una ejecución toma las hojas 3, 4, 6, 7 y 0, en ese orden, y obtiene 5 vértices, que es el máximo por fuerza bruta.

**Conclusión.** Si un óptimo no tiene a la hoja $\ell$, tiene que tener a su único vecino $u$ (si no, se podría agregar $\ell$), y cambiar $u$ por $\ell$ da otro óptimo. Entonces tomar $\ell$ y borrar su vecino deja un bosque cuyo óptimo es exactamente uno menos, y por inducción la regla es óptima en cualquier bosque, con cualquier elección de hojas.

## Código

`extra 03/generate.py` calcula, con memoización sobre el conjunto de vértices vivos, todos los tamaños que puede obtener la regla, y los compara con $\alpha$ por fuerza bruta. Comprueba con `assert`:

- que en todos los árboles de hasta 7 vértices (874 vectores de padres con $\text{padre}(i) < i$), **toda** elección de hojas da $\alpha$;
- lo mismo en 500 bosques al azar de hasta 12 vértices;
- que en 4397 pares (óptimo, hoja) de árboles al azar, el intercambio del lema produce un óptimo con la hoja, y que nunca falta a la vez la hoja y su vecino.

La salida queda en `salida.txt`.

**`fig1_intercambio.png` (Alguna solución óptima contiene a la hoja).** En el camino $0 - 1 - 2 - 3$, con la hoja $\ell = 0$ y su vecino $u = 1$: el caso en que el óptimo ya contiene a $\ell$, el caso en que contiene a $u$, y el óptimo que se obtiene al cambiar $u$ por $\ell$.

**`fig2_una_ejecucion.png` (ejemplo).** Una ejecución de la regla paso a paso: en naranja la hoja tomada, en rojo el vecino borrado, y en blanco lo ya borrado.

**`fig3_comprobaciones.png` (comprobación).** La tabla de comprobaciones del script. Respalda la demostración, pero no la sustituye.
