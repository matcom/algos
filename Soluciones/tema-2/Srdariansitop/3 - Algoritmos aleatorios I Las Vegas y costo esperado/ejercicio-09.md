# Pregunta 9: 

Inserta n claves en n cubetas eligiendo la cubeta de cada una uniforme e independiente, y mide la lista más larga para n = 10^(3), 10^(4), 10^(5), 10^(6), con 20 repeticiones cada una. Compárala con ln n / ln(ln n). ¿Crece igual? ¿La constante se estabiliza en esos tamaños? ¿Por qué el teorema de la sección 10 no dice nada sobre esta cantidad?

---

## Modelo

Hay $n$ claves y $n$ cubetas. La clave $j$ va a la cubeta $B_j$, y las $B_j$ son independientes y uniformes en $\{1, \dots, n\}$. Es el "modelo ideal y más exigente que la universalidad" del final de la §11. La **carga** de la cubeta $b$ es $L_b = |\{j : B_j = b\}|$, el largo de su lista, y la lista más larga mide $M = \max_b L_b$. Se compara $M$ con $f(n) = \ln n/\ln\ln n$.

---

## Mide la lista más larga

El script sortea las $n$ cubetas con `numpy` (semilla fija), cuenta las cargas con `bincount` y toma el máximo, 20 veces para cada tamaño. Agregué $n = 10^7$ para ver una década más:

| $n$ | máximos de las 20 corridas | media | $\ln n/\ln\ln n$ | razón | $\mathbb{E}[M]$ Poisson | cota $\lceil 3\ln n/\ln\ln n\rceil$ |
|---|---|---|---|---|---|---|
| $10^3$ | 4 (×2), 5 (×10), 6 (×6), 7 (×2) | 5,40 | 3,574 | 1,511 | 5,51 | 11 |
| $10^4$ | 6 (×6), 7 (×11), 8 (×3) | 6,85 | 4,148 | 1,651 | 6,67 | 13 |
| $10^5$ | 7 (×9), 8 (×10), 9 (×1) | 7,60 | 4,712 | 1,613 | 7,76 | 15 |
| $10^6$ | 8 (×3), 9 (×14), 10 (×3) | 9,00 | 5,261 | 1,711 | 8,79 | 16 |
| $10^7$ | 9 (×2), 10 (×16), 11 (×2) | 10,00 | 5,798 | 1,725 | 9,78 | 18 |

Con un millón de claves en un millón de cubetas, la lista más larga mide 9 o 10: muchísimo menos que $n$, pero tampoco 1 o 2. La figura 1 muestra por qué: el número de cubetas con $k$ claves sigue casi exacto $n\,e^{-1}/k!$ (la distribución de Poisson de media 1), y la cola llega hasta donde $n/k!$ baja a alrededor de 1.

La columna "Poisson" es $\sum_{j \ge 0}\bigl(1 - F(j)^n\bigr)$, con $F$ la función de distribución de Poisson(1): la esperanza del máximo si las $n$ cargas fueran Poisson(1) **independientes**. Es una aproximación (las cargas verdaderas suman exactamente $n$, así que no son independientes), pero predice las medias medidas con error de alrededor de 0,2.

---

## Compárala con ln n / ln ln n: ¿crece igual?

**Crece del mismo orden, y eso se demuestra para la cota superior.**

**Teorema.** Para $n \ge 3$, sea $k = \lceil 3\ln n/\ln\ln n \rceil$. Entonces $\Pr[M \ge k] \le \frac1n$, y $\mathbb{E}[M] < \frac{3\ln n}{\ln\ln n} + 1$.

