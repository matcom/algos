# Pregunta 2: 

**Traza.** Toma el estado del paso 12 de la figura 61 (los flujos salen del `diario`). Calcula a mano el relabel global en ese momento y di si hay un hueco que dispare el gap. Si en ese paso se hubiera hecho solo el relabel global, ¿cuántos empujes y reetiquetados se habría ahorrado el genérico? ¿Y con solo el gap?

---

## El estado del paso 12

La red de la §2 tiene $s \to a$ (4), $s \to b$ (2), $a \to c$ (3), $a \to b$ (1), $b \to c$ (1), $b \to t$ (1) y $c \to t$ (2), con $V = 5$. El `diario` del genérico guarda después de cada operación las alturas, los excesos y las capacidades residuales; el flujo de cada arista es lo que tiene su inversa. El paso 12 es un empuje saturante de $b$ a $a$ por la inversa de $a \to b$, y deja:

| | $s$ | $a$ | $b$ | $c$ | $t$ |
|---|---|---|---|---|---|
| altura $h$ | 5 | 3 | 4 | 0 | 0 |
| exceso | | 1 | 0 | 4 | (recibió 1) |

| $sa$ | $sb$ | $ac$ | $ab$ | $bc$ | $bt$ | $ct$ |
|---|---|---|---|---|---|---|
| 4/4 | 2/2 | 3/3 | 0/1 | 1/1 | 1/1 | 0/2 |

Las aristas residuales son, entonces: $a \to s$ (4) y $b \to s$ (2), inversas de las aristas de $s$, que están llenas; $c \to a$ (3), inversa de $a \to c$; $a \to b$ (1), vacía; $c \to b$ (1) y $t \to b$ (1), inversas de $b \to c$ y $b \to t$; y $c \to t$ (2). Se cumple el invariante: por ejemplo, $h(a) = 3 \le h(s) + 1$ y $h(a) = 3 \le h(b) + 1 = 5$.

## El relabel global en ese momento

El relabel global de la §11 pone $h(v) = d_t(v)$, la distancia residual de $v$ a $t$, y si $v$ no llega a $t$, $h(v) = V + d_s(v)$. Se calcula con búsquedas en anchura hacia atrás.

1. *Hacia $t$.* Las aristas residuales que **llegan** a $t$: solo $c \to t$. Entonces $d_t(c) = 1$. Las que llegan a $c$: ninguna ($a \to c$ y $b \to c$ están llenas, y $c$ solo tiene inversas que salen). La búsqueda termina: solo $c$ llega a $t$.
2. *Hacia $s$, para los demás.* Llegan a $s$ las residuales $a \to s$ y $b \to s$: $d_s(a) = d_s(b) = 1$.
3. *Nuevas alturas.* $h(c) = 1$, $h(a) = 5 + 1 = 6$, $h(b) = 5 + 1 = 6$.

El relabel global da $h = (5, 6, 6, 1, 0)$: sube $a$ de 3 a 6, $b$ de 4 a 6 y $c$ de 0 a 1. Ninguna altura baja, como pide el lema de la §11. Que $a$ y $b$ no lleguen a $t$ se ve en la residual: desde $a$ solo se va a $s$ y a $b$, y desde $b$ solo a $s$.

## ¿Hay un hueco que dispare el gap?

Las alturas de los vértices distintos de $s$ son $a = 3$, $b = 4$, $c = 0$ y $t = 0$. Las alturas 1 y 2 están **vacías**, y por encima de ellas, por debajo de $V = 5$, están $a$ y $b$. **Sí hay hueco**, en las alturas 1 y 2. El gap sube a $V + 1 = 6$ todos los vértices con altura entre el hueco y $V$, es decir, $a$ y $b$ (con el hueco en 1 o en 2 el resultado es el mismo), y deja $c$ en 0: $h = (5, 6, 6, 0, 0)$.

La justificación de la §11 se ve aquí: por el invariante, desde una altura por encima de 2 no se puede bajar a $t$ sin pasar por las alturas 2 y 1, donde no hay nadie. El exceso de $a$ no tiene camino a $t$, y solo puede volver a $s$.

En el código de `mayor_etiqueta` con `gap=True`, el gap se revisa al reetiquetar, en la altura que deja el vértice. Con esta traza se habría disparado antes, en el paso 11, cuando $b$ sube de 2 a 4 y deja vacía la altura 2.

## ¿Cuánto se habría ahorrado el genérico?

Continuamos el genérico desde el estado del paso 12, con las mismas reglas (activo de menor número, primera arista admisible), cambiando solo las alturas.

**Sin heurística** (el diario), faltan 10 operaciones, pasos 13 a 22:

