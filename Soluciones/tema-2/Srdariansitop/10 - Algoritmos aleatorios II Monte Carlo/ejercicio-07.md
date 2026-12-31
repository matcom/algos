# Pregunta 7: 

Te dan dos polinomios $P$ y $Q$ en las variables $x_1, \dots, x_m$, cada uno como una expresión con sumas, restas y productos, por ejemplo $\big((x_1 + x_2)(x_1 - x_3) + x_2 x_3\big)\,(x_1 + x_2 + x_3)$, de largo $s$ y grado total a lo sumo $d$. Expandirlos puede producir un número exponencial de términos. Usa sin demostrar el lema de Schwartz-Zippel (J. T. Schwartz, *Journal of the ACM* 27(4):701–717, 1980; R. Zippel, EUROSAM 1979): si $R$ es un polinomio no nulo de grado total $d$ sobre un cuerpo, y $r_1, \dots, r_m$ se eligen uniformes e independientes en un conjunto finito $S$ del cuerpo, entonces $\Pr[R(r_1, \dots, r_m) = 0] \le d/|S|$. Diseña un algoritmo Monte Carlo que decida si $P = Q$ como polinomios: di de qué lado es el error, cuánto cuesta en función de $s$, y qué tamaño de $S$ y cuántas rondas pides para error a lo sumo $10^{-6}$. ¿Por qué Freivalds es un caso particular, y con qué $d$?

---

## El algoritmo

Sea $R = P - Q$. Entonces $P = Q$ como polinomios si y solo si $R$ es el polinomio nulo, y $R$ tiene grado total a lo sumo $d$. Trabajamos sobre los racionales (un cuerpo) con $S = \{1, 2, \dots, N\}$.

**Una ronda.** Sortear $r_1, \dots, r_m$ uniformes e independientes en $S$, evaluar $P(r)$ y $Q(r)$ **siguiendo las expresiones**, sin expandir, con aritmética entera exacta. Si $P(r) \ne Q(r)$, responder "distintos"; si no, "iguales".

**Varias rondas.** Repetir $k$ veces con sorteos nuevos e independientes. Responder "distintos" si alguna ronda lo dice, e "iguales" si no.

## De qué lado es el error

**Teorema.** Si $P = Q$, el algoritmo responde "iguales" siempre. Si $P \ne Q$, responde "iguales" con probabilidad a lo sumo $(d/|S|)^k$.

*Demostración.*

