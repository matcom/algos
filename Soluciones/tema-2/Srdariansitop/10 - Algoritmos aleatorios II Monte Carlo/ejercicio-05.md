# Pregunta 5: 

★ Karger y Stein proponen lo siguiente. Si $n \le 6$, se resuelve por fuerza bruta. Si no, sea $t = \lceil 1 + n/\sqrt2 \rceil$: se contrae al azar hasta que quedan $t$ vértices, dos veces de forma independiente, se aplica el algoritmo por recursión a cada uno de los dos multigrafos y se devuelve el menor de los dos cortes. (a) Demuestra que un corte mínimo fijado sobrevive a una contracción hasta $t$ vértices con probabilidad al menos $1/2$. (b) Suponiendo que contraer hasta $t$ vértices cuesta $O(n^2)$, escribe la recurrencia del tiempo y resuélvela. (c) Escribe una recurrencia para $P(n)$, la probabilidad de devolver un corte mínimo fijado, y demuestra una cota inferior para $P(n)$ en función de $n$. (d) ¿Cuántas repeticiones independientes hacen falta para error a lo sumo $1/n$, y cuánto cuesta el total? Compáralo con §11.

---

Notación: $\lambda$ es el valor del corte mínimo y $C$ el corte mínimo fijado; $t(n) = \lceil 1 + n/\sqrt2 \rceil$. Para $n \ge 7$, $t(n) \le n - 1$, porque $1 + n/\sqrt2 \le n - 1$ equivale a $n(1 - 1/\sqrt2) \ge 2$, es decir $n \ge 6.83$. Así que la recursión siempre achica el multigrafo.

## (a) Un corte fijado sobrevive con probabilidad al menos $1/2$

**Lema (de la demostración de la §10).** Si quedan $i$ grupos y ninguna arista de $C$ se contrajo todavía, la siguiente contracción toca una arista de $C$ con probabilidad a lo sumo $2/i$.

*Demostración.* Cada grupo solo es un corte del multigrafo contraído, que también es un corte del original, así que su grado es al menos $\lambda$, y hay al menos $i\lambda/2$ aristas que no son lazos. La siguiente arista contraída es uniforme entre ellas, y $C$ tiene $\lambda$. La probabilidad es a lo sumo $\lambda/(i\lambda/2) = 2/i$. $\square$

**Teorema.** Contraer al azar de $n \ge 7$ vértices hasta $t = t(n)$ conserva $C$ con probabilidad al menos $1/2$.

*Demostración.*

1. Por el lema, paso a paso, con $i = n, n - 1, \dots, t + 1$ grupos:
   $$\Pr[C \text{ sobrevive}] \ge \prod_{i=t+1}^{n}\Big(1 - \frac{2}{i}\Big) = \prod_{i=t+1}^{n} \frac{i-2}{i} = \frac{t(t-1)}{n(n-1)},$$
   porque el producto es telescópico: los numeradores son $t - 1, \dots, n - 2$ y los denominadores, $t + 1, \dots, n$, y solo quedan $t(t-1)$ arriba y $n(n-1)$ abajo.
2. Por la definición de $t$, $t - 1 \ge n/\sqrt2$ y $t \ge 1 + n/\sqrt2$. Entonces
   $$t(t-1) \ge \Big(1 + \frac{n}{\sqrt2}\Big)\frac{n}{\sqrt2} = \frac{n}{\sqrt2} + \frac{n^2}{2} > \frac{n^2}{2} > \frac{n(n-1)}{2}.$$
3. Dividiendo por $n(n-1)$: $\Pr[C \text{ sobrevive}] > 1/2$. $\blacksquare$

**Comprobación.** El script calcula $t(t-1)/(n(n-1))$ con fracciones exactas para $n = 7, \dots, 20\,000$: nunca baja de $1/2$, y el mínimo es $0.5001$ (en $n = 19\,980$). Por ejemplo, con $n = 100$, $t = 72$ y la supervivencia es $0.516$. En el ciclo, el producto del paso 1 es una igualdad (ejercicio 4), así que la cota es exacta ahí.

