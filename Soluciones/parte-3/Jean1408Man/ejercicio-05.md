# Ejercicio 5: qué refutaría cada resultado hipotético

## Enunciado

Para cada uno de los resultados hipotéticos siguientes, di si refutaría P ≠ NP, la ETH, la SETH, o ninguna de las tres, y demuéstralo citando la cadena de teoremas que usas. (a) Vertex cover en $O(1{,}1^k (n + m))$. (b) Conjunto independiente en $O(2^{\sqrt N})$ en grafos de $N$ vértices. (c) 3-SAT en $O(1{,}3^n)$. (d) Para todo $k$, $k$-SAT en $O(1{,}99^n)$. (e) Un FPTAS para el makespan con $m$ parte de la entrada. (f) Una $1{,}9$-aproximación polinomial para k-center métrico. (g) Un algoritmo polinomial para suma de subconjuntos cuando $T \le n^5$. (h) Una aproximación polinomial de razón $n$ para el TSP con distancias arbitrarias. (i) Una $1{,}5$-aproximación polinomial para vertex cover. (j) Una $1{,}4$-aproximación polinomial para vertex cover. (16, 20, 21, 22, 23)

## Respuesta corta

| | Resultado hipotético | Qué refutaría | Cadena |
|:---:|:---|:---|:---|
| a | vertex cover en $1{,}1^k \cdot (n + m)$ | **ninguna** | la ETH solo prohíbe $2^{o(k)}$ |
| b | independiente en $2^{\sqrt N}$ | **ETH y SETH**, no P ≠ NP | teorema 8 del cap. 20, lema 2 |
| c | 3-SAT en $1{,}3^n$ | **ninguna** | $s_3 \le 0{,}379$ es compatible con $s_3 > 0$ |
| d | $k$-SAT en $1{,}99^n$ para todo $k$ | **solo la SETH** | $s_\infty \le 0{,}9928 < 1$ |
| e | FPTAS del makespan con $m$ libre | **P ≠ NP** (y con ella ETH y SETH) | teoremas 4, 5 y 3 del cap. 23 |
| f | $1{,}9$-aproximación de k-center | **P ≠ NP** (y con ella ETH y SETH) | teorema 7 del cap. 21 |
| g | suma de subconjuntos con $T \le n^5$ | **ninguna** | ya existe: tabla $O(nT) = O(n^6)$ |
| h | razón $n$ para el TSP general | **P ≠ NP** (y con ella ETH y SETH) | teorema 1 del cap. 22 |
| i | $1{,}5$-aproximación de vertex cover | **ninguna** | $1{,}5 > \sqrt 2 > 1{,}3606$ |
| j | $1{,}4$-aproximación de vertex cover | **P ≠ NP** (y con ella ETH y SETH) | $1{,}4 < \sqrt 2$: Khot, Minzer y Safra |

Los resultados que refutan P ≠ NP son cuatro (e, f, h, j), el que refuta solo la ETH y la SETH es uno (b), el que refuta solo la SETH es otro (d), y los cuatro restantes (a, c, g, i) no refutan nada.

![Tres regiones anidadas. La más grande es SETH falsa, dentro está ETH falsa, y dentro de esa P igual a NP. En el centro están e, f, h y j. En el anillo de ETH falsa pero P distinto de NP está b. En el anillo de solo SETH falsa está d. Fuera, en una región verde, ninguna de las tres: a, c, g e i.](codigo/figuras/ej05_mapa.svg)

## Qué quiere decir "refutar" y cómo se ordenan las tres hipótesis

Un resultado hipotético **refuta** una hipótesis si, junto con teoremas ya demostrados, implica su negación. Para decir que no refuta ninguna no basta con no encontrar la cadena: hay que explicar por qué lo que se afirma es **compatible** con lo que la hipótesis prohíbe, es decir, que la hipótesis solo excluye algo más fuerte. Las respuestas que siguen son implicaciones entre afirmaciones, y no dependen de que las hipótesis sean ciertas. (El capítulo 20, §12 advierte que un manuscrito reciente declara falsa la ETH. Si eso fuera cierto, ninguna implicación de abajo deja de ser un teorema; lo que cambia es que su hipótesis deja de valer.)

