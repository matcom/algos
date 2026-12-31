# Pregunta 2: 

Demuestra con cuidado que los atajos no alargan: si $W = w_0, w_1, \dots, w_m$ es un paseo cerrado que pasa por todas las ciudades y $R$ es la lista de sus primeras apariciones, entonces $\mathrm{costo}(R) \le \mathrm{costo}(W)$ cuando la distancia es métrica. Señala exactamente dónde entra la desigualdad triangular y da un ejemplo de cuatro ciudades sin ella donde los atajos alargan.

---

## Planteamiento

Sea $W = w_0, w_1, \dots, w_m$ un paseo cerrado ($w_m = w_0$) que pasa por las $n$ ciudades. Su costo es $\mathrm{costo}(W) = \sum_{t=0}^{m-1} d(w_t, w_{t+1})$.

Sean $i_1 < i_2 < \dots < i_n$ las posiciones de las **primeras apariciones**: $w_{i_j}$ aparece en $i_j$ por primera vez. Llamemos $r_j = w_{i_j}$. Entonces $i_1 = 0$, $r_1 = w_0$, y $R = r_1, \dots, r_n$ es el recorrido, cuyo costo es

$$\mathrm{costo}(R) = \sum_{j=1}^{n-1} d(r_j, r_{j+1}) + d(r_n, r_1).$$

Para unificar la notación, ponemos $i_{n+1} = m$ y $r_{n+1} = w_m = w_0 = r_1$. Así, $\mathrm{costo}(R) = \sum_{j=1}^{n} d(r_j, r_{j+1})$.

## Dos lemas

**Lema A (desigualdad triangular generalizada).** Si $d$ es métrica, para todo paseo $a_0, a_1, \dots, a_k$ con $k \ge 1$,

$$d(a_0, a_k) \le \sum_{t=1}^{k} d(a_{t-1}, a_t).$$

**Demostración.** Por inducción en $k$. Con $k = 1$ es una igualdad. Si vale para $k - 1$, entonces

$$d(a_0, a_k) \;\le\; d(a_0, a_{k-1}) + d(a_{k-1}, a_k) \;\le\; \sum_{t=1}^{k-1} d(a_{t-1}, a_t) + d(a_{k-1}, a_k).$$

La primera desigualdad es la **desigualdad triangular**, aplicada a $a_0, a_{k-1}, a_k$. La segunda es la hipótesis inductiva. En total, la desigualdad triangular se usa $k - 1$ veces, una por cada ciudad intermedia $a_1, \dots, a_{k-1}$ que el atajo salta. $\square$

**Lema B (los tramos parten el paseo).** Los tramos $W_j = w_{i_j}, w_{i_j + 1}, \dots, w_{i_{j+1}}$, para $j = 1, \dots, n$, usan cada paso $(w_t, w_{t+1})$ de $W$ exactamente una vez. En consecuencia, $\sum_{j=1}^{n} \mathrm{costo}(W_j) = \mathrm{costo}(W)$.

**Demostración.** Como $0 = i_1 < i_2 < \dots < i_n < i_{n+1} = m$, los intervalos $[i_j, i_{j+1})$ parten $\{0, 1, \dots, m-1\}$, y el paso $t$ pertenece exactamente al tramo $j$ con $i_j \le t < i_{j+1}$. Hay que ver que $i_n < m$: el último índice, $m$, tiene $w_m = w_0$, que ya apareció en la posición 0, así que $m$ no es una primera aparición. $\square$

## El teorema

**Teorema C.** Si $d$ es métrica, $\mathrm{costo}(R) \le \mathrm{costo}(W)$.

**Demostración.** Cada tramo $W_j$ va de $r_j = w_{i_j}$ a $w_{i_{j+1}} = r_{j+1}$. Para $j = n$, va de $r_n$ a $w_m = r_1$. Por el lema A, aplicado al tramo $W_j$,

$$d(r_j, r_{j+1}) \le \mathrm{costo}(W_j).$$

Sumando sobre $j$ y usando el lema B,

