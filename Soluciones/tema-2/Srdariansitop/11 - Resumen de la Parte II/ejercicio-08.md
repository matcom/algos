# Pregunta 8: 

**[implementar y medir]** (capítulos 13 y 14) Corre Dinic (capítulo 13, §8) y push-relabel FIFO con relabel global y gap (capítulo 14, §9 y §11) sobre tres familias: las escaleras bipartitas del capítulo 13, §12, el embudo del capítulo 14, §11, y redes en capas al azar. Cuenta fases y aristas examinadas en Dinic, y empujes y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para cada familia y cada algoritmo, di cuál de las cotas $O(E \sqrt V)$, $O(V^2 E)$ y $O(V^3)$ se aplica y qué tan cerca queda lo medido. Informa los tiempos también, y explica por qué los conteos son más fiables que los segundos para comparar con las cotas.

---

## Las implementaciones

**Dinic** (capítulo 13, §8). Cada fase hace una BFS de niveles en la residual y un flujo bloqueante con DFS y puntero de arista actual, que solo avanza cuando el arco no sirve. Cuenta las **fases** y las **aristas examinadas**: cada arco que mira la BFS y cada arco que mira la DFS.

**Push-relabel FIFO** (capítulo 14, §9) con las heurísticas de la §11:

- empieza con $h(s) = V$ y satura los arcos que salen de $s$;
- los vértices activos esperan en una cola FIFO; cada uno se descarga entero con su arista actual, y si se acaba la lista sube a $1 + \min h$ de sus vecinos residuales, vuelve la arista actual al principio y sigue;
- **relabel global**: al empezar y cada $V$ subidas, una BFS hacia atrás desde $t$ (y desde $s$ con base $V$ para lo que no llega a $t$, y $2V - 1$ para el resto). Solo sube alturas, así que el etiquetado sigue siendo válido: el máximo de dos etiquetados válidos es válido;
- **gap**: si una altura $h < V$ se queda vacía después de una subida, todo $w \ne s$ con $h < h(w) < V$ pasa a $V + 1$.

Cuenta **empujes** (saturantes y no saturantes), **subidas** de altura y relabels globales, y además las aristas examinadas (cada consulta a la arista actual, los vecinos que recorre cada subida y los arcos de las BFS globales), para poder comparar con Dinic en la misma unidad.

**Las familias.**

- **Escaleras** (capítulo 13, §12): bloques $m = 1, \dots, k$, el bloque $m$ con $x_0, \dots, x_{m-1}$ e $y_0, \dots, y_{m-1}$, las aristas $x_i y_{i-1}$ (primera en la lista) y $x_i y_i$, y la fuente mira a $x_0$ de cada bloque al final. Todo con capacidad 1, $V = k^2 + k + 2$. Con $k = 4, 8, 16, 32, 64$.
- **Embudo** (capítulo 14, §11): $s = 0$, $t = n - 1$, $4n$ arcos al azar de capacidad hasta 100 que no entran a $s$ ni salen de $t$, $n/4$ arcos desde $s$ de capacidad 100 y solo 5 arcos hacia $t$. Mucho flujo entra y poco puede salir: el exceso tiene que volver a $s$. Con $n = 50, 100, 200, 400, 800$. Los arcos al azar los genera este script, con la receta de la §11.
- **Capas al azar**: $k$ capas de $w$ vértices, $s$ unido a la primera, la última a $t$, y cada arco entre capas vecinas con probabilidad $\frac12$, capacidades de 1 a 100. Con $(k, w) = (3, 4), (4, 8), (6, 12), (8, 20), (10, 32)$.

En las 15 redes los dos algoritmos dan el mismo valor de flujo.

## Las cotas que se aplican

| familia | Dinic | push-relabel FIFO |
|---|---|---|
| escaleras | $O(E\sqrt V)$: es una red unitaria (capacidades 1, cada $x$ tiene una sola entrada y cada $y$ una sola salida), §12 | $O(V^3)$, §9 |
| embudo | $O(V^2 E)$: a lo sumo $V - 1$ fases (Lema 3) de costo $O(VE)$ (§11) | $O(V^3)$ |
| capas al azar | $O(V^2 E)$ | $O(V^3)$ |

Las heurísticas no cambian la cota de FIFO: solo suben alturas sin pasar de $2V - 1$, que es lo que usa el análisis. En las escaleras la cota $O(V^3)$ de push-relabel es la única que da el capítulo; la de redes unitarias es de Dinic.

## Lo medido