Escribimos $s_k = \inf\{\delta : k\text{-SAT se resuelve en } O(2^{\delta n})\}$ y $s_\infty = \lim_k s_k$. La **ETH** es $s_3 > 0$ y la **SETH** es $s_\infty = 1$.

> **Lema 1.** Si P = NP, la ETH es falsa.

*Demostración.* Un algoritmo polinomial para 3-SAT corre en $O(2^{\delta n})$ para todo $\delta > 0$, así que $s_3 = 0$. $\square$

> **Lema 2.** Si la ETH es falsa, la SETH es falsa.

*Demostración.* Se supone $s_3 = 0$ y se demuestra $s_k = 0$ para todo $k \ge 3$, de donde $s_\infty = 0 \ne 1$. Sea $F$ una fórmula de $k$-SAT con $n$ variables y $\varepsilon > 0$. Por el lema de esparcimiento (capítulo 20, §12), $F = F_1 \lor \dots \lor F_t$ con $t \le 2^{\varepsilon n}$ y cada $F_i$ con a lo sumo $cn$ cláusulas, $c = c(k, \varepsilon)$. Cada cláusula $(\ell_1 \lor \dots \lor \ell_r)$ con $r > 3$ se reemplaza por $r - 2$ cláusulas de tres literales con $r - 3$ variables nuevas:
$$(\ell_1 \lor \ell_2 \lor y_1) \land (\lnot y_1 \lor \ell_3 \lor y_2) \land \dots \land (\lnot y_{r-3} \lor \ell_{r-1} \lor \ell_r),$$
que es satisfacible por las mismas asignaciones de los $\ell$. Entonces $F_i$ pasa a una fórmula de 3-SAT con $n' \le n + (k - 3)cn = (1 + (k-3)c)\,n$ variables, **lineal en $n$**. Si 3-SAT se resuelve en $O(2^{\delta n'})$ con $\delta = \varepsilon / (1 + (k-3)c)$, cada $F_i$ cuesta $\mathrm{poly}(n) \cdot 2^{\varepsilon n}$, y el total es $\mathrm{poly}(n) \cdot 2^{2\varepsilon n}$. Como $\varepsilon$ es arbitrario, $s_k = 0$. $\square$

Entonces: **P = NP ⇒ ETH falsa ⇒ SETH falsa.** Refutar P ≠ NP es lo más fuerte. Refutar la ETH refuta también la SETH, pero no se sabe que refute P ≠ NP. Refutar la SETH sola no toca a las otras dos.

## Los resultados que refutan P ≠ NP

### (e) Un FPTAS para el makespan con $m$ libre

**Cadena:** teoremas 4, 5 y 3 del capítulo 23.

1. El makespan con $m$ parte de la entrada es **fuertemente NP-duro** (teorema 4: 3-PARTICIÓN se reduce a él copiando los números, así que no los agranda).
2. Su objetivo es entero y $\mathrm{OPT} \le \sum_i t_i \le n \cdot \mathrm{Max}(I)$, un polinomio en $|I|$ y $\mathrm{Max}(I)$. Por el teorema 5, un FPTAS daría un algoritmo exacto **pseudopolinomial**: se lo llama con $\varepsilon = 1/(n \cdot \mathrm{Max}(I) + 1)$, y como el costo es entero y menor que $\mathrm{OPT} + 1$, es $\mathrm{OPT}$.
3. Un problema fuertemente NP-duro con un algoritmo pseudopolinomial implica P = NP (teorema 3).

Es el corolario 6. **Refuta P ≠ NP**, y por los lemas 1 y 2 también la ETH y la SETH. Nada de esto dice que no haya un PTAS: de hecho lo hay (Hochbaum y Shmoys), y es lo que el libro da como mejor clase posible.

El script comprueba la construcción del paso 1 sobre 171 instancias chicas, comparando contra una búsqueda directa de 3-particiones: la instancia de 3-PARTICIÓN es de sí si y solo si el makespan óptimo con $q$ máquinas es a lo sumo $B$.

### (f) Una 1,9-aproximación de k-center métrico

**Cadena:** teorema 7 del capítulo 21 con $\varepsilon = 0{,}1$.

