# Ejercicio 2: Dos golosos para el árbol binario de búsqueda óptimo

> **Enunciado.** **[entrada que rompe]** (capítulos 9 y 12) Para el árbol binario de búsqueda óptimo del capítulo 12, §2, se proponen dos golosos que eligen la raíz y siguen por recursión en cada lado: (i) la clave más buscada; (ii) la clave que deja más liviano el más pesado de sus dos subárboles. (a) Para cada regla, encuentra frecuencias distintas entre sí, y sin empates en la regla (ii), donde no da el óptimo, y calcula los dos costos con la recurrencia de la §2. (b) Intenta para la regla (i) un argumento de intercambio como el del capítulo 9, §5: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso no se puede escribir?

## 1. El problema y las dos reglas

Es el problema del capítulo 12, §2. Las claves son $1 < 2 < \dots < n$, la clave $k$ se busca $f_k$ veces, y buscar una clave a profundidad $p_k$ (la raíz tiene profundidad 0) cuesta $p_k + 1$ comparaciones. Se minimiza
$$\text{costo}(T) = \sum_{k=1}^{n} f_k\,(p_k + 1).$$
Con $w(i, j) = f_{i+1} + \dots + f_j$ y $c(i, i) = 0$, el costo mínimo con las claves $i+1, \dots, j$ cumple
$$c(i, j) = w(i, j) + \min_{i < k \le j} \big( c(i, k-1) + c(k, j) \big),$$
porque al colgar los dos subárboles de la raíz $k$ cada clave del intervalo paga una comparación más.

Un goloso **no** toma el mínimo: elige una raíz $k$ con una regla local y sigue por recursión. Su costo sale de la misma recurrencia con la elección fija,
$$g(i, j) = w(i, j) + g(i, k-1) + g(k, j), \qquad k = \text{la raíz que elige la regla en } (i, j).$$

- **Regla (i):** $k$ es la clave de mayor $f_k$ en el intervalo.
- **Regla (ii):** $k$ minimiza $\max\big(w(i, k-1),\, w(k, j)\big)$, el peso del subárbol más pesado.

Las dos parecen razonables. La (i) sube lo que más se busca, que es lo que el capítulo 12 dice que conviene ("una clave muy buscada conviene subirla aunque el árbol quede cojo"). La (ii) equilibra por peso, que es lo que hace un árbol equilibrado cuando todas las frecuencias son iguales.

**Con $n \le 2$ las dos aciertan.** Con una clave no hay nada que elegir. Con dos, $f_1 \ne f_2$: el árbol con raíz $a$ cuesta $f_a + 2f_b$, así que conviene arriba la más buscada, que es la que elige (i); y (ii) compara $\max(0, f_2) = f_2$ (raíz 1) con $\max(f_1, 0) = f_1$ (raíz 2) y se queda con la de menor valor, es decir, pone arriba la más pesada. Los contraejemplos necesitan al menos tres claves.

## 2. (a) La regla (i): $f = (4, 3, 2)$

**La tabla de la recurrencia.** Pesos: $w(0,1) = 4$, $w(1,2) = 3$, $w(2,3) = 2$, $w(0,2) = 7$, $w(1,3) = 5$, $w(0,3) = 9$.

| intervalo | claves | $k$ = primera | $k$ = segunda | $k$ = tercera | $c$ | raíz óptima |
|---|---|---|---|---|---|---|
| $(0,1)$, $(1,2)$, $(2,3)$ | una | | | | $4$, $3$, $2$ | |
| $(0,2)$ | $1, 2$ | $0 + c(1,2) = 3$ | $c(0,1) + 0 = 4$ | | $7 + 3 = 10$ | 1 |
| $(1,3)$ | $2, 3$ | $0 + c(2,3) = 2$ | $c(1,2) + 0 = 3$ | | $5 + 2 = 7$ | 2 |
| $(0,3)$ | $1, 2, 3$ | $0 + c(1,3) = 7$ | $c(0,1) + c(2,3) = 6$ | $c(0,2) + 0 = 10$ | $9 + 6 = \mathbf{15}$ | 2 |

