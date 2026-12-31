# Pregunta 4: 

Un circuito booleano es un grafo dirigido acíclico de entradas y compuertas Y, O y NO, con una salida. CIRCUIT-SAT pregunta si alguna entrada hace verdadera la salida. Con una variable nueva por compuerta (la transformación de Tseitin, de 1968), demuestra CIRCUIT-SAT $\le_p$ SAT con una fórmula de tamaño lineal en el circuito. Impleméntala y mide sus cláusulas sobre el circuito de la fórmula del ejercicio 3 para $n = 2, 4, \dots, 16$, contra las $2^n$ de la distributividad.

---

**Notación.** Un circuito $\mathcal C$ es una lista de nodos en orden topológico: las entradas $u_1, \dots, u_k$ y las compuertas $g = \lnot a$, $g = a \land b$ o $g = a \lor b$, donde $a$ y $b$ son nodos anteriores. La salida es el último nodo. Su tamaño es $|\mathcal C|$, el número de nodos. Con una compuerta de fan-in mayor que 2, se reemplaza por un árbol de compuertas binarias, lo que no cambia el tamaño en más de un factor constante.

## La transformación

Una variable por nodo: la de una entrada es la propia entrada, y la de una compuerta es nueva (la llamamos también $g$). Cada compuerta aporta cláusulas que dicen "$g$ vale lo que calcula la compuerta":

| compuerta | cláusulas | equivale a |
|---|---|---|
| $g = \lnot a$ | $(g \lor a)(\lnot g \lor \lnot a)$ | $g \leftrightarrow \lnot a$ |
| $g = a \land b$ | $(\lnot g \lor a)(\lnot g \lor b)(g \lor \lnot a \lor \lnot b)$ | $g \leftrightarrow a \land b$ |
| $g = a \lor b$ | $(g \lor \lnot a)(g \lor \lnot b)(\lnot g \lor a \lor b)$ | $g \leftrightarrow a \lor b$ |

Además, la cláusula unitaria $(s)$ para la salida $s$. Sea $T(\mathcal C)$ la conjunción de todo eso.

Para la compuerta Y: $(\lnot g \lor a)(\lnot g \lor b)$ es $g \to a \land b$, y $(g \lor \lnot a \lor \lnot b)$ es $a \land b \to g$. La O es la dual, y la NO es inmediata.

**Tamaño.** A lo sumo 3 cláusulas y 7 literales por compuerta, más una cláusula: $O(|\mathcal C|)$ cláusulas, literales y variables. Se escribe en una pasada por el circuito, en tiempo lineal.

## La equivalencia

**Lema.** Si una asignación $\sigma$ hace verdaderas las cláusulas de todas las compuertas, entonces, para todo nodo $v$, $\sigma(v)$ es el valor que el circuito calcula en $v$ con las entradas $\sigma(u_1), \dots, \sigma(u_k)$.

*Demostración.* Por inducción en el orden topológico. Para una entrada es la definición. Para una compuerta $g = a \land b$, por inducción $\sigma(a)$ y $\sigma(b)$ son los valores del circuito en $a$ y en $b$, y las cláusulas de $g$ son equivalentes a $g \leftrightarrow a \land b$, así que $\sigma(g) = \sigma(a) \land \sigma(b)$, que es el valor del circuito en $g$. Las compuertas O y NO son iguales. $\square$

**Teorema.** $\mathcal C$ es satisfacible si y solo si $T(\mathcal C)$ es satisfacible. Así que CIRCUIT-SAT $\le_p$ SAT, con una fórmula de tamaño lineal en el circuito.

*Demostración.*

(⇒) Sea $e$ una entrada con salida verdadera. Se define $\sigma$ dando a cada entrada su valor en $e$ y a cada compuerta el valor que el circuito le calcula con $e$. Cada compuerta cumple $g \leftrightarrow (\text{su función})$, así que sus cláusulas son verdaderas, y la salida es verdadera, así que $(s)$ también.