| familia | $V$ | $E$ | fases | Dinic: examinadas | $/E\sqrt V$ | $/V^2E$ | PR: empujes | subidas | $(\text{emp.} + \text{sub.})/V^3$ |
|---|---|---|---|---|---|---|---|---|---|
| escaleras | 22 | 36 | 4 | 493 | 2.920 | $2.83 \cdot 10^{-2}$ | 70 | 20 | $8.45 \cdot 10^{-3}$ |
| | 74 | 136 | 8 | 3 485 | 2.979 | $4.68 \cdot 10^{-3}$ | 274 | 74 | $8.59 \cdot 10^{-4}$ |
| | 274 | 528 | 16 | 25 453 | 2.912 | $6.42 \cdot 10^{-4}$ | 1 086 | 274 | $6.61 \cdot 10^{-5}$ |
| | 1 058 | 2 080 | 32 | 192 461 | 2.845 | $8.27 \cdot 10^{-5}$ | 4 400 | 1 058 | $4.61 \cdot 10^{-6}$ |
| | 4 162 | 8 256 | 64 | 1 491 853 | 2.801 | $1.04 \cdot 10^{-5}$ | 17 720 | 4 162 | $3.04 \cdot 10^{-7}$ |
| embudo | 50 | 217 | 3 | 3 015 | 1.965 | $5.56 \cdot 10^{-3}$ | 202 | 61 | $2.10 \cdot 10^{-3}$ |
| | 100 | 430 | 3 | 5 956 | 1.385 | $1.39 \cdot 10^{-3}$ | 439 | 142 | $5.81 \cdot 10^{-4}$ |
| | 200 | 855 | 4 | 15 239 | 1.260 | $4.46 \cdot 10^{-4}$ | 933 | 323 | $1.57 \cdot 10^{-4}$ |
| | 400 | 1 705 | 2 | 16 873 | 0.495 | $6.19 \cdot 10^{-5}$ | 1 985 | 726 | $4.24 \cdot 10^{-5}$ |
| | 800 | 3 405 | 5 | 74 498 | 0.774 | $3.42 \cdot 10^{-5}$ | 4 995 | 2 014 | $1.37 \cdot 10^{-5}$ |
| capas | 14 | 20 | 1 | 86 | 1.149 | $2.19 \cdot 10^{-2}$ | 20 | 5 | $9.11 \cdot 10^{-3}$ |
| | 34 | 102 | 1 | 436 | 0.733 | $3.70 \cdot 10^{-3}$ | 78 | 7 | $2.16 \cdot 10^{-3}$ |
| | 74 | 385 | 1 | 2 566 | 0.775 | $1.22 \cdot 10^{-3}$ | 210 | 34 | $6.02 \cdot 10^{-4}$ |
| | 162 | 1 458 | 1 | 9 584 | 0.516 | $2.50 \cdot 10^{-4}$ | 620 | 162 | $1.84 \cdot 10^{-4}$ |
| | 322 | 4 660 | 1 | 14 244 | 0.170 | $2.95 \cdot 10^{-5}$ | 477 | 23 | $1.50 \cdot 10^{-5}$ |

**Escaleras.** Dinic hace exactamente $k$ fases, como en la §12: $k \approx \sqrt V$, la mitad de la cota $2\sqrt V + 1$ (130.0 con $V = 4\,162$, contra 64). Las aristas examinadas se quedan en $2.8$ a $3.0$ veces $E\sqrt V$ en los cinco tamaños: la razón **no baja**, así que la cota $O(E\sqrt V)$ se alcanza en orden, con constante cerca de 3. Esta familia está hecha para eso. Contra $V^2 E$ la razón cae de $2.8 \cdot 10^{-2}$ a $1.0 \cdot 10^{-5}$: esa cota, que también vale, está muy lejos. Push-relabel no hace ningún empuje no saturante (con capacidades 1 y excesos enteros, todo empuje manda 1 y satura) y sube cada vértice una sola vez en promedio: empujes más subidas son $5.3\,V$ con $V = 4\,162$, lineal, y la razón contra $V^3$ cae a $3 \cdot 10^{-7}$.

**Embudo.** Dinic hace entre 2 y 5 fases, muy lejos de $V - 1$, y examina $3.4 \cdot 10^{-5}\, V^2 E$ con $V = 800$; la razón contra $V^2 E$ cae con el tamaño, así que la cota está lejos y cada vez más. Push-relabel hace unas $9\,V$ operaciones ($4\,995 + 2\,014$ con $V = 800$): es la familia donde, según la §11, la versión sin heurísticas sube las alturas hasta $V$ una por una (allí, $1.5\,V^2$ operaciones con mayor etiqueta). El relabel global y el gap las suben de golpe, y lo medido queda en $1.4 \cdot 10^{-5}\, V^3$.