El teorema dice que si P ≠ NP, no existe una $(2 - \varepsilon)$-aproximación polinomial de k-center métrico, para ningún $\varepsilon > 0$. Una de razón $1{,}9 = 2 - 0{,}1$ lo contradice. La demostración del teorema usa el dominante: sobre las instancias de dos distancias, el óptimo vale 1 o 2 (o 0 si $k = n$), y como los radios son enteros, un algoritmo que devuelva radio $\le 1{,}9 \cdot \mathrm{OPT}$ devuelve radio $\le 1$ exactamente cuando $\mathrm{OPT} \le 1$. Eso decide el dominante en tiempo polinomial. **Refuta P ≠ NP** y con ella la ETH y la SETH.

El script verifica ese paso en 1098 pares (grafo, $k$): el óptimo de k-center es $\le 1$ si y solo si el dominante mínimo es $\le k$, y el umbral $\lfloor 1{,}9 \cdot \mathrm{OPT} \rfloor \le 1$ distingue los dos casos.

### (h) Razón $n$ para el TSP con distancias arbitrarias

**Cadena:** teorema 1 del capítulo 22, con la observación del capítulo 23, §12.

El teorema 1 dice que, si P ≠ NP, ninguna constante $\alpha$ admite una $\alpha$-aproximación polinomial del TSP con distancias arbitrarias. La demostración reduce el ciclo hamiltoniano: las aristas del grafo cuestan 1, las que no están cuestan $c = \lceil (\alpha - 1) n \rceil + 2$. Si hay ciclo, el óptimo es $n$. Si no, cualquier recorrido usa al menos una arista que no está, y cuesta al menos $(n - 1) + c > \alpha n$. El capítulo 23, §12 observa que la demostración usa solo $(n - 1) + c > \alpha n$, así que funciona igual con una razón $\alpha(n)$ que se calcule en tiempo polinomial. Para $\alpha(n) = n$, $c = n^2 - n + 2$, y el recorrido sin ciclo cuesta al menos $n^2 + 1 > n^2$. **Refuta P ≠ NP** y con ella la ETH y la SETH.

El script lo comprueba para $n = 4, 5, 6, 7$ en 60 grafos cada uno:

```
  n     c  hamiltonianos   no   si es 'no': costo >= n - 1 + c > alpha n = n^2
  4    14              7   53   17 > 16
  5    22             13   47   26 > 25
  6    32             22   38   37 > 36
  7    44             25   35   50 > 49
```

### (j) Una 1,4-aproximación de vertex cover

**Cadena:** Khot, Minzer y Safra (2023), citado en el capítulo 23, §12.

Aproximar vertex cover con razón $\sqrt 2 - \varepsilon$ es NP-duro para todo $\varepsilon > 0$. Como $\sqrt 2 \approx 1{,}4142 > 1{,}4$, tomando $\varepsilon = \sqrt 2 - 1{,}4 \approx 0{,}0142 > 0$ una $1{,}4$-aproximación polinomial daría P = NP. **Refuta P ≠ NP** y con ella la ETH y la SETH.

La cota anterior de Dinur y Safra (1,3606) **no alcanza**: $1{,}4 > 1{,}3606$, así que no excluye una $1{,}4$-aproximación. Hace falta el resultado más nuevo.

## El que refuta la ETH y la SETH, pero no P ≠ NP

### (b) Conjunto independiente en $O(2^{\sqrt N})$

**Cadena:** teorema 8 del capítulo 20 y lema 2.

El teorema 8 dice que, si se cumple la ETH, conjunto independiente no se resuelve en tiempo $2^{o(N)}$. Como $\sqrt N = o(N)$, un algoritmo en $2^{\sqrt N}$ **contradice** el teorema 8, y por contrarrecíproco, **la ETH es falsa**. Por el lema 2, también la SETH.

Cómo se ve el reparto de tiempo: el lema de esparcimiento parte la fórmula en $2^{\varepsilon n}$ fórmulas de a lo sumo $cn$ cláusulas, y cada una da un grafo de $N \le 3cn$ vértices. El algoritmo cuesta $2^{\sqrt{3cn}}$ por grafo, y el total tiene exponente
$$\frac{\log_2(\text{tiempo})}{n} \le 2\varepsilon + \frac{\sqrt{3cn}}{n} \xrightarrow{n \to \infty} 2\varepsilon.$$
El script lo muestra numéricamente con $c = 10$ y $\varepsilon = 0{,}01$: el exponente por variable baja de 0,193 con $n = 10^3$ a 0,0205 con $n = 10^8$.

