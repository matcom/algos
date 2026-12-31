# Pregunta 2: 

Diseña una máquina no determinista que acepte las cadenas sobre $\{0, 1\}$ con dos ceros seguidos, adivinando dónde empiezan. Escribe la tabla de una rama que acepta $1001$. Elige la ventana del paso en que la máquina adivina y muestra que es legal dando un par real (configuración y sucesora) donde aparece.

---

**Modelo (capítulo 17, §2 a §4).** Una máquina no determinista tiene $\delta(q, a) \subseteq Q \times \Gamma \times \{-1, +1\}$, y acepta si **alguna** rama llega al estado de aceptación. En la tabla, cada fila es $\#$, la cinta con el estado escrito justo antes de la celda que lee el cabezal, y $\#$. Si una rama se detiene, su fila se repite. Una ventana de $2 \times 3$ es **legal** si aparece, en las mismas columnas, en algún par (configuración, sucesora) de la máquina, o en (configuración detenida, ella misma).

## La máquina

$Q = \{q_0, q_1, q_a\}$, $\Gamma = \{0, 1, \_\}$, inicial $q_0$, aceptación $q_a$:

| estado | lee | transiciones |
|---|---|---|
| $q_0$ | $0$ | $(q_0, 0, +1)$ o $(q_1, 0, +1)$ |
| $q_0$ | $1$ | $(q_0, 1, +1)$ |
| $q_1$ | $0$ | $(q_a, 0, +1)$ |
| $q_1$ | $1$ o $\_$ | ninguna: se detiene sin aceptar |
| $q_0$ | $\_$ | ninguna: se detiene sin aceptar |

En $q_0$ la máquina avanza. Cada vez que lee un 0 puede **adivinar** que ahí empieza el par, y pasa a $q_1$, que acepta si el siguiente símbolo también es 0.

**Lema.** La máquina acepta $w$ si y solo si $w$ contiene $00$.

*Demostración.*

(⇐) Si $w_k w_{k+1} = 00$, la rama que se queda en $q_0$ durante los primeros $k - 1$ pasos llega a la posición $k$ con el cabezal sobre $w_k = 0$. Ahí elige $q_1$, lee $w_{k+1} = 0$ y pasa a $q_a$.

(⇒) La única transición a $q_a$ es leer 0 en $q_1$, y a $q_1$ solo se entra leyendo 0 en $q_0$. Como el cabezal siempre se mueve a la derecha, esos dos 0 están en celdas consecutivas de la entrada. $\square$

## La tabla de una rama que acepta $1001$

Con $t = 4$ la tabla tiene $5$ filas y $8$ columnas. En el árbol de cómputo, $q_0$ lee el primer 0 en el paso 1 y la máquina se ramifica:

- la rama que adivina ahí lee el segundo 0 y acepta;
- la que sigue en $q_0$ vuelve a ramificarse en el segundo 0, y sus dos ramas terminan sin aceptar.

La rama que acepta:

| fila | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| 0 | # | $q_0$ | 1 | 0 | 0 | 1 | _ | # |
| 1 | # | 1 | $q_0$ | 0 | 0 | 1 | _ | # |
| 2 | # | 1 | 0 | $q_1$ | 0 | 1 | _ | # |
| 3 | # | 1 | 0 | 0 | $q_a$ | 1 | _ | # |
| 4 | # | 1 | 0 | 0 | $q_a$ | 1 | _ | # |

- Fila 0 a 1: lee 1 en $q_0$ y avanza.
- Fila 1 a 2: lee 0 en $q_0$ y **adivina**, pasa a $q_1$.
- Fila 2 a 3: lee 0 en $q_1$ y acepta.
- Fila 3 a 4: $q_a$ no tiene transiciones, así que la fila se repite.

## La ventana del paso en que adivina

Es la ventana entre las filas 1 y 2, en las columnas 2 a 4:

$$\begin{array}{|c|c|c|} \hline q_0 & 0 & 0 \\ \hline 0 & q_1 & 0 \\ \hline \end{array}$$

**Es legal.** Aparece en el par real

$$\#\ q_0\ 0\ 0\ \# \;\longrightarrow\; \#\ 0\ q_1\ 0\ \#,$$

en las columnas 1 a 3: la configuración con cinta $00$ y el cabezal en la primera celda, y su sucesora por la transición $(q_1, 0, +1)$ de $\delta(q_0, 0)$. La ventana está en las mismas columnas de las dos filas, que es lo que pide la definición. También aparece, por supuesto, en el par de las filas 1 y 2 de la tabla.

**Lo que agrega el no determinismo.** Con la misma fila de arriba, $(q_0, 0, 0)$, la ventana con abajo $(0, q_0, 0)$ también es legal: es la otra elección de $\delta(q_0, 0)$. En cambio, la ventana con abajo $(0, q_a, 0)$ no es legal, porque ningún paso lleva de $q_0$ a $q_a$. La fórmula no elige entre las dos ramas: acepta las dos ventanas, y $\varphi_w$ es satisfacible si **alguna** tabla las cumple todas.

**Comprobación.**

- La máquina acepta exactamente las cadenas con $00$: 0 diferencias en las 510 cadenas de largo 1 a 8.
- La máquina tiene 241 ventanas legales de las $7^6 = 117\,649$ posibles. Son las mismas con 4, 5 y 6 celdas de cinta.
- Las 24 ventanas de la tabla de arriba son legales.
- Con la construcción del capítulo ($K = 643$ cláusulas por ventana para esta máquina), $\varphi_w$ para $1001$ tiene 280 variables y 16 321 cláusulas.
- Decidida con un DPLL, $\varphi_w$ coincide con la máquina en las 62 cadenas de largo 1 a 5.

**Conclusión.** La máquina recorre la entrada en $q_0$ y en cada 0 puede adivinar que empieza el par. Con $1001$, la rama que adivina en el paso 1 acepta en el paso 2. La ventana de ese paso, $(q_0, 0, 0)$ arriba y $(0, q_1, 0)$ abajo, es legal porque aparece en el par real $\#\,q_0\,0\,0\,\# \to \#\,0\,q_1\,0\,\#$.

## Código

`extra 02/generate.py` implementa la máquina, el árbol de cómputo, la rama que acepta $1001$, las ventanas legales y la fórmula del capítulo con un DPLL. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_tabla.png` (la tabla y la ventana).** La tabla de la rama que acepta $1001$, con los estados coloreados y la ventana del paso en que adivina marcada en rojo.

**`fig2_arbol.png` (la tabla de una rama que acepta).** El árbol de cómputo con $1001$: la máquina se ramifica en cada 0 que lee en $q_0$, y solo la rama que adivina en el primer 0 acepta.