**El goloso.** En $(0, 3)$ la más buscada es la clave 1 ($f_1 = 4$). Queda $(1, 3)$, donde la más buscada es la 2 ($3 > 2$), y después la 3. Con la recurrencia:
$$g(1,3) = w(1,3) + g(1,1) + g(2,3) = 5 + 0 + 2 = 7, \qquad g(0,3) = w(0,3) + g(0,0) + g(1,3) = 9 + 0 + 7 = \mathbf{16}.$$

El goloso arma la **cadena** $1 \to 2 \to 3$, de costo $4 \cdot 1 + 3 \cdot 2 + 2 \cdot 3 = 16$. El óptimo pone la 2 en la raíz y la 1 y la 3 como hijas: $3 \cdot 1 + 4 \cdot 2 + 2 \cdot 2 = 15$. Las frecuencias son distintas y la regla (i) no tiene empates.

En esta instancia la regla (ii) **acierta**: en $(0,3)$ compara $\max(0, 5) = 5$, $\max(4, 2) = 4$ y $\max(7, 0) = 7$, elige la 2 y da 15.

## 3. (a) La regla (ii): $f = (4, 2, 5)$

Pesos: $w(0,1) = 4$, $w(1,2) = 2$, $w(2,3) = 5$, $w(0,2) = 6$, $w(1,3) = 7$, $w(0,3) = 11$.

| intervalo | claves | $k$ = primera | $k$ = segunda | $k$ = tercera | $c$ | raíz óptima |
|---|---|---|---|---|---|---|
| $(0,1)$, $(1,2)$, $(2,3)$ | una | | | | $4$, $2$, $5$ | |
| $(0,2)$ | $1, 2$ | $0 + c(1,2) = 2$ | $c(0,1) + 0 = 4$ | | $6 + 2 = 8$ | 1 |
| $(1,3)$ | $2, 3$ | $0 + c(2,3) = 5$ | $c(1,2) + 0 = 2$ | | $7 + 2 = 9$ | 3 |
| $(0,3)$ | $1, 2, 3$ | $0 + c(1,3) = 9$ | $c(0,1) + c(2,3) = 9$ | $c(0,2) + 0 = 8$ | $11 + 8 = \mathbf{19}$ | 3 |

**El goloso.** En $(0, 3)$ la regla compara el subárbol más pesado de cada raíz:

| raíz | izquierdo | derecho | más pesado |
|---|---|---|---|
| 1 | $w(0,0) = 0$ | $w(1,3) = 7$ | 7 |
| 2 | $w(0,1) = 4$ | $w(2,3) = 5$ | **5** |
| 3 | $w(0,2) = 6$ | $w(3,3) = 0$ | 6 |

El mínimo, 5, es único: no hay empate. Elige la clave 2, la **más liviana**, y cada lado queda con una sola clave, sin más decisiones:
$$g(0,3) = w(0,3) + c(0,1) + c(2,3) = 11 + 4 + 5 = \mathbf{20}.$$
El óptimo es la cadena en zigzag $3 \to 1 \to 2$ (la 1 es hija izquierda de la 3 y la 2 hija derecha de la 1): $5 \cdot 1 + 4 \cdot 2 + 2 \cdot 3 = 19$.

Aquí la regla (i) **acierta**: sube la 5 y después la 4, y arma justo ese zigzag. Las dos instancias separan las reglas: cada una rompe a una y no a la otra. La prueba encuentra además $f = (3, 4, 2, 6)$, donde fallan las dos a la vez (29 y 31 contra 28).

**Por qué falla (ii).** La regla equilibra pesos, pero el costo no es lineal en el peso de un subárbol: depende de su forma. Poner arriba la clave liviana obliga a las dos pesadas a pagar dos comparaciones cada una ($4 \cdot 2 + 5 \cdot 2 = 18$). El zigzag deja a la 5 arriba y paga a cambio una comparación de más en la clave liviana, que cuesta poco.

