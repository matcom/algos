# Pregunta 5: 

Quita el término b: ha(x) = (ax mod p) mod m, con a entre 1 y p - 1. Para p ∈ {5, 7, 11, 13} y todo m entre 2 y p-1, enumera la probabilidad de colisión de cada par de claves de {0, ..., p-1}. ¿Es universal? Si no, da el par y los valores que lo muestran, y busca la mayor razón entre la probabilidad de colisión y 1/m en lo que enumeraste.

---

## Modelo

La familia es $\mathcal H = \{h_a : 1 \le a \le p - 1\}$ con $h_a(x) = (ax \bmod p) \bmod m$, $p$ primo, claves en $U = \{0, \dots, p-1\}$, y $a$ elegido uniforme entre los $p - 1$ valores. Es la familia de la §11 sin el término $b$. Para un par $x \ne y$ de $U$,
$$\Pr[x, y \text{ chocan}] = \frac{|\{a : h_a(x) = h_a(y)\}|}{p - 1},$$
y la familia es universal (§10) si esta probabilidad es $\le 1/m$ para **todo** par. Se enumeran $p \in \{5, 7, 11, 13\}$ y $2 \le m \le p - 1$, que son 28 combinaciones $(p, m)$.

---

## Enumera la probabilidad de colisión de cada par

El script recorre cada combinación, cada par $x < y$ de $\{0, \dots, p-1\}$ y cada $a$, y cuenta las colisiones con fracciones exactas. La tabla da, para cada $(p, m)$, el par con la mayor probabilidad (el primero en orden lexicográfico si hay empate) y su razón con $\frac1m$:

| $p$ | $m$ | ¿universal? | peor par | Pr | Pr$/(1/m)$ |
|---|---|---|---|---|---|
| 5 | 2 | sí | (0, 1) | 1/2 | 1 |
| 5 | 3 | **no** | (1, 4) | 1/2 | 1,5 |
| 5 | 4 | sí | (0, 1) | 1/4 | 1 |
| 7 | 2 | **no** | (1, 3) | 2/3 | 1,333 |
| 7 | 3 | sí | (0, 1) | 1/3 | 1 |
| 7 | 4 | **no** | (1, 3) | 1/3 | 1,333 |
| 7 | 5 | **no** | (1, 6) | 1/3 | 1,667 |
| 7 | 6 | sí | (0, 1) | 1/6 | 1 |
| 11 | 2 | **no** | (1, 3) | 3/5 | 1,2 |
| 11 | 3 | **no** | (1, 3) | 2/5 | 1,2 |
| 11 | 4 | **no** | (1, 5) | 2/5 | 1,6 |
| 11 | 5 | sí | (0, 1) | 1/5 | 1 |
| 11 | 6 | **no** | (1, 3) | 1/5 | 1,2 |
| 11 | 7 | **no** | (1, 7) | 1/5 | 1,4 |
| 11 | 8 | **no** | (1, 5) | 1/5 | 1,6 |
| 11 | 9 | **no** | (1, 10) | 1/5 | 1,8 |
| 11 | 10 | sí | (0, 1) | 1/10 | 1 |
| 13 | 2 | **no** | (1, 3) | 2/3 | 1,333 |
| 13 | 3 | **no** | (1, 4) | 1/2 | 1,5 |
| 13 | 4 | **no** | (1, 3) | 1/3 | 1,333 |
| 13 | 5 | **no** | (1, 6) | 1/3 | 1,667 |
| 13 | 6 | sí | (0, 1) | 1/6 | 1 |
| 13 | 7 | **no** | (1, 5) | 1/6 | 1,167 |
| 13 | 8 | **no** | (1, 3) | 1/6 | 1,333 |
| 13 | 9 | **no** | (1, 4) | 1/6 | 1,5 |
| 13 | 10 | **no** | (1, 6) | 1/6 | 1,667 |
| 13 | 11 | **no** | (1, 12) | 1/6 | 1,833 |
| 13 | 12 | sí | (0, 1) | 1/12 | 1 |

Las probabilidades de todos los pares de $p = 13$ con $m = 6, 4, 11$ están en la figura 1. La estructura que se ve en la tabla se explica con dos lemas.

**Lema 1 (los pares con el 0).** Para $y \ne 0$, $\Pr[0, y \text{ chocan}] = \dfrac{\lfloor (p-1)/m \rfloor}{p - 1} \le \dfrac1m$.

*Prueba.* $h_a(0) = 0$ para todo $a$. Como $p$ es primo e $y \not\equiv 0$, la aplicación $a \mapsto ay \bmod p$ es una biyección de $\{1, \dots, p-1\}$ en sí mismo (si $ay \equiv a'y$, entonces $p \mid (a - a')y$, y por tanto $a = a'$). Entonces $t = ay \bmod p$ recorre $1, \dots, p - 1$ una vez cada uno, y el par choca si y solo si $m \mid t$. Hay $\lfloor (p-1)/m \rfloor$ múltiplos de $m$ en ese rango, y $\lfloor (p-1)/m \rfloor \le (p-1)/m$. $\square$

