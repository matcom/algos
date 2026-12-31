# Pregunta 10: 

★ Dados r1, ..., rn, calcula los coeficientes de (x - r1)(x - r2)...(x - rn) con O(n log^2 n) operaciones aritméticas. Escribe la recurrencia y resuélvela con el árbol de recursión del capítulo 6. ¿Por qué no sale O(n log n)?


---

## Modelo

Se cuentan operaciones aritméticas sobre los coeficientes (sumas y multiplicaciones), como en el capítulo. Multiplicar dos polinomios cuyo producto tiene $m$ coeficientes cuesta, con `multiplicar` de la §6 (FFT) o `multiplicar_ntt` de la §11 (NTT), tres transformadas de tamaño $N$ (la menor potencia de dos $\ge m$) y $N$ productos punto a punto: $M(m) = \Theta(m \log m)$, porque $m \le N < 2m$. Los polinomios se escriben con la constante primero, como en el capítulo. Para no tener que discutir el redondeo (§10), el script trabaja en $\mathbb{Z}_P$ con $P = 998244353$: calcula los coeficientes módulo $P$ sin error, que son los verdaderos cuando estos caben (con raíces enteras pequeñas, en la representación simétrica $(-P/2, P/2)$).

---

## Calcula los coeficientes de (x - r1)...(x - rn) con O(n log² n) operaciones

**Idea.** Multiplicar los factores uno a uno ($c \leftarrow c \cdot (x - r_i)$) cuesta $\sum_i \Theta(i) = \Theta(n^2)$: cada paso es barato, pero se hacen $n$ y el polinomio acumulado crece. Con divide y vencerás se parte la lista por la mitad, se calculan los dos productos de $n/2$ factores y se multiplican con la FFT. Así las multiplicaciones caras se hacen entre polinomios del mismo tamaño, que es donde la FFT rinde.

```
producto(r[1..n]):
    si n = 1: devolver [-r1, 1]                # el polinomio x - r1
    h ← ⌊n/2⌋
    L ← producto(r[1..h]);  R ← producto(r[h+1..n])
    devolver multiplicar(L, R)                  # con la FFT (§6) o la NTT (§11)
```

Los nodos del recorrido forman el **árbol de productos**: las hojas son los $x - r_i$, cada nodo es el producto de sus dos hijos y la raíz es el polinomio pedido.

**Teorema 1 (corrección).** `producto(r)` devuelve los coeficientes de $\prod_{i=1}^n (x - r_i)$.

**Demostración.** Por inducción en $n$. Con $n = 1$ devuelve $(-r_1, 1)$, que es $x - r_1$. Con $n \ge 2$, $1 \le h < n$, así que las dos llamadas son sobre listas más cortas y por hipótesis inductiva devuelven $L = \prod_{i \le h}(x - r_i)$ y $R = \prod_{i > h}(x - r_i)$. `multiplicar` es correcta (§6, §11), y $LR = \prod_{i=1}^n (x - r_i)$ por la asociatividad del producto. $\blacksquare$

**Ejemplo.** $r = (1, 2, 3, 4)$: $(x-1)(x-2) = x^2 - 3x + 2$, $(x-3)(x-4) = x^2 - 7x + 12$, y su producto es $x^4 - 10x^3 + 35x^2 - 50x + 24$. Con $r = 1, \dots, 8$, la raíz del árbol es $x^8 - 36x^7 + 546x^6 - 4536x^5 + 22449x^4 - 67284x^3 + 118124x^2 - 109584x + 40320$ (el término independiente es $8! = 40320$).

---

## Escribe la recurrencia

Para $n$ potencia de dos, cada nodo de tamaño $n$ hace dos llamadas de tamaño $n/2$ y una multiplicación cuyo producto tiene $n + 1$ coeficientes:
$$T(1) = \Theta(1), \qquad T(n) = 2\,T(n/2) + M(n + 1) = 2\,T(n/2) + \Theta(n \log n).$$
Para $n$ cualquiera, las mitades son $\lfloor n/2 \rfloor$ y $\lceil n/2 \rceil$, y lo de abajo vale con las cotas de siempre (como en el capítulo 6, se rellena hasta la siguiente potencia de dos, que a lo sumo duplica $n$).

