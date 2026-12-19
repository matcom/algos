# ejercicio-08: Dinic y push-relabel FIFO sobre tres familias de redes

Implementación: `ejercicio-08.py` (se ejecuta con `python3 ejercicio-08.py`, imprime todas las tablas de este documento y genera las figuras `ejercicio-08-fig1.png`, `ejercicio-08-fig2.png` y `ejercicio-08-fig3.png`).

---

## 1. Enunciado

Correr Dinic y push-relabel FIFO con relabel global y gap sobre tres familias: las escaleras bipartitas, el embudo y redes en capas al azar. Contar fases y aristas examinadas en Dinic, y empujes y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para cada familia y cada algoritmo, decir cuál de las cotas $O(E\sqrt V)$, $O(V^2E)$ y $O(V^3)$ se aplica y qué tan cerca queda lo medido. Informar también los tiempos y explicar por qué los conteos son más fiables que los segundos para comparar con las cotas.

---

## 2. Idea

### 2.1 Qué se mide y por qué

Una cota como $O(V^3)$ habla de **cuántas operaciones elementales** hace un algoritmo, no de cuántos segundos tarda. Entonces, para comparar lo medido con las cotas, lo primero es decidir qué operaciones contar, y contarlas dentro del código sin cronometrar nada.

- **Dinic.** Una *fase* es una BFS que calcula los niveles más un flujo bloqueante sobre el grafo de niveles. Contamos las **fases** (las que mandan flujo) y las **aristas examinadas**: cada vez que el código mira una arista, sea en la BFS o en la búsqueda del flujo bloqueante.
- **Push-relabel.** Contamos los **empujes** (saturantes y no saturantes) y las **subidas de altura**. Una subida es cualquier momento en que un vértice sube de altura: un reetiquetado normal, una subida por relabel global o una subida por gap. Además sumamos **cuánto** suben las alturas en total, porque esa suma tiene una cota propia ($< 2V^2$). Los empujes iniciales desde $s$ no se cuentan.

### 2.2 Las tres familias

1. **Escaleras bipartitas.** Es un emparejamiento bipartito visto como flujo: $s$ se conecta con cada $x$, cada $y$ con $t$, y las aristas van de $X$ a $Y$, todas con capacidad 1. Para $m = 1, \dots, k$ hay una escalera $x_1 y_1 x_2 y_2 \dots x_m y_m$, donde $x_i$ es vecino de $y_i$ y, si $i > 1$, de $y_{i-1}$, que va primero en su lista; $x_1$ va último en la lista de $s$. Con $k$ escaleras hay $V = k^2 + k + 2$ vértices y $E = 2k^2 + k$ aristas. Es una red **unitaria**: capacidades 1, sin aristas antiparalelas, y cada $x$ tiene una sola arista de entrada y cada $y$ una sola de salida. Es la familia pensada para que Dinic haga muchas fases.
2. **Embudo.** $4n$ aristas al azar con capacidades hasta 100 (sin entradas a $s$ ni salidas de $t$), más $n/4$ aristas de $s$ con capacidad 100 y solo 5 aristas que llegan a $t$. $s$ inyecta mucho más de lo que cabe, y casi todo el exceso tiene que volver a $s$. Es la familia donde push-relabel más trabaja subiendo alturas.
3. **Redes en capas al azar.** $s$, luego $k$ capas de $w$ vértices (aquí $k = w$), con aristas solo de una capa a la siguiente, cada una con probabilidad $1/2$ y capacidad al azar entre 1 y 10, y por último $t$.

Los tamaños son: escaleras $k \in \{4, 8, 12, 16, 24, 32\}$ ($V$ de 22 a 1058), embudo $n \in \{50, 100, 200, 400, 800\}$, y capas $k = w \in \{4, 6, 8, 12, 16, 24\}$ ($V$ de 18 a 578).

### 2.3 Qué esperamos antes de medir

- En las escaleras, Dinic debería rozar su cota: una red unitaria tiene $O(\sqrt V)$ fases y cada fase cuesta $O(E)$.
- En el embudo y las capas las capacidades no son 1, así que solo se puede afirmar $O(V^2E)$, que es una cota muy holgada.
- Push-relabel FIFO tiene la cota $O(V^3)$ para todas, y las heurísticas deberían dejarlo muy por debajo.

### 2.4 Cómo nos aseguramos de que lo medido es de verdad un flujo máximo

Medir el costo de un algoritmo que responde mal no sirve de nada, así que cada corrida se verifica con un **certificado** (sección 4.1): se comprueba que lo que quedó es un flujo factible y se exhibe un corte de capacidad igual al valor del flujo. Además, en 500 redes pequeñas al azar los dos algoritmos se comparan con la fuerza bruta sobre todos los cortes, y en FIFO se vigila en cada paso el invariante de las alturas.

