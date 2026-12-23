# Ejercicio 9 · Quickselect, mediana de medianas y un híbrido que no se fía del azar

**[implementar y medir]** · capítulos 6 (§8 a §10) y 8 (§6 a §9) · Resumen de la Parte II

> (a) Corre quickselect 10 000 veces sobre una misma entrada de $n = 10^5$ elementos distintos buscando la mediana, y dibuja la distribución del número de comparaciones dividido entre $n$. Compara la fracción de corridas que pasan de $t$ veces la media con lo que permite Markov (capítulo 8, §7), para varios $t$.
> (b) Diseña un híbrido: quickselect que, si ya gastó $4n$ comparaciones, sigue con la mediana de las medianas del capítulo 6 sobre el pedazo que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también.
> (c) Mide el híbrido y los dos algoritmos originales con entradas al azar, ordenadas y con todas las claves iguales. ¿Qué hipótesis del capítulo 8 hace falta revisar en el último caso?

Todo lo que se afirma abajo está ejecutado. El código de los algoritmos está en [`ejercicio_09.py`](ejercicio_09.py), los experimentos en [`ejercicio_09_experimentos.py`](ejercicio_09_experimentos.py) (su salida completa, en [`ejercicio-09-salida.txt`](ejercicio-09-salida.txt)), las figuras las dibuja [`ejercicio_09_figuras.py`](ejercicio_09_figuras.py) y los 20 casos de prueba están en [`test_ejercicio_09.py`](test_ejercicio_09.py). Cada cifra del texto sale de una ejecución, y la §6 explica cómo reproducirla.

## Respuestas

| parte | respuesta |
|---|---|
| (a) | Con 10 000 corridas la media es $3{,}393\,n$ (la exacta, $3{,}385\,n$), la desviación $0{,}97\,n$ y el rango va de $1{,}54\,n$ a $8{,}38\,n$. Pasan de $t$ veces la media el $32{,}7\ \%$ ($t = 1{,}1$), $23{,}0\ \%$ ($1{,}2$), $5{,}5\ \%$ ($1{,}5$), $0{,}29\ \%$ ($2$) y ninguna ($3$); Markov permite $90{,}9\ \%$, $83{,}3\ \%$, $66{,}7\ \%$, $50\ \%$ y $33{,}3\ \%$. |
| (b) | El híbrido hace **a lo sumo $5n + U(n) \le 85n$ comparaciones con cualquier pivote, cualquier entrada y cualquier $k$**, y su esperanza es a lo sumo $8n + 80n \cdot \Pr[\text{cambia}] \le 88n$. Medido: contra un adversario que elige todos los pivotes, quickselect llega a $11\,250\,n$ con $n = 30\,000$ y el híbrido se queda en $\approx 15\,n$. |
| (c) | Con la mediana de $10^5$ elementos: quickselect $3{,}41\,n$, mediana de medianas $9{,}91\,n$, híbrido $3{,}76\,n$ (al azar); $3{,}41\,n$, $7{,}47\,n$, $3{,}61\,n$ (ordenada); $1{,}00\,n$, $3{,}50\,n$, $1{,}00\,n$ (todas iguales). La hipótesis que hay que revisar es **"elementos distintos"** (Lema y Teorema del §9). Se puede levantar, pero solo con el reparto en **tres** partes: con dos, todas iguales cuesta $749{,}8\,n$ ($n = 2000$) y el híbrido es el que lo rescata. |

---

## 0. Qué se cuenta y qué código se corrió

**Convención de costo.** Cada algoritmo cuenta como en su capítulo, que no los unifica:

- *Quickselect* (capítulo 8, §8): $\text{len}(A) - 1$ comparaciones por vuelta, el pivote contra los demás.
- *Mediana de medianas* (capítulo 6, §9): inserción en los grupos de 5, y el reparto cuesta 1 comparación por elemento más 1 por cada elemento que no es menor que el pivote (`a < x`, y si no, `a == x`).
- *Híbrido*: suma de las dos fases, cada una con su propia convención. Las constantes de (b) se dan por separado por esa razón.

**Entrada.** $n$ valores distintos tomados al azar de $\{0, \dots, 10n - 1\}$ (semilla 9), y $k = \lfloor (n-1)/2 \rfloor$, la mediana del capítulo 6, §8.

**Dos implementaciones que no pueden discrepar.** El código del libro, sobre listas de Python, tarda $0{,}013$ s por corrida de quickselect con $n = 10^5$ y $0{,}13$ s la mediana de medianas (medido): alcanza para el apartado (a), pero no para los barridos de (b) y (c) (contra el adversario cuadrático con $n = 30\,000$, quickselect hace $3{,}4 \cdot 10^{8}$ comparaciones por corrida). Por eso hay dos versiones:

- `quickselect_libro`, `seleccionar_libro`, `hibrido_libro`: los algoritmos tal cual, sobre listas. Única diferencia: `random.choice(A)` se vuelve `A[elegir(A)]`, para poder inyectar un adversario.
- `quickselect`, `seleccionar_mm`, `hibrido`: las mismas cuentas con arreglos de `numpy`. Las comparaciones de la inserción en los grupos de 5 se calculan a la vez para todos los grupos: para el elemento $i$ de un grupo, (cuántos anteriores son mayores) $+\,1$ si la inserción termina por una comparación y no llegando al inicio.

Las pruebas obligan a que coincidan **en el valor y en el número exacto de comparaciones**, con las mismas elecciones de pivote y con muchos repetidos: 1 500 instancias para cada uno de los dos originales, y 800 para el híbrido con presupuestos $0, 1, 2, 4$ y $1000$ y cuatro reglas de pivote (`test_quickselect_igual_al_libro`, `test_mediana_de_medianas_igual_al_libro`, `test_hibrido_igual_al_libro`). Lo que se mide con $n = 10^5$ es, por lo tanto, lo que mediría el código del libro.

**Y un control de punta a punta.** Como el apartado (a) sí cabe en el código literal, [`ejercicio_09_control.py`](ejercicio_09_control.py) lo repite con `quickselect_libro`, las mismas 10 000 monedas y listas de Python (125 s), y compara con lo que midió la versión de `numpy`: **las 10 000 corridas tienen exactamente el mismo número de comparaciones**, y la media ($3{,}3930\,n$), el máximo ($8{,}378\,n$) y la fracción sobre $4n$ ($0{,}2489$) coinciden. Su salida está en [`ejercicio-09-control.txt`](ejercicio-09-control.txt).

