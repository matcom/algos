# Pregunta 6: 

En la figura de la §10, la base 10^(6) redondea mal recién con N = 2^(14). Construye entradas en base 10^(6) para las que con_floats redondea algún coeficiente al entero equivocado con un N menor. Explica por qué tus entradas son peores que las de la figura.

---

## Modelo

Se usan `con_floats` y `exacto` de la §10 (con `fft_iter` de la §9), sin cambios. Como en la figura de la §10, para cada $N = 2^e$ los dos factores tienen $N/2$ coeficientes, el producto tiene $m = N - 1$ y la FFT es de tamaño $N$. "Redondea mal" quiere decir, como en el experimento del capítulo, que `round(aprox[l]) != exacto[l]` para algún $l$. Escribimos $M = 10^6 - 1$, el mayor dígito de la base $10^6$.

---

## Construye entradas en base 10^6 que redondean mal con un N menor

**Las entradas.** Todos los coeficientes de los dos factores iguales a $M$:
$$a = b = (\underbrace{M, M, \dots, M}_{N/2}).$$
Son el entero $10^{6 \cdot N/2} - 1$, el que en base $10^6$ tiene todos los dígitos al máximo (en decimal, $3N$ nueves).

**Resultado.** Con $N = 2^{11} = 2048$ (factores de 1024 coeficientes), `con_floats` redondea mal **4 coeficientes**, y con $N = 2^{12}$, 1002. La salida del script:

| $N$ | error máx. (todo $M$) | mal redondeados | error máx. (azar, §10) | mal redondeados |
|---|---|---|---|---|
| $2^{9}$ | $0{,}0625$ | 0 | $0{,}0156$ | 0 |
| $2^{10}$ | $0{,}188$ | 0 | $0{,}0469$ | 0 |
| $2^{11}$ | $0{,}5$ | **4** | $0{,}0938$ | 0 |
| $2^{12}$ | $1$ | **1002** | $0{,}25$ | 0 |
| $2^{13}$ | $2{,}25$ | 6096 | $0{,}5$ | **9** |
| $2^{14}$ | $4{,}5$ | 14 086 | $1$ | **3381** |

Los cuatro coeficientes de $N = 2^{11}$ son:

| $l$ | exacto | float | `round` |
|---|---|---|---|
| 1076 | 970 998 058 000 971 | 970 998 058 000 971,5 | 970 998 058 000 972 |
| 1128 | 918 998 162 000 919 | 918 998 162 000 919,5 | 918 998 162 000 920 |
| 1256 | 790 998 418 000 791 | 790 998 418 000 791,5 | 790 998 418 000 792 |
| 1288 | 758 998 482 000 759 | 758 998 482 000 759,5 | 758 998 482 000 760 |

En los cuatro, el float cae exactamente en el punto medio, $c_l + \tfrac12$. Ahí la regla de `round` de Python (al par más cercano) elige $c_l + 1$, que es par, en vez de $c_l$, que es impar. Es el caso límite: error exactamente $1/2$. (Por encima de $2^{49} \approx 5{,}6 \cdot 10^{14}$ los floats están separados $1/8$, así que el error solo puede valer múltiplos de $1/8$, y el escalón siguiente a $0{,}375$ es justo $0{,}5$.) Si se prefiere un fallo sin empate, con $N = 2^{12}$ el error ya es $1$ y hay 1002 coeficientes mal, que sigue siendo menos que $2^{14}$.

**Sobre la figura de la §10.** El experimento del capítulo prueba solo exponentes pares (`range(4, 15, 2)`). Con su misma semilla ($10e + 6$), las entradas al azar también fallan con $N = 2^{13}$ (9 coeficientes, error $0{,}5$), que la figura no mide. Con $N = 2^{14}$ el script cuenta 3381 mal redondeados y el texto del capítulo dice 2629. El error máximo ($1$) y el mayor coeficiente ($2{,}07 \cdot 10^{15}$) coinciden, así que la diferencia está en coeficientes que quedan cerca del límite de $1/2$; no averigüé su causa (puede ser la plataforma en que se generó el capítulo). Esto no cambia la respuesta: las entradas máximas fallan con $N = 2^{11}$, cuatro veces menos que el $2^{13}$ del azar y ocho veces menos que el $2^{14}$ de la figura.

---

## Explica por qué tus entradas son peores que las de la figura

**Lema (las entradas máximas maximizan cada coeficiente).** Para factores de $h$ coeficientes en $[0, M]$, cada coeficiente del producto cumple
$$c_l = \sum_{i + j = l} a_i b_j \le \bigl(\min(l, 2h - 2 - l) + 1\bigr) M^2 ,$$
con igualdad para todos los $l$ a la vez si y solo si todos los $a_i$ y $b_j$ valen $M$. En particular, también $C(1) = \sum_l c_l = A(1)B(1) \le h^2 M^2$ es máximo.

*Prueba.* 1. La suma tiene un término por cada par $(i, j)$ con $i + j = l$, $0 \le i, j \le h - 1$; hay $\min(l, 2h-2-l) + 1$ de ellos. 2. Cada término cumple $0 \le a_i b_j \le M^2$, con igualdad si y solo si $a_i = b_j = M$. 3. Sumando sale la cota; la igualdad para todo $l$ obliga a que cada término valga $M^2$, y como todo $a_i$ y todo $b_j$ aparece en algún término, todos valen $M$. $\square$

