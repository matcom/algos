# Pregunta 10: 

Supón un algoritmo para un problema de decisión con error de dos lados: con probabilidad a lo sumo $1/3$ responde "sí" cuando la respuesta es "no", y con probabilidad a lo sumo $1/3$ responde "no" cuando es "sí". (a) Muestra con un ejemplo concreto que la regla de §7, "no si alguna ronda dice no", puede llevar el error hacia 1 cuando crece el número de rondas $k$. (b) Propón la regla de la mayoría sobre $k$ rondas independientes, con $k$ impar, y demuestra una cota de su error de la forma $c^k$ con $c < 1$, acotando la cola de una binomial término a término. (c) ¿Cuántas rondas pide tu cota para error menor que $10^{-9}$? (d) ¿Qué pasa con tu cota si el error de cada ronda es $1/2 - \varepsilon$ en lugar de $1/3$?

---

## (a) "No si alguna ronda dice no" puede empeorar

**El ejemplo.** Problema: "¿es $n$ par?". Algoritmo: calcula la respuesta correcta y después tira un dado; si sale 1 o 2, la invierte. Se equivoca con probabilidad exactamente $1/3$ en los dos sentidos, así que cumple las hipótesis.

Con la regla de la §7 sobre $k$ rondas independientes, en una instancia "sí" ($n$ par) la respuesta es "no" en cuanto alguna ronda invierte:
$$\Pr[\text{error}] = 1 - \Big(\frac23\Big)^k \xrightarrow[k \to \infty]{} 1.$$
Con $k = 1, 3, 5, 10, 20$, el error es $0.333$, $0.704$, $0.868$, $0.983$ y $0.9997$. Simulado con 20 000 repeticiones, da $0.8711$ con $k = 5$ (exacto $0.8683$) y $0.9998$ con $k = 21$. La regla solo funciona si "no" es siempre verdad, y aquí no lo es: cada ronda puede aportar un "no" falso, y la regla los junta todos.

## (b) La regla de la mayoría

**Regla.** Con $k$ impar, se hacen $k$ rondas independientes y se responde lo que diga la mayoría. Sea $m = (k+1)/2$. La respuesta es incorrecta si y solo si al menos $m$ rondas se equivocan.

**Teorema.** Si cada ronda se equivoca con probabilidad a lo sumo $p < 1/2$, independientemente, la mayoría se equivoca con probabilidad a lo sumo
$$\frac12\big(4p(1-p)\big)^{k/2}.$$
Con $p = 1/3$, eso es $\frac12 c^k$ con $c = \sqrt{8}/3 \approx 0.943 < 1$.

*Demostración.*

1. *Basta el caso en que cada ronda se equivoca con probabilidad exactamente $p$.* Sea $p_i \le p$ la probabilidad de error de la ronda $i$. Realizamos cada ronda con un uniforme $U_i \in [0, 1)$ independiente: la ronda $i$ se equivoca si $U_i < p_i$. Ese evento está contenido en $\{U_i < p\}$. Así que "al menos $m$ rondas se equivocan" está contenido en "al menos $m$ de los $U_i$ son menores que $p$", cuya probabilidad es la de una binomial $X \sim \text{Bin}(k, p)$: $\Pr[\text{error}] \le \Pr[X \ge m]$.
2. *Término a término.* Con $q = 1 - p$, para $j \ge m > k/2$:
   $$\binom{k}{j} p^j q^{k-j} = \binom{k}{j} (pq)^{k/2} \Big(\frac{p}{q}\Big)^{j - k/2} \le \binom{k}{j} (pq)^{k/2},$$
   porque $p/q < 1$ y $j - k/2 > 0$.
3. *La suma de los binomiales.* Como $k$ es impar y $\binom{k}{j} = \binom{k}{k-j}$, los $j \ge m$ son exactamente la mitad de los índices y se llevan la mitad de la suma: $\sum_{j \ge m} \binom{k}{j} = 2^k/2 = 2^{k-1}$.
4. Sumando: $\Pr[X \ge m] \le 2^{k-1}(pq)^{k/2} = \frac12 (4pq)^{k/2}$. Con $p = 1/3$, $4pq = 8/9$ y $(8/9)^{k/2} = (\sqrt8/3)^k$. $\blacksquare$

El script compara la cola exacta de la binomial, con fracciones, contra la cota, para todo $k$ impar hasta 401: la cola nunca la pasa (por ejemplo, con $k = 51$ la cola es $6.9 \cdot 10^{-3}$ y la cota $2.5 \cdot 10^{-2}$). Simulada con $k = 5$ y $k = 21$, la mayoría se equivoca en $0.2103$ y $0.0558$, contra los valores exactos $0.2099$ y $0.0557$.

## (c) Rondas para error menor que $10^{-9}$

