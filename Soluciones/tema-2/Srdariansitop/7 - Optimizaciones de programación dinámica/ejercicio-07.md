# Pregunta 7: 

**[modelar]** Se quiere partir un arreglo de $n$ enteros no negativos en $t$ bloques contiguos minimizando la suma de los cuadrados de las sumas de los bloques. Escribe la DP por capas de la §11. Demuestra que $C(j, i) = (P_i - P_j)^2$, con $P$ las sumas de prefijos, cumple la desigualdad del cuadrilátero, y adapta el Lema 2 para concluir que el corte óptimo no decrece. Implementa la optimización por divide y vencerás y demuestra que cuesta $O(t\, n \log n)$.

---

## Modelo

El arreglo es $a_1, \dots, a_n$ con $a_q \ge 0$ enteros, y $P_i = a_1 + \dots + a_i$ ($P_0 = 0$). Como en la §11, el bloque $(j, i]$ son los elementos $a_{j+1}, \dots, a_i$, y su costo es el cuadrado de su suma:

$$C(j, i) = (P_i - P_j)^2.$$

Se quiere partir $(0, n]$ en $t \le n$ bloques contiguos y no vacíos, con fronteras $0 = j_0 < j_1 < \dots < j_t = n$, minimizando $\sum_{q=1}^{t} C(j_{q-1}, j_q)$.

## La DP por capas

$D_s(i)$ es el costo mínimo de partir los $i$ primeros elementos en $s$ bloques no vacíos (definido para $i \ge s$):

$$D_1(i) = C(0, i) = P_i^2, \qquad D_s(i) = \min_{s-1 \le j < i} \bigl( D_{s-1}(j) + C(j, i) \bigr) \quad (s \ge 2,\ i \ge s).$$

La respuesta es $D_t(n)$.

**Por qué es correcta.** En una partición de $(0, i]$ en $s \ge 2$ bloques, el último es $(j, i]$ para alguna frontera $j$, y los $s - 1$ primeros parten $(0, j]$, lo que exige $j \ge s - 1$ (cada bloque tiene al menos un elemento) y $j < i$ (el último no es vacío). El costo es el de esa partición de $(0, j]$ más $C(j, i)$, y si la primera parte no fuera óptima se podría cambiar por una mejor sin tocar el último bloque. Así que el mínimo es $D_{s-1}(j) + C(j, i)$ con el mejor $j$.

Llamamos $\mathrm{opt}_s(i)$ al **mayor** $j$ que realiza el mínimo. Evaluada tal cual, la capa $s$ prueba $i - s + 1$ cortes para cada $i$: $O(n^2)$ por capa y $O(t\,n^2)$ en total.

**Ejemplo a mano.** $a = (2, 3, 1, 4, 2)$, $P = (0, 2, 5, 6, 10, 12)$, $t = 3$.

| | $i = 1$ | $2$ | $3$ | $4$ | $5$ |
|---|---|---|---|---|---|
| $D_1(i) = P_i^2$ | 4 | 25 | 36 | 100 | 144 |
| $D_2(i)$ | | 13 | 20 | 50 | 72 |
| $\mathrm{opt}_2(i)$ | | 1 | 1 | 2 | 3 |
| $D_3(i)$ | | | 14 | 36 | **54** |
| $\mathrm{opt}_3(i)$ | | | 2 | 3 | 4 |

Por ejemplo, $D_2(5) = \min(4 + 100,\ 25 + 49,\ 36 + 36,\ 100 + 4) = 72$ con $j = 3$, y $D_3(5) = \min(13 + 49,\ 20 + 36,\ 50 + 4) = 54$ con $j = 4$. Siguiendo los cortes, $\mathrm{opt}_3(5) = 4$ y $\mathrm{opt}_2(4) = 2$: los bloques son $(2, 3)$, $(1, 4)$ y $(2)$, con sumas 5, 5 y 2, y costo $25 + 25 + 4 = 54$. La fuerza bruta sobre las seis particiones en tres bloques da también 54. Los cortes óptimos de cada fila no bajan: $1, 1, 2, 3$ y $2, 3, 4$.

## $C(j, i) = (P_i - P_j)^2$ cumple la desigualdad del cuadrilátero

**Lema 1.** Para $a \le b \le c \le d$, $C(a, c) + C(b, d) \le C(a, d) + C(b, c)$.

**Demostración.** Escribimos $p_x = P_x$. Al desarrollar los cuatro cuadrados, los términos $p_x^2$ aparecen una vez a cada lado ($p_a^2, p_c^2, p_b^2, p_d^2$) y se cancelan. Quedan los productos cruzados:

