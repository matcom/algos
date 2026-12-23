# Ejercicio 2 · Dos golosos para el árbol de búsqueda óptimo

**[entrada que rompe]** · capítulos 9 (§5) y 12 (§2) · Resumen de la Parte II

> Para el árbol binario de búsqueda óptimo del capítulo 12, §2, se proponen dos golosos que eligen la raíz y siguen por recursión en cada lado: (i) la clave más buscada; (ii) la clave que deja más liviano el más pesado de sus dos subárboles.
> (a) Para cada regla, encuentra frecuencias distintas entre sí, y sin empates en la regla (ii), donde no da el óptimo, y calcula los dos costos con la recurrencia de la §2.
> (b) Intenta para la regla (i) un argumento de intercambio como el del capítulo 9, §5: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso no se puede escribir?

Todo lo que se afirma abajo está ejecutado: la lógica está en [`ejercicio_02.py`](ejercicio_02.py), las figuras las dibuja [`ejercicio_02_figuras.py`](ejercicio_02_figuras.py) y los 27 casos de prueba están en [`test_ejercicio_02.py`](test_ejercicio_02.py).

## Respuestas

| parte | respuesta |
|---|---|
| (a) regla (i) | $f = (4, 3, 2)$. La regla pone de raíz la clave 1 (la más buscada) y arma la cadena $(1\ .\ (2\ .\ 3))$ con costo **16**. El óptimo cuesta **15**, es el árbol $(2\ 1\ 3)$ y es el único. Con 1 o 2 claves la regla nunca falla, así que 3 es el mínimo. |
| (a) regla (ii) | $f = (4, 2, 5)$. La regla mira los máximos $7, 5, 6$, elige la clave 2 (¡la menos buscada!) y arma $(2\ 1\ 3)$ con costo **20**. El óptimo cuesta **19**: $(3\ (1\ .\ 2)\ .)$. También 3 es el mínimo. |
| (a) las dos a la vez | $f = (3, 4, 2, 6)$: regla (i) 29, regla (ii) 31, óptimo 28. |
| (b) | El paso que no se puede escribir es la conjunción de dos frases: *"el árbol intercambiado sigue siendo un árbol de búsqueda"* y *"no cuesta más"*. Cambiar las etiquetas de la raíz y de la clave más buscada baja el costo en $(f_m - f_r)\,p$, pero deja un árbol desordenado; la única operación legal que sube a $m$, la rotación, cambia el costo en $(f_y + w(C)) - (f_x + w(A))$, que depende del **peso de subárboles enteros** y no de $f_m \ge f_r$. No es una falla de la demostración: la afirmación es falsa, y en $(4, 3, 2)$ todo óptimo tiene la raíz en la clave 2. |

---

## 0. El modelo, y qué quiere decir cada palabra del enunciado

Las $n$ claves son $1 < 2 < \dots < n$ y la clave $k$ se busca $f_k$ veces. Una clave a profundidad $p$ (la raíz tiene profundidad 0) cuesta $p + 1$ comparaciones, y el costo de un árbol es $\sum_k f_k (p_k + 1)$. Con $w(i, j) = f_{i+1} + \dots + f_j$ y $c(i, i) = 0$, el capítulo 12 da

$$c(i, j) = w(i, j) + \min_{i < k \le j} \bigl( c(i, k-1) + c(k, j) \bigr), \qquad \text{y el óptimo es } c(0, n).$$

**El costo de un goloso, con la misma recurrencia.** Un goloso es la misma recurrencia con el $\min$ reemplazado por *una* elección $k = k(i, j)$ que dicta la regla:

$$g(i, j) = w(i, j) + g(i, k-1) + g(k, j).$$

Eso es lo que "calcula los dos costos con la recurrencia de la §2" pide: $c$ y $g$ se evalúan con la misma fórmula y solo difieren en cómo se elige $k$. `test_el_costo_de_un_goloso_por_la_recurrencia_es_el_de_la_definicion` comprueba, en 500 instancias al azar, que $g(0, n)$ es el costo del árbol que se construye, calculado por la definición $\sum f_k (p_k + 1)$.

**Cómo se leen las reglas.**

- **Regla (i).** En cada intervalo $[i, j]$, la raíz es la clave de mayor $f$. Hay empate si el máximo se repite; "frecuencias distintas entre sí" lo evita.
- **Regla (ii).** Para cada candidata $k$ se miran los pesos de sus dos subárboles, $w(i, k-1)$ y $w(k, j)$ (la raíz **no** cuenta en ninguno), y se toma el mayor. La regla elige la $k$ que minimiza ese máximo. "Sin empates" quiere decir que el mínimo es único **en cada llamada recursiva**, no solo en la primera: si en una llamada hay dos candidatas, "el" goloso no está definido. El código lo vigila y devuelve `sin_empates = False` si ocurre (`test_empates_se_detectan`).

