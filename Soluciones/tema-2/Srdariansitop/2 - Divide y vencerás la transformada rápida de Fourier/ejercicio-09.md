# Pregunta 9: 

Enuncia el invariante de fft_iter: qué contiene cada bloque de tamaño m después de la etapa de bloques de tamaño m. Demuéstralo por inducción en las etapas, usando la fórmula de combinación de la §5 y la permutación por inversión de bits.

---

## Convenciones

$n = 2^L$, y `fft_iter` es la de la §9 (con `signo` $= \pm1$; escribimos la DFT con $\omega_m^{\text{signo}}$, y todo vale igual para los dos signos). Para un entero $0 \le x < 2^q$, $\operatorname{rev}_q(x)$ es el número que se obtiene leyendo los $q$ bits de $x$ al revés ($\operatorname{rev}_0(0) = 0$). La permutación inicial pone en la posición $p$ el coeficiente $a_{\operatorname{rev}_L(p)}$.

Las etapas usan $m = 2, 4, \dots, n$, y llamamos **etapa $m = 1$** al estado justo después de la permutación. En la etapa $m$, el arreglo se mira en $n/m$ **bloques** de tamaño $m$: el bloque $b$ ($0 \le b < n/m$) son las posiciones $bm, bm + 1, \dots, bm + m - 1$. Escribimos $h = n/m$.

---

## Enuncia el invariante de fft_iter

**Invariante.** Después de la etapa de bloques de tamaño $m = 2^s$ ($0 \le s \le L$), para cada bloque $b$, con $r = \operatorname{rev}_{L-s}(b)$ y $h = n/m$,
$$\bigl(a[bm], a[bm + 1], \dots, a[bm + m - 1]\bigr) = \operatorname{DFT}_m\bigl(a_{r},\ a_{r + h},\ a_{r + 2h},\ \dots,\ a_{r + (m-1)h}\bigr).$$
Es decir, el bloque $b$ tiene la DFT de tamaño $m$ de los coeficientes cuyo índice es $\equiv r \pmod{n/m}$, tomados en orden creciente de índice.

Esos son exactamente los coeficientes que la recursión de la §5 junta en un subárbol de tamaño $m$. Cada nivel de la recursión separa por un bit del índice, empezando por el último (pares e impares), así que después de $L - s$ niveles un subárbol queda determinado por los $L - s$ bits bajos del índice, es decir, por su resto módulo $2^{L-s} = n/m$. El $\operatorname{rev}$ dice en qué bloque cae cada resto.

**Ejemplo ($n = 8$).** Después de la permutación (m = 1), las posiciones tienen $a_0, a_4, a_2, a_6, a_1, a_5, a_3, a_7$. Después de $m = 2$, los bloques tienen $\operatorname{DFT}(a_0, a_4)$, $\operatorname{DFT}(a_2, a_6)$, $\operatorname{DFT}(a_1, a_5)$ y $\operatorname{DFT}(a_3, a_7)$ (bloque 1: $r = \operatorname{rev}_2(1) = 2$ y $h = 4$). Después de $m = 4$, $\operatorname{DFT}(a_0, a_2, a_4, a_6)$ y $\operatorname{DFT}(a_1, a_3, a_5, a_7)$. Después de $m = 8$, $\operatorname{DFT}(a_0, \dots, a_7)$. Con $a = (1, \dots, 8)$, el script da tras $m = 2$ el arreglo $(6, -4, 10, -4, 8, -4, 12, -4)$, donde $(6, -4) = \operatorname{DFT}(1, 5)$ y $(10, -4) = \operatorname{DFT}(3, 7)$; y tras $m = 4$, el primer bloque es $(16, -4-4i, -4, -4+4i) = \operatorname{DFT}(1, 3, 5, 7)$.

---

## Demuéstralo por inducción en las etapas

**Lema 1 (los bits).** Para $q \ge 1$ y $0 \le b < 2^{q-1}$:
$$\operatorname{rev}_q(2b) = \operatorname{rev}_{q-1}(b), \qquad \operatorname{rev}_q(2b + 1) = \operatorname{rev}_{q-1}(b) + 2^{q-1}.$$