**El pivote lo elige una función** `elegir(A) → índice`. Con `al_azar` es el del capítulo 8; con los adversarios (`adversario_minimo`, `adversario_maximo`, `adversario_alterno`, `adversario_primero`) es el peor caso que un enemigo que viera todas las monedas podría forzar.

---

## 1. (a) La distribución de quickselect

Se corrió `quickselect(A, k, al_azar)` 10 000 veces sobre **la misma** entrada, con monedas distintas, y se guardó el número de comparaciones dividido entre $n$.

![Distribución de comparaciones](ejercicio-09-fig-distribucion.png)

*Figura 1. Comparaciones de una corrida, dividido entre $n$, para la mediana de $n = 10^5$ elementos distintos. Azul: media exacta. Rojo: $4n$, el presupuesto del híbrido de (b). Naranja: $8n$, la cota del libro.*

| | |
|---|---|
| media medida | $3{,}3930\,n$ (error estándar $0{,}0097\,n$) |
| media exacta | $3{,}3854\,n$; la diferencia es $z = +0{,}78$ errores estándar |
| desviación estándar | $0{,}9686\,n$ |
| mínimo / máximo | $1{,}538\,n$ / $8{,}378\,n$ |
| cuantiles al 50, 90, 99 y 99,9 % | $3{,}265$ / $4{,}711$ / $6{,}052$ / $7{,}273$ |

**Lo que dice la figura.**

1. La distribución es asimétrica a la derecha: la cola larga son las corridas con malas monedas.
2. La media medida está a menos de un error estándar de la exacta. Eso valida de punta a punta la implementación: un pivote mal elegido movería la media.
3. **El $24{,}9\ \%$ de las corridas pasa de $4n$** (intervalo de confianza al 95 %: $[24{,}05\ \%;\ 25{,}75\ \%]$), con la mediana. Esto condiciona el híbrido de (b): para la mediana, el presupuesto de $4n$ está solo $18\ \%$ por encima de la media.
4. **Tres corridas de 10 000 pasan de $8n$.** No contradice al capítulo: la cota $8n$ es sobre la *esperanza* (§9), que vale $3{,}39\,n$; una corrida suelta puede pasarse tanto como quiera, y el capítulo 8, §7 es justo sobre cuánto.

**Con claves distintas, la entrada es irrelevante.** Después de cada vuelta, el subarreglo que queda tiene exactamente los elementos con rango en un intervalo contiguo $[\ell, h]$, y el pivote es uniforme entre ellos. La evolución de $(\ell, h, k)$ no depende de los valores, solo de las monedas. La distribución de las comparaciones depende de $(n, k)$ y de nada más, así que "la misma entrada" puede ser cualquiera con claves distintas, ordenada incluida (§3).

### El valor exacto

El capítulo demuestra $\mathbb E \le 8n$ (y el ejercicio 3, $4n$). El valor exacto, con $m = k + 1$ y $H_j$ el $j$-ésimo número armónico, es

$$\mathbb E[C] = 2\Big[(n+1)H_n - (n+3-m)H_{n+1-m} - (m+2)H_m + n + 3\Big] \qquad\text{(claves distintas)},$$

que para la mediana tiende a $2(1 + \ln 2)\,n \approx 3{,}3863\,n$ (con $n = 10^7$ la fórmula da $3{,}38628\,n$). Esta fórmula **no está en el capítulo** y la demostración de (b) no la usa; se incluye como referencia de la medición, y se verificó de tres maneras: contra la recurrencia exacta con fracciones para $n \le 60$ y todo $k$ (`test_esperado_cerrado_contra_recurrencia_exacta`); contra la enumeración de *todos* los pivotes posibles sobre las $n!$ permutaciones, $n \le 6$ (`test_recurrencia_contra_enumeracion_en_permutaciones`); y contra 4 000 corridas con $n = 2000$ (`test_media_medida_cerca_de_la_exacta`). Para otros $k$ da $1{,}9998\,n$ ($k = 0$ y $k = n-1$), $2{,}6494\,n$ ($k = 10^4$) y $3{,}1238\,n$ ($k = 25\,000$).

### Contra Markov

Para $t > 0$, Markov dice $\Pr[C \ge t\,\mathbb E[C]] \le 1/t$. Se cuenta la fracción de las 10 000 corridas con $C \ge t \cdot (\text{media medida})$:

| $t$ | corridas con $C \ge t\cdot$media | fracción | IC 95 % (Wilson) | Markov $1/t$ | medido / Markov |
|---:|---:|---:|:---:|---:|---:|
| 1,1 | 3 265 | 0,3265 | [0,3174; 0,3358] | 0,9091 | 0,359 |
| 1,2 | 2 301 | 0,2301 | [0,2220; 0,2385] | 0,8333 | 0,276 |
| 1,5 | 550 | 0,0550 | [0,0507; 0,0596] | 0,6667 | 0,083 |
| 2 | 29 | 0,0029 | [0,0020; 0,0042] | 0,5000 | 0,006 |
| 3 | 0 | 0,0000 | [0,0000; 0,0004] | 0,3333 | 0,000 |

![Cola contra Markov](ejercicio-09-fig-markov.png)

*Figura 2. La fracción de corridas con $C \ge t\cdot$media (azul, con el eje en escala logarítmica) contra $1/t$ (naranja). Las cuatro marcas redondas son las filas de la tabla con $t \le 2$; la flecha es $t = 3$, donde no hubo ninguna corrida.*

**Lectura.**