$$\mathrm{costo}(R) = \sum_{j=1}^{n} d(r_j, r_{j+1}) \le \sum_{j=1}^{n} \mathrm{costo}(W_j) = \mathrm{costo}(W). \qquad \blacksquare$$

**Dónde entra la desigualdad triangular, exactamente.** Solo en el paso inductivo del lema A, aplicado a cada tramo. Cada aplicación reemplaza un camino de dos pasos $a_0 \to a_{k-1} \to a_k$ por el salto $a_0 \to a_k$ sobre una ciudad que **ya apareció**. Se aplica una vez por cada posición de $W$ que no es primera aparición, es decir, $m - n$ veces en total, porque los tramos tienen $m$ pasos en total y hay $n$ tramos. El lema B y la suma no la usan: solo reorganizan los términos. Tampoco hace falta que las distancias sean no negativas, porque los tramos parten $W$ exactamente, sin sobrantes. Con $W = R$, o sea, sin repeticiones, el teorema vale sin ninguna hipótesis.

## Sin desigualdad triangular, los atajos alargan

Cuatro ciudades $a, b, c, d$ con

$$d(a, b) = d(a, c) = d(a, d) = 1, \qquad d(b, c) = d(b, d) = d(c, d) = 10.$$

Son simétricas y positivas, pero, por ejemplo, $d(b, c) = 10 > d(b, a) + d(a, c) = 2$.

El paseo $W = a\,b\,a\,c\,a\,d\,a$ pasa por todas las ciudades y es el paseo del doble árbol para la estrella con centro $a$, que es el árbol mínimo. Cuesta $6$. Sus primeras apariciones dan $R = a\,b\,c\,d$, de costo

$$d(a,b) + d(b,c) + d(c,d) + d(d,a) = 1 + 10 + 10 + 1 = 22 > 6.$$

Los atajos $b \to c$ y $c \to d$ son justo las aplicaciones del lema A que fallan: saltar $a$ entre $b$ y $c$ cambia $1 + 1$ por $10$. Además, todo recorrido de estas cuatro ciudades cuesta 22, porque necesita dos tramos entre hojas. Esto también muestra que, sin la métrica, la cota del lema 2 del capítulo, $w(T) = 3$, puede quedar muy lejos del óptimo: el doble del árbol es 6, pero el óptimo es 22.

## Comprobación con código

`extra 02/generate.py` implementa `atajos` como en el capítulo.

- **Con métrica.** Sobre 3000 paseos cerrados al azar, con 2 a 9 puntos del plano y repeticiones intercaladas, siempre se cumple $\mathrm{costo}(R) \le \mathrm{costo}(W)$. Además, cada tramo cumple $d(r_j, r_{j+1}) \le \mathrm{costo}(W_j)$, y los tramos parten $W$. En total, las ciudades saltadas fueron 18 101, es decir, $\sum (m - n)$.
- **Sin métrica.** Con matrices simétricas al azar, con pesos de 1 a 20 que no tienen por qué cumplir la desigualdad triangular, los atajos alargaron en 54 de 3000 paseos.
- **El ejemplo de cuatro ciudades.** $W$ cuesta 6, $R$ cuesta 22, y las 6 ternas $(x, a, z)$ con $x, z$ hojas violan la desigualdad triangular.

**Conclusión.** Los tramos de $W$ entre primeras apariciones consecutivas parten el paseo. Por la desigualdad triangular, aplicada una vez por cada ciudad repetida que se salta, cada tramo cuesta al menos el atajo entre sus extremos, y sumando, $\mathrm{costo}(R) \le \mathrm{costo}(W)$. Sin esa desigualdad, la estrella con distancias 1 al centro y 10 entre hojas convierte un paseo de 6 en un recorrido de 22. El código respalda la demostración, pero no la sustituye.

## Código

**`fig1_atajos_sin_metrica.png` (el ejemplo).** A la izquierda, el paseo $W = abacada$, con cada tramo de costo 1. A la derecha, el recorrido $R = abcd$, en el que los atajos $b \to c$ y $c \to d$ cuestan 10 cada uno.