*Prueba.* Si $b$ tiene los bits $\beta_{q-2} \dots \beta_0$, entonces $2b$ tiene en $q$ bits $\beta_{q-2} \dots \beta_0\, 0$ y $2b+1$ tiene $\beta_{q-2} \dots \beta_0\, 1$. Al leerlos al revés, el bit agregado abajo queda arriba, con peso $2^{q-1}$, y los demás forman $\beta_0 \dots \beta_{q-2} = \operatorname{rev}_{q-1}(b)$. Así que $\operatorname{rev}_q(2b) = 0 \cdot 2^{q-1} + \operatorname{rev}_{q-1}(b)$ y $\operatorname{rev}_q(2b+1) = 2^{q-1} + \operatorname{rev}_{q-1}(b)$. $\square$

**Lema 2 (las mariposas no se pisan).** En la etapa $m$, la mariposa $(s, k)$ lee y escribe solo las posiciones $i = s + k$ y $j = s + k + m/2$, y las $n/2$ mariposas de la etapa tocan pares disjuntos que cubren las $n$ posiciones.

*Prueba.* $s$ recorre los comienzos de bloque $0, m, 2m, \dots$ y $k$ recorre $0, \dots, m/2 - 1$. Entonces $i$ recorre, sin repetir, la primera mitad de cada bloque y $j = i + m/2$ la segunda. Cada posición está en exactamente un par. La asignación `a[i], a[j] = a[i] + t, a[i] - t` evalúa el lado derecho con los valores viejos antes de escribir. $\square$

Por el lema 2, la etapa $m$ calcula cada posición nueva a partir de valores de la etapa anterior: da lo mismo que si se hiciera con una copia del arreglo.

**Teorema (invariante de fft_iter).** El invariante vale después de cada etapa $m = 1, 2, 4, \dots, n$. En particular, `fft_iter` devuelve $\operatorname{DFT}_n(a)$.

**Demostración.** Por inducción en $s$, con $m = 2^s$.

*Base ($s = 0$, $m = 1$, después de la permutación).* Hay $n$ bloques de tamaño 1, $h = n$ y $r = \operatorname{rev}_L(b)$. El invariante pide $a[b] = \operatorname{DFT}_1(a_r) = a_r = a_{\operatorname{rev}_L(b)}$, que es lo que pone la permutación.

*Paso ($s - 1 \to s$, con $1 \le s \le L$).* Sea $m = 2^s$, $h = n/m$, un bloque $b$ de la etapa $m$ y $r = \operatorname{rev}_{L-s}(b)$.
1. **Las dos mitades del bloque.** La primera mitad del bloque $b$ (posiciones $bm, \dots, bm + m/2 - 1$) es el bloque $2b$ de la etapa $m/2$, y la segunda mitad es el bloque $2b + 1$, porque $(2b)(m/2) = bm$ y $(2b+1)(m/2) = bm + m/2$.
2. **Qué tienen, por hipótesis inductiva.** En la etapa $m/2$ el paso es $n/(m/2) = 2h$ y los restos se leen con $q = L - s + 1$ bits. Por el lema 1, $\operatorname{rev}_q(2b) = r$ y $\operatorname{rev}_q(2b + 1) = r + 2^{L-s} = r + h$. Entonces, por la hipótesis inductiva:
   - la primera mitad es $P = \operatorname{DFT}_{m/2}(a_r, a_{r + 2h}, a_{r + 4h}, \dots)$;
   - la segunda es $I = \operatorname{DFT}_{m/2}(a_{r+h}, a_{r + 3h}, a_{r + 5h}, \dots)$.
