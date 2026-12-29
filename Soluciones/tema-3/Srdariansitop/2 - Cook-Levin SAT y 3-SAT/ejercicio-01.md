# Pregunta 1: 

Para una máquina con $|Q|$ estados y alfabeto de cinta $\Gamma$ que corre $t$ pasos, y $K$ cláusulas por ventana, escribe el número exacto de variables, de cláusulas y de literales de $\varphi_w$, familia por familia. Comprueba tus cuentas contra las 240 variables y 11 353 cláusulas de la §7 para $t = 4$.

---

**La construcción (capítulo 17, §3 a §5).** La tabla tiene $t + 1$ filas (de $0$ a $t$) y $t + 4$ columnas. Cada fila es una configuración: un borde $\#$, las $t + 1$ celdas de la cinta con el estado insertado justo antes de la celda que lee el cabezal, y otro $\#$. El alfabeto de la tabla es $Q \cup \Gamma \cup \{\#\}$, de tamaño

$$C = |Q| + |\Gamma| + 1,$$

y hay una variable $x_{i,j,s}$ por celda $(i, j)$ y símbolo $s$. Llamamos

$$N = (t + 1)(t + 4)$$

al número de celdas, $F \subseteq Q$ a los estados de aceptación, y $\Lambda$ a los literales de las $K$ cláusulas de una ventana.

## Variables

$$\#\text{variables} = C \cdot N = (|Q| + |\Gamma| + 1)(t + 1)(t + 4).$$

## Cláusulas y literales, familia por familia

**$\varphi_{\text{celda}}$** (cada celda tiene exactamente un símbolo). Por celda hay una cláusula "al menos uno" con $C$ literales y una cláusula $(\lnot x_{i,j,s} \lor \lnot x_{i,j,r})$ por cada par $s \ne r$, con 2 literales.

- cláusulas: $N\left(1 + \binom{C}{2}\right)$;
- literales: $N\left(C + 2\binom C2\right) = N\,C^2$, porque $C + C(C - 1) = C^2$.

**$\varphi_{\text{inicio}}$** (la fila 0 es la configuración inicial). Una cláusula unitaria por columna de la fila 0:

- cláusulas: $t + 4$;
- literales: $t + 4$.

**$\varphi_{\text{acepta}}$** (un estado de aceptación aparece en algún lado). Una sola cláusula con todas las $x_{i,j,q}$, $q \in F$:

- cláusulas: $1$;
- literales: $|F| \cdot N$.

**$\varphi_{\text{mov}}$** (todas las ventanas de $2 \times 3$ son legales). Hay una ventana por cada par de filas consecutivas ($t$ pares) y cada columna central $j = 1, \dots, t + 2$, así que son $t(t + 2)$ ventanas, cada una con $K$ cláusulas y $\Lambda$ literales:

- cláusulas: $t(t + 2)\,K$;
- literales: $t(t + 2)\,\Lambda$.

**Qué valen $K$ y $\Lambda$.** Dependen de la máquina, a través de su conjunto de ventanas legales. Con la agrupación del capítulo, para cada una de las $C^3$ tuplas $a$ de la fila de arriba, sea $B(a)$ el conjunto de filas de abajo legales con $a$ y $S_k(a)$ los símbolos que aparecen en la columna $k$ de $B(a)$. Entonces

$$K = \sum_{a:\ B(a) = \varnothing} 1 \;+\; \sum_{a:\ B(a) \ne \varnothing} \Big(3 + \big|S_1(a) \times S_2(a) \times S_3(a)\big| - |B(a)|\Big),$$

$$\Lambda = \sum_{a:\ B(a) = \varnothing} 3 \;+\; \sum_{a:\ B(a) \ne \varnothing} \Big(\sum_{k=1}^{3} \big(3 + |S_k(a)|\big) + 6\,\big(|S_1 \times S_2 \times S_3| - |B(a)|\big)\Big).$$

