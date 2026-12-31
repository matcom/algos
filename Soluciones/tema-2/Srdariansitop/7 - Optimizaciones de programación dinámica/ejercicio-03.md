# Pregunta 3: 

**[demostración]** El lema de la suma telescópica da $(3n^2 - 5n + 2)/2$. Demuestra que la DP cúbica hace exactamente $n(n+1)(n+2)/6$ evaluaciones y que Knuth hace al menos $n(n-1)/2$ en cualquier instancia. Para frecuencias todas iguales, ¿cuántas hace? Compara con la cota.

---

## Convenciones

Contamos **evaluaciones**: cada vez que el código calcula `c[i][k - 1] + c[k][j]` para un corte $k$, como en `abb_optimo` (§2) y `abb_knuth` (§4). La celda $[i, j]$ tiene largo $d = j - i$, y hay $n - d + 1$ celdas de largo $d$ (las de $i = 0, \dots, n-d$). `abb_knuth` llena las celdas de largo 1 aparte, sin evaluar, y en la celda $[i, j]$ de largo $d \ge 2$ prueba las raíces de la franja $[K(i, j-1),\, K(i+1, j)]$, es decir, $K(i+1, j) - K(i, j-1) + 1$ evaluaciones.

## La DP cúbica hace exactamente $n(n+1)(n+2)/6$ evaluaciones

**Proposición.** En cualquier instancia con $n$ claves, `abb_optimo` hace exactamente $n(n+1)(n+2)/6$ evaluaciones.

**Demostración.**

1. La celda $[i, j]$ recorre $k = i+1, \dots, j$ sin condiciones, así que hace exactamente $d = j - i$ evaluaciones, sean cuales sean las frecuencias.
2. Sumando sobre las $n - d + 1$ celdas de cada largo $d = 1, \dots, n$:
$$E_3(n) = \sum_{d=1}^{n} d\,(n + 1 - d) = (n+1)\sum_{d=1}^{n} d - \sum_{d=1}^{n} d^2 = (n+1)\frac{n(n+1)}{2} - \frac{n(n+1)(2n+1)}{6}.$$
3. Sacando factor común $n(n+1)/6$:
$$E_3(n) = \frac{n(n+1)}{6}\bigl(3(n+1) - (2n+1)\bigr) = \frac{n(n+1)(n+2)}{6}. \qquad\blacksquare$$

**Otra lectura.** Cada evaluación es un trío $(i, k, j)$ con $0 \le i < k \le j \le n$. Cambiando $j$ por $j + 1$, son los tríos estrictamente crecientes $i < k < j+1$ de $\{0, 1, \dots, n+1\}$, que son $\binom{n+2}{3} = n(n+1)(n+2)/6$.

Para $n = 5$ da 35, el número del ejercicio 1, y para $n = 10, 20, \dots, 160$ da 220, 1540, 11 480, 88 560 y 695 520, la columna "cúbica" de la §4.

## Knuth hace al menos $n(n-1)/2$ en cualquier instancia

**Proposición.** En cualquier instancia (frecuencias no negativas), `abb_knuth` hace al menos $n(n-1)/2$ evaluaciones.

**Demostración.**

1. Las frecuencias no son negativas, así que $w$ cumple la desigualdad del cuadrilátero con igualdad y es monótona por inclusión (§5). Por el Lema 1, $c$ cumple la desigualdad del cuadrilátero, y por el Lema 2, $K(i, j-1) \le K(i, j) \le K(i+1, j)$ para toda celda de largo $d \ge 2$.
2. Entonces $K(i+1, j) - K(i, j-1) \ge 0$, y la celda hace $K(i+1, j) - K(i, j-1) + 1 \ge 1$ evaluaciones: la franja nunca es vacía.
3. El número de celdas de largo $\ge 2$ es
$$\sum_{d=2}^{n} (n - d + 1) = \sum_{m=1}^{n-1} m = \frac{n(n-1)}{2}.$$
4. Cada una aporta al menos 1, así que el total es al menos $n(n-1)/2$. $\blacksquare$

**Una cota un poco mejor.** En las celdas de largo 2 la franja es $[K(i, i+1),\, K(i+1, i+2)] = [i+1,\, i+2]$, siempre con dos raíces. Contándolas aparte:

$$E_K(n) \;\ge\; 2(n-1) + \sum_{d=3}^{n}(n-d+1) = 2(n-1) + \frac{(n-1)(n-2)}{2} = \frac{(n-1)(n+2)}{2}.$$

Esta cota se alcanza para $n = 2$ y $n = 3$ (por ejemplo, $f = (0, 1, 0)$ da 5 evaluaciones), pero no para $n \ge 4$ en la búsqueda exhaustiva del script: con frecuencias de 0 a 5 ($n \le 6$) o de 0 a 3 ($n = 7, 8$), el mínimo encontrado es 10, 16, 24, 34 y 45 para $n = 4, \dots, 8$, contra 9, 14, 20, 27 y 35. Ninguna de las dos cotas inferiores es entonces la exacta; el enunciado solo pide la primera, y las 3000 instancias al azar del script quedan todas entre $(n-1)(n+2)/2$ y la cota superior.

## Con frecuencias todas iguales, ¿cuántas hace?

**Proposición.** Si $f_1 = \dots = f_n = \varphi$ para un $\varphi \ge 0$ cualquiera, `abb_knuth` hace exactamente $n(n-1)$ evaluaciones.

**Lema (invariancia por traslación).** Con frecuencias iguales existen $C(d)$ y $g(d)$ tales que $c(i, i+d) = C(d)$ y $K(i, i+d) = i + g(d)$ para todo $i$.