**Lema 2 (los demás pares dependen solo de la razón).** Sean $x, y \ne 0$ distintos y $c = y\,x^{-1} \bmod p$, con $c \ne 0, 1$. Entonces
$$\Pr[x, y \text{ chocan}] = \frac{|\{t \in \{1, \dots, p-1\} : t \equiv (ct \bmod p) \pmod m\}|}{p - 1}.$$

*Prueba.* Como en el Lema 1, $t = ax \bmod p$ recorre $\{1, \dots, p-1\}$ biyectivamente cuando $a$ lo hace, y $ay \equiv a\,cx \equiv ct \pmod p$. Cambiando la variable de $a$ a $t$ sale la fórmula, en la que $x$ e $y$ solo aparecen a través de $c$. $\square$

El script comprueba los dos lemas en las 28 combinaciones. Por ejemplo, el par $(1, 12)$ de $p = 13$ tiene $c = 12 \equiv -1$, igual que $(2, 11)$, $(3, 10)$, etc., que es la antidiagonal roja de la figura 1 con $m = 11$.

---

## ¿Es universal?

**No, en general.** De las 28 combinaciones, solo 8 son universales: exactamente $m = p - 1$ y $m = \frac{p-1}{2}$ para cada uno de los cuatro primos. Las otras 20 tienen algún par con probabilidad mayor que $\frac1m$.

**El par y los valores que lo muestran.** El caso más pequeño es $p = 5$, $m = 3$, $x = 1$, $y = 4$:

| $a$ | $a \cdot 1 \bmod 5$ | $a \cdot 4 \bmod 5$ | $h_a(1)$ | $h_a(4)$ | |
|---|---|---|---|---|---|
| 1 | 1 | 4 | 1 | 1 | choca |
| 2 | 2 | 3 | 2 | 0 | |
| 3 | 3 | 2 | 0 | 2 | |
| 4 | 4 | 1 | 1 | 1 | choca |

Chocan 2 de 4, así que $\Pr = \frac12 > \frac13$.

Este ejemplo forma parte de una familia infinita: con $m = p - 2$, el par $(x, p - x)$ rompe la universalidad para todo primo $p \ge 5$.

**Teorema 1.** Sea $p \ge 5$ primo y $m = p - 2$. Para todo $x \in \{1, \dots, p-1\}$, el par $(x, p - x)$ choca con probabilidad $\frac{2}{p-1} > \frac1m$. La razón con $\frac1m$ es $\frac{2(p-2)}{p-1}$, que tiende a 2.

**Demostración.**
1. Para el par $(x, p - x)$, $c = (p - x)x^{-1} \equiv -1 \pmod p$, así que $ct \bmod p = p - t$ para $t \in \{1, \dots, p-1\}$. Por el Lema 2, el par choca para el valor $t$ si y solo si $t \equiv p - t \pmod m$, es decir, si $m \mid p - 2t$.
2. Con $m = p - 2$, $p - 2t \equiv 2 - 2t = -2(t - 1) \pmod{p-2}$. Como $p$ es impar, $p - 2$ es impar y primo con 2, así que $m \mid p - 2t$ si y solo si $(p-2) \mid (t - 1)$.
3. Con $t - 1 \in \{0, \dots, p - 2\}$, eso pasa solo con $t - 1 = 0$ o $t - 1 = p - 2$, es decir, $t = 1$ o $t = p - 1$: dos valores de $t$, y por tanto dos valores de $a$.
4. La probabilidad es $\frac{2}{p-1}$, y $\frac{2}{p-1} > \frac{1}{p-2}$ si y solo si $2(p-2) > p - 1$, es decir, $p > 3$. $\blacksquare$

Con $p = 5, 7, 11, 13$ se obtienen las razones $1{,}5$, $1{,}667$, $1{,}8$ y $1{,}833$ de la tabla, y el script comprueba que los únicos $a$ que hacen chocar a $(1, p-1)$ son $a = 1$ y $a = p - 1$.

**Por qué las 8 combinaciones sí son universales.**

**Teorema 2.** Con $m = p - 1$ y con $m = \frac{p-1}{2}$ (para $p \ge 5$), la familia sin $b$ es universal.

**Demostración.** Los pares con el 0 cumplen la cota por el Lema 1. Sean $x, y \ne 0$, sea $c$ como en el Lema 2, y para cada $t$ sea $s = ct \bmod p$. Como $c \ne 1$, $s \ne t$, y los dos están en $\{1, \dots, p-1\}$.

