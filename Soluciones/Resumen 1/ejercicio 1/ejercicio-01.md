# Ejercicio 1 — Una computadora mil veces más rápida

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★ · usa la conferencia 1*

## Enunciado

> Una computadora mil veces más rápida. ¿Cuánto crece el tamaño de entrada que se resuelve en una hora con un algoritmo $\Theta(n^2)$? ¿Y con uno $\Theta(n \log n)$? Estima los dos factores.

## Respuesta

| Costo | Factor en el tamaño de entrada | En números (1 hora, $10^9$ operaciones/s) |
|---|---|---|
| $\Theta(n^2)$ | $\sqrt{1000} \approx \mathbf{31{,}6}$ | $1{,}90\cdot10^{6} \;\to\; 6{,}0\cdot10^{7}$ |
| $\Theta(n \log n)$ | $\approx \mathbf{791}$, siempre estrictamente menor que $1000$ | $9{,}86\cdot10^{10} \;\to\; 7{,}80\cdot10^{13}$ |

Dos cosas que conviene tener claras desde el principio:

1. **El factor cuadrático no depende de nada**: ni de la constante, ni del presupuesto de partida. Es $\sqrt{1000}$.
2. **El factor de $n\log n$ sí depende del tamaño del que se parte.** Está entre $785{,}6$ y $1000$ (demostrado en la sección 2.3), vale $791{,}4$ para el caso concreto de una hora a $10^9$ operaciones por segundo, y *tiende* a $1000$ cuando el tamaño crece, pero tan despacio que para llegar a $990$ hace falta partir de $N \approx 2^{985}$.

El resto del documento demuestra esto, lo comprueba de cuatro maneras independientes (el programa de la conferencia, fórmulas cerradas, familias de funciones $\Theta$ distintas y conteo de operaciones de algoritmos reales) y explica qué es lo que $\Theta$ fija y qué no.

Todo el código, las figuras y las pruebas están en esta carpeta; al final hay una tabla con los archivos.

---

## 0. Qué se está preguntando exactamente

**Modelo.** Es el de la sección 7 de la conferencia 1: la computadora hace $10^9$ operaciones por segundo, así que en una hora el presupuesto es

$$B = 3600 \cdot 10^{9} = 3{,}6\cdot 10^{12} \text{ operaciones.}$$

**Qué significa "mil veces más rápida".** Que el mismo algoritmo ejecuta $1000$ veces más operaciones en el mismo tiempo. Para el algoritmo, eso es multiplicar el presupuesto: $B \to a\,B$ con $a = 1000$. Con un costo $T(n)$ (operaciones que hace el algoritmo con entrada de tamaño $n$, y $T$ no decreciente) defino

$$N(B) = \max\{\, n : T(n) \le B \,\}, \qquad f = \frac{N(aB)}{N(B)} .$$

La pregunta del ejercicio es *cuánto vale $f$*. Es una pregunta sobre cómo se corre la entrada máxima cuando se corre el presupuesto.

**El problema con $\Theta$.** Decir que un algoritmo es $\Theta(n^2)$ solo dice que $c_1 n^2 \le T(n) \le c_2 n^2$ para $n$ grande. Eso no determina $N(B)$ y, como se ve en la sección 1.2, tampoco determina del todo el factor a tamaños finitos. Por eso el ejercicio dice *estima*: lo que corresponde es demostrar qué se puede afirmar con $\Theta$ solo, y qué se puede afirmar si se modela $T(n) \approx c\,g(n)$. Hago las dos cosas.

---

## 1. El caso $\Theta(n^2)$

### 1.1 Cuenta directa

Con $T(n) = c\,n^2$:

$$c\,N(B)^2 \approx B \;\Longrightarrow\; N(B) \approx \sqrt{B/c},$$

$$f = \frac{N(1000\,B)}{N(B)} = \frac{\sqrt{1000\,B/c}}{\sqrt{B/c}} = \sqrt{1000} \approx 31{,}62 .$$