**Capas al azar.** Dinic termina en **una** fase en los cinco tamaños: todos los caminos de $s$ a $t$ tienen el mismo largo, y el primer flujo bloqueante ya es máximo. En cuatro de las cinco redes el corte mínimo son los arcos que salen de $s$ o los que entran a $t$ (el flujo iguala su capacidad total: 335, 531, 938 y 1 295), y en la más chica el corte está en el medio (flujo 33, con 103 saliendo de $s$ y 222 entrando a $t$). Push-relabel hace pocas subidas (23 con $V = 322$). Las dos cotas, $O(V^2 E)$ y $O(V^3)$, quedan a 4 y 5 órdenes de magnitud.

En resumen, la única cota que lo medido alcanza en orden es $O(E \sqrt V)$ de Dinic en las escaleras. Las cotas $O(V^2 E)$ y $O(V^3)$ son de peor caso y estas familias no se acercan: la razón medida/cota cae con el tamaño en las tres.

## Los tiempos, y por qué los conteos son más fiables

| familia, $V$ | Dinic: examinadas | Dinic: ms | PR: examinadas | PR: ms |
|---|---|---|---|---|
| escaleras, 4 162 | 1 491 853 | 320.7 | 84 042 | 38.1 |
| embudo, 800 | 74 498 | 20.1 | 67 601 | 21.4 |
| capas, 322 | 14 244 | 3.3 | 12 572 | 2.2 |

(Mediana de 3 corridas; la tabla completa de tiempos está en `salida.txt`.) Con la misma unidad, las aristas examinadas, los dos algoritmos están parejos en el embudo y las capas, y en las escaleras Dinic examina 18 veces más: es la familia hecha para obligarlo a hacer $\sqrt V$ fases. Los tiempos siguen la misma tendencia, pero con otras proporciones (8 veces en las escaleras).

Los conteos son más fiables que los segundos para compararlos con las cotas porque:

1. **Las cotas hablan de operaciones**, no de segundos: $O(V^3)$ cuenta empujes y subidas. Los segundos son operaciones por el costo de cada una, y ese costo no se conoce y no es constante.
2. **Los conteos son exactos y reproducibles.** Tres corridas sobre la misma red dan los mismos conteos. Los tiempos cambian de una corrida a otra: diez corridas de push-relabel sobre el embudo de $V = 200$ tardan de 2.9 a 4.2 ms, una variación del 46 %, y cada ejecución del script da otros números. Dependen de la máquina, de los otros procesos, de la caché y del recolector de basura de Python.
3. **El costo por operación cambia entre algoritmos y entre tamaños.** La DFS recursiva de Dinic paga llamadas a función de Python, y push-relabel paga su cola y sus listas. En redes chicas el tiempo es casi todo costo fijo (0.0 ms en la más chica). Comparar segundos mezcla el algoritmo con la implementación.

Los segundos responden otra pregunta, cuál conviene usar en esta máquina, y para eso sí sirven.

**Conclusión.** En las escaleras, Dinic hace $k \approx \sqrt V$ fases y examina unas $3\,E\sqrt V$ aristas en todos los tamaños: es la única familia y la única cota ($O(E\sqrt V)$, red unitaria) donde lo medido se queda a una constante. En el embudo y en las capas se aplican $O(V^2E)$ a Dinic y $O(V^3)$ a push-relabel FIFO, y lo medido queda varios órdenes de magnitud por debajo, con la distancia creciendo con $V$. Push-relabel con relabel global y gap hace un número de operaciones casi lineal en las tres familias. Los conteos se comparan con las cotas; los tiempos varían entre corridas y mezclan el algoritmo con el costo de cada operación en Python.

## Código

`extra 08/generate.py` implementa Dinic y push-relabel FIFO con relabel global y gap, con sus contadores, y los generadores de las tres familias. Comprueba que los dos dan el mismo flujo en las 15 redes. La salida está en `salida.txt`; los tiempos cambian en cada ejecución y los conteos no.

**`fig1_conteos_contra_cotas.png` (lo medido).** Para cada familia, en escala logarítmica: las aristas examinadas por Dinic (azul), los empujes más subidas de push-relabel (naranja) y las curvas $E\sqrt V$, $V^3$ y $V^2E$. En las escaleras, la curva de Dinic es paralela a $E\sqrt V$; en las tres familias, lo medido se aleja de $V^3$ y $V^2E$.

**`fig2_fases_y_tiempos.png` (fases y tiempos).** A la izquierda, las fases de Dinic por familia contra $2\sqrt V + 1$: las escaleras suben como $\sqrt V$, el embudo se queda entre 2 y 5 y las capas en 1. A la derecha, el tiempo de push-relabel contra el de Dinic en cada red, con la diagonal de igual tiempo: las escaleras grandes quedan bien por debajo (push-relabel más rápido) y el resto cerca de la diagonal.
