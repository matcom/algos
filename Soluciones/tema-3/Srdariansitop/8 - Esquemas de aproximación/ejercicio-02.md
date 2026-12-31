# Pregunta 2: 

En la versión de optimización de suma de subconjuntos se dan enteros positivos $a_1, \dots, a_n$ y una meta $T$, y se busca el subconjunto de mayor suma que no pase de $T$. El algoritmo exacto mantiene la lista ordenada de las sumas posibles que no pasan de $T$. Modifícalo para que, después de cada número, **recorte** la lista: con $\delta = \varepsilon/(2n)$, borra cada suma $y$ para la que quedó otra $z$ con $y/(1 + \delta) \le z < y$. Demuestra que la lista recortada tiene una longitud polinomial en $n$, $1/\varepsilon$ y $\log T$, y que el resultado es al menos $(1 - \varepsilon)$ veces el óptimo. Impleméntalo y compáralo con `fptas_mochila` usando $p_i = v_i = a_i$.

---

## El algoritmo

El algoritmo exacto mantiene $L_0 = \langle 0 \rangle$ y, para cada número, $L_i = \mathrm{mezcla}(L_{i-1},\ L_{i-1} + a_i)$, quitando las sumas mayores que $T$. Al final, el mayor elemento de $L_n$ es el óptimo, pero la lista puede tener hasta $\min(2^n, T + 1)$ elementos.

La versión aproximada agrega un **recorte** después de cada mezcla. Con $\delta = \varepsilon/(2n)$ y la lista ordenada $y_1 < y_2 < \dots$, se recorre de menor a mayor y se conserva $y$ solo si $y > z\,(1 + \delta)$, donde $z$ es el último conservado. Así, cada $y$ borrado tiene un $z$ conservado con $y/(1 + \delta) \le z < y$, que es lo que pide el enunciado. El resultado es el mayor elemento de $L_n$.

Suponemos $0 < \varepsilon \le 1$ y $T \ge 1$.

## La longitud de la lista es polinomial

**Lema A.** Después de recortar, $|L_i| \le 2 + \dfrac{\ln T}{\ln(1 + \delta)} \le 2 + \dfrac{4n \ln T}{\varepsilon}$.

**Demostración.** Sean $z_0 < z_1 < \dots < z_r$ los elementos conservados. Puede que $z_0 = 0$, y los demás son enteros de $[1, T]$. Por la regla de recorte, cada conservado supera al anterior por un factor mayor que $1 + \delta$. Entre los conservados positivos, $z_r > z_1 (1 + \delta)^{r-1} \ge (1 + \delta)^{r-1}$, y como $z_r \le T$,

$$r - 1 < \log_{1+\delta} T = \frac{\ln T}{\ln(1+\delta)}.$$

Contando también $z_0$, hay a lo sumo $r + 1 \le 2 + \ln T / \ln(1+\delta)$ elementos. Para la segunda forma, $\ln(1 + \delta) \ge \delta/(1 + \delta) \ge \delta/2$ si $\delta \le 1$, así que $\ln T / \ln(1+\delta) \le 2\ln T/\delta = 4n \ln T/\varepsilon$. $\square$

La longitud es $O(n \log T/\varepsilon)$: polinomial en $n$, en $1/\varepsilon$ y en $\log T$, es decir, en la cantidad de bits de la meta. Cada paso mezcla y recorta en tiempo lineal en la longitud, así que el tiempo total es $O(n^2 \log T/\varepsilon)$. No depende de la magnitud de los $a_i$, solo de su número de bits.

## La razón $1 - \varepsilon$

**Lema B (invariante).** Para cada $i$, toda suma $y \le T$ de un subconjunto de $a_1, \dots, a_i$ tiene un $z \in L_i$ con

$$\frac{y}{(1 + \delta)^i} \le z \le y.$$

**Demostración.** Por inducción en $i$. Con $i = 0$, la única suma es $y = 0 \in L_0$. Supongamos que vale para $i - 1$, y sea $y \le T$ una suma de los $i$ primeros. Hay dos casos.

