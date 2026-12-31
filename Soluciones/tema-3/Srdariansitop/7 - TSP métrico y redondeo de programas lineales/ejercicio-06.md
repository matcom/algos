# Pregunta 6: 

★ Sea $x$ una solución factible de la relajación de vertex cover que **no** tiene todas sus coordenadas en $\{0, 1/2, 1\}$. Construye dos soluciones factibles $x^+ \ne x^-$ con $x = (x^+ + x^-)/2$, moviendo en $+\varepsilon$ las coordenadas que están en $(0, 1/2)$ y en $-\varepsilon$ las que están en $(1/2, 1)$, y al revés. Deduce que todo vértice del poliedro tiene coordenadas en $\{0, 1/2, 1\}$, y que la relajación tiene un óptimo con esos valores.

---

## Notación

El poliedro de la relajación de vertex cover de $G = (V, E)$, con $|V| = n$, es

$$Q = \{\, x \in \mathbb{R}^n : x_u + x_v \ge 1 \ \forall \{u, v\} \in E,\ \ 0 \le x_v \le 1 \ \forall v \,\}.$$

Un punto $x$ es **semientero** si todas sus coordenadas están en $\{0, \tfrac12, 1\}$. Para un $x \in Q$, sean

$$V^- = \{\, v : 0 < x_v < \tfrac12 \,\}, \qquad V^+ = \{\, v : \tfrac12 < x_v < 1 \,\}.$$

Si $x$ no es semientero, $V^- \cup V^+ \ne \varnothing$.

## La construcción de $x^+$ y $x^-$

Sea $x \in Q$ no semientero. Elegimos

$$\varepsilon = \min\Bigl(\ \bigl\{\min(x_v, \tfrac12 - x_v) : v \in V^-\bigr\} \cup \bigl\{\min(x_v - \tfrac12, 1 - x_v) : v \in V^+\bigr\} \cup \bigl\{\tfrac12(x_u + x_v - 1) : \{u,v\} \in E,\ x_u + x_v > 1\bigr\}\ \Bigr).$$

Es un mínimo de un conjunto finito y no vacío de números positivos, así que $\varepsilon > 0$. Definimos

$$x^+_v = \begin{cases} x_v + \varepsilon & v \in V^- \\ x_v - \varepsilon & v \in V^+ \\ x_v & \text{si no} \end{cases} \qquad\quad x^-_v = \begin{cases} x_v - \varepsilon & v \in V^- \\ x_v + \varepsilon & v \in V^+ \\ x_v & \text{si no.} \end{cases}$$

Por construcción, $x = \tfrac12(x^+ + x^-)$, y $x^+ \ne x^-$, porque difieren en $2\varepsilon$ en cada coordenada de $V^- \cup V^+$, que no es vacío.

**Lema A.** $x^+$ y $x^-$ están en $Q$.

**Demostración.** Lo hacemos para $x^+$. Para $x^-$ el argumento es igual, intercambiando los papeles de $+\varepsilon$ y $-\varepsilon$.

*Cotas $0 \le x^+_v \le 1$.* Si $v \in V^-$, entonces $\varepsilon \le \tfrac12 - x_v$, y $x^+_v = x_v + \varepsilon \le \tfrac12 \le 1$. Además, $x^+_v > x_v > 0$. Si $v \in V^+$, entonces $\varepsilon \le x_v - \tfrac12$, y $x^+_v \ge \tfrac12 \ge 0$, con $x^+_v < x_v < 1$. Las demás coordenadas no cambian. Para $x^-$ se usan las otras dos cotas, $\varepsilon \le x_v$ en $V^-$ y $\varepsilon \le 1 - x_v$ en $V^+$.

*Aristas.* Sea $\{u, v\} \in E$, que cumple $x_u + x_v \ge 1$. Hay dos casos.

- **Ajustada, $x_u + x_v = 1$.** Si $x_u \in V^-$, entonces $x_v = 1 - x_u \in (\tfrac12, 1)$, así que $v \in V^+$. En $x^+$, $u$ sube $\varepsilon$ y $v$ baja $\varepsilon$, y la suma sigue siendo 1. Si $u \in V^+$, es el caso simétrico. Si $x_u \in \{0, \tfrac12, 1\}$, entonces $x_v = 1 - x_u \in \{1, \tfrac12, 0\}$, y ninguno de los dos se mueve. En todos los casos la suma sigue valiendo exactamente 1.
- **Con holgura, $x_u + x_v > 1$.** Cada coordenada se mueve a lo sumo $\varepsilon$, así que la suma baja a lo sumo $2\varepsilon \le x_u + x_v - 1$, por la elección de $\varepsilon$, y sigue siendo al menos 1. $\square$

Este es el corazón del ejercicio: en una arista ajustada que no es semientera, los dos extremos están en lados opuestos de $\tfrac12$, y el movimiento $\pm\varepsilon$ los desplaza en sentidos contrarios a lo largo de $x_u + x_v = 1$.