**Son los contraejemplos más chicos.** Con $n = 3$ y frecuencias distintas en $\{1, \dots, 9\}$, la prueba enumera todos los casos: el menor máximo con el que falla (i) es 4, y solo con $(4, 3, 2)$ y su espejo $(2, 3, 4)$; el de (ii) es 5, solo con $(4, 2, 5)$ y su espejo.

![Los dos contraejemplos](Ilustraciones/ejercicio-02-contraejemplos.png)

## 4. (b) El intercambio para la regla (i)

Para demostrar la regla (i) con el método del capítulo 9 habría que probar:

> **Afirmación.** Existe un árbol óptimo cuya raíz es la clave más buscada $m$.

Con eso, como cada subárbol de un óptimo es óptimo para su intervalo (§2 del capítulo 12), una inducción sobre $n$ daría que el goloso es óptimo. El plan copiado del capítulo 9, §5, sería: tomar un óptimo $T$ con raíz $r \ne m$, hacer un intercambio que acerque $m$ a la raíz **sin subir el costo**, y repetir con una medida que decrece.

**Paso 1: el intercambio literal no da un árbol de búsqueda.** Cambiar las etiquetas $r$ y $m$ deja $m$ en la raíz y $r$ en el lugar de $m$, pero rompe el orden: si $m < r$, la clave $r$ queda dentro del subárbol izquierdo de $m$, donde todo tiene que ser menor que $m$. En el óptimo de $(4, 3, 2)$, que es $2(1, 3)$, cambiar 2 y 1 da un árbol con raíz 1 y la clave 2 a su izquierda. En un árbol de búsqueda el recorrido en orden tiene que ser $1, 2, \dots, n$, y la única manera de mover una clave conservándolo es **rotar**.

**Paso 2: rotar sí se puede, y la medida decrece.** Si $m$ es hijo izquierdo de su padre $p$, la rotación
$$p\big(m(A, B),\, C\big) \;\longrightarrow\; m\big(A,\, p(B, C)\big)$$
conserva el orden (los dos árboles tienen el recorrido $A, m, B, p, C$) y sube $m$ un nivel (el caso de hijo derecho es el espejo). La profundidad de $m$ baja en 1 con cada rotación: después de $p_m$ rotaciones, $m$ es la raíz. La medida que decrece existe.

**Paso 3: el que no se puede escribir.** Hay que demostrar que la rotación **no sube el costo**. Miremos quién cambia de profundidad: $m$ y todo $A$ suben un nivel; $B$ se queda donde estaba; $p$ y todo $C$ bajan un nivel. Entonces
$$\Delta\text{costo} = \underbrace{f_p + w(C)}_{\text{bajan}} - \underbrace{\big(f_m + w(A)\big)}_{\text{suben}}.$$
La regla (i) da exactamente una desigualdad: $f_m \ge f_p$, porque $m$ es la más buscada. Para que $\Delta \le 0$ haría falta además $w(A) \ge w(C)$, y **nada en la hipótesis relaciona el peso del subárbol $C$, que baja, con el de $A$, que sube**. $C$ puede tener muchas claves, cada una menos buscada que $m$ y todas juntas más pesadas que ella.

Ese es el paso del capítulo 9 que no tiene análogo. En el Lema 3 del retraso máximo, la frase que hacía el trabajo era "las tareas que no son $i$ ni $j$ terminan donde terminaban": las dos vecinas ocupan el mismo intervalo antes y después, y la desigualdad compara solo a las dos que se intercambian, con la hipótesis $d_i > d_j$. Aquí el intercambio no es local: para subir una clave, un subárbol entero tiene que bajar, y la comparación ya no es entre las dos claves que se mueven sino entre $f_m + w(A)$ y $f_p + w(C)$. La regla mira solo $f_m$ y $f_p$.