La constante $c$ y el presupuesto $B$ se cancelan: **mil veces más potencia compra $\sqrt{1000}$ veces más entrada**. Con las cifras de la conferencia, $N(B) \approx 1{,}9\cdot10^6$ pasa a $6{,}0\cdot10^7$.

La regla general: para un costo $\sim n^k$ el factor es $a^{1/k}$. Con $k=1$ da $1000$, con $k=2$ da $31{,}6$, con $k=3$ da $10$.

### 1.2 ¿Y si solo sé que es $\Theta(n^2)$?

Esto es lo que da rigor a la estimación.

**Teorema 1.** Sea $T$ no decreciente.

**(a)** Si $c_1 n^2 \le T(n) \le c_2 n^2$ para todo $n \ge 1$, entonces

$$\sqrt{1000 \,\tfrac{c_1}{c_2}} \;\lesssim\; f \;\lesssim\; \sqrt{1000\,\tfrac{c_2}{c_1}}$$

(las desigualdades valen en el límite $B\to\infty$).

**(b)** Si además $T(n) = c\,n^2\,(1+\varepsilon(n))$ con $\varepsilon(n)\to 0$ (es decir, $T(n)\sim c\,n^2$), entonces $f \to \sqrt{1000}$ cuando $B \to \infty$.

*Demostración de (a).* Si $c_2 n^2 \le B$ entonces $T(n) \le B$, así que $N(B) \ge \lfloor \sqrt{B/c_2} \rfloor$. Si $T(n) \le B$ entonces $c_1 n^2 \le B$, así que $N(B) \le \sqrt{B/c_1}$. Combinando,

$$f = \frac{N(1000B)}{N(B)} \;\ge\; \frac{\lfloor\sqrt{1000B/c_2}\rfloor}{\sqrt{B/c_1}} \xrightarrow[B\to\infty]{} \sqrt{1000\,c_1/c_2},$$

y de forma simétrica la cota superior. $\square$

*Demostración de (b).* Sea $N = N(B)$. Por definición, $T(N) \le B < T(N+1)$, o sea

$$c\,N^2(1+\varepsilon(N)) \;\le\; B \;<\; c\,(N+1)^2(1+\varepsilon(N+1)).$$

Cuando $B \to \infty$, $N(B) \to \infty$ (para cualquier $n$ fijo, $T(n) \le B$ desde cierto $B$ en adelante), así que $\varepsilon(N) \to 0$ y $(N+1)/N \to 1$. Dividiendo por $c\,N^2$ queda $B/(cN^2) \to 1$, es decir $N(B) \sim \sqrt{B/c}$. Entonces

$$f = \frac{N(1000B)}{N(B)} \sim \frac{\sqrt{1000B/c}}{\sqrt{B/c}} = \sqrt{1000}. \qquad\square$$

**Lectura del teorema.** (a) es lo que "da" $\Theta$ por sí sola: el factor queda atrapado en una banda alrededor de $31{,}6$ cuyo ancho depende de cuánto se separan las dos constantes. Por ejemplo, con $c_2/c_1 = 4$ la banda es $[15{,}8;\ 63{,}2]$. Para pinchar el factor hace falta (b), que dice que lo único que importa es el término dominante.

### 1.3 Comprobación con funciones distintas que son todas $\Theta(n^2)$

Probé cinco funciones $\Theta(n^2)$ con constantes y términos menores distintos. Cada fila es el factor $N(1000B)/N(B)$ calculado por búsqueda binaria, para tres presupuestos de partida $B$:

| $T(n)$ | $B = 10^{6}$ | $B = 10^{9}$ | $B = 3{,}6\cdot10^{12}$ (1 hora) |
|---|---|---|---|
| $n^2$ | 31,62 | 31,624 | 31,623 |
| $5\,n^2$ | 31,64 | 31,623 | 31,623 |
| $n(n-1)/2$ (pares) | 31,63 | 31,623 | 31,623 |
| $n^2 + 50\,n\log_2 n$ | 39,71 | 31,983 | 31,631 |
| $n^2 + 1000\,n$ | **50,37** | 32,111 | 31,631 |