$$\bigl[C(a, c) + C(b, d)\bigr] - \bigl[C(a, d) + C(b, c)\bigr] = -2p_ap_c - 2p_bp_d + 2p_ap_d + 2p_bp_c = -2\,(p_b - p_a)(p_d - p_c).$$

Como los $a_q$ no son negativos, $P$ no decrece: $p_b - p_a \ge 0$ porque $a \le b$, y $p_d - p_c \ge 0$ porque $c \le d$. El producto es $\ge 0$, y la diferencia es $\le 0$. $\square$

La desigualdad es estricta exactamente cuando hay elementos positivos tanto en $(a, b]$ como en $(c, d]$.

**Qué hipótesis se usa.** Solo que $P$ no decrece, es decir, $a_q \ge 0$. Con negativos falla: con el arreglo $(5, -1, 4, 4)$, $P = (0, 5, 4, 8, 12)$ y $(a, b, c, d) = (1, 2, 3, 4)$, el lado izquierdo es $C(1, 3) + C(2, 4) = 9 + 64 = 73$ y el derecho $C(1, 4) + C(2, 3) = 49 + 16 = 65$.

## El corte óptimo no decrece (Lema 2 adaptado)

Para la capa $s$ escribimos $f_j(i) = D_{s-1}(j) + C(j, i)$, el costo de terminar en $i$ con el último corte en $j$; vale si $s - 1 \le j < i$.

**Lema 2′.** Para $s \ge 2$ y $s \le i < i'$, $\mathrm{opt}_s(i) \le \mathrm{opt}_s(i')$.

**Demostración.**

