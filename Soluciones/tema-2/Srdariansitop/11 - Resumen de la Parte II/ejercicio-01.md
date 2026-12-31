# Pregunta 1: 

**[traza]** (capítulos 7 y 15) Alguien afirma que $(1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3.$ (a) Comprueba la afirmación como en el capítulo 15: evalúa los dos lados en $r = 4$ en $\mathbb Z_{17}$. (b) Encuentra todos los $r \in \mathbb Z_{17}$ para los que la comprobación dice "sí", y compara esa fracción con la cota $d/p$ del capítulo 7, §13. (c) Da un polinomio de grado 3, distinto del producto también en $\mathbb Z_{17}$, que pase la comprobación con la mayor probabilidad posible. ¿Alcanza la cota? ¿Qué afirmaciones falsas sobre los enteros no ve nunca la comprobación módulo 17? (d) ¿Cuántas rondas independientes hacen falta, según la cota, para que el error baje de $10^{-6}$? ¿Y si las rondas usan todas el mismo $r$?

---

Antes de empezar: el producto verdadero sobre los enteros es
$$(1 + 2x + 3x^2)(4 + 5x) = 4 + 13x + 22x^2 + 15x^3,$$
y la afirmación menos el producto da $R(x) = 2 - 3x + x^2 = (x - 1)(x - 2)$. La afirmación es falsa.

## (a) La comprobación en $r = 4$

En $\mathbb Z_{17}$:

- $1 + 2 \cdot 4 + 3 \cdot 16 = 57 \equiv 6$ y $4 + 5 \cdot 4 = 24 \equiv 7$, así que el lado izquierdo vale $6 \cdot 7 = 42 \equiv 8$.
- $6 + 10 \cdot 4 + 23 \cdot 16 + 15 \cdot 64 = 6 + 40 + 368 + 960 = 1\,374 \equiv 14$.

Como $8 \ne 14$, la comprobación dice **"no"**, y $r = 4$ es un testigo de que la afirmación es falsa: el "no" es siempre verdad, como en Freivalds.

## (b) Todos los $r$ en que dice "sí"

La comprobación dice "sí" exactamente cuando $R(r) \equiv 0 \pmod{17}$, es decir $(r - 1)(r - 2) \equiv 0$. Como 17 es primo, eso pasa si y solo si $r = 1$ o $r = 2$. Recorriendo los 17 valores, el script lo confirma: dice "sí" en $r \in \{1, 2\}$, una fracción de $2/17 \approx 0.118$.

**La cota del capítulo 7, §13.** Dos polinomios distintos de grado a lo sumo $d$ coinciden en a lo sumo $d$ puntos, así que la comprobación en un $r$ uniforme de $\mathbb Z_p$ se equivoca con probabilidad a lo sumo $d/p$. Aquí $d = 3$ y $p = 17$: la cota es $3/17 \approx 0.176$. La fracción real, $2/17$, queda por debajo, porque $R$ tiene grado 2: los dos lados tienen el mismo coeficiente principal, 15.

**Por qué vale la cota.** Si $R \ne 0$ en $\mathbb Z_p[x]$ tiene grado $d' \le d$, tiene a lo sumo $d'$ raíces. Si $a$ es raíz, dividir por $x - a$ da $R = (x - a)S$ con $\deg S = d' - 1$. Como $\mathbb Z_p$ es un cuerpo, $R(b) = 0$ con $b \ne a$ obliga a $S(b) = 0$, y por inducción $S$ tiene a lo sumo $d' - 1$ raíces.

## (c) El polinomio que más engaña

**Lo máximo posible es $3/17$.** Si $Q \ne P$ en $\mathbb Z_{17}$ y los dos tienen grado $\le 3$, $Q - P$ es no nulo de grado $\le 3$ y tiene a lo sumo 3 raíces, así que $Q$ pasa en a lo sumo 3 de los 17 valores.

**Uno que lo alcanza:**
$$Q = P + (x - 1)(x - 2)(x - 3) = -2 + 24x + 16x^2 + 16x^3,$$
de grado 3 (su coeficiente principal, 16, no es múltiplo de 17). $Q - P$ se anula exactamente en $r = 1, 2, 3$, y $Q$ pasa la comprobación con probabilidad $3/17$: **alcanza la cota**. El script recorre los $17^4 - 1 = 83\,520$ polinomios de grado $\le 3$ distintos del producto en $\mathbb Z_{17}$:

| pasa en | 0 valores | 1 | 2 | 3 | más de 3 |
|---|---|---|---|---|---|
| polinomios | 28 304 | 37 808 | 6 528 | 10 880 | 0 |

Los 10 880 que pasan en 3 valores son $P + c(x - a)(x - b)(x - e)$, con $\{a, b, e\}$ uno de los $\binom{17}{3} = 680$ tríos de raíces y $c \ne 0$ (16 valores). De grado exactamente 3 son los 10 200 con $15 + c \not\equiv 0$, es decir $c \ne 2$ ($680 \cdot 15$).

**Lo que nunca ve.** La comprobación trabaja módulo 17, así que solo ve $Q \bmod 17$. Una afirmación falsa sobre los enteros pasa en **los 17 valores**, con probabilidad 1, si y solo si todos los coeficientes de $Q - P$ son múltiplos de 17: es decir, si $Q \equiv P$ coeficiente a coeficiente. Por ejemplo, $21 + 13x + 22x^2 + 15x^3$ (el término constante corrido en 17) pasa siempre. Si $Q \not\equiv P$, la parte anterior acota el error por $3/17$. No hay otro caso: con grado $\le 3 < 17$, dos polinomios distintos en $\mathbb Z_{17}[x]$ no pueden coincidir en todos los puntos.

## (d) Rondas

Con $k$ rondas independientes, cada una con su $r$ uniforme, la comprobación dice "sí" en todas con probabilidad a lo sumo $(3/17)^k$ (el teorema de la §5 del capítulo 15). El menor $k$ con $(3/17)^k < 10^{-6}$, decidido con fracciones exactas:
$$k = 8: \quad (3/17)^8 = \frac{6\,561}{6\,975\,757\,441} \approx 9.41 \cdot 10^{-7} < 10^{-6} \le (3/17)^7 \approx 5.33 \cdot 10^{-6}.$$

**Con el mismo $r$ en todas las rondas**, las $k$ rondas dan la misma respuesta: si $r$ es una raíz de $Q - P$, las $k$ dicen "sí". El error sigue siendo el de una ronda, hasta $3/17$ para el peor $Q$, sea cual sea $k$, y ningún número de rondas baja de $10^{-6}$. Es el error plantado de la §6 del capítulo 15: la independencia es la hipótesis que hace funcionar la amplificación. Simulado con el $Q$ de (c) y 200 000 repeticiones por $k$, las rondas independientes pasan en $0.177$, $0.031$, $0.0055$, $0.0010$, … (0 de 200 000 con $k = 7$ y $8$), y las de un mismo $r$, en $0.175$ a $0.177$ para todo $k$, alrededor de $3/17 \approx 0.176$.

**Conclusión.** En $r = 4$ los dos lados valen 8 y 14 módulo 17, y la comprobación dice "no". La afirmación difiere del producto en $(x - 1)(x - 2)$, así que solo $r = 1$ y $r = 2$ la dejan pasar: $2/17$, por debajo de la cota $3/17$. Un $Q$ de grado 3 como $P + (x-1)(x-2)(x-3)$ alcanza la cota, y nadie la supera. La comprobación módulo 17 no ve nunca las afirmaciones congruentes con el producto módulo 17. Para error $< 10^{-6}$ hacen falta 8 rondas independientes; con el mismo $r$, ningún número de rondas alcanza.

## Código

`extra 01/generate.py` evalúa con Horner módulo 17, recorre los $17^4$ polinomios de grado $\le 3$ y simula las dos maneras de repetir. La salida está en `salida.txt`.

**`fig1_los_17_valores.png` (la traza).** Los valores de los dos lados en cada $r \in \mathbb Z_{17}$, con $r = 4$ marcado: coinciden solo en $r = 1$ y $r = 2$ (bandas verdes).

**`fig2_cuantos_pasan.png` (la búsqueda exhaustiva).** Cuántos de los 83 520 polinomios distintos del producto pasan la comprobación en 0, 1, 2 y 3 valores de $r$; en rojo, los 10 880 que alcanzan la cota $3/17$. Ninguno pasa en 4 o más.

**`fig3_rondas.png` (repetir).** La fracción que pasa $k$ rondas, para el $Q$ de (c): con rondas independientes sigue a $(3/17)^k$, y con el mismo $r$ se queda en $3/17$.