Una tupla de arriba sin ventana legal da una cláusula de 3 literales, que la prohíbe. Una con ventanas legales da una cláusula por columna, "arriba no es $a$, o abajo en la columna $k$ hay un símbolo de $S_k(a)$", con $3 + |S_k(a)|$ literales, y una cláusula de 6 literales por cada combinación de abajo que esté en el producto pero no sea legal. Sin agrupar, $K$ sería $C^6 - |\text{legales}|$ cláusulas de 6 literales.

**Total.**

$$\#\text{cláusulas} = N\left(1 + \tbinom C2\right) + (t + 4) + 1 + t(t + 2)\,K,$$

$$\#\text{literales} = N\,C^2 + (t + 4) + |F|\,N + t(t + 2)\,\Lambda.$$

Las dos son $\Theta(t^2)$ con la máquina fija, porque $C$, $K$ y $\Lambda$ no dependen de $t$.

## Comprobación con la §7

Para la máquina del capítulo, $Q = \{q_0, q_a\}$, $\Gamma = \{0, 1, \_\}$ y $F = \{q_a\}$, así que $C = 6$ y $\binom 62 = 15$. El script reconstruye las ventanas legales: son 182 de las $6^6 = 46\,656$, con 4, 5, 6 o 7 celdas de cinta. De las 216 tuplas de arriba, 101 no tienen ventana legal y 115 sí. Para esta máquina ninguna combinación del producto $S_1 \times S_2 \times S_3$ es ilegal, así que

$$K = 101 + 3 \cdot 115 = 446, \qquad \Lambda = 1\,750.$$

Las 446 cláusulas son 101 de 3 literales, 302 de 4, 19 de 5 y 24 de 6.

Con $t = 4$: $N = 5 \cdot 8 = 40$.

| familia | cláusulas | literales |
|---|---|---|
| celda | $40 \cdot 16 = 640$ | $40 \cdot 36 = 1\,440$ |
| inicio | $8$ | $8$ |
| acepta | $1$ | $40$ |
| mov | $4 \cdot 6 \cdot 446 = 10\,704$ | $24 \cdot 1\,750 = 42\,000$ |
| **total** | **11 353** | **43 488** |

Las variables son $6 \cdot 40 = 240$, y las cláusulas son 11 353: las dos cifras de la §7. El script construye la fórmula para $t = 1, \dots, 8$, la cuenta cláusula por cláusula y comprueba que coincide con las fórmulas cerradas. Por ejemplo, con $t = 8$ son 648 variables, 37 421 cláusulas y 144 008 literales. Además, decide $\varphi_w$ con un DPLL para las 30 cadenas de largo 1 a 4 (con $t = |w|$), y la respuesta coincide con la de la máquina en todas.

**Crecimiento.** Con $t = 64$ son 1 954 693 cláusulas y con $t = 128$ son 7 694 021: el factor $3.94$ de la §7, cerca de $4 = 2^2$. Domina $\varphi_{\text{mov}}$, que con $t = 4$ ya tiene el 94 % de las cláusulas.

**Conclusión.** Con $C = |Q| + |\Gamma| + 1$ y $N = (t+1)(t+4)$, $\varphi_w$ tiene $CN$ variables y $N(1 + \binom C2) + (t + 4) + 1 + t(t + 2)K$ cláusulas, con $NC^2 + (t + 4) + |F|N + t(t + 2)\Lambda$ literales. Para la máquina del capítulo, con $K = 446$ y $\Lambda = 1\,750$, $t = 4$ da 240 variables, 11 353 cláusulas y 43 488 literales.

## Código

`extra 01/generate.py` reconstruye la máquina de la §2, sus ventanas legales, la FNC agrupada de una ventana y la fórmula completa. Cuenta variables, cláusulas y literales por familia, los compara con las fórmulas cerradas y decide la fórmula con un DPLL. La salida está en `salida.txt`. La comprobación respalda las cuentas, pero no las sustituye.

**`fig1_familias.png` (cláusulas y literales, familia por familia).** Cláusulas y literales de cada familia contra $t$, en escala log-log, junto a una recta $\propto t^2$. "mov" domina en las dos.

**`fig2_ventana.png` (qué valen $K$ y $\Lambda$).** Las 446 cláusulas de una ventana, agrupadas por número de literales.
