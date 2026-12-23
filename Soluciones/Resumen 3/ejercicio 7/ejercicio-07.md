# Ejercicio 7 — Si los números se escriben en unario: qué se vuelve fácil, qué no, y qué le pasa al FPTAS

> **Enunciado** (Resumen de la Parte III, ejercicios, #7, *cambio de hipótesis*; capítulos 16, 19, 20 y 23).
> Supón que todos los números de la entrada se escriben en unario, de modo que el número $a$ ocupa $a$ símbolos.
> **(a)** Decide cuáles de estos problemas quedan en P: suma de subconjuntos, partición, mochila, 3-PARTICIÓN, el makespan con $m$ parte de la entrada, y el TSP con distancias 1 y 2. Justifica cada uno con un algoritmo o con un teorema del libro.
> **(b)** ¿Sigue siendo polinomial la reducción de 3-SAT a suma de subconjuntos del capítulo 19, §8, si su salida se escribe en unario? ¿Y la de 3-PARTICIÓN al makespan del capítulo 23, §8?
> **(c)** ¿Qué pasa con el FPTAS de la mochila del capítulo 23 en este modelo?

**Notación.** Un número $a\ge1$ ocupa $\mathrm{tam}_{\text{un}}(a)=a+1$ símbolos en unario ($a$ unos y un separador) y $\mathrm{tam}_{\text{bin}}(a)=\lfloor\log_2a\rfloor+2$ en binario (los bits y un separador). El tamaño de una instancia $I$ es la suma de lo que ocupan sus números: $N_{\text{un}}(I)$ y $N_{\text{bin}}(I)$. $\mathrm{Max}(I)$ es el mayor número de $I$ (cap. 23, §7). Para un problema $\Pi$ con números, $\Pi_{\text{un}}$ es **el mismo problema con la entrada escrita en unario**; que «$\Pi$ quede en P» significa $\Pi_{\text{un}}\in\mathrm P$. Todos los problemas se leen en su versión de decisión (cap. 16, §2).

---

## 0. Resumen de resultados

**(a) ¿Quiénes quedan en P?** Tres sí, y los otros tres **no quedan en P salvo que P = NP**: siguen siendo NP-completos aunque los números se escriban en unario.

| Problema | Con los números en unario | Justificación |
|---|---|---|
| SUMA-DE-SUBCONJUNTOS | **En P** | tabla de booleanos de $m(T+1)\le N^2$ celdas (§2.1) |
| PARTICIÓN | **En P** | suma de subconjuntos con $T=S/2$, y $S\le N$ (§2.2) |
| MOCHILA (decisión) | **En P** | la tabla $O(nW)$ del cap. 20, §2, con $W\le N$ (§2.3) |
| 3-PARTICIÓN | **Sigue NP-completo** | fuertemente NP-completo (Garey–Johnson, cap. 23, §8) y teorema 3 (§2.4) |
| MAKESPAN, $m$ libre | **Sigue NP-completo** | fuertemente NP-duro (cap. 23, teorema 4) y teorema 3; con $m$ fijo sí es polinomial (§2.5) |
| TSP con distancias 1 y 2 | **Sigue NP-completo** | las distancias ya eran 1 y 2: unario y binario ocupan lo mismo (cap. 19, teorema 4) (§2.6) |

**(b) Las dos reducciones.**

| Reducción | ¿Polinomial con salida en unario? | Por qué |
|---|---|---|
| 3-SAT → suma de subconjuntos (cap. 19, §8) | **No** | la salida ocupa $\frac{10^{n+k}-10^k}3+\dots\approx3{,}33\cdot10^{n+k-1}$ símbolos, exponencial en la fórmula (§3.1). Y ninguna otra reducción puede lograrlo, salvo que P = NP (§3.2) |
| 3-PARTICIÓN → makespan (cap. 23, §8) | **Sí**, y en tiempo lineal | copia los números: $N_{\text{out}}=N_{\text{in}}+q+1$ exacto (§3.3) |

**(c) El FPTAS de la mochila.** **Sigue siendo un FPTAS** (§4.1), pero **deja de hacer falta**: la tabla exacta ya es polinomial (§4.2). Más aún, para $\varepsilon\le n/v_{\max}$ su redondeo *agranda* los valores y su tabla es más grande que la exacta (§4.3); y el teorema 5 lo convierte en un algoritmo exacto polinomial, peor que la tabla (§4.4).

**Archivos de esta carpeta (ejercicio 7).**

| Archivo | Contenido |
|---|---|
| `ejercicio_07.py` | las tablas pseudopolinomiales de (a), los oráculos de 3-PARTICIÓN y makespan, las reducciones, la construcción de 3-SAT → suma del cap. 19 (sin cambiar), y el FPTAS del cap. 23 (sin cambiar) con conteo de celdas |
| `test_ejercicio_07.py` | 33 casos de prueba (§6) |
| `salida_tests_07.txt` | salida de la última corrida: `33 pruebas, todas pasan` |
| `figuras_07.py` | genera las cinco figuras (`python3 figuras_07.py`) |
| `fig-e7-1 … fig-e7-5 *.png` | las figuras |

Para reproducir: `python3 test_ejercicio_07.py && python3 figuras_07.py` (unos 3 s las pruebas). Solo biblioteca estándar, más `matplotlib` y `numpy` para las figuras. Todo tamaño y todo conteo de celdas es un entero exacto; las razones del FPTAS usan `Fraction`.

---

## 1. Dos hechos que ordenan todo el ejercicio

### 1.1 El tamaño de una entrada

Tres hechos elementales sobre los tamaños, que se usan sin cesar:

* **(H1)** $N_{\text{bin}}(I)\le N_{\text{un}}(I)$. Porque $a\ge\lfloor\log_2a\rfloor+1$ para todo entero $a\ge1$.
* **(H2)** $\mathrm{Max}(I)+1\le N_{\text{un}}(I)$. El número mayor ocupa $\mathrm{Max}(I)+1$ símbolos él solo.
* **(H3)** $N_{\text{un}}(I)\le(\#\text{números})\cdot(\mathrm{Max}(I)+1)\le N_{\text{bin}}(I)\,(\mathrm{Max}(I)+1)$.

Ejemplo del abismo entre las dos escrituras: el número $2^k$ ocupa $k+2$ símbolos en binario y $2^k+1$ en unario (`test_unario_es_exponencial_en_los_bits`).

### 1.2 Lema A: pseudopolinomial = polinomial en unario

**Lema A.** Si un problema tiene un algoritmo que corre en tiempo $\le q(N_{\text{bin}},\mathrm{Max})$ para un polinomio $q$ (un algoritmo **pseudopolinomial**, cap. 23, §7), entonces $\Pi_{\text{un}}\in\mathrm P$.

*Demostración.* Por (H1) y (H2), tanto $N_{\text{bin}}$ como $\mathrm{Max}$ son $\le N_{\text{un}}$, y $q$ es creciente: el tiempo es $\le q(N_{\text{un}},N_{\text{un}})$, un polinomio en $N_{\text{un}}$. $\square$

Es la frase del cap. 23, §7: «un algoritmo pseudopolinomial es uno polinomial sobre esa codificación». Y explica el matiz del cap. 16, §3: la tabla $O(nW)$ de la mochila no pone a la mochila en P *en binario* porque $W$ ocupa $\log_2W$ bits; *en unario* sí.

### 1.3 Lema B: fuertemente NP-duro = sigue difícil en unario

**Lema B.** Si $\Pi$ es **fuertemente NP-duro** (cap. 23, §7: existe un polinomio $p$ tal que $\Pi$ restringido a $\mathrm{Max}(I)\le p(|I|)$ ya es NP-duro), entonces $\Pi_{\text{un}}$ es NP-duro. En particular, $\Pi_{\text{un}}\in\mathrm P$ implica $\mathrm P=\mathrm{NP}$.

*Demostración.* Sea $L$ NP-completo y $f$ una reducción polinomial de $L$ al $\Pi$ restringido. Para una entrada $x$, la instancia $I=f(x)$ cumple $N_{\text{bin}}(I)\le r(|x|)$ para algún polinomio $r$ (la reducción corre en tiempo polinomial) y $\mathrm{Max}(I)\le p(N_{\text{bin}}(I))\le p(r(|x|))$. Por (H3), $N_{\text{un}}(I)\le r(|x|)\,(p(r(|x|))+1)$: polinomial en $|x|$. Escribir $I$ en unario cuesta ese tiempo, así que $L\le_p\Pi_{\text{un}}$. Si $\Pi_{\text{un}}\in\mathrm P$, entonces $L\in\mathrm P$ y $\mathrm P=\mathrm{NP}$. $\square$

Es el teorema 3 del cap. 23 (Garey–Johnson) leído en el modelo unario. La pertenencia a NP no cambia: el verificador de $\Pi$ corre sobre una entrada más larga, así que tiene más tiempo, y pasar de unario a binario es lineal.

### 1.4 Cómo se lee «quedar en P»

Con los lemas A y B, cada problema cae en una de dos cajas, y **ninguna requiere decidir P versus NP**:

* **Caja 1: pseudopolinomial.** Hay un algoritmo con tabla de tamaño polinomial en $\mathrm{Max}$; en unario está en P (Lema A).
* **Caja 2: fuertemente NP-duro.** En unario sigue NP-completo; está en P si y solo si P = NP (Lema B).

El libro no dice que «no esté en P» de forma incondicional, y nosotros tampoco: nadie sabe demostrarlo.

---

## 2. (a) Los seis problemas

### 2.1 SUMA-DE-SUBCONJUNTOS $\in\mathrm P_{\text{un}}$

**Problema.** Dados $a_1,\dots,a_m$ y $T$, ¿algún subconjunto suma exactamente $T$?

**Algoritmo.** Una tabla $R_i\subseteq\{0,\dots,T\}$ con $R_0=\{0\}$ y
$$R_i=R_{i-1}\ \cup\ \{\,s+a_i : s\in R_{i-1},\ s+a_i\le T\,\}.$$
La respuesta es $T\in R_m$. En código (`suma_subconjuntos`): un arreglo de booleanos recorrido de derecha a izquierda para que cada $a_i$ se use una sola vez.

**Corrección.** Por inducción en $i$: $R_i$ es el conjunto de las sumas $\le T$ de subconjuntos de $\{a_1,\dots,a_i\}$. Un subconjunto de los primeros $i$ números o no contiene a $a_i$ (su suma está en $R_{i-1}$) o lo contiene (su suma es $s+a_i$ con $s\in R_{i-1}$). En el recorrido de derecha a izquierda, $R[s-a_i]$ se lee *antes* de que este paso lo modifique (porque $s-a_i<s$), así que $a_i$ no se cuenta dos veces.

**Costo.** $m(T+1)$ celdas. En unario, cada número ocupa al menos 2 símbolos y $T$ ocupa $T+1$: $N\ge2m+T+1$, de donde $m\le N$ y $T\le N$, y la tabla tiene a lo sumo $N^2$ celdas. **Polinomial** (`test_a_suma_celdas_son_polinomiales_en_unario`).

![Tabla de suma de subconjuntos](fig-e7-1-tabla-suma.png)

*Figura 1. La tabla para $a=(3,34,4,12,5,2)$ y $T=9$: $6\cdot10=60$ celdas. En naranja, la reconstrucción de atrás hacia adelante: el subconjunto $\{4,5\}$ suma 9.*

**Pruebas.** La tabla coincide con la fuerza bruta en 600 instancias al azar, el certificado que reconstruye suma $T$ en las 400 que se prueban, y una versión con un entero de Python como vector de bits da lo mismo (`test_a_suma_*`).

### 2.2 PARTICIÓN $\in\mathrm P_{\text{un}}$

**Problema.** ¿Se pueden repartir $a_1,\dots,a_m$ en dos grupos de igual suma? (cap. 19, ejercicio 6.)

**Algoritmo.** Sea $S=\sum a_i$. Si $S$ es impar, no. Si no, es suma de subconjuntos con $T=S/2$. La equivalencia es inmediata: un subconjunto suma $S/2$ si y solo si su complemento también.

**Costo.** $m\cdot(S/2+1)$ celdas, con $S\le N_{\text{un}}$ porque la suma de los números cabe en lo que ocupan. Polinomial (`test_a_particion_igual_a_fuerza_bruta`, `test_a_particion_suma_impar_es_no`).

### 2.3 MOCHILA $\in\mathrm P_{\text{un}}$

**Problema (decisión, cap. 19, §11).** Objetos con pesos $w_i$ y valores $v_i$, capacidad $W$ y meta $V$: ¿hay un subconjunto de peso $\le W$ y valor $\ge V$?

**Algoritmo.** La tabla `mochila_dp` del cap. 20, §2: `mejor[c]` guarda el máximo valor con peso $\le c$, y cada objeto la actualiza de derecha a izquierda. La respuesta es `mejor[W]` $\ge V$. Es la tabla que el cap. 16, §3 dijo que «no pone a la mochila en P».

**Corrección.** Invariante: tras procesar los primeros $i$ objetos, `mejor[c]` es el máximo valor de un subconjunto de ellos con peso $\le c$. Es la misma inducción de la §2.1.

**Costo.** $n(W+1)$ celdas, y $n\le N$, $W\le N$: a lo sumo $N^2$ celdas, cada una con números de $O(\log N)$ bits (los valores acumulados no pasan de $\sum v_i\le N$). **Polinomial** (`test_a_mochila_*`).

Esto es lo que el Resumen llama «la mochila es difícil solo por sus números»: con los números escritos en unario, esa dificultad desaparece.

### 2.4 3-PARTICIÓN: sigue NP-completo

**Problema (cap. 23, §8).** $3q$ enteros $a_i$ con $B/4<a_i<B/2$ y $\sum a_i=qB$: ¿se pueden repartir en $q$ grupos de suma $B$? (Las cotas fuerzan grupos de exactamente tres.)

**Teorema (Garey–Johnson; el cap. 23, §8 lo cita de *Computers and Intractability*, 1979, sin demostrarlo, y nosotros tampoco).** 3-PARTICIÓN es NP-completo aunque los números se escriban en unario: es **fuertemente** NP-completo.

Así que 3-PARTICIÓN está en la caja 2: por el Lema B (o directamente por el teorema 3 del cap. 23), $(\text{3-PARTICIÓN})_{\text{un}}\in\mathrm P\iff\mathrm P=\mathrm{NP}$.

**La tentación a evitar: «tiene números, así que la tabla de partición lo resuelve».** La tabla de PARTICIÓN funciona porque con *dos* grupos el estado es una sola carga (la del primero; la otra se deduce). En 3-PARTICIÓN hay $q$ grupos y el estado natural es el vector de sus cargas, cada una $\le B$: hasta $(B+1)^{q-1}$ estados. Con $q$ parte de la entrada, eso es exponencial **aunque $B$ valga 20**. Se ve en la §2.5, donde la medimos.

### 2.5 MAKESPAN con $m$ libre: sigue NP-completo; con $m$ fijo, no

**Problema (cap. 21, §5; decisión).** $n$ tareas con duraciones $t_i$, $m$ máquinas idénticas y una cota $B$: ¿hay una asignación con carga máxima $\le B$?

**Teorema (cap. 23, teorema 4).** Con $m$ parte de la entrada es fuertemente NP-duro. La demostración copia una instancia de 3-PARTICIÓN ($t_i=a_i$, $m=q$, cota $B$) sin agrandar los números (§3.3). Así que cae en la caja 2: en unario sigue NP-completo, y está en P solo si P = NP.

**Lo que sí es polinomial: $m$ fijo.** El cap. 23, §8 lo dice: con $m$ fijo, la tabla guarda las cargas de las $m-1$ primeras máquinas, y tiene $O(T^{m-1})$ entradas. Lo demostramos con la cota exacta:

> *Afirmación.* Con $m$ fijo, hay un algoritmo de tiempo $O(n\,m\,(B+1)^{m-1})$.
>
> *Demostración.* Procesa las tareas una a una; el estado es el vector de cargas, ordenado (las máquinas son idénticas). Tras $i$ tareas, la suma de las cargas es la de las primeras $i$ duraciones: un número conocido. Las $m-1$ primeras cargas, cada una en $\{0,\dots,B\}$, determinan la última. Hay a lo sumo $(B+1)^{m-1}$ estados, y cada tarea se coloca en $\le m$ máquinas. La respuesta es sí si queda algún estado al final. $\square$

Como $B\le N_{\text{un}}$, para cada $m$ fijo es un polinomio en $N_{\text{un}}$, **con un exponente que crece con $m$**. Con $m=2$ y $B=S/2$ es exactamente PARTICIÓN (`test_a_makespan_con_dos_maquinas_es_particion`), la §2.2. Con $m$ libre ese exponente no está acotado, y el teorema 4 dice que no hay manera de evitarlo.

**Medición.** `makespan_decide` implementa esa tabla y cuenta sus estados (`test_a_makespan_dp_igual_a_fuerza_bruta` la compara con la fuerza bruta, y `..._m_fijo_estados_acotados_por_B_a_la_m_menos_1` comprueba la cota).

![Estados de la tabla del makespan](fig-e7-3-estados.png)

*Figura 3. Izquierda: $m$ libre, con **números acotados** por 12 (o por 20) y $3m$ tareas. Los estados de la tabla se multiplican por ≈ 2,9 (o ≈ 4,2) con cada máquina nueva: de 3 a 1 696 estados (o de 2 a 11 056) entre $m=2$ y $m=8$ (medianas de 6 instancias). Derecha: $m$ fijo; los estados crecen como un polinomio en $B$ (rayas: la cota $(B+1)^{m-1}$; las pendientes que se ven en este rango limitado son ajustes locales, no exponentes asintóticos).*

Es la medición que respalda la advertencia de la §2.4: achicar los números no basta; con $m$ libre la tabla explota por el número de máquinas. (Es una ilustración, no una demostración: que ningún otro algoritmo lo evite es justamente el contenido del teorema 4 más P ≠ NP.)

### 2.6 TSP con distancias 1 y 2: sigue NP-completo

**Teorema (cap. 19, teorema 4).** CICLO-HAMILTONIANO $\le_p$ TSP con $d=1$ en las aristas, $d=2$ en las demás y $B=n$. Es NP-completo, y «sigue siéndolo cuando las distancias son métricas».

En este problema los números **ya eran chicos**: las distancias valen 1 o 2 y el presupuesto es $n$. Unario y binario ocupan casi lo mismo: un 1 ocupa 2 símbolos en las dos escrituras, un 2 ocupa 3 en las dos, y el único número que cambia es $B=n$, que pasa de $\lfloor\log_2n\rfloor+2$ a $n+1$ símbolos. Así que $N_{\text{bin}}\le N_{\text{un}}\le N_{\text{bin}}+n$ y las dos son $\Theta(n^2)$ (`test_a_tsp12_unario_es_el_mismo_problema`). La reducción del cap. 19 *ya* produce, directamente, instancias de $\mathrm{TSP}_{\text{un}}$ de tamaño $O(n^2)$: $\mathrm{CICLO\text{-}HAMILTONIANO}\le_p\mathrm{TSP}_{\text{un}}$. Es la caja 2, y es el ejemplo del cap. 23, §7: «TSP también lo es [fuertemente NP-duro], aunque tenga distancias».

(`test_a_tsp12_reduccion_correcta` repite el experimento del cap. 19 con 150 grafos: costo $\le n$ exactamente cuando hay ciclo hamiltoniano.)

### 2.7 El mapa

![Mapa de los seis problemas](fig-e7-2-mapa.png)

*Figura 2. Arriba, los tres problemas cuya única dificultad son sus números: con unario, a P. Abajo, los tres que siguen difíciles con números chicos.*

El criterio que separa las dos cajas es el del cap. 23, §7: ¿existe una familia de instancias difíciles con números polinomiales? Para suma de subconjuntos, partición y mochila no (tienen tabla pseudopolinomial, y si la tuvieran *y además* fueran fuertemente NP-duras, P = NP). Para los otros tres sí (el teorema 4 del cap. 19 y los teoremas del cap. 23, §8).

---

## 3. (b) Las dos reducciones con salida en unario

«Polinomial» significa polinomial en el tamaño de la **entrada** de la reducción, y ahora la salida se mide en unario. Hay que mirar cuánto ocupa lo que produce.

### 3.1 3-SAT → suma de subconjuntos: **no**

**La construcción (cap. 19, §8).** Para una 3-CNF con $n$ variables y $k$ cláusulas: $2n+2k$ números de $n+k$ dígitos decimales (columna por variable, columna por cláusula, y dos holguras por cláusula con dígitos 1 y 2), y la meta $T$ con $n$ unos seguidos de $k$ cuatros. Para la fórmula del libro, $\varphi=(x_1\lor\lnot x_2\lor x_3)\land(\lnot x_1\lor x_2\lor x_3)$: los diez números $10010,\,10001,\,1001,\,1010,\,111,\,100,\,10,\,20,\,1,\,2$ y la meta $T=11144$.

**En binario** la salida tiene $O((n+k)^2)$ dígitos: es polinomial (cap. 19, teorema 5). **En unario**, el tamaño exacto es

$$N_{\text{un}}\;=\;\frac{10^{\,n+k}-10^{k}}{3}\;+\;\frac{10\,(10^{k}-1)}{9}\;+\;2n+2k+1 .$$

*Demostración.* Se suma $a+1$ por cada número $a$ de la salida y por $T$. La columna de la variable $x_i$ (peso $10^{n+k-i}$) recibe un 1 de $y_i$, un 1 de $z_i$ y un 1 de $T$: total $3\cdot10^{n+k-i}$, y sumando en $i=1,\dots,n$ queda $3\cdot10^k\cdot\frac{10^n-1}9=\frac{10^{n+k}-10^k}3$. La columna de la cláusula $j$ (peso $10^{k-j}$) recibe en total 3 de los literales de la cláusula (tres variables distintas), $1+2=3$ de las holguras y $4$ de $T$: total $10\cdot10^{k-j}$, y sumando en $j=1,\dots,k$ queda $\frac{10(10^k-1)}9$. Quedan los $2n+2k+1$ separadores. $\square$

Se verifica exactamente en 110 fórmulas con $n$ de 3 a 24 (`test_b_formula_exacta_del_tamano_unario`), y para la fórmula del libro da $33\,300+110+11=33\,421$ símbolos contra **99 bits** en binario.

La tabla muestra lo que pasa con fórmulas al azar de $n$ variables y $k=2n$ cláusulas:

| $n$ | $k$ | nº de números | dígitos de $T$ | bits de la salida | símbolos en **unario** | celdas de la tabla sobre la salida $(2n{+}2k)(T{+}1)$ | tabla de verdad $k\cdot2^n$ |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 3 | 6 | 18 | 9 | 301 | $3{,}34\cdot10^{8}$ | $2{,}01\cdot10^{9}$ | 48 |
| 4 | 8 | 24 | 12 | 520 | $3{,}33\cdot10^{11}$ | $2{,}67\cdot10^{12}$ | 128 |
| 5 | 10 | 30 | 15 | 800 | $3{,}33\cdot10^{14}$ | $3{,}33\cdot10^{15}$ | 320 |
| 6 | 12 | 36 | 18 | 1 140 | $3{,}33\cdot10^{17}$ | $4{,}00\cdot10^{18}$ | 768 |
| 8 | 16 | 48 | 24 | 2 000 | $3{,}33\cdot10^{23}$ | $5{,}33\cdot10^{24}$ | 4 096 |
| 10 | 20 | 60 | 30 | 3 100 | $3{,}33\cdot10^{29}$ | $6{,}67\cdot10^{30}$ | 20 480 |
| 12 | 24 | 72 | 36 | 4 436 | $3{,}33\cdot10^{35}$ | $8{,}00\cdot10^{36}$ | 98 304 |
| 16 | 32 | 96 | 48 | 7 828 | $3{,}33\cdot10^{47}$ | $1{,}07\cdot10^{49}$ | 2 097 152 |

![Tamaño de la salida de las dos reducciones](fig-e7-4-tamanos.png)

*Figura 4. Izquierda: 3-SAT → suma de subconjuntos. En binario la salida crece suavemente; en unario, y en las celdas de la tabla que la resolvería, crece con una pendiente de un dígito decimal por cada columna nueva. Derecha: 3-PARTICIÓN → makespan, la salida es la entrada más $q+1$.*

**Teorema B1.** *No existe un polinomio $p$ tal que el tamaño unario de la salida sea $\le p(|\varphi|)$ para toda fórmula $\varphi$.*

*Demostración.* Toma $n=3$ variables y $k$ cláusulas (repetidas si hace falta). Entonces $|\varphi|=O(k)$ aun si los índices de las variables se escribieran en unario (cada literal ocupa a lo sumo $5$ símbolos con tres variables), pero $N_{\text{un}}\ge\frac{10^{k+3}-10^k}3\ge3\cdot10^{k+2}$, que supera a cualquier polinomio en $k$ para $k$ grande. $\square$

(`test_b_ningun_polinomio_acota_la_salida_unaria` lo comprueba para grados $1$ a $6$.) **La reducción no es polinomial en unario.** El culpable es la meta $T$: tiene $n+k$ dígitos, o sea del orden de $10^{n+k}$, y en unario hay que escribir cada unidad.

### 3.2 No es un defecto de la construcción: ninguna reducción puede

Esto es lo que contesta la pregunta de fondo: ¿se podría arreglar la construcción para que la salida en unario sea chica?

**Teorema B2.** *Si existe una reducción de 3-SAT a $\mathrm{SUMA\text{-}DE\text{-}SUBCONJUNTOS}_{\text{un}}$ que corra en tiempo polinomial, entonces P = NP.*

*Demostración.* Sea $g$ esa reducción. Para decidir una fórmula $\varphi$: calcula $g(\varphi)$ (tiempo polinomial, salida de tamaño unario $N$ polinomial en $|\varphi|$) y corre la tabla de la §2.1, que cuesta $\le N^2$. El total es polinomial en $|\varphi|$: 3-SAT $\in\mathrm P$. $\square$

Así que, si P ≠ NP, **toda** reducción de 3-SAT a suma de subconjuntos produce números de tamaño exponencial en la fórmula, sea cual sea la base en que se escriba (en cualquier base $b\ge2$, $T\ge b^{n+k-1}\ge2^{n+k-1}$ si la construcción usa un dígito 1 al frente) y cuales sean los *gadgets*. Es la afirmación del Resumen («tiene que ser así») y el ejercicio 9 del cap. 19, con la dirección contraria: allí una meta $T\le p(|\varphi|)$ da P = NP.

**Lo que sí hace la composición.** Reducción + tabla sí decide 3-SAT, correctamente (`test_b_la_reduccion_sigue_siendo_correcta`: 200 fórmulas de 1 a 3 literales por cláusula, con más de 20 insatisfacibles, entre ellas $(x_1)(\lnot x_1)$). Pero cuesta $(2n+2k)(T+1)\approx10^{n+k}$ celdas, que se multiplica por ≈ 10 con cada cláusula nueva (`test_b_componer_con_la_tabla_cuesta_10_a_la_n_mas_k`) y es astronómicamente peor que probar las $2^n$ asignaciones (última columna de la tabla). La tabla de la §2.1 es polinomial *en el tamaño de la salida*, y la salida es exponencial en el de la fórmula: no hay contradicción con que 3-SAT sea difícil.

### 3.3 3-PARTICIÓN → makespan: **sí**

**La construcción (cap. 23, teorema 4).** Dada una instancia $(a_1,\dots,a_{3q};B)$ de 3-PARTICIÓN: $3q$ tareas de duraciones $t_i=a_i$, $m=q$ máquinas, cota $B$.

**Corrección.** (⇒) Si hay una 3-partición, cada grupo va a una máquina, que carga $B$. (⇐) Si hay una asignación con carga máxima $\le B$, como las cargas suman $\sum a_i=qB$ y son $q$ máquinas, cada una carga exactamente $B$, y los grupos de tareas son una 3-partición. (`test_b_3part_a_makespan_es_correcta` la verifica contra dos oráculos independientes, el backtracking de ternas y la tabla de cargas, en 400 instancias válidas con ~30 % «no».)

**Tamaño unario de la salida.** Con la convención del §Notación,
$$N_{\text{in}}=\sum_i(a_i+1)+(B+1),\qquad N_{\text{out}}=\sum_i(t_i+1)+(m+1)+(B'+1)=\underbrace{\sum_i(a_i+1)+(B+1)}_{N_{\text{in}}}+(q+1),$$
es decir, **$N_{\text{out}}=N_{\text{in}}+q+1$ exacto**. Como cada uno de los $3q$ números ocupa al menos 2 símbolos, $N_{\text{in}}\ge6q+2$, de donde $N_{\text{out}}\le\frac76N_{\text{in}}$. El cálculo es lineal. **La reducción es polinomial en unario**, y la figura 4 (derecha) lo muestra en 300 instancias: todas encima de la recta $N_{\text{out}}=N_{\text{in}}$, muy por debajo de la de pendiente 2 (`test_b_3part_a_makespan_conserva_el_tamano_unario`).

Ejemplo del cap. 23, §8: $a=(6,6,7,7,7,7)$, $B=20$ ⇒ tareas $6,6,7,7,7,7$, $m=2$, cota $20$ (las dos máquinas con $\{6,7,7\}$). Tamaños: $N_{\text{in}}=67$, $N_{\text{out}}=70=67+2+1$ en unario; $30$ y $33$ bits en binario.

**Consecuencia.** Como $(\text{3-PARTICIÓN})_{\text{un}}$ es NP-completo (§2.4) y se reduce en tiempo polinomial a $(\text{MAKESPAN})_{\text{un}}$, este es NP-duro: la misma conclusión de la §2.5, obtenida ahora por reducción.

### 3.4 Lo que separa a las dos reducciones

| | 3-SAT → suma de subconjuntos | 3-PARTICIÓN → makespan |
|---|---|---|
| números que **entran** | ninguno | $\le\mathrm{Max}(I)$ |
| números que **salen** | del orden de $10^{n+k}$ | $\max(\mathrm{Max}(I),\,q)$ |
| tamaño unario de la salida | exponencial en la entrada | $N_{\text{in}}+q+1$ |
| ¿sobrevive al unario? | **No**, y **no puede** (Teorema B2) | **Sí**, y **tiene que** (3-PARTICIÓN es fuerte) |

La reducción a un problema con números *puede* sobrevivir al unario solo si no fabrica números más grandes que un polinomio del tamaño de la entrada. Una reducción que fabrica números exponenciales (3-SAT → suma de subconjuntos) solo puede ir hacia un problema que en unario es fácil. Una que copia los números (3-PARTICIÓN → makespan) es la que prueba que el destino es difícil *aun con números chicos*: Garey y Johnson la llaman transformación pseudopolinomial, y es lo que significa «fuertemente NP-duro».

---

## 4. (c) El FPTAS de la mochila en el modelo unario

Recordatorio (cap. 23, §3): con $n$ objetos que caben solos, $\mu=\varepsilon\,v_{\max}/n$ y $v'_i=\lfloor v_i/\mu\rfloor$, el algoritmo resuelve exacto la mochila con los valores $v'_i$ usando la tabla por valores de la §2 del cap. 23 (de $n(V'+1)$ celdas, con $V'=\sum v'_i$) y devuelve ese conjunto. Teorema 1: valor $\ge(1-\varepsilon)\mathrm{OPT}$. Teorema 2: tiempo $O(n^3/\varepsilon)$.

### 4.1 Sigue siendo un FPTAS

Los teoremas 1 y 2 no hablan de cómo se escriben los números: la garantía $(1-\varepsilon)$ es la misma, y el tiempo $O(n^3/\varepsilon)$ cuenta operaciones sobre enteros de $O(\log(nv_{\max}/\varepsilon)+\log(np_{\max}))$ bits, que en unario son $O(\log N_{\text{un}}+\log(1/\varepsilon))$ bits porque $v_{\max},p_{\max}\le N_{\text{un}}$. Es polinomial en $N_{\text{un}}$ y en $1/\varepsilon$: cumple la definición (`test_c_fptas_sigue_cumpliendo_su_garantia_con_numeros_chicos`: 750 instancias, tres valores de $\varepsilon$, nunca por debajo de $(1-\varepsilon)\mathrm{OPT}$).

### 4.2 Pero deja de hacer falta

La mochila está en $\mathrm P_{\text{un}}$ (§2.3): la tabla exacta por pesos cuesta $n(W+1)\le N^2$, y la tabla exacta por valores del cap. 23, §2 cuesta $n(V+1)\le N^2$ con $V=\sum v_i\le N$. **Hay un algoritmo exacto y polinomial.** Un FPTAS es un algoritmo *que acepta pagar un error para no pagar un exponencial*; si no hay exponencial que evitar, el error se paga para nada. Es el recíproco del resumen del cap. 23: la mochila tiene FPTAS *porque* su dificultad es solo de números grandes, y el FPTAS consiste en achicar los números a propósito; si ya están en unario, ya están chicos.

### 4.3 Peor aún: el redondeo puede agrandar la tabla

**Lema (tabla del FPTAS contra tabla exacta).** Sean $v_1,\dots,v_n$ enteros positivos, $\mu=\varepsilon v_{\max}/n$, $v'_i=\lfloor v_i/\mu\rfloor$, $V=\sum v_i$ y $V'=\sum v'_i$. Entonces
1. si $\mu\ge1$, cada $v'_i\le v_i$ y por tanto $V'\le V$;
2. si $\mu\le1$, cada $v'_i\ge v_i$ y por tanto $V'\ge V$;
3. siempre, $V/\mu-n<V'\le V/\mu$.

*Demostración.* (1) $v'_i\le v_i/\mu\le v_i$. (2) $v_i/\mu\ge v_i$ y $v_i$ es entero, así que $\lfloor v_i/\mu\rfloor\ge v_i$. (3) Sumando $v_i/\mu-1<v'_i\le v_i/\mu$. $\square$

La razón entre las tablas, $\frac{n(V'+1)}{n(V+1)}\approx\frac1\mu=\frac{n}{\varepsilon v_{\max}}$. **El FPTAS solo gana tamaño de tabla si $\varepsilon>\varepsilon^*=n/v_{\max}$.** Para $\varepsilon\le\varepsilon^*$ el «redondeo» *agranda* los valores. Y si todos los valores son $\le n$ (en particular, si los números son realmente chicos), entonces $\varepsilon^*\ge1$ y, como el esquema pide $\varepsilon<1$, **nunca** gana: el FPTAS es siempre una tabla igual o mayor que la exacta.

Una instancia concreta (la de la figura 5: $n=30$ objetos, valores hasta $99$, pesos hasta $100$, $W=698$, $V=1259$, óptimo $1039$, $N_{\text{un}}=3414$, $\varepsilon^*=30/99\approx0{,}303$). La tabla exacta por valores tiene $30\cdot1260=37\,800$ celdas (y la por pesos, $30\cdot699=20\,970$):

| $\varepsilon$ | $\mu=\varepsilon v_{\max}/n$ | celdas del FPTAS | contra la exacta | valor devuelto / óptimo |
|:-:|:-:|:-:|:-:|:-:|
| 1/2 | 1,65 | 22 440 | ×0,59 | 1,0000 |
| 1/4 | 0,825 | 45 360 | ×1,20 | 1,0000 |
| 1/8 | 0,412 | 91 170 | ×2,41 | 1,0000 |
| 1/16 | 0,206 | 182 730 | ×4,83 | 1,0000 |
| 1/64 | 0,052 | 732 150 | ×19,4 | 1,0000 |
| 1/256 | 0,013 | 2 929 620 | ×77,5 | 1,0000 |
| 1/1024 | 0,003 | 11 719 740 | ×310 | 1,0000 |
| 1/2971 $=\frac1{nv_{\max}+1}$ | 0,001 | 34 004 040 | ×900 | 1,0000 |

(En esta instancia el FPTAS encuentra el óptimo con todos los $\varepsilon$ de la tabla, hasta con $\varepsilon=1/2$, que le garantizaba solo $519{,}5$; la garantía es una cota del peor caso, no una predicción.)

![FPTAS contra la tabla exacta](fig-e7-5-fptas.png)

*Figura 5. Celdas de la tabla del FPTAS (rojo) contra la exacta (verde). A la derecha de $\varepsilon^*$ el FPTAS es más caro; la estrella es el $\varepsilon$ del teorema 5.*

Las propiedades 1–3 y las desigualdades de tamaño se comprueban sobre cientos de instancias al azar con `Fraction` (`test_c_eps_chico_el_fptas_no_achica_la_tabla`, `test_c_suma_de_valores_redondeados_entre_V_sobre_mu_menos_n_y_V_sobre_mu`).

### 4.4 El teorema 5 en este modelo

El teorema 5 (Garey–Johnson): si el objetivo es entero y $\mathrm{OPT}\le r(|I|,\mathrm{Max}(I))$, un FPTAS da un algoritmo **exacto pseudopolinomial**: se corre con $\varepsilon=1/(r+1)$. Para la mochila, $\mathrm{OPT}\le n\,v_{\max}$ y basta $\varepsilon=1/(nv_{\max}+1)$. En unario esto da un algoritmo exacto de tiempo $O(n^3(nv_{\max}+1))=O(n^4v_{\max})$, **polinomial en $N_{\text{un}}$** pero peor que la tabla exacta, de $O(n^2v_{\max})$: la estrella de la figura 5, con $\approx900$ veces más celdas (`test_c_teorema_5_corre_al_reves_y_da_el_optimo`).

Lo importante es la dirección general: **en el modelo unario, para un problema con $\mathrm{OPT}$ acotado polinomialmente en $N$ y $\mathrm{Max}$, tener un FPTAS implica estar en P** (teorema 5 y Lema A). Un FPTAS ya no puede dar nada que un algoritmo exacto polinomial no dé. Y recíprocamente, los problemas de la caja 2 (3-PARTICIÓN, makespan con $m$ libre, TSP con 1 y 2) **no tienen FPTAS salvo que P = NP** (corolario 6 del cap. 23), sin cambio alguno al pasar a unario: el corolario ya hablaba de $\mathrm{Max}(I)$, no de la codificación.

### 4.5 Qué queda del FPTAS

* Sigue siendo **correcto** y **polinomial** (§4.1).
* Ya no es **necesario** para tener tiempo polinomial ni para tener exactitud (§4.2).
* Solo queda un **ahorro constante**: para $\varepsilon>\varepsilon^*$ su tabla es ≈ $\mu$ veces menor, a cambio de aceptar un error. Es una decisión de ingeniería (¿cuánta precisión vale cuánta memoria?), no de complejidad: las dos son polinomiales en $N_{\text{un}}$.
* Su razón de ser, la de «achicar números enormes», pertenece al modelo binario. Allí el FPTAS cambia $O(nV)$, exponencial en los bits, por $O(n^3/\varepsilon)$, polinomial.

---

## 5. Síntesis: qué cambia y qué no al pasar a unario

| Problema | En binario | En unario | Qué lo decide |
|---|---|---|---|
| SUMA-DE-SUBCONJUNTOS | NP-completo | **P** | tabla pseudopolinomial; no es fuerte |
| PARTICIÓN | NP-completo | **P** | ídem |
| MOCHILA | NP-completa; FPTAS | **P**; el FPTAS sobra | ídem |
| 3-PARTICIÓN | NP-completo | **NP-completo** | fuertemente NP-completo |
| MAKESPAN ($m$ libre) | NP-duro; PTAS solo con $m$ fijo | **NP-completo** | fuertemente NP-duro |
| TSP con 1 y 2 | NP-completo | **NP-completo** | los números ya eran chicos |
| 3-SAT → suma de subconj. | polinomial | **no polinomial** (y ninguna lo es, salvo P = NP) | el destino es fácil en unario |
| 3-PARTICIÓN → makespan | polinomial | **polinomial** | copia los números |

La lección es la del hilo «Los números deciden» del Resumen: **el tamaño de los números separa dos clases de dificultad**. Los problemas difíciles *solo por sus números* se derrumban a P al escribirlos en unario; los difíciles *aunque sus números sean chicos* no se mueven. El unario es un instrumento de medición: si un problema sigue siendo NP-completo con él, su dificultad es estructural y no aritmética.

---

## 6. Casos de prueba

`python3 test_ejercicio_07.py` corre 33 pruebas, todas con aserciones exactas (enteros y fracciones, nunca flotantes). Cada una respalda una frase de este documento:

| Prueba | Qué respalda |
|---|---|
| `test_unario_nunca_es_mas_corto_que_binario`, `test_unario_es_exponencial_en_los_bits` | §1.1: (H1) y el abismo $k+2$ contra $2^k+1$ |
| `test_a_suma_tabla_igual_a_fuerza_bruta`, `..._certificado_suma_T`, `..._version_de_bits_coincide` | §2.1: la tabla es correcta, el subconjunto que devuelve suma $T$ |
| `test_a_suma_celdas_son_polinomiales_en_unario` | §2.1: celdas $\le N^2$ |
| `test_a_particion_igual_a_fuerza_bruta`, `test_a_particion_suma_impar_es_no` | §2.2 |
| `test_a_mochila_decision_igual_a_fuerza_bruta`, `..._celdas_polinomiales_en_unario`, `..._valores_igual_que_por_pesos` | §2.3 y §4.2: las dos tablas exactas coinciden con la fuerza bruta |
| `test_a_tres_particion_oraculo` | §2.4: el oráculo de ternas acepta las instancias sí y rechaza $(7,7,7,9,9,9)$ con $B=24$ |
| `test_a_makespan_dp_igual_a_fuerza_bruta` | §2.5: la tabla de cargas contra las $m^n$ asignaciones |
| `test_a_makespan_con_dos_maquinas_es_particion` | §2.5: $m=2$, $B=S/2$ es PARTICIÓN |
| `test_a_makespan_m_fijo_estados_acotados_por_B_a_la_m_menos_1` | §2.5: la cota $(B+1)^{m-1}$ |
| `test_a_makespan_m_libre_estados_crecen_exponencialmente` | §2.5 y figura 3: con números $\le12$ y $\le20$, factor $>2$ por máquina |
| `test_a_tsp12_reduccion_correcta`, `test_a_tsp12_unario_es_el_mismo_problema` | §2.6 |
| `test_b_meta_tiene_n_mas_k_digitos`, `test_b_ejemplo_del_libro` | §3.1: la meta, $T=11144$, 33 421 símbolos y 99 bits |
| `test_b_formula_exacta_del_tamano_unario` | §3.1: la fórmula exacta de $N_{\text{un}}$ |
| `test_b_salida_en_unario_es_exponencial` | §3.1: entre $3\cdot10^{n+k-1}$ y $4\cdot10^{n+k-1}$ símbolos, y $O((n+k)^2)$ bits |
| `test_b_ningun_polinomio_acota_la_salida_unaria` | §3.1: Teorema B1, grados 1 a 6 |
| `test_b_la_reduccion_sigue_siendo_correcta` | §3.2: la reducción decide bien en las dos direcciones |
| `test_b_componer_con_la_tabla_cuesta_10_a_la_n_mas_k` | §3.2: factor ≈ 10 por cláusula |
| `test_b_3part_a_makespan_es_correcta` | §3.3: equivalencia, 400 instancias, dos oráculos |
| `test_b_3part_a_makespan_copia_los_numeros`, `..._conserva_el_tamano_unario` | §3.3: $N_{\text{out}}=N_{\text{in}}+q+1$ y $\le2N_{\text{in}}$ |
| `test_c_fptas_sigue_cumpliendo_su_garantia_con_numeros_chicos` | §4.1 |
| `test_c_eps_chico_el_fptas_no_achica_la_tabla` | §4.3: partes 1 y 2 del lema |
| `test_c_suma_de_valores_redondeados_entre_V_sobre_mu_menos_n_y_V_sobre_mu` | §4.3: parte 3 |
| `test_c_teorema_5_corre_al_reves_y_da_el_optimo` | §4.4 |
| `test_c_el_exacto_es_polinomial_en_unario_y_el_fptas_tambien` | §4.1 y §4.2: celdas $\le N^2$ y la cota del FPTAS |

---

## 7. Errores que este ejercicio invita a cometer

1. **«3-PARTICIÓN tiene números, así que en unario es fácil.»** Es fuertemente NP-completo: sigue NP-completo con números chicos. La tabla de PARTICIÓN no se generaliza porque el estado pasa de una carga a $q$ cargas (§2.4).
2. **«Con números chicos el makespan es polinomial.»** Solo con $m$ **fijo**, y con un exponente que crece con $m$. Con $m$ parte de la entrada, no (§2.5, figura 3).
3. **«El TSP con distancias 1 y 2 está en P en unario.»** Sus números ya eran 1 y 2; escribirlos en unario no cambia nada (§2.6).
4. **«Decir que un problema *no* queda en P.»** Nadie lo sabe: los tres difíciles quedan en P *si y solo si* P = NP. Lo correcto es «sigue NP-completo» (§1.4).
5. **«La reducción de 3-SAT a suma de subconjuntos sigue siendo polinomial: solo cambia cómo se escribe.»** Cambia el tamaño de la salida de $O((n+k)^2)$ a $\approx10^{n+k}$. Y si pudiera arreglarse, P = NP (§3.1 y §3.2).
6. **Olvidar que «polinomial» se mide contra el tamaño de la entrada.** La reducción 3-PARTICIÓN → makespan es polinomial en unario *porque su entrada también es unaria*: salida $=$ entrada $+\,q+1$ (§3.3).
7. **«El FPTAS deja de serlo en unario.»** Sigue siéndolo (§4.1); lo que cambia es que ya no es necesario.
8. **«Aproximar nunca cuesta más que resolver exacto.»** Con $\varepsilon\le n/v_{\max}$ el «redondeo» agranda los valores y la tabla del FPTAS es mayor que la exacta (§4.3).
9. **PARTICIÓN con suma impar:** responde no de inmediato; la tabla con $T=\lfloor S/2\rfloor$ daría una respuesta equivocada si se olvida ese caso.
