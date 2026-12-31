# Pregunta 7: 

Una versión "más rápida" del FPTAS usa el paso $\mu = \varepsilon\, v_{\max}$, sin dividir por $n$. Calcula su tiempo. Después construye, para $\varepsilon = 1/2$, una entrada donde todos los objetos caben y la versión rápida devuelve menos de $(1 - \varepsilon)\,\mathrm{OPT}$. ¿Qué paso de la demostración del teorema 1 deja de valer, y cuánto puede llegar a perder en función de $n$?

---

## El tiempo de la versión rápida

Con $\mu = \varepsilon\, v_{\max}$ (después de filtrar los objetos que no caben), cada valor redondeado cumple

$$v'_i = \Bigl\lfloor \frac{v_i}{\varepsilon\, v_{\max}} \Bigr\rfloor \le \Bigl\lfloor \frac{1}{\varepsilon} \Bigr\rfloor, \qquad V' = \sum_i v'_i \le \frac{n}{\varepsilon}.$$

La tabla por valores tiene $n$ filas de $V' + 1$ celdas, así que el tiempo es $O(n \cdot n/\varepsilon) = O(n^2/\varepsilon)$, un factor $n$ menos que el $O(n^3/\varepsilon)$ del teorema 2. En `extra 07/generate.py`, con $\varepsilon = 1/2$ y $n = 80$, la tabla rápida llena 3200 celdas, contra 465 520 la del capítulo.

## Una entrada donde falla, con todo cabiendo

Tomamos $\varepsilon = 1/2$ y $W = 5$, con estos seis objetos:

| objeto | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| peso | 5 | 1 | 1 | 1 | 1 | 1 |
| valor | 100 | 49 | 49 | 49 | 49 | 49 |

Todos caben solos, así que el filtro no hace nada, y $v_{\max} = 100$, $\mu = 50$.

- Los redondeados son $v'_1 = \lfloor 100/50 \rfloor = 2$ y $v'_2 = \dots = v'_6 = \lfloor 49/50 \rfloor = 0$.
- Para la tabla, los cinco objetos de 49 **no valen nada**. El mayor valor redondeado alcanzable con peso $\le 5$ es 2, solo con el objeto 1, porque los de valor 0 nunca mejoran estrictamente la tabla. La versión rápida devuelve $\{1\}$, con valor 100.
- El óptimo mete los cinco objetos de peso 1: peso 5 y valor $5 \cdot 49 = 245$.

$$\frac{100}{245} = \frac{20}{49} \approx 0.408 < \frac12 = 1 - \varepsilon.$$

El `fptas_mochila` del capítulo, con $\mu = 50/6$, devuelve 245 en esta entrada. Es la entrada más chica de la familia "uno de 100 que llena la mochila, $k$ de 49 con peso 1": con $k \le 4$, la razón es al menos $1/2$, y $k = 5$ es el primero que falla.

## Qué paso de la demostración deja de valer

La cadena del teorema 1 sigue valiendo hasta el penúltimo eslabón, porque los dos primeros pasos no dependen de $\mu$:

$$v(S) \;\ge\; \mu\, v'(S) \;\ge\; \mu\, v'(S^*) \;>\; v(S^*) - |S^*|\,\mu \;\ge\; \mathrm{OPT} - n\mu.$$

En el ejemplo, eso es $100 \ge 100 \ge 0 > 245 - 250 = -5 \ge 245 - 300 = -55$. Todas las desigualdades se cumplen, pero no dicen nada útil.

El paso que falla es el **último**: $\mathrm{OPT} - n\mu \ge (1 - \varepsilon)\,\mathrm{OPT}$. Pide $n\mu \le \varepsilon\,\mathrm{OPT}$. En el capítulo, $n\mu = \varepsilon\, v_{\max} \le \varepsilon\,\mathrm{OPT}$. Aquí $n\mu = n\,\varepsilon\, v_{\max}$, y haría falta $n\, v_{\max} \le \mathrm{OPT}$, que es falso en general: lo único seguro es $v_{\max} \le \mathrm{OPT}$. En el ejemplo, $n\mu = 300$ y $\varepsilon\,\mathrm{OPT} = 122.5$.

El "$/n$" del paso no es un detalle de eficiencia: reparte la pérdida admisible $\varepsilon\, v_{\max}$ entre los hasta $n$ objetos del óptimo, cada uno de los cuales puede perder casi un paso.

## Cuánto puede perder, en función de $n$

