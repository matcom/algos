# Pregunta 1: 

**Traza.** Ejecuta a mano el genérico sobre la red de vértices $s, a, b, c, t$ con aristas $s \to a$ (3), $s \to b$ (3), $a \to b$ (2), $a \to c$ (2), $b \to c$ (1), $b \to t$ (2) y $c \to t$ (3). Elige siempre el activo que va primero en el orden $a, b, c$, y prueba sus aristas en el orden en que se crearon, incluidas las inversas. Anota en cada paso la operación, las alturas y los excesos. ¿Cuántas operaciones de cada tipo hiciste, y qué flujo queda?

---

## Convenciones

Usamos el genérico de la §2 tal como está en el capítulo: `generico` elige el activo de menor número, y con $s, a, b, c, t = 0, 1, 2, 3, 4$ eso es "el primero en el orden $a, b, c$". Para ese activo recorre `ady[u]` en orden de creación (las inversas incluidas) y empuja por la primera arista admisible, $h(u) = h(v) + 1$ con capacidad residual positiva; si no hay ninguna, reetiqueta $h(u) \leftarrow 1 + \min\{h(v) : (u, v) \text{ residual}\}$. Las aristas se crean en el orden del enunciado, cada una seguida de su inversa, así que las listas quedan:

| vértice | aristas, en orden |
|---|---|
| $s$ | $s{\to}a$, $s{\to}b$ |
| $a$ | $a{\to}s$ (inv.), $a{\to}b$, $a{\to}c$ |
| $b$ | $b{\to}s$ (inv.), $b{\to}a$ (inv.), $b{\to}c$, $b{\to}t$ |
| $c$ | $c{\to}a$ (inv.), $c{\to}b$ (inv.), $c{\to}t$ |

Una arista inversa $v{\to}u$ tiene capacidad residual igual al flujo de $u{\to}v$. Con $V = 5$, el inicio pone $h(s) = 5$ y satura $s \to a$ y $s \to b$: $e(a) = e(b) = 3$.

## La traza

En la tabla, las alturas van en el orden $s, a, b, c, t$ y los excesos en el orden $a, b, c$; la última columna es lo que ha llegado a $t$.

| paso | operación | $h$ | $e(a), e(b), e(c)$ | a $t$ |
|---|---|---|---|---|
| 0 | inicio: saturar $s{\to}a$ y $s{\to}b$ | 5, 0, 0, 0, 0 | 3, 3, 0 | 0 |
| 1 | reetiquetar $a$ (mínimo: $b$ y $c$, altura 0) | 5, **1**, 0, 0, 0 | 3, 3, 0 | 0 |
| 2 | empujar 2 por $a{\to}b$ (saturante) | 5, 1, 0, 0, 0 | 1, 5, 0 | 0 |
| 3 | empujar 1 por $a{\to}c$ (no saturante) | 5, 1, 0, 0, 0 | 0, 5, 1 | 0 |
| 4 | reetiquetar $b$ (mínimo: $c$ y $t$, altura 0) | 5, 1, **1**, 0, 0 | 0, 5, 1 | 0 |
| 5 | empujar 1 por $b{\to}c$ (saturante) | 5, 1, 1, 0, 0 | 0, 4, 2 | 0 |
| 6 | empujar 2 por $b{\to}t$ (saturante) | 5, 1, 1, 0, 0 | 0, 2, 2 | 2 |
| 7 | reetiquetar $b$ (le quedan $b{\to}s$ con altura 5 y $b{\to}a$ con altura 1) | 5, 1, **2**, 0, 0 | 0, 2, 2 | 2 |
| 8 | empujar 2 por $b{\to}a$ (inversa, saturante) | 5, 1, 2, 0, 0 | 2, 0, 2 | 2 |
| 9 | empujar 1 por $a{\to}c$ (saturante) | 5, 1, 2, 0, 0 | 1, 0, 3 | 2 |
| 10 | reetiquetar $a$ (mínimo: $a{\to}b$, altura 2) | 5, **3**, 2, 0, 0 | 1, 0, 3 | 2 |
| 11 | empujar 1 por $a{\to}b$ (no saturante) | 5, 3, 2, 0, 0 | 0, 1, 3 | 2 |
| 12 | reetiquetar $b$ (mínimo: $b{\to}a$, altura 3) | 5, 3, **4**, 0, 0 | 0, 1, 3 | 2 |
| 13 | empujar 1 por $b{\to}a$ (inversa, saturante) | 5, 3, 4, 0, 0 | 1, 0, 3 | 2 |
| 14 | reetiquetar $a$ (mínimo: $a{\to}b$, altura 4) | 5, **5**, 4, 0, 0 | 1, 0, 3 | 2 |
| 15 | empujar 1 por $a{\to}b$ (no saturante) | 5, 5, 4, 0, 0 | 0, 1, 3 | 2 |
| 16 | reetiquetar $b$ ($b{\to}s$ y $b{\to}a$, las dos con altura 5) | 5, 5, **6**, 0, 0 | 0, 1, 3 | 2 |
| 17 | empujar 1 por $b{\to}s$ (inversa, no saturante): vuelve a $s$ | 5, 5, 6, 0, 0 | 0, 0, 3 | 2 |
| 18 | reetiquetar $c$ (mínimo: $c{\to}t$, altura 0) | 5, 5, 6, **1**, 0 | 0, 0, 3 | 2 |
| 19 | empujar 3 por $c{\to}t$ (saturante) | 5, 5, 6, 1, 0 | 0, 0, 0 | 5 |

