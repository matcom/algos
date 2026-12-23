# Ejercicio 3 · De Monte Carlo a Las Vegas, y de vuelta

**[demostración]** · capítulos 8, 13 y 15 · Resumen de la Parte II

> Un algoritmo Monte Carlo $M$ corre en tiempo $T$ y devuelve un objeto (un corte, un producto, una asignación), que es correcto con probabilidad al menos $p > 0$ para toda entrada. Un verificador determinista decide en tiempo $T'$ si un objeto es correcto.
> (a) Construye con los dos un algoritmo Las Vegas y demuestra que su tiempo esperado es a lo sumo $(T + T')/p$ para toda entrada. ¿Qué tienen que cumplir las corridas de $M$?
> (b) ¿Por qué no se puede aplicar a Freivalds?
> (c) Aplícalo a la contracción de Karger con el verificador "calcula el corte mínimo global con $n - 1$ flujos máximos y compara" del capítulo 15, §8. ¿Cuánto cuesta, y por qué no tiene sentido?
> (d) El ejercicio 7 del capítulo 8 va en la otra dirección. Si aplicas (a) al algoritmo que construye ese ejercicio, ¿qué obtienes?

Como el ejercicio pide una demostración, el documento la escribe completa y después la **ejecuta**: la lógica está en [`ejercicio_03.py`](ejercicio_03.py), las figuras las dibuja [`ejercicio_03_figuras.py`](ejercicio_03_figuras.py) y los 39 casos de prueba están en [`test_ejercicio_03.py`](test_ejercicio_03.py). Todos los costos están **contados** (multiplicaciones, operaciones sobre aristas), nunca cronometrados.

## Respuestas

| parte | respuesta |
|---|---|
| (a) | Repetir: $y \leftarrow M(x)$ con monedas nuevas; si $V(x, y)$ acepta, devolver $y$. Siempre devuelve un objeto correcto, termina con probabilidad 1 y $\Pr[N > k] \le (1-p)^k$, de donde $\mathbb E[N] \le 1/p$ y, como cada vuelta cuesta a lo sumo $T + T'$, $\mathbb E[\text{tiempo}] \le (T + T')/p$. Las corridas deben ser **independientes** (monedas nuevas), sobre **la misma entrada**, cada una con probabilidad $\ge p$ aun sabiendo que las anteriores fallaron. Con monedas repetidas el bucle termina solo con probabilidad $p$ y el tiempo esperado es infinito. |
| (b) | Freivalds sí es un Monte Carlo con $T = 3n^2$ y $p = 1/2$, pero devuelve un bit, y verificar un "sí" es decidir si $AB = C$, es decir, el problema mismo: $T' = n^3$ con el producto escolar. La conversión cuesta $3n^2 + n^3$ (si $AB = C$) o $2(3n^2 + n^3)$ en promedio (si $AB \ne C$): **siempre más que su propio verificador**. Un "no" sí trae testigo ($6n^2$ en total), pero un "sí" no, así que la conversión solo funciona de un lado. |
| (c) | $T = O(m \log^* n)$, $p = 2/(n(n-1))$, $T' = O(m^2)$: tiempo esperado $\le (T + T')\,n(n-1)/2 = O(n^2 m^2)$. No tiene sentido porque el verificador ya calcula $\lambda$, o sea resuelve el problema en $O(m^2)$, y la conversión es hasta $n(n-1)/2$ veces **más lenta** que su propio verificador. |
| (d) | $A_1$ (cortar a $2T$ pasos) es un Monte Carlo de tiempo $2T$ con $p = 1/2$ cuyo fallo se *ve* ("no sé"), así que $V$ cuesta $O(1)$. (a) devuelve un Las Vegas de tiempo esperado $\le 4T + O(1)$: el punto de partida, con una constante peor. Una cuenta más fina da $2T + O(1)$ y se alcanza en el límite; $4$ es lo mejor que da (a) con Markov. |

---

## 0. Qué dicen las palabras

Con los cuantificadores en su lugar (capítulo 8, §1; capítulo 15, §1):

- **Monte Carlo $M$.** Para **toda** entrada $x$ y **toda** sucesión de monedas, $M(x)$ termina en a lo sumo $T$ pasos (**$T$ es cota de peor caso**, no un promedio). Para toda $x$, $\Pr_r[M(x, r)\ \text{es correcto}] \ge p$. La entrada la elige un adversario que conoce el código; las monedas se tiran después.
- **Verificador $V$.** Determinista, termina en a lo sumo $T'$ pasos, y $V(x, y)$ acepta si y solo si $y$ es correcto para $x$. Basta que lo sea para los $y$ que $M(x)$ puede devolver.
- **Las Vegas.** Cuando responde, responde bien; lo que es aleatorio es el tiempo, y el criterio es el tiempo esperado.

## 1. (a) La construcción y su demostración

### 1.1 El algoritmo

![El bucle de la conversión](ejercicio-03-fig-bucle.png)

```python
def las_vegas(M, V, x, rng):
    while True:
        y = M(x, rng)          # monedas nuevas: el mismo rng sigue avanzando
        if V(x, y):
            return y
```

### 1.2 Teorema y demostración

**Teorema.** Sea $x$ una entrada fija. Si valen

- **(H1)** $M(x)$ cuesta a lo sumo $T$ con cualquier sucesión de monedas,
- **(H2)** $V$ es determinista, cuesta a lo sumo $T'$ y acepta exactamente los objetos correctos,
- **(H3)** $\Pr[M(x)\ \text{es correcto}] \ge p > 0$ y las corridas usan monedas independientes,