**No refuta P ≠ NP.** El algoritmo es subexponencial pero no polinomial, y ninguna cadena de teoremas lleva de $2^{o(N)}$ a $N^{O(1)}$: es la misma situación que 3-SAT, donde un algoritmo $2^{o(n)}$ contradiría la ETH y aun así no daría P = NP.

## El que refuta solo la SETH

### (d) $k$-SAT en $O(1{,}99^n)$ para todo $k$

**Cadena:** la definición de la SETH.

Que para todo $k$ exista un algoritmo en $O(1{,}99^n)$ dice $s_k \le \log_2 1{,}99 \approx 0{,}9928$ para todo $k$, y entonces $s_\infty \le 0{,}9928 < 1$. La SETH dice que para todo $\varepsilon > 0$ hay un $k$ tal que $k$-SAT no se resuelve en $O(2^{(1 - \varepsilon)n})$. Con $\varepsilon = 0{,}007$, $2^{(1-\varepsilon)} \approx 1{,}9904 > 1{,}99$, así que el algoritmo hipotético la resuelve para **todo** $k$: **la SETH es falsa**.

**No refuta la ETH.** El resultado dice $s_k \le 0{,}9928$, y la ETH pide $s_3 > 0$, que es compatible. Tampoco refuta P ≠ NP: $1{,}99^n$ es exponencial. Es el único caso donde el "para todo $k$" importa: con $k$ fijo, $1{,}99^n$ para $k$-SAT no contradice nada, porque $s_k$ puede ser menor que 1 para cada $k$ sin que el límite lo sea.

## Los que no refutan ninguna

### (a) Vertex cover en $O(1{,}1^k (n + m))$

La ETH lleva a una cota inferior para vertex cover con parámetro $k$: no hay algoritmo en $2^{o(k)} n^{O(1)}$ (ejercicio 9 del capítulo 20, siguiendo el teorema 8). Pero $1{,}1^k = 2^{(\log_2 1{,}1) k} = 2^{0{,}1375\,k}$, con una **constante** multiplicando a $k$ en el exponente, no con $o(k)$. La cota de la ETH no se viola. Tampoco hay ningún teorema que lleve de esta velocidad a la falsedad de la SETH ni a P = NP: el algoritmo es exponencial en $k$.

Sí sería un avance: mejora los $1{,}2738^k$ de Chen, Kanj y Xia (capítulo 20, §9) y lo que da `cover_k` ($2^k$). Pero eso es otra cosa que refutar una hipótesis.

### (c) 3-SAT en $O(1{,}3^n)$

Dice $s_3 \le \log_2 1{,}3 \approx 0{,}3785$. La ETH exige $s_3 > 0$, y $0{,}3785 > 0$: compatible. La SETH habla del **límite** $s_\infty$, y una cota sobre $s_3$ no dice nada sobre $s_k$ con $k$ grande (el lema 2 baja de $k$ a 3, pero no sube). Un algoritmo exponencial no da P = NP. Entonces no refuta ninguna.

### (g) Suma de subconjuntos con $T \le n^5$

Este "resultado hipotético" **ya es un teorema**: la tabla que marca qué sumas se pueden formar, de $0$ a $T$, cuesta $O(nT)$, y con $T \le n^5$ son $O(n^6)$ operaciones. Es la tabla pseudopolinomial del capítulo 16, ejercicio 10: polinomial cuando los números son polinomiales. Que exista no contradice nada porque la suma de subconjuntos **no es fuertemente NP-dura** si P ≠ NP (teorema 3: si lo fuera, esa tabla daría P = NP). Eso es lo que la distingue de 3-PARTICIÓN, que sigue siendo NP-completa con números polinomiales.

El script corre la tabla contra la fuerza bruta en 300 instancias y cuenta las celdas: para $n = 12$ y $T = n^5 = 248\,832$, 2 866 006 celdas, menos que $n \cdot T = n^6 = 2\,985\,984$.

### (i) Una 1,5-aproximación de vertex cover