Se busca el menor $k$ impar con $\frac12(8/9)^{k/2} < 10^{-9}$, es decir $\frac14 (8/9)^k < 10^{-18}$. El script lo decide con fracciones exactas, en $k$ y en $k - 2$:
$$k = 341: \quad \tfrac12 (\sqrt8/3)^{341} \approx 9.49 \cdot 10^{-10} < 10^{-9} \le \tfrac12(\sqrt8/3)^{339} \approx 1.07 \cdot 10^{-9}.$$
La cola exacta de la binomial baja de $10^{-9}$ un poco antes, en $k = 305$ (cola $9.95 \cdot 10^{-10}$; con $k = 303$, $1.12 \cdot 10^{-9}$). La cota pide un 12 % más de rondas de las necesarias.

Comparado con el error de un solo lado: con $p = 1/3$ y la regla de la §5 bastarían 19 rondas ($3^{-19} \approx 8.6 \cdot 10^{-10}$). El error de dos lados es mucho más caro de amplificar, porque una ronda equivocada ya no queda anulada por una sola ronda correcta.

## (d) Error por ronda $1/2 - \varepsilon$

Con $p = 1/2 - \varepsilon$, $4pq = 4(\tfrac12 - \varepsilon)(\tfrac12 + \varepsilon) = 1 - 4\varepsilon^2$, y la cota es
$$\frac12 (1 - 4\varepsilon^2)^{k/2} \le \frac12 e^{-2\varepsilon^2 k},$$
usando $1 - x \le e^{-x}$. Sigue siendo exponencial en $k$, pero con base $\sqrt{1 - 4\varepsilon^2}$, que se acerca a 1 cuando $\varepsilon \to 0$. Para error $\delta$ basta
$$k \ge \frac{\ln(1/(2\delta))}{2\varepsilon^2}, \qquad\text{es decir}\qquad k = O\!\Big(\frac{\log(1/\delta)}{\varepsilon^2}\Big).$$

Con $\delta = 10^{-9}$, las rondas que pide la cota (decididas con fracciones exactas) y las que pide la cola de la binomial (en punto flotante, con `lgamma`):

| $\varepsilon$ | $p$ | rondas por la cota | por la cola | $\ln(1/(2\delta))/(2\varepsilon^2)$ |
|---|---|---|---|---|
| $1/6$ | $1/3$ | 341 | 305 | 361 |
| $1/10$ | $2/5$ | 983 | 881 | 1 002 |
| $1/20$ | $9/20$ | 3 987 | 3 579 | 4 006 |
| $1/50$ | $12/25$ | 25 019 | 22 467 | 25 038 |
| $1/100$ | $49/100$ | 100 131 | 89 917 | 100 151 |

Dividir $\varepsilon$ por 10 multiplica las rondas por 100. Si $\varepsilon = 0$, la cota es $1/2$ para todo $k$, y votar no mejora nada: una ronda que acierta con probabilidad $1/2$ es una moneda y no lleva información. Si $\varepsilon$ depende de la entrada (por ejemplo, $\varepsilon = 1/n$), las rondas crecen como $n^2 \log(1/\delta)$, igual que en el ejercicio 6, donde la cota de una ronda se acercaba a 1. Lo que vuelve útil un algoritmo con error de dos lados es una ventaja $\varepsilon$ **fija** sobre $1/2$.

**Conclusión.** Con error de dos lados, "no si alguna ronda dice no" acumula los "no" falsos, y su error tiende a 1: en el ejemplo es $1 - (2/3)^k$. La mayoría de $k$ rondas, con $k$ impar, se equivoca con probabilidad a lo sumo $\frac12(4p(1-p))^{k/2}$, que con $p = 1/3$ es $\frac12(\sqrt8/3)^k$. Para $10^{-9}$, esa cota pide $k = 341$ rondas (la cola exacta, 305). Con error $1/2 - \varepsilon$ las rondas crecen como $\ln(1/\delta)/(2\varepsilon^2)$.

## Código

`extra 10/generate.py` calcula las colas de la binomial con fracciones exactas para $p = 1/3$, y en punto flotante con `lgamma` para los $k$ grandes de (d). La salida está en `salida.txt`.

**`fig1_dos_reglas.png` (las dos reglas).** El error en función de $k$, en escala logarítmica: "no si alguna dice no" sube a 1 (naranja), y la mayoría baja exponencialmente (azul, exacto), por debajo de la cota demostrada (rojo). Cruzan $10^{-9}$ en $k = 305$ y $k = 341$.

**`fig2_rondas_segun_eps.png` (la parte (d)).** Las rondas para error $< 10^{-9}$ en función de $\varepsilon$, en escala log-log, según la cota y según la cola de la binomial, al lado de $\ln(1/(2 \cdot 10^{-9}))/(2\varepsilon^2)$. La pendiente $-2$ es el $1/\varepsilon^2$.
