# Pregunta 3: 

Demuestra que aplicar la DFT dos veces a (a0, a1, ..., an-1) da n · (a0, an-1, an-2, ..., a1). Usa el resultado para decir qué devuelve multiplicar si la tercera FFT usa signo=1 en lugar de signo=-1, y para qué productos ese error pasaría inadvertido.


---

## Convenciones

Como en la §5, $\operatorname{DFT}(a)_k = \sum_{j=0}^{n-1} a_j\,\omega_n^{jk}$ con $\omega_n = e^{2\pi i/n}$, que es lo que calcula `fft(a)` con `signo=1`. Con `signo=-1` se calcula la misma suma con $\omega_n^{-1}$, que es la DFT inversa sin dividir entre $n$ (§6). Los índices se toman módulo $n$: $a_{-l}$ quiere decir $a_{(-l) \bmod n}$, de modo que $(a_0, a_{-1}, a_{-2}, \dots, a_{-(n-1)}) = (a_0, a_{n-1}, a_{n-2}, \dots, a_1)$.

---

## Demuestra que aplicar la DFT dos veces da n · (a0, an-1, ..., a1)

**Teorema.** Para todo $l \in \{0, \dots, n-1\}$, $\operatorname{DFT}(\operatorname{DFT}(a))_l = n\,a_{(-l) \bmod n}$. Es decir,
$$\operatorname{DFT}(\operatorname{DFT}(a)) = n \cdot (a_0, a_{n-1}, a_{n-2}, \dots, a_1).$$

**Demostración.** Sea $y = \operatorname{DFT}(a)$, con $y_k = \sum_j a_j\,\omega_n^{jk}$.
1. Por definición, y cambiando el orden de las dos sumas finitas,
$$\operatorname{DFT}(y)_l = \sum_{k=0}^{n-1} y_k\,\omega_n^{lk} = \sum_{k=0}^{n-1} \sum_{j=0}^{n-1} a_j\,\omega_n^{jk}\,\omega_n^{lk} = \sum_{j=0}^{n-1} a_j \sum_{k=0}^{n-1} \omega_n^{k(j + l)} .$$
2. Por el lema de la suma de la §6, la suma interior vale $n$ si $n$ divide a $j + l$, y $0$ si no.
3. Como $0 \le j, l \le n - 1$, se tiene $0 \le j + l \le 2n - 2$, y $n \mid j + l$ si y solo si $j + l = 0$ o $j + l = n$, es decir, si y solo si $j = (-l) \bmod n$ (para $l = 0$ es $j = 0$; para $l \ge 1$ es $j = n - l$). Hay exactamente un $j$ así.
4. Queda $\operatorname{DFT}(y)_l = n\,a_{(-l) \bmod n}$. $\blacksquare$

Dicho de otro modo: $V^2 = nR$, donde $V$ es la matriz de la DFT de la §6 y $R$ es la matriz de la permutación $l \mapsto -l \bmod n$, que deja fija la posición 0 e invierte las demás. Como $R^2 = I$, aplicar la DFT cuatro veces da $n^2 a$, y $V^{-1} = \frac1n R V$: la inversa es "transformar y después invertir el orden", que es otra forma de decir lo que demuestra la §6.

**Ejemplo.** $\operatorname{DFT}(1, 2, 3, 4) = (10, -2-2i, -2, -2+2i)$ (ejercicio 1), y aplicando otra vez la DFT queda $(4, 16, 12, 8) = 4 \cdot (1, 4, 3, 2)$: el 1 se queda, y $2, 3, 4$ salen al revés.

---

## Qué devuelve multiplicar si la tercera FFT usa signo=1

`multiplicar` (§6) rellena $a$ y $b$ hasta $N$ (la menor potencia de dos $\ge m = n_A + n_B - 1$), calcula $fa = \operatorname{DFT}(a)$ y $fb = \operatorname{DFT}(b)$, multiplica punto a punto, aplica la tercera FFT, divide entre $N$, se queda con las $m$ primeras y redondea.

**Lema.** Sea $c = (c_0, \dots, c_{m-1})$ el producto correcto, rellenado con ceros hasta $N$ ($c_j = 0$ para $m \le j < N$). Entonces el producto punto a punto es $fa \cdot fb = \operatorname{DFT}(c)$.