---

## 3. Los algoritmos

### 3.1 Representación

La arista $k$ y su inversa $k \oplus 1$ forman un par, y `cap[k]` es la capacidad residual. Empujar $d$ unidades por $k$ es `cap[k] -= d; cap[k^1] += d`. La lista de adyacencia de cada vértice guarda los índices de las aristas que salen de él.

### 3.2 Dinic

```
dinic(s, t):
    mientras haya camino de s a t en la residual:         # una fase
        nivel ← BFS desde s                               # cuenta aristas examinadas
        it[u] ← 0 para todo u                             # puntero de arista actual
        repetir:
            avanzar desde s por aristas con cap > 0 y nivel[v] = nivel[u] + 1,
                  moviendo it[u] solo cuando la arista no sirve
            si se llega a t: aumentar por el camino el mínimo de sus capacidades y volver a s
            si u se queda sin aristas útiles: retroceder un paso (y avanzar it[padre])
            si s se queda sin aristas útiles: terminar la fase
```

El puntero de un vértice solo avanza cuando la arista no es de nivel, está saturada o lleva a un callejón sin salida. Si por una arista pasó flujo pero le sobra capacidad, el puntero se queda. En el código la búsqueda es iterativa, con una pila de aristas, para no depender del límite de recursión (las escaleras tienen caminos de largo $2k+1$).

### 3.3 Push-relabel FIFO con relabel global y gap

Cada vértice $v \ne s, t$ tiene un exceso $e(v)$ y una altura $h(v)$, con $h(s) = V$ y $h(t) = 0$. Al inicio se saturan todas las aristas que salen de $s$ y los demás vértices parten en altura 0.

```
fifo(s, t):
    saturar las aristas de s; h(s) ← V; relabel global
    mientras la cola FIFO tenga activos:
        u ← sacar de la cola
        mientras e(u) > 0:
            si la arista actual de u se terminó:               # no hay aristas admisibles
                h(u) ← 1 + min{ h(v) : (u, v) residual }       # reetiquetar
                si quedó un hueco en la altura vieja (< V):    # gap
                    subir a V + 1 todo vértice con altura entre ese hueco y V
                poner u al final de la cola; salir del bucle
            sea (u, v) la arista actual de u
            si (u, v) es residual y h(u) = h(v) + 1:           # admisible
                empujar min(e(u), cap(u, v)); activar v si no estaba
            si no: avanzar la arista actual
        cada V reetiquetados: relabel global
```

- **Arista admisible:** $(u,v)$ residual con $h(u) = h(v) + 1$.
- **Relabel global:** dos BFS hacia atrás, una desde $t$ y otra desde $s$, que recalculan $h(v)$ como la distancia residual a $t$, o $V$ más la distancia a $s$ si no llega a $t$, o $2V - 1$ si no llega a ninguno. Solo sube alturas.
- **Gap:** si ningún vértice distinto de $s$ queda a la altura $k < V$, los de altura entre $k$ y $V$ suben a $V + 1$.
- **Arista actual:** vuelve al principio cada vez que el vértice sube de altura.

Un vértice reetiquetado vuelve al final de la cola aunque le quede exceso. Por eso una descarga termina sin exceso o con un reetiquetado, y hace a lo sumo un empuje no saturante.

---

## 4. Correctitud

### 4.1 El certificado de optimalidad

**Lema 1 (flujo a través de un corte).** Sea $f$ un flujo y $(S, T)$ un corte con $s \in S$ y $t \in T$. Entonces $|f| = f(S,T) - f(T,S) \le c(S,T)$.

*Demostración.* $|f|$ es lo que sale neto de $s$. Los demás vértices de $S$ tienen salida neta 0 por conservación. Al sumar la salida neta de todos los vértices de $S$, las aristas con ambos extremos en $S$ se cancelan, y quedan $f(S,T) - f(T,S)$. Como $0 \le f \le c$, esto es a lo sumo $c(S,T)$. $\square$

**Teorema 1 (certificado).** Si $f$ es un flujo factible y $(S, T)$ un corte con $c(S,T) = |f|$, entonces $f$ es máximo (y $(S,T)$ es mínimo).

*Demostración.* Para cualquier flujo $g$, por el Lema 1, $|g| \le c(S,T) = |f|$. $\square$

**Lema 2 (sin camino de aumento, el flujo es máximo).** Si en la residual de un flujo factible $f$ no hay camino de $s$ a $t$, entonces $f$ es máximo.