**El paso falla de verdad, no solo en la demostración.** En el óptimo de $(4, 3, 2)$, $m = 1$ es hija izquierda de $p = 2$, con $A = B = \emptyset$ y $C = \{3\}$:
$$\Delta = f_2 + w(\{3\}) - f_1 - 0 = 3 + 2 - 4 = +1.$$
La rotación lleva el costo de 15 a 16, y el árbol que queda es la cadena del goloso. Como 16 > 15 y en esta instancia el único óptimo es $2(1, 3)$, **la afirmación es falsa**: ningún árbol óptimo tiene la clave más buscada en la raíz, y ningún argumento la puede demostrar. La prueba comprueba la fórmula de $\Delta$ en 4 645 rotaciones sobre árboles al azar.

![La rotación que haría falta](Ilustraciones/ejercicio-02-rotacion.png)

**Qué le pasa a la regla (i) cuando el error se acumula.** Con $f = (n, n-1, \dots, 1)$ la clave más buscada es siempre la menor de su intervalo, y el goloso arma la cadena $1 \to 2 \to \dots \to n$, de costo
$$\sum_{k=1}^{n} (n + 1 - k)\,k = \frac{n(n+1)(n+2)}{6}.$$
El óptimo cuesta a lo sumo lo que el árbol equilibrado, con todas las claves a profundidad a lo sumo $\lfloor \log_2 n \rfloor$: $(\lfloor \log_2 n \rfloor + 1) \cdot n(n+1)/2$. La razón es al menos $(n+2)/\big(3(\lfloor \log_2 n \rfloor + 1)\big)$, que crece sin cota. Medido: $1{,}11$, $1{,}36$, $1{,}89$, $2{,}84$, $4{,}50$ y $7{,}44$ para $n = 4, 8, \dots, 128$. En la misma familia la regla (ii) se queda a menos de $0{,}5\,\%$ del óptimo: cada regla mira una parte del costo y deja otra afuera.

## 5. Comprobación con código

`pruebas/prueba_ejercicio_02.py` (biblioteca estándar, menos de un segundo):

| Comprobación | Resultado |
|---|---|
| DP de la §2 contra la enumeración de todos los árboles, $n \le 7$ | coinciden en 105 instancias |
| $f = (4, 3, 2)$ | (i): 16, óptimo: 15, (ii): 15 |
| $f = (4, 2, 5)$, sin empates en (ii) | (ii): 20, óptimo: 19, (i): 19 |
| $n = 2$, todos los pares distintos de $\{1, \dots, 29\}$ | las dos reglas óptimas |
| $n = 3$, frecuencias distintas en $\{1, \dots, 9\}$ | menor máximo con fallo: 4 en (i), 5 en (ii) |
| $\Delta = f_p + w(C) - f_m - w(A)$ | exacta en 4 645 rotaciones al azar |
| subir la clave 1 en el óptimo de $(4, 3, 2)$ | el costo sube de 15 a 16 |
| familia $f = (n, \dots, 1)$ | (i) cuesta $n(n+1)(n+2)/6$; razón $7{,}44$ con $n = 128$ |

## 6. Resumen

| Pregunta | Respuesta |
|---|---|
| (a) Regla (i) | $f = (4, 3, 2)$: cadena $1 \to 2 \to 3$ de costo 16; óptimo $2(1, 3)$ de costo 15. |
| (a) Regla (ii) | $f = (4, 2, 5)$: raíz 2 (subárbol más pesado 5, mínimo único), costo 20; óptimo $3 \to 1 \to 2$ de costo 19. |
| (b) ¿Qué paso no se escribe? | "La rotación no sube el costo". Subir $m$ sobre su padre $p$ cambia el costo en $f_p + w(C) - f_m - w(A)$; la regla solo da $f_m \ge f_p$ y no controla los subárboles que se mueven. En $(4, 3, 2)$ el cambio es $+1$. |
| ¿Por qué el capítulo 9 sí podía? | En el retraso máximo el intercambio de vecinas no mueve a nadie más; en un árbol de búsqueda subir una clave obliga a bajar un subárbol entero. |
| La regla | La hipótesis que el paso necesita ($w(A) \ge w(C)$) no la da la regla: por eso no hay intercambio, y por eso la DP de la §2 tiene que probar todas las raíces. |