**El oráculo.** Como en el capítulo 12, un contraejemplo no se cree hasta que se enumeran todos los árboles: con $n$ claves hay Catalan$(n)$ (5 con 3 claves, 14 con 4, 429 con 7) y la DP coincide con el mínimo de la enumeración en 300 instancias al azar (`test_dp_contra_enumeracion`, `test_catalan`).

## 1. (a) La regla (i): la clave más buscada

### 1.1 El ejemplo

Tomamos $f = (4, 3, 2)$: tres frecuencias distintas, la clave más buscada es la 1.

**El óptimo, a mano.** Pesos: $w(0,1) = 4$, $w(1,2) = 3$, $w(2,3) = 2$, $w(0,2) = 7$, $w(1,3) = 5$, $w(0,3) = 9$. Los intervalos de una clave valen $c(0,1) = 4$, $c(1,2) = 3$, $c(2,3) = 2$. Luego:

- $c(0,2) = 7 + \min\{\,c(0,0) + c(1,2),\; c(0,1) + c(2,2)\,\} = 7 + \min\{3, 4\} = 10$, con raíz 1.
- $c(1,3) = 5 + \min\{\,c(1,1) + c(2,3),\; c(1,2) + c(3,3)\,\} = 5 + \min\{2, 3\} = 7$, con raíz 2.
- $c(0,3) = 9 + \min\{\,c(0,0) + c(1,3),\; c(0,1) + c(2,3),\; c(0,2) + c(3,3)\,\} = 9 + \min\{7,\ 6,\ 10\} = \mathbf{15}$, con raíz **2**.

Las tablas completas, tal como las imprime el programa:

| $c(i, j)$ | $j = 1$ | $j = 2$ | $j = 3$ |   | $K(i, j)$ | $j = 1$ | $j = 2$ | $j = 3$ |
|---|---:|---:|---:|---|---|---:|---:|---:|
| $i = 0$ | 4 | 10 | **15** |   | $i = 0$ | 1 | 1 | **2** |
| $i = 1$ | | 3 | 7 |   | $i = 1$ | | 2 | 2 |
| $i = 2$ | | | 2 |   | $i = 2$ | | | 3 |

**El goloso.** En $[0, 3]$ la clave de mayor frecuencia es la 1 ($f_1 = 4$): es la raíz. En $[1, 3]$ quedan las claves 2 y 3, con $3 > 2$: la raíz es la 2. En $[2, 3]$ queda la 3. El árbol es la cadena $(1\ .\ (2\ .\ 3))$ y su costo, con la recurrencia $g$:

$$g(2,3) = 2, \qquad g(1,3) = 5 + g(1,1) + g(2,3) = 5 + 0 + 2 = 7, \qquad g(0,3) = 9 + g(0,0) + g(1,3) = 9 + 0 + 7 = \mathbf{16}.$$

**Comparación.** $16 > 15$. El goloso no da el óptimo. Y mirando los renglones: $g(1,3) = 7 = c(1,3)$, es decir, el goloso acertó todo lo que decidió **debajo** de la raíz; toda la pérdida está en la primera decisión. Con la raíz forzada a cada clave, los mejores costos son $16$ (raíz 1), $\mathbf{15}$ (raíz 2) y $19$ (raíz 3) (`costo_con_raiz`).

### 1.2 Los cinco árboles

Con 3 claves hay sólo 5 árboles, y se pueden mirar todos (cada término es $f_k \cdot (\text{profundidad} + 1)$, en orden de clave):

![Los cinco árboles de (4, 3, 2)](ejercicio-02-fig-regla-i.png)

*Figura 1. Los 5 árboles de búsqueda de las claves 1, 2, 3 con $f = (4, 3, 2)$ y su costo, de menor a mayor. En verde el único óptimo, en rojo el que arma la regla (i).*

El óptimo es único y tiene la clave 2 en la raíz: **ningún** óptimo tiene en la raíz a la clave más buscada. Esto es lo que se va a necesitar en (b). Se puede ver también con una cuenta de niveles: pasar del óptimo $(2\ 1\ 3)$ a la cadena sube la clave 1 un nivel (ahorra $f_1 = 4$) pero baja la 2 un nivel (cuesta $f_2 = 3$) y la 3 un nivel (cuesta $f_3 = 2$): $-4 + 3 + 2 = +1$, que es la diferencia $16 - 15$.

### 1.3 Es el más chico posible

- **$n = 1$**: hay un solo árbol.
- **$n = 2$** (frecuencias distintas, $f_1 > f_2$ sin pérdida de generalidad): la raíz 1 cuesta $f_1 + 2 f_2$ y la raíz 2 cuesta $2 f_1 + f_2$, que es $f_1 - f_2 > 0$ más. Gana poner de raíz la clave más pesada, que es lo que hace la regla (i), y también la (ii) (ver §2.3). Con $f_1 = f_2$ da lo mismo.
- **$n = 3$**: de las $12 \cdot 11 \cdot 10 = 1\,320$ ternas ordenadas de frecuencias distintas en $1..12$, **270** rompen la regla (i). La de menor suma es $(2, 3, 4)$, y su espejo $(4, 3, 2)$ (invertir el orden de las claves invierte los árboles y deja los costos iguales: `test_simetria_de_espejo`). Si se permite un $0$ entre las frecuencias, el mínimo no cambia (`test_i_minimalidad`).