*Demostración.* Sea $S$ el conjunto de vértices alcanzables desde $s$ en la residual, y $T$ el resto, con $t \in T$. Para $u \in S$ y $v \in T$ la capacidad residual de $(u,v)$, que es $c(u,v) - f(u,v) + f(v,u)$, vale 0. Como cada sumando es no negativo en esa combinación, $f(u,v) = c(u,v)$ y $f(v,u) = 0$. Así $f(S,T) = c(S,T)$ y $f(T,S) = 0$, y por el Lema 1, $|f| = c(S,T)$. Se concluye con el Teorema 1. $\square$

El programa aplica el Teorema 1 a **cada** corrida: comprueba $0 \le f \le c$ en cada arista, la conservación en todos los vértices menos $s$ y $t$, y calcula el conjunto de vértices que llegan a $t$ en la residual; el corte formado por los que no llegan tiene exactamente capacidad igual al valor. Si esa comprobación pasa, el flujo es máximo sin necesidad de confiar en la implementación.

### 4.2 Dinic

**Cada fase termina.** En el flujo bloqueante cada vuelta aumenta por un camino de $s$ a $t$ o mueve un puntero. Un aumento satura al menos una arista del camino, y esa arista no recupera capacidad en la fase, porque para eso habría que empujar por su inversa, que baja un nivel y no es una arista de nivel. Un puntero solo avanza para siempre sobre aristas que no sirven más en la fase. Por lo tanto la búsqueda termina, y termina con $s$ sin aristas útiles, es decir, sin camino de $s$ a $t$ en el grafo de niveles: el flujo es **bloqueante**.

**La distancia de $s$ a $t$ sube estrictamente en cada fase.** Sea $d$ la distancia al empezar la fase y $\ell$ los niveles de la BFS. Toda arista residual $(u,v)$ al empezar cumple $\ell(v) \le \ell(u) + 1$. Las aristas que aparecen durante la fase son inversas de aristas de nivel y bajan un nivel. Un camino de $s$ a $t$ al terminar la fase tiene entonces al menos $d$ aristas. Si tuviera exactamente $d$, todas subirían un nivel, o sea que serían aristas de nivel con capacidad residual, y eso contradice que el flujo es bloqueante. Por tanto tiene al menos $d + 1$ aristas. Como $d \le V - 1$, hay a lo sumo $V - 1$ fases.

**Dinic es correcto.** Termina cuando la BFS no alcanza $t$, o sea cuando no hay camino de aumento, y el Lema 2 dice que el flujo es máximo. $\square$

### 4.3 Push-relabel

**Invariante.** Para toda arista residual $(u,v)$: $h(u) \le h(v) + 1$, con $h(s) = V$ y $h(t) = 0$.

*Se cumple al empezar.* Las aristas que salen de $s$ están saturadas, así que no hay residuales salientes de $s$, y el resto parte en altura 0.

*Un empuje lo conserva.* Empujar por $(u,v)$ admisible puede crear la residual $(v,u)$, y $h(v) = h(u) - 1 \le h(u) + 1$.

*Un reetiquetado lo conserva.* Se hace con $h(u) \leftarrow 1 + \min h(v)$ sobre las residuales $(u,v)$, así que $h(u) \le h(v) + 1$ para todas ellas. Las aristas que **llegan** a $u$ no se rompen porque $h(u)$ solo sube.

*El relabel global lo conserva.* Sea $d_t(v)$ la distancia residual de $v$ a $t$ y $d_s(v)$ la de $v$ a $s$. Las nuevas alturas son $H(v) = d_t(v)$ si $v$ llega a $t$; si no, $V + d_s(v)$ si llega a $s$; si no, $2V - 1$. Sea $(u,v)$ residual:

- Si $v$ llega a $t$, entonces $u$ también y $d_t(u) \le d_t(v) + 1$.
- Si $v$ no llega a $t$ pero llega a $s$: cuando $u$ llega a $t$, $H(u) \le V - 1 \le H(v) + 1$; cuando no, $d_s(u) \le d_s(v) + 1$.
- Si $v$ no llega a ninguno, $H(v) = 2V - 1$ y $H(u) \le 2V - 1 \le H(v) + 1$.

**El relabel global no baja ninguna altura.** Por el invariante antes del cambio, sobre un camino residual más corto, $h(v) \le h(t) + d_t(v) = d_t(v)$, y del mismo modo $h(v) \le V + d_s(v)$. Y siempre $h \le 2V - 1$ (ver abajo). El código además lo comprueba con un `assert` en cada llamada.

*El gap lo conserva.* Sea $k < V$ la altura sin vértices (distintos de $s$), y sean los de altura en $(k, V)$ los que suben a $V + 1$. Sea $(u,v)$ residual con $u$ elevado. Como $h(u) \ge k + 1$, el invariante da $h(v) \ge k$, y como a la altura $k$ no hay nadie, $h(v) \ge k + 1$. Si $v$ no sube, entonces $h(v) \ge V$ (no está en $(k, V)$), y $V + 1 \le h(v) + 1$. Si $v$ también sube, ambos quedan en $V + 1$. Si el que sube es $v$, la desigualdad solo se afianza. $\square$

