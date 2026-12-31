# Pregunta 7: 

En el grafo completo $K_n$ con todos los pesos iguales a 1, calcula el óptimo de la relajación de vertex cover y demuestra que lo es, y calcula el cubrimiento mínimo. ¿Qué dice el cociente entre los dos sobre cualquier algoritmo cuya razón se demuestre comparando contra $\mathrm{LP}$, como el teorema 7?

---

Trabajamos con $K_n$, $n \ge 2$, con $w_v = 1$ para todo vértice. La relajación es

$$\mathrm{LP} = \min \sum_v x_v \quad \text{sujeto a} \quad x_u + x_v \ge 1 \ \ \forall u \ne v, \qquad 0 \le x_v \le 1.$$

## El óptimo de la relajación es $n/2$

**Teorema A.** En $K_n$ con pesos 1, $\mathrm{LP} = n/2$, y se alcanza en $x = (\tfrac12, \dots, \tfrac12)$.

**Demostración.**

*Cota superior.* El punto $x_v = \tfrac12$ para todo $v$ es factible, porque $\tfrac12 + \tfrac12 = 1$ en cada arista, y vale $n/2$. Así que $\mathrm{LP} \le n/2$.

*Cota inferior.* Sea $x$ factible. Sumamos la restricción $x_u + x_v \ge 1$ sobre las $\binom{n}{2}$ aristas. Cada vértice está en exactamente $n - 1$ aristas, así que su variable aparece $n - 1$ veces en la suma:

$$(n - 1) \sum_v x_v = \sum_{\{u,v\} \in E} (x_u + x_v) \ge \binom{n}{2} = \frac{n(n-1)}{2}.$$

Dividiendo por $n - 1 > 0$, $\sum_v x_v \ge n/2$. Como vale para todo $x$ factible, $\mathrm{LP} \ge n/2$. $\blacksquare$

La cota inferior es una combinación de restricciones, cada una con coeficiente $\tfrac{1}{n-1}$, que da exactamente el objetivo. Es un certificado de optimalidad: una solución del programa dual.

## El cubrimiento mínimo es $n - 1$

**Teorema B.** En $K_n$, $\mathrm{OPT} = n - 1$.

**Demostración.** Todos los vértices menos uno forman un cubrimiento: cada arista tiene dos extremos distintos, y a lo sumo uno de ellos es el excluido. Así que $\mathrm{OPT} \le n - 1$. Al revés, un conjunto $C$ con $|C| \le n - 2$ deja fuera dos vértices $u \ne v$, y la arista $\{u, v\}$, que existe porque el grafo es completo, queda sin cubrir. Así que $\mathrm{OPT} \ge n - 1$. $\blacksquare$

## El cociente

$$\frac{\mathrm{OPT}}{\mathrm{LP}} = \frac{n - 1}{n/2} = 2 - \frac{2}{n} \xrightarrow[n\to\infty]{} 2.$$

Este cociente se llama **hueco de integralidad**: el máximo de $\mathrm{OPT}/\mathrm{LP}$ sobre todas las entradas.

## Qué dice sobre los algoritmos que comparan contra $\mathrm{LP}$

El teorema 7 demuestra la razón así: $w(C) \le \alpha \cdot \mathrm{LP}$, y luego $\mathrm{LP} \le \mathrm{OPT}$. Cualquier demostración de esta forma, para cualquier algoritmo, necesita que $w(C) \le \alpha \cdot \mathrm{LP}$ en **toda** entrada. En $K_n$, todo cubrimiento $C$, incluido el mejor, cumple $w(C) \ge \mathrm{OPT} = n - 1$. Entonces

$$\alpha \ \ge\ \frac{w(C)}{\mathrm{LP}} \ \ge\ \frac{n - 1}{n/2} = 2 - \frac{2}{n}$$

para todo $n$, así que $\alpha \ge 2$.

**Corolario C.** Ninguna demostración que compare contra esta relajación lineal puede probar una razón menor que 2 para vertex cover, aunque el algoritmo sea excelente, o incluso exacto. La razón 2 del teorema 7 es lo mejor que esta cota puede dar.

Esto no dice que no exista un algoritmo mejor que 2. Dice que, para encontrarlo, habría que usar una cota distinta de $\mathrm{LP}$: por ejemplo, una relajación con más restricciones, como las de los triángulos, $x_u + x_v + x_w \ge 2$, que en $K_n$ suben la cota hacia $n - 1$. Es la regla de la §14 en versión cuantitativa: la cota decide la razón.

**El redondeo en $K_n$.** El simplex devuelve $x = (\tfrac12, \dots, \tfrac12)$, el redondeo del teorema 7 toma los $n$ vértices, y paga $n = 2\,\mathrm{LP}$. Contra el óptimo, la razón es $n/(n-1)$, bastante buena. La pérdida grande está entre $\mathrm{LP}$ y $\mathrm{OPT}$, no en el redondeo.

## Comprobación con código

`extra 07/generate.py` resuelve la relajación con el `simplex` del capítulo, en $K_n$ para $n = 2, \dots, 12$, y calcula el óptimo por fuerza bruta.

| $n$ | LP | OPT | OPT/LP | redondeo toma |
|---|---|---|---|---|
| 2 | 1 | 1 | 1 | 1 |
| 3 | 3/2 | 2 | 4/3 | 3 |
| 6 | 3 | 5 | 5/3 | 6 |
| 12 | 6 | 11 | 11/6 | 12 |

En todos los casos, $\mathrm{LP} = n/2$, $\mathrm{OPT} = n - 1$, y el cociente es $2 - 2/n$. Para $n \ge 3$, el simplex devuelve todos los $x_v = \tfrac12$. Con $n = 2$ devuelve $(0, 1)$, que también vale 1.

**Conclusión.** En $K_n$, el óptimo de la relajación es $n/2$: lo alcanza el punto de todos $\tfrac12$, y sumar las restricciones de todas las aristas demuestra que no se puede bajar. El cubrimiento mínimo es $n - 1$. El cociente $2 - 2/n$ tiende a 2, así que ningún análisis que compare contra $\mathrm{LP}$ puede garantizar una razón menor que 2. La razón del teorema 7 es la mejor posible para esa cota. El código respalda la demostración, pero no la sustituye.

## Código

**`fig1_hueco_kn.png` (el hueco).** $\mathrm{OPT}/\mathrm{LP}$ en $K_n$ contra $n$, que se acerca a la línea de la razón 2.