- *$y$ no usa $a_i$.* Por hipótesis hay $z' \in L_{i-1}$ con $y/(1+\delta)^{i-1} \le z' \le y \le T$, y $z'$ está en la mezcla.
- *$y = y' + a_i$.* Como $y' \le y \le T$, hay $z' \in L_{i-1}$ con $y'/(1+\delta)^{i-1} \le z' \le y'$. Entonces $z' + a_i \le y \le T$ está en la mezcla, y
$$z' + a_i \;\ge\; \frac{y'}{(1+\delta)^{i-1}} + a_i \;\ge\; \frac{y' + a_i}{(1+\delta)^{i-1}} = \frac{y}{(1+\delta)^{i-1}}.$$

En los dos casos, la mezcla contiene un $w$ con $y/(1+\delta)^{i-1} \le w \le y$. El recorte conserva a $w$, o borra a $w$ dejando un $z$ con $w/(1+\delta) \le z < w$. En los dos casos hay un $z \in L_i$ con $y/(1+\delta)^i \le z \le y$. $\square$

**Teorema C.** El resultado $z^\star = \max L_n$ cumple $(1 - \varepsilon)\,\mathrm{OPT} \le z^\star \le \mathrm{OPT}$.

**Demostración.** Cada elemento de $L_n$ es la suma de un subconjunto, porque el recorte solo borra, y es a lo sumo $T$. Así que $z^\star \le \mathrm{OPT}$. Por el lema B, aplicado a $y = \mathrm{OPT}$, hay $z \in L_n$ con $z \ge \mathrm{OPT}/(1 + \delta)^n$. Además,

$$(1 + \delta)^n = \Bigl(1 + \frac{\varepsilon}{2n}\Bigr)^n \le e^{\varepsilon/2} \le 1 + \varepsilon.$$

La última desigualdad vale para $0 \le \varepsilon \le 1$: la función $g(\varepsilon) = 1 + \varepsilon - e^{\varepsilon/2}$ vale 0 en 0 y tiene derivada $1 - \tfrac12 e^{\varepsilon/2} > 0$ mientras $\varepsilon < 2\ln 2$. Entonces

$$z^\star \ge z \ge \frac{\mathrm{OPT}}{1 + \varepsilon} \ge (1 - \varepsilon)\,\mathrm{OPT},$$

porque $(1 - \varepsilon)(1 + \varepsilon) = 1 - \varepsilon^2 \le 1$. $\blacksquare$

**El papel de $\delta = \varepsilon/(2n)$.** Cada recorte puede perder un factor $1 + \delta$, y los errores se componen a lo largo de $n$ pasos. Con $\delta = \varepsilon/(2n)$, el producto de las $n$ pérdidas queda en $e^{\varepsilon/2}$. Es la misma idea que el $\mu = \varepsilon v_{\max}/n$ del FPTAS, que reparte el error entre los $n$ objetos.

## Implementación y comparación con `fptas_mochila`

`extra 02/generate.py` implementa el recorte con comparaciones enteras exactas: con $\delta = N/D$, la condición $y > z(1 + \delta)$ es $yD > z(D + N)$. Lo compara con `fptas_mochila` del capítulo usando $p_i = v_i = a_i$ y $W = T$.

**La invariante y la razón.** En 400 instancias chicas, con $n \le 10$ y todas las sumas enumeradas, la invariante del lema B se cumple sin fallos. En 400 instancias por cada $\varepsilon$, con $n$ de 4 a 14 y óptimo exacto, las peores razones son:

| $\varepsilon$ | recorte | `fptas_mochila` | cota $1 - \varepsilon$ |
|---|---|---|---|
| 1 | 0.788 | 0.721 | 0 |
| 1/2 | 0.901 | 0.815 | 0.5 |
| 1/4 | 0.969 | 0.944 | 0.75 |
| 1/10 | 0.987 | 0.968 | 0.9 |

En el peor caso, el recorte es algo mejor que el FPTAS en estas instancias.

**Instancias grandes**, con $T = \sum a_i/3$:

| $n$, $a_{\max}$ | $1/\varepsilon$ | lista máx. (cota) | tiempo recorte | celdas FPTAS | tiempo FPTAS |
|---|---|---|---|---|---|
| 40, $10^6$ | 2 | 451 (2535) | 0.009 s | 69 720 | 0.024 s |
| 40, $10^6$ | 16 | 2886 (20 214) | 0.078 s | 562 000 | 0.121 s |
| 80, $10^9$ | 2 | 1351 (7461) | 0.104 s | 490 560 | 0.089 s |
| 80, $10^9$ | 16 | 9490 (59 595) | 0.843 s | 3 943 360 | 1.075 s |

- **Espacio.** La lista recortada es mucho más corta que la cota del lema A, unas 6 veces, y muchísimo más corta que la tabla del FPTAS, que es la que crece como $n^3/\varepsilon$. El recorte se lleva bien con números de $10^9$: depende de $\log T$, no de $T$.
- **Tiempo.** En Python son comparables, porque cada elemento de la lista cuesta más que una celda de la tabla: el recorte tiene menos elementos, pero cada uno es más caro de procesar. Los tiempos se midieron una vez, en una máquina compartida, así que son orientativos.
- **Valor.** En las instancias grandes, el FPTAS devolvió sumas algo mayores. Las dos garantías son de peor caso, y ninguno de los dos algoritmos domina al otro en valor.

**Conclusión.** Recortar con $\delta = \varepsilon/(2n)$ deja la lista en a lo sumo $2 + \ln T/\ln(1+\delta) = O(n\log T/\varepsilon)$ elementos, porque los conservados crecen geométricamente. La invariante muestra que toda suma posible queda representada con pérdida a lo sumo $(1+\delta)^i$, y $(1+\delta)^n \le e^{\varepsilon/2} \le 1 + \varepsilon$ da la razón $1 - \varepsilon$. Frente a `fptas_mochila`, el recorte usa mucho menos espacio y tiene una garantía igual. El experimento respalda la demostración, pero no la sustituye.

## Código

**`fig1_tiempos.png` (el tiempo).** El tiempo del recorte y el de `fptas_mochila` contra $1/\varepsilon$, en escala log-log, para $n = 40$ y $n = 80$.