*Demostración.* Por inducción en $d$. Para $d = 0$, $c(i, i) = 0 = C(0)$. Para $d \ge 1$, escribimos la raíz como $k = i + r$ con $1 \le r \le d$. Como $w(i, i+d) = d\varphi$ y, por inducción, $c(i, i+r-1) = C(r-1)$ y $c(i+r, i+d) = C(d-r)$ (largos menores que $d$),

$$c_{i+r}(i, i+d) = d\varphi + C(r-1) + C(d-r),$$

que no depende de $i$. Entonces el mínimo $C(d)$ no depende de $i$, el conjunto de los $r$ que lo realizan tampoco, y la mayor raíz óptima es $i + g(d)$, con $g(d)$ el mayor de esos $r$. $\square$

*Demostración de la proposición.* En la celda $[i, i+d]$ con $d \ge 2$, la franja va de $K(i, i+d-1) = i + g(d-1)$ a $K(i+1, i+d) = i + 1 + g(d-1)$: tiene exactamente **dos** raíces. Las $n(n-1)/2$ celdas de largo $\ge 2$ hacen entonces $2 \cdot n(n-1)/2 = n(n-1)$ evaluaciones. $\blacksquare$

En la tabla de raíces, el lema dice que cada diagonal sube de 1 en 1 (figura 2): para 8 claves, la fila $i = 0$ es $1, 2, 2, 3, 4, 4, 4, 5$ y cada fila siguiente es la misma desplazada en 1. El valor de $\varphi$ no importa, ni siquiera si es 0 (todos los árboles cuestan 0, y la mayor raíz óptima de cada intervalo es su última clave). El script lo comprueba para $\varphi = 0, 1, 7$ y $n = 1, \dots, 200$.

## Compara con la cota

La cota del lema de la suma telescópica es $(3n^2 - 5n + 2)/2 = (n-1)(3n-2)/2$. Con frecuencias iguales,

$$\frac{n(n-1)}{(n-1)(3n-2)/2} = \frac{2n}{3n-2} \;\xrightarrow[n\to\infty]{}\; \frac{2}{3}.$$

| $n$ | iguales $n(n-1)$ | cota $(3n^2-5n+2)/2$ | razón | $n(n-1)/2$ | cúbica |
|---|---|---|---|---|---|
| 10 | 90 | 126 | 0,714 | 45 | 220 |
| 20 | 380 | 551 | 0,690 | 190 | 1 540 |
| 40 | 1 560 | 2 301 | 0,678 | 780 | 11 480 |
| 80 | 6 320 | 9 401 | 0,672 | 3 160 | 88 560 |
| 160 | 25 440 | 38 001 | 0,669 | 12 720 | 695 520 |

**Dónde se pierde la cota.** La demostración de la suma telescópica acota la diagonal de largo $d$ por

$$K(n-d+1, n) - K(0, d-1) + (n-d+1) \;\le\; (n-1) + (n-d+1) = 2n - d,$$

usando solo que las raíces están entre 1 y $n$. Con frecuencias iguales, $K(n-d+1, n) - K(0, d-1) = (n-d+1+g(d-1)) - g(d-1) = n - d + 1$, y la diagonal suma exactamente $2(n - d + 1)$: la diferencia entre la última raíz de la diagonal anterior y la primera es $n-d+1$, no $n-1$. Para $d$ pequeño las dos cuentas casi coinciden ($2n - d$ contra $2n - 2d + 2$), y para $d$ cerca de $n$ la cota es mucho mayor ($n$ contra 2 en $d = n$). Sumando, la cota se pasa en un factor $3/2$.

Las frecuencias iguales hacen además exactamente el doble de la cota inferior $n(n-1)/2$, y quedan muy cerca de las instancias al azar de la §4 (25 109 evaluaciones para $n = 160$, contra 25 440).

**Conclusión.** La DP cúbica hace siempre $n(n+1)(n+2)/6$ evaluaciones, y Knuth al menos $n(n-1)/2$, porque cada una de las $n(n-1)/2$ celdas de largo $\ge 2$ prueba al menos una raíz. Con frecuencias iguales la tabla de raíces es invariante por traslación, cada franja tiene exactamente dos raíces y el total es $n(n-1)$, una fracción $2n/(3n-2) \to 2/3$ de la cota $(3n^2 - 5n + 2)/2$.

## Código

`extra 03/generate.py` usa `abb_optimo` y `abb_knuth` del capítulo. Comprueba la fórmula de la DP cúbica para $n = 1, \dots, 60$, que Knuth queda entre las cotas en 3000 instancias al azar, que con frecuencias iguales hace $n(n-1)$ para $n \le 200$, y busca exhaustivamente el mínimo para $n \le 8$. La salida está en `salida.txt`.

**`fig1_evaluaciones.png` (comparación con la cota).** A la izquierda, en escala logarítmica, las evaluaciones de la DP cúbica, la cota superior, Knuth con frecuencias al azar (las del experimento de la §4), Knuth con frecuencias iguales y la cota inferior. A la derecha, cada curva dividida por la cota superior: las frecuencias iguales tienden a $2/3$ y la cota inferior a $1/3$.

**`fig2_tabla_iguales.png` (frecuencias iguales).** La tabla $K(i, j)$ para 8 claves iguales, con la franja de Knuth debajo de cada valor. Cada fila es la anterior desplazada en 1, y por eso cada franja tiene exactamente dos raíces.

**`fig3_minimo_exhaustivo.png` (cota inferior).** El mínimo de evaluaciones encontrado por búsqueda exhaustiva para $n = 2, \dots, 8$, entre las dos cotas inferiores y la superior. Respalda que $n(n-1)/2$ es una cota válida pero no ajustada; no la sustituye como demostración.