Algunos pasos que conviene mirar de cerca:

- **Paso 2.** La primera arista de $a$ es la inversa $a{\to}s$, con capacidad residual 3 (el flujo de $s \to a$), pero $h(a) = 1 \ne h(s) + 1 = 6$: no es admisible. La siguiente, $a{\to}b$, sí: $h(a) = 1 = h(b) + 1$. Se manda $\min(3, 2) = 2$ y se satura.
- **Pasos 3 a 18.** El vértice $c$ queda activo desde el paso 3, pero no se toca hasta el paso 18: la regla siempre prefiere a $a$ o a $b$ mientras tengan exceso.
- **Pasos 7 a 17.** Después del paso 6, $b$ tiene 2 unidades que no caben por $b \to c$ ni por $b \to t$, ya saturadas. Primero las devuelve a $a$ por la inversa (paso 8), que manda 1 por $a \to c$ y se queda con 1 que no tiene salida hacia $t$. Esa unidad rebota entre $a$ y $b$ por la arista de capacidad 2, subiendo dos escalones por vuelta ($h$ de $a$: 1, 3, 5; de $b$: 2, 4, 6), hasta que $b$ supera a $s$ y se la devuelve en el paso 17. Es el vaivén que describe la §2.
- **Paso 16.** El reetiquetado de $b$ mira $b{\to}s$ (residual 2, el flujo de $s \to b$, con $h(s) = 5$) y $b{\to}a$ (residual 1, con $h(a) = 5$): sube a $1 + 5 = 6$, y su primera arista admisible es la inversa $b{\to}s$.

El script vigila el invariante $h(u) \le h(v) + 1$ en cada paso (`vigilar=True`) y reproduce esta tabla.

## ¿Cuántas operaciones de cada tipo, y qué flujo queda?

Hay **19 operaciones**: **8 reetiquetados**, **7 empujes saturantes** (pasos 2, 5, 6, 8, 9, 13 y 19) y **4 no saturantes** (pasos 3, 11, 15 y 17).

El flujo que queda vale **5**:

| $sa$ | $sb$ | $ab$ | $ac$ | $bc$ | $bt$ | $ct$ |
|---|---|---|---|---|---|---|
| 3 | 2 | 1 | 2 | 1 | 2 | 3 |

En $a$ entran 3 y salen $1 + 2$; en $b$ entran $2 + 1$ y salen $1 + 2$; en $c$ entran $2 + 1$ y salen 3. De las 6 unidades que soltó $s$ al empezar, 5 llegan a $t$ y 1 vuelve a $s$ en el paso 17, por eso $f(s, b) = 2$. Es máximo: el corte $S = \{s, a, b\}$ cruza $a \to c$, $b \to c$ y $b \to t$, de capacidad $2 + 1 + 2 = 5$, y la fuerza bruta del capítulo da el mismo corte mínimo, 5. Las alturas finales son $h = (5, 5, 6, 1, 0)$: $b$ terminó por encima de $V$, porque tuvo que devolver exceso a $s$.

**Comprobación de las cotas.** Con $V = 5$ y $E = 7$, la §6 permite a lo sumo $(2V - 1)(V - 2) = 27$ reetiquetados (hubo 8) y la §7 a lo sumo $(2V - 1)E = 63$ saturantes (hubo 7). Ninguna altura pasó de 6, por debajo de $2V - 1 = 9$.

**Conclusión.** El genérico hace 19 operaciones (8 reetiquetados, 7 saturantes y 4 no saturantes) y deja un flujo máximo de valor 5. La mayor parte del trabajo, los pasos 7 a 17, se va en subir una unidad que no cabe hasta que $b$ supera a $s$ y la devuelve.

## Código

`extra 01/generate.py` usa el `generico` del capítulo sin cambios, reconstruye del `diario` qué vértice o arista tocó cada paso e imprime la tabla de arriba. La salida está en `salida.txt`.

**`fig1_red_y_flujo_final.png` (el problema y el resultado).** A la izquierda, la red con sus capacidades; a la derecha, el flujo final, con las aristas saturadas en azul oscuro y las que llevan algo de flujo en celeste.

**`fig2_traza.gif` (la traza, animación).** Un fotograma por paso. Cada vértice está dibujado a su altura, los activos en rojo con su exceso, y cada arista con "flujo/capacidad". El vértice o la arista que tocó el paso se marca en verde, y la línea roja punteada es la altura $V = 5$, que $a$ y $b$ alcanzan al devolver la unidad sobrante.

**`fig3_potencial_y_cuentas.png` (el potencial y las cuentas).** A la izquierda, el potencial $\Phi = \sum_{\text{activos}} h(v)$ de la §8 en cada paso, coloreado por la operación que lo movió: los reetiquetados lo suben y los no saturantes lo bajan. A la derecha, las 19 operaciones por tipo.
