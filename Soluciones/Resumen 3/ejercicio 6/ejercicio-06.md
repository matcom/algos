# Ejercicio 6 — «$d^*$ es métrica, luego Christofides da 3/2»: la entrada que lo rompe

> **Enunciado** (Resumen de la Parte III, ejercicios, #6, *entrada que rompe*; capítulos 19 y 22).
> Un compañero propone una aproximación para el TSP con distancias simétricas arbitrarias: reemplazar cada $d(u,v)$ por $d^*(u,v)$, el costo del camino más corto de $u$ a $v$, correr Christofides con $d^*$, y devolver el recorrido que sale. Dice que, como $d^*$ es métrica, la razón es $3/2$.
> **(a)** Demuestra que $d^*$ es métrica. **(b)** Su afirmación contradiría el teorema 1 del capítulo 22 si P ≠ NP. Encuentra el paso de su argumento que falla. Después construye una entrada de cuatro ciudades y una ejecución de Christofides con $d^*$ (un árbol mínimo, un emparejamiento mínimo y un circuito euleriano entre los que el algoritmo permite elegir cuando hay empates) cuyo recorrido, medido con $d$, cueste más que $3/2$ del óptimo. **(c)** Si se permite pasar más de una vez por una ciudad, y se quiere el paseo cerrado más barato que visite todas, demuestra que la propuesta sí da razón $3/2$. ¿Qué tiene que ver esto con los atajos del capítulo 22, §4?

**Notación.** Un **recorrido** visita cada ciudad exactamente una vez y vuelve al inicio (cap. 19, §7). Un **paseo** es una sucesión de ciudades $w_0,w_1,\dots,w_m$ que puede repetir ciudades y tramos; es **cerrado** si $w_m=w_0$. Para un recorrido $R$ escribimos $c(R)$ para su costo con $d$ y $c^*(R)$ para su costo con $d^*$; $\mathrm{OPT}$ y $\mathrm{OPT}^*$ son el costo del mejor recorrido con $d$ y con $d^*$. Las distancias son enteros positivos (cap. 19, §7), y «métrica» es lo que el cap. 22, §1 dice: simétrica y con desigualdad triangular.

---

## 0. Resumen de resultados

| | Pregunta | Respuesta |
|:-:|---|---|
| (a) | ¿$d^*$ es métrica? | **Sí.** Simétrica (se invierte el paseo), triangular (se concatenan dos paseos) y positiva. Además $d^*\le d$, con igualdad exactamente cuando $d$ ya es métrica (§1). |
| (b) | ¿Qué paso falla? | De «$c^*(R)\le\frac32\mathrm{OPT}^*$» no se sigue «$c(R)\le\frac32\mathrm{OPT}$». Hacen falta dos desigualdades: $\mathrm{OPT}^*\le\mathrm{OPT}$ (**vale**) y $c(R)\le c^*(R)$ (**es falsa**: como $d^*\le d$, vale la contraria, $c(R)\ge c^*(R)$). La garantía habla de lo que el recorrido costaría con $d^*$; el recorrido se paga con $d$ (§2). |
| (b) | Contraejemplo | $K_4$ con $d=1$ en cinco pares y $d(2,3)=10$. Óptimo: **4**. Christofides con $d^*$, con el árbol $2\!-\!0\!-\!1\!-\!3$, devuelve $(2,0,1,3)$: cuesta $5\le6$ con $d^*$ y **13** con $d$, razón $13/4>3/2$. Con $d(2,3)=M$ la razón es $(M+3)/4$: **no tiene cota** (§3). |
| (b) | ¿Depende de los empates? | **No.** La entrada $(10,10,10,11,11,100)$ de la §3.4 tiene árbol, emparejamiento y circuito únicos, y da $130$ contra un óptimo de $42$. |
| (c) | Con paseos cerrados | **Sí da $3/2$**: el mejor paseo cuesta exactamente $\mathrm{OPT}^*$, y cambiar cada tramo del recorrido por un camino más corto da un paseo de costo $c^*(R)\le\frac32\mathrm{OPT}^*$ (§4). En la entrada del contraejemplo: 5 contra un óptimo de 4. |
| (c) | Y los atajos | Los atajos del §4 del cap. 22 son gratis cuando hay desigualdad triangular. $d^*$ la fabrica **absorbiendo los rodeos en la distancia**, y eso solo es honesto si el problema deja usar los rodeos, es decir, si se permite repetir ciudades (§4.5). |

**Archivos de esta carpeta (ejercicio 6).**

| Archivo | Contenido |
|---|---|
| `ejercicio_06.py` | el código de Christofides del cap. 22 (sin cambiar), el cierre métrico, la enumeración de **todas** las ejecuciones permitidas cuando hay empates, la propuesta y su arreglo, y un oráculo independiente para el mejor paseo |
| `test_ejercicio_06.py` | 22 casos de prueba (§5) |
| `salida_tests_06.txt` | salida de la última corrida: `22 pruebas, todas pasan` |
| `figuras_06.py` | genera las seis figuras (`python3 figuras_06.py`) |
| `fig-e6-1 … fig-e6-6 *.png` | las figuras |

Para reproducir: `python3 test_ejercicio_06.py && python3 figuras_06.py` (unos 6 segundos las pruebas). Solo biblioteca estándar, más `matplotlib` para las figuras. Todo costo es un entero y toda comparación con $3/2$ se hace con enteros ($2c>3\,\mathrm{OPT}$), sin flotantes.

---

## 1. (a) $d^*$ es métrica

**Definición.** Un paseo de $u$ a $v$ es $u=w_0,w_1,\dots,w_m=v$ (con $m\ge0$), y cuesta $\sum_{i=1}^m d(w_{i-1},w_i)$. Se define
$$d^*(u,v)=\min\{\text{costo de un paseo de }u\text{ a }v\}.$$
El mínimo existe (los costos son enteros no negativos) y se alcanza en un camino **simple**: si un paseo repite una ciudad, quitar el ciclo entre las dos apariciones no sube el costo porque $d\ge0$.

**Proposición 1.** Para todo $d$ simétrico con distancias enteras positivas:

1. $d^*(u,u)=0$ y $d^*(u,v)\ge1$ si $u\ne v$.
2. $d^*(u,v)=d^*(v,u)$.
3. $d^*(u,w)\le d^*(u,v)+d^*(v,w)$.
4. $d^*(u,v)\le d(u,v)$.
5. $d^*=d$ si y solo si $d$ cumple la desigualdad triangular.

Por 1, 2 y 3, **$d^*$ es una métrica**.

*Demostración.* (1) El paseo de largo 0 cuesta 0. Un paseo de $u$ a $v\ne u$ tiene al menos un tramo, y cada tramo cuesta al menos 1. (2) El paseo invertido de $v$ a $u$ tiene los mismos tramos, y $d$ es simétrica. (3) Un paseo óptimo de $u$ a $v$ seguido de uno óptimo de $v$ a $w$ es un paseo de $u$ a $w$ de costo $d^*(u,v)+d^*(v,w)$, y $d^*(u,w)$ es el mínimo de ese conjunto. (4) El paseo de un solo tramo.

(5) ($\Leftarrow$) Si $d$ es triangular, todo paseo $w_0,\dots,w_m$ cuesta al menos $d(w_0,w_m)$, por inducción en $m$: para $m=1$ es una igualdad, y para $m>1$, el costo es $\mathrm{costo}(w_0..w_{m-1})+d(w_{m-1},w_m)\ge d(w_0,w_{m-1})+d(w_{m-1},w_m)\ge d(w_0,w_m)$. Luego $d^*\ge d$, y con (4), $d^*=d$. ($\Rightarrow$) Si $d=d^*$, por (3) $d$ es triangular. $\square$

**Cálculo.** Floyd-Warshall calcula $d^*$ en $O(n^3)$: tras el paso $k$, `D[i][j]` es el costo mínimo de un paseo de $i$ a $j$ cuyas ciudades intermedias están en $\{0,\dots,k\}$. (Un paseo óptimo de ese tipo pasa a lo sumo una vez por $k$, así que o no usa $k$, y vale el valor anterior, o se parte en $i\to k$ y $k\to j$ con intermedias en $\{0,\dots,k-1\}$, y vale `D[i][k] + D[k][j]`.) Un camino más corto se recupera avanzando siempre a un vecino $w$ con $d(u,w)+d^*(w,v)=d^*(u,v)$.

**Comprobaciones** (`test_a_*`):

* `test_a_es_metrica_en_mil_matrices_al_azar`: en 1000 matrices al azar ($n$ de 2 a 8) el cierre es simétrico, positivo, triangular y $\le d$.
* `test_a_el_cierre_coincide_con_la_definicion_por_caminos_simples`: en 200 matrices ($n\le6$) el cierre coincide con el mínimo sobre **todos los caminos simples** calculado por enumeración.
* `test_a_el_cierre_es_idempotente_y_no_cambia_una_metrica`: $(d^*)^*=d^*$, y $d^*=d$ exactamente cuando $d$ es métrica (la proposición 1.5), también con métricas de verdad (distancias de Manhattan entre puntos enteros).

**Qué dice sobre la propuesta.** Hasta aquí el compañero tiene razón: $d^*$ es métrica, y por el teorema 5 del cap. 22 Christofides con $d^*$ devuelve un recorrido de costo $c^*(R)\le\frac32\mathrm{OPT}^*$. Todo se rompe en el paso siguiente.

---

## 2. (b) El paso que falla

### 2.1 El argumento, con sus eslabones

El compañero concluye «la razón es $3/2$», es decir, que el recorrido $R$ que devuelve cumple $c(R)\le\frac32\mathrm{OPT}$. Para llegar ahí desde lo que sí sabe necesita una cadena
$$c(R)\;\overset{(\mathrm{I})}{\le}\;c^*(R)\;\overset{\text{Teorema 5}}{\le}\;\tfrac32\,\mathrm{OPT}^*\;\overset{(\mathrm{II})}{\le}\;\tfrac32\,\mathrm{OPT}.$$

* **El eslabón central es cierto**: es el teorema 5 aplicado a la métrica $d^*$.
* **(II) es cierto**: $d^*\le d$ en cada par (prop. 1.4), así que todo recorrido cuesta con $d^*$ a lo sumo lo que cuesta con $d$; el mejor también: $\mathrm{OPT}^*\le\mathrm{OPT}$.
* **(I) es falso, y es el paso que falla.** La proposición 1.4 da la desigualdad **contraria**: $c(R)\ge c^*(R)$ para todo recorrido, porque cada tramo $(u,v)$ cuesta $d(u,v)\ge d^*(u,v)$.

La cadena tiene la primera flecha apuntando al revés:
$$c(R)\;\ge\;c^*(R)\;\le\;\tfrac32\,\mathrm{OPT}^*\;\le\;\tfrac32\,\mathrm{OPT}.$$
De $A\ge B$ y $B\le C$ no se sigue nada sobre $A$ y $C$.

### 2.2 Qué mide la razón en cada problema, y qué hace la reducción con cada medida

| | TSP con $d$ (el problema original) | TSP con $d^*$ (el que resuelve Christofides) |
|---|---|---|
| Soluciones factibles | recorridos | los mismos recorridos |
| Costo de una solución | $c(R)=\sum d(v_i,v_{i+1})$ | $c^*(R)=\sum d^*(v_i,v_{i+1})$ |
| Óptimo | $\mathrm{OPT}$ | $\mathrm{OPT}^*\le\mathrm{OPT}$ |
| Razón de $R$ | $c(R)/\mathrm{OPT}$ | $c^*(R)/\mathrm{OPT}^*$ |

La «reducción» $d\mapsto d^*$ lleva instancias a instancias, y lleva la solución $R$ a la misma lista de ciudades $R$. Para que una garantía pase por una reducción así hacen falta **dos** cosas: que el óptimo no suba al transformar la instancia (II), y que el costo no suba al devolver la solución (I). La reducción cumple la primera y viola la segunda, y la viola **por mucho**: $c(R)-c^*(R)=\sum_{\text{tramos}}(d-d^*)$, y cada tramo puede perder tanto como se quiera: en la §3, un tramo pierde $M-2$ con $M$ arbitrario.

Hay una razón estructural: $d^*(u,v)<d(u,v)$ significa que **el camino barato de $u$ a $v$ pasa por otras ciudades**. $d^*$ describe el costo de ir con rodeos; el recorrido, que visita cada ciudad una vez, no puede hacer ese rodeo y tiene que pagar el tramo directo.

### 2.3 La contradicción con el teorema 1

Si la afirmación fuera cierta, la propuesta sería una $\frac32$-aproximación polinomial del TSP con distancias simétricas arbitrarias: $d^*$ cuesta $O(n^3)$, Christofides es polinomial (Prim, el emparejamiento de Edmonds y el circuito euleriano, cap. 22, §7) y los atajos son $O(n)$. Por el teorema 1 con $\alpha=\frac32$ eso daría P = NP. Como se cree P ≠ NP, el argumento tiene que tener un error, y la §2.1 lo ubica.

Pero no hace falta creer nada: la §3 exhibe **una entrada concreta** donde la propuesta falla, así que la afirmación es falsa como enunciado matemático. Y la entrada del teorema 1 lo muestra de frente: sobre el cubo (hamiltoniano, $n=8$, óptimo 8) con $\alpha=\frac32$, el teorema pone $d=1$ en las aristas y $c=(\alpha-1)n+2=6$ en las demás. La propuesta devuelve un recorrido de costo $13>12=\frac32\cdot8$ y respondería «no hay ciclo hamiltoniano», que es mentira (`test_b_el_fallo_en_las_instancias_del_teorema_1`).

![La garantía y el pago](fig-e6-3-escalera.png)

*Figura 3 (para la entrada de la §3). La garantía de Christofides compara el recorrido medido con $d^*$ (5) con $\frac32\cdot4=6$. El recorrido, medido con $d$, cuesta 13.*

---

## 3. (b) El contraejemplo de cuatro ciudades

### 3.1 La entrada

Cuatro ciudades $0,1,2,3$. Cinco distancias valen 1 y el par $(2,3)$ vale $M=10$:
$$d(2,3)=10,\qquad d(u,v)=1\ \text{para los otros cinco pares}.$$

![La entrada de cuatro ciudades](fig-e6-1-instancia.png)

*Figura 1. De izquierda a derecha: $d$, el cierre $d^*$, el recorrido óptimo y el recorrido que devuelve la propuesta.*

No es métrica: $d(2,3)=10>d(2,0)+d(0,3)=2$. Su cierre cambia un solo valor:
$$d^*(2,3)=\min\bigl(10,\ d(2,0)+d(0,3),\ d(2,1)+d(1,3)\bigr)=2,\qquad d^*=d\ \text{en los otros cinco pares.}$$

**El óptimo.** $K_4$ tiene exactamente 3 recorridos (cada uno es el complemento de uno de sus 3 emparejamientos perfectos):

| recorrido | usa el par $(2,3)$ | costo con $d$ | costo con $d^*$ |
|---|:-:|:-:|:-:|
| $(0,1,2,3)$ | sí | $1+1+10+1=13$ | $1+1+2+1=5$ |
| $(0,1,3,2)$ | sí | $1+1+10+1=13$ | $1+1+2+1=5$ |
| $(0,2,1,3)$ | no | $1+1+1+1=4$ | $4$ |

Un recorrido tiene 4 tramos y cada uno cuesta al menos 1, así que ninguno baja de 4, y $(0,2,1,3)$ —el borde del rombo de la figura 1— lo alcanza. Entonces
$$\mathrm{OPT}=4,\qquad \mathrm{OPT}^*=4.$$
(Comprobado con Held-Karp y con fuerza bruta en `test_b_la_instancia_y_sus_optimos`.)

### 3.2 Una ejecución de Christofides con $d^*$

![Una ejecución de Christofides con d*](fig-e6-2-ejecucion.png)

*Figura 2. Los cuatro pasos de Christofides sobre $d^*$ y el recorrido que dejan, con las elecciones de la tabla de abajo.*

| Paso | Qué hay que elegir | Qué se elige | Resultado |
|---|---|---|---|
| 1. Árbol mínimo con $d^*$ | todos los árboles de peso 3 (empate) | el camino $2\!-\!0\!-\!1\!-\!3$ | $w(T)=1+1+1=3$ |
| 2. Impares de $T$ | nada | los extremos del camino | $I=\{2,3\}$ |
| 3. Emparejamiento mínimo de $I$ | nada: solo hay un par | $M=\{(2,3)\}$ | $w(M)=d^*(2,3)=2$ |
| 3'. Circuito euleriano de $T+M$ | nada: $T+M$ es un ciclo | $2,0,1,3,2$ | costo con $d^*$: $3+2=5$ |
| 4. Atajos | nada: no hay ciudades repetidas | $R=(2,0,1,3)$ | |

**Por qué hay empate en el paso 1.** Con $d^*$ los árboles de peso 3 son los que usan tres de las cinco aristas de peso 1, y son los árboles de $K_4$ que **no** contienen la arista $(2,3)$ (esa pesa 2 con $d^*$ y haría 4). $K_4$ tiene 16 árboles generadores y cada arista está en $16\cdot3/6=8$, así que **8 árboles empatan** (2 estrellas y 6 caminos). El que elegimos es un camino cuyos dos extremos son justo las dos ciudades del par caro.

**Qué pasa con cada medida.**

* Con $d^*$: $c^*(R)=1+1+1+2=5\le6=\frac32\cdot4$. La garantía de Christofides **se cumple**: no hay nada mal en el algoritmo.
* Con $d$: $c(R)=d(2,0)+d(0,1)+d(1,3)+d(3,2)=1+1+1+\mathbf{10}=\mathbf{13}$.

$$\frac{c(R)}{\mathrm{OPT}}=\frac{13}{4}=3{,}25>\frac32 .$$

El tramo $(3,2)$ del recorrido es el «emparejamiento» de Christofides: cuesta 2 con $d^*$ porque $d^*$ lo valora como el rodeo $3\to0\to2$ (o $3\to1\to2$), pero el recorrido, al listar solo las ciudades, paga el salto directo, que cuesta 10.

### 3.3 Todas las ejecuciones que el algoritmo permite

El cap. 22, §7 describe Christofides dejando libres tres cosas cuando hay empates: *el árbol mínimo*, *el emparejamiento perfecto mínimo* y *el circuito euleriano*. `todas_las_corridas` enumera **todas**. Sobre esta entrada:

* Hay 8 árboles mínimos, y con ellos 10 pares (árbol, emparejamiento mínimo); en total, **88 ejecuciones** (contando circuito y sentido).
* **36** terminan en un recorrido de costo 13 y **52** en uno de costo 4 (el óptimo). Los recorridos posibles son los tres de la tabla de la §3.1: el óptimo y dos que usan el par caro (18 ejecuciones cada uno).
* Con $d^*$ **todas** cuestan a lo sumo 5: la garantía se cumple en las 88.
* El costo 13 aparece **exactamente** cuando las ciudades 2 y 3 quedan consecutivas en el recorrido.

Los 10 pares (árbol, emparejamiento) se reparten así (`test_b_todas_las_ejecuciones_posibles`):

| Árboles | Pares (árbol, emp.) | Resultado |
|---|:-:|---|
| los 2 caminos con extremos $\{2,3\}$ ($2\!-\!0\!-\!1\!-\!3$ y $2\!-\!1\!-\!0\!-\!3$) | 2 | **siempre 13** (emparejamiento y circuito forzados) |
| los 4 caminos con otros extremos (p. ej. $2\!-\!0\!-\!3\!-\!1$) | 4 | **siempre 4** (el circuito es el borde óptimo) |
| las 2 estrellas (centro en 0 o en 1), con 2 emparejamientos mínimos cada una | 4 | **depende del circuito**: a veces 4, a veces 13 |

**El código determinista del libro cae en el tercer grupo y falla solo.** `prim`, `emparejamiento_minimo` y `euleriano` del cap. 22, sin elegir nada, hacen sobre esta entrada:

$$T=\{(0,1),(0,2),(0,3)\}\ (\text{estrella en }0),\quad I=\{0,1,2,3\},\quad M=\{(1,2),(0,3)\},$$
$$\text{circuito }0,3,0,2,1,0\ \xrightarrow{\text{atajos}}\ R=(0,3,2,1),\qquad c^*(R)=1+2+1+1=5,\quad c(R)=1+\mathbf{10}+1+1=13.$$

Aquí el atajo se ve a plena luz: el circuito va $3\to0\to2$ (costo $1+1=2$) y los atajos saltan la segunda aparición del 0, dejando el tramo directo $3\to2$, que cuesta 10. La propuesta, **tal cual está en el libro y sin que nadie elija nada**, devuelve 13 contra un óptimo de 4 (`test_b_el_codigo_del_libro_falla_solo_con_la_instancia_principal`). Que el mismo código, con las ciudades numeradas de otra forma, devuelva el óptimo —por ejemplo con el par caro en $(0,1)$— muestra que el resultado depende de **cómo se rompen los empates**.

### 3.4 No es un artefacto de los empates

Se puede pensar que el fallo vive solo en los empates. No: aquí hay una entrada donde **no hay ninguna elección**. Las distancias, enteras, son

| par | $(0,1)$ | $(0,2)$ | $(1,3)$ | $(1,2)$ | $(0,3)$ | $(2,3)$ |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| $d$ | 10 | 10 | 10 | 11 | 11 | 100 |
| $d^*$ | 10 | 10 | 10 | 11 | 11 | **21** |

($d^*(2,3)=\min(100,\,10+11,\,11+10,\,10+10+10)=21$; los otros pares no cambian porque $11<10+10$.)

* **Árbol mínimo único**: $\{(0,2),(0,1),(1,3)\}$, de peso 30; todo otro árbol tiene una arista de peso al menos 11 y pesa $\ge31$.
* **Impares** $\{2,3\}$, **emparejamiento único** $\{(2,3)\}$, de peso 21.
* **Circuito único** (un solo ciclo): $2,0,1,3,2$. Recorrido $R=(2,0,1,3)$.

Costos: $c^*(R)=10+10+10+21=51$ y $c(R)=10+10+10+\mathbf{100}=130$. El óptimo es $(0,2,1,3)$, con $10+11+10+11=42$, y también $\mathrm{OPT}^*=42$. La garantía vale con $d^*$ ($2\cdot51\le3\cdot42$) y el recorrido paga
$$\frac{130}{42}\approx3{,}10>\frac32 .$$
Las 8 ejecuciones que enumera el código son la misma ejecución con distinto punto de arranque y sentido, y dan todas 130 (`test_b_sin_empates_el_fallo_sigue_y_esta_forzado`).

### 3.5 La razón no tiene cota

Con $d(2,3)=M$ y el resto en 1 el óptimo sigue siendo 4 (el borde del rombo no toca el par caro), y la peor ejecución usa el tramo $(3,2)$ y tres tramos de costo 1:
$$c_{\text{peor}}=M+3,\qquad \frac{c_{\text{peor}}}{\mathrm{OPT}}=\frac{M+3}{4}.$$
Supera $\frac32$ exactamente cuando $M+3>6$, o sea para $M\ge4$ (con $M\le3$, y en particular con $M\le2$, donde $d$ ya es métrica, el cociente es $\le\frac32$). Con $M=10^6$ la razón es 250 000,75. La prueba por computadora, para $M=2,\dots,40$ con todas las ejecuciones, es `test_b_la_razon_no_esta_acotada_en_cuatro_ciudades`.

![La razón en función de M](fig-e6-5-razon-vs-M.png)

*Figura 5. En rojo, la peor ejecución de la propuesta (recta $(M+3)/4$); en gris, la mejor (siempre el óptimo); en verde, el paseo del inciso (c), que no sale de $5/4$.*

Esto es coherente con el teorema 1: no hay razón constante posible, ni siquiera para el algoritmo de esta propuesta, ni siquiera con $n=4$.

### 3.6 Qué tan seguido ocurre en entradas al azar

Con matrices simétricas al azar (distancias enteras en $1..100$, 300 por tamaño, razón contra Held-Karp):

| $n$ | entradas con razón $>\frac32$ | peor razón medida |
|:-:|:-:|:-:|
| 5 | 13 de 300 | 1,94 |
| 6 | 16 de 300 | 2,16 |
| 7 | 43 de 300 | 2,21 |
| 8 | 59 de 300 | 2,52 |

Falla en una fracción creciente de entradas (del 4 % al 20 %). Y el barrido exhaustivo de $K_4$ con distancias en $\{1,2,3,10\}$ (4096 matrices, de las cuales 3472 no son métricas) y **todas** las ejecuciones permitidas (88 728):

* **13 128** ejecuciones superan $\frac32$, en **984** matrices; **ninguna** de esas 984 es métrica (si $d$ es métrica, $d^*=d$ y vale el teorema 5);
* la peor razón es exactamente $13/4$: **la entrada de la §3.1 es la peor de la grilla**.

![Baterías al azar](fig-e6-6-bateria.png)

*Figura 6. A la izquierda, cuántas entradas al azar rompen la razón $\frac32$; a la derecha, la peor razón medida con el recorrido (rojo) y con el paseo del inciso (c) (verde).*

---

## 4. (c) Si se permite repetir ciudades

### 4.1 El problema nuevo

**Paseo del viajante.** Dadas $n$ ciudades y distancias simétricas $d$, encontrar el paseo cerrado de costo mínimo que visita todas las ciudades, pudiendo repetir ciudades y tramos. Sea $\mathrm{OPT}_W$ ese costo. Todo recorrido es un paseo, así que $\mathrm{OPT}_W\le\mathrm{OPT}$. Si $d$ es métrica no hay diferencia ($\mathrm{OPT}_W=\mathrm{OPT}$, por los atajos), así que el problema sigue siendo NP-duro. La propuesta arreglada es: **correr Christofides con $d^*$ y devolver, en lugar de la lista de ciudades, el paseo que se obtiene cambiando cada tramo $(v_i,v_{i+1})$ por un camino más corto de $v_i$ a $v_{i+1}$ con $d$**.

### 4.2 Dos lemas

**Lema A (de paseo a recorrido, sin alargar con $d^*$).** Si $W=(w_0,\dots,w_m)$ es un paseo cerrado que visita todas las ciudades y $R=(v_1,\dots,v_n)$ es la lista de sus primeras apariciones, entonces $c^*(R)\le\mathrm{costo}_d(W)$.

*Demostración.* Sea $t_i$ el índice de la primera aparición de $v_i$ ($t_1=0<t_2<\dots<t_n$) y $t_{n+1}=m$. El tramo del paseo entre las posiciones $t_i$ y $t_{i+1}$ es un paseo de $v_i$ a $v_{i+1}$ (el último, de $v_n$ a $w_m=v_1$), así que cuesta al menos $d^*(v_i,v_{i+1})$ **por la definición de $d^*$**. Los $n$ trozos son consecutivos y no se solapan, y juntos son todo $W$. Sumando, $\mathrm{costo}_d(W)\ge\sum_i d^*(v_i,v_{i+1})=c^*(R)$. $\square$

Es el lema de los atajos del ejercicio 2 del cap. 22, pero con $d^*$ en el lugar donde antes hacía falta la desigualdad triangular: aquí **no se usa que $d$ sea métrica**, solo que $d^*$ es, por construcción, el mejor rodeo.

**Lema B (de recorrido a paseo, sin cambiar el costo).** Para todo recorrido $R=(v_1,\dots,v_n)$, el paseo $W_R$ que resulta de cambiar cada tramo por un camino más corto es un paseo cerrado que visita todas las ciudades, con $\mathrm{costo}_d(W_R)=c^*(R)$ y a lo sumo $n(n-1)$ tramos.

*Demostración.* Cada camino más corto es simple, y tiene a lo sumo $n-1$ tramos y costo $d^*(v_i,v_{i+1})$. La concatenación es cerrada y pasa por todas las $v_i$. $\square$

**Corolario.** $\mathrm{OPT}_W=\mathrm{OPT}^*$.

*Demostración.* ($\ge$) Sea $W$ un paseo óptimo. Por el lema A, $\mathrm{OPT}^*\le c^*(R)\le\mathrm{costo}_d(W)=\mathrm{OPT}_W$. ($\le$) Sea $R$ un recorrido óptimo para $d^*$. Por el lema B, $\mathrm{OPT}_W\le\mathrm{costo}_d(W_R)=c^*(R)=\mathrm{OPT}^*$. $\square$

El mejor recorrido con $d^*$ cuesta lo mismo que el mejor paseo con $d$. Esto lo comprueba además un oráculo **independiente**, un Dijkstra sobre los estados (conjunto visitado, ciudad actual), que no usa ni $d^*$ ni Held-Karp: coincide con Held-Karp sobre $d^*$ en 300 matrices al azar (`test_c_el_mejor_paseo_cuesta_lo_que_el_mejor_recorrido_en_d_estrella`), y los dos lemas se comprueban por separado en 500 casos al azar cada uno (`test_c_lema_a_*`, `test_c_lema_b_*`).

### 4.3 La razón $3/2$

**Proposición 2.** La propuesta arreglada devuelve, en tiempo polinomial, un paseo cerrado que visita todas las ciudades y cuesta a lo sumo $\frac32\,\mathrm{OPT}_W$.

*Demostración.* Sea $R$ el recorrido que Christofides devuelve con $d^*$. Como $d^*$ es métrica (§1), el teorema 5 da $c^*(R)\le\frac32\mathrm{OPT}^*$. El paseo $W_R$ cuesta, por el lema B y el corolario,
$$\mathrm{costo}_d(W_R)=c^*(R)\le\tfrac32\,\mathrm{OPT}^*=\tfrac32\,\mathrm{OPT}_W .\qquad\square$$

El tiempo es $O(n^3)$ para Floyd-Warshall, el de Christofides (Prim, Edmonds, circuito, atajos) y $O(n^2)$ para expandir los tramos.

Fíjate en qué cambió respecto de la §2.1. La cadena que antes tenía una flecha al revés ahora es
$$\mathrm{costo}_d(W_R)\;\overset{=}{}\;c^*(R)\;\le\;\tfrac32\,\mathrm{OPT}^*\;\overset{=}{}\;\tfrac32\,\mathrm{OPT}_W:$$
el eslabón (I) es una **igualdad** (lema B) y el (II) también (corolario). Antes eran $\ge$ y $\le$.

### 4.4 Los números

![El paseo de la propuesta arreglada](fig-e6-4-paseo.png)

*Figura 4. Sobre la entrada de la §3.1: el recorrido de la propuesta (13), el paseo que lo sustituye (5) y el óptimo (4).*

En la entrada de la §3.1, el recorrido $R=(2,0,1,3)$ se expande a
$$W_R=(2,0,1,3,0,2),$$
porque el tramo $3\to2$ se sustituye por el rodeo $3\to0\to2$, que cuesta $1+1=2$. El paseo cuesta $1+1+1+1+1=5$, visita la ciudad 0 dos veces, y el mejor paseo cuesta 4 ($=\mathrm{OPT}^*$): razón $5/4\le3/2$. Las 88 ejecuciones dan un paseo de costo 4 o 5.

* En el barrido exhaustivo de $K_4$ ($\{1,2,3,10\}$, 88 728 ejecuciones) el paseo cumple $\frac32$ en **todas** (0 violaciones) y su peor razón es exactamente $5/4$, frente a $13/4$ del recorrido.
* En las baterías al azar de la §3.6 la peor razón del paseo es 1,14 ($n=5$), 1,17, 1,21 y 1,17 ($n=8$); ninguna pasa de $\frac32$.
* `test_c_la_propuesta_con_paseo_tiene_razon_tres_medios`: 600 entradas con $n$ de 4 a 9, $2\,\mathrm{costo}_d(W_R)\le3\,\mathrm{OPT}_W$ en todas.

### 4.5 ¿Qué tiene que ver esto con los atajos del cap. 22, §4?

**Todo.** Christofides y el doble árbol terminan igual: el circuito euleriano (o el paseo del árbol) es un paseo cerrado que **repite ciudades**, y hay que convertirlo en un recorrido saltando las repetidas, que es lo que el libro llama **atajos**. Los atajos no alargan **gracias a la desigualdad triangular**: un atajo $u\to w$ en lugar de $u\to v\to w$ cuesta $d(u,w)\le d(u,v)+d(v,w)$. El libro lo dice al cerrar el §4: *el único paso que usa la métrica es el de los atajos*, y el teorema 1 lo hace imposible cuando la distancia no es métrica: con distancias $1$ y $c$, «un atajo de dos tramos de costo 1 puede costar $c$». El ejercicio 2 del cap. 22 pide justamente un ejemplo de cuatro ciudades donde los atajos alargan; **nuestra entrada de la §3.1 es uno**.

Lo que hace $d^*$ es **fabricar la desigualdad triangular**: pone en $d^*(u,w)$ el costo del mejor rodeo, y entonces, por construcción, un atajo ya no alarga con $d^*$ (es el lema A). Pero «el costo del mejor rodeo» es un número honesto **solo si se puede dar el rodeo**:

* **si el problema permite repetir ciudades** (inciso (c)), el rodeo es un movimiento legal, la propuesta devuelve el paseo con los rodeos incluidos, **no hace ningún atajo en $d$**, y los atajos solo ocurren dentro de $d^*$, donde son gratis. El costo del paseo es exactamente $c^*(R)$;
* **si el recorrido debe visitar cada ciudad una vez** (TSP original), el rodeo está prohibido. Listar las ciudades en el orden $R$ equivale a hacer, **en silencio**, el atajo de cada tramo con $d^*<d$, y pagarlo con $d$. En la §3.3 se ve a la letra: el circuito $0,3,0,2,1,0$ y el atajo $3\to0\to2\ \leadsto\ 3\to2$, de 2 a 10.

Dicho en una línea: **los atajos son gratis cuando hay desigualdad triangular, y $d^*$ la consigue solo a cambio de que el problema deje usar los rodeos**. Con la métrica $d$ ya triangular, $d^*=d$ y la propuesta es Christofides a secas (prop. 1.5): no hay rodeos más baratos que el tramo directo y no hay nada que absorber.

**Por qué (c) no contradice el teorema 1.** La reducción del teorema 1 funciona porque, en el TSP, usar una no-arista (cuesta $c$) no se puede sustituir por dos aristas (cuestan 2). Con paseos sí se puede, y el hueco que la reducción necesita desaparece: para un grafo conexo con $d=1$ en las aristas, $n\le\mathrm{OPT}_W\le2(n-1)$ (el recorrido en profundidad de un árbol generador cuesta $2(n-1)$), sea o no hamiltoniano. Con $\alpha=2$ y las entradas de la §2 del cap. 22 (`test_c_con_paseos_las_instancias_del_teorema_1_ya_no_separan`):

| grafo | $n$ | óptimo recorrido | óptimo paseo |
|---|:-:|:-:|:-:|
| cubo (hamiltoniano) | 8 | 8 | 8 |
| Petersen (no hamiltoniano) | 10 | 21 | **11** |

En Petersen el recorrido óptimo cuesta 21 (un salto de $c=12$) y el paseo óptimo, 11: rodear cuesta solo un tramo más que $n$. Ya no hay un hueco entre «hamiltoniano» y «no hamiltoniano» que una aproximación pueda detectar.

---

## 5. Casos de prueba

`python3 test_ejercicio_06.py` corre 22 pruebas con aserciones exactas (enteros y fracciones):

| Prueba | Qué respalda |
|---|---|
| `test_a_el_cierre_de_la_instancia_principal` | §3.1: $d^*$ de la entrada es la matriz del texto, y $d$ no es métrica |
| `test_a_es_metrica_en_mil_matrices_al_azar` | §1: simetría, positividad, triangular y $d^*\le d$ |
| `test_a_el_cierre_coincide_con_la_definicion_por_caminos_simples` | §1: Floyd-Warshall = mínimo sobre caminos simples |
| `test_a_el_cierre_es_idempotente_y_no_cambia_una_metrica` | §1: prop. 1.5 |
| `test_a_camino_minimo_reconstruye_un_camino_del_costo_justo` | §1: reconstrucción del camino más corto |
| `test_b_la_instancia_y_sus_optimos` | §3.1: los tres recorridos y $\mathrm{OPT}=\mathrm{OPT}^*=4$ |
| `test_b_la_ejecucion_a_mano_del_texto` | §3.2: árbol, impares, emparejamiento, circuito, 5 y 13 |
| `test_b_todas_las_ejecuciones_posibles` | §3.3: 8 árboles, 88 ejecuciones, $36/52$, el reparto de los 10 pares |
| `test_b_el_codigo_del_libro_falla_solo_con_la_instancia_principal` | §3.3: el código determinista del libro devuelve 13 |
| `test_b_sin_empates_el_fallo_sigue_y_esta_forzado` | §3.4: la entrada $(10,10,10,11,11,100)$ |
| `test_b_la_razon_no_esta_acotada_en_cuatro_ciudades` | §3.5: $(M+3)/4$ para $M=2..40$ y $M=10^6$ |
| `test_b_la_cadena_de_desigualdades_del_argumento` | §2.1: (i) 3/2 con $d^*$, (ii) $\mathrm{OPT}^*\le\mathrm{OPT}$, (iii) $c\ge c^*$ en 2000 entradas |
| `test_b_frecuencia_del_fallo_en_instancias_al_azar` | §3.6: la tabla de baterías |
| `test_b_el_fallo_en_las_instancias_del_teorema_1` | §2.3: el cubo con $\alpha=\frac32$ da 13 > 12 |
| `test_c_lema_a_*`, `test_c_lema_b_*` | §4.2: los dos lemas |
| `test_c_el_mejor_paseo_cuesta_lo_que_el_mejor_recorrido_en_d_estrella` | §4.2: corolario, con el oráculo de Dijkstra |
| `test_c_la_propuesta_con_paseo_tiene_razon_tres_medios` | §4.3: proposición 2 |
| `test_c_exhaustivo_en_cuatro_ciudades_con_todos_los_empates` | §3.6 y §4.4: 4096 matrices, 88 728 ejecuciones |
| `test_c_ejemplo_numerico_del_texto` | §4.4: $W_R=(2,0,1,3,0,2)$, 5 contra 4, atajo $13>5$ |
| `test_c_con_paseos_las_instancias_del_teorema_1_ya_no_separan` | §4.5: cubo 8/8, Petersen 21/11 |
| `test_c_baterias_del_texto` | §4.4: peor razón del paseo por tamaño |

---

## 6. Errores que este ejercicio invita a cometer

1. **Dar por buena la razón $3/2$ porque «$d^*$ es métrica».** Que $d^*$ sea métrica da la garantía **para $d^*$**. Falta el paso de $d^*$ a $d$, y ese paso va al revés (§2).
2. **Creer que el fallo es un detalle de los empates.** La entrada de la §3.4 no tiene ninguna elección, y el código determinista del libro falla sobre la de la §3.1.
3. **Creer que, como $d^*\le d$, el recorrido «cuesta menos».** $d^*\le d$ implica $c^*(R)\le c(R)$, es decir, que el costo que se **promete** es menor que el que se **paga**.
4. **Concluir que «el fallo desaparece si se mide contra $\mathrm{OPT}^*$».** Sí vale $c^*(R)\le\frac32\mathrm{OPT}^*$, pero $\mathrm{OPT}^*$ es el óptimo de otro problema: el de los **paseos** (corolario del §4.2), que ningún recorrido tiene por qué alcanzar.
5. **Devolver, en (c), la lista de primeras apariciones en lugar del paseo.** Eso es otra vez el recorrido de la propuesta (cuesta 13); el paseo tiene que conservar los rodeos ($W_R=(2,0,1,3,0,2)$, que cuesta 5).
6. **Olvidar el costo del lado del compañero.** La propuesta es polinomial (Floyd-Warshall $O(n^3)$ más Christofides con Edmonds), así que su contradicción con el teorema 1 es real y no un artefacto del código de la DP del emparejamiento, que solo sirve para $|I|\le8$.