Se ve el teorema en acción:

- Las tres primeras ya están en $31{,}6$ desde el primer presupuesto, porque no tienen términos de orden menor que molesten (la constante $5$ se cancela exactamente).
- Las dos últimas parten lejos ($39{,}7$ y $50{,}4$), porque con $B = 10^6$ el tamaño resuelto es de unos cientos y el término $1000\,n$ *no* es despreciable frente a $n^2$ todavía. A medida que $B$ crece, el término lineal se vuelve irrelevante y las dos curvas caen sobre $31{,}62$.

La figura 3 (panel izquierdo, más abajo) muestra esta convergencia para presupuestos desde $10^4$ hasta $10^{24}$.

---

## 2. El caso $\Theta(n \log n)$

### 2.1 Por qué no es $1000$ ni $31{,}6$

Con $T(n) = c\,n\log n$ el costo es "casi lineal": el logaritmo crece tan despacio que $n\log n$ se parece mucho a $n$ en un rango acotado. Por eso es de esperar un factor "casi $1000$". Pero el logaritmo *crece*, y eso le quita un poco. La cuenta exacta lo cuantifica.

### 2.2 Planteamiento y ecuación del factor

Sea $N$ el tamaño que cabe con presupuesto $B$, y $N' = f\,N$ el que cabe con $aB$. Tomo el modelo $T(n) = c\,n\log n$ (el logaritmo en cualquier base: se verá que la base no entra). Como $c\,N\log N = B$ y $c\,N'\log N' = aB$,

$$N'\log N' = a\,N \log N .$$

Sustituyendo $N' = fN$ y dividiendo por $N$:

$$f\,(\log f + \log N) = a\log N \quad\Longleftrightarrow\quad \boxed{\; f\left(1 + \frac{\log f}{\log N}\right) = a \;} \tag{$\star$}$$

La ecuación $(\star)$ tiene tres consecuencias inmediatas:

- **La constante $c$ desaparece**, y el presupuesto solo entra a través del tamaño base $N$.
- **La base del logaritmo desaparece**: solo aparece el cociente $\log f / \log N$, que no cambia de base.
- **El factor depende de $N$**. Para $n^2$ no era así; aquí $f$ cambia según de dónde se parta.

### 2.3 Cotas demostradas

**Teorema 2.** Si $a > 1$ y $N > 1$, el factor $f$ que resuelve $(\star)$ cumple

$$\frac{a}{1 + \dfrac{\log a}{\log N}} \;<\; f \;<\; a .$$

*Demostración.* $g(n) = n\log n$ es estrictamente creciente para $n \ge 1$, y el presupuesto $aB$ es mayor que $B$, así que $N' > N$, es decir $f > 1$. Por tanto $\log f > 0$ y el factor $1 + \log f/\log N$ es mayor que $1$, lo que da $f < a$ por $(\star)$. Además, $f < a$ implica $\log f < \log a$; entonces

$$1 + \frac{\log f}{\log N} < 1 + \frac{\log a}{\log N} \;\Longrightarrow\; f = \frac{a}{1+\frac{\log f}{\log N}} > \frac{a}{1 + \frac{\log a}{\log N}}. \qquad\square$$

**Aplicado al caso del ejercicio.** El tamaño base es $N \approx 9{,}86\cdot 10^{10}$. Hay que despejar $n\log_2 n = 3{,}6\cdot10^{12}$; a mano, la iteración $n \leftarrow B/\log_2 n$ converge enseguida (parto de $n = 3{,}6\cdot10^{12}/\log_2(3{,}6\cdot10^{12}) \approx 8{,}6\cdot10^{10}$, y la siguiente da $9{,}9\cdot10^{10}$). Con $\log_2 N \approx 36{,}52$ y $\log_2 1000 \approx 9{,}97$:

