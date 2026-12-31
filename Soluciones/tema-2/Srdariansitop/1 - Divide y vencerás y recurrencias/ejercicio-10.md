# Pregunta 10: 

★ Toom-3 parte cada número en tres, x = x2 · 10^(2m) + x1 · 10^(m) + x0, y calcula el producto con 5 productos de un tercio del tamaño. Escribe la recurrencia y su exponente, y compáralo con el de Karatsuba. Explica por qué no alcanzan 4 productos con la misma idea de evaluar e interpolar. (Pista: mira x y y como polinomios de grado 2 en 10^(m). ¿Qué grado tiene su producto, y cuántos valores lo determinan?)


---

## Convenciones

Como en la §2, contamos multiplicaciones de un dígito, y sumar, restar o desplazar números de $n$ dígitos cuesta $O(n)$ aparte. Con $m = \lceil n/3 \rceil$ y $B = 10^m$, partimos
$$x = x_2 B^2 + x_1 B + x_0, \qquad y = y_2 B^2 + y_1 B + y_0, \qquad 0 \le x_i, y_i < B,$$
y, siguiendo la pista, miramos $x$ e $y$ como los valores en $t = B$ de los polinomios de grado 2
$$p(t) = x_2 t^2 + x_1 t + x_0, \qquad q(t) = y_2 t^2 + y_1 t + y_0 .$$
Su producto $r = p \cdot q$ tiene grado 4:
$$r(t) = r_4 t^4 + r_3 t^3 + r_2 t^2 + r_1 t + r_0, \qquad r_s = \sum_{i + j = s} x_i y_j,$$
y $xy = r(B)$. Karatsuba (§3) es el caso de partir en dos: $p$ y $q$ de grado 1, $r$ de grado 2 con 3 coeficientes, y 3 productos.

---

## Toom-3: evaluar, multiplicar e interpolar

**Idea.** Calcular los 5 coeficientes $r_s$ directamente cuesta 9 productos $x_i y_j$, como la escolar. Pero un polinomio de grado 4 queda determinado por sus valores en 5 puntos, y el valor de $r$ en un punto $t$ es **un solo producto**, $r(t) = p(t) \cdot q(t)$. Entonces: evaluamos $p$ y $q$ en 5 puntos (sumas), multiplicamos 5 veces (recursión) e interpolamos (sumas y divisiones exactas). Usamos los puntos $0, 1, -1, 2$ y $\infty$, donde "evaluar en $\infty$" quiere decir tomar el coeficiente principal: $p(\infty) = x_2$, $q(\infty) = y_2$ y $r(\infty) = r_4 = x_2 y_2$.

**Algoritmo.**

```
toom3(x, y):
    si x o y tiene ≤ 2 dígitos: devolver escolar(x, y)
    m ← ⌈n/3⌉;  B ← 10^m;  partir x = (x2, x1, x0),  y = (y2, y1, y0)
    evaluar:   p(0) = x0           p(1) = x0 + x1 + x2      p(−1) = x0 − x1 + x2
               p(2) = x0 + 2x1 + 4x2                         p(∞) = x2          (igual q)
    v_t ← toom3(p(t), q(t))   para t = 0, 1, −1, 2, ∞          (5 productos; el signo aparte)
    interpolar:
        r0 ← v_0;   r4 ← v_∞
        r2 ← (v_1 + v_−1)/2 − r0 − r4
        d  ← (v_1 − v_−1)/2                                    (= r1 + r3)
        w  ← v_2 − r0 − 4 r2 − 16 r4                           (= 2 r1 + 8 r3)
        r3 ← (w/2 − d)/3;   r1 ← d − r3
    devolver r4·B⁴ + r3·B³ + r2·B² + r1·B + r0
```

**Corrección de la interpolación.** Sumando y restando $v_1 = r(1) = r_0 + r_1 + r_2 + r_3 + r_4$ y $v_{-1} = r(-1) = r_0 - r_1 + r_2 - r_3 + r_4$ queda $\frac{v_1 + v_{-1}}{2} = r_0 + r_2 + r_4$ y $\frac{v_1 - v_{-1}}{2} = r_1 + r_3$. Con $v_2 = r_0 + 2r_1 + 4r_2 + 8r_3 + 16r_4$, $w = 2r_1 + 8r_3$, así que $w/2 - d = 3r_3$. Todas las divisiones son exactas, porque los $r_s$ son enteros. (El script lo comprueba con `assert` en cada llamada.)