1. Si $P = Q$, $R$ es nulo y $P(r) = Q(r)$ en todo punto: ninguna ronda dice "distintos".
2. Si una ronda encuentra $P(r) \ne Q(r)$, el punto $r$ demuestra que $P \ne Q$: "distintos" siempre es verdad, y el error es de un solo lado, como en Freivalds.
3. Si $P \ne Q$, $R$ es no nulo de grado total $d' \le d$. Una ronda dice "iguales" exactamente cuando $R(r) = 0$, y por Schwartz-Zippel eso pasa con probabilidad a lo sumo $d'/|S| \le d/|S|$. (Si $d' = 0$, $R$ es una constante no nula y nunca se anula.)
4. Las rondas usan sorteos independientes, así que, como en el teorema de la §5, las $k$ dicen "iguales" con probabilidad a lo sumo $(d/|S|)^k$. $\blacksquare$

## Cuánto cuesta

Cada expresión se evalúa con una operación aritmética por nodo interno: **$O(s)$ operaciones por ronda**, contra el número de términos de la expansión, que puede ser exponencial. Por ejemplo, $(x_1 + y_1)(x_2 + y_2)\cdots(x_m + y_m)$ tiene largo $s = 4m + 1$ en el árbol del script, pero su expansión tiene $2^m$ términos. Con $m = 16$, se evalúa con 32 operaciones y se expande en 65 536 términos (figura 2).

**El tamaño de los números.** Las operaciones son sobre enteros que crecen. Si las hojas (constantes y valores de $S$) tienen a lo sumo $B$ bits, una suma suma 1 bit al mayor de sus dos operandos y un producto suma las longitudes. Por inducción sobre el árbol, un subárbol con $\ell$ hojas da un valor de a lo sumo $\ell(B + 1)$ bits. Entonces todos los números tienen $O(s(B + 1))$ bits, con $B = O(\log N + \log c_{\max})$, y el costo total es polinomial en $s$ y $\log N$. Con números de tamaño acotado (en una palabra de máquina), son $O(s)$ operaciones por ronda.

## Tamaño de $S$ y rondas para error $\le 10^{-6}$

Hay que elegir $|S|$ y $k$ con $(d/|S|)^k \le 10^{-6}$. El script comprueba cada caso con fracciones exactas, con $k$ y con $k - 1$:

| $|S|$ | cota por ronda | rondas $k$ | por qué $k - 1$ no alcanza |
|---|---|---|---|
| $2d$ | $1/2$ | 20 | $2^{-20} \approx 9.54 \cdot 10^{-7} \le 10^{-6} < 2^{-19} \approx 1.91 \cdot 10^{-6}$ |
| $10d$ | $1/10$ | 6 | $10^{-6} \le 10^{-6} < 10^{-5}$ |
| $1000d$ | $1/1000$ | 2 | $10^{-6} \le 10^{-6} < 10^{-3}$ |
| $10^6 d$ | $10^{-6}$ | 1 | — |

Nuestra elección: **$S = \{1, \dots, 10^6 d\}$ y una sola ronda.** Agrandar $S$ solo cuesta unos $\log_2 10^6 \approx 20$ bits más en cada hoja, mientras que cada ronda extra repite las $O(s)$ operaciones. Si se quieren números chicos, $|S| = 2d$ con 20 rondas también cumple.

## Comprobación

- En el ejemplo del enunciado ($s = 17$ en el árbol, $d = 3$), la expansión es $x_1^3 + 2x_1^2x_2 + x_1x_2^2 - x_1x_3^2$. Contra esa expansión, el algoritmo dice "iguales" en las 20 corridas. Contra la expansión más $(x_1 - x_2)(x_2 - x_3)x_3$, con $|S| = 6 = 2d$, una ronda se deja engañar en una fracción exacta de $11/36$ de los puntos de $S^3$ (los que tienen $x_1 = x_2$ o $x_2 = x_3$), por debajo de la cota $1/2$. Con 20 rondas, se engañó 0 veces en 1 000 corridas.
- En 400 pares de expresiones al azar (la mitad, idénticas por construcción), con $|S| = 2d$ y 20 rondas, la respuesta coincide con la expansión las 400 veces.
- En 267 polinomios no nulos al azar, la fracción **exacta** de ceros en $S^m$ nunca pasa $d/|S|$, y la familia $R = (x_1 - 1)\cdots(x_1 - d)$ la alcanza: se anula exactamente cuando $x_1 \in \{1, \dots, d\}$, una fracción $d/N$ (figura 1). La cota de Schwartz-Zippel no se puede mejorar en general.

## Freivalds como caso particular

Sea $D = AB - C$. Para $r = (r_1, \dots, r_n)$, cada coordenada de $Dr$,
$$R_i(r_1, \dots, r_n) = \sum_{j} D_{ij}\, r_j,$$
es un polinomio de grado total **$d = 1$** en las variables $r_j$, y $AB = C$ si y solo si todos los $R_i$ son nulos. Freivalds evalúa $Dr = A(Br) - Cr$ en un punto, sin calcular $D$ ni $AB$. Evaluar en vez de expandir es la misma idea que arriba: $A(Br)$ cuesta $O(n^2)$, y calcular $AB$, mucho más. Si $D \ne 0$, alguna fila $R_i$ es un polinomio no nulo de grado 1, y con $S = \{0, 1\}$ Schwartz-Zippel da $\Pr[R_i(r) = 0] \le 1/2$: es el teorema de la §4. Con $S = \{0, \dots, q - 1\}$ da $1/q$, la cota del ejercicio 1.

**Conclusión.** Se evalúan $P$ y $Q$ en un punto al azar de $S^m$, siguiendo las expresiones, en $O(s)$ operaciones. El error es solo responder "iguales" cuando son distintos, con probabilidad a lo sumo $d/|S|$ por ronda. Con $|S| = 10^6 d$ basta una ronda para error $\le 10^{-6}$, y con $|S| = 2d$, 20 rondas. Freivalds es el caso $d = 1$, con $S = \{0, 1\}$: la cota $1/2$ de la §4 es $d/|S|$.

## Código

`extra 07/generate.py` representa cada polinomio como un árbol de expresión, lo evalúa en un punto y, para comprobar, lo expande en un diccionario de monomios. La salida está en `salida.txt`.

**`fig1_ceros_vs_cota.png` (comprobación experimental).** Para cada polinomio no nulo al azar, la fracción exacta de puntos de $S^m$ donde se anula, contra $d/|S|$: todos los puntos azules quedan bajo la diagonal, y los de la familia $(x_1 - 1)\cdots(x_1 - d)$ (naranja) caen sobre ella. Respalda el uso del lema, pero no lo sustituye.

**`fig2_expandir_vs_evaluar.png` (el costo).** Para $(x_1 + y_1)\cdots(x_m + y_m)$, en escala logarítmica: los términos de la expansión crecen como $2^m$, mientras que el largo $s$ y las operaciones para evaluar crecen linealmente.