*Prueba.* $fa_k\,fb_k = A(\omega_N^k)\,B(\omega_N^k) = C(\omega_N^k)$, y $C$ tiene grado $m - 1 < N$, así que $C(\omega_N^k) = \sum_{j<N} c_j\,\omega_N^{jk} = \operatorname{DFT}(c)_k$. $\square$

**Teorema (lo que devuelve).** Con `signo=1` en la tercera FFT, `multiplicar` devuelve la lista $d$ de largo $m$ con
$$d_l = c_{(N - l) \bmod N}, \qquad\text{es decir,}\qquad d = (c_0,\ c_{N-1},\ c_{N-2},\ \dots,\ c_{N-m+1}),$$
donde $c_j = 0$ si $j \ge m$.

**Demostración.** Por el lema, la tercera FFT con `signo=1` calcula $\operatorname{DFT}(\operatorname{DFT}(c))$, que por el teorema anterior es $N \cdot (c_{(-l) \bmod N})_l$. Al dividir entre $N$ queda $c_{(-l) \bmod N}$, que es real y entero, y el `round` no lo cambia (salvo errores de redondeo, como en la versión correcta). `c[:m]` se queda con $l = 0, \dots, m-1$. $\blacksquare$

En palabras: $c_0$ sale bien, y después vienen los coeficientes **desde el final del arreglo de largo $N$ hacia atrás**. Las posiciones $l = 1, \dots, N - m$ reciben $c_{N-l}$ con $N - l \ge m$, que son ceros del relleno, y las posiciones $l = N - m + 1, \dots, m - 1$ reciben los coeficientes altos al revés, $c_{m-1}, c_{m-2}, \dots, c_{N-m+1}$.

**Ejemplos** (salida del script):
- $(1 + 2x)(3 + x + 4x^2)$: $m = N = 4$, correcto $[3, 7, 6, 8]$, devuelve $[3, 8, 6, 7]$.
- $(1 + x)^2$: $m = 3$, $N = 4$, correcto $[1, 2, 1]$, devuelve $[1, 0, 1]$.
- $(1 + 2x + 3x^2)^2$: $m = 5$, $N = 8$, correcto $[1, 4, 10, 12, 9]$, devuelve $[1, 0, 0, 0, 9]$.

El script comprueba la fórmula $d_l = c_{(N-l) \bmod N}$ en 2000 pares al azar de largos hasta 40.

---

## Para qué productos ese error pasaría inadvertido

El error pasa inadvertido cuando $d = c$, y por el teorema eso es:

**Corolario (caracterización).** `multiplicar` con `signo=1` en la tercera FFT devuelve el producto correcto si y solo si
$$c_l = c_{N - l} \quad \text{para todo } 1 \le l \le m - 1 \qquad (\text{con } c_j = 0 \text{ si } j \ge m).$$
Separando según dónde cae $N - l$:
1. para $1 \le l \le N - m$: $c_l = 0$ (porque $c_{N-l}$ es un cero del relleno);
2. para $N - m + 1 \le l \le m - 1$: $c_l = c_{N-l}$, una simetría alrededor de $N/2$.

**Casos concretos.**
- **$m \le 2$, siempre.** Si $m = 1$ (dos constantes) no hay ningún $l$ que mirar. Si $m = 2$ (una constante por un polinomio de grado 1), $N = 2$ y la única condición es $c_1 = c_{2-1}$, que es trivial. Así que una batería que solo prueba productos con un factor constante y el otro de grado a lo sumo 1 nunca ve el error.
- **$m$ potencia de dos ($N = m$).** No hay relleno, y la condición es que $(c_1, \dots, c_{m-1})$ sea un palíndromo. Por ejemplo, $(1 + x)(1 + x^2) = 1 + x + x^2 + x^3$ pasa ($m = N = 4$, $c_1 = c_3 = 1$), y en general cualquier producto con todos los coeficientes iguales y $m$ potencia de dos, como $(1 + x + x^2 + x^3)(1 + x^4) = 1 + x + \dots + x^7$.
- **$m$ que no es potencia de dos ($N > m$).** Hace falta $c_1 = 0$, entre otras cosas. Si los coeficientes de los dos factores son positivos y $m \ge 3$, $c_1 = a_0 b_1 + a_1 b_0 > 0$, así que el error **siempre** se ve. Para que pase hacen falta ceros o coeficientes negativos que cancelen, como en los ejemplos del recuento de abajo.

