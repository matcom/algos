# Pregunta 6: 

**[entrada que rompe]** Da un sistema de independencia y una función de peso donde el goloso obtiene menos de la mitad del óptimo. Después, para cada $\varepsilon > 0$, uno donde obtiene menos de $\varepsilon$ veces el óptimo.

---

## Modelo

Un sistema de independencia $(E, \mathcal I)$ cumple (I1) y (I2), pero no necesariamente (I3). El goloso de la §1 recorre $E$ por peso decreciente y agrega cada elemento si el conjunto sigue siendo independiente. Para pesos $w \ge 0$ se comparan $w(G)$, el peso de lo que devuelve, y $\mathrm{OPT}$, el peso máximo de un independiente.

**La familia que se usa.** Para $m \ge 1$, sea $E = \{a, b_1, \dots, b_m\}$ y

$$\mathcal I = \{\{a\}\} \cup \{\, X : X \subseteq \{b_1, \dots, b_m\} \,\}.$$

Es decir, $a$ solo es independiente estando solo, y los $b_i$ se pueden tomar todos juntos. Es un sistema de independencia: contiene a $\emptyset$, y los subconjuntos de $\{a\}$ y de un conjunto de $b$'s siguen en la familia. Con $m \ge 2$ no es un matroide: $A = \{a\}$ y $B = \{b_1, b_2\}$ violan (I3), porque $\{a, b_i\} \notin \mathcal I$.

Si $w(a) > w(b_i)$ para todo $i$, el goloso examina primero $a$, lo toma, y después rechaza todos los $b_i$: $w(G) = w(a)$. El óptimo es $\max\{w(a), \sum_i w(b_i)\}$.

## Menos de la mitad del óptimo

Con $m = 3$, $w(a) = 11$ y $w(b_1) = w(b_2) = w(b_3) = 10$:

- el goloso toma $a$ y se bloquea: $w(G) = 11$;
- el óptimo es $\{b_1, b_2, b_3\}$, de peso 30.

Como $11 / 30 < 1/2$, el goloso obtiene menos de la mitad del óptimo. Es el mismo bloqueo del Teorema 2, pero con un elemento que bloquea a **tres** y no a dos.

## Menos de ε veces el óptimo

Dado $\varepsilon > 0$, se toma la misma familia con $m > 2/\varepsilon$ elementos $b$, $w(a) = 2$ y $w(b_i) = 1$. El goloso obtiene $w(G) = 2$ y el óptimo es $m$ (porque $m > 2$), así que

$$\frac{w(G)}{\mathrm{OPT}} = \frac{2}{m} < \varepsilon.$$

Por ejemplo, con $\varepsilon = 1/2$ basta $m = 5$, y con $\varepsilon = 0{,}1$ basta $m = 21$, que son los primeros valores donde el script ve la razón bajar de esas cotas.

## Comentario: por qué hacen falta muchos elementos

La cantidad de elementos que crece con $1/\varepsilon$ no es un defecto del ejemplo: es necesaria.

**Proposición.** En cualquier sistema de independencia, si $r$ es el tamaño del mayor independiente y $w \ge 0$, entonces $w(G) \ge \mathrm{OPT} / r$.

*Demostración.* Sea $e^*$ el elemento de mayor peso entre los que forman, solos, un independiente (si no hay ninguno, $\mathrm{OPT} = 0$ y no hay nada que probar). Cuando el goloso examina $e^*$, o bien lo toma, o bien su conjunto $S$ no es vacío, porque con $S = \emptyset$ lo habría aceptado. En el segundo caso, los elementos de $S$ fueron examinados antes que $e^*$ y pesan al menos $w(e^*)$. En los dos casos $w(G) \ge w(e^*)$. Por otro lado, todo elemento de un independiente es, solo, un independiente (por (I2)), así que pesa a lo sumo $w(e^*)$. El óptimo tiene a lo sumo $r$ elementos, y entonces $\mathrm{OPT} \le r \cdot w(e^*) \le r \cdot w(G)$. $\square$

Así, para bajar de $\varepsilon$ hacen falta independientes de más de $1/\varepsilon$ elementos. En particular, para bajar de la mitad hacen falta independientes de al menos 3 elementos, como el $\{b_1, b_2, b_3\}$ de arriba. El script comprueba la cota en 20000 sistemas sobre 4 elementos tomados al azar, con pesos al azar entre 1 y 20. Con $r = 3$ la peor razón que aparece es 0,383, por encima de $1/3$. Con $r = 4$ el único sistema posible es el de todos los subconjuntos, que es un matroide, y la razón es siempre 1.

La familia del ejemplo es la peor posible en este sentido. Con $r = m$, la razón $(1 + \delta)/m$ que da $w(a) = 1 + \delta$ y $w(b_i) = 1$ tiende a $1/r$ cuando $\delta \to 0$.

**Conclusión.** Un elemento que pesa apenas más que los demás, pero que es incompatible con todos, atrae al goloso y le cierra el paso a $m$ elementos que juntos pesan casi $m$ veces más. Con $m = 3$ la razón ya baja de $1/2$ (11 contra 30), y con $m > 2/\varepsilon$ baja de $\varepsilon$. No se puede hacer con menos elementos: el goloso siempre obtiene al menos $1/r$ del óptimo.

## Código

`extra 06/generate.py` usa `goloso`, `optimo`, `familia` y `es_matroide` del capítulo. Construye la familia para $m = 1, \dots, 24$, calcula las dos razones, y comprueba que con $m = 3$ la familia no es un matroide. También comprueba con `assert` la cota $w(G) \ge \mathrm{OPT}/r$ sobre los 167 sistemas de 4 elementos de la §6. La salida queda en `salida.txt`.

**`fig1_estrella_de_tres.png` (Menos de la mitad del óptimo).** Los pesos del ejemplo con $m = 3$. A la izquierda, lo que toma el goloso (peso 11), y a la derecha, el óptimo (peso 30).

**`fig2_razon_contra_m.png` (Menos de ε veces el óptimo).** La razón goloso/óptimo con $w(a) = 2$ y $w(b_i) = 1$ en función de $m$. Es $2/m$ para $m \ge 2$, cruza $1/2$ en $m = 5$ y $0{,}1$ en $m = 21$.

**`fig3_cota_por_rango.png` (comentario).** La peor razón observada en 20000 sistemas sobre 4 elementos con pesos al azar, agrupada por el tamaño $r$ del mayor independiente, al lado de la cota $1/r$. Respalda la proposición, pero no la sustituye.