**Teorema A.** La versión rápida devuelve $v(S) > \mathrm{OPT} - n\,\varepsilon\, v_{\max}$ y también $v(S) \ge (1 - \varepsilon)\, v_{\max}$. Así que $v(S)/\mathrm{OPT} \ge (1 - \varepsilon)/n$, y hay entradas con $v(S)/\mathrm{OPT} = O(1/(\varepsilon n))$.

**Demostración.** La primera cota es la cadena de arriba. Para la segunda: el objeto de valor $v_{\max}$ cabe solo y tiene $v' = \lfloor 1/\varepsilon \rfloor$, así que el óptimo redondeado cumple $v'(S) \ge \lfloor 1/\varepsilon \rfloor$. Entonces $v(S) \ge \mu\, v'(S) \ge \varepsilon\, v_{\max} \lfloor 1/\varepsilon \rfloor > \varepsilon\, v_{\max}(1/\varepsilon - 1) = (1 - \varepsilon)\, v_{\max}$. Como $\mathrm{OPT} \le n\, v_{\max}$, la razón es al menos $(1 - \varepsilon)/n$.

Para la cota de abajo, generalizamos el ejemplo: un objeto de valor $V$ que llena la mochila, y $n - 1$ objetos de peso 1 y valor $\lceil \varepsilon V \rceil - 1$, con $W = n - 1$. Los $n - 1$ chicos se redondean a 0, y la versión rápida devuelve $V$, mientras que el óptimo vale al menos $(n - 1)(\lceil\varepsilon V\rceil - 1)$. La razón es a lo sumo $V/((n-1)(\varepsilon V - 1))$, que tiende a $1/(\varepsilon(n-1))$ cuando $V$ crece. $\square$

En el ejemplo, con $V = 100$ y $\varepsilon = 1/2$, la razón es exactamente $100/\max(100, 49(n - 1))$:

| $n$ | 3 | 5 | 9 | 17 | 33 | 65 |
|---|---|---|---|---|---|---|
| rápida / OPT | 1.000 | 0.510 | 0.255 | 0.128 | 0.064 | 0.032 |
| capítulo / OPT | 1 | 1 | 1 | 1 | 1 | 1 |

La pérdida absoluta, $49(n-1) - 100$, es casi $n$ pasos completos de $\mu = 50$: cada objeto chico del óptimo pierde casi un paso entero, que es el peor caso del primer paso de la demostración, multiplicado por $n$. La razón tiende a 0, es decir, el algoritmo pierde una fracción $1 - \Theta(1/n)$ del óptimo. En 1000 instancias aleatorias con todo cabiendo, con $n \le 10$, la versión rápida bajó de $1/2$ en 5, con peor razón 0.440. Las entradas al azar casi nunca tienen muchos objetos justo por debajo de un paso, y por eso el error se ve mejor con una entrada construida.

**La versión rápida es la lenta, mal etiquetada.** Por el teorema A, con paso $\varepsilon\, v_{\max}$ la garantía es $\mathrm{OPT} - n\varepsilon\, v_{\max} \ge (1 - n\varepsilon)\,\mathrm{OPT}$. Para garantizar $1 - \varepsilon'$ hay que tomar $\varepsilon = \varepsilon'/n$, y entonces el tiempo $O(n^2/\varepsilon)$ es $O(n^3/\varepsilon')$, el del capítulo. Ahorrar el factor $n$ de verdad pide otra cota del óptimo, como la $L$ del ejercicio 3, que está a un factor 2 de él.

**Conclusión.** Con $\mu = \varepsilon\, v_{\max}$, la tabla mide $O(n/\varepsilon)$ y el tiempo es $O(n^2/\varepsilon)$, pero la garantía se pierde. Con $\varepsilon = 1/2$, un objeto de valor 100 que llena la mochila y cinco de valor 49 y peso 1 dan $100/245 < 1/2$. Falla el último paso de la demostración, $n\mu \le \varepsilon\,\mathrm{OPT}$, porque $n\mu = n\varepsilon\, v_{\max}$ puede ser hasta $n$ veces mayor que $\varepsilon\,\mathrm{OPT}$. La pérdida llega a casi $n$ pasos, y la razón baja a $\Theta(1/(\varepsilon n))$, aunque nunca de $(1 - \varepsilon)/n$. El experimento respalda la demostración, pero no la sustituye.

## Código

**`fig1_razon_vs_n.png` (razón contra $n$).** La razón de la versión rápida y la de `fptas_mochila` en la familia "uno de 100 y $n - 1$ de 49", contra $n$, con la línea $1 - \varepsilon$. La rápida cruza la línea en $n = 6$ y cae como $1/n$; la del capítulo se queda en 1.