$$\frac{1000}{1 + 9{,}97/36{,}52} = \frac{1000}{1{,}273} \approx 785{,}6 \;<\; f \;<\; 1000 .$$

**Estimación a mano: $f \approx 790$.** La cota inferior y el valor exacto difieren menos de un 1 %.

### 2.4 Resolver la ecuación

**Por punto fijo.** $(\star)$ se escribe $f = g(f)$ con $g(f) = a/(1 + \ln f / \ln N)$. En el punto fijo, $|g'(f^*)| = 1/\big((1+u)\ln N\big) < 1/\ln N$ con $u = \ln f^*/\ln N$. Con $\ln N \approx 25{,}3$, la contracción es de factor menor que $0{,}04$: cada iteración gana más de una cifra decimal.

| iteración | $f$ |
|---|---|
| inicio ($f = a$) | 1000 |
| 1 | 785,619 *(la cota inferior del teorema 2)* |
| 2 | 791,546 |
| 3 | 791,360 |
| 4 | 791,3659 |
| 5 | 791,36572 |
| 6 | 791,365722 |

Notar que la primera iteración *es* la cota inferior del teorema 2. El resultado: $\boxed{f \approx 791{,}37}$.

**Forma cerrada con la función $W$ de Lambert.** La ecuación $n \log_2 n = P$ se resuelve exactamente:

$$n = \frac{x}{W(x)}, \qquad x = P \ln 2, \qquad W(x)\,e^{W(x)} = x .$$

(Se comprueba: de $W e^W = x$ sale $\ln n = \ln x - \ln W = W$, y entonces $n\log_2 n = \frac{x}{W}\cdot\frac{W}{\ln 2} = P$.) Con los dos presupuestos:

| presupuesto | $x = P\ln 2$ | $W(x)$ | $N = x/W(x)$ |
|---|---|---|---|
| $B = 3{,}6\cdot10^{12}$ | $2{,}495\cdot10^{12}$ | $25{,}3141$ | $9{,}8575\cdot10^{10}$ |
| $1000B = 3{,}6\cdot10^{15}$ | $2{,}495\cdot10^{15}$ | $31{,}9878$ | $7{,}8009\cdot10^{13}$ |

El cociente: $7{,}8009\cdot10^{13} / 9{,}8575\cdot10^{10} = 791{,}37$. Coincide con el punto fijo y con la búsqueda binaria de la sección 4 (el código implementa $W$ con Newton, `lambert_w` en `ej01_factores.py`, y un test comprueba que $W(x)+\ln W(x) = \ln x$ hasta $x = 10^{300}$).

### 2.5 El factor depende del tamaño base, y tiende a $a$ muy despacio

Resolviendo $(\star)$ para varios tamaños base $N$:

| $N$ (tamaño que cabía antes) | $f$ | cota inferior del teorema 2 |
|---|---|---|
| $10$ | 288,9 | 250,0 |
| $10^{3}$ | 524,5 | 500,0 |
| $10^{6}$ | 679,3 | 666,7 |
| $10^{9}$ | 757,6 | 750,0 |
| $9{,}86\cdot10^{10}$ **(el caso del ejercicio)** | **791,4** | 785,6 |
| $10^{15}$ | 836,9 | 833,3 |
| $10^{30}$ | 910,2 | 909,1 |
| $10^{100}$ | 971,0 | 970,9 |

Dos cosas se leen en la tabla.

**Sí tiende a $1000$.** La cota inferior del teorema 2 tiende a $a$ cuando $N \to \infty$ (porque $\log a/\log N \to 0$), y $f < a$; luego $f \to a$.