- Markov **se cumple siempre**, como debe: para la distribución empírica de cualquier muestra no negativa vale sin ninguna holgura de probabilidad (`test_markov_vale_exacto_en_la_distribucion_medida`, 200 muestras). Usar la media medida ($3{,}393$) en vez de la exacta ($3{,}385$) mueve los umbrales un $0{,}2\ \%$.
- Pero es **floja**: permite $2{,}8$ veces lo que ocurre con $t = 1{,}1$, $12$ veces con $t = 1{,}5$ y $172$ veces con $t = 2$. Con $t = 3$ no ocurre nada en 10 000 corridas: la cota al 95 % de confianza es $0{,}0004$ y Markov permite $0{,}333$. Un cero así no es una probabilidad cero, sino "menor que $3/10\,000$" (la regla de tres), y la tabla lo reporta con el intervalo de Wilson, que sirve también con cero éxitos.
- Markov usa **solo la media**. Es exacta para una distribución con dos valores (0 y $t\cdot$media) y no sabe nada de que el costo de quickselect está concentrado entre $1{,}5n$ y $6n$. Para el presupuesto del híbrido, $4n = 1{,}179 \cdot$media, Markov permite $0{,}848$ y la verdad es $0{,}249$. Por eso (b) no puede apoyarse en Markov para decir que el híbrido casi nunca cambia: **cambia una de cada cuatro veces con la mediana**, y el diseño tiene que ser correcto igual.

---

## 2. (b) El híbrido

### 2.1 Diseño

**Cómo se le ocurre a uno.** Los dos algoritmos fallan en cosas opuestas. Quickselect cuesta $3{,}4n$ de media pero tiene mala cola: el capítulo 8 solo acota la esperanza, y con monedas adversas cuesta $\Theta(n^2)$. La mediana de medianas tiene un peor caso lineal, pero con una constante de $\approx 10n$, tres veces mayor. La salida es la que usa el introsort (Musser, 1997) con otra alarma: hacer lo rápido mientras todo va normal y, si una corrida ya cuesta más de lo que cuesta normalmente, declararla mala y pasar a lo seguro **sobre lo que quede**.

```python
def hibrido_libro(A, k, elegir, factor=4, g=5):
    n = len(A)                                       # el tamaño ORIGINAL fija el presupuesto
    qs, mm = [0], [0]
    while True:
        if qs[0] >= factor * n:                      # presupuesto agotado: cambio de algoritmo
            return seleccionar_libro(A, k, mm, g), qs[0], mm[0]
        x = A[elegir(A)]                             # una vuelta de quickselect, tal cual el capítulo 8
        qs[0] += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x, qs[0], mm[0]
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]
```

Tres decisiones que importan para la demostración:

1. **El presupuesto es $4n$ con $n$ el tamaño original**, no el del pedazo actual (si fuera el actual, el límite se encogería con el pedazo y el algoritmo cambiaría casi siempre; el error se probó plantándolo: M3 de la §6).
2. **El control se hace al empezar cada vuelta.** Una vuelta nunca se interrumpe, y es lo que fija la constante $5n$ de más abajo.
3. **Se sigue con el pedazo y el $k$ actuales**, no se reinicia. El invariante de quickselect ("la respuesta es el $k$-ésimo menor del arreglo actual") es el mismo que usa `seleccionar` del capítulo 6, así que la segunda fase se alimenta directamente.

**Corrección y terminación.** El invariante se mantiene en cada vuelta de quickselect (la respuesta es el $k$-ésimo del arreglo actual) y la mediana de medianas lo satisface por el capítulo 6, con repetidos incluidos por su cubeta de iguales. Cada vuelta quita al menos el pivote, así que la primera fase tiene a lo sumo $n$ vueltas, y la segunda termina por el capítulo 6. Las pruebas lo comprueban contra `sorted(A)[k]` con muchos repetidos (`test_respuestas_contra_sorted`, 2 000 instancias × 7 variantes).

### 2.2 Teorema 1 (peor caso)

> **Teorema 1.** Para toda lista de $n$ elementos, **con o sin repetidos**, todo $k$ y **toda** sucesión de elecciones de pivote, el híbrido con presupuesto $4n$ hace menos de $5n$ comparaciones en la fase de quickselect y a lo sumo $U(n) \le 80n$ en la de la mediana de medianas. En total, a lo sumo $5n + 80n = 85n$.

*Demostración.*

**Paso 1: quickselect gasta menos de $5n$.** El control es al empezar cada vuelta, así que al empezar la última el contador es menor que $4n$. Esa vuelta se hace sobre un arreglo de a lo sumo $n$ elementos y cuesta a lo sumo $n - 1$. Al terminarla, el contador es menor que $4n + (n-1) = 5n - 1$.

**Paso 2: la mediana de medianas gasta a lo sumo $U(m)$ sobre un arreglo de $m \le n$ elementos.** Se acota el costo exacto, en comparaciones, del código del capítulo 6, §9. Hay tres piezas lineales y dos llamadas recursivas:

- *Ordenar los grupos*: un grupo de 5 cuesta a lo sumo $1 + 2 + 3 + 4 = 10$ comparaciones (el peor orden), o sea $2$ por elemento; el último grupo, de $s \le 4$ elementos, cuesta a lo sumo $s(s-1)/2 \le 2s$. En total, **a lo sumo $2m$**.
- *El reparto*: cada elemento cuesta 1 comparación, y 2 si no es menor que el pivote. **A lo sumo $2m$.**
- *La llamada para el pivote*: la mediana de las medianas, sobre $\lceil m/5 \rceil$ elementos.
- *La llamada en una cubeta*: por el capítulo 6, §9, al menos $3\big(\lceil \lceil m/5 \rceil / 2 \rceil - 2\big)$ elementos son mayores o iguales que el pivote, y otros tantos menores o iguales, así que la cubeta en la que se sigue tiene a lo sumo $\text{lado}(m) = \min\big(m - 1,\; m - 3(\lceil \lceil m/5 \rceil / 2 \rceil - 2)\big)$ elementos. (El $m - 1$ es porque el pivote está en la cubeta de iguales; y evita que la fórmula del libro, negativa para $m$ chico, dé más que $m$.)

Con $a = 4$ comparaciones por elemento de trabajo lineal, la cota satisface

$$U(m) = \tfrac{m(m-1)}{2}\ (m \le 5), \qquad U(m) = \max\Big(U(m-1),\; 4m + U(\lceil m/5 \rceil) + U(\text{lado}(m))\Big)\ (m \ge 6).$$