**Un reetiquetado es legal y las alturas están acotadas.** Un vértice activo (con exceso) tiene un camino residual hasta $s$: en el conjunto $A$ de los que se alcanzan desde él retrocediendo por aristas con flujo positivo, si no estuviera $s$, ninguna arista entraría a $A$ con flujo, y el exceso total de $A$ sería $-\text{(flujo que sale de } A) \le 0$, pero el vértice activo aporta exceso positivo; contradicción. Por tanto el activo tiene aristas residuales (el $\min$ existe), y por el invariante sobre ese camino de a lo sumo $V - 1$ aristas, $h(u) \le h(s) + V - 1 = 2V - 1$. Si no tiene aristas admisibles, todas sus residuales cumplen $h(v) \ge h(u)$, así que el reetiquetado sube estrictamente. Las alturas solo suben, no pasan de $2V - 1$, y entonces el total que suben es menor que $2V^2$ y las subidas son finitas.

**Los empujes son finitos.** Un empuje saturante por $(u,v)$ solo se repite después de un empuje de $v$ a $u$, y entre las dos las alturas de los extremos suben al menos 2; como no pasan de $2V - 1$, hay a lo sumo $2VE$ empujes saturantes. En FIFO, cada descarga hace a lo sumo un empuje no saturante, y partiendo la ejecución en pasadas sobre la cola y usando como potencial la mayor altura de un activo se obtiene que hay menos de $4V^3$ empujes no saturantes (con "reetiquetado" leído como cualquier subida de altura, porque lo que suben las alturas en total sigue siendo menor que $2V^2$).

**Push-relabel es correcto.** Cuando la cola se vacía, no hay vértices activos distintos de $s$ y $t$, y el preflujo es un flujo. Si hubiera un camino residual de $s$ a $t$, que podemos tomar simple (a lo sumo $V - 1$ aristas), el invariante daría $h(s) \le h(t) + V - 1 = V - 1 < V = h(s)$, una contradicción. Entonces no hay camino de aumento y el Lema 2 dice que el flujo es máximo, y su valor es el exceso final de $t$. $\square$

### 4.4 Qué se comprobó con código

- En 500 redes pequeñas al azar, Dinic y FIFO (con y sin gap, con y sin relabel global, en las cuatro combinaciones) dan el mismo valor que la fuerza bruta sobre todos los cortes, y en FIFO el invariante $h(u) \le h(v) + 1$ se verificó en cada paso.
- En las escaleras, el valor es el emparejamiento máximo $k(k+1)/2$: todas las escaleras se completan.
- En las 17 instancias medidas, el certificado del Teorema 1 pasó para los dos algoritmos y los dos valores coinciden.

---

## 5. Resultados

Los conteos son siempre los mismos al repetir la corrida. Los tiempos son el mejor de tres corridas, en milisegundos, y cambian de una ejecución a otra.

### 5.1 Escaleras bipartitas ($k$ escaleras, $V = k^2 + k + 2$)

**Dinic**

| $V$ | $E$ | valor | fases | $2\sqrt V + 1$ | aristas examinadas | exam. / $(E\sqrt V)$ | exam. / $(V^2E)$ | ms |
|---|---|---|---|---|---|---|---|---|
| 22 | 36 | 10 | 4 | 10,4 | 493 | 2,920 | $2{,}83 \cdot 10^{-2}$ | 0,07 |
| 74 | 136 | 36 | 8 | 18,2 | 3 485 | 2,979 | $4{,}68 \cdot 10^{-3}$ | 0,46 |
| 158 | 300 | 78 | 12 | 26,1 | 11 101 | 2,944 | $1{,}48 \cdot 10^{-3}$ | 1,49 |
| 274 | 528 | 136 | 16 | 34,1 | 25 453 | 2,912 | $6{,}42 \cdot 10^{-4}$ | 3,14 |
| 602 | 1 176 | 300 | 24 | 50,1 | 82 813 | 2,870 | $1{,}94 \cdot 10^{-4}$ | 10,37 |
| 1 058 | 2 080 | 528 | 32 | 66,1 | 192 461 | 2,845 | $8{,}27 \cdot 10^{-5}$ | 23,60 |

**Push-relabel FIFO**