Las imposibilidades demostradas, $1{,}3606$ (Dinur y Safra) y $\sqrt 2 \approx 1{,}4142$ (Khot, Minzer y Safra), están por debajo de $1{,}5$. Una $1{,}5$-aproximación no las contradice, y tampoco contradice ETH ni SETH, que no hablan de razones. **Sería un avance** sobre la razón 2 conocida desde el capítulo 21, §3. Lo que sí contradiría, según una hipótesis distinta de las tres, es la Conjetura de los Juegos Únicos: bajo ella, ninguna razón menor que 2 es posible (Khot y Regev, 2008). Pero esa conjetura no es una de las tres del enunciado.

## Casos de prueba

[`codigo/ej05_hipoteticos.py`](codigo/ej05_hipoteticos.py) no puede demostrar las implicaciones (dependen de resultados externos que se citan), pero sí comprueba, con `assert`, cada paso que se puede ejecutar:

1. los exponentes: $\log_2 1{,}1$, $\log_2 1{,}3$, $\log_2 1{,}99 < 1$, y $1{,}3606 < 1{,}4 < \sqrt 2 < 1{,}5$;
2. **(b)** que el exponente total baja con $n$ hacia $2\varepsilon$;
3. **(e)** 171 instancias de 3-PARTICIÓN contra makespan: 134 de sí y 37 de no;
4. **(f)** 1098 pares (grafo, $k$): el óptimo de k-center es $\le 1$ si y solo si $\gamma \le k$;
5. **(g)** la tabla contra la fuerza bruta, y el conteo de celdas $\le n \cdot T$;
6. **(h)** 240 grafos en total: óptimo $n$ si hay ciclo hamiltoniano, y $\ge n - 1 + c > n^2$ si no.

Salida del script:

```
log2 de cada base (exponente de la forma 2^(c k) o 2^(c n)):
  (a) 1,1^k    c = 0.1375
  (c) 1,3^n    c = 0.3785
  (d) 1,99^n   c = 0.9928

umbrales de aproximación:
  Dinur–Safra (NP-duro por debajo de)      1.3606
  sqrt(2) (Khot–Minzer–Safra)              1.4142
  garantía conocida (Gavril)               2.0000
  vertex cover con razón 1.4: debajo de sqrt(2)? True; debajo de 1,3606? False
  vertex cover con razón 1.5: debajo de sqrt(2)? False; debajo de 1,3606? False

(b) tiempo de 3-SAT con la reducción: 2^(eps n) formulas, cada una un grafo de N <= 3 c n vértices
    c = 10; exponente total / n = 2 eps + sqrt(3 c n)/n  (eps = 0,01)
    n =      1000: exponente / n = 0.1932
    n =     10000: exponente / n = 0.0748
    n =    100000: exponente / n = 0.0373
    n =   1000000: exponente / n = 0.0255
    n = 100000000: exponente / n = 0.0205

(e) 3-PARTICIÓN -> makespan con m = q máquinas y meta B: equivalentes en 171 instancias (134 de sí, 37 de no)

(f) dominante -> k-center: opt ∈ {0, 1, 2} y opt <= 1 si y solo si gamma <= k; una 1,9-aproximación (radio entero <= 1,9·opt) lo decide: 1098 pares (grafo, k)

(g) suma de subconjuntos con T <= n^5: la tabla O(nT) = O(n^6)
      n    T = n^5       celdas          n^6
      3        243          556          729
      5       3125        14069        15625
      8      32768       246010       262144
     12     248832      2866006      2985984
```

(Se omite aquí la tabla de (h), que ya está arriba.)

Para reproducir los resultados y la figura:

```bash
python3 codigo/ej05_hipoteticos.py
python3 codigo/ej05_figuras.py
```

## Conclusión

Las tres hipótesis están anidadas: P = NP implica que la ETH es falsa, y esta implica que la SETH es falsa. Con eso, cuatro de los resultados (FPTAS del makespan, $1{,}9$ para k-center, razón $n$ para el TSP, $1{,}4$ para vertex cover) refutan P ≠ NP y arrastran a las otras dos. El independiente en $2^{\sqrt N}$ refuta la ETH y la SETH, y los $k$-SAT en $1{,}99^n$ para todo $k$ solo la SETH. Los otros cuatro (vertex cover en $1{,}1^k$, 3-SAT en $1{,}3^n$, suma de subconjuntos con $T \le n^5$ y $1{,}5$ para vertex cover) no contradicen ninguna: son resultados que la teoría deja pasar, y dos de ellos serían un avance, aunque no una refutación.