El máximo con $U(m-1)$ hace que $U$ crezca, que es lo que permite acotar el costo de la cubeta real, de tamaño a lo sumo $\text{lado}(m)$, por $U(\text{lado}(m))$. Por inducción en $m$ el costo real es a lo sumo $U(m)$: ambas llamadas son sobre arreglos menores que $m$ (para $m \ge 6$, $\lceil m/5 \rceil < m$ y $\text{lado}(m) < m$).

*Lema.* $U(m) \le 80\,m$ para todo $m \ge 1$.
Por inducción. Para $m < 140$ se comprobó una por una (el máximo de $U(m)/m$ en ese rango es $44{,}63$). Para $m \ge 140$ se supone $U(s) \le 80\,s$ para $s < m$. Como $\lceil m/5 \rceil \le m/5 + 1$ y $\text{lado}(m) \le 7m/10 + 6$,

$$4m + 80\Big(\tfrac{m}{5} + 1\Big) + 80\Big(\tfrac{7m}{10} + 6\Big) = 76m + 560 \;\le\; 80m \iff m \ge 140,$$

y $U(m-1) \le 80(m-1) \le 80m$. $\square$

(Esta es la sustitución del capítulo 6, §10, con $a = 4$ y $c = 80 = 20a$, y es de donde sale el $140$ del capítulo. Que $\tfrac15 + \tfrac7{10} < 1$ es lo que la hace cerrar: con grupos de 3, que es el error plantado del §11, no cierra.)

**Paso 3.** Cuando el híbrido cambia, el pedazo tiene $m \le n$ elementos y la segunda fase cuesta a lo sumo $U(m) \le U(n) \le 80n$. En total, menos de $5n + 80n$. $\blacksquare$

Observación importante: **el teorema no usa ninguna hipótesis sobre el azar, ni sobre las claves.** Vale con el pivote que elija un adversario y con todas las claves iguales. Eso es lo que lo distingue de lo que se prueba sobre quickselect, y es lo que se aprovecha en la §5.

**Qué se verificó con código.** `test_la_cubeta_real_cabe_en_la_cota_lado` (1 500 arreglos con repetidos: la cubeta real nunca supera $\text{lado}(m)$), `test_el_costo_real_de_la_mediana_de_medianas_cabe_en_U` (3 000 entradas al azar, ordenadas, decrecientes, todas iguales y con tres valores), `test_U_es_a_lo_sumo_80m_y_la_sustitucion_cierra` (el Lema para $m \le 300\,000$ y el paso de sustitución para $140 \le m < 300\,000$) y `test_peor_caso_del_hibrido` (los cuatro adversarios, seis tipos de entrada y cuatro $k$, con $n$ de 1 a 5 000: respuesta correcta, quickselect $< 5n$, y el total $\le 5n + U(n)$). Numéricamente, $U(m)/m$ nunca pasa de $44{,}63$ (alcanzado en $m = 136$) hasta $m = 10^6$: la constante demostrada, $85$, es casi el doble de la real.

### 2.3 Teorema 2 (costo esperado)

> **Teorema 2.** Con el pivote al azar del capítulo 8, para toda lista de $n$ elementos, con o sin repetidos, y todo $k$,
> $$\mathbb E[\text{costo del híbrido}] \;\le\; 8n + 80n \cdot \Pr[\text{cambia}] \;\le\; 88n.$$

*Demostración.* Se acopla el híbrido con quickselect puro usando las mismas monedas. Hasta el cambio, las dos hacen las mismas elecciones, así que el costo de la primera fase es a lo sumo el costo $C$ de quickselect completo, y si hay cambio, $C$ es al menos lo gastado hasta ahí, que es al menos $4n$. Por lo tanto:

- $\mathbb E[\text{primera fase}] \le \mathbb E[C] \le 8n$ (capítulo 8, §9 para claves distintas; para repetidos, el Teorema 3 de la §4).
- La segunda fase cuesta $0$ si no hay cambio y a lo sumo $80n$ si lo hay: su esperanza es a lo sumo $80n \cdot \Pr[\text{cambia}]$.
- $\Pr[\text{cambia}] \le \Pr[C \ge 4n]$. $\blacksquare$

La cota es floja, como lo era la del libro: lo medido es $3{,}76\,n$. Y la razón por la que no se puede decir "el seguro casi no cuesta" con las herramientas del capítulo es la del final de la §1: Markov, con $\mathbb E \le 8n$, no dice nada de $\Pr[C \ge 4n]$ (daría $2$).

### 2.4 Lo que cuesta el seguro, medido

Con las **mismas monedas** en cada corrida (el híbrido hace las mismas elecciones que quickselect hasta cambiar), la diferencia entre los dos es exactamente el efecto del cambio, sin ruido de muestreo. Entrada al azar, $n = 10^5$, 1 000 corridas por $k$:

| $k$ | quickselect | híbrido | extra (pareado) | cambia |
|---:|---:|---:|---:|---:|
| 0 | 1,992 | 2,007 | +0,015 | 1,0 % |
| 10 000 | 2,655 | 2,752 | +0,097 | 8,6 % |
| 25 000 | 3,151 | 3,382 | +0,230 | 17,2 % |
| 49 999 (mediana) | 3,397 | 3,706 | +0,308 | 25,6 % |
| 99 999 | 2,001 | 2,013 | +0,013 | 1,3 % |

El seguro es casi gratis en los extremos y cuesta $\approx 9\ \%$ en la mediana, porque ahí el presupuesto de $4n$ queda cerca de la media. Esa es la razón de que el presupuesto sea un parámetro (`factor`): con $0$ el híbrido *es* la mediana de medianas, y con uno enorme es quickselect, y las pruebas comprueban los dos extremos (`test_presupuesto_cero_es_la_mediana_de_medianas`, `test_presupuesto_enorme_es_quickselect`).

### 2.5 El peor caso, medido

El adversario ve el arreglo y elige siempre el mínimo (cada vuelta de quickselect quita un solo elemento, y con la mediana hay que quitar $k + 1$). El costo de quickselect es exacto: $(k+1)(n-1) - k(k+1)/2 \approx 3n^2/8$ (`test_quickselect_puro_es_cuadratico_con_adversario`).