| $V$ | saturantes | no saturantes | subidas (local + global + gap) | altura total | trabajo total | ms |
|---|---|---|---|---|---|---|
| 22 | 60 | 0 | 40 (20 + 20 + 0) | 70 | 306 | 0,08 |
| 74 | 236 | 0 | 208 (74 + 134 + 0) | 3 444 | 1 518 | 0,34 |
| 158 | 540 | 0 | 448 (158 + 290 + 0) | 6 786 | 3 408 | 0,88 |
| 274 | 946 | 0 | 794 (274 + 520 + 0) | 33 884 | 5 961 | 1,41 |
| 602 | 2 162 | 0 | 1 754 (602 + 1 152 + 0) | 28 080 | 13 507 | 3,19 |
| 1 058 | 3 822 | 0 | 3 110 (1 058 + 2 052 + 0) | 173 992 | 23 912 | 5,68 |

("trabajo total" suma empujes, subidas, avances de la arista actual, aristas recorridas para hallar el mínimo al reetiquetar, aristas de las BFS del relabel global y los $V$ vértices barridos por cada hueco del gap. Se explica en 7.)

### 5.2 Embudo

**Dinic**

| $V$ | $E$ | valor | fases | aristas examinadas | exam. / $(E\sqrt V)$ | exam. / $(V^2E)$ | ms |
|---|---|---|---|---|---|---|---|
| 50 | 211 | 355 | 3 | 2 939 | 1,970 | $5{,}57 \cdot 10^{-3}$ | 0,45 |
| 100 | 424 | 386 | 3 | 5 893 | 1,390 | $1{,}39 \cdot 10^{-3}$ | 0,92 |
| 200 | 848 | 433 | 4 | 15 085 | 1,258 | $4{,}45 \cdot 10^{-4}$ | 2,29 |
| 400 | 1 698 | 386 | 4 | 30 445 | 0,896 | $1{,}12 \cdot 10^{-4}$ | 4,86 |
| 800 | 3 398 | 517 | 4 | 60 613 | 0,631 | $2{,}79 \cdot 10^{-5}$ | 9,98 |

**Push-relabel FIFO**

| $V$ | saturantes | no saturantes | subidas (local + global + gap) | altura total | altura total / $2V^2$ | trabajo total | ms |
|---|---|---|---|---|---|---|---|
| 50 | 84 | 100 | 213 (89 + 84 + 40) | 2 587 | 0,517 | 3 151 | 0,55 |
| 100 | 132 | 166 | 355 (125 + 139 + 91) | 10 120 | 0,506 | 5 049 | 0,88 |
| 200 | 338 | 467 | 695 (317 + 378 + 0) | 40 717 | 0,509 | 11 606 | 2,15 |
| 400 | 599 | 803 | 1 617 (654 + 590 + 373) | 165 039 | 0,516 | 23 526 | 4,47 |
| 800 | 1 430 | 2 164 | 3 098 (1 568 + 1 530 + 0) | 645 620 | 0,504 | 52 261 | 11,38 |

### 5.3 Redes en capas al azar ($k = w$)

**Dinic**

| $V$ | $E$ | valor | fases | aristas examinadas | exam. / $E$ | exam. / $(V^2E)$ | ms |
|---|---|---|---|---|---|---|---|
| 18 | 36 | 20 | 2 | 337 | 9,4 | $2{,}89 \cdot 10^{-2}$ | 0,06 |
| 38 | 94 | 27 | 1 | 626 | 6,7 | $4{,}61 \cdot 10^{-3}$ | 0,12 |
| 66 | 252 | 44 | 1 | 1 084 | 4,3 | $9{,}88 \cdot 10^{-4}$ | 0,24 |
| 146 | 806 | 59 | 1 | 2 986 | 3,7 | $1{,}74 \cdot 10^{-4}$ | 0,63 |
| 258 | 1 916 | 83 | 1 | 12 626 | 6,6 | $9{,}90 \cdot 10^{-5}$ | 2,22 |
| 578 | 6 715 | 112 | 1 | 42 748 | 6,4 | $1{,}91 \cdot 10^{-5}$ | 6,67 |

**Push-relabel FIFO**

| $V$ | saturantes | no saturantes | subidas (local + global + gap) | altura total | trabajo total | ms |
|---|---|---|---|---|---|---|
| 18 | 24 | 32 | 46 (18 + 23 + 5) | 286 | 450 | 0,10 |
| 38 | 48 | 102 | 130 (38 + 61 + 31) | 1 360 | 1 129 | 0,24 |
| 66 | 69 | 90 | 79 (15 + 64 + 0) | 318 | 1 152 | 0,28 |
| 146 | 126 | 136 | 156 (12 + 144 + 0) | 960 | 2 801 | 0,66 |
| 258 | 257 | 206 | 550 (38 + 256 + 256) | 66 319 | 7 288 | 1,48 |
| 578 | 901 | 931 | 2 277 (578 + 1 123 + 576) | 340 614 | 64 444 | 8,68 |

### 5.4 Figuras