Así que los coeficientes forman un triángulo de altura $hM^2 = \tfrac N2 M^2$ (el script comprueba la fórmula cerrada para $h = 1, 2, 5, 16, 64$). Con coeficientes al azar uniformes en $[0, 10^6)$, cada producto $a_i b_j$ vale en promedio $(M/2)^2$ (aproximadamente, porque el promedio de cada dígito es $M/2$ y los dos son independientes), así que los coeficientes son en promedio **la cuarta parte**: el script mide como mayor coeficiente, con $N = 2^{11}$, $1{,}02 \cdot 10^{15}$ contra $2{,}57 \cdot 10^{14}$; y con $N = 2^{14}$, $8{,}19 \cdot 10^{15}$ contra $2{,}07 \cdot 10^{15}$.

**El error escala con el tamaño de los coeficientes.** En las dos familias, el cociente entre el error máximo y el mayor coeficiente se mantiene entre $1 \cdot 10^{-16}$ y $5{,}5 \cdot 10^{-16}$, unas pocas veces el épsilon $2^{-52} \approx 2{,}2 \cdot 10^{-16}$, el mismo comportamiento que se midió en el ejercicio 5. (Como en la §10, es una observación del orden de magnitud, no una cota demostrada.) Con un cociente de $\sim 5 \cdot 10^{-16}$, el error llega a $1/2$ cuando el mayor coeficiente llega a $\sim 10^{15}$. Las entradas máximas llegan ahí con $N = 2^{11}$ ($1{,}02 \cdot 10^{15}$), y las del azar con $N = 2^{13}$ ($1{,}03 \cdot 10^{15}$). En los dos casos el error es $0{,}5$.

**Por qué exactamente dos duplicaciones antes.** El mayor coeficiente es proporcional a $N$ en las dos familias ($\tfrac N2 M^2$ contra $\approx \tfrac N2 \tfrac{M^2}{4}$), así que multiplicar los coeficientes por 4 equivale a multiplicar $N$ por 4. Las entradas máximas recorren la misma curva de error que las del azar, corrida dos potencias de 2 hacia la izquierda: lo que el azar alcanza en $4N$, ellas lo alcanzan en $N$.

Resumen de por qué son peores que las de la figura:
1. **Hacen máximos todos los coeficientes del producto** (el lema), y con ellos todos los valores que la FFT toca: $C(1) = A(1)B(1)$, el mayor producto punto a punto de la §10, es $\tfrac{N^2}{4} M^2$, unas 4 veces el del azar ($1{,}05 \cdot 10^{18}$ contra $2{,}57 \cdot 10^{17}$ con $N = 2^{11}$).
2. **El error de redondeo es proporcional a esos tamaños**, así que es unas 4 veces mayor con el mismo $N$, y cruza $1/2$ dos duplicaciones antes.
3. **No hay compensación al azar.** Con dígitos al azar, algunos coeficientes quedan lejos del máximo y el error se reparte. Con todo $M$, el centro del triángulo es el máximo posible.

**¿Se puede bajar de $2^{11}$?** No lo demuestro. Con $N = 2^{10}$, el lema da que **ninguna** entrada de factores de 512 dígitos tiene coeficientes mayores que $512 M^2 = 5{,}12 \cdot 10^{14}$, y con un cociente de $\sim 5 \cdot 10^{-16}$ eso da un error de $\sim 0{,}25$. Las entradas máximas dan $0{,}188$, y 200 mezclas al azar de $M$ con dígitos al azar dieron como mucho $0{,}219$, sin redondear mal ninguna. Es evidencia de que $2^{11}$ es lo mejor que se logra con factores de $N/2$ dígitos, pero no una prueba.

**Conclusión.** Con dos factores de $N/2$ coeficientes iguales a $10^6 - 1$, `con_floats` redondea mal desde $N = 2^{11}$: 4 coeficientes en el caso límite de un empate en $c_l + \tfrac12$, y 1002 sin ambigüedad con $N = 2^{12}$. Son peores que las de la figura porque hacen máximo cada coeficiente del producto, unas 4 veces lo que da el azar. El error de redondeo medido es unas pocas veces $2^{-52}$ por el mayor coeficiente, así que cruza $1/2$ dos duplicaciones antes ($2^{11}$ contra $2^{13}$). La figura del capítulo pone el primer fallo en $2^{14}$ porque solo mide exponentes pares.

## Código

`extra 06/generate.py` copia `raiz`, `invertir_bits`, `fft_iter`, `exacto` y `con_floats` del capítulo, comprueba `exacto` contra la `ingenua` y la fórmula cerrada del triángulo, y corre las dos familias (todo $M$ y la del azar de la §10, con su semilla) para $N = 2^4$ a $2^{14}$. Imprime el error, los coeficientes mal redondeados (con su valor exacto y el float), el mayor coeficiente, $C(1)$ y el cociente error/mayor coeficiente, y hace las 200 mezclas de $N = 2^{10}$. La salida queda en `salida.txt`, y todos los números de la solución salen de ahí.

**`fig1_error_contra_N.png` (Construye entradas...).** El error máximo contra $N$ para las dos familias, con la línea de $1/2$ y en rojo las corridas con algún coeficiente mal redondeado: las entradas máximas desde $2^{11}$ y las del azar desde $2^{13}$.

**`fig2_coeficientes_y_error.png` (Construye entradas...).** Con $N = 2^{11}$, arriba los coeficientes del producto (el triángulo de las entradas máximas contra la nube del azar), y abajo el error de cada coeficiente, con los cuatro que llegan a $1/2$ marcados en rojo. Se ve que el error toma valores escalonados, múltiplos de $1/16$ o $1/8$ según el tamaño del coeficiente.

**`fig3_corrimiento.png` (Explica por qué...).** El mayor coeficiente y el error dividido entre $5 \cdot 10^{-16}$, contra $N$, para las dos familias: las dos curvas de cada familia van juntas, y la de las entradas máximas es la del azar corrida dos duplicaciones. Respalda la explicación (que es empírica para el error), pero el lema es lo que está demostrado.