| $n$ | quickselect | por elemento | fórmula |
|---:|---:|---:|---:|
| 1 000 | 374 750 | 374,8 | 374 750 |
| 3 000 | 3 374 250 | 1 124,8 | 3 374 250 |
| 10 000 | 37 497 500 | 3 749,8 | 37 497 500 |
| 30 000 | 337 492 500 | 11 249,8 | 337 492 500 |

Contra los cuatro adversarios (mínimo, máximo, alterno, primer elemento) y tres tipos de entrada (al azar, ordenada, todas iguales), el híbrido, en el peor de los 12 casos de cada $n$:

| $n$ | quickselect | + mediana de medianas | total | cota demostrada $5 + U(n)/n$ |
|---:|---:|---:|---:|---:|
| 1 000 | 4,99 | 9,25 | 14,23 | 48,22 |
| 10 000 | 5,00 | 9,67 | 14,67 | 47,21 |
| 100 000 | 5,00 | 9,93 | 14,93 | 46,46 |
| 1 000 000 | 5,00 | 10,06 | 15,06 | 46,01 |

![Peor caso](ejercicio-09-fig-peor-caso.png)

*Figura 3. Comparaciones por elemento contra $n$, en escala logarítmica en los dos ejes. Rojo: quickselect contra el adversario, que crece como $3n/8$ (la línea punteada es la fórmula). Verde: el híbrido contra el peor de 12 adversarios por entradas. Naranja: la cota demostrada $5 + U(n)/n$. La línea gris es la constante $85$ del Teorema 1.*

Lo que muestran las dos tablas es lo que dice el Teorema 1: la primera fase gasta casi $5n$ (menos de $5n$, como demuestra el Paso 1) y la segunda $\approx 10n$ sobre lo que queda, y el cociente es constante en $n$ mientras el de quickselect crece con $n$. Lo medido ($15{,}1$) queda a un tercio de la cota demostrada ($46$), y esa a su vez a la mitad de la constante $85$.

---

## 3. (c) Los tres tipos de entrada

Mediana de $n = 10^5$ elementos. Quickselect y el híbrido, 1 000 corridas con las mismas monedas; la mediana de medianas es determinista (con entrada al azar, promedio de 20 permutaciones distintas, cuyo rango es $9{,}721$ a $9{,}980$). Comparaciones por elemento:

| entrada | quickselect | mediana de medianas | híbrido | extra pareado | cambia | ms por corrida (QS / MM / híb) |
|---|---|---:|---|---:|---:|---|
| al azar | 3,411 [1,56; 7,73] | 9,907 | 3,756 [1,56; 12,35] | +0,345 | 24,6 % | 2,0 / 35,4 / 4,6 |
| ordenada | 3,407 [1,56; 7,81] | 7,473 | 3,605 [1,56; 9,17] | +0,198 | 24,8 % | 0,6 / 34,2 / 2,8 |
| todas iguales | 1,000 [1,00; 1,00] | 3,500 | 1,000 [1,00; 1,00] | +0,000 | 0,0 % | 0,1 / 2,8 / 0,1 |

*(Entre corchetes, mínimo y máximo de las 1 000 corridas. Los tiempos son de la versión con `numpy`: sirven para comparar entre sí los tres algoritmos, no son tiempos del código del libro; la medida del libro son las comparaciones.)*

![Los tres algoritmos con tres entradas](ejercicio-09-fig-entradas.png)

*Figura 4. Comparaciones por elemento (media; las barras son mínimo y máximo) para cada algoritmo y cada tipo de entrada, en escala logarítmica.*

**Fila por fila.**

- **Al azar.** Quickselect $3{,}41\,n$, de acuerdo con la media exacta $3{,}385\,n$ (una muestra de 1 000 tiene error estándar $0{,}03\,n$). La mediana de medianas gasta $2{,}9$ veces más. El híbrido cuesta $+0{,}35\,n$ que quickselect, y cambia en una de cada cuatro corridas.
- **Ordenada.** Quickselect da $3{,}407\,n$ contra $3{,}411\,n$: **la misma distribución**, como se demostró en la §1 (con pivote al azar la entrada solo cuenta por sus rangos); la diferencia es de $0{,}004\,n$ contra un error estándar de $0{,}03\,n$. La mediana de medianas sí depende de cómo vienen los datos: $7{,}47\,n$ contra $9{,}91\,n$ (por ejemplo, con la entrada ordenada los grupos de 5 ya vienen ordenados y la inserción cuesta solo 4 comparaciones por grupo, $0{,}8n$).
- **Todas iguales.** Quickselect termina en **una** vuelta: el pivote es igual a todo, la cubeta de iguales cubre a $k$ y devuelve $x$ con $n - 1$ comparaciones, para cualquier $k$ (`test_todas_iguales_quickselect_de_tres_partes_cuesta_n_menos_1`). La mediana de medianas cuesta exactamente $3{,}5\,n$: por nivel, $0{,}8n$ de ordenar los grupos (4 comparaciones por grupo de iguales) y $2n$ del reparto (1 más 1 por elemento, que no es menor), en total $2{,}8n$; y una sola llamada recursiva sobre las $n/5$ medianas, que son todas iguales. La suma es la serie $2{,}8n\,(1 + \tfrac15 + \tfrac1{25} + \cdots) = 3{,}5n$, justo lo medido. El híbrido nunca cambia, porque quickselect termina antes de los $4n$.

### La escala

Mediana de una entrada al azar, comparaciones por elemento:

| $n$ | corridas | quickselect | mediana de medianas | híbrido | extra pareado | cambia |
|---:|---:|---:|---:|---:|---:|---:|
| 1 000 | 2 000 | 3,328 | 8,878 | 3,546 | +0,218 | 21,2 % |
| 10 000 | 2 000 | 3,388 | 9,605 | 3,702 | +0,315 | 25,1 % |
| 100 000 | 1 000 | 3,411 | 9,939 | 3,756 | +0,345 | 24,6 % |
| 1 000 000 | 300 | 3,283 | 10,039 | 3,556 | +0,273 | 22,3 % |