entonces (i) si el algoritmo devuelve $y$, $y$ es correcto; (ii) termina con probabilidad 1 y $\Pr[N > k] \le (1-p)^k$, donde $N$ es el número de vueltas; (iii) $\mathbb E[\text{tiempo}] \le (T + T')/p$.

*Demostración.*

**(i)** El algoritmo solo devuelve $y$ cuando $V(x, y)$ acepta, y $V$ acepta solo objetos correctos (H2). Esto es lo único que hace falta para que sea Las Vegas, y es la razón por la que $V$ tiene que ser **determinista y sólido**: un verificador que se equivoca a veces devuelve a veces un objeto malo.

**(ii)** Sea $A_j$ el evento "la vuelta $j$ devuelve un objeto que $V$ acepta". Como $V$ acepta exactamente los correctos, $\Pr[A_j] \ge p$ (H3). Las monedas de vueltas distintas son independientes y la entrada es la misma en todas, así que $A_1, A_2, \dots$ son independientes. $N$ es la primera vuelta con $A_j$, y

$$\Pr[N > k] = \Pr[A_1^c \cap \dots \cap A_k^c] = \prod_{j=1}^{k} \Pr[A_j^c] \le (1-p)^k.$$

Al hacer $k \to \infty$, $\Pr[N = \infty] = 0$.

**(iii)** Como $N$ toma valores enteros positivos, $N = \sum_{k \ge 0} \mathbf 1[N > k]$ y, tomando esperanza,

$$\mathbb E[N] = \sum_{k \ge 0} \Pr[N > k] \le \sum_{k \ge 0} (1-p)^k = \frac1p.$$

Cada vuelta cuesta a lo sumo $T + T'$ (H1, H2), así que, **para cada resultado de las monedas**, tiempo $\le (T + T')\,N$. La esperanza conserva la desigualdad: $\mathbb E[\text{tiempo}] \le (T + T')\,\mathbb E[N] \le (T + T')/p$. $\blacksquare$

**"Para toda entrada."** $x$ está fija antes de tirar las monedas y no cambia entre vueltas, así que el mismo $p$ vale en todas. La cota vale para cada $x$, y con $T$, $T'$ y $p$ como funciones del tamaño $n$ queda $\max_{|x| = n} \mathbb E[\text{tiempo}] \le (T(n) + T'(n))/p(n)$.

**Un corolario inmediato.** Como $(1-p)^k \le e^{-pk}$, con probabilidad al menos $1 - \delta$ el algoritmo termina en $\lceil \ln(1/\delta)/p \rceil$ vueltas. Para Karger sobre $n = 8$ vértices con $\delta = 0{,}01$ son $\lceil 28 \ln 100 \rceil = 129$ vueltas, el mismo $N$ de la amplificación del capítulo 15, §11 (`test_a_alta_probabilidad_es_la_amplificacion_del_capitulo_15`): cortar el Las Vegas a $N$ vueltas devuelve el Monte Carlo amplificado, con la diferencia de que aquí el fallo se ve.

### 1.3 La cota es exacta, y qué dice la identidad que hay detrás

Si cada vuelta cuesta **exactamente** $T + T'$ y acierta con probabilidad **exactamente** $p$, $N$ es geométrica y el tiempo esperado vale $(T+T')/p$ sin desigualdad. La suma $\sum_k k\,p(1-p)^{k-1}(T + T')$ coincide, con los valores del informe, con $30$ (para $p = 1/2$, $T = 10$, $T' = 5$), $14\,000$ y $100$, y la identidad $\sum_{k=1}^{K} k p (1-p)^{k-1} = \bigl(1 - (1-p)^K(1 + pK)\bigr)/p$ se verifica con fracciones exactas (`test_a_serie_de_k_pr_exacta`). Una simulación de 40 000 corridas con $p = 1/4$, $T = 10$, $T' = 6$ da una media a menos de $5\sigma$ de $(T+T')/p = 64$ (`test_a_la_cota_es_exacta_en_el_caso_geometrico`).