**Recuento exhaustivo.** El script prueba todos los pares de factores de largo 1 a 3 con coeficientes en $\{-1, 0, 1, 2\}$ (7056 pares), y en todos la caracterización acierta. El error pasa inadvertido en 1094:

| $m$ | $N$ | pasan |
|---|---|---|
| 1 | 1 | 16 de 16 (100 %) |
| 2 | 2 | 128 de 128 (100 %) |
| 3 | 4 | 289 de 768 (37,6 %) |
| 4 | 4 | 500 de 2048 (24,4 %) |
| 5 | 8 | 161 de 4096 (3,9 %) |

Con $m = 3$ basta $c_1 = 0$ (por ejemplo $(1 + x)(1 - x) = 1 - x^2$); con $m = 4$ basta $c_1 = c_3$. Con coeficientes al azar en $\{1, \dots, 9\}$ y largos hasta 30, pasó inadvertido en 29 de 5000 pares. Una batería al azar como la del capítulo lo atrapa casi siempre; las que no lo verían son las que solo usan constantes o un factor constante por uno de grado 1, o polinomios de coeficientes iguales con $m$ potencia de dos.

**Conclusión.** $\operatorname{DFT}(\operatorname{DFT}(a)) = n \cdot (a_0, a_{n-1}, \dots, a_1)$, por el lema de la suma: $\sum_k \omega_n^{k(j+l)}$ solo no se anula en $j \equiv -l$. Por eso, si la tercera FFT de `multiplicar` usa `signo=1`, el resultado es $(c_0, c_{N-1}, c_{N-2}, \dots, c_{N-m+1})$: $c_0$ bien y el resto leído al revés desde el final del arreglo de largo $N$, con ceros del relleno donde $N > m$. El error pasa inadvertido exactamente cuando $c_l = c_{N-l}$ para $1 \le l < m$. Eso pasa siempre con $m \le 2$, con $m = N$ cuando $c_1, \dots, c_{m-1}$ es un palíndromo, y nunca con coeficientes positivos y $m \ge 3$ que no sea potencia de dos.

## Código

`extra 03/generate.py` copia `raiz`, `dft`, `fft`, `ingenua` y `multiplicar` de las §1, §4, §5 y §6, y define `multiplicar_signo`, que solo cambia el signo de la tercera FFT. Comprueba el teorema para $n = 1$ a $256$ con complejos al azar, la fórmula $d_l = c_{(N-l) \bmod N}$ en 2000 pares, y la caracterización en forma exhaustiva. Todos los números de la solución salen de su salida.

**`fig1_permutacion.png` (Demuestra que aplicar la DFT dos veces...).** Para $n = 8$, a dónde va a parar cada $a_l$ al aplicar dos veces la DFT: la posición $l$ recibe $8\,a_{-l \bmod 8}$. $a_0$ y $a_4$ se quedan en su lugar y los demás se invierten.

**`fig2_ejemplos.png` (Qué devuelve multiplicar...).** Tres productos, con el resultado correcto (azul) y lo que devuelve la variante (verde donde coincide, rojo donde no). En $(1+2x)(3+x+4x^2)$ salen $c_1$ y $c_3$ intercambiados; en $(1+2x+3x^2)^2$, con $N = 8$, salen ceros del relleno en el medio; y en $(1+x)(1+x^2)$ el error pasa inadvertido.

**`fig3_cuando_pasa.png` (Para qué productos...).** El porcentaje de pares del recuento exhaustivo en que el error pasa inadvertido, según $m$: 100 % con $m \le 2$, y cada vez menos con $m$ mayor. Respalda la caracterización, que está demostrada en el texto.

**`fig4_dos_veces.gif` (animación).** Para $a = (3, 1, 4, 1, 5, 9, 2, 6)$, tres fotogramas: $a$, su DFT (partes real e imaginaria) y la DFT de la DFT dividida entre 8, que es $(3, 6, 2, 9, 5, 1, 4, 1)$: $a$ con $a_0$ en su lugar y el resto al revés.