Los tres son lineales: los cocientes no crecen con $n$. Los de quickselect y el híbrido oscilan alrededor de $3{,}39\,n$ y $3{,}6\,n$ dentro del ruido de muestreo (con 300 corridas, el error estándar es $0{,}06\,n$); el de la mediana de medianas sube despacio y se estabiliza cerca de $10\,n$.

---

## 4. (c) Qué hipótesis del capítulo 8 hay que revisar con todas las claves iguales

**Dónde aparece.** El Lema y el Teorema del capítulo 8, §9 están enunciados para "$n$ elementos **distintos**", y la demostración dice, de pasada, "el caso con repetidos solo achica los lados". Con todas las claves iguales esa frase está en juego: ¿cuál es el pivote "central" si todos los elementos son iguales entre sí?

**Lo que muestra la tabla.** Que el algoritmo, tal como está escrito, no sufre: una vuelta, $n - 1$ comparaciones. Pero una tabla con un caso no demuestra nada, y el capítulo 8, §6 ya enseñó la lección contraria: un algoritmo puede pasar todas las pruebas con claves distintas y ser cuadrático con repetidos. Hace falta demostrar el caso y ver qué parte de la hipótesis se usó de verdad.

### Teorema 3 (el costo esperado con repetidos)

> **Teorema 3.** Quickselect con reparto en tres partes (menores, iguales, mayores) hace a lo sumo $8n$ comparaciones esperadas sobre **cualquier** arreglo de $n$ elementos, con o sin repetidos, y para todo $k$.

*Demostración.* Se desempata con el orden total $\prec$ sobre las **posiciones** originales: $i \prec j$ si $(A[i], i) < (A[j], j)$ en orden lexicográfico. Con $\prec$ todos los elementos son distintos. En cada vuelta el arreglo actual $S$ es un conjunto de $m$ posiciones. El pivote se elige uniforme en $S$ y su rango en $S$ según $\prec$ es uniforme en $\{0, \dots, m-1\}$. Se llama **central** al pivote de rango $r$ con $r \le 3m/4$ y $m - 1 - r \le 3m/4$, y por el Lema del capítulo 8 (que es sobre rangos de un orden total) al menos $m/2$ rangos son centrales.

Si el pivote $x$ es central, todo elemento estrictamente menor en **valor** es $\prec$-menor, así que la cubeta de menores tiene a lo sumo $r \le 3m/4$ elementos, y la de mayores a lo sumo $m - 1 - r \le 3m/4$. Por lo tanto la vuelta **termina el algoritmo** (el pivote es igual a la respuesta) o **sigue con un arreglo de a lo sumo $3m/4$ elementos**. Son exactamente los dos hechos que usa el argumento por fases del capítulo 8, §9 (cada vuelta cuesta $m - 1$ y un pivote central termina la fase con probabilidad al menos $\tfrac12$ con monedas nuevas); el resto de la demostración, palabra por palabra. $\blacksquare$

Con eso, la frase "el caso con repetidos solo achica los lados" queda justificada **para el reparto en tres partes**, y por esa razón: lo que se usó de la hipótesis de claves distintas es que existe un orden total para hablar de rango, y se puede fabricar. De paso, el Teorema 3 es lo que hacía falta para el Teorema 2 con repetidos.

Una afirmación más fuerte se probó solo por enumeración: el costo esperado **exacto** de quickselect sobre un arreglo con repetidos nunca supera al de claves distintas del mismo $n$ y del mismo $k$. Se comprobó en los $6\,015$ casos de todos los arreglos de $n \le 6$ elementos con hasta 3 valores distintos y todo $k$, enumerando todos los pivotes posibles con fracciones exactas (`test_repetidos_no_empeoran_el_esperado_con_tres_partes`). No está demostrada.

### La parte de la hipótesis que **no** se puede levantar

La demostración usó algo que el enunciado de la hipótesis no dice: que las claves iguales al pivote **no siguen en el arreglo**. Si el reparto es en dos partes, la cubeta de iguales desaparece, y "estrictamente menor" se convierte en "menor o igual" para uno de los lados. Entonces el lado que sigue **no** es un subconjunto del lado $\prec$ de arriba: con claves iguales, el lado de los "mayores o iguales" son *todos* los demás elementos.

Esto es el error plantado del capítulo 8, §6 trasladado a la selección (`quickselect_dos`): los iguales al pivote van al lado de los mayores, y el pivote sale del arreglo. Responde bien con cualquier entrada, y pasa la batería natural, la de las permutaciones (`test_dos_partes_pasa_las_pruebas_y_es_cuadratico_con_iguales`, 500 permutaciones, todo verde):

| algoritmo | $n$ | comparaciones | por elemento |
|---|---:|---:|---:|
| quickselect, tres partes (libro) | 2 000 | 1 999 | 1,00 |
| quickselect, **dos partes** | 2 000 | **1 499 500** | **749,8** |
| híbrido sobre dos partes | 100 000 | 849 965 | 8,50 ($5{,}00n + 3{,}50n$) |

Con todas las claves iguales, el pivote no importa (todos son iguales): cada vuelta quita un solo elemento y $k$ baja de uno en uno hasta cero, y el costo es exactamente $(k+1)(n-1) - k(k+1)/2$, el mismo que con el adversario "siempre el mínimo".

**La última fila es la lección de (b).** El híbrido construido sobre ese quickselect defectuoso queda en $8{,}50\,n$: gasta su presupuesto de $5n$ y la mediana de medianas, que tiene su cubeta de iguales, termina el trabajo en $3{,}5n$. El Teorema 1 no usaba ninguna hipótesis sobre el reparto de la primera fase, y por eso protege incluso de un error de implementación que ninguna prueba con claves distintas habría descubierto.

### La otra hipótesis que toca el ejercicio

La entrada ordenada toca una hipótesis distinta, y con ella también se queda sin problemas el algoritmo del capítulo, pero por una razón diferente: **el azar lo pone el algoritmo** (capítulo 8, §1), no la entrada. Con el pivote "el primer elemento", que es el del §2 del capítulo, la entrada ordenada es un adversario y cuesta $(k+1)(n-1) - k(k+1)/2$ comparaciones; con `al_azar` es indiferente. Los 12 casos del peor caso de la §2.5 incluyen ese adversario sobre la entrada ordenada, y el híbrido lo cubre igual.