**La cuenta exacta de la implementación.** Un nodo de tamaño $m \ge 2$ (potencia de dos) multiplica dos polinomios de $m/2 + 1$ coeficientes, cuyo producto tiene $m + 1$. La menor potencia de dos $\ge m + 1$ es $N = 2m$, y las tres NTT de tamaño $2m$ hacen $3 \cdot m \cdot \log_2(2m) = 3m(\log_2 m + 1)$ mariposas. Contando solo las mariposas:
$$B(1) = 0, \qquad B(n) = 2\,B(n/2) + 3n(\log_2 n + 1).$$

---

## Resuélvela con el árbol de recursión del capítulo 6

En el nivel $j$ del árbol ($j = 0$ es la raíz) hay $2^j$ nodos de tamaño $n/2^j$, para $j = 0, \dots, k - 1$ con $k = \log_2 n$ (las hojas, en el nivel $k$, no multiplican).

**Teorema 2.** $T(n) = \Theta(n \log^2 n)$. Para la implementación, exactamente
$$B(n) = \tfrac32\, n \log_2 n\,(\log_2 n + 3).$$

**Demostración.**
1. **Costo de un nivel.** Si combinar un nodo de tamaño $m$ cuesta entre $c_1 m \log_2 m$ y $c_2 m \log_2 m$ (con $m \ge 2$), el nivel $j$ cuesta entre $c_1 n (k - j)$ y $c_2 n(k-j)$, porque $2^j \cdot \frac{n}{2^j}\log_2\frac{n}{2^j} = n(k - j)$.
2. **Suma de los niveles.** $\sum_{j=0}^{k-1} n(k - j) = n \sum_{i=1}^{k} i = \frac{n\,k(k+1)}{2}$. Así que el costo de combinar está entre $\frac{c_1}{2} n k(k+1)$ y $\frac{c_2}{2} n k(k+1)$. Las $n$ hojas suman $\Theta(n)$. En total, $T(n) = \Theta(n \log^2 n)$.
3. **La cuenta exacta.** Con el costo $3m(\log_2 m + 1)$ por nodo, el nivel $j$ cuesta $2^j \cdot 3\frac{n}{2^j}(k - j + 1) = 3n(k - j + 1)$, y
$$B(n) = \sum_{j=0}^{k-1} 3n(k - j + 1) = 3n \sum_{i=2}^{k+1} i = 3n\Bigl(\frac{(k+1)(k+2)}{2} - 1\Bigr) = \tfrac32\, n\, k(k + 3). \qquad \blacksquare$$

El script cuenta las mariposas de su implementación para $n = 2$ a $2^{14}$ y coinciden con $B(n)$. También coincide el costo de cada nivel, $3n(k - j + 1)$: con $n = 1024$, los niveles cuestan $33\,792, 30\,720, 27\,648, \dots, 6144$, es decir, bajan $3n = 3072$ por nivel. Por ejemplo, $B(2^{10}) = 199\,680$ y $B(2^{14}) = 5\,849\,088$. $B(n)/(n\log_2^2 n)$ vale $1{,}95$ con $n = 2^{10}$ y $1{,}82$ con $n = 2^{14}$, y tiende a $3/2$, mientras que $B(n)/(n \log_2 n) = \tfrac32(k + 3)$ crece sin cota ($19{,}5$ y $25{,}5$).

**Comprobación.** El árbol da lo mismo que el producto secuencial (en $\mathbb{Z}_P$) para $n = 1$ a 69, 100, 257 y 500 con raíces al azar. Con raíces enteras en $[-5, 5]$ y $n \le 12$, la representación simétrica coincide con los coeficientes enteros exactos. En tiempo, en Python puro, el secuencial gana hasta $n = 512$ y el árbol desde $n = 1024$ ($0{,}149$ s contra $0{,}181$ s); con $n = 8192$, $1{,}9$ s contra $16{,}1$ s. Los tiempos varían de una corrida a otra; los conteos no.

---

## ¿Por qué no sale O(n log n)?

Por la forma de la recurrencia: **el trabajo por nivel no decrece geométricamente**.