### 1.4 No es un descuido de tamaño: la regla pierde sin cota

Un contraejemplo de tres claves podría ser una rareza. Una **familia** dice cuánto se pierde. Sea $f = (n, n-1, \dots, 1)$: frecuencias todas distintas, decrecientes.

- La clave más buscada de cada intervalo es siempre su clave más a la izquierda, así que la regla arma una **cadena** a la derecha y la clave $k$ queda a profundidad $k - 1$. Su costo es
$$\sum_{k=1}^{n} (n+1-k)\,k \;=\; \frac{n(n+1)(n+2)}{6}.$$
- El árbol equilibrado (la clave del medio de cada intervalo) tiene profundidad a lo sumo $\lfloor \log_2 n \rfloor$, así que el óptimo cuesta a lo sumo $W\,(\lfloor \log_2 n \rfloor + 1)$ con $W = n(n+1)/2$.
- El cociente es entonces **al menos** $\dfrac{n+2}{3\,(\lfloor \log_2 n \rfloor + 1)}$, que **crece sin cota**.

| $n$ | regla (i) | óptimo | cociente medido | cota demostrada |
|---:|---:|---:|---:|---:|
| 4 | 20 | 18 | 1,11 | (menor que 1) |
| 16 | 816 | 431 | 1,89 | 1,20 |
| 64 | 45 760 | 10 165 | 4,50 | 3,14 |
| 128 | 357 760 | 48 102 | 7,44 | 5,42 |

La cadena cuesta exactamente $n(n+1)(n+2)/6$ para $n$ de 1 a 40, y la altura del equilibrado es $\le \lfloor \log_2 n \rfloor$ para $n$ de 1 a 129 (`test_i_familia_decreciente`, `test_i_arbol_equilibrado_tiene_profundidad_log2`). Sobre esa misma familia la regla (ii), en los $n$ de 1 a 128 donde no tiene empates, se queda a menos del $1\ \%$ del óptimo (el peor cociente es $1{,}0095$, en $n = 14$; `test_ii_en_la_familia_decreciente_queda_cerca_del_optimo`) y la Figura 3 (izquierda) la muestra pegada a 1: el defecto de la regla (i) ahí es estructural, y la regla (ii) no lo comparte.

## 2. (a) La regla (ii): balancear el peso

### 2.1 El ejemplo

Tomamos $f = (4, 2, 5)$. Las sumas de prefijos son $0, 4, 6, 11$. Para cada candidata a raíz de $[0, 3]$:

| raíz $k$ | peso izquierdo | peso derecho | máximo |
|---:|---:|---:|---:|
| 1 | 0 | 7 | 7 |
| **2** | 4 | 5 | **5** |
| 3 | 6 | 0 | 6 |

El mínimo es único ($5$), así que la regla elige la clave **2**, que con $f_2 = 2$ es la **menos buscada** de las tres. Quedan los intervalos $[0, 1]$ y $[2, 3]$, de una clave cada uno (sin decisión posible), y el árbol es $(2\ 1\ 3)$:

$$g(0,1) = 4, \qquad g(2,3) = 5, \qquad g(0,3) = w(0,3) + g(0,1) + g(2,3) = 11 + 4 + 5 = \mathbf{20}.$$

**El óptimo, a mano.** $c(0,2) = 6 + \min\{c(0,0) + c(1,2),\ c(0,1) + c(2,2)\} = 6 + \min\{2, 4\} = 8$ y $c(1,3) = 7 + \min\{c(1,1) + c(2,3),\ c(1,2) + c(3,3)\} = 7 + \min\{5, 2\} = 9$, de modo que

$$c(0,3) = 11 + \min\{\,c(0,0) + c(1,3),\; c(0,1) + c(2,3),\; c(0,2) + c(3,3)\,\} = 11 + \min\{9,\ 9,\ 8\} = \mathbf{19},$$

con raíz **3** (la más buscada, $f_3 = 5$) y $K(0,3) = 3$ como única raíz óptima. Los costos con la raíz forzada son $20$ (raíz 1), $20$ (raíz 2) y $19$ (raíz 3).

| $c(i, j)$ | $j = 1$ | $j = 2$ | $j = 3$ |   | $K(i, j)$ | $j = 1$ | $j = 2$ | $j = 3$ |
|---|---:|---:|---:|---|---|---:|---:|---:|
| $i = 0$ | 4 | 8 | **19** |   | $i = 0$ | 1 | 1 | **3** |
| $i = 1$ | | 2 | 9 |   | $i = 1$ | | 2 | 3 |
| $i = 2$ | | | 5 |   | $i = 2$ | | | 3 |