**Demostración.**
1. **Una cubeta.** Si la cubeta $b$ recibe al menos $k$ claves, hay un conjunto de $k$ claves que cayeron todas en $b$. Hay $\binom nk$ conjuntos así, y cada uno cae entero en $b$ con probabilidad $n^{-k}$, por la independencia de las $B_j$. Por la cota de la unión, $\Pr[L_b \ge k] \le \binom nk n^{-k} \le \frac{n^k}{k!}\,n^{-k} = \frac1{k!}$. (Si $k > n$, la probabilidad es 0.)
2. **Todas las cubetas.** Otra vez por la cota de la unión, $\Pr[M \ge k] \le \frac{n}{k!}$.
3. **$k! \ge n^2$.** Como $e^k = \sum_j k^j/j! \ge k^k/k!$, se tiene $k! \ge (k/e)^k$, y basta ver que $k\ln(k/e) \ge 2\ln n$. Sean $L = \ln n$ y $\ell = \ln L > 0$ (porque $n \ge 3 > e$). La función $k \mapsto k\ln(k/e)$ crece para $k \ge 1$, y $k_0 = 3L/\ell$ cumple $1 < k_0 \le k$ (porque $L/\ln L \ge e$ para $L > 1$, así que $k_0 \ge 3e$). Entonces alcanza con verlo para $k_0$:
   $$k_0 \ln\frac{k_0}{e} = \frac{3L}{\ell}\bigl(\ln 3 + \ell - \ln\ell - 1\bigr) = 3L\Bigl(1 - \frac{\ln\ell + 1 - \ln 3}{\ell}\Bigr).$$
   La función $g(\ell) = \frac{\ln\ell + 1 - \ln 3}{\ell}$ tiene derivada $\frac{\ln 3 - \ln\ell}{\ell^2}$, así que su máximo está en $\ell = 3$ y vale $g(3) = \frac13$. Entonces $k_0\ln(k_0/e) \ge 3L(1 - \frac13) = 2L$.
4. Por lo tanto $\Pr[M \ge k] \le n/k! \le n/n^2 = \frac1n$.
5. **Esperanza.** $M \le n$ siempre, así que $\mathbb{E}[M] \le (k - 1)\Pr[M < k] + n\cdot\Pr[M \ge k] \le k - 1 + 1 = k < \frac{3\ln n}{\ln\ln n} + 1$. $\blacksquare$

El script comprueba la desigualdad del paso 3 para $n$ de 10 a $10^{200}$, y que el máximo de $g$ es $\frac13$. La cota es floja (16 contra los 9 medidos con $n = 10^6$), pero tiene la forma correcta: $M = O(\ln n/\ln\ln n)$. Que también $M \ge (1 - \varepsilon)\ln n/\ln\ln n$ con probabilidad que tiende a 1 es un resultado clásico que aquí **no se demuestra**. Las mediciones son compatibles con él: entre $10^3$ y $10^7$, $M$ sube unas 4,6 listas mientras $f(n)$ sube unas 2,2, y la razón $M/f(n)$ queda entre 1,5 y 1,73.

---

## ¿La constante se estabiliza en esos tamaños?

**No.** La razón medida $M/f(n)$ vale $1{,}51$, $1{,}65$, $1{,}61$, $1{,}71$ y $1{,}73$, y la predicción de Poisson da $1{,}54$, $1{,}61$, $1{,}65$, $1{,}67$ y $1{,}69$: crece despacio en todo el rango medido, y no se ve un valor límite.

**Por qué.** La lista más larga está cerca del $k$ para el cual se espera una sola cubeta con $k$ claves, $n\,e^{-1}/k! \approx 1$, es decir, $k^* \approx$ la solución de $k! = n/e$. Tomando logaritmos, $k\ln k \approx \ln n$, y despejando, $k^* = \frac{\ln n}{\ln\ln n}\bigl(1 + \Theta\bigl(\frac{\ln\ln\ln n}{\ln\ln n}\bigr)\bigr)$. El término de corrección tiende a 0, pero con $n = 10^6$ vale $\frac{\ln\ln\ln n}{\ln\ln n} \approx \frac{0{,}97}{2{,}63} \approx 0{,}37$, y apenas empieza a decrecer en este rango (su máximo está en $\ln\ln n = e$, es decir, $n \approx 4 \cdot 10^6$). Así que la razón tiende a 1, pero solo para $n$ astronómicos. El script calcula $k^*$ con `lgamma`:

| $n$ | $10^3$ | $10^6$ | $10^{10}$ | $10^{20}$ | $10^{100}$ | $10^{1000}$ | $10^{10^6}$ |
|---|---|---|---|---|---|---|---|
| $k^*/f(n)$ | 1,577 | 1,712 | 1,743 | 1,737 | 1,647 | 1,512 | 1,304 |

La razón sube hasta alrededor de $1{,}74$ cerca de $n = 10^{10}$ y después baja hacia 1 muy despacio: con un universo de $10^{10^6}$ claves todavía vale $1{,}30$. En la práctica, $\ln n/\ln\ln n$ describe bien **cómo crece** la lista más larga, pero no su valor: en todo tamaño realista hay que multiplicarlo por algo entre 1,5 y 1,75.