3. **Son los pares y los impares.** Sea $x = (x_0, \dots, x_{m-1})$ con $x_j = a_{r + jh}$, la sucesión que el invariante pide para el bloque $b$. Sus términos pares son $x_{2j} = a_{r + 2jh}$ y los impares son $x_{2j+1} = a_{r + h + 2jh}$. Así que $P$ es la DFT de los pares de $x$ e $I$ la de los impares, cada una de tamaño $m/2$.
4. **La etapa aplica la fórmula de la §5.** Para cada $k < m/2$, la mariposa $(s = bm, k)$ toma $P_k = a[bm + k]$ e $I_k = a[bm + k + m/2]$ (por el lema 2, son valores de la etapa anterior) y escribe
$$a[bm + k] = P_k + \omega_m^{k}\, I_k, \qquad a[bm + k + m/2] = P_k - \omega_m^{k}\, I_k ,$$
con $\omega_m^k$ = `w[k]` $=$ `raiz(m, signo·k)`. Es la fórmula de combinación de la §5 para la DFT de tamaño $m$ de $x$, que da $y_k$ e $y_{k+m/2}$.
5. Entonces, después de la etapa $m$, el bloque $b$ tiene $\operatorname{DFT}_m(x)$, que es lo que dice el invariante.

*Al final* ($s = L$, $m = n$): hay un solo bloque, $b = 0$, $h = 1$ y $r = \operatorname{rev}_0(0) = 0$, así que el arreglo es $\operatorname{DFT}_n(a_0, a_1, \dots, a_{n-1})$. $\blacksquare$

La demostración usa la fórmula de combinación (paso 4) y la permutación por inversión de bits en dos lugares: en la base, y a través del lema 1, que dice que la mitad de arriba y la de abajo de cada bloque son exactamente los pares y los impares del subproblema.

**Comprobación.** El script le agrega a `fft_iter` un gancho que mira el arreglo después de cada etapa, y compara cada bloque con la `dft` de la subsecuencia que dice el invariante, para $n = 1$ a $256$ y los dos signos: 90 etapas, con error máximo $1{,}9 \cdot 10^{-12}$. También comprueba el lema 1 para $q = 1$ a $12$ (4095 casos) y el lema 2 para $n = 2$ a $1024$. Respalda la demostración, pero no la sustituye.

**Conclusión.** Después de la etapa de bloques de tamaño $m$, el bloque $b$ de `fft_iter` contiene la DFT de tamaño $m$ de $(a_r, a_{r+h}, \dots, a_{r + (m-1)h})$, con $h = n/m$ y $r = \operatorname{rev}_{L-s}(b)$: el subproblema que la recursión de la §5 resolvería en ese subárbol. La base es la permutación por inversión de bits. En el paso, el lema de los bits ($\operatorname{rev}(2b) = \operatorname{rev}(b)$, $\operatorname{rev}(2b+1) = \operatorname{rev}(b) + h$) dice que las dos mitades de cada bloque son las DFT de los pares y los impares, y las mariposas, que no se pisan entre sí, aplican la fórmula de la §5. Con $m = n$ queda la DFT de $a$.

## Código

`extra 09/generate.py` copia `raiz`, `dft`, `invertir_bits` y `fft_iter` de la §9, con un gancho que mira el arreglo después de la permutación y de cada etapa. Comprueba el invariante bloque por bloque, el lema de los bits y el de las mariposas, y escribe el ejemplo de $n = 8$. Todos los números de la solución salen de su salida.

**`fig1_bloques_n8.png` (Enuncia el invariante...).** Para $n = 8$, el contenido de cada bloque después de la permutación y de cada etapa, según el invariante: $\operatorname{DFT}(a_0, a_4)$, $\operatorname{DFT}(a_2, a_6)$, …, hasta $\operatorname{DFT}(a_0, \dots, a_7)$. Se ve que cada bloque está formado por los dos bloques que tiene al lado en la columna anterior.

**`fig2_identidad_de_bits.png` (Demuéstralo por inducción...).** El lema 1 para $q = 3$: para cada $b$ de 2 bits, $2b$ y $2b + 1$ leídos al revés dan $\operatorname{rev}_2(b)$ y $\operatorname{rev}_2(b) + 4$.

**`fig3_etapas_n16.gif` (animación).** Lo mismo que la figura 1 para $n = 16$, una etapa por fotograma.