**¿Por qué 5 puntos alcanzan, y la respuesta es única?** Si dos polinomios de grado $\le 4$ coinciden en 5 puntos distintos, su diferencia tiene grado $\le 4$ y 5 raíces, así que es el polinomio cero. Con $\infty$ entre los puntos vale lo mismo: si coinciden en $\infty$ (mismo coeficiente de $t^4$), la diferencia tiene grado $\le 3$ y 4 raíces finitas. Equivalentemente, la matriz que lleva $(r_0, \dots, r_4)$ a $(v_0, v_1, v_{-1}, v_2, v_\infty)$ es invertible: el script calcula su determinante, $12$.

**Ejemplo a mano.** $123456 \times 654321$, con $n = 6$, $m = 2$ y $B = 100$: $x = (12, 34, 56)$ e $y = (65, 43, 21)$.

| $t$ | $p(t)$ | $q(t)$ | $v_t = p(t)\,q(t)$ |
|---|---|---|---|
| $0$ | 56 | 21 | 1176 |
| $1$ | 102 | 129 | 13 158 |
| $-1$ | 34 | 43 | 1462 |
| $2$ | $56 + 68 + 48 = 172$ | $21 + 86 + 260 = 367$ | 63 124 |
| $\infty$ | 12 | 65 | 780 |

Interpolando: $r_0 = 1176$, $r_4 = 780$, $r_2 = (13\,158 + 1462)/2 - 1176 - 780 = 5354$, $d = (13\,158 - 1462)/2 = 5848$, $w = 63\,124 - 1176 - 4 \cdot 5354 - 16 \cdot 780 = 28\,052$, $r_3 = (14\,026 - 5848)/3 = 2726$ y $r_1 = 5848 - 2726 = 3122$. (Directo: $r_4 = 12 \cdot 65 = 780$ y $r_3 = 12 \cdot 43 + 34 \cdot 65 = 2726$.) Entonces
$$xy = 780 \cdot 10^8 + 2726 \cdot 10^6 + 5354 \cdot 10^4 + 3122 \cdot 10^2 + 1176 = 80\,779\,853\,376 .$$
Con hojas de hasta 2 dígitos son 30 multiplicaciones de un dígito; la escolar haría $6^2 = 36$.

**El acarreo.** Como en la §4, los valores evaluados pueden tener un dígito más que las partes: $p(2) = x_0 + 2x_1 + 4x_2 \le 7(B-1) < 10B$, y $|p(\pm 1)| < 3B$. Los cinco subproblemas tienen a lo sumo $m + 1 = \lceil n/3 \rceil + 1$ dígitos, y eso es menor que $n$ cuando $n \ge 3$ (el script lo comprueba para $3 \le n < 400$ con números hechos de nueves). Con $n = 2$, $\lceil 2/3 \rceil + 1 = 2$ no achica, y por eso las hojas son de hasta 2 dígitos.

---

## Escribe la recurrencia y su exponente

Partir, evaluar, interpolar y recomponer son sumas, restas, multiplicaciones por constantes chicas, divisiones exactas por 2 y por 3, y desplazamientos: $O(n)$. Con los cinco productos,
$$T(n) \le 5\,T(\lceil n/3 \rceil + 1) + cn .$$

**Teorema.** $T(n) = O(n^{\log_3 5})$, con $\log_3 5 \approx 1{,}465$.