## (b) El tiempo

La recursión hace dos contracciones de costo $O(n^2)$ y dos llamadas sobre $t(n)$ vértices:
$$T(n) = 2\,T(t(n)) + c\,n^2 \quad (n \ge 7), \qquad T(n) = O(1) \quad (n \le 6).$$

**Teorema.** $T(n) = O(n^2 \log n)$.

*Demostración.*

1. *Los tamaños.* Los tamaños por nivel no dependen del azar: $m_0 = n$, $m_{j+1} = t(m_j)$. Sea $\alpha = 4 + 2\sqrt2 \approx 6.83$, que cumple $\alpha(1 - 1/\sqrt2) = 2$. Como $t(m) < 2 + m/\sqrt2$,
   $$t(m) - \alpha < \frac{m}{\sqrt2} + 2 - \alpha = \frac{m - \alpha}{\sqrt2},$$
   y por inducción $m_j - \alpha < (n - \alpha)/2^{j/2} < n/2^{j/2}$.
2. *La profundidad.* Sea $D$ la cantidad de niveles con contracción. El último, $j = D - 1$, tiene $m_{D-1} \ge 7$, así que $7 - \alpha = 3 - 2\sqrt2 \approx 0.172$ es menor que $n/2^{(D-1)/2}$. Despejando, $D < 2\log_2 n + 6.1$.
3. *El costo por nivel.* En el nivel $j$ hay $2^j$ llamadas, cada una de costo $c\,m_j^2 \le c(\alpha + n/2^{j/2})^2 \le 2c(\alpha^2 + n^2/2^j)$. El nivel cuesta a lo sumo $2c(\alpha^2 2^j + n^2)$.
4. *El total.* Sumando los $D$ niveles: $2cDn^2 + 2c\alpha^2 2^D$. Por el paso 2, $2^D < 2^{6.1} n^2 < 70n^2$. Las $2^D$ hojas cuestan $O(1)$ cada una. Así que $T(n) \le 2cDn^2 + O(n^2) = O(n^2 \log n)$. $\blacksquare$

También es $\Omega(n^2 \log n)$: como $m_j \ge n/2^{j/2}$, cada nivel cuesta al menos $c\,n^2$, y hay $D \ge 2\log_2 n - O(1)$ niveles. Es el caso del teorema maestro con $a = 2$, $b = \sqrt2$ y $n^{\log_b a} = n^2$, del mismo orden que el trabajo por nivel.

El script calcula $D(n)$ exactamente: $D(100) = 12$ (la cadena es $100 \to 72 \to 52 \to 38 \to 28 \to 21 \to 16 \to 13 \to 11 \to 9 \to 8 \to 7 \to 6$), $D(1\,000) = 19$ y $D(10^6) = 39$. Hasta $10^6$, $D(n) \le 2\log_2 n - 0.54$, por debajo de la cota del paso 2.

Para que contraer cueste $O(n^2)$, el script guarda el multigrafo como una **matriz de pesos** (las aristas paralelas son un peso). Cada contracción elige una arista uniforme en $O(n)$ (un extremo con probabilidad proporcional a su grado, el otro proporcional al peso) y funde dos filas en $O(n)$. Con una lista de aristas no alcanzaría: las aristas paralelas no se fusionan, y cada copia arrastraría las $\Theta(n^2)$ aristas del grafo original. En $K_n$, el costo medido de una corrida dividido por $n^2\log_2 n$ va de 26 a 115 para $n = 8, \dots, 128$, sin una tendencia clara (figura 3). Son cinco puntos y no prueban nada, pero son compatibles con el teorema.

## (c) La probabilidad de éxito

Sea $P(n)$ el ínfimo, sobre los multigrafos de $n$ vértices y sus cortes mínimos $C$, de la probabilidad de que $C$ llegue intacto (ninguna de sus aristas contraída) a **alguna** hoja de la recursión. Si eso pasa, esa hoja ve a $C$ como un corte de valor $\lambda$, la fuerza bruta devuelve un corte de valor $\lambda$, y el mínimo final también vale $\lambda$. El algoritmo devuelve entonces **un** corte mínimo. Si hay empates, puede devolver otro corte del mismo valor y no $C$; por eso la cantidad que se acota es la llegada de $C$ a una hoja, que es lo que la §10 llama acertar.