1. *La desigualdad de dos cortes.* Sean $j < j'$ dos cortes que valen para $i$ y para $i'$, es decir, $s - 1 \le j < j' < i < i'$. El Lema 1 sobre $j \le j' \le i \le i'$ da $C(j, i) + C(j', i') \le C(j, i') + C(j', i)$. Sumando $D_{s-1}(j) + D_{s-1}(j')$ a los dos lados y agrupando,
$$f_j(i) + f_{j'}(i') \le f_j(i') + f_{j'}(i), \quad\text{o sea}\quad f_{j'}(i') - f_j(i') \;\le\; f_{j'}(i) - f_j(i). \tag{$*$}$$
En palabras: si el corte mayor $j'$ es al menos tan bueno como $j$ para $i$, también lo es para $i'$.
2. *La contradicción.* Supongamos que $j' = \mathrm{opt}_s(i)$ es mayor que $j = \mathrm{opt}_s(i')$. Los dos valen para los dos índices: $j' < i < i'$, y $s - 1 \le j < j'$. El lado derecho de $(*)$ es $\le 0$ porque $j'$ es óptimo para $i$. Entonces $f_{j'}(i') \le f_j(i') = D_s(i')$: $j'$ también es óptimo para $i'$, y es mayor que $\mathrm{opt}_s(i')$, que era el mayor. Contradicción. $\square$

**Qué cambió respecto al Lema 2 del capítulo.**

- Aquí hay un solo extremo que se mueve (el final $i$ del último bloque) y no dos, así que hay una sola desigualdad que demostrar, la análoga a $K(i, j-1) \le K(i, j)$.
- El término que se suma, $D_{s-1}(j)$, **sí depende del corte** $j$, pero no del extremo $i$ que se mueve: en $(*)$ aparece igual a los dos lados y se cancela al agrupar. Es la condición de la §6 vista desde el otro lado: allí $w(i, j)$ dependía del intervalo pero no de la raíz, y aquí $D_{s-1}(j)$ depende del corte pero no del extremo. El único término que depende a la vez del corte y del extremo es $C(j, i)$, y por eso es a él al que se le pide la desigualdad del cuadrilátero.
- No hace falta que $D_{s-1}$ cumpla nada, ni la monotonía por inclusión: la desigualdad del cuadrilátero se usa solo sobre $C$, que es dato, y no sobre la función que la DP calcula. Por eso no hay un análogo del Lema 1 de Yao.

Con negativos la monotonía puede fallar: con el arreglo $(5, -1, 4, 4)$ y $s = 2$, los cortes óptimos para $i = 2, 3, 4$ son $1, 2, 1$ ($D_2(3) = \min(25 + 9, 16 + 16) = 32$ con $j = 2$, pero $D_2(4) = \min(25 + 49, 16 + 64, 64 + 16) = 74$ con $j = 1$). En 1000 arreglos al azar con valores entre $-5$ y $5$, la desigualdad del cuadrilátero vale solo en 118 y el corte es monótono en 689. Con valores no negativos, las dos valen en los 1000.

## La optimización por divide y vencerás

**Algoritmo** (una capa $s \ge 2$, con la capa $s - 1$ ya calculada).

```
resolver(lo, hi, olo, ohi):          # calcula D_s(i) para i en [lo, hi],
    si lo > hi: volver               # sabiendo que opt_s(i) está en [olo, ohi]
    mid ← ⌊(lo + hi)/2⌋
    recorrer j = olo, ..., min(mid - 1, ohi):
        quedarse con el mayor j que minimiza D_{s-1}(j) + C(j, mid)
    D_s(mid) ← ese mínimo;  opt_s(mid) ← ese j  (llamado b)
    resolver(lo, mid - 1, olo, b)
    resolver(mid + 1, hi, b, ohi)

para s = 2, ..., t:  resolver(s, n, s - 1, n - 1)
```

```python
def dp_dyv(a, t):
    n, P = len(a), prefijos(a)
    D = [[INF] * (n + 1) for _ in range(t + 1)]
    opt = [[None] * (n + 1) for _ in range(t + 1)]
    for i in range(1, n + 1):
        D[1][i], opt[1][i] = costo(P, 0, i), 0

    def resolver(s, lo, hi, olo, ohi):
        if lo > hi:
            return
        mid = (lo + hi) // 2
        mejor, arg = INF, None
        for j in range(olo, min(mid - 1, ohi) + 1):
            v = D[s - 1][j] + costo(P, j, mid)
            if v <= mejor:                      # <= se queda con el mayor corte
                mejor, arg = v, j
        D[s][mid], opt[s][mid] = mejor, arg
        resolver(s, lo, mid - 1, olo, arg)
        resolver(s, mid + 1, hi, arg, ohi)

    for s in range(2, t + 1):
        resolver(s, s, n, s - 1, n - 1)
    return D, opt
```

**Correctitud.** *Invariante*: cuando se llama `resolver(lo, hi, olo, ohi)`, para todo $i \in [lo, hi]$ el verdadero $\mathrm{opt}_s(i)$ está en $[olo, ohi]$.

1. *Al principio* vale: todo corte válido está en $[s-1, n-1]$.
2. *En la llamada.* El verdadero $\mathrm{opt}_s(mid)$ está en $[olo, ohi]$ y además es $\le mid - 1$, así que está en el rango recorrido. El mínimo sobre el rango es entonces el mínimo sobre todos los cortes, $D_s(mid)$, y el recorrido con `<=` devuelve el mayor corte óptimo del rango, que es $\mathrm{opt}_s(mid)$, porque ningún corte óptimo es mayor que él. Llamemos $b$ a ese valor.
3. *Se conserva.* Para $i < mid$, el Lema 2′ da $\mathrm{opt}_s(i) \le b$, y el invariante da $\mathrm{opt}_s(i) \ge olo$: está en $[olo, b]$. Para $i > mid$, $\mathrm{opt}_s(i) \ge b$ y $\le ohi$: está en $[b, ohi]$.

Cada $i \in [s, n]$ es el `mid` de exactamente una llamada, y en ella se calcula bien. Por inducción en $s$, todas las capas quedan bien calculadas.

**Teorema.** La optimización hace a lo sumo $2n\,(\lfloor \log_2 n \rfloor + 1)$ evaluaciones por capa, y $O(t\, n \log n)$ en total.

**Demostración.**

1. *Profundidad.* La llamada raíz de la capa tiene $N = n - s + 1 \le n$ índices, y cada hija tiene a lo sumo $\lfloor N'/2 \rfloor$ de los $N'$ de su madre. A profundidad $\ell$ quedan a lo sumo $\lfloor N / 2^\ell \rfloor$, que es 0 si $\ell > \log_2 N$. Hay a lo sumo $\lfloor \log_2 n \rfloor + 1$ niveles con llamadas que recorren algo.
2. *Un nivel.* Ordenamos de izquierda a derecha las llamadas de una misma profundidad, con rangos de candidatos $[o_1, o'_1], [o_2, o'_2], \dots, [o_r, o'_r]$. Entre dos llamadas consecutivas hay un `mid` $M$ de un antepasado común que las separa, con corte $b_M$: todas las llamadas que descienden de su lado izquierdo tienen $ohi \le b_M$ (los rangos solo se achican al bajar) y todas las del lado derecho $olo \ge b_M$. Luego $o'_q \le o_{q+1}$: los rangos se tocan a lo sumo en un extremo.
3. *Suma de un nivel.* La llamada $q$ evalúa a lo sumo $o'_q - o_q + 1$ cortes, así que el nivel evalúa a lo sumo
$$\sum_{q=1}^{r} (o'_q - o_q + 1) \le (o'_r - o_1) + r \le (n - 1) + n < 2n,$$
porque los cortes están entre 0 y $n - 1$ y hay a lo sumo $r \le n$ llamadas (sus rangos de índices son disjuntos y no vacíos).
4. *Total.* Por capa, a lo sumo $2n\,(\lfloor \log_2 n \rfloor + 1)$ evaluaciones, más $O(1)$ de trabajo en cada una de las $N \le n$ llamadas. La primera capa cuesta $O(n)$. Con $t - 1$ capas más, $O(t\, n \log n)$. $\blacksquare$

La memoria es $O(t\,n)$ con las tablas completas (o $O(n)$ guardando solo dos capas, si no se quiere reconstruir la partición), más la pila de recursión, de profundidad $O(\log n)$.

## Implementación y pruebas

- **Contra la fuerza bruta.** En 600 instancias al azar ($n \le 10$, $1 \le t \le n$, valores de 0 a 6), la DP cuadrática coincide con la enumeración de todas las particiones en las 600, y la de divide y vencerás coincide con la cuadrática en **todas** las celdas $D_s(i)$ de las 600.
- **Hipótesis.** En 1000 arreglos al azar no negativos se cumplen la desigualdad del cuadrilátero y la monotonía del corte en los 1000.
- **Evaluaciones**, con $t = 8$ y valores entre 0 y 100. La columna cuadrática es la cuenta exacta $\sum_{s=2}^{t} N_s (N_s + 1)/2$, con $N_s = n - s + 1$, comprobada ejecutando la DP hasta $n = 256$.

| $n$ | cuadrática | divide y vencerás | cota $(t-1)\,2n(\lfloor\log_2 n\rfloor + 1)$ | dyv $/ ((t-1)\,n \log_2 n)$ |
|---|---|---|---|---|
| 64 | 12 824 | 2 329 | 6 272 | 0,866 |
| 128 | 54 264 | 5 728 | 14 336 | 0,913 |
| 256 | 223 160 | 13 455 | 32 256 | 0,939 |
| 512 | 905 016 | 30 760 | 71 680 | 0,954 |
| 1 024 | 3 644 984 | 69 165 | 157 696 | 0,965 |
| 2 048 | 14 629 944 | 152 876 | 344 064 | 0,969 |
| 4 096 | 58 619 960 | 334 405 | 745 472 | 0,972 |

La razón con $(t-1)\, n \log_2 n$ se estabiliza por debajo de 1, y el conteo queda siempre por debajo de la mitad de la cota: en la práctica los rangos de un nivel suman cerca de $n$, no $2n$. Para $n = 4096$ la optimización hace 175 veces menos evaluaciones que la DP cuadrática.

**Conclusión.** La DP por capas es $D_s(i) = \min_{j<i}(D_{s-1}(j) + (P_i - P_j)^2)$. Como $P$ no decrece, $C(j, i) = (P_i - P_j)^2$ cumple la desigualdad del cuadrilátero, con diferencia $-2(P_b - P_a)(P_d - P_c)$, y con ella el mayor corte óptimo no decrece en $i$. Eso permite el divide y vencerás sobre el corte, cuyos rangos de un mismo nivel se tocan solo en los extremos: $O(n \log n)$ por capa y $O(t\, n \log n)$ en total.

## Código

`extra 07/generate.py` implementa la DP cuadrática, la de divide y vencerás y la fuerza bruta, hace las comprobaciones y las mediciones de arriba, y busca el contraejemplo con negativos. La salida está en `salida.txt`.

**`fig1_particion_optima.png` (el problema).** El arreglo $(4, 1, 7, 2, 2, 8, 3, 1, 5, 6)$ partido en $t = 4$ bloques de forma óptima, con fronteras $0, 3, 6, 9, 10$, sumas $12, 12, 9, 6$ y costo $144 + 144 + 81 + 36 = 405$.

**`fig2_recursion_dyv.png` (el algoritmo y su costo).** La recursión de divide y vencerás en una capa, para 32 elementos al azar. Cada nivel muestra en azul los rangos de índices de sus llamadas (el punto es el `mid`), en naranja los candidatos que recorre cada una y en verde el corte óptimo encontrado. Los rangos naranjas de un mismo nivel se tocan solo en los extremos, y por eso cada nivel recorre $O(n)$ candidatos (15, 23, 29, 34 y 43 en este caso).

**`fig3_evaluaciones.png` (medición).** A la izquierda, las evaluaciones de la DP cuadrática, de divide y vencerás y la cota, en escala logarítmica, para $n = 64, \dots, 4096$ y $t = 8$. A la derecha, divide y vencerás dividido por $(t-1)\, n \log_2 n$, que se estabiliza cerca de 0,97. Respalda la demostración del costo, pero no la sustituye.