---

## 5. Lo que conviene llevarse

1. **Medir y demostrar se complementan.** Markov es válida y floja (hasta $172\times$ con $t = 2$); la cola real se ve midiendo, pero solo la cota es una garantía. El valor exacto de la media permitió comprobar toda la medición contra algo que no era otra simulación.
2. **El híbrido protege contra lo que ninguna prueba verá.** El Teorema 1 no depende del azar, ni de las claves ni del reparto de la primera fase: es un seguro contra errores en esa primera fase, de implementación o de hipótesis. El precio, medido, es $\approx 9\ \%$ con la mediana y casi nada con los extremos.
3. **"Todas las claves iguales" es una entrada que hay que probar.** Con el reparto en tres partes cuesta $n - 1$; con dos, cuesta $750\,n$ con $n = 2000$. Ninguna batería de permutaciones distingue los dos.

---

## 6. Casos de prueba y cómo correrlos

```
python ejercicio_09_experimentos.py   # todos los experimentos (85 s); escribe ejercicio-09-datos.npz
python ejercicio_09_figuras.py        # las cuatro figuras, a partir de los datos
python ejercicio_09_control.py        # el apartado (a) con el código literal del libro (2 min)
python test_ejercicio_09.py           # 20 pruebas, solo necesita numpy
pytest test_ejercicio_09.py           # las mismas, con pytest
```

Todo tiene semilla fija: dos corridas dan el mismo informe, salvo los tiempos.

| tema | pruebas | qué respaldan |
|---|---|---|
| las dos versiones coinciden | `test_quickselect_igual_al_libro`, `test_mediana_de_medianas_igual_al_libro`, `test_hibrido_igual_al_libro`, `test_respuestas_contra_sorted` | la versión con `numpy` cuenta lo mismo que el código del libro, y todas responden `sorted(A)[k]` (§0, §2.1) |
| el presupuesto | `test_presupuesto_cero_es_la_mediana_de_medianas`, `test_presupuesto_enorme_es_quickselect`, `test_sin_cambiar_el_hibrido_cuesta_lo_mismo_que_quickselect` | los dos extremos del parámetro, y que el híbrido solo cambia después de gastar $4n$ (§2.4) |
| peor caso | `test_la_cubeta_real_cabe_en_la_cota_lado`, `test_el_costo_real_de_la_mediana_de_medianas_cabe_en_U`, `test_U_es_a_lo_sumo_80m_y_la_sustitucion_cierra`, `test_peor_caso_del_hibrido`, `test_quickselect_puro_es_cuadratico_con_adversario` | el Teorema 1 pieza por pieza (§2.2, §2.5) |
| costo esperado | `test_esperado_cerrado_contra_recurrencia_exacta`, `test_recurrencia_contra_enumeracion_en_permutaciones`, `test_media_medida_cerca_de_la_exacta`, `test_markov_vale_exacto_en_la_distribucion_medida` | la fórmula exacta y la medición de (a) (§1) |
| repetidos | `test_repetidos_no_empeoran_el_esperado_con_tres_partes`, `test_todas_iguales_quickselect_de_tres_partes_cuesta_n_menos_1`, `test_dos_partes_pasa_las_pruebas_y_es_cuadratico_con_iguales`, `test_pocos_valores_distintos_tambien_van_bien` | la hipótesis de (c) (§4) |

**¿Las pruebas de verdad detectan errores?** Se plantaron seis errores plausibles en una copia del código, y los seis se atrapan:

| error plantado | pruebas que fallan |
|---|---|
| M1 el híbrido nunca cambia de algoritmo | 4 de 20 |
| M2 al cambiar, la segunda fase pierde el $k$ | 5 de 20 |
| M3 el presupuesto se mide contra el tamaño **actual** y no el original | 3 de 20 |
| M4 quickselect pierde la cubeta de iguales | 5 de 20 |
| M5 la mediana de medianas cuenta mal el reparto (1 por elemento en vez de 1 o 2) | 2 de 20 |
| M6 la cota $U$ es demasiado optimista ($4m \to m/2$) | 2 de 20 |

La primera vez que se corrió la M4 salió "0 de 20", y no era un hueco de las pruebas sino del corredor: el error hacía que quickselect pidiera un pivote de un arreglo vacío, eso lanza una excepción que no es una falla de aserción, y el corredor se caía sin contar nada. Se corrigió para que una excepción también cuente como fallo (en este ejercicio y en el 1), y se repitieron todas las mutaciones, incluidas las del ejercicio 1, cuyos conteos no cambiaron.

<details>
<summary>Salida de <code>python ejercicio_09_experimentos.py</code></summary>