Cuando el costo de la vuelta **varía**, la cota $(T + T')/p$ cobra el máximo en todas las vueltas. Ya sabiendo por (iii) que el tiempo esperado $E$ es finito, se puede condicionar a la primera vuelta: con costo $C$ y probabilidad de aceptar $q$,

$$E = \mathbb E[C] + (1 - q)\,E \quad\Longrightarrow\quad E = \frac{\mathbb E[C]}{q},$$

porque tras un fallo todo empieza de nuevo con la misma distribución. De ahí sale (iii) como caso particular ($C \le T + T'$, $q \ge p$). Esta identidad es la que usa (d). Ejemplo: $M$ cuesta 0 o 2 con la misma probabilidad y acierta cuando cuesta 0, $V$ cuesta 1. Entonces $\mathbb E[C] = 2$, $q = 1/2$ y $E = 4$, mientras que la cota con costos máximos da $(2 + 1)/(1/2) = 6$ (`test_a_con_T_esperado_hay_que_usar_wald_la_identidad_E_igual_c_sobre_q`, 40 000 corridas).

### 1.4 Qué tienen que cumplir las corridas de $M$

La demostración usa exactamente tres cosas:

1. **Monedas nuevas e independientes en cada corrida.** Es lo que da el producto de $\Pr[A_j^c]$.
2. **La misma entrada $x$ en todas** (y $M$ no guarda estado entre corridas), para que el mismo $p$ valga cada vez.
3. **Cada corrida acierta con probabilidad $\ge p$ aun sabiendo que las anteriores fallaron.** Esto es lo que realmente se usa: $\Pr[A_j \mid A_1^c \cap \dots \cap A_{j-1}^c] \ge p$. La independencia es la manera de tenerlo, no la única.

**Qué pasa si se rompe la (1).** Es el error plantado del capítulo 15, §6, ahora en el bucle. Con la misma semilla en cada vuelta, la corrida $j$ es *idéntica* a la primera: si la primera falla, todas fallan. Sobre $G_8$ (dos $K_4$ unidos por dos aristas), la probabilidad exacta de que una corrida de Karger acierte es $p = 463/2145 \approx 0{,}2159$ (calculada sobre todas las particiones, §3.2). Con 4 000 semillas, el bucle termina para **863** (21,6 %); para el 78,4 % restante la corrida $1$ falla y las siguientes repiten exactamente el mismo corte, para siempre. El tiempo esperado es infinito aunque cada corrida, mirada por separado, "acierte con probabilidad $p$".

![Monedas nuevas contra la misma semilla](ejercicio-03-fig-semilla.png)

*Figura 1. Fracción de ejecuciones que ya terminaron tras $k$ vueltas, sobre $G_8$. Con monedas nuevas (azul) sigue $1 - (1-p)^k$ (naranja); con la misma semilla (rojo) se queda clavada en $p$.*

Con monedas nuevas, el número de vueltas es el que predice la teoría: la media sobre 40 000 ejecuciones es $4{,}631$ contra $1/p = 4{,}633$, y la cola cae sobre la exacta $(1-p)^k$, muy por debajo de la que garantiza el teorema con $p = 2/(n(n-1)) = 1/28$:

![Cola del número de iteraciones](ejercicio-03-fig-iteraciones.png)

*Figura 2. $\Pr[N > k]$ para Las Vegas sobre Karger y $G_8$: medida (puntos), exacta con $p = 463/2145$ (azul) y la que garantiza el teorema con $p = 1/28$ (naranja).*

### 1.5 Las hipótesis y la entrada que rompe cada una

| hipótesis | variante que la rompe | qué pasa | prueba |
|---|---|---|---|
| **H1** $T$ es cota de peor caso | $M$ con costo variable (0 o 2, media 1) | $(T+T')/p$ sobrestima; el valor exacto es $\mathbb E[C]/q$ (4 contra 6) | `test_a_con_T_esperado_hay_que_usar_wald_...` |
| **H2** $V$ sólido (no acepta incorrectos) | $V$ que acepta todo | devuelve un objeto malo con probabilidad $1 - p$ (medido en 20 000 corridas) | `test_a_un_verificador_que_acepta_todo_rompe_la_garantia` |
| **H2** $V$ completo (acepta todo correcto) | $V$ que rechaza la mitad de los correctos | la probabilidad efectiva es $p/2$ y el tiempo se duplica (30 000 corridas) | `test_a_un_verificador_que_rechaza_correctos_baja_la_probabilidad_efectiva` |
| **H2** $V$ determinista | $V$ aleatorizado con error | vuelve a ser Monte Carlo (consecuencia directa de (i); sin prueba numérica) | — |
| **H3** independencia | la misma semilla en cada vuelta | termina solo con probabilidad $p$; $\mathbb E = \infty$ | `test_a_la_misma_semilla_...` (2 pruebas) |
| **H3** $p > 0$ para toda entrada | un $M$ que nunca acierta (por ejemplo, Freivalds con $r \equiv 0$) | el bucle no termina nunca | `test_a_si_p_es_cero_en_alguna_entrada_no_termina` |

## 2. (b) Freivalds

### 2.1 Qué se puede y qué no

**Como Monte Carlo, Freivalds encaja.** Una ronda cuesta $T = 3n^2$ multiplicaciones (capítulo 15), devuelve "sí" o "no" y es correcta con probabilidad $p \ge 1/2$ para toda entrada: con $AB = C$ responde "sí" siempre, y con $AB \ne C$ responde "no" con probabilidad al menos $1/2$. La cota es exacta con *una sola* entrada mala de $D = AB - C$, y se comprueba enumerando los $2^n$ vectores, para $n = 2, \dots, 8$ (`test_b_freivalds_es_un_monte_carlo_con_p_un_medio`).

**Lo que falta es el verificador.** Hay que decidir en tiempo $T'$ si la respuesta es la verdad, y la verdad es "$AB = C$". Eso es el problema mismo. El único verificador determinista que se conoce es **calcular $AB$**, que con el producto escolar cuesta $T' = n^3$ multiplicaciones; el capítulo 15, §1 lo dice así: "en el producto de matrices no se conoce una comprobación sin azar más barata que la prueba que vamos a hacer". El capítulo 15, §7 lo dice con el mismo contenido: para convertir Freivalds en Las Vegas "habría que comprobar barato que un 'sí' es verdad, y eso es justo el problema con el que empezamos".

La conversión formalmente se puede hacer, pero **no sirve**: la cota de (a) da $(T + T')/p = 2(3n^2 + n^3) \ge 2n^3$, que es *más* de lo que cuesta el verificador solo.

| $n$ | una ronda $T = 3n^2$ | verificador solo $T' = n^3$ | conversión si $AB = C$: $T + T'$ | conversión si $AB \ne C$: $2(T + T')$ | con testigo si $AB \ne C$ |
|---:|---:|---:|---:|---:|---:|
| 4 | 48 | 64 | 112 | 224 | 96 |
| 8 | 192 | 512 | 704 | 1 408 | 384 |
| 16 | 768 | 4 096 | 4 864 | 9 728 | 1 536 |
| 32 | 3 072 | 32 768 | 35 840 | 71 680 | 6 144 |
| 64 | 12 288 | 262 144 | 274 432 | 548 864 | 24 576 |

Cuando $AB = C$, la primera vuelta da "sí", $V$ lo confirma y cuesta $3n^2 + n^3 > n^3$. Cuando $AB \ne C$ (con una entrada mala, el peor caso), $M$ acierta con probabilidad exactamente $1/2$ y el número esperado de vueltas es $2$: simulado en 3 000 corridas para $n = 4, 8, 12$, a menos de $5\sigma$ de $2$ (`test_b_la_conversion_cuesta_mas_que_su_propio_verificador`). Y el cociente $T'/T = n/3$ crece: con $n = 1000$ el verificador cuesta 333 veces lo que cuesta una ronda. Aun con multiplicación rápida ($n^\omega$), mientras no se sepa $\omega = 2$ la brecha sigue creciendo.

![Costos de la conversión aplicada a Freivalds](ejercicio-03-fig-freivalds.png)

*Figura 3. Izquierda: multiplicaciones en función de $n$. Derecha: costo de la conversión dividido por $n^3$; nunca baja de 1 y tiende a 1 (si $AB = C$) o a 2 (si $AB \ne C$) a medida que $n$ crece.*

### 2.2 La asimetría: de un lado sí funciona

Una respuesta "no" de Freivalds trae un **testigo**: el vector $r$ prueba que $AB \ne C$ comprobando $A(Br) \ne Cr$ en $3n^2$ multiplicaciones, sin calcular $AB$ (capítulo 15, §7). Se puede entonces armar un Las Vegas que **solo para con un testigo**:

- Con $AB \ne C$ termina en $2$ vueltas esperadas, $6n^2$ multiplicaciones en total (medido: 3 000 corridas con $n = 16$, media $2$ a $5\sigma$): muchísimo menos que $n^3$.
- Con $AB = C$ **no existe ningún testigo**: se prueban los $2^n$ vectores para $n = 3$ y $n = 5$ y ninguno sirve, así que el bucle no termina (`test_b_el_testigo_funciona_solo_de_un_lado`).

Un algoritmo Las Vegas tiene que terminar con respuesta correcta en **las dos** clases de entradas, y de las dos mitades la que falta es justo "sí". Es la asimetría del error de un lado de §7 vista desde otro ángulo: el "no" es certificable y el "sí" no. Y no hay atajo con un vector fijo: para cualquier $r$ fijo existe $D \ne 0$ con $Dr = 0$ (la fila $(x_2, -x_1, 0, \dots)$ de §3), con lo que existe una $C \ne AB$ que ese $r$ da por buena (`test_b_un_vector_fijo_no_verifica`, todos los $r \in \{0,1\}^n$ para $n = 3, 4, 5$).

**Por qué no usar Freivalds como verificador de sí mismo:** sería un verificador aleatorizado, y la parte (i) de la demostración de (a) exige uno determinista; el resultado volvería a ser Monte Carlo.

## 3. (c) Karger con el verificador por flujos

### 3.1 Las tres cantidades

- **$M$ = una corrida de contracción** (capítulo 15, §9). Barajar las $m$ aristas y recorrerlas con union-find hasta que quedan 2 vértices. El libro la acota en $T = O(m \log^* n)$ (§11). Lo que aquí se cuenta son operaciones sobre aristas (barajar, examinar y la pasada final); el factor $\log^* n$ de union-find no se cuenta, así que es una cota inferior, y el conteo cae siempre en $[\,2m + n - 2,\ 3m\,]$ (`test_c_operaciones_de_una_corrida_de_karger`).
- **$p = 2/(n(n-1))$**, el teorema de §10, para cualquier corte mínimo fijo, así que para el evento "el corte devuelto es mínimo" vale al menos eso.
- **$V$ = "calcula $\lambda$ con $n - 1$ flujos máximos y compara el valor del corte con $\lambda$".** Se elige un vértice $s$ de grado mínimo $\delta$ y se calcula el flujo máximo $s$-$t$ para cada otro $t$; $\lambda$ es el mínimo. Cada flujo hace a lo sumo $\delta$ aumentos (capítulo 13, §4) más una búsqueda fallida, y cada búsqueda examina a lo sumo los $2m$ arcos, así que
$$T' \le (n-1)(\delta + 1)\cdot 2m \le 6m^2 = O(m^2),$$
usando $n\delta \le 2m$ y $n - 1 \le m$. El libro da el mismo $O(m^2)$ (§8); con la cota general de Dinic serían $O(n \cdot n^2 m) = O(n^3 m)$.

Los tres están verificados. El verificador coincide con la fuerza bruta de los $2^{n-1} - 1$ cortes en 300 multigrafos conexos de 3 a 9 vértices (`test_c_el_verificador_por_flujos_coincide_con_la_fuerza_bruta`); el conteo de arcos examinados sale igual que una simulación hecha a mano (en el triángulo, $\lambda = 2$ con 16 arcos; en 3 aristas paralelas, $\lambda = 3$ con 12: `test_c_cuenta_de_operaciones_del_verificador_a_mano`); y nunca supera la cota $(n-1)(\delta+1)2m$ ni $6m^2$ (200 grafos al azar).

**De paso, un flujo sobra.** Con $s$ de grado mínimo, omitir *cualquiera* de los $n - 1$ flujos no cambia $\lambda$ (si $n \ge 3$): si el otro lado del corte mínimo fuera un solo vértice $t_0$, su grado sería $\lambda \ge \delta \ge \lambda$, y entonces todos los flujos valen $\delta$ (`test_c_con_s_de_grado_minimo_uno_de_los_n_menos_1_flujos_sobra`). No cambia el orden de la cota.

### 3.2 La probabilidad exacta

El teorema da una cota inferior. Para saber cuánto vale de verdad, se calcula la distribución **exacta** del valor que devuelve la contracción, recorriendo todas las particiones alcanzables (cada paso elige uniformemente entre las aristas que no son lazos, con multiplicidad). Esa distribución coincide con enumerar los $m!$ órdenes de las aristas en el ciclo de 5 vértices, en un ciclo con una cuerda y en dos multigrafos con aristas paralelas, de hasta 7 aristas (`test_c_la_distribucion_exacta_coincide_con_enumerar_todos_los_ordenes`), siempre suma 1 y nunca baja de $\lambda$. Sobre $G_8$: $p = 463/2145 \approx 0{,}2159$, que es unas seis veces la cota $1/28$ (el libro dice "unas seis veces"). Y la cota del teorema es exacta para algún grafo: en el ciclo, cada par de aristas sale con probabilidad $1/\binom n2$ (enumerado para $n = 5, 6$).

### 3.3 Cuánto cuesta

Por (a), con $T \le 3m$, $T' \le 6m^2$ y $p = 2/(n(n-1))$:

$$\mathbb E[\text{tiempo}] \;\le\; \frac{T + T'}{p} \;=\; \frac{n(n-1)}{2}\,(T + T') \;\le\; \frac{n^2}{2}\,(3m + 6m^2) \;\le\; 4{,}5\,n^2 m^2 \;=\; O(n^2 m^2),$$

pues $3m \le 3m^2$. Con el costo de la corrida del libro, $O(n^2 (m \log^* n + m^2))$, que es lo mismo porque $\log^* n \le m$.

Con los costos medidos en grafos pequeños:

| grafo | $n$ | $m$ | $\lambda$ | $p$ exacta | $T$ (medido) | $T'$ (medido) | cota de §3.1 para $T'$ | $(T+T')/p$ | $T'$ solo | cociente |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $G_8$ | 8 | 14 | 2 | 0,2159 | 34,7 | 243 | 784 | 1 287 | 243 | 5,29 |
| ciclo con aristas dobles | 8 | 14 | 2 | 0,1429 | 35,4 | 310 | 784 | 2 418 | 310 | 7,80 |
| 2 cliques + 1 arista | 8 | 13 | 1 | 0,4376 | 32,9 | 166 | 728 | 455 | 166 | 2,74 |
| ciclo | 8 | 8 | 2 | 1,0000 | 22,0 | 138 | 336 | 160 | 138 | 1,16 |
| 2 cliques + 1 arista | 9 | 17 | 1 | 0,4656 | 42,5 | 200 | 1 088 | 521 | 200 | 2,60 |

($T$ y el cociente se miden con 1 500 corridas por grafo. El cociente es $(T + T')/p$ dividido por $T'$.) Con la $p$ **del teorema** la cota de (a) para $G_8$ sería $(34{,}7 + 243)\cdot 28 \approx 7\,800$; con la $p$ exacta, $1\,287$; el verificador solo, $243$. Es consistente con la simulación: sobre $G_8$, 6 000 ejecuciones del Las Vegas dan un costo medio a menos de $5\,\%$ de $(\bar T + T')/p$ (`test_c_las_vegas_con_karger_necesita_1_sobre_p_iteraciones`).

Y cómo crece el cociente con el tamaño (probabilidades estimadas con 3 000 corridas, así que $\hat p$ tiene un error de $\pm 0{,}01$):

| familia | $n$ | $m$ | $\lambda$ | $\hat p$ | $\bar T$ | $T'$ | $(\bar T + T')/\hat p$ | cota con $p$ del teorema | cociente |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 cliques + 1 arista | 6 | 7 | 1 | 0,380 | 18,2 | 63 | 214 | 1 218 | 3,40 |
| | 10 | 21 | 1 | 0,501 | 51,9 | 349 | 801 | 18 038 | 2,29 |
| | 16 | 57 | 1 | 0,620 | 134,3 | 1 618 | 2 825 | 210 277 | 1,75 |
| ciclo con aristas dobles | 6 | 10 | 2 | 0,198 | 24,7 | 154 | 904 | 2 680 | 5,87 |
| | 10 | 18 | 2 | 0,104 | 46,3 | 522 | 5 447 | 25 574 | 10,43 |
| | 16 | 30 | 2 | 0,069 | 79,6 | 1 494 | 22 805 | 188 828 | 15,26 |

![Costos de la conversión de Karger](ejercicio-03-fig-karger.png)

*Figura 4. Operaciones sobre aristas, en escala logarítmica, para dos familias de grafos. La conversión medida (rojo) queda siempre por encima del verificador solo (azul); la cota de (a) con la $p$ del teorema (naranja) está muy por encima de lo que se mide, lo que es consistente con que la cota $2/(n(n-1))$ sea holgada fuera del ciclo. Con la cota $(T+T')\,n(n-1)/2$ se usa el $\bar T$ medido, válido por la identidad exacta de §1.3.*

### 3.4 Por qué no tiene sentido

1. **El verificador ya resuelve el problema.** $V$ calcula $\lambda$, y ese mismo cálculo de flujo máximo entrega además un corte mínimo (capítulo 13, máx-flujo = mín-corte). Todo lo que $M$ aporta lo hace $V$ solo, de forma determinista, en $O(m^2)$.
2. **La conversión es más lenta que su propio verificador**: $(T + T')/p \ge T'/p$, un factor $1/p \ge n(n-1)/2$ en la cota. En los grafos medidos el factor real va de $1{,}2\times$ a $15\times$ (la cota $2/(n(n-1))$ es exacta en el ciclo y holgada en estos grafos, §3.2), pero **nunca baja de 1**: el Las Vegas gasta como mínimo una vez el verificador.
3. **Guardar $\lambda$ no rescata nada.** Aun calculándolo una sola vez y comparando después en $O(1)$, el costo es $O(m^2) + (1/p)\,T \ge O(m^2)$: el trabajo grande ya se hizo.
4. **Ni siquiera es la comparación honesta con el Monte Carlo del libro.** El capítulo 15, §11 ya compara la amplificación ($O(n^2 m \log^* n \log(1/\delta))$) con los $O(m^2)$ de los flujos y concluye que la contracción repetida "no gana a los flujos, salvo en multigrafos" con $m$ mayor que $n^2 \log n \log^* n$. Agregarle certeza con este verificador solo empeora las cosas.

La lección general es de diseño: **convertir un Monte Carlo en Las Vegas solo vale si verificar es más barato que resolver.** Aquí verificar la *optimalidad* de un corte es tan caro como encontrarlo, porque no se conoce un certificado de optimalidad más barato que recalcular $\lambda$.

## 4. (d) Del ejercicio 7 del capítulo 8: Las Vegas, Monte Carlo, Las Vegas

### 4.1 Lo que construye el ejercicio 7

Sea $LV$ un algoritmo Las Vegas con $\mathbb E[X] \le T$, donde $X$ es su tiempo. El capítulo 15, §1 lo resume: "se corta la ejecución a dos veces el tiempo esperado".

- **$A_1$:** correr $LV$ como mucho $2T$ pasos; si terminó, devolver su respuesta; si no, devolver **"no sé"**. Por Markov, $\Pr[X > 2T] \le \mathbb E[X]/(2T) \le 1/2$. Así que $A_1$ termina siempre en tiempo $2T$, nunca se equivoca y devuelve "no sé" con probabilidad a lo sumo $1/2$.
- **$A_k$:** repetir $A_1$ hasta $k$ veces con monedas nuevas y devolver la primera respuesta que no sea "no sé". Tiempo $\le 2kT$, y falla solo si fallan las $k$, es decir, con probabilidad $\le 2^{-k}$ (el ejercicio pregunta qué deben cumplir las repeticiones: la misma respuesta que en (a), **independencia**; `test_d_repetir_k_veces_da_error_dos_a_la_menos_k`).

Markov se comprueba exacto: en 500 distribuciones discretas al azar con $\mathbb E[X] \le T$, $\Pr[X \le 2T] \ge 1/2$ siempre (`test_d_markov_da_un_medio`).

### 4.2 Aplicar (a) a $A_1$

$A_1$ es un Monte Carlo con $T_M = 2T$ (cota de peor caso) y $p = 1/2$. Lo que falta es el verificador, y aquí es **trivial**: el *fallo* de $A_1$ viene marcado. Cualquier respuesta que no sea "no sé" salió de una corrida terminada de $LV$, así que es correcta; y "no sé" no es una respuesta. Entonces $V(x, y) = [\,y \ne \text{"no sé"}\,]$ cuesta $T' = O(1)$ y es exacto sobre lo que $A_1$ puede devolver. Por (a),

$$\mathbb E[\text{tiempo}] \;\le\; \frac{2T + O(1)}{1/2} \;=\; 4T + O(1).$$

**Se obtiene otro algoritmo Las Vegas, de tiempo esperado $O(T)$: el mismo punto de partida, con una constante peor.** Las dos conversiones no son una ganancia, sino que se deshacen una a la otra salvo constantes. Y esto muestra *dónde* está la asimetría de (b) y (c): de Las Vegas a Monte Carlo el fallo queda marcado y el verificador es gratis; de Monte Carlo a Las Vegas en general el fallo es invisible (un corte que no es mínimo, un "sí" equivocado se ven igual que los correctos) y hace falta un verificador de verdad.

### 4.3 ¿Se puede perder menos?

**Cortar en otro punto no mejora (a).** Si se corta a $cT$ ($c > 1$), Markov da $p \ge 1 - 1/c$ y (a) da $cT/(1 - 1/c) = \frac{c^2}{c-1}\,T$, cuyo mínimo está en $c = 2$ con valor $4$ (`test_d_cortar_a_2T_es_lo_mejor_que_da_markov`, rejilla fina). Y repetir *dentro* de $A_k$ empeora: (a) aplicado a $A_k$ da $\frac{2k}{1 - 2^{-k}}T = 4T,\ 5{,}33T,\ 6{,}86T,\ 8{,}53T, \dots$, creciente (`test_d_repetir_dentro_empeora_la_cota`).

**Pero 4 es la cuenta de (a), no la verdad.** (a) cobra el costo máximo $2T$ en cada vuelta, y $A_1$ muchas veces termina antes. Con la identidad exacta $\mathbb E = \mathbb E[C]/q$ de §1.3, donde $C = \min(X, 2T) + O(1)$ y $q = \Pr[X \le 2T]$, y como $\mathbb E[\min(X, 2T)] \le \mathbb E[X] \le T$ y $q \ge 1/2$:

$$\mathbb E[\text{tiempo}] \;=\; \frac{\mathbb E[\min(X, 2T)] + O(1)}{q} \;\le\; \frac{T + O(1)}{1/2} \;=\; 2T + O(1).$$

Esta cota **se alcanza en el límite**. Sea $X = 0$ con probabilidad $1 - s$ y $X = 2T + 1$ con probabilidad $s = T/(2T+1)$ (así $\mathbb E[X] = T$ exacta). Entonces $q = (T+1)/(2T+1)$ y, con verificación de costo 1, el tiempo esperado exacto es

$$\frac{2Ts + 1}{q} \;=\; 2T + \frac{1}{T+1}.$$

(`test_d_forma_cerrada_del_caso_extremo`, con fracciones exactas.) Para $T = 1, 10, 100, 1\,000, 10^5$ el cociente tiempo$/T$ es $2{,}5;\ 2{,}009;\ 2{,}0001;\ 2{,}0000;\ 2{,}0000$, mientras que (a) da $6;\ 42;\ 402;\ 4\,002;\ 400\,002$. Es decir, **(a) sobrestima por un factor 2 en el peor caso**.

| $T$ | $q$ | tiempo exacto | cota refinada $2(T+1)$ | cota de (a): $2(2T+1)$ | exacto$/T$ |
|---:|---:|---:|---:|---:|---:|
| 1 | 0,66667 | 2,50 | 4 | 6 | 2,5000 |
| 10 | 0,52381 | 20,09 | 22 | 42 | 2,0091 |
| 100 | 0,50249 | 200,01 | 202 | 402 | 2,0001 |
| 1 000 | 0,50025 | 2 000,00 | 2 002 | 4 002 | 2,0000 |
| 100 000 | 0,50000 | 200 000,00 | 200 002 | 400 002 | 2,0000 |

Y en el otro extremo, si $X$ es geométrica (sin memoria), cortar y reiniciar casi no cuesta nada: el tiempo exacto es $T + 1/q$ (verificado con fracciones, `test_d_el_reinicio_de_un_las_vegas_sin_memoria_cuesta_T_mas_1_sobre_q`), cociente $1{,}01$ con $T = 100$.

![La ida y vuelta con Markov](ejercicio-03-fig-markov.png)

*Figura 5. Izquierda: lo que garantiza cortar a $cT$ según (a) con Markov (rojo, mínimo 4 en $c = 2$) y con la cuenta refinada (verde). Derecha: tiempo esperado tras la ida y vuelta dividido por $T$, en función de $T$: lo que dice (a) (tiende a 4), la cota refinada (tiende a 2), el caso extremo exacto (tiende a 2) y el caso sin memoria (tiende a 1).*

La respuesta a (d), entonces: **se obtiene un Las Vegas de tiempo esperado $O(T)$, que es el punto de partida a menos de una constante: 4 según (a) y a lo sumo 2 con la cuenta exacta.** (La simulación del reinicio, 60 000 corridas con $T = 20$, coincide con la fórmula exacta a $5\sigma$: `test_d_la_formula_exacta_coincide_con_la_simulacion`.)

## 5. Casos de prueba y cómo correrlos

```
python ejercicio_03.py            # el informe con las cuentas de arriba
python ejercicio_03_figuras.py    # regenera las seis figuras (semillas fijas)
python test_ejercicio_03.py       # 39 pruebas, sin dependencias
pytest test_ejercicio_03.py       # las mismas, con pytest
```

| sección | qué respaldan las pruebas |
|---|---|
| §1 (a) | siempre correcto (300 multigrafos); la suma de colas y la serie, exactas; independencia por enumeración; la cota exacta y la simulación; la identidad $\mathbb E[C]/q$; alta probabilidad; la misma semilla; verificador que acepta todo, que rechaza correctos; $p = 0$ |
| §2 (b) | $p = 1/2$ exacta enumerando $2^n$ vectores; el verificador cuesta $n^3$ y es correcto; la conversión cuesta más que él; el testigo sirve de un solo lado; un $r$ fijo no verifica |
| §3 (c) | los flujos contra la fuerza bruta; el conteo de $T'$ a mano y su cota; un flujo sobra; la distribución exacta contra enumeración de órdenes; $p \ge 2/(n(n-1))$ y exacta en el ciclo; $G_8$; Las Vegas sobre Karger; el orden $O(n^2m^2)$ |
| §4 (d) | Markov exacto; $A_k$; (a) sobre $A_1$ y su refinamiento; el caso extremo en forma cerrada; $c = 2$ óptimo; $A_k$ empeora; el reinicio sin memoria; la simulación |

**¿Las pruebas de verdad detectan errores?** Se plantaron quince errores, uno por vez, en una copia del código. Todos se detectan:

| error plantado | pruebas que fallan |
|---|---|
| `las_vegas` devuelve sin verificar | 7 |
| `las_vegas` reutiliza las mismas monedas | **cuelga** (no termina) |
| Freivalds con $r \equiv 0$ | **cuelga** (no termina) |
| un solo flujo en vez de $n - 1$ | 7 |
| la DP exacta de Karger reparte entre todas las aristas (con lazos) | 6 |
| el costo del reinicio cobra $2T$ por iteración | 5 |
| `V_producto` acepta todo | 2 |
| `dist_dos_puntos` con media distinta de $T$ | 2 |
| el flujo se calcula desde el vértice 0 en vez del de grado mínimo | 1 (la cota del costo) |
| el éxito con corte estricto ($<$ en vez de $\le$) | 1 |
| la cola con exponente $k + 1$ | 1 |
| la cota $c^2/(c+1)$ | 1 |
| el verificador no cuenta los arcos examinados | 1 |
| Karger no cuenta la pasada final | 1 |
| Karger no cuenta el barajado | 1 |

Las dos que cuelgan son la teoría en acción: con monedas repetidas o con $p = 0$ el bucle no termina. La prueba de mutación también destapó dos cosas de las pruebas mismas. Un mutante que contaba **cero** operaciones del verificador no era detectado, porque todas las pruebas lo comparaban solo contra cotas superiores (y $0$ cumple cualquier cota); por eso se agregaron los oráculos hechos a mano del conteo (triángulo: $16$ arcos). Y la prueba de las operaciones de Karger tenía mal la cota inferior ($n - 1$ en vez de $n - 2$ fusiones): lo delató ella misma en el código sin mutar. Un mutante, "omitir uno de los $n - 1$ flujos", no es un error: es **equivalente** (§3.1) y por eso ninguna prueba lo distingue.

<details>
<summary>Salida de <code>python ejercicio_03.py</code></summary>

```
== (a) La cota es exacta cuando la corrida cuesta siempre T + T' y acierta con prob. p exacta ==
p = 1/2, T = 10, T' = 5: (T+T')/p = 30.0000; suma de la serie hasta k = 4000: 30.0000
p = 1/28, T = 100, T' = 400: (T+T')/p = 14000.0000; suma de la serie hasta k = 4000: 14000.0000
p = 1/10, T = 7, T' = 3: (T+T')/p = 100.0000; suma de la serie hasta k = 4000: 100.0000

== (a) Error plantado: monedas repetidas en el Karger de G8 ==
p exacta (todas las particiones) = 463/2145 = 0.21585;  cota del teorema 2/(n(n-1)) = 0.03571
con la misma semilla: terminan en 30 iteraciones 863 de 4000 (0.2157); el resto no termina nunca

== (b) Freivalds ==
   n   T=3n²    T´=n³  sí: costo  no: E[costo]  n³ solo  testigo (no): 2·3n²
   4      48       64        112           224       64      96
   8     192      512        704          1408      512     384
  16     768     4096       4864          9728     4096    1536
  32    3072    32768      35840         71680    32768    6144
  64   12288   262144     274432        548864   262144   24576

== (c) Karger con el verificador por flujos ==
grafo              n   m  λ  p exacta  T medido  T´ medido  cota T´   (T+T´)/p  T´ solo  cociente
G8                 8  14  2    0.2159      34.7        243      784       1287      243      5.29
ciclo doble        8  14  2    0.1429      35.4        310      784       2418      310      7.80
2 cliques          8  13  1    0.4376      32.9        166      728        455      166      2.74
ciclo              8   8  2    1.0000      22.0        138      336        160      138      1.16
2 cliques          9  17  1    0.4656      42.5        200     1088        521      200      2.60
cota del teorema: (T+T')/p con p = 2/(n(n-1)):  n(n-1)/2 veces (T+T')

== (d) Las Vegas -> Monte Carlo -> Las Vegas ==
distribución de dos puntos (E[X] = T exacta): tiempo esperado de A_1 + (a), contra las dos cotas
     T        q    exacto  refinada 2(T+1)  (a): 2(2T+1)  exacto/T
     1  0.66667      2.50                4             6  2.5000
    10  0.52381     20.09               22            42  2.0091
   100  0.50249    200.01              202           402  2.0001
  1000  0.50025   2000.00             2002          4002  2.0000
100000  0.50000 200000.00           200002        400002  2.0000
cortando a c·T: c²/(c-1) = {1.5: 4.5, 2: 4.0, 3: 4.5, 4: 5.333}
A_k con (a): 2k/(1-2^-k) = {1: 4.0, 2: 5.333, 3: 6.857, 4: 8.533, 8: 16.063}
```

</details>

<details>
<summary>Salida de <code>python test_ejercicio_03.py</code></summary>

```
ok    test_a_alta_probabilidad_es_la_amplificacion_del_capitulo_15
ok    test_a_con_T_esperado_hay_que_usar_wald_la_identidad_E_igual_c_sobre_q
ok    test_a_la_cota_es_exacta_en_el_caso_geometrico
ok    test_a_la_misma_semilla_no_termina_nunca_con_probabilidad_1_menos_p
ok    test_a_la_misma_semilla_repite_la_misma_corrida
ok    test_a_la_suma_de_colas_da_uno_sobre_p
ok    test_a_las_iteraciones_son_independientes_por_construccion
ok    test_a_serie_de_k_pr_exacta
ok    test_a_si_la_probabilidad_real_es_mayor_la_cota_sigue_valiendo
ok    test_a_si_p_es_cero_en_alguna_entrada_no_termina
ok    test_a_siempre_devuelve_un_objeto_correcto
ok    test_a_un_verificador_que_acepta_todo_rompe_la_garantia
ok    test_a_un_verificador_que_rechaza_correctos_baja_la_probabilidad_efectiva
ok    test_b_el_testigo_funciona_solo_de_un_lado
ok    test_b_el_verificador_de_un_si_es_el_problema
ok    test_b_freivalds_es_un_monte_carlo_con_p_un_medio
ok    test_b_la_conversion_cuesta_mas_que_su_propio_verificador
ok    test_b_un_vector_fijo_no_verifica
ok    test_c_con_s_de_grado_minimo_uno_de_los_n_menos_1_flujos_sobra
ok    test_c_cuenta_de_operaciones_del_verificador_a_mano
ok    test_c_el_costo_del_verificador_esta_acotado_por_m_cuadrado
ok    test_c_el_verificador_por_flujos_coincide_con_la_fuerza_bruta
ok    test_c_la_conversion_cuesta_n_n_menos_1_sobre_2_veces_el_verificador
ok    test_c_la_cota_del_teorema_se_cumple_y_en_el_ciclo_es_exacta
ok    test_c_la_distribucion_exacta_coincide_con_enumerar_todos_los_ordenes
ok    test_c_la_distribucion_suma_uno_y_nunca_baja_de_lambda
ok    test_c_las_vegas_con_karger_necesita_1_sobre_p_iteraciones
ok    test_c_operaciones_de_una_corrida_de_karger
ok    test_c_orden_de_magnitud_asintotico_n2_m2
ok    test_c_p_exacta_de_g8
ok    test_d_aplicar_a_a_A1_da_4T_y_la_cuenta_refinada_da_2T
ok    test_d_cortar_a_2T_es_lo_mejor_que_da_markov
ok    test_d_el_reinicio_de_un_las_vegas_sin_memoria_cuesta_T_mas_1_sobre_q
ok    test_d_forma_cerrada_del_caso_extremo
ok    test_d_la_cota_refinada_se_alcanza_en_el_limite
ok    test_d_la_formula_exacta_coincide_con_la_simulacion
ok    test_d_markov_da_un_medio
ok    test_d_repetir_dentro_empeora_la_cota
ok    test_d_repetir_k_veces_da_error_dos_a_la_menos_k

39 de 39 pruebas pasan
```

</details>

## 6. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-03.md` | este documento |
| `ejercicio_03.py` | la conversión genérica, Freivalds, Karger con contracción y verificador por flujos, la distribución exacta, Markov |
| `test_ejercicio_03.py` | los 39 casos de prueba |
| `ejercicio_03_figuras.py` | genera las figuras (semillas fijas) |
| `ejercicio-03-fig-bucle.png` | el algoritmo de (a) |
| `ejercicio-03-fig-semilla.png` | Figura 1 |
| `ejercicio-03-fig-iteraciones.png` | Figura 2 |
| `ejercicio-03-fig-freivalds.png` | Figura 3 |
| `ejercicio-03-fig-karger.png` | Figura 4 |
| `ejercicio-03-fig-markov.png` | Figura 5 |