**Pero es lentísimo.** Para que $f \ge 990$ hace falta $1 + \ln f/\ln N \le 1000/990$, es decir $\log_2 N \ge \log_2(990)/0{,}0101 \approx 985$. O sea, $N \ge 2^{985} \approx 10^{296}$: más entrada que átomos en el universo observable. En la práctica, **un algoritmo $\Theta(n\log n)$ nunca llega a aprovechar mil veces más potencia como lo hace uno lineal**, aunque se le parezca mucho.

La figura 2 dibuja esta curva completa:

![Factor de n log n según el tamaño base](ej01_fig2_factor_vs_tamano.png)

*Figura 2. El factor de $n\log n$ frente al tamaño base $N$, con la banda del teorema 2. El punto azul es el caso del ejercicio. La recta naranja es el factor de $n^2$, que no depende de $N$.*

---

## 3. Una mirada geométrica

Hay una forma de ver todo esto de un golpe, y explica por qué los factores salen como salen.

![Geometría del problema](ej01_fig1_geometria.png)

*Figura 1. Costo contra tamaño, en ejes logarítmicos. Los dos presupuestos son las rectas horizontales. El tamaño que se resuelve es la abscisa donde cada curva corta a la recta. Los números verticales abajo son los tamaños exactos.*

En ejes log-log, un costo $T(n) = n^k$ es una **recta de pendiente $k$**. Subir el presupuesto por $a = 1000$ sube la recta horizontal $\log_{10} 1000 = 3$ décadas. Como la curva sube $k$ décadas por cada década horizontal, la intersección *se corre $3/k$ décadas a la derecha*:

| costo | pendiente | corrimiento horizontal | factor $10^{3/k}$ |
|---|---|---|---|
| $n$ | 1 | 3 décadas | 1000 |
| $n\log n$ | $\approx 1{,}04$ | $2{,}90$ décadas | 791 |
| $n^2$ | 2 | 1,5 décadas | 31,6 |
| $n^3$ | 3 | 1 década | 10 |
| $2^n$ | *no es una recta* (sube cada vez más rápido) | — | $+\log_2 1000 \approx +10$ |

$n\log n$ **no es una recta**, pero localmente tiene pendiente $1 + 1/\ln n$, que en $n \approx 10^{11}$ vale $1{,}04$. Con esa pendiente, el factor es aproximadamente $1000^{1/1{,}04} \approx 770$. Es una estimación gruesa (la pendiente cambia mientras uno se corre, y por eso no sale justo $791$), pero explica por qué el logaritmo cuesta "poco" y por qué el factor queda tan cerca de $1000$.