## Los vértices son semienteros

El capítulo define un vértice de $Q$ como un punto de $Q$ donde se cumplen con igualdad $n$ restricciones linealmente independientes.

**Lema B.** Si $x$ es un vértice de $Q$, no existen $y \ne z$ en $Q$ con $x = \tfrac12(y + z)$.

**Demostración.** Sean $a_1 \cdot x \ge r_1, \dots, a_n \cdot x \ge r_n$ las $n$ restricciones linealmente independientes que $x$ cumple con igualdad, y supongamos que $x = \tfrac12(y + z)$ con $y, z \in Q$. Para cada $i$, $a_i \cdot y \ge r_i$ y $a_i \cdot z \ge r_i$, pero su promedio, $a_i \cdot x$, vale exactamente $r_i$. Eso solo es posible si $a_i \cdot y = a_i \cdot z = r_i$. Entonces $y$ y $z$ resuelven el mismo sistema de $n$ ecuaciones independientes que $x$, que tiene solución única, así que $y = z = x$. $\square$

**Teorema C.** Todo vértice de $Q$ tiene sus coordenadas en $\{0, \tfrac12, 1\}$.

**Demostración.** Si un vértice $x$ no fuera semientero, el lema A daría $x^+ \ne x^-$ en $Q$ con $x = \tfrac12(x^+ + x^-)$, contra el lema B. $\blacksquare$

**Corolario D.** Para todo vector de pesos $w \ge 0$, la relajación $\min\{ w \cdot x : x \in Q \}$ tiene un óptimo semientero.

**Demostración.** $Q$ no es vacío, porque contiene el vector de todos unos, y es acotado, porque está dentro de $[0,1]^n$. Así que el mínimo de la función lineal $w \cdot x$ existe. Por el resultado de programación lineal que cita el capítulo, se alcanza en un vértice de $Q$, y por el teorema C ese vértice es semientero. $\square$

Es el resultado de Nemhauser y Trotter que cita el capítulo en la §12, y explica por qué el simplex solo devolvió 0, $\tfrac12$ y 1. Por eso el redondeo del teorema 7 tiene que tomar los $x_v \ge \tfrac12$, y por eso falla `round` en la §13: los únicos valores fraccionarios posibles son exactamente $\tfrac12$.

## Comprobación con código

`extra 06/generate.py` implementa la construcción con fracciones exactas y hace tres comprobaciones.

- **La construcción.** En 3963 puntos factibles no semienteros al azar, en grafos de 2 a 9 vértices, $x^+$ y $x^-$ resultan factibles y distintos, con promedio $x$, sin ningún fallo. Las 6100 aristas ajustadas de esos puntos siguen ajustadas en $x^+$ y en $x^-$.
- **Los vértices.** La enumeración `vertices` del capítulo, en 126 grafos de 2 a 5 vértices, encuentra 1173 vértices. Todos tienen coordenadas en $\{0, \tfrac12, 1\}$, y 147 tienen algún $\tfrac12$.
- **Los óptimos.** El `simplex` del capítulo, en 300 grafos de 3 a 9 vértices con pesos al azar, devuelve óptimos que solo tienen los valores $0, \tfrac12, 1$.

**El ejemplo de la figura.** Con una sola arista $uv$:

- $x = (\tfrac{3}{10}, \tfrac{7}{10})$ está en una arista ajustada. Da $\varepsilon = \tfrac15$, $x^+ = (\tfrac12, \tfrac12)$ y $x^- = (\tfrac1{10}, \tfrac9{10})$, los dos sobre la recta $x_u + x_v = 1$.
- $x = (\tfrac3{10}, \tfrac9{10})$ está en una arista con holgura. Da $\varepsilon = \tfrac1{10}$, $x^+ = (\tfrac25, \tfrac45)$ y $x^- = (\tfrac15, 1)$.

**Conclusión.** En un punto factible no semientero, mover $+\varepsilon$ las coordenadas de $(0, \tfrac12)$ y $-\varepsilon$ las de $(\tfrac12, 1)$, y al revés, da dos puntos factibles distintos cuyo promedio es $x$. Las aristas ajustadas se mantienen porque sus extremos están a los dos lados de $\tfrac12$, y las que tienen holgura absorben el movimiento si $\varepsilon$ es chico. Un vértice no es el punto medio de dos puntos factibles distintos, así que todo vértice es semientero, y como el óptimo de la relajación se alcanza en un vértice, hay un óptimo con valores en $\{0, \tfrac12, 1\}$. El código respalda la demostración, pero no la sustituye.

## Código

**`fig1_partir.png` (la construcción).** El poliedro de una arista en el plano $(x_u, x_v)$, con sus tres vértices enteros. Los dos ejemplos de arriba aparecen en rojo, cada uno como punto medio del segmento entre su $x^+$ y su $x^-$, en naranja.