![Dinic contra sus cotas](ejercicio-08-fig1.png)

A la izquierda, las fases de Dinic en las escaleras entre las dos cotas: lo medido ($k$ fases, cerca de $\sqrt V$) queda unas dos veces debajo de $2\sqrt V + 1$ y muy lejos de $V - 1$. A la derecha, las aristas examinadas divididas entre cada cota: entre $E\sqrt V$ en las escaleras la razón es casi una constante (la cota es ajustada), y entre $V^2E$ en las tres familias cae sin parar.

![FIFO contra sus cotas](ejercicio-08-fig2.png)

A la izquierda, los empujes no saturantes (en las escaleras son 0, por eso no hay línea) quedan varios órdenes de magnitud bajo $4V^3$. A la derecha, lo que suben las alturas en total sigue de cerca a $2V^2$ en el embudo y en las capas grandes.

![Segundos contra conteos](ejercicio-08-fig3.png)

Segundos contra conteos de trabajo: en cada algoritmo quedan casi sobre una recta de pendiente 1, con un desplazamiento propio de cada familia.

---

## 6. Complejidad

### 6.1 Tiempo: qué cota se aplica a cada familia y qué tan cerca queda lo medido

Resumen de las cotas teóricas que usamos:

- **Dinic, caso general:** a lo sumo $V - 1$ fases (4.2), y cada fase cuesta $O(VE)$: la BFS cuesta $O(V + E)$; hay a lo sumo $E$ aumentos (cada uno satura una arista que no se recupera) de a lo sumo $V - 1$ aristas; y los punteros recorren cada lista una vez por fase, $2E$ posiciones. Total $O(V^2E)$.
- **Dinic, red unitaria:** menos de $2\sqrt V + 1$ fases y $O(E)$ por fase (cada arista entra en a lo sumo un camino que llega a $t$), o sea $O(E\sqrt V)$. La idea: después de $\lceil\sqrt V\rceil$ fases la distancia es al menos $\sqrt V + 1$; lo que falta por mandar se descompone en caminos sin vértices internos comunes, cada uno con al menos $\sqrt V$ vértices internos, así que faltan menos de $\sqrt V$ unidades, y cada fase siguiente manda al menos una.
- **Push-relabel FIFO:** $O(VE)$ de recorridos de listas (cada arista actual recorre su lista una vez por subida del vértice), menos de $2VE$ empujes saturantes, menos de $4V^3$ no saturantes, alturas totales menores que $2V^2$. El relabel global cuesta $O(V + E)$ y se hace cada $V$ reetiquetados (hay a lo sumo $2V$ llamadas, $O(VE)$ en total). El gap barre $V$ vértices por hueco, y con hasta $2V^2$ huecos eso es $O(V^3)$. Con $E \le V^2$, todo queda en $O(V^3)$.

| Familia | Algoritmo | Cota que se aplica | Qué se mide | Qué tan cerca |
|---|---|---|---|---|
| Escaleras | Dinic | $O(E\sqrt V)$ (red unitaria). $O(V^2E)$ también vale, pero es muy holgada | Fases $= k \approx \sqrt V$. Examinadas $/ (E\sqrt V)$ entre 2,85 y 2,98. Pendiente de examinadas contra $V$: 1,54 | **Ajustada salvo una constante $\approx 3$.** Las fases quedan a un factor 2 de $2\sqrt V + 1$. Contra $V^2E$ está lejísimo: $8 \cdot 10^{-5}$ con $V = 1058$ |
| Escaleras | FIFO | $O(V^3)$ | Todos los empujes son saturantes (con capacidad 1 un empuje siempre manda todo el exceso y satura). Empujes + subidas crece con pendiente 1,09 | Muy lejos: saturantes $/ 2VE$ baja de 0,038 a 0,001 y no saturantes valen 0 |
| Embudo | Dinic | Solo $O(V^2E)$ (capacidades hasta 100: no es unitaria) | 3 a 4 fases (contra $V - 1 = 799$). Examinadas $/ (V^2E)$ baja de $5{,}6 \cdot 10^{-3}$ a $2{,}8 \cdot 10^{-5}$. Pendiente 1,11 | Muy lejos: casi lineal. Incluso $E\sqrt V$, que aquí no está demostrada, no se alcanza (la razón baja de 1,97 a 0,63) |
| Embudo | FIFO | $O(V^3)$ | No saturantes $/ 4V^3$ baja de $2 \cdot 10^{-4}$ a $1 \cdot 10^{-6}$. Subidas $\approx 4V$. Pendiente de empujes + subidas: 1,04 | Muy lejos en empujes. **Pero la altura total sube $\approx 0{,}51\,(2V^2)$**: esa cota se alcanza a un factor 2 |
| Capas | Dinic | $O(V^2E)$ (capacidades hasta 10) | 1 a 2 fases. Examinadas $\approx$ 4 a 9 veces $E$ (una pasada por las aristas). Examinadas $/ (V^2E)$ de $2{,}9 \cdot 10^{-2}$ a $1{,}9 \cdot 10^{-5}$. Pendiente 1,43 | Muy lejos de $V^2E$. La pendiente 1,43 sale porque aquí $E \sim V^{1,5}$ y se hace una sola pasada |
| Capas | FIFO | $O(V^3)$ | No saturantes $/ 4V^3$ baja de $1{,}4 \cdot 10^{-3}$ a $1{,}2 \cdot 10^{-6}$. Pendiente de empujes + subidas: 0,97; de trabajo total: 1,32 | Muy lejos en empujes y subidas. El trabajo total crece más rápido porque cada relabel global recorre las $O(E)$ aristas |