1. **Comparación con mergesort.** En $T(n) = 2T(n/2) + \Theta(n)$ cada nivel cuesta $\Theta(n)$, y hay $\log n$ niveles: $\Theta(n \log n)$. Aquí la combinación es una multiplicación de polinomios, que con la FFT cuesta $\Theta(n \log n)$ y no $\Theta(n)$. El nivel $j$ cuesta $\Theta(n(\log n - j))$: casi todo $n \log n$ en los niveles de arriba, y baja en una cantidad fija por nivel (aritméticamente, $3n$ en la implementación), no a la mitad.
2. **Cota inferior para este algoritmo.** La mitad superior de los niveles, $j < k/2$, cuesta cada uno al menos $c_1 n (k - j) > c_1 n k/2$, y son $k/2$ niveles: en total, más de $c_1 n k^2/4 = \Omega(n \log^2 n)$. No es que la cota del árbol sea floja: el algoritmo hace $\Theta(n \log^2 n)$ operaciones, y $B(n)/(n \log_2 n)$ crece como $\tfrac32 \log_2 n$.
3. **El Teorema Maestro del capítulo 6** pide $f(n) = \Theta(n^d)$. Con $f(n) = n \log n$ no hay un $d$ que sirva: con $d = 1$, $a/b^d = 1$ daría $\Theta(n \log n)$, pero $f$ es mayor que $n$ por un factor $\log n$, y ese factor se repite en cada uno de los $\log n$ niveles. Es el caso "equilibrado" con un $\log$ de más, que el árbol resuelve directamente.

Para bajar a $O(n \log n)$ con este esquema, combinar tendría que costar $O(n)$, es decir, multiplicar dos polinomios de grado $n/2$ en tiempo lineal. La FFT no lo hace, y el capítulo no da ningún método que lo haga. Por eso el árbol de productos queda en $O(n \log^2 n)$, que igual es mucho mejor que el $\Theta(n^2)$ del producto secuencial.

**Conclusión.** El árbol de productos (partir las raíces en dos mitades, calcular los dos productos recursivamente y multiplicarlos con la FFT) calcula $\prod (x - r_i)$ con $T(n) = 2T(n/2) + \Theta(n \log n)$. En el árbol de recursión, el nivel $j$ cuesta $\Theta(n(\log n - j))$, y la suma de los $\log n$ niveles es $\Theta(n \log^2 n)$ (exactamente $\tfrac32 n \log_2 n(\log_2 n + 3)$ mariposas en la implementación con NTT). No sale $O(n \log n)$ porque la combinación ya cuesta $\Theta(n \log n)$ por nivel, en lugar de $\Theta(n)$ como en mergesort, y los niveles no decrecen geométricamente: la mitad de arriba del árbol ya suma $\Omega(n \log^2 n)$.

## Código

`extra 10/generate.py` implementa la NTT iterativa módulo $998244353$ (§9 y §11) con un contador de mariposas, `producto` (el árbol) y `secuencial`. Corre los ejemplos, compara el árbol con el secuencial y con los coeficientes enteros exactos, cuenta las mariposas por nivel y en total contra $B(n)$, y mide los tiempos. La salida queda en `salida.txt`, y los números de la solución salen de ahí.

**`fig1_arbol_de_productos.png` (Calcula los coeficientes...).** El árbol de productos de $r = 1, \dots, 8$: las hojas $x - r_i$, los productos de 2 y de 4 factores, y la raíz (abreviada).

**`fig2_costo_por_nivel.png` (Resuélvela con el árbol...).** Con $n = 1024$, las mariposas de cada nivel, $3n(\log_2 n - j + 1)$, que bajan en $3n$ por nivel, contra lo que costaría cada nivel si combinar fuera lineal. La diferencia entre las dos columnas es el $\log n$ de más.

**`fig3_conteo_y_tiempo.png` (¿Por qué no sale O(n log n)?).** A la izquierda, $B(n)/(n\log_2 n)$, que crece sin cota, y $B(n)/(n \log_2^2 n)$, que tiende a $3/2$. A la derecha, el tiempo del árbol contra el del producto secuencial. Respalda el análisis, que está demostrado en el texto.

**`fig4_construccion.gif` (animación).** El árbol de productos de $r = 1, \dots, 8$ construido de abajo hacia arriba, un nivel por fotograma.