| | operación | $h$ | $e(a), e(b), e(c)$ |
|---|---|---|---|
| 13 | reetiquetar $a$ a 5 | 5, 5, 4, 0, 0 | 1, 0, 4 |
| 14 | empujar 1 por $a{\to}b$ (saturante) | 5, 5, 4, 0, 0 | 0, 1, 4 |
| 15 | reetiquetar $b$ a 6 | 5, 5, 6, 0, 0 | 0, 1, 4 |
| 16 | empujar 1 por $b{\to}s$ (no saturante) | 5, 5, 6, 0, 0 | 0, 0, 4 |
| 17 | reetiquetar $c$ a 1 | 5, 5, 6, 1, 0 | 0, 0, 4 |
| 18 | empujar 2 por $c{\to}t$ (saturante) | 5, 5, 6, 1, 0 | 0, 0, 2 |
| 19 | reetiquetar $c$ a 6 | 5, 5, 6, 6, 0 | 0, 0, 2 |
| 20 | empujar 2 por $c{\to}a$ (no saturante) | 5, 5, 6, 6, 0 | 2, 0, 0 |
| 21 | reetiquetar $a$ a 6 | 5, 6, 6, 6, 0 | 2, 0, 0 |
| 22 | empujar 2 por $a{\to}s$ (no saturante) | 5, 6, 6, 6, 0 | 0, 0, 0 |

Son 5 reetiquetados y 5 empujes.

**Con el relabel global** en el paso 12, faltan 5:

| | operación | $h$ | $e(a), e(b), e(c)$ |
|---|---|---|---|
| 1 | empujar 1 por $a{\to}s$ (no saturante) | 5, 6, 6, 1, 0 | 0, 0, 4 |
| 2 | empujar 2 por $c{\to}t$ (saturante) | 5, 6, 6, 1, 0 | 0, 0, 2 |
| 3 | reetiquetar $c$ a 7 | 5, 6, 6, 7, 0 | 0, 0, 2 |
| 4 | empujar 2 por $c{\to}a$ (no saturante) | 5, 6, 6, 7, 0 | 2, 0, 0 |
| 5 | empujar 2 por $a{\to}s$ (no saturante) | 5, 6, 6, 7, 0 | 0, 0, 0 |

Con $h(a) = 6 = h(s) + 1$, la unidad de $a$ vuelve directo a $s$, en lugar de dar una vuelta más por $b$ (pasos 13 a 16), y $c$ ya está a altura 1 y no necesita el reetiquetado del paso 17. Son 1 reetiquetado y 4 empujes: **se ahorran 1 empuje y 4 reetiquetados** (5 de las 10 operaciones), a cambio de las dos búsquedas en anchura del relabel global.

**Con el gap** en el paso 12, faltan 6: los mismos de arriba, más el reetiquetado de $c$ a 1 antes de empujar a $t$, porque el gap no toca a $c$, que está debajo del hueco. Son 2 reetiquetados y 4 empujes: **se ahorran 1 empuje y 3 reetiquetados**.

Las tres continuaciones terminan con el mismo flujo, de valor 3, y el script vigila el invariante en cada paso de las tres.

**Conclusión.** En el paso 12, el relabel global da $h = (5, 6, 6, 1, 0)$: solo $c$ llega a $t$, y $a$ y $b$ quedan a distancia 1 de $s$, por encima de $V$. Hay un hueco en las alturas 1 y 2, así que el gap también se dispara y sube $a$ y $b$ a 6. Con el relabel global el genérico se habría ahorrado 1 empuje y 4 reetiquetados, y con el gap 1 empuje y 3 reetiquetados. Lo ahorrado es justo el vaivén de la unidad sobrante entre $a$ y $b$, que sube de dos en dos hasta pasar a $s$.

## Código

`extra 02/generate.py` corre el `generico` del capítulo, toma el estado del paso 12, calcula el relabel global con el mismo procedimiento que `relabel_global` de la §10, busca los huecos y continúa el genérico desde ese estado con las tres alturas. La salida está en `salida.txt`.

**`fig1_tres_alturas.png` (las tres alturas).** El estado del paso 12 dibujado con cada vértice a su altura (activos en rojo, con su exceso), y al lado el mismo estado con las alturas del relabel global y del gap. Los vértices cuya altura cambió tienen borde verde.

**`fig2_residual_y_distancias.png` (el relabel global a mano).** La red residual del paso 12, con las aristas hacia adelante en oscuro y las inversas en celeste, y para cada vértice la distancia que usa el relabel global: $c$ está a distancia 1 de $t$, y $a$ y $b$ no llegan a $t$ y están a distancia 1 de $s$.

**`fig3_operaciones_ahorradas.png` (lo ahorrado).** Las operaciones que le faltan al genérico después del paso 12 en los tres casos, separadas en reetiquetados y empujes: 10, 5 y 6.