**Demostración.** Se arregla igual que la de Karatsuba en la §4.
1. *Sin acarreo ni techo* ($n = 3^k$, partes de exactamente $n/3$): $T(n) = 5T(n/3) + cn$ es el Teorema Maestro de la §6 con $a = 5$, $b = 3$, $d = 1$ y $r = a/b^d = 5/3 > 1$. Manda el número de hojas: $\Theta(n^{\log_b a}) = \Theta(n^{\log_3 5})$. En el árbol, el nivel $i$ tiene $5^i$ llamadas de tamaño $n/3^i$ y trabaja $cn(5/3)^i$, una serie creciente dominada por las $5^{\log_3 n} = n^{\log_3 5}$ hojas.
2. *El $+1$, con un cambio de variable.* Tomamos $T(n)$ como el peor costo sobre los pares de a lo sumo $n$ dígitos, que es no decreciente. Con $S(n) = T(n + 3)$, como $\lceil (n+3)/3 \rceil = \lceil n/3 \rceil + 1$,
$$S(n) = T(n+3) \le 5\,T(\lceil n/3 \rceil + 2) + c(n + 3) \le 5\,T(\lceil n/3 \rceil + 3) + c(n+3) = 5\,S(\lceil n/3 \rceil) + c(n + 3).$$
3. *El techo, con monotonía.* Para $n = 3^k$ el techo desaparece y, como $c(n + 3) \le 2cn$ para $n \ge 3$, el paso 1 con $2c$ da $S(3^k) = O(5^k)$. Para un $n$ cualquiera, con $3^k$ la menor potencia de 3 que no es menor que $n$, $3^k < 3n$ y $S(n) \le S(3^k) = O(5^k) = O(5 \cdot 5^{\log_3 n}) = O(n^{\log_3 5})$: redondear a una potencia de 3 cuesta un factor 5 en la constante, no en el exponente.
4. *Los casos base* son constantes: las hojas tienen a lo sumo 2 dígitos y cuestan a lo sumo 4 multiplicaciones, y desde $n \ge 3$ los subproblemas achican. Como $T(n) \le S(n)$, también $T(n) = O(n^{\log_3 5})$. $\blacksquare$

**Medido.** Multiplicaciones de un dígito sobre números al azar, con el `karatsuba` de la §3 (umbral 1) y `toom3` (hojas de 2 dígitos):

| $n$ | escolar | Karatsuba | Toom-3 | Toom-3 / $n^{\log_3 5}$ | Karatsuba / $n^{\log_2 3}$ |
|---|---|---|---|---|---|
| 9 | 81 | 69 | 82 | 3,28 | 2,12 |
| 27 | 729 | 383 | 418 | 3,34 | 2,06 |
| 81 | 6561 | 2259 | 2228 | 3,56 | 2,13 |
| 243 | 59 049 | 11 983 | 10 858 | 3,47 | 1,98 |
| 729 | 531 441 | 70 269 | 55 647 | 3,56 | 2,04 |
| 2187 | 4 782 969 | 411 763 | 274 730 | 3,52 | 2,09 |

(El script mide también $n = 32, 128, 512, 2048$.) Las dos últimas columnas se quedan casi quietas, entre 2,9 y 3,6 para Toom-3 y entre 1,9 y 2,1 para Karatsuba: cada uno crece como su $n^{\text{exponente}}$.

---

## Compáralo con el de Karatsuba

| | productos | tamaño | recurrencia | exponente |
|---|---|---|---|---|
| escolar | — | — | — | $2$ |
| Karatsuba | 3 | $n/2$ | $3T(n/2) + O(n)$ | $\log_2 3 \approx 1{,}585$ |
| Toom-3 | 5 | $n/3$ | $5T(n/3) + O(n)$ | $\log_3 5 \approx 1{,}465$ |

El exponente de Toom-3 es menor, así que asintóticamente gana: la razón entre los dos costos crece como $n^{\log_2 3 - \log_3 5} \approx n^{0{,}12}$. Pero esa ventaja crece muy despacio, y la constante de Toom-3 es más grande (sus razones rondan 3,5 contra 2 de Karatsuba, y evaluar e interpolar hace más sumas). En la tabla, Toom-3 hace más multiplicaciones que Karatsuba con $n = 9$, $27$ y $32$, y menos desde $n = 81$; con $n = 2187$, $274\,730$ contra $411\,763$. En segundos el cruce estaría todavía más lejos, por lo que se vio en la §5 y en el ejercicio 7: el reloj cobra las sumas que el conteo no ve.