- **$m = p - 1$.** $|t - s| \le p - 2 < m$, así que $t \equiv s \pmod m$ obligaría a $t = s$. Nunca chocan: la probabilidad es $0$.
- **$m = q = \frac{p-1}{2}$**, con $p = 2q + 1$. Como $t, s \in \{1, \dots, 2q\}$ son distintos, $t \equiv s \pmod q$ si y solo si $s = t + q$ o $s = t - q$.
  - *$s = t + q$.* Necesita $t \le q$ y $ct \equiv t + q$, es decir, $(c - 1)t \equiv q \pmod p$. Como $c - 1$ es invertible, esa congruencia tiene una única solución $t_0 \in \{0, \dots, p-1\}$, con $t_0 \ne 0$ porque $q \not\equiv 0$. Este caso aporta 1 valor si $1 \le t_0 \le q$ y 0 si no.
  - *$s = t - q$.* Necesita $t \ge q + 1$ y $(c - 1)t \equiv -q$, cuya única solución es $t_1 = p - t_0$. Se cumple $q + 1 \le p - t_0 \le 2q$ si y solo si $1 \le t_0 \le q$.

  Los dos casos aportan lo mismo, así que el par choca para 0 o 2 valores de $t$, y la probabilidad es $0$ o $\frac{2}{p-1} = \frac1q = \frac1m$. $\blacksquare$

Que el resto de las combinaciones enumeradas no sean universales es un resultado de la enumeración, no de una demostración general. Para $m = p - 2$ el Teorema 1 lo demuestra para todo primo $p \ge 5$.

**Por qué el término $b$ arreglaba esto.** En la demostración de la §11, el par $(r, s)$ de valores módulo $p$ recorre uniformemente **todos** los $p(p-1)$ pares con $r \ne s$, y de ellos solo una fracción $\le \frac1m$ es congruente módulo $m$. Sin $b$, el par de valores es $(t, ct)$: solo $p - 1$ pares, sobre la "recta" que fija $c$. Una recta puede pasar por los pares congruentes más veces de lo que les toca, como la recta $s = p - t$ con $m = p - 2$, que acierta en $t = 1$ y $t = p - 1$.

---

## La mayor razón entre la probabilidad de colisión y 1/m

En todo lo enumerado, la mayor razón es
$$\frac{\Pr}{1/m} = \frac{1/6}{1/11} = \frac{11}{6} \approx 1{,}833,$$
con $p = 13$, $m = 11$ y el par $(1, 12)$, igual que cualquier par $(x, 13 - x)$. Es el caso $p = 13$ del Teorema 1, $\frac{2(p-2)}{p-1}$. En cada uno de los cuatro primos, la mayor razón está en $m = p - 2$ (figura 2): $1{,}5$, $1{,}667$, $1{,}8$ y $1{,}833$. Que esto se mantenga para primos mayores no se comprobó, y no se afirma.

**Conclusión.** Sin el término $b$, la familia $h_a(x) = (ax \bmod p) \bmod m$ **no es universal** en general. De las 28 combinaciones enumeradas, solo $m = p - 1$ y $m = \frac{p-1}{2}$ lo son. El contraejemplo más pequeño es $p = 5$, $m = 3$ con el par $(1, 4)$, que choca con probabilidad $\frac12 > \frac13$. La mayor razón entre la probabilidad de colisión y $1/m$ es $\frac{11}{6} \approx 1{,}83$, con $p = 13$, $m = 11$ y el par $(1, 12)$. El Teorema 1 explica ese par: con $m = p - 2$, los pares $(x, p - x)$ chocan con probabilidad $\frac{2}{p-1}$ para todo primo $p \ge 5$, así que la razón se acerca a 2.

## Código

`extra 05/generate.py` enumera, con fracciones exactas, la probabilidad de colisión de cada par para las 28 combinaciones $(p, m)$. Imprime la tabla, identifica las combinaciones universales, busca la mayor razón y comprueba los Lemas 1 y 2 y el Teorema 1 (con todos los pares $(x, p-x)$). Imprime también el ejemplo $p = 5$, $m = 3$ valor por valor. La salida queda en `salida.txt`.

**`fig1_matrices_p13.png` (Enumera la probabilidad de colisión de cada par).** Para $p = 13$ y $m = 6, 4, 11$, la matriz de $\Pr[x, y \text{ chocan}] \cdot m$ para cada par. En azul, los pares que cumplen la cota (hasta 1 inclusive); en rojo, los que la pasan, con su valor. Con $m = 6$ todo es azul. Con $m = 11$, los únicos pares rojos forman la antidiagonal $y = 13 - x$ del Teorema 1. La primera fila y la primera columna (los pares con el 0) nunca son rojas, como dice el Lema 1.

**`fig2_tabla_de_razones.png` (¿Es universal? y la mayor razón).** Una casilla por combinación $(p, m)$, con la mayor razón $\Pr/(1/m)$ y el par que la alcanza. En verde, las 8 combinaciones universales ($m = \frac{p-1}{2}$ y $m = p - 1$). El rojo es más intenso cuanto mayor es la razón, y el máximo de cada fila está en $m = p - 2$.

**`fig3_par_opuesto.png` (Teorema 1).** Con $p = 13$, $m = 11$, las cubetas $h_a(1) = a \bmod 11$ (azul) y $h_a(12) = (13 - a) \bmod 11$ (gris) para cada $a$. Solo coinciden en $a = 1$ y $a = 12$, y eso da $\Pr = \frac{2}{12} = \frac16 > \frac1{11}$.