(⇐) Sea $\sigma$ que satisface $T(\mathcal C)$. Por el Lema, $\sigma(s)$ es el valor de la salida con las entradas $\sigma(u_1), \dots, \sigma(u_k)$, y $(s)$ dice que es verdadera. Entonces esas entradas satisfacen el circuito. $\blacksquare$

El Lema da algo más fuerte: dados los valores de las entradas, los de las compuertas quedan **forzados**. Los modelos de $T(\mathcal C)$ están en biyección con las entradas que hacen verdadera la salida.

**Por qué esto no contradice el ejercicio 3.** $T(\mathcal C)$ usa variables nuevas, así que no es **equivalente** al circuito sobre las variables originales, sino **equisatisfacible**: es satisfacible exactamente cuando el circuito lo es. La cota inferior del ejercicio 3 vale solo para FNC sobre las mismas $2n$ variables. Las variables de compuerta permiten nombrar subfórmulas en lugar de copiarlas, y es eso lo que evita la explosión.

## Medición

El circuito de $\varphi_n = (x_1 \land y_1) \lor \cdots \lor (x_n \land y_n)$ tiene $2n$ entradas, $n$ compuertas Y y una cadena de $n - 1$ compuertas O. Tseitin da

$$3n + 3(n - 1) + 1 = 6n - 2 \text{ cláusulas}, \qquad 4n - 1 \text{ variables}, \qquad 14n - 6 \text{ literales}.$$

| $n$ | Tseitin: cláusulas | Tseitin: literales | distributividad: cláusulas | distributividad: literales |
|---|---|---|---|---|
| 2 | 10 | 22 | 4 | 8 |
| 4 | 22 | 50 | 16 | 64 |
| 6 | 34 | 78 | 64 | 384 |
| 8 | 46 | 106 | 256 | 2 048 |
| 10 | 58 | 134 | 1 024 | 10 240 |
| 12 | 70 | 162 | 4 096 | 49 152 |
| 14 | 82 | 190 | 16 384 | 229 376 |
| 16 | 94 | 218 | 65 536 | 1 048 576 |

Con $n = 2$ la distributividad es más corta. Desde $n = 6$ en cláusulas, y desde $n = 4$ en literales, Tseitin es más corta, y con $n = 16$ usa 94 cláusulas contra 65 536.

**Comprobación.**

- En 400 circuitos al azar, con hasta 5 entradas y 8 compuertas, $T(\mathcal C)$ es satisfacible exactamente cuando el circuito lo es.
- En los mismos circuitos, sus modelos son exactamente una extensión de cada entrada buena, con los valores de compuerta que calcula el circuito.
- Para $\varphi_2$, $\varphi_3$ y $\varphi_4$, la fórmula de Tseitin tiene 7, 37 y 175 modelos, igual que el número de entradas que hacen verdadera la salida.

**Conclusión.** Una variable por compuerta y tres cláusulas que la atan a su función (dos para la NO) dan una FNC de tamaño lineal que es satisfacible si y solo si el circuito lo es. Así que CIRCUIT-SAT $\le_p$ SAT. Sobre el circuito del ejercicio 3, son $6n - 2$ cláusulas contra $2^n$: la explosión desaparece porque la fórmula ya no es equivalente sobre las variables originales, solo equisatisfacible.

## Código

`extra 04/generate.py` implementa circuitos, su evaluación y la transformación de Tseitin. La compara por fuerza bruta en circuitos al azar y mide las cláusulas sobre el circuito del ejercicio 3. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_clausulas.png` (medición).** Cláusulas de Tseitin ($6n - 2$) y de la distributividad ($2^n$) contra $n$, en escala logarítmica, junto a las $4n - 1$ variables.

**`fig2_circuito.png` (la transformación).** El circuito de $\varphi_3$, con las variables nuevas $g_1, \dots, g_5$ de sus compuertas y las cláusulas que aporta cada tipo de compuerta.