La idea generaliza: partiendo en $k$ partes, $r$ tiene grado $2k - 2$ y $2k - 1$ coeficientes, y Toom-$k$ usa $2k - 1$ productos de tamaño $n/k$, con exponente $\log_k(2k-1)$: $1{,}585$ ($k = 2$), $1{,}465$ ($k = 3$), $1{,}404$ ($k = 4$), $1{,}365$ ($k = 5$), $1{,}338$ ($k = 6$). Se acerca a 1 cuando $k$ crece, pero la evaluación y la interpolación se encarecen. Es el camino que lleva a la FFT del capítulo 7, que evalúa en $n$ puntos elegidos para que evaluar e interpolar cueste $O(n \log n)$.

---

## Explica por qué no alcanzan 4 productos con la misma idea de evaluar e interpolar

**La respuesta a la pista.** $p$ y $q$ tienen grado 2, así que $r = pq$ tiene **grado 4** y **5 coeficientes**, y un polinomio de grado 4 queda determinado por **5 valores**, no menos. Con 4 productos solo se conocen 4 valores de $r$, y eso no alcanza para recuperar $r$, ni por lo tanto $xy = r(B)$.

**Por qué 4 valores no determinan $r$.** Sean $t_1, t_2, t_3, t_4$ cuatro puntos distintos y $w(t) = (t - t_1)(t - t_2)(t - t_3)(t - t_4)$, de grado 4. Para todo $\lambda$, el polinomio $r + \lambda w$ tiene grado $\le 4$ y toma **los mismos valores** que $r$ en los cuatro puntos. Los cuatro valores no distinguen a $r$ de ninguno de ellos (figura 3).

Falta ver que eso le pasa a un producto de dos polinomios de grado 2, y no solo a polinomios de grado 4 cualesquiera. Basta un ejemplo: $p(t) = (t - t_1)(t - t_2)$ y $q(t) = (t - t_3)(t - t_4)$ dan $pq = w$, que vale 0 en los cuatro puntos, igual que el producto de $p' = q' = 0$. Las dos entradas producen los mismos 4 productos, $0, 0, 0, 0$, pero $pq = w \ne 0 = p'q'$. Con los puntos $0, 1, -1, 2$: $p = t(t-1)$, $q = (t+1)(t-2)$, y el script comprueba que los cuatro productos son $0$ mientras que $pq(3) = 24$. Si uno de los puntos es $\infty$, se toma $p = (t - t_1)(t - t_2)$ y $q = t - t_3$ (grado 1, así que $q(\infty) = 0$): con $0, 1, -1, \infty$, $p = t(t - 1)$ y $q = t + 1$ dan los cuatro valores $0$ y $pq(2) = 6$.

**Teorema.** Ningún método que calcule los coeficientes de $p \cdot q$ (para $p$ y $q$ de grado 2) como combinaciones lineales fijas de 4 productos de la forma $(\text{combinación lineal de los } x_i) \cdot (\text{combinación lineal de los } y_j)$ puede ser correcto. En particular, no alcanzan 4 productos $p(t_k)\,q(t_k)$ seguidos de una interpolación.

**Demostración.** Evaluar en un punto e interpolar es un caso de esto: $p(t_k)$ es una combinación lineal de los $x_i$ con coeficientes $1, t_k, t_k^2$ (o $0, 0, 1$ si $t_k = \infty$), igual $q(t_k)$, e interpolar es tomar una combinación lineal fija de los valores.
1. Cada producto $\big(\sum_i a_i x_i\big)\big(\sum_j b_j y_j\big) = \sum_{i,j} a_i b_j\, x_i y_j$ es una **forma bilineal**: un vector en el espacio de dimensión 9 generado por los monomios $x_i y_j$.
2. Si cada $r_s$ es una combinación lineal fija de 4 productos, como identidad en las variables $x_i, y_j$, los cinco $r_s$ están en el espacio generado por esos 4 vectores, que tiene dimensión a lo sumo 4.
3. Pero $r_s = \sum_{i+j=s} x_i y_j$ usa los monomios con $i + j = s$, y para $s$ distintos esos conjuntos son disjuntos y no vacíos. Entonces $r_0, \dots, r_4$ son 5 vectores linealmente independientes, y no caben en un espacio de dimensión 4. $\blacksquare$