---

## ¿Por qué el teorema de la sección 10 no dice nada sobre esta cantidad?

1. **Habla de otra variable aleatoria.** El teorema de la §10 acota el largo esperado de la lista de **una clave fija** $x$, $\mathbb{E}[L_{h(x)}] \le 1 + \frac{n-1}{m}$, que con $m = n$ es menor que 2. La lista más larga es $\max_b L_b$, y la cubeta que la alcanza la decide el azar, después. La esperanza de un máximo no es el máximo de las esperanzas: $\mathbb{E}[\max_b L_b] \ge \max_b \mathbb{E}[L_b] = 1$, y puede ser mucho mayor, como aquí (9 contra 1). La linealidad de la esperanza, que es todo lo que usa la demostración, sirve para sumas, no para máximos.
2. **Usa una hipótesis más débil.** El teorema solo pide que la familia sea universal, una condición sobre **pares** de claves. Para la lista más larga la universalidad solo da $\mathbb{E}[M] \le \sqrt n + \frac12$ (final de la §11). La cota $O(\ln n/\ln\ln n)$ del teorema de arriba usa en el paso 1 que $k$ claves caen todas en la misma cubeta con probabilidad $n^{-k}$, lo cual necesita independencia entre $k$ claves a la vez, y no solo entre pares. Por eso el modelo de este ejercicio es "más exigente que la universalidad", como dice la §11.

Lo que el teorema de la §10 sí dice tiene sentido aquí: una búsqueda recorre en promedio menos de 2 posiciones, aunque la lista más larga mida 9. Las listas largas son pocas (la figura 1 muestra 1 cubeta con 9 y 5 con 8, entre un millón), y casi ninguna búsqueda cae en ellas.

**Conclusión.** Con $n$ claves en $n$ cubetas uniformes e independientes, la lista más larga mide en promedio $5{,}4$, $6{,}85$, $7{,}6$ y $9{,}0$ para $n = 10^3$ a $10^6$. Crece del mismo orden que $\ln n/\ln\ln n$: se demuestra que no pasa de $3\ln n/\ln\ln n$ salvo con probabilidad $1/n$. Pero la constante no se estabiliza: la razón sube de $1{,}5$ a $1{,}7$ en esos tamaños, porque la corrección de orden $\ln\ln\ln n/\ln\ln n$ todavía es grande, y solo baja hacia 1 para $n$ astronómicos. El teorema de la §10 no dice nada sobre esto porque acota la esperanza de la lista de una clave fija, no la del máximo de las $n$ listas, y porque la universalidad (independencia de a pares) no alcanza para controlar el máximo.

## Código

`extra 09/generate.py` sortea las cubetas con `numpy`, mide la lista más larga 20 veces para cada $n$ de $10^3$ a $10^7$, calcula la predicción de Poisson, comprueba la desigualdad de la demostración y evalúa $k^*$ para $n$ enormes con `math.lgamma`. La salida queda en `salida.txt`.

**`fig1_cargas_n1e6.png` (Mide la lista más larga).** Una corrida con $n = 10^6$: cuántas cubetas tienen $k$ claves, en escala logarítmica, junto a $n\,e^{-1}/k!$. La última barra es la lista más larga (9), donde la curva de Poisson baja a alrededor de 1.

**`fig2_lista_mas_larga.png` (¿Crece igual?).** Los máximos de las 20 corridas para cada $n$ (el área de cada punto es cuántas corridas dieron ese valor) y su media, junto a la esperanza de Poisson, $\ln n/\ln\ln n$ y la cota demostrada. Lo medido crece en paralelo a $\ln n/\ln\ln n$, pero bastante por encima.

**`fig3_razon.png` (¿La constante se estabiliza?).** A la izquierda, la razón entre lo medido (y la predicción de Poisson) y $\ln n/\ln\ln n$, de $10^3$ a $10^7$: sigue subiendo. A la derecha, $k^*/(\ln n/\ln\ln n)$ hasta $n = 10^{10^6}$: sube hasta $1{,}74$ y baja hacia 1 muy despacio. Las dos son mediciones y aproximaciones que respaldan el análisis, pero no lo sustituyen.