**La recurrencia.**
$$P(n) = 1 \quad (n \le 6), \qquad P(n) \ge 1 - \Big(1 - \tfrac12 P(t(n))\Big)^2 \quad (n \ge 7).$$

*Demostración.* Si $n \le 6$, la fuerza bruta mira todos los cortes. Si $n \ge 7$, en cada una de las dos ramas $C$ sobrevive a la contracción con probabilidad al menos $1/2$, por (a). Si sobrevive, sigue siendo un corte mínimo del multigrafo contraído $H$: vale $\lambda$, y todo corte de $H$ es un corte del original, así que vale al menos $\lambda$. La recursión sobre $H$ lo lleva a una hoja con probabilidad al menos $P(t)$. Cada rama acierta con probabilidad al menos $\frac12 P(t)$. Las dos ramas usan azar independiente, así que fallan las dos con probabilidad a lo sumo $(1 - \frac12 P(t))^2$. $\square$

**Teorema.** $P(n) \ge \dfrac{2}{D(n) + 2} \ge \dfrac{1}{\log_2 n + 5}$ para todo $n \ge 2$. En particular, $P(n) = \Omega(1/\log n)$.

*Demostración.*

1. Sea $f(x) = 1 - (1 - x/2)^2 = x - x^2/4$, creciente en $[0, 2]$. Definimos $x_0 = 1$ y $x_{k+1} = f(x_k)$.
2. *$x_k \ge 2/(k+2)$, por inducción.* Vale en $k = 0$. Si vale en $k$, como $f$ es creciente,
   $$x_{k+1} \ge f\Big(\frac{2}{k+2}\Big) = \frac{2}{k+2} - \frac{1}{(k+2)^2} = \frac{2k + 3}{(k+2)^2} \ge \frac{2}{k+3},$$
   porque $(2k+3)(k+3) = 2k^2 + 9k + 9 \ge 2k^2 + 8k + 8 = 2(k+2)^2$.
3. *$P(n) \ge x_{D(n)}$, por inducción en $D(n)$.* Si $D(n) = 0$, $P(n) = 1 = x_0$. Si no, $D(t(n)) = D(n) - 1$, y por la recurrencia y la monotonía de $f$, $P(n) \ge f(P(t(n))) \ge f(x_{D(n)-1}) = x_{D(n)}$.
4. Con el paso 2 de (b), $D(n) + 2 < 2\log_2 n + 8.1 \le 2\log_2 n + 10$ (y si $n \le 6$, $D(n) = 0$), así que $P(n) \ge 2/(2\log_2 n + 10) = 1/(\log_2 n + 5)$. $\blacksquare$

**Lo que muestran los números.** En el ciclo, la supervivencia por nivel es exactamente $t(t-1)/(n(n-1))$ (ejercicio 4), y la recurrencia es una igualdad. El script la itera: $P(100) = 0.415$, $P(1\,000) = 0.254$, $P(10^4) = 0.177$, contra la cota $2/(D+2)$ de $0.143$, $0.095$ y $0.071$. Una corrida de la contracción básica da $2/(n(n-1))$: $2.0 \cdot 10^{-4}$, $2.0 \cdot 10^{-6}$ y $2.0 \cdot 10^{-8}$. Simulando Karger-Stein sobre $C_{12}$, $C_{24}$, $C_{48}$ y $C_{96}$, la frecuencia con que el corte fijado llega a una hoja es $0.863$, $0.621$, $0.545$ y $0.433$, contra los valores exactos $0.864$, $0.624$, $0.538$ y $0.433$ (figura 2). En dos $K_{10}$ unidas por una arista, Karger-Stein devolvió el valor 1 en las 300 corridas, y la contracción básica en 2 030 de 3 000.