La identidad tiene que valer como polinomios porque el algoritmo tiene que ser correcto para todos los dígitos $0 \le x_i, y_j < B$. Un polinomio que es lineal en cada variable por separado y se anula en todos los puntos de $\{0, 1\}^6$ es el polinomio cero (por inducción en el número de variables: $f = x \cdot g + h$ con $g, h$ sin $x$, y $x = 0, 1$ da $h = 0$ y $g = 0$). El script comprueba el paso 3 con aritmética exacta: los 5 coeficientes tienen rango 5; las 4 formas $p(t)q(t)$ con $t = 0, 1, -1, 2$ tienen rango 4, y juntas con los coeficientes, rango 5, así que los coeficientes no caben en su espacio. Al agregar $t = \infty$, las 5 evaluaciones tienen rango 5 y generan el mismo espacio que los coeficientes, que es por lo que Toom-3 funciona.

**Qué se perdería si se pudiera.** Con 4 productos de un tercio, la recurrencia sería $4T(n/3) + O(n)$, con exponente $\log_3 4 \approx 1{,}262$, mucho mejor que el de Toom-3. Partir en 3 obliga a 5 productos porque el producto tiene 5 coeficientes, igual que partir en 2 obliga a 3 (Karatsuba es óptimo en ese sentido).

**Conclusión.** Toom-3 mira $x$ e $y$ como polinomios de grado 2 en $10^m$, evalúa en 5 puntos ($0, 1, -1, 2, \infty$), hace 5 productos de un tercio e interpola el producto, de grado 4. La recurrencia es $T(n) = 5T(n/3) + O(n)$ (con un $+1$ por el acarreo que se arregla como en la §4), y da $\Theta(n^{\log_3 5}) \approx n^{1{,}465}$, mejor que el $n^{\log_2 3} \approx n^{1{,}585}$ de Karatsuba, aunque con una constante mayor (en multiplicaciones gana desde $n = 81$ en la tabla). No alcanzan 4 productos: el producto tiene grado 4 y 5 coeficientes, 4 valores no lo determinan ($r$ y $r + \lambda w$ coinciden en los 4 puntos), y en general sus 5 coeficientes son 5 formas bilineales independientes, que no caben en el espacio de 4 productos.

## Código

`extra 10/generate.py` copia de la §2 y la §3 las funciones de dígitos, `escolar` y `karatsuba`, e implementa `toom3` con los puntos $0, 1, -1, 2, \infty$ (con hojas de la `escolar` para contar multiplicaciones de un dígito). Comprueba `toom3` contra el `*` de Python en 3000 pares al azar con signo y 5 casos borde, comprueba el tamaño de los subproblemas y el determinante de la interpolación, cuenta las multiplicaciones contra Karatsuba, construye los contraejemplos de 4 puntos y calcula los rangos. Todos los números de la solución salen de su salida.

**`fig1_esquema_toom3.png` (Toom-3: evaluar, multiplicar e interpolar).** El esquema del algoritmo: $x$ e $y$ como $p(t)$ y $q(t)$, las cinco evaluaciones con sus cinco productos (verde), la interpolación del producto de grado 4 (naranja) y la recomposición $xy = r(B)$.

**`fig2_conteo_de_multiplicaciones.png` (Escribe la recurrencia y su exponente).** A la izquierda, en escala log-log, las multiplicaciones de un dígito de la escolar, Karatsuba y Toom-3: la pendiente de Toom-3 es menor y su curva cruza la de Karatsuba entre 32 y 81 dígitos. A la derecha, cada conteo dividido por su $n^{\text{exponente}}$: los dos se quedan casi quietos. Respalda el teorema, pero no lo sustituye.

**`fig3_cuatro_puntos_no_alcanzan.gif` (animación).** El polinomio $r(t) = p(t)q(t)$ (azul) y la familia $r + \lambda\, t(t-1)(t+1)(t-2)$ (rojo punteado) para varios $\lambda$, uno por fotograma. Todas las curvas pasan por los mismos 4 puntos naranjas: con 4 valores no se sabe cuál es el producto.

**`fig4_exponentes.png` (Compáralo con el de Karatsuba).** El exponente $\log_k(2k-1)$ de Toom-$k$ para $k = 2, \dots, 8$ (verde), con Karatsuba y Toom-3 marcados, y el exponente $\log_k(2k-2)$ que se obtendría con un producto menos (rojo punteado), que el teorema muestra imposible al evaluar e interpolar; con $k = 3$ sería $\log_3 4 \approx 1{,}262$.