```

== (a) quickselect, n = 100,000, k = 49,999 (la mediana), 10,000 corridas sobre la MISMA entrada ==
media medida        3.3930 n   (error estándar 0.0097)
media exacta        3.3854 n   (fórmula verificada contra la recurrencia); z = +0.78
desviación estándar 0.9686 n
mínimo / máximo     1.538 n / 8.378 n
cuantiles 50 / 90 / 99 / 99.9 %: 3.265 / 4.711 / 6.052 / 7.273

    t  corridas >= t·media  fracción    IC 95 % (Wilson)  Markov 1/t  medido/Markov
  1.1                3,265    0.3265    [0.3174, 0.3358]      0.9091          0.359
  1.2                2,301    0.2301    [0.2220, 0.2385]      0.8333          0.276
  1.5                  550    0.0550    [0.0507, 0.0596]      0.6667          0.083
    2                   29    0.0029    [0.0020, 0.0042]      0.5000          0.006
    3                    0    0.0000    [0.0000, 0.0004]      0.3333          0.000

Pr[C >= 4n] = 0.2489  [0.2405, 0.2575]   (4n = 1.179 veces la media; Markov: 0.848)
corridas con C >= 8n (la cota del libro, sobre la ESPERANZA): 3 de 10,000

== (c) n = 100,000, k = la mediana; quickselect y híbrido: 1 000 corridas; mediana de medianas: determinista ==
  entrada |                quickselect | mediana de medianas |                    híbrido |  cambia | ms por corrida (media)
          |   media      mín      máx   |            comp / n |   media      mín      máx   |         |    QS     MM    híb
     azar |   3.411    1.562    7.725   |               9.907 |   3.756    1.562   12.348   |   0.246 |   2.0   35.4    4.6   extra pareado +0.345
 ordenada |   3.407    1.556    7.812   |               7.473 |   3.605    1.556    9.170   |   0.248 |   0.6   34.2    2.8   extra pareado +0.198
  iguales |   1.000    1.000    1.000   |               3.500 |   1.000    1.000    1.000   |   0.000 |   0.1    2.8    0.1   extra pareado +0.000
(mediana de medianas con entrada al azar: promedio de 20 permutaciones distintas, cuyo rango es 9.721 a 9.980)

== (c) el híbrido según k (entrada al azar, n = 100 000, 1 000 corridas por k) ==
      k  quickselect   híbrido  extra pareado   cambia
      0        1.992     2.007         +0.015    0.010
  10000        2.655     2.752         +0.097    0.086
  25000        3.151     3.382         +0.230    0.172
  49999        3.397     3.706         +0.308    0.256
  99999        2.001     2.013         +0.013    0.013

== (c) escala: la mediana de una entrada al azar, comparaciones por elemento ==
        n  corridas  quickselect  mediana de medianas   híbrido  extra pareado   cambia
    1,000     2,000        3.328                8.878     3.546         +0.218    0.212
   10,000     2,000        3.388                9.605     3.702         +0.315    0.251
  100,000     1,000        3.411                9.939     3.756         +0.345    0.246
1,000,000       300        3.283               10.039     3.556         +0.273    0.223

== (b) peor caso medido: el pivote lo elige un adversario (la mediana) ==
quickselect puro contra el adversario "siempre el mínimo"  (cuenta exacta (k+1)(n-1) - k(k+1)/2):
       n   comparaciones  por elemento         fórmula
   1,000         374,750         374.8         374,750
   3,000       3,374,250        1124.8       3,374,250
  10,000      37,497,500        3749.8      37,497,500
  30,000     337,492,500       11249.8     337,492,500

híbrido contra los cuatro adversarios y tres entradas (comparaciones por elemento; peor de las 12 combinaciones):
        n  quickselect  + mediana de medianas   total   cota demostrada 5 + U(n)/n
    1,000         4.99                   9.25   14.23                        48.22
   10,000         5.00                   9.67   14.67                        47.21
  100,000         5.00                   9.93   14.93                        46.46
1,000,000         5.00                  10.06   15.06                        46.01
(la cota demostrada es 5n + U(n); el mayor U(m)/m para m <= 10^6 es 44.6324, en m = 136; lo que se demuestra es U(m) <= 80 m, o sea un total de 85 n)

== (c) todas las claves iguales con el reparto en dos partes (el error plantado del capítulo 8, §6) ==
                             algoritmo         n   comparaciones  por elemento
      quickselect, tres partes (libro)     2,000           1,999          1.00
               quickselect, dos partes     2,000       1,499,500         749.8
              híbrido sobre dos partes   100,000         849,965          8.50   (5.00 n + 3.50 n)

(tiempo total 85 s)
```

</details>

<details>
<summary>Salida de <code>python ejercicio_09_control.py</code></summary>

```
quickselect_libro, n = 100,000, k = 49,999, 10,000 corridas con Random(9): 125 s
corridas con el MISMO número de comparaciones que la versión con numpy: 10,000 de 10,000
media del código del libro 3.3930 n; máximo 8.378 n; Pr[C >= 4n] = 0.2489
seleccionar_libro (mediana de medianas): 0.13 s por corrida sobre listas de Python
hibrido_libro (monedas al azar, presupuesto 4n): 0.02 s por corrida sobre listas de Python
```

</details>

<details>
<summary>Salida de <code>python test_ejercicio_09.py</code></summary>

```
ok    test_U_es_a_lo_sumo_80m_y_la_sustitucion_cierra
ok    test_dos_partes_pasa_las_pruebas_y_es_cuadratico_con_iguales
ok    test_el_costo_real_de_la_mediana_de_medianas_cabe_en_U
ok    test_esperado_cerrado_contra_recurrencia_exacta
ok    test_hibrido_igual_al_libro
ok    test_la_cubeta_real_cabe_en_la_cota_lado
ok    test_markov_vale_exacto_en_la_distribucion_medida
ok    test_media_medida_cerca_de_la_exacta
ok    test_mediana_de_medianas_igual_al_libro
ok    test_peor_caso_del_hibrido
ok    test_pocos_valores_distintos_tambien_van_bien
ok    test_presupuesto_cero_es_la_mediana_de_medianas
ok    test_presupuesto_enorme_es_quickselect
ok    test_quickselect_igual_al_libro
ok    test_quickselect_puro_es_cuadratico_con_adversario
ok    test_recurrencia_contra_enumeracion_en_permutaciones
ok    test_repetidos_no_empeoran_el_esperado_con_tres_partes
ok    test_respuestas_contra_sorted
ok    test_sin_cambiar_el_hibrido_cuesta_lo_mismo_que_quickselect
ok    test_todas_iguales_quickselect_de_tres_partes_cuesta_n_menos_1

20 de 20 pruebas pasan
```

</details>

## 7. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-09.md` | este documento |
| `ejercicio_09.py` | los algoritmos del libro, sus versiones con `numpy`, el híbrido, la cota $U$ y las fórmulas exactas |
| `ejercicio_09_experimentos.py` | los experimentos de (a), (b) y (c); escribe `ejercicio-09-datos.npz` |
| `ejercicio-09-salida.txt` | la salida completa de los experimentos |
| `ejercicio_09_control.py` | repite el apartado (a) con el código literal del libro y compara corrida a corrida |
| `ejercicio-09-control.txt` | su salida |
| `ejercicio_09_figuras.py` | dibuja las figuras |
| `test_ejercicio_09.py` | los 20 casos de prueba |
| `ejercicio-09-fig-distribucion.png` | Figura 1 |
| `ejercicio-09-fig-markov.png` | Figura 2 |
| `ejercicio-09-fig-peor-caso.png` | Figura 3 |
| `ejercicio-09-fig-entradas.png` | Figura 4 |