## (d) Repeticiones y costo total

Se corre Karger-Stein $N$ veces, con monedas nuevas, y se devuelve el menor corte. El valor devuelto nunca es menor que $\lambda$, así que el error es de un solo lado, como en la §11: se equivoca solo si las $N$ corridas fallan,
$$\Pr[\text{fallan las } N] \le (1 - P(n))^N \le e^{-P(n) N} \le \frac1n \quad\text{si}\quad N \ge \frac{\ln n}{P(n)}.$$
Por (c), basta $N = \big\lceil \tfrac{D(n) + 2}{2} \ln n \big\rceil = O(\log^2 n)$. Para $n = 100$, $1\,000$ y $10^4$ son 33, 73 y 129 corridas, contra las $\lceil \binom n2 \ln n \rceil$ de la §11: 22 796, 3 450 424 y 460 470 967.

**Costo total:** $N \cdot T(n) = O(\log^2 n) \cdot O(n^2 \log n) = O(n^2 \log^3 n)$, la cota que cita la §11.

**Comparación con la §11.** La contracción básica repetida cuesta $O(n^2 m \log n \log^* n)$ para error $1/n$, y los flujos de la §8, $O(m^2)$. Karger-Stein no depende de $m$, porque la matriz de pesos ya resume las aristas paralelas.

- Contra la básica, gana por un factor $m \log^* n/\log^2 n$, que es grande salvo en grafos muy ralos.
- Contra los flujos, en un grafo denso ($m = \Theta(n^2)$) es $O(n^2 \log^3 n)$ contra $O(n^4)$. En grafos ralos ($m = O(n)$), $O(m^2) = O(n^2)$ es menor.

La mejora sale de lo que dice la §11: el riesgo de la contracción está al final. Karger-Stein hace una sola vez la parte segura (de $n$ a $n/\sqrt2$, supervivencia $\ge 1/2$) y repite solo la arriesgada, duplicándola en cada nivel.

**Conclusión.** (a) Contraer hasta $t = \lceil 1 + n/\sqrt2 \rceil$ conserva el corte con probabilidad $t(t-1)/(n(n-1)) > 1/2$. (b) $T(n) = 2T(t) + O(n^2)$ da $\Theta(n^2 \log n)$, porque cada uno de los $O(\log n)$ niveles cuesta $O(n^2)$. (c) $P(n) \ge 1 - (1 - P(t)/2)^2$ da $P(n) \ge 2/(D(n) + 2) \ge 1/(\log_2 n + 5)$. (d) Con $O(\log^2 n)$ repeticiones el error es $\le 1/n$, y el total es $O(n^2 \log^3 n)$, contra $O(n^2 m \log n \log^* n)$ de la contracción básica y $O(m^2)$ de los flujos.

## Código

`extra 05/generate.py` implementa Karger-Stein sobre una matriz de pesos y lleva la cuenta de qué lado del corte fijado tiene cada grupo, para saber si el corte llega intacto a una hoja. La salida está en `salida.txt`; la corrida entera tarda unos 7 minutos, casi todos en las simulaciones.

**`fig1_supervivencia.png` (la parte (a)).** $t(t-1)/(n(n-1))$ para $n = 7, \dots, 2\,000$, en escala logarítmica, siempre sobre la línea de $1/2$, a la que se acerca cuando $n$ crece.

**`fig2_probabilidad.png` (la parte (c)).** En escala log-log: $P(n)$ exacta en el ciclo (verde), la cota demostrada $2/(D(n)+2)$ (rojo), los puntos simulados de Karger-Stein con su intervalo de confianza (azul) y una corrida básica, $2/(n(n-1))$ (naranja). Las dos primeras curvas caen como $1/\log n$; la básica, como $1/n^2$. Respalda la demostración, pero no la sustituye.

**`fig3_costo.png` (la parte (b), experimental).** Las operaciones contadas en una corrida sobre $K_n$, divididas por $n^2\log_2 n$, para $n = 8, 16, 32, 64, 128$: oscilan entre 26 y 115.