**Observaciones.**

1. **Solo en las escaleras Dinic roza una cota**, y es la de las redes unitarias. En las otras dos familias casi todo ocurre en 1 a 4 fases, así que lo que cuenta es una o unas pocas pasadas sobre las aristas: de ahí las pendientes cercanas a 1. La cota $O(V^2E)$ es cierta para todo, pero no refleja lo que hacen estas redes.
2. **Push-relabel queda lejísimo de $V^3$.** La razón es el relabel global: un vértice que no puede mandar su exceso hacia $t$ recibe de golpe su altura final en vez de subir de a un escalón. Se ve en que las subidas son del orden de $V$ (no $V^2$) aunque la altura total sea del orden de $V^2$: cada vértice sube mucho, pero de una sola vez.
3. **La cota sobre lo que suben las alturas ($< 2V^2$) sí se alcanza** en el embudo: la altura total es casi exactamente $V^2$ (0,50–0,52 de $2V^2$). Es lógico: el exceso que no cabe por $t$ vuelve a $s$, y cada vértice que no llega a $t$ queda a altura cerca de $V$ más su distancia a $s$.
4. **En las escaleras todos los empujes de FIFO son saturantes.** Con capacidades 1, cada empuje manda el exceso entero (1 unidad) y satura la arista. La cota de empujes no saturantes es vacía allí.

### 6.2 Espacio

- **Dinic:** el grafo ocupa $O(V + E)$ (las listas de adyacencia suman $2E$ posiciones, y `dst` y `cap` tienen $2E$ entradas). Los niveles, los punteros y la cola de la BFS son $O(V)$. El camino que se arma durante la búsqueda es simple, porque los niveles suben estrictamente, y mide a lo sumo $V - 1$ aristas. En total **$O(V + E)$**.
- **Push-relabel FIFO:** las mismas estructuras del grafo, más exceso, altura, arista actual, marca de "en cola", la cola y la tabla `en_altura` (de $2V + 1$ posiciones), todo $O(V)$. En total **$O(V + E)$**.
- **Las medidas** solo añaden un diccionario de contadores, $O(1)$, y el certificado usa $O(V + E)$.

### 6.3 Costo de la verificación

El certificado hace una pasada por las aristas y una BFS inversa: $O(V + E)$, que no es más caro que ninguno de los dos algoritmos.

---

## 7. Segundos contra conteos

### 7.1 Los tiempos

Tiempos del mayor tamaño de cada familia (de las tablas anteriores):

| Familia | $V$ | Dinic (ms) | FIFO (ms) |
|---|---|---|---|
| Escaleras | 1 058 | 23,60 | 5,68 |
| Embudo | 800 | 9,98 | 11,38 |
| Capas | 578 | 6,67 | 8,68 |

Según los segundos, FIFO es unas 4 veces más rápido en las escaleras y algo más lento en el embudo y las capas.

### 7.2 Por qué los conteos son más fiables

1. **Un conteo es lo que la cota dice.** $O(E\sqrt V)$ o $O(V^3)$ cuentan operaciones, no segundos. Dividir lo medido entre la cota tiene sentido solo si lo medido son operaciones. Así vimos que en las escaleras $\text{examinadas}/(E\sqrt V)$ se mantiene entre 2,85 y 2,98 (la cota es ajustada), y que contra $V^2E$ la razón cae unas 340 veces. Con segundos no se puede separar el exponente de la constante.
2. **Un conteo es reproducible bit a bit.** Corrimos cinco veces la misma instancia grande de cada familia: los conteos fueron idénticos todas las veces, y los segundos variaron:

   | Familia | Conteo de Dinic | ms Dinic (mín. a máx.) | ms FIFO (mín. a máx.) |
   |---|---|---|---|
   | Escaleras | 192 461 siempre | 23,0 a 26,6 (1,15×) | 5,8 a 6,3 (1,10×) |
   | Embudo | 60 613 siempre | 9,1 a 10,6 (1,16×) | 10,6 a 11,3 (1,07×) |
   | Capas | 42 748 siempre | 6,6 a 7,4 (1,12×) | 8,5 a 9,9 (1,16×) |

   En esta corrida la variación fue de 7 % a 16 %, y en otra ejecución anterior, con la máquina más cargada, llegamos a ver hasta $1{,}88\times$. Eso es suficiente para cambiar quién gana cuando dos algoritmos están a menos de un factor 2.
