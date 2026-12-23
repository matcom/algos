# Ejercicio 10 — El laboratorio de cómputo: modelar antes de elegir el algoritmo

> **Enunciado** (Resumen de la Parte III, ejercicios, #10, *modelar*; capítulos 11, 21, 22, 23).
> Un laboratorio de cómputo tiene cuatro servidores iguales y recibe cada noche unos 200 trabajos con su duración estimada. **(a)** Hay que repartirlos para que el último termine lo antes posible. **(b)** Algunas noches hay más trabajo del que cabe en 8 horas por servidor, y se aceptan los trabajos que más beneficio dan sin pasarse; supón primero un solo servidor. **(c)** Un técnico recorre cada mañana los 12 locales donde están los equipos, con los tiempos de caminata entre ellos, y vuelve al inicio. Para cada parte, di qué problema de la Parte III es, qué algoritmo usarías (exacto, con razón o un esquema), qué garantía y qué tiempo tiene, y qué cambia si en lugar de 4 servidores fueran 200, o si en lugar de 12 locales fueran 120.

---

## 0. Resumen de resultados

| | Problema (Parte III) | Algoritmo que usaría | Garantía | Tiempo | Qué cambia al crecer |
|---|---|---|---|---|---|
| **(a)** 4 servidores, ~200 trabajos | **makespan**, $m=4$ (cap. 21 §5–7, cap. 23 §8–10) | **LPT** (las largas primero) y comprobar contra la cota $\lceil T/m\rceil$ | razón $\le \frac43-\frac1{3m}=\mathbf{5/4}$; en 990 de 1 000 noches simuladas el resultado **es** el óptimo, demostrado por la cota | $O(n\log n+nm)$ | $m=200$: con $m$ libre es *fuertemente* NP-duro → sin algoritmo pseudopolinomial ni FPTAS; LPT sigue con $\frac43-\frac1{600}\approx1{,}332$; los esquemas de $m$ fijo se vuelven fuerza bruta |
| **(b)** 1 servidor, 8 h | **mochila 0-1** (cap. 19 §11, cap. 20 §2, cap. 23) | **tabla exacta por pesos** | exacta | $O(nW)=200\cdot481=\mathbf{96\,200}$ celdas (6 ms) | varios servidores = **mochila múltiple** (fuera del libro): fuertemente NP-dura con $m$ libre y **sin FPTAS ni con $m=2$** |
| **(c)** 12 locales | **TSP** (cap. 19 §7, cap. 11 §9, cap. 22) | **Held-Karp** (exacto) | exacta | $O(2^nn^2)=\mathbf{5{,}9\cdot10^{5}}$ pasos (11 ms) | 120 locales: $\approx1{,}9\cdot10^{40}$ pasos, imposible; pasa a **Christofides** (3/2, polinomial) o doble árbol (2), y ya no hay FPTAS ni PTAS (cap. 22 §9) |

**La lección que une las tres partes** (la idea «los números deciden» del Resumen, §3): no se elige el algoritmo por el *nombre* del problema («esto es NP-duro, usemos una aproximación») sino por **sus parámetros**. Con 4 servidores y duraciones de minutos, el makespan se resuelve en la práctica con certificado de optimalidad; la mochila con $W=480$ se resuelve **exacta** y un FPTAS sería *peor*; el TSP con 12 locales se resuelve exacto en milisegundos. Lo que hace que cada uno pase a ser difícil de verdad no es el tamaño de $n$ sino que **$m$ y $n$ dejen de ser constantes** (200 servidores, 120 locales).

**Archivos de esta carpeta.**

| Archivo | Contenido |
|---|---|
| `ejercicio_10.py` | el código: lo del libro sin cambiar (importado o copiado, con su capítulo) y lo propio marcado «NUESTRO» |
| `test_ejercicio_10.py` | 30 casos de prueba; cada uno respalda una afirmación de este texto (§6). Salida en `salida_tests_10.txt` |
| `experimento_10.py` | imprime todos los números que se citan aquí; su salida está en `tablas_10.txt` |
| `figuras_10.py`, `fig-10-1 … fig-10-7 *.png` | las siete figuras |

Para reproducir: `python3 test_ejercicio_10.py && python3 experimento_10.py && python3 figuras_10.py`. Las pruebas usan semillas fijas. `ejercicio_10.py` reutiliza las funciones del capítulo 22 ya validadas en `ejercicio_06.py`; solo `christofides_edmonds` necesita `networkx`.

---

## 1. Cómo se lee el enunciado: supuestos explícitos

Un ejercicio de modelar se equivoca primero en lo que da por supuesto. Estos son los míos:

* **Duraciones y beneficios enteros.** Las duraciones están en minutos enteros, $\ge1$ (si son reales se redondean *hacia arriba*, §3.2). Eso permite cotas enteras y comparar razones con fracciones exactas.
* **«Unos 200 trabajos».** Para los experimentos, $n=200$ trabajos con duraciones de cola larga (lognormal, entre 1 y 120 min, mediana 7 min). Una noche típica suma $T\approx2\,000$ min, es decir, unos 500 min por servidor: **justo alrededor de las 8 h** del inciso (b), lo que hace que «a veces no quepa» sea realista.
* **(b)** capacidad $W=480$ min por servidor; cada trabajo se acepta entero o no se acepta (0-1); el beneficio es entero positivo.
* **(c)** tiempos de caminata **simétricos**. Si no lo fueran (cuestas, sentidos únicos) el problema es el TSP asimétrico, que el libro no trata y queda fuera. Que cumplan la **desigualdad triangular** es una suposición con consecuencias; la discuto en §4.4.
* **«200 servidores».** Con unos 200 trabajos y 200 servidores la lectura literal es trivial (un trabajo por servidor, §2.5); lo interesante es que **$m$ deje de ser constante**. Por eso la analizo de las dos maneras: $n=200$, $m=200$, y $n=5\,000$, $m=200$.
* **Capítulo 11.** No está entre los archivos del resumen. De él solo se usa Held-Karp, cuya recursión, su código y su costo $O(2^nn^2)$ da el capítulo 22, §1.
* **Lo que no está en el libro** va marcado **(fuera del libro)** y se separa de lo demostrado con el libro.

---

## 2. (a) Repartir los trabajos: el makespan

### 2.1 Qué problema es

Es el **balanceo de carga** del capítulo 21, §5: $m$ máquinas idénticas, $n$ tareas con duraciones enteras $t_j$; la *carga* de una máquina es la suma de lo que recibe y el *makespan* es la mayor carga. «Que el último termine lo antes posible» es minimizar el makespan. Con $m=2$ ya es PARTICIÓN (NP-completo, cap. 21 §5), así que es NP-duro. Pero con $m=4$ fijo es **débilmente** NP-duro (cap. 23 §8): tiene tabla pseudopolinomial.

### 2.2 Las herramientas del libro, con los números de $m=4$

| Algoritmo | Garantía | Costo | Con $m=4$ |
|---|---|---|---|
| Graham, en orden de llegada (cap. 21 §5, teorema 3) | $2-\frac1m$ | $O(nm)$ | $7/4$ |
| **LPT** (cap. 21 §6–7, teorema 4) | $\frac43-\frac1{3m}$ | $O(n\log n+nm)$ | **$5/4$** |
| PTAS de Graham (cap. 23 §10–11, teorema 7) | $1+(1-\frac1m)\varepsilon$ | $O(n\log n+nm+k\,m^k)$, $k=m(\lceil1/\varepsilon\rceil-1)$ | ver la tabla de abajo |
| Ramificación con poda (cap. 21 §6, `carga_optima`) | exacto | sin garantía de tiempo | solo $n$ chico |
| Tabla pseudopolinomial (cap. 23 §8) | exacto | $O(T^{m-1})$ celdas | $T\approx1\,970$: $\approx7{,}6\cdot10^{9}$ |
| FPTAS para $m$ fijo (cap. 23 §11, remite al ejercicio 6 y a Sahni 1976) | $1+\varepsilon$ | polinomial en $n$ y $1/\varepsilon$ | existe; el libro no da su cuenta |

El PTAS con $m=4$, contado por el código (`k_largas`):

| $\varepsilon$ | $k$ | asignaciones $4^k$ | cota $1+\frac34\varepsilon$ | ¿mejor que LPT (1,25)? |
|:-:|:-:|:-:|:-:|:-:|
| 1/2 | 4 | $10^{2{,}4}$ | 1,375 | no |
| 1/3 | 8 | $10^{4{,}8}$ | 1,250 | igual |
| 1/4 | 12 | $10^{7{,}2}$ | 1,1875 | sí |
| 1/5 | 16 | $10^{9{,}6}$ | 1,150 | sí |
| 1/10 | 36 | $10^{21{,}7}$ | 1,075 | sí, pero inejecutable |

(El capítulo 23, §10 ya advierte que el esquema solo supera a LPT si $\varepsilon<1/3$.)

### 2.3 Qué usaría: LPT, y comprobar contra una cota

**LPT** da razón $5/4$ con $m=4$, en tiempo despreciable. Pero la garantía es de *peor caso*; lo útil en la práctica es que se puede **certificar** en cada noche lo bien que quedó, sin calcular el óptimo.

**Cota inferior.** Por el capítulo 21, §5, $\mathrm{OPT}\ge\max_jt_j$ y $\mathrm{OPT}\ge T/m$. Como las duraciones son enteras, el makespan también lo es, y entonces
$$\mathrm{OPT}\;\ge\;\mathrm{LB}:=\max\Bigl(\max_jt_j,\ \Bigl\lceil \tfrac Tm\Bigr\rceil\Bigr).$$
Consecuencia inmediata, para *cualquier* reparto de makespan $L$:

1. **Certificado de optimalidad.** Si $L=\mathrm{LB}$, entonces $L\le\mathrm{OPT}\le L$ y el reparto es **óptimo**.
2. **Razón certificada.** $L/\mathrm{OPT}\le L/\mathrm{LB}$, y $L-\mathrm{OPT}\le L-\mathrm{LB}$.

Son las dos propiedades que usa la demostración del capítulo 21 (la cota decide la razón), aplicadas *después* de correr el algoritmo.

**Una noche concreta** (semilla 10): $n=200$, $T=1\,970$, mayor tarea 71, $T/m=492{,}5$, así que $\mathrm{LB}=\lceil492{,}5\rceil=493$.

* LPT termina en **493** con cargas $[493,\,493,\,492,\,492]$: igual a la cota, luego **óptimo** (certificado).
* Graham en el orden de llegada termina en 499: razón certificada $\le 499/493\approx1{,}012$.

![Una noche y la garantía](fig-10-2-noche.png)

*Figura 2. Izquierda: las cuatro cargas de esa noche con las dos reglas y la cota inferior. Derecha: dónde queda lo medido contra las garantías de $m=4$.*

**1 000 noches** (semilla 10): la diferencia $L_{\mathrm{LPT}}-\mathrm{LB}$ vale **0 en 990 noches** (óptimo certificado) y **1 en las otras 10**; en esas, $\mathrm{OPT}\in\{\mathrm{LB},\mathrm{LB}+1\}$. La peor razón certificada de todas es $1{,}0022$, lejos de $1{,}25$ (`test_a_lpt_certifica_su_propio_optimo_en_la_noche`). Es un resultado empírico sobre *esta* distribución de duraciones, no un teorema; la garantía que vale siempre es la de $5/4$.

### 2.4 La garantía $5/4$ no es teórica: la entrada que la alcanza

LPT con $m=4$ puede pagar exactamente $5/4$. Tareas $\{7,7,6,6,5,5,4,4,4\}$ ($2m+1=9$ tareas, $T=48=3m^2$):

* **LPT.** Las cuatro mayores, $7,7,6,6$, van una a cada servidor. Las siguientes $5,5$ van a los dos servidores de carga 6 ($\to11,11$), y $4,4$ a los dos de carga 7 ($\to11,11$). Quedan las cuatro cargas en 11 y la última tarea, 4, lleva a una a **15**.
* **Óptimo.** $\{7,5\},\{7,5\},\{6,6\},\{4,4,4\}$: cargas $12,12,12,12$. Como $T/m=12$, no se puede menos: $\mathrm{OPT}=12$.

Razón: $15/12=5/4=\frac43-\frac1{12}$, exactamente el teorema 4.

![Gantt de la entrada de peor caso](fig-10-1-gantt.png)

*Figura 1. A la izquierda LPT (15), a la derecha el óptimo (12), sobre la misma entrada.*

La familia general $\{2m-1,2m-1,\dots,m+1,m+1,m,m,m\}$ funciona para todo $m$: `reparto_optimo_peor_lpt` construye explícitamente un reparto de makespan $3m=T/m$ (parejas $(x,\,3m-x)$ y una máquina con los tres $m$) y `test_a_la_familia_de_peor_caso_es_justa_hasta_m_40` comprueba LPT $=4m-1$ para $m=2,\dots,40$. (Para $m$ general no demuestro el recorrido de LPT a mano; está verificado por ejecución hasta 40 y a mano para $m=4$.) Es la entrada que pide el ejercicio 1 del capítulo 21 para $m=3$.

### 2.5 Qué cambia con 200 servidores

Cambia **la clase del problema**, no solo el tamaño.

**(i) Si $n\le m$ no hay nada que decidir.** Con un servidor por trabajo, $\mathrm{OPT}=\max_jt_j$ (`test_a_con_n_menor_o_igual_que_m_es_trivial`). En la noche de 200 trabajos con 200 servidores, LPT da 106 = la mayor tarea. Esta es la lectura literal del enunciado, y vale la pena notarla: con tantos servidores como trabajos *no hace falta ningún algoritmo*.

**(ii) El problema que importa es $m$ grande con $n\gg m$** (o $n\approx3m$). Ahí:

* **Es fuertemente NP-duro** (cap. 23, teorema 4): la reducción de 3-PARTICIÓN usa $3q$ tareas y $m=q$ máquinas **con los mismos números**. Con $m=200$ esas instancias duras tienen $n=600$ trabajos; `test_a_reduccion_de_3_particion_en_los_dos_sentidos` comprueba la equivalencia en ambos sentidos contra un oráculo de 3-partición independiente.
* **Por el teorema 3 y el corolario 6 del capítulo 23**: si P ≠ NP no hay algoritmo pseudopolinomial ni FPTAS. El corolario aplica porque $\mathrm{OPT}\le\sum t_j\le n\cdot\mathrm{Max}(I)$. La tabla $O(T^{m-1})$ del §2.2 ya era inutilizable con $m=4$ ($7{,}6\cdot10^9$ celdas); con $m=200$ ni existe como idea.
* **El PTAS de $m$ fijo degenera.** Con $k=\min(n,m(q-1))$: para $m=200$, $n=200$, ya con $\varepsilon=1/2$ es $k=\min(200,\,200\cdot1)=200$: **prueba por fuerza bruta todas las tareas**, $200^{200}=10^{460{,}2}$ asignaciones. Es lo que muestra la figura 3.

![Costo del PTAS](fig-10-3-ptas.png)

*Figura 3. Asignaciones que prueba el PTAS del capítulo 23, §10. Con $m=4$ crece como $4^{4(q-1)}$ y es usable hasta $\varepsilon\approx1/5$; con $m=200$ ya es fuerza bruta desde $\varepsilon=1/2$.*

* **Lo que sí queda.** LPT, ahora con garantía $\frac43-\frac1{600}\approx1{,}3317$ (y Graham, $2-\frac1{200}=1{,}995$): polinomial, $O(n\log n+nm)$. En una instancia de 5 000 trabajos y 200 servidores (semilla 8), LPT da 249, igual a la cota inferior: óptimo certificado. Y con $m$ libre existe un PTAS (Hochbaum y Shmoys, 1987, de tiempo $O((n/\varepsilon)^{1/\varepsilon^2})$, citado en el cap. 23 §11 **sin demostrar**): es el mejor tipo de garantía posible si P ≠ NP (cap. 23 §12), pero no es algo que se ejecute.

**Resumen de (a).** Con $m=4$: LPT con certificado (el libro tiene incluso un FPTAS para $m$ fijo). Con $m=200$: sigue LPT, pero el problema pasó de «tiene FPTAS» a «solo PTAS» en la tabla del mapa de la Parte III (cap. 23 §12), y lo exacto deja de ser viable en el peor caso.

---

## 3. (b) Aceptar los trabajos de más beneficio sin pasarse: la mochila

### 3.1 Qué problema es

Cada trabajo $i$ tiene **peso** $p_i$ = duración (min) y **valor** $v_i$ = beneficio; la **capacidad** es $W=480$ min; se acepta entero o no. Maximizar $\sum_{i\in S}v_i$ con $\sum_{i\in S}p_i\le W$ es la **mochila 0-1** del capítulo 20, §2: NP-completa (cap. 19 §11) pero **no fuertemente** (cap. 23 §7): tiene tabla pseudopolinomial.

### 3.2 Qué usaría: la tabla exacta por pesos

La tabla por pesos (cap. 20 §2) guarda, para cada capacidad $c\le W$, el mejor valor con los primeros $i$ objetos:
$$M_i(c)=\max\bigl(M_{i-1}(c),\ M_{i-1}(c-p_i)+v_i\bigr)\quad(c\ge p_i),\qquad M_0\equiv0 .$$
Es correcta por inducción sobre $i$: o el objeto $i$ no está en la mejor elección (primer término), o está y el resto es la mejor elección de los $i-1$ anteriores con capacidad $c-p_i$ (segundo). Costo: $n(W+1)$ celdas.

**Con los números de esta noche** (semilla 11; 2 124 min de trabajo contra 480 disponibles; beneficio total 2 714):

| Método | Garantía | Celdas | Tiempo (esta máquina) | Valor |
|---|:-:|:-:|:-:|:-:|
| **tabla por pesos** (cap. 20) | exacta | **96 200** | 6 ms | 889 |
| tabla por valores (cap. 23 §2) | exacta | 543 000 | 40 ms | 889 |
| FPTAS $\varepsilon=1/2$ (cap. 23 §3–5) | $\ge1/2$ | 2 628 600 | 0,27 s | 889 |
| FPTAS $\varepsilon=1/10$ | $\ge9/10$ | 13 220 000 | 1,2 s | 889 |
| FPTAS $\varepsilon=1/100$ | $\ge99/100$ | 132 370 200 | — | — |
| fuerza bruta | exacta | $2^{200}\approx1{,}6\cdot10^{60}$ subconjuntos | — | — |

![Celdas por método](fig-10-4-mochila.png)

*Figura 4. Celdas de cada tabla en la misma noche (escala logarítmica). La más barata es la exacta por pesos.*

Las celdas son deterministas (`test_b_cuantas_celdas_cuesta_cada_tabla`); los tiempos son de esta máquina. **El FPTAS cuesta de 27 a 1 400 veces más celdas que la tabla exacta**, y no gana nada porque ya es exacto en este caso. La razón es la de «los números deciden» (Resumen §3): el FPTAS existe para *achicar números grandes* pagando un error; aquí los pesos ya son chicos (minutos, $W=480$) y no hay nada que achicar.

**Cuándo sí haría falta el FPTAS.** Cuando $W$ no sea chico y los beneficios tampoco: si las duraciones estuvieran en milisegundos, $W=2{,}88\cdot10^7$ y la tabla por pesos tendría $5{,}8\cdot10^{9}$ celdas; con beneficios chicos serviría la tabla por valores; solo con ambos grandes el FPTAS es lo que queda. En segundos ($W=28\,800$) la tabla por pesos aún cuesta $5{,}8\cdot10^6$ celdas, que es barato.

**Duraciones reales.** Si las estimaciones no son enteras, se discretiza con **techo** en las duraciones y **piso** en la capacidad: todo conjunto factible para la instancia entera lo es para la real, porque $\sum\lceil x_i\rceil\le\lfloor W\rfloor\Rightarrow\sum x_i\le W$ (`test_b_discretizar_las_duraciones_hacia_arriba_conserva_la_factibilidad`). Se pierde algo de optimalidad, nunca factibilidad.

### 3.3 La trampa: «los de más beneficio» no es un algoritmo

Leído como goloso (ordenar por beneficio por minuto y aceptar cada uno que quepa), **no tiene razón de aproximación**: con $W$ cualquiera y dos trabajos $(p=1,v=2)$ y $(p=W,v=W)$, el goloso acepta el primero (densidad 2), el segundo ya no cabe, y obtiene $2$ contra $\mathrm{OPT}=W$: razón $W/2$, sin cota (`test_b_el_codicioso_por_densidad_no_tiene_razon`, con $W=10,480,10\,000$). En las 1 000 noches simuladas el goloso queda por debajo del óptimo en 115 y nunca por debajo del 99,43 %, pero eso es una propiedad de *esos datos*. Como la tabla exacta es barata, no hay razón para correr el riesgo.

### 3.4 Qué cambia con varios servidores (fuera del libro)

Con $m$ servidores de capacidad 480 cada uno, es la **mochila múltiple** (MKP): cada trabajo va a un servidor o se rechaza. **No está en la Parte III**, pero se puede razonar con sus herramientas:

**Proposición 1.** La MKP con $m$ parte de la entrada es fuertemente NP-dura; por tanto, si P ≠ NP no tiene algoritmo pseudopolinomial ni FPTAS.

*Demostración.* Dada una instancia de 3-PARTICIÓN $a_1,\dots,a_{3q}$, $B$ (cap. 23 §8), tomamos $3q$ trabajos con duración y beneficio $a_i$ y $q$ servidores de capacidad $B$. Como $\sum a_i=qB$, el valor máximo posible es $qB$, y se alcanza si y solo si todos los trabajos entran, es decir, si y solo si hay una 3-partición. La construcción no agranda los números, así que la MKP restringida a números polinomiales es NP-dura. El teorema 3 y el corolario 6 del capítulo 23 dan lo demás (el valor es $\le\sum v_i\le n\,\mathrm{Max}$). $\square$ (`test_b_mochila_multiple_fuertemente_np_dura_por_3_particion`, con $q=2,3$ y los dos sentidos.)

**Proposición 2.** Si P ≠ NP, la MKP **no tiene FPTAS ni siquiera con $m=2$ servidores** (y, con el mismo argumento, con ningún $m\ge2$ fijo).

*Demostración.* Para $m$ fijo no hay 3-PARTICIÓN, pero sí PARTICIÓN. Dados $a_1,\dots,a_n$ con $\sum a_i=2S$, construimos $n$ trabajos de duración $a_i$ y $m-2$ «rellenos» de duración $S$, todos con **beneficio 1**, y $m$ servidores de capacidad $S$. Se pueden aceptar los $N=n+m-2$ trabajos si y solo si hay partición: un relleno ocupa un servidor entero, así que los $a_i$ tienen que repartirse en los dos servidores restantes, cada uno con suma exactamente $S$. Si hubiera un FPTAS, con $\varepsilon=1/(N+1)$ devolvería un valor $>\mathrm{OPT}-\mathrm{OPT}/(N+1)>\mathrm{OPT}-1$, que por ser entero es $\mathrm{OPT}$ (el argumento del teorema 5 del cap. 23, con $\mathrm{OPT}\le N$); el tiempo sería polinomial en $N$ y en $N+1$. Decidiríamos PARTICIÓN en tiempo polinomial. $\square$ (`test_b_mochila_multiple_sin_fptas_ni_con_m_fijo`, con $m=2,3,4$ y casos con y sin partición.)

Un contraste que vale la pena ver: **el makespan con $m$ fijo sí tiene FPTAS** (cap. 23 §12), pero la **MKP con $m=2$ no**. Dos problemas parecidos, uno de «cuánto tarda el último» y otro de «cuánto beneficio entra», caen en clases distintas del mapa.

**Lo que sí existe en la literatura** (fuera del libro): PTAS para la MKP con capacidades iguales (Kellerer) y con capacidades arbitrarias (Chekuri y Khanna), de costo enorme en la práctica. Con la misma idea de tabla, el exacto es pseudopolinomial **para $m$ fijo**, $O(nW^m)$ celdas (la carga de cada servidor); con $m=4$ y $W=480$ son $200\cdot481^4\approx1{,}1\cdot10^{13}$ celdas, inviable. Lo que haría yo con 4 servidores: la heurística de **mochilas sucesivas** (mochila exacta para el servidor 1, quitar lo elegido, repetir; es factible y cuesta $m$ tablas de $O(nW)$) como solución inicial, y ramificación con poda (cap. 20) si hace falta cerrar el hueco. **No hay garantía demostrada** para esa heurística en el libro: en 300 instancias pequeñas dejó de ser óptima 62 veces, con peor fracción $0{,}636$ del óptimo (`tablas_10.txt`). Con 200 servidores el panorama es el de la Proposición 1: solo heurísticas y PTAS teóricos.

---

## 4. (c) El recorrido del técnico: el viajante

### 4.1 Qué problema es

Locales = ciudades, tiempos de caminata = distancias, recorrido cerrado que visita cada local una vez: el **TSP** (cap. 19 §7 demuestra que es NP-completo, incluso con distancias 1 y 2; cap. 22 lo aproxima). Es **fuertemente NP-duro**, porque lo es con distancias 1 y 2 (cap. 23 §7).

### 4.2 Con 12 locales: exacto, Held-Karp

Held-Karp (cap. 11 §9; cap. 22 §1 da el código) resuelve el TSP en $O(2^nn^2)$:

* **Con $n=12$:** $2^{12}\cdot12^2=589\,824$ pasos. La alternativa de fuerza bruta recorrería $11!=39\,916\,800$ permutaciones (68 veces más). En una instancia al azar (semilla 21) Held-Karp tarda **11 ms** y devuelve el recorrido óptimo, **39,99 min**.
* `test_c_held_karp_igual_fuerza_bruta` lo compara con las $(n-1)!$ permutaciones en 150 instancias de $n\le8$, y `test_c_la_reconstruccion_de_held_karp_es_un_recorrido_optimo` comprueba que el recorrido reconstruido cuesta lo que dice.

![Doce locales](fig-10-5-doce-locales.png)

*Figura 5. Los 12 locales de la semilla 21. En gris, el árbol mínimo (cuyo peso, 30,07, es cota inferior del óptimo, lema 2). Doble árbol: 48,74 min; Christofides: 42,87 min; óptimo: 39,99 min.*

**¿Para qué aproximar con 12 locales?** Para nada: las garantías solo importan cuando lo exacto no entra. Pero sirve para **medir** las garantías contra el óptimo real. En 20 mapas de 12 locales (semilla 20), el doble árbol quedó como mucho a $1{,}407$ del óptimo (media $1{,}218$, garantía 2) y Christofides a $1{,}158$ (media $1{,}079$, garantía $3/2$) (`test_c_cotas_del_cap_22_con_12_locales` comprueba además lema 2, teorema 3 y teorema 5 en cada mapa).

### 4.3 Con 120 locales: Held-Karp es imposible

* **Cuenta:** $2^{120}\cdot120^2\approx\mathbf{1{,}9\cdot10^{40}}$ pasos: $3\cdot10^{34}$ veces los de 12 locales. A $10^9$ pasos por segundo son $6\cdot10^{23}$ años. La tabla ocuparía $2^{119}\cdot120\approx8\cdot10^{37}$ celdas (`test_c_cuenta_de_operaciones_12_contra_120`).
* **Ni exacto ni esquema:** el TSP métrico es NP-duro con distancias 1 y 2 (fuertemente), así que no tiene FPTAS (cap. 23, corolario 6, con $\mathrm{OPT}\le n\,\mathrm{Max}$), y tampoco PTAS: aproximar con razón menor que $123/122$ es NP-duro (cap. 22 §9). Lo mejor demostrado es $3/2$ menos una constante diminuta ($10^{-36}$; cap. 22 §9).
* **Lo que usaría:**

| Algoritmo | Garantía | Tiempo |
|---|:-:|---|
| doble árbol (cap. 22 §4, teorema 3) | 2 | $O(n^2)$ |
| **Christofides** (cap. 22 §7–8, teorema 5) | **3/2** | polinomial: depende del emparejamiento perfecto mínimo de Edmonds (cap. 22 §7) |

El código del libro resuelve el emparejamiento con una DP **exponencial**, $O(2^{|I|}|I|)$, «suficiente con $|I|\le8$». En el mapa de 120 locales el árbol mínimo tiene **50 vértices de grado impar**: $2^{50}$ es inviable. Por eso `christofides_edmonds` usa el emparejamiento de Edmonds de `networkx` (**nuestro**, no del libro); `test_c_emparejamiento_de_edmonds_coincide_con_la_dp_del_libro` comprueba, en 40 mapas de 6 a 12 locales, que da **el mismo peso mínimo** que la DP del capítulo 22 y los mismos vértices.

**Un certificado sin óptimo.** No se puede calcular $\mathrm{OPT}$ con 120 locales, pero **sí sus cotas inferiores**: por el lema 2 del cap. 22, $\mathrm{OPT}\ge w(T)$, y por el lema 4, $\mathrm{OPT}\ge2\,w(M)$. Entonces cada recorrido trae una razón certificada
$$\frac{\text{costo}}{\mathrm{OPT}}\;\le\;\frac{\text{costo}}{\max\bigl(w(T),\,2w(M)\bigr)} .$$
Con el mapa de 120 locales (semilla 23): $w(T)=90{,}83$, $w(M)=30{,}69$, cota $=\max(90{,}83;\,61{,}38)=90{,}83$.

| Recorrido | Costo (min) | Razón certificada | Garantía del libro |
|---|:-:|:-:|:-:|
| doble árbol | 141,60 | $\le1{,}559$ | 2 |
| Christofides (Edmonds) | 115,33 | $\le1{,}270$ | 3/2 |
| Christofides + 2-opt **(fuera del libro)** | 106,10 | $\le1{,}168$ | ninguna propia |

![Ciento veinte locales](fig-10-6-ciento-veinte-locales.png)

*Figura 6. Los tres recorridos sobre 120 locales (semilla 23). Los números son cotas **superiores** de la razón verdadera, no la razón: el óptimo está entre 90,83 y 106,10.*

El 2-opt (invertir un tramo mientras acorte el recorrido) no tiene garantía de peor caso en el libro; se usa aquí porque mejora cualquier recorrido de partida y su resultado se certifica igual contra la misma cota (`test_c_ciento_veinte_locales_con_certificado_a_posteriori` comprueba, además, $\mathrm{costo}\le2w(T)$ para el doble árbol y $\mathrm{costo}\le w(T)+w(M)$ para Christofides).

![Escala del TSP](fig-10-7-escala.png)

*Figura 7. Operaciones contra $n$: lo exacto cruza «una hora» antes de $n=30$; los polinomiales casi no se mueven entre 12 y 120.*

### 4.4 ¿Es métrica una tabla de caminatas?

Las garantías 2 y 3/2 **necesitan la desigualdad triangular**. Un tiempo de caminata medido directamente entre dos locales puede violarla (una cuesta: ir de A a C cuesta 14, pero A→B→C cuesta $5+5$). Tres casos:

* **Si la tabla es el camino más corto entre cada par** (el tiempo real de ir de uno a otro por la ruta más corta), es métrica y todo lo anterior vale.
* **Si no lo es, se toma el cierre** $d^*$ (Floyd-Warshall, ejercicio 6 del Resumen): es métrica y $d^*\le d$ (`test_c_los_tiempos_de_caminata_reales_pueden_no_ser_metricos_y_el_cierre_lo_arregla`, con una tabla de 5 locales). El recorrido sobre $d^*$ puede **pasar dos veces por un local**; para un técnico que camina, esto es un paseo cerrado válido, y el ejercicio 6(c) demuestra que Christofides con $d^*$ da razón $3/2$ **contra el paseo cerrado más barato que visita todo**.
* **Si se exigiera visitar cada local exactamente una vez con tiempos arbitrarios**, el teorema 1 del capítulo 22 dice que no hay *ninguna* razón constante si P ≠ NP (`test_c_sin_desigualdad_triangular_no_hay_razon_constante` reproduce la construcción con Petersen y el cubo: el óptimo es 21 $>2n=20$ en uno y 8 en el otro).

---

## 5. Qué cambia, en una tabla

| Parte | De… | A… | Clase del problema | Mejor garantía | Exacto |
|---|---|---|---|---|---|
| (a) | $m=4$ | $m=200$ | makespan, $m$ fijo (débilmente NP-duro) → $m$ libre (**fuertemente**) | FPTAS → solo PTAS | inviable en el peor caso; LPT $\frac43-\frac1{600}$ |
| (b) | 1 servidor | $m=4$, 200 | mochila (**FPTAS**, tabla pseudopolinomial) → mochila múltiple (**sin FPTAS ni con $m=2$**) | FPTAS → PTAS (fuera del libro) | $O(nW)$ → $O(nW^m)$ |
| (c) | $n=12$ | $n=120$ | TSP: exacto en $2^nn^2$ → *fuertemente* NP-duro, métrico | exacto → **3/2** (ni FPTAS ni PTAS) | $5{,}9\cdot10^5$ → $1{,}9\cdot10^{40}$ pasos |

---

## 6. Casos de prueba

`python3 test_ejercicio_10.py` corre 30 pruebas (≈ 7 s), con semillas fijas y comparaciones exactas con `Fraction` donde hay razones.

| Prueba | Qué respalda |
|---|---|
| `test_a_graham_y_lpt_cumplen_su_razon_contra_el_oraculo` | §2.2: teoremas 3 y 4 del cap. 21 en 1 500 instancias, contra el óptimo exacto |
| `test_a_lpt_alcanza_exactamente_4_3_menos_1_3m` | §2.4: la entrada $\{7,7,6,6,5,5,4,4,4\}$ y las de $m=2..6$ (con el oráculo exacto) |
| `test_a_la_familia_de_peor_caso_es_justa_hasta_m_40` | §2.4: reparto explícito de makespan $3m$ y LPT $=4m-1$ para $m=2..40$ |
| `test_a_cota_inferior_es_cota` | §2.3: $\mathrm{LB}\le\mathrm{OPT}$ |
| `test_a_lpt_certifica_su_propio_optimo_en_la_noche` | §2.3: 990 de 1 000 noches con LPT $=$ LB; las otras 10 a una unidad; peor razón $<1{,}01$ |
| `test_a_ptas_cumple_su_cota` | §2.2: teorema 7 del cap. 23 con $\varepsilon=1/2,1/3,1/4$ |
| `test_a_costo_del_ptas_con_m_4_y_con_m_200` | §2.2 y §2.5: la tabla de $k$ y $4^k$; $k=200$ con $m=200$ |
| `test_a_el_ptas_solo_supera_a_lpt_con_eps_menor_que_un_tercio` | §2.2: $1{,}375$ / $1{,}25$ / $1{,}1875$ |
| `test_a_con_n_menor_o_igual_que_m_es_trivial` | §2.5(i): $\mathrm{OPT}=\max t_j$ |
| `test_a_reduccion_de_3_particion_en_los_dos_sentidos` | §2.5(ii): teorema 4 del cap. 23 contra un oráculo independiente |
| `test_a_con_m_200_lpt_sigue_siendo_casi_optimo_en_la_practica` | §2.5: 5 000 trabajos, 200 servidores |
| `test_b_tabla_por_pesos_igual_fuerza_bruta` | §3.2: la recurrencia y la reconstrucción, 800 instancias |
| `test_b_dos_tablas_exactas_coinciden_en_la_noche_de_200` | §3.2: tabla por pesos (nuestra) y por valores (cap. 23) dan el mismo óptimo |
| `test_b_cuantas_celdas_cuesta_cada_tabla` | §3.2: 96 200 / 543 000 / 2 628 600 / 13 220 000 / 132 370 200 |
| `test_b_fptas_cumple_1_menos_eps_pero_no_hace_falta` | §3.2: el FPTAS cumple $(1-\varepsilon)\mathrm{OPT}$ |
| `test_b_el_codicioso_por_densidad_no_tiene_razon` | §3.3: razón $W/2$ |
| `test_b_el_codicioso_nunca_supera_a_la_tabla_y_a_veces_pierde` | §3.3 |
| `test_b_discretizar_las_duraciones_hacia_arriba_conserva_la_factibilidad` | §3.2 |
| `test_b_mochila_multiple_fuertemente_np_dura_por_3_particion` | §3.4, proposición 1 |
| `test_b_mochila_multiple_sin_fptas_ni_con_m_fijo` | §3.4, proposición 2 |
| `test_b_mochilas_sucesivas_es_factible_y_nunca_pasa_del_optimo` | §3.4: la heurística es factible y $\le\mathrm{OPT}$ |
| `test_c_held_karp_igual_fuerza_bruta` | §4.2 |
| `test_c_la_reconstruccion_de_held_karp_es_un_recorrido_optimo` | §4.2 |
| `test_c_cotas_del_cap_22_con_12_locales` | §4.2: lema 2, teorema 3, teorema 5 contra Held-Karp |
| `test_c_cuenta_de_operaciones_12_contra_120` | §4.3: $589\,824$, $1{,}9\cdot10^{40}$, $6\cdot10^{23}$ años |
| `test_c_held_karp_12_locales_corre_en_segundos` | §4.2 |
| `test_c_emparejamiento_de_edmonds_coincide_con_la_dp_del_libro` | §4.3: el emparejamiento nuevo es el mismo del libro |
| `test_c_ciento_veinte_locales_con_certificado_a_posteriori` | §4.3: cotas $w(T)$, $2w(M)$ y razones certificadas |
| `test_c_los_tiempos_de_caminata_reales_pueden_no_ser_metricos_y_el_cierre_lo_arregla` | §4.4 |
| `test_c_sin_desigualdad_triangular_no_hay_razon_constante` | §4.4: teorema 1 del cap. 22 |

---

## 7. Errores que este ejercicio invita a cometer

1. **Decir «es NP-duro, uso una aproximación» sin mirar los parámetros.** Con $m=4$, $n=200$ minutos, $W=480$ y 12 locales, las tres partes se resuelven *exactas* o con certificado de optimalidad (§2.3, §3.2, §4.2).
2. **Elegir el FPTAS de la mochila porque «es lo que se usa para la mochila».** Con $W=480$ cuesta de 27 a 1 400 veces más que la tabla exacta (§3.2).
3. **Leer «los que más beneficio dan» como un goloso** y no ver que no tiene razón (§3.3).
4. **Tratar los 200 servidores como «lo mismo con más»**: cambia la clase (fuertemente NP-duro, sin FPTAS) y el PTAS de $m$ fijo se vuelve fuerza bruta desde $\varepsilon=1/2$ (§2.5).
5. **No ver que con $n\le m$ no hay problema** (§2.5(i)).
6. **Aplicar Christofides a una tabla de caminatas sin comprobar la desigualdad triangular**, o exigir «una vez por local» con tiempos arbitrarios y esperar $3/2$ (§4.4).
7. **Usar la DP de emparejamiento del libro con 120 locales:** con 50 vértices impares son $2^{50}$ subconjuntos; la polinomialidad de Christofides depende de Edmonds (§4.3).
8. **Presentar la razón certificada como la razón real.** Es una cota superior, porque la cota inferior del óptimo puede estar floja (§4.3, figura 6).
9. **Confundir el empírico con el teorema**: «LPT es óptimo en el 99 % de las noches» es una medición sobre *esas* duraciones; la garantía que no se rompe es $5/4$, y existe una entrada que la alcanza (§2.3, §2.4).