**Comparación.** $20 > 19$: la regla (ii) tampoco es óptima, con frecuencias distintas y sin empates en su única decisión.

![Lo que mira la regla (ii)](ejercicio-02-fig-regla-ii.png)

*Figura 2. A la izquierda, los pesos que mira la regla (ii) para cada raíz posible de $(4, 2, 5)$ y el máximo de cada par (gana el menor, el 5). A la derecha, el árbol que arma y el óptimo.*

### 2.2 Por qué se equivoca

La regla (ii) iguala los pesos de los dos lados, y el 2 queda justo en la mitad: $4$ contra $5$. Pero el costo de poner de raíz a $k$ es $w + c(i, k-1) + c(k, j)$, y los $c$ de los lados no son sus pesos: son lo que cuesta *armarlos*. El lado $\{1, 2\}$, de peso $6$, cuesta $c(0,2) = 8$ porque su clave pesada va arriba; separado en dos lados de pesos $4$ y $5$ cuesta $4 + 5 = 9$. El óptimo no balancea: sube la clave 3 a la raíz (ahorra $f_3 = 5$) a costa de bajar la 2 dos niveles ($2 \cdot 2 = 4$): $-5 + 4 = -1$.

Es la imagen invertida de la regla (i). La (i) mira solo la frecuencia de la raíz y ve $5$ en $(4, 2, 5)$, que es la decisión correcta ahí; la (ii) mira solo el peso de los lados y es correcta en $(4, 3, 2)$ (su máximo es $4$ con raíz 2, que es el óptimo). **Cada regla acierta donde la otra falla**:

| | $f = (4, 3, 2)$ | $f = (4, 2, 5)$ |
|---|---:|---:|
| regla (i) | **16** (óptimo 15) | 19 (óptimo) |
| regla (ii) | 15 (óptimo) | **20** (óptimo 19) |

(`test_las_reglas_se_equivocan_en_instancias_distintas`).

### 2.3 Los cinco árboles y el mínimo

Los 5 árboles de $(4, 2, 5)$ cuestan $19, 20, 20, 21, 23$: el de la regla (ii) está empatado con el segundo mejor, a una unidad del óptimo. Para $n = 1$ y $n = 2$ la regla (ii) es óptima: con dos claves, la raíz $k = 1$ da el máximo $f_2$ y la $k = 2$ da $f_1$, así que gana la raíz del lado más pesado, igual que la regla (i) (`test_i_n2_elige_la_mas_pesada_y_es_optima`, para todas las parejas de frecuencias distintas de 0 a 14). Con $n = 3$, de las 1 320 ternas distintas en $1..12$, **80** rompen la regla (ii) sin empates; la de menor suma es $(4, 2, 5)$ y su espejo $(5, 2, 4)$.

### 2.4 Una instancia que rompe las dos

Para que no quede la duda de que cada ejemplo "ayuda" a una sola regla, $f = (3, 4, 2, 6)$ (todas distintas; ninguna regla tiene empates) las rompe a la vez. Las decisiones, paso a paso:

- **Regla (i):** en $[0, 4]$ el máximo $6$ es la clave 4; en $[0, 3]$ el máximo $4$ es la clave 2; luego las claves 1 y 3 quedan solas. Árbol $(4\ (2\ 1\ 3)\ .)$, costo $6 + 4 \cdot 2 + 3 \cdot 3 + 2 \cdot 3 = 29$.
- **Regla (ii):** los máximos para las raíces $1, 2, 3, 4$ son $12, 8, 7, 9$; gana la 3 (con $f_3 = 2$). Luego, en $[0, 2]$ la clave 2 (la más pesada de las dos), y la 4 queda sola a la derecha. Árbol $(3\ (2\ 1\ .)\ 4)$, costo $2 + 4 \cdot 2 + 3 \cdot 3 + 6 \cdot 2 = 31$.
- **Óptimo:** $(2\ 1\ (4\ 3\ .))$, raíz 2, costo $4 + 3 \cdot 2 + 6 \cdot 2 + 2 \cdot 3 = \mathbf{28}$.

### 2.5 ¿Con qué frecuencia?

Con permutaciones de $1, \dots, n$ como frecuencias (todas las $n!$), se cuenta cuántas instancias no son óptimas. Para la regla (ii) solo se cuentan las que no tienen empates en ninguna decisión (las otras no definen un goloso):

| $n$ | instancias | regla (i) falla | instancias sin empates en (ii) | regla (ii) falla | peor cociente (i) / (ii) |
|---:|---:|---:|---:|---:|---:|
| 4 | 24 | 10 (41,7 %) | 16 | 0 | 1,111 / 1,000 |
| 5 | 120 | 62 (51,7 %) | 104 | 22 (21,2 %) | 1,172 / 1,172 |
| 6 | 720 | 444 (61,7 %) | 528 | 116 (22,0 %) | 1,244 / 1,163 |
| 7 | 5 040 | 3 562 (70,7 %) | 2 928 | 958 (32,7 %) | 1,297 / 1,180 |
| 8 | 40 320 | 32 118 (79,7 %) | 22 592 | 9 022 (39,9 %) | 1,368 / 1,220 |