3. **Los segundos mezclan el algoritmo con la máquina.** Dependen del lenguaje (Python tiene un costo constante alto por operación), de la caché, de la carga y de cómo se arman las estructuras. Los tiempos por operación no son iguales: Dinic tarda entre 123 y 224 ns por arista examinada, y FIFO entre 135 y 262 ns por unidad de trabajo. Esa constante cambia de una familia a otra, y una cota asintótica no dice nada sobre ella.
4. **Un conteo permite mirar cada ingrediente de la demostración por separado.** Las fases por un lado y el costo por fase por otro, o los saturantes y los no saturantes, con su cota cada uno. El tiempo los junta en un solo número.
5. **Con tamaños chicos, los segundos están dominados por costos fijos** (crear listas, llamar funciones), que no tienen nada que ver con la cota.

### 7.3 Una advertencia: un conteo solo es fiable si cuenta todo

Si en push-relabel contáramos únicamente empujes y subidas, que es lo que pide el enunciado, la pendiente en las capas saldría 0,97 y concluiríamos que el algoritmo es lineal. Pero el tiempo crece con pendiente más alta, porque cada relabel global es una BFS completa de $O(V + E)$ y en esa familia $E \sim V^{1,5}$. Al incluir en el "trabajo total" las aristas que recorre el relabel global, los avances de la arista actual, la búsqueda del mínimo y el barrido del gap, la pendiente sube a 1,32 y el trabajo explica el tiempo mucho mejor (ver la figura 3): en cada algoritmo los puntos quedan casi en una recta de pendiente 1. **El conteo es fiable cuando incluye todas las operaciones que la cota esconde, no solo las más vistosas.**

También por eso la comparación entre algoritmos con conteos funciona razonablemente aunque las unidades sean distintas. En los tres mayores tamaños, el cociente de conteos entre Dinic y FIFO (192 461 contra 23 912; 60 613 contra 52 261; 42 748 contra 64 444) ordena a los algoritmos igual que los segundos (23,6 contra 5,7 ms; 10,0 contra 11,4 ms; 6,7 contra 8,7 ms), aunque cada unidad de trabajo de FIFO cuesta casi el doble que cada arista examinada de Dinic.

---

## 8. Resumen

- Implementamos Dinic y push-relabel FIFO con relabel global y gap con contadores, y los corrimos en tres familias con 5 o 6 tamaños cada una. Cada resultado se verificó con un certificado de optimalidad (flujo factible + corte de igual capacidad), y además se compararon contra la fuerza bruta en 500 redes pequeñas.
- **Correctitud:** si no hay camino de aumento en la residual, el flujo es máximo, porque el conjunto alcanzable desde $s$ da un corte de capacidad igual al flujo. Dinic termina cuando la BFS no llega a $t$, y la distancia sube en cada fase. Push-relabel conserva el invariante $h(u) \le h(v) + 1$ (también con el relabel global y el gap), y al terminar $h(s) = V$ impide un camino de $s$ a $t$.
- **Dinic en las escaleras** (red unitaria): $k \approx \sqrt V$ fases y $\approx 3\,E\sqrt V$ aristas examinadas. La cota $O(E\sqrt V)$ es ajustada salvo una constante, y las fases quedan a un factor 2 de $2\sqrt V + 1$. En el embudo y en las capas solo se aplica $O(V^2E)$, y se hacen 1 a 4 fases, con costo casi lineal en el tamaño: muy lejos de la cota.
- **Push-relabel FIFO** queda muy por debajo de $O(V^3)$ en las tres familias (empujes no saturantes del orden de $10^{-3}$ a $10^{-6}$ de $4V^3$), por el relabel global. La única cota que se alcanza es la de lo que suben las alturas en total, que en el embudo vale casi exactamente la mitad de $2V^2$.
- **Segundos contra conteos:** los conteos son idénticos en cada corrida y son lo que las cotas expresan, mientras que los segundos variaron de 7 % a 88 % y mezclan el algoritmo con la máquina. A cambio, un conteo solo es fiable si incluye todo el trabajo: contar únicamente empujes y subidas dejaba fuera las búsquedas del relabel global, que son las que explican el tiempo.