Para $2^n$ no hay factor multiplicativo: $2^{N'} = 1000\cdot 2^N$ da $N' = N + \log_2 1000 \approx N + 10$. Es lo que dice la conferencia: "mil veces más potencia compra casi nada". Con las cifras de la sección 7, $41 \to 51$.

![Comparación de los cinco costos](ej01_fig4_comparacion.png)

*Figura 4. Los cinco costos de la sección 7 de la conferencia 1, con $B = 3{,}6\cdot10^{12}$ y $1000B$.*

---

## 4. Comprobación con el programa de la conferencia

La sección 7 de la conferencia incluye un programa que calcula $N(B)$ por búsqueda binaria (`mayor_n`). Lo usé tal cual, con un arreglo en un caso borde: si $T(1) > B$, el programa original devuelve $1$ aunque $n=1$ no quepa (parte de `bajo = alto // 2 = 1` sin verificarlo). En `ej01_factores.py` devuelve $0$ en ese caso (hay un test para eso: `test_presupuesto_que_no_alcanza_ni_para_n_igual_1`).

Resultado de correr `python3 ej01_factores.py`:

```
presupuesto: 3.6e+12 operaciones (1 hora a 10^9 ops/s), aceleración 1000×

   costo       actual        1000x    factor
       n      3.6e+12      3.6e+15   1000.00
 n log n     9.86e+10      7.8e+13    791.37
     n^2      1.9e+06        6e+07     31.62
     n^3     1.53e+04     1.53e+05     10.00
     2^n           41           51      1.24
```

Las columnas `actual` y `1000x` coinciden con la tabla impresa en el PDF (un test lo comprueba con tolerancia del 1 %: `test_tabla_de_la_seccion_7_de_la_conferencia_1`). La columna `factor` es lo nuevo, y concuerda con el análisis: $31{,}62$ para $n^2$, $791{,}37$ para $n\log n$.

---

## 5. Qué fija $\Theta$ y qué no

Hasta aquí modelé $T(n) = c\,g(n)$ exactamente. Un algoritmo real tiene términos de orden menor. ¿Cambia la respuesta? Dos paneles:

![Familias Theta](ej01_fig3_familias_theta.png)

*Figura 3. Factor para $\times 1000$ de varias funciones de la misma clase $\Theta$, según el presupuesto de partida. Izquierda: cinco funciones $\Theta(n^2)$. Derecha: cuatro funciones $\Theta(n\log n)$.*

**Panel izquierdo ($\Theta(n^2)$).** Las cinco curvas convergen a $\sqrt{1000}$, como dice el teorema 1(b). Las que tienen términos menores grandes convergen desde arriba y tardan más. Es la tabla de la sección 1.3.

**Panel derecho ($\Theta(n\log n)$).** Las cuatro funciones están dentro de la banda, pero con diferencias visibles *incluso en el presupuesto de una hora*:

| $T(n)$ | $N$ (1 hora) | $f$ |
|---|---|---|
| $n\log_2 n$ | $98\,574\,774\,544$ | 791,4 |
| $7\,n\log_2 n$ | $15\,204\,842\,012$ | 778,8 |
| $n\log_2 n + 20\,n$ | $64\,393\,576\,144$ | 851,7 |
| mergesort, peor caso exacto | $101\,011\,863\,607$ | 787,9 |

La última fila es una función real, no inventada: el peor caso de mergesort, $W(n) = n\lceil\log_2 n\rceil - 2^{\lceil\log_2 n\rceil} + 1$ (la fórmula de Knuth, que reproduce la tabla exhaustiva de la conferencia 5: $1,3,5,8,11,14,17$ para $n=2..8$; hay tests que la comparan con esa tabla, con una enumeración propia de todas las permutaciones y con la recurrencia $W(n) = W(\lfloor n/2\rfloor) + W(\lceil n/2\rceil) + n - 1$ hasta $n = 3000$).

**Conclusión.** Si el término menor es lineal ($+20n$), el algoritmo se parece más a uno lineal y el factor sube (851,7). Si la constante multiplica todo ($7n\log n$), el tamaño base es menor, $\log N$ es menor y el cociente $\log f/\log N$ de $(\star)$ pesa más: el factor baja un poco (778,8). Todas dan entre $779$ y $852$: **la respuesta honesta a "estima el factor" es "alrededor de $800$, y siempre menor que $1000$"**, con $791$ para el modelo puro.

La diferencia entre las dos clases es cualitativa. Para $\Theta(n^2)$, $\Theta$ basta para decir que el factor *tiende* a un valor preciso. Para $\Theta(n\log n)$, el factor converge a $1000$, pero la convergencia es tan lenta que los términos de orden menor deciden el valor en cualquier tamaño que exista en la práctica.

---

## 6. Comprobación con algoritmos de verdad

Una verificación independiente de la teoría: en vez de resolver $T(n) \le B$ con fórmulas, corro algoritmos reales, **cuento operaciones** (no segundos: la sección 2 de la conferencia 1 explica por qué medir en segundos no sirve), y miro si al ir al tamaño que predice la teoría el costo se multiplica por $1000$.

- **Cuadrático:** `pares_iguales`, que compara cada par $i<j$ y cuenta comparaciones.
- **$n\log n$:** mergesort con el contador de comparaciones de la conferencia 5.

Para cada uno: tamaño base $n_0$, tamaño predicho $n_1 = f\cdot n_0$, y la razón de operaciones reales. Salida de `python3 ej01_conteo.py`:

```
cuadratico: n0 = 100, factor de la teoría = 31.62, n1 = 3,162
            operaciones: 4,950 -> 4,997,541   razón = 1009.6  (objetivo: 1000)
     nlogn: n0 = 100, factor de la teoría = 431.50, n1 = 43,150
            operaciones: 542 -> 610,753   razón = 1126.9  (objetivo: 1000)
nlogn_con_W: n0 = 100, factor de la teoría = 399.08, n1 = 39,908
            operaciones: 542 -> 560,445   razón = 1034.0  (objetivo: 1000)
```

Y con `python3 ej01_conteo.py 1000` (solo mergesort; tarda unos 5 segundos):

```
     nlogn: n0 = 1000, factor de la teoría = 524.50, n1 = 524,499
            operaciones: 8,686 -> 9,302,727   razón = 1071.0  (objetivo: 1000)
nlogn_con_W: n0 = 1000, factor de la teoría = 500.07, n1 = 500,067
            operaciones: 8,686 -> 8,838,691   razón = 1017.6  (objetivo: 1000)
```

Cómo se leen estos números:

| algoritmo | modelo usado para predecir $n_1$ | $n_0$ | razón medida | desvío |
|---|---|---|---|---|
| pares ($n^2$) | $\sqrt{1000}$ | 100 | 1009,6 | 1,0 % |
| mergesort | $n\log_2 n$ puro | 100 | 1126,9 | 12,7 % |
| mergesort | $n\log_2 n$ puro | 1000 | 1071,0 | 7,1 % |
| mergesort | $W(n)$ exacto | 100 | 1034,0 | 3,4 % |
| mergesort | $W(n)$ exacto | 1000 | 1017,6 | 1,8 % |

- **El cuadrático acierta a un 1 %**, y el desvío se explica por completo: el algoritmo hace $n(n-1)/2$ comparaciones, no $n^2/2$, y a $n_0=100$ ese $-n$ pesa un $1\%$ ($\frac{3162\cdot3161}{100\cdot99} = 1009{,}6$, que es *exactamente* lo medido).
- **Mergesort con el modelo puro falla más** (13 % y 7 %), por una razón que ya se vio en la sección 5: mergesort hace del orden de $n\log_2 n - 1{,}25\,n$ comparaciones, y ese término lineal negativo no lo ve el modelo $n\log n$ a secas. El desvío *baja* al crecer $n_0$ (13 % $\to$ 7 %), como corresponde a un término de orden menor.
- **Usando el costo más fino $W(n)$**, el desvío baja a 3 % y 2 %. No llega a cero porque las entradas son aleatorias y $W(n)$ es el *peor* caso; el resto es esa diferencia.

Este experimento *no* sirve para demostrar el factor (es el teorema el que lo hace), pero sí atrapa errores de modelado, y muestra con un algoritmo de verdad lo que el panel derecho de la figura 3 dice en abstracto.

---

## 7. Casos de prueba

`ej01_test.py` tiene **35 pruebas** (`python3 -m unittest ej01_test -v`, unos 2 segundos, sin dependencias). Todas pasan. Cada clase prueba una afirmación de este documento:

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestBusquedaBinaria` | 5 | casos a mano ($N=10$ para $n^2\le100$ y $N=9$ para $\le99$, $2^n\le1023$ da $9$); presupuesto que no alcanza para $n=1$; **propiedad** $T(N)\le B < T(N+1)$ con 200 presupuestos aleatorios por costo; monotonía en $B$; la tabla impresa en el PDF |
| `TestCuadratico` | 6 | factor $=\sqrt{1000}$; independiente de la constante $c$ (5 valores), del presupuesto base (6 valores entre $10^6$ y $10^{21}$) y válido para otras aceleraciones $a$; $n^k \to a^{1/k}$; $2^n$ suma $9$ o $10$ en vez de multiplicar |
| `TestNlogn` | 10 | factor $\approx 791{,}4$; forma cerrada con $W$ = búsqueda binaria; definición de $W$ hasta $x=10^{300}$; ecuación $(\star)$; **teorema 2** (cotas) para 5 aceleraciones × 7 tamaños; $f$ creciente en $N$, tiende a $1000$ sin alcanzarlo; independencia de la base del logaritmo (2, $e$ y 10); orden $n > n\log n > n^2$ |
| `TestFamiliasTheta` | 8 | $W(n)$ = tabla exhaustiva del PDF; $W(n)$ = enumeración propia de las permutaciones ($n\le7$); recurrencia hasta 3000; las 5 variantes cuadráticas convergen a $\sqrt{1000}$; las de términos grandes se desvían a escala chica; las variantes de $n\log n$ quedan en la banda $(700,1000)$ |
| `TestConteoReal` | 6 | `pares_iguales` hace exactamente $n(n-1)/2$ comparaciones y cuenta bien; mergesort ordena y no pasa $W(n)$; razón $\approx 1000$ para cada experimento de la sección 6, con la tolerancia justificada ahí |

Dos de estas pruebas encontraron errores *de las pruebas mismas* mientras las escribía, y vale la pena decirlo porque ilustran la lección: comparar $N$ entero con la forma cerrada real exigía tolerancia de una unidad (no $10^{-6}$ relativo para $P=1000$, donde $N\approx140$), y comprobar $W e^W = x$ dividiendo por $\ln x$ falla en $x=1$ (división por cero). Ninguna era un error del código.

---

## 8. Qué se lleva de este ejercicio

1. **Mil veces más potencia no compra mil veces más entrada** salvo en el caso lineal. Compra $a^{1/k}$ en un costo $n^k$ ($31{,}6$ para $n^2$, $10$ para $n^3$), compra *casi* mil para $n\log n$ (en concreto $791$), y compra una suma constante de $\log_2 a\approx 10$ unidades para $2^n$.
2. **El factor de $n\log n$ depende del punto de partida**; el de $n^2$ no. La ecuación $f(1+\log f/\log N)=a$ lo explica, y no depende de la base del logaritmo.
3. **$\Theta$ alcanza para el orden, no para el valor.** En $\Theta(n^2)$ el factor converge a un número exacto (teorema 1); en $\Theta(n\log n)$ converge a $1000$ tan despacio que los términos de orden menor deciden la respuesta en tamaños reales (sección 5).
4. **Mejorar el algoritmo vale más que esperar por el hardware** (la conclusión de la sección 7 de la conferencia, con números). Un algoritmo $\Theta(n\log n)$ en la computadora *de hoy* resuelve $9{,}86\cdot10^{10}$; uno $\Theta(n^2)$ en la computadora *mil veces más rápida* resuelve $6{,}0\cdot10^{7}$. La primera entrada es $1643$ veces mayor, y no hizo falta comprar nada.

---

## Archivos de esta carpeta

| archivo | contenido |
|---|---|
| `ejercicio-01.md` | este documento |
| `ej01_factores.py` | `mayor_n` (programa de la conferencia), fórmulas cerradas (punto fijo, Lambert $W$, cotas), familias de funciones $\Theta$ y $W(n)$ de mergesort. `python3 ej01_factores.py` imprime la tabla de la sección 4 |
| `ej01_conteo.py` | algoritmos con contadores de operaciones y el experimento de la sección 6 |
| `ej01_test.py` | las 35 pruebas. `python3 -m unittest ej01_test -v` |
| `ej01_figuras.py` | genera las cuatro figuras (`python3 ej01_figuras.py`; necesita `matplotlib` y `numpy`) |
| `ej01_fig1_geometria.png` | figura 1 |
| `ej01_fig2_factor_vs_tamano.png` | figura 2 |
| `ej01_fig3_familias_theta.png` | figura 3 |
| `ej01_fig4_comparacion.png` | figura 4 |