(`test_tasas_exhaustivas` fija las filas de 3 a 7; la de 8 sale de la misma cuenta, que imprime `ejercicio_02_figuras.py`.) En estas instancias la regla (ii) falla menos que la (i), y las dos fallan más a menudo cuanto más claves hay. Esto describe estas instancias y no más: no es una afirmación sobre todas las frecuencias posibles, y la comparación está inclinada a favor de la (ii) porque se dejan fuera sus empates.

![Familia decreciente y tasas de fallo](ejercicio-02-fig-familia.png)

*Figura 3. Izquierda: sobre $f = (n, \dots, 1)$ el cociente de la regla (i) crece sin cota y siempre queda por encima de la cota demostrada (§1.4); la regla (ii) se queda pegada a 1 (se muestran solo los $n$ sin empates). Derecha: porcentaje de permutaciones de $1, \dots, n$ en que cada regla no es óptima.*

## 3. (b) El argumento de intercambio para la regla (i)

### 3.1 Lo que habría que demostrar

La plantilla del capítulo 9, §5 es: tomar un óptimo, encontrar la primera decisión en que difiere del goloso, y arreglarlo ahí sin subir el costo. Aquí la primera decisión es la raíz. Sea $m$ la clave más buscada (frecuencia máxima, única porque las frecuencias son distintas) y $T$ un árbol óptimo con raíz $r \ne m$, con $m$ a profundidad $p \ge 1$. Habría que construir $T'$ con raíz $m$ y probar dos cosas:

1. **$T'$ es un árbol de búsqueda** (la solución es legal), y
2. **$\mathrm{costo}(T') \le \mathrm{costo}(T)$** (el intercambio no empeora).

Si ambas valieran, existiría un óptimo con raíz $m$; como los subárboles de un óptimo son óptimos (capítulo 12, §2; `test_la_subestructura_optima_si_vale` lo comprueba), la inducción cerraría y la regla (i) sería óptima. El ejercicio pide ver cuál de las dos no se puede escribir. La respuesta es que, según cómo se define $T'$, falla una u otra.

![Los dos intentos de intercambio](ejercicio-02-fig-intercambio.png)

*Figura 4. Sobre el óptimo de $(4, 3, 2)$: cambiar las etiquetas de la raíz 2 y de la clave más buscada, 1, baja el costo a 14 pero el recorrido en orden sale 2, 1, 3; subir la clave 1 con una rotación sí es legal, pero sube el costo a 16.*

### 3.2 Intento 1: intercambiar las claves (lo más literal)

"Intercambiar la raíz con la clave más buscada" tomado al pie de la letra: dejar la forma de $T$ y cambiar entre sí las etiquetas $r$ y $m$. Solo esos dos nodos cambian de profundidad: $r$ pasa de 0 a $p$ y $m$ de $p$ a 0, así que

$$\mathrm{costo}(T') - \mathrm{costo}(T) \;=\; f_r\,p - f_m\,p \;=\; -(f_m - f_r)\,p \;\le\; 0.$$

**Este paso sí se puede escribir**, y es el análogo exacto de la desigualdad final del Lema 3 del capítulo 9: usa $f_m \ge f_r$ en el único lugar donde hace falta y, como todos los demás nodos conservan su profundidad, no necesita que $r$ y $m$ sean vecinos. Pero el paso 1 es falso: el recorrido en orden de $T'$ es el de $T$ con dos de sus entradas intercambiadas, y una secuencia estrictamente creciente con dos entradas intercambiadas **nunca** es creciente. $T'$ no es un árbol de búsqueda.

En $(4, 3, 2)$, sobre el óptimo $(2\ 1\ 3)$: cambiar las claves 2 y 1 da el árbol con 1 en la raíz, 2 a la izquierda y 3 a la derecha. Su "costo" es $4 \cdot 1 + 3 \cdot 2 + 2 \cdot 2 = 14 < 15$, un número que **ningún** árbol de búsqueda alcanza (el óptimo es 15). Y tampoco funciona como estructura de datos: buscar la clave 2 compara con la raíz 1, ve que $2 > 1$ y baja a la derecha, donde no está. `test_intercambio_de_etiquetas_baja_el_costo_pero_no_es_un_arbol_de_busqueda` comprueba tanto la fórmula del costo como que el resultado no es de búsqueda, en todos los árboles de 2 a 6 claves con frecuencias al azar.

**Por qué el capítulo 9 no tenía este problema.** Allí una solución es un *orden* de tareas y cualquier permutación es una solución legal: intercambiar dos tareas siempre produce otra solución. En el árbol de búsqueda la solución es una forma **más** un etiquetado, y el etiquetado está forzado por el orden de las claves. No hay un intercambio libre.

### 3.3 Intento 2: la operación legal que sube $m$, la rotación

Lo que sí es legal es una **rotación**, que conserva el recorrido en orden. Subir un hijo $x$ sobre su padre $y$ (con $x$ hijo izquierdo; subárboles $A$, $B$ de $x$ y $C$ de $y$):

$$y\bigl(x(A, B),\, C\bigr) \;\longrightarrow\; x\bigl(A,\, y(B, C)\bigr).$$

Quien sube es $x$ **y** su subárbol $A$ (un nivel menos cada uno); quien baja es $y$ **y** su subárbol $C$ (un nivel más cada uno); $B$ no cambia de profundidad. Entonces

$$\mathrm{costo}(T') - \mathrm{costo}(T) \;=\; \bigl(f_y + w(C)\bigr) - \bigl(f_x + w(A)\bigr),$$

con $w$ la suma de las frecuencias de un subárbol, y el caso espejo (subir un hijo derecho) tiene la fórmula simétrica. La fórmula se comprueba en las 2 858 rotaciones posibles de los 2 054 árboles de 2 a 8 claves, y el resultado es siempre de búsqueda (`test_rotacion_formula`).

Ahora **este paso es el que no se puede escribir**. Para que la rotación no empeore hace falta $f_x + w(A) \ge f_y + w(C)$: una comparación entre *pesos de subárboles enteros*. La hipótesis disponible es $f_m \ge f_r$, una comparación entre dos *claves*, y no dice nada de $w(C)$, que puede ser tan grande como se quiera. En el ejemplo, subir la clave 1 sobre la 2: $x = 1$, $y = 2$, $A = \varnothing$, $C = \{3\}$:

$$\Delta = (f_2 + w(C)) - (f_1 + w(A)) = (3 + 2) - (4 + 0) = +1,$$

aunque $f_1 = 4 > f_2 = 3$. El árbol resultante es la cadena de costo 16 (`test_rotacion_en_el_contraejemplo_sube_el_costo_en_uno`). Y para llevar a $m$ desde profundidad $p$ hasta la raíz hacen falta $p$ rotaciones, cada una con su propio $\Delta$.

### 3.4 No hay con qué reparar el argumento: la afirmación es falsa

Un paso que "no se puede escribir" puede ser un descuido del que demuestra o una señal de que no hay nada que demostrar. Aquí es lo segundo. La afirmación que el intercambio probaría es

> *existe un árbol óptimo cuya raíz es la clave más buscada*,

y en $(4, 3, 2)$ es falsa: el único óptimo tiene la raíz en la clave 2 (Figura 1) y el mejor árbol con raíz 1 cuesta 16. No es una rareza de tres claves. Contando, sobre las $n!$ permutaciones de $1, \dots, n$, en cuántas **ningún** óptimo tiene la raíz en la clave más buscada:

| $n$ | instancias | la afirmación es falsa en | la regla (i) falla en | fallos solo "más abajo" |
|---:|---:|---:|---:|---:|
| 3 | 6 | 0 | 0 | 0 |
| 4 | 24 | 10 | 10 | 0 |
| 5 | 120 | 62 | 62 | 0 |
| 6 | 720 | 392 | 444 | 52 |
| 7 | 5 040 | 2 772 | 3 562 | 790 |
| 8 | 40 320 | 23 496 | 32 118 | 8 622 |

(`test_la_afirmacion_del_intercambio_es_falsa_en_muchas_instancias` fija las filas de 3 a 7; la de 8 se calculó con la misma función pero no está en las pruebas, por el tiempo que tarda.) Hasta $n = 5$ todo fallo de la regla ocurre en la **primera** decisión, la que el intercambio pretendía arreglar. Desde $n = 6$ aparecen instancias en que la raíz sí es la correcta y el error llega después, en algún subintervalo: la misma afirmación falla ahí en un subproblema.

### 3.5 Qué tenía el Lema 3 que aquí falta

Las tres hipótesis que hacen funcionar el intercambio del capítulo 9, y la entrada que rompe cada una:

| hipótesis del intercambio | en el capítulo 9 | en el árbol de búsqueda | entrada que lo muestra |
|---|---|---|---|
| **H1.** Cualquier pareja se puede intercambiar y el resultado es una solución legal. | Toda permutación de tareas es un orden. | Solo valen los etiquetados que respetan el orden de las claves. | $(4,3,2)$: el cambio de etiquetas da recorrido $2, 1, 3$. |
| **H2.** El intercambio no mueve a nadie más (la pareja ocupa el mismo intervalo: son *vecinas*). | Lema 2: siempre hay una pareja vecina invertida. | Subir $m$ arrastra a su subárbol $A$ hacia arriba y a $C$ hacia abajo. | $(4,3,2)$: al subir la clave 1 baja la 3, que no era parte de la pareja. |
| **H3.** La desigualdad que se usa compara el mismo atributo por el que ordena la regla. | $d_i > d_j$ compara los retrasos que la regla ordena. | La regla ordena por $f_k$ pero lo que cambia el costo es $f_x + w(A)$ contra $f_y + w(C)$. | $f_1 = 4 > f_2 = 3$ y aun así $\Delta = +1$. |

Y un resultado que sí vale, para no dejar solo lo negativo: la **subestructura óptima** (los subárboles de un óptimo son óptimos), que es lo que justifica la recurrencia. De ahí la lección de fondo: la recurrencia del capítulo 12 no es una regla golosa porque *prueba todas las raíces* y paga un $\min$ por intervalo. Reemplazar ese $\min$ por una sola elección es lo que ambas reglas hacen, y lo que ninguna sabe justificar.

## 4. Casos de prueba y cómo correrlos

```
python ejercicio_02.py            # el informe con todas las cuentas de arriba
python ejercicio_02_figuras.py    # regenera las cuatro figuras
python test_ejercicio_02.py       # 27 pruebas, sin dependencias
pytest test_ejercicio_02.py       # las mismas, con pytest
```

| sección | pruebas | qué respaldan |
|---|---|---|
| §0 | `test_dp_contra_enumeracion`, `test_catalan`, `test_el_costo_de_un_goloso_por_la_recurrencia_es_el_de_la_definicion`, `test_empates_se_detectan` | la DP contra el mínimo de todos los árboles; $g$ contra la definición, y que el goloso nunca baja del óptimo (500 instancias, con empates y ceros); la detección de empates |
| §1 | `test_i_tablas_a_mano`, `test_i_contraejemplo`, `test_i_los_cinco_arboles`, `test_i_ningun_optimo_tiene_la_clave_mas_buscada_en_la_raiz`, `test_i_minimalidad`, `test_i_n2_elige_la_mas_pesada_y_es_optima` | $c$ y $K$ a mano, 16 contra 15, los 5 costos, la única raíz óptima, y que $n \le 2$ no falla |
| §1.4 | `test_i_familia_decreciente`, `test_i_arbol_equilibrado_tiene_profundidad_log2`, `test_ii_en_la_familia_decreciente_queda_cerca_del_optimo` | la fórmula de la cadena, la cota del óptimo, el cociente creciente, y que la regla (ii) queda a menos del 1 % |
| §2 | `test_ii_contraejemplo`, `test_ii_tablas_a_mano`, `test_ii_los_cinco_arboles`, `test_ii_minimalidad`, `test_las_reglas_se_equivocan_en_instancias_distintas`, `test_ambas_fallan_a_la_vez`, `test_simetria_de_espejo`, `test_tasas_exhaustivas` | los 7, 5, 6; 20 contra 19; la instancia que rompe las dos; el espejo; las $n!$ permutaciones |
| §3 | `test_rotacion_formula`, `test_rotacion_en_el_contraejemplo_sube_el_costo_en_uno`, `test_intercambio_de_etiquetas_baja_el_costo_pero_no_es_un_arbol_de_busqueda`, `test_etiquetas_en_el_ejemplo`, `test_la_afirmacion_del_intercambio_es_falsa_en_muchas_instancias`, `test_la_subestructura_optima_si_vale` | las dos fórmulas de $\Delta$, el recorrido desordenado, la tabla de §3.4 y la subestructura óptima |

**¿Las pruebas de verdad detectan errores?** Se plantaron nueve errores, uno por vez, en una copia del código, y se contó cuántas de las 27 pruebas fallan:

| error plantado | pruebas que fallan |
|---|---|
| la DP se queda con el peor corte (`>=` en vez de `<=`) | 16 |
| la recurrencia suma 1 de más | 16 |
| `costo()` cuenta la raíz a nivel 0 | 9 |
| $g(i,j)$ olvida el peso $w(i,j)$ | 11 |
| la regla (i) elige la *menos* buscada | 8 |
| la regla (ii) mira el subárbol más liviano | 8 |
| el aviso de empates de la regla (ii) deja de funcionar | 5 |
| la fórmula de rotación con el signo cambiado | 2 |
| el intercambio de etiquetas no cambia nada | 2 |

<details>
<summary>Salida de <code>python ejercicio_02.py</code></summary>

```
== Regla (i): f = (4, 3, 2) ==
c(i, j) con i = fila, j = columna:
  i=0:   4  10  15
  i=1:   .   3   7
  i=2:   .   .   2
K(i, j), la mayor raíz óptima:
  i=0:   1   1   2
  i=1:   .   2   2
  i=2:   .   .   3
árbol del goloso (1 . (2 . 3))  costo g(0,3) = 16  sin empates: True
óptimo c(0,3) = 15; raíces óptimas de [0,3]: [2]
los árboles posibles: [(15, '(2 1 3)'), (16, '(1 . (2 . 3))'), (17, '(1 . (3 2 .))'), (19, '(3 (1 . 2) .)'), (20, '(3 (2 1 .) .)')]

== Regla (ii): f = (4, 2, 5) ==
c(i, j) con i = fila, j = columna:
  i=0:   4   8  19
  i=1:   .   2   9
  i=2:   .   .   5
K(i, j), la mayor raíz óptima:
  i=0:   1   1   3
  i=1:   .   2   3
  i=2:   .   .   3
árbol del goloso (2 1 3)  costo g(0,3) = 20  sin empates: True
óptimo c(0,3) = 19; raíces óptimas de [0,3]: [3]
los árboles posibles: [(19, '(3 (1 . 2) .)'), (20, '(1 . (3 2 .))'), (20, '(2 1 3)'), (21, '(3 (2 1 .) .)'), (23, '(1 . (2 . 3))')]

== Regla (ii) en (4, 2, 5): el valor que mira cada candidata ==
  raíz 1: izquierda 0, derecha 7, máximo 7
  raíz 2: izquierda 4, derecha 5, máximo 5
  raíz 3: izquierda 6, derecha 0, máximo 6

== Un ejemplo que rompe las dos reglas a la vez: f = (3, 4, 2, 6) ==
regla (i): (4 (2 1 3) .) costo 29 sin empates True
regla (ii): (3 (2 1 .) 4) costo 31 sin empates True
óptimo: 28

== Los más pequeños (distintas entre sí, sin empates) ==
regla (i), n = 1: 0 contraejemplos con frecuencias en 1..12; primeros []
regla (i), n = 2: 0 contraejemplos con frecuencias en 1..12; primeros []
regla (i), n = 3: 270 contraejemplos con frecuencias en 1..12; primeros [(2, 3, 4), (4, 3, 2), (2, 4, 5), (5, 4, 2)]
regla (ii), n = 1: 0 contraejemplos con frecuencias en 1..12; primeros []
regla (ii), n = 2: 0 contraejemplos con frecuencias en 1..12; primeros []
regla (ii), n = 3: 80 contraejemplos con frecuencias en 1..12; primeros [(4, 2, 5), (5, 2, 4), (5, 2, 6), (6, 2, 5)]

== (b) La familia decreciente: regla (i) contra el óptimo ==
   n  regla (i)   óptimo  cociente cota inf.
   3         10       10      1.00      0.83
   4         20       18      1.11      0.67
   8        120       88      1.36      0.83
  16        816      431      1.89      1.20
  32       5984     2108      2.84      1.89
  64      45760    10165      4.50      3.14
 128     357760    48102      7.44      5.42
```

</details>

<details>
<summary>Salida de <code>python test_ejercicio_02.py</code></summary>

```
ok    test_ambas_fallan_a_la_vez
ok    test_catalan
ok    test_dp_contra_enumeracion
ok    test_el_costo_de_un_goloso_por_la_recurrencia_es_el_de_la_definicion
ok    test_empates_se_detectan
ok    test_etiquetas_en_el_ejemplo
ok    test_i_arbol_equilibrado_tiene_profundidad_log2
ok    test_i_contraejemplo
ok    test_i_familia_decreciente
ok    test_i_los_cinco_arboles
ok    test_i_minimalidad
ok    test_i_n2_elige_la_mas_pesada_y_es_optima
ok    test_i_ningun_optimo_tiene_la_clave_mas_buscada_en_la_raiz
ok    test_i_tablas_a_mano
ok    test_ii_contraejemplo
ok    test_ii_en_la_familia_decreciente_queda_cerca_del_optimo
ok    test_ii_los_cinco_arboles
ok    test_ii_minimalidad
ok    test_ii_tablas_a_mano
ok    test_intercambio_de_etiquetas_baja_el_costo_pero_no_es_un_arbol_de_busqueda
ok    test_la_afirmacion_del_intercambio_es_falsa_en_muchas_instancias
ok    test_la_subestructura_optima_si_vale
ok    test_las_reglas_se_equivocan_en_instancias_distintas
ok    test_rotacion_en_el_contraejemplo_sube_el_costo_en_uno
ok    test_rotacion_formula
ok    test_simetria_de_espejo
ok    test_tasas_exhaustivas

27 de 27 pruebas pasan
```

</details>

## 5. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-02.md` | este documento |
| `ejercicio_02.py` | la DP del capítulo 12, el oráculo, las dos reglas, el goloso con $g$, rotaciones e intercambio de etiquetas, el informe |
| `test_ejercicio_02.py` | los 27 casos de prueba |
| `ejercicio_02_figuras.py` | genera las figuras |
| `ejercicio-02-fig-regla-i.png` | Figura 1 |
| `ejercicio-02-fig-regla-ii.png` | Figura 2 |
| `ejercicio-02-fig-familia.png` | Figura 3 |
| `ejercicio-02-fig-intercambio.png` | Figura 4 |
