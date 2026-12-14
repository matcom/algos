# Ejercicio 8: Dinic contra push-relabel FIFO

## Enunciado

**[implementar y medir]** (capítulos 13 y 14) Corre Dinic (capítulo 13, §8) y
push-relabel FIFO con relabel global y gap (capítulo 14, §9 y §11) sobre tres
familias: las escaleras bipartitas del capítulo 13, §12, el embudo del capítulo 14,
§11, y redes en capas al azar. Cuenta fases y aristas examinadas en Dinic, y empujes
y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para
cada familia y cada algoritmo, di cuál de las cotas $O(E \sqrt V)$, $O(V^2 E)$ y
$O(V^3)$ se aplica y qué tan cerca queda lo medido. Informa los tiempos también, y
explica por qué los conteos son más fiables que los segundos para comparar con las
cotas.

## Respuesta corta

- **Escaleras bipartitas.** Son redes unitarias, así que a Dinic se le aplica $O(E\sqrt V)$, y
  la alcanza: hace exactamente $k \approx \sqrt V$ fases, y las aristas examinadas divididas
  entre $E\sqrt V$ se quedan en $2{,}8$ para todos los tamaños. A FIFO solo se le aplica
  $O(V^3)$, y queda muy lejos: hace unas $12{,}5\,E$ operaciones, lineal.
- **Embudo.** Las capacidades no son unitarias. A Dinic se le aplica $O(V^2 E)$ y a FIFO
  $O(V^3)$. Los dos quedan lejísimos: Dinic hace 3 o 4 fases y unas $18\,E$ aristas
  examinadas, y FIFO entre $14\,E$ y $19\,E$ operaciones. Los cocientes con las cotas bajan
  como $1/V^2$.
- **Capas al azar** (con el corte mínimo en el medio). Dinic: $O(V^2 E)$; las fases crecen
  (de 2 a 12) y el trabajo crece como $V^{2{,}1}$, contra $V^{3{,}5}$ de la cota. FIFO:
  $O(V^3)$; el trabajo crece como $V^{1{,}56}$, casi lo mismo que $E \sim V^{1{,}52}$.
- **Las heurísticas son casi todo.** Sin relabel global ni gap, FIFO hace unas $13{,}6\,V^2$
  operaciones en el embudo; con ellas, unas $16\,E$. Hacer el relabel global en cada pasada
  en lugar de cada $V$ reetiquetados cuesta entre 2 y 5 veces más.
- **Conteos y segundos.** Los conteos son los mismos en cada corrida y son lo que cuentan
  las demostraciones. Los segundos cambiaron hasta el doble entre corridas del mismo
  script, y mezclan el costo por operación, que no es igual entre los dos algoritmos
  (en las escaleras, 162 ns por arista de Dinic contra 348 ns por operación de FIFO).

## Modelo: qué se cuenta

Las tres cotas cuentan operaciones elementales, salvo constantes. Para compararlas con
una medición hace falta contar las mismas operaciones que cuentan las demostraciones.

**Dinic.** Se cuentan las **fases** y las **aristas examinadas**: cada vez que la BFS de
niveles mira una arista de una lista de adyacencia, y cada vez que la búsqueda en
profundidad mira la arista del puntero actual. Son los "pasos" que acota el lema del
costo de una fase ($O(VE)$ por fase en general, $O(E)$ en redes unitarias).

**Push-relabel FIFO.** Se cuentan los **empujes** (saturantes y no saturantes), los
**reetiquetados** y las **subidas de altura**: cada vez que la altura de un vértice sube,
sea por un reetiquetado, por un relabel global o por un gap. Para comparar con $O(V^3)$
se usa el **trabajo**: empujes, más reetiquetados, más aristas miradas (por el puntero
de arista actual, por el mínimo de cada reetiquetado y por las BFS del relabel global),
más $V$ por cada gap, que es lo que cuesta el barrido de vértices del gap.

Las cotas que se pueden aplicar son estas:

| cota | a quién | condición |
|:---|:---|:---|
| $O(E\sqrt V)$ | Dinic | red unitaria (capacidades 1 y grado de entrada o salida 1) |
| $O(V^2 E)$ | Dinic | cualquier red |
| $O(V^3)$ | FIFO | cualquier red; con relabel global cada $V$ reetiquetados se mantiene |

$O(E\sqrt V)$ es un teorema sobre Dinic: el libro no lo demuestra para push-relabel, así
que a FIFO en las escaleras solo se le aplica $O(V^3)$ (y la genérica $O(V^2E)$, que en
estas familias es del mismo orden o peor).

## Los algoritmos

Los dos están en [`codigo/ej08_flujos.py`](codigo/ej08_flujos.py), sobre la misma red
residual en pares (la inversa de la arista $k$ es $k \oplus 1$).

- **Dinic** es el del capítulo 13: BFS de niveles y flujo bloqueante con puntero de
  arista actual, que avanza solo cuando la arista ya no sirve en la fase.
- **FIFO** descarga los vértices activos en orden de cola, con arista actual. Un vértice
  reetiquetado vuelve al final de la cola. Lleva las dos heurísticas del capítulo 14:
  - **relabel global** al empezar y después cada $V$ reetiquetados: dos BFS hacia atrás
    desde $t$ y desde $s$, que ponen las alturas en las distancias residuales;
  - **gap**: si al reetiquetar un vértice su altura vieja $k < V$ queda vacía, todos los
    que están entre $k$ y $V$ suben a $V + 1$.

## Las tres familias

- **Escaleras bipartitas** (capítulo 13, §12): $k$ escaleras de largos $1, \dots, k$, ordenadas
  para que cada escalera se complete en su propia fase. $V = k^2 + k + 2$ y $E \approx 2V$.
  Tamaños $k = 8, 16, 24, 32, 48, 64$.
- **Embudo** (capítulo 14, §11): $4V$ aristas al azar de capacidad hasta 100; $s$ inyecta
  por $V/4$ aristas de capacidad 100, y solo 5 aristas llegan a $t$. $E \approx 4{,}25\,V$.
  Tamaños $V = 100, \dots, 1600$.
- **Capas al azar** (capítulo 13, §8): $k$ capas de $w$ vértices con $w = k$, y cada arista
  entre capas consecutivas está con probabilidad 1/2. $V \approx w^2$ y $E \approx w^3/2 \sim V^{1{,}5}$.
  Tamaños $w = 8, 12, 16, 20, 24, 30$.

El generador de capas del capítulo 13 pone capacidades al azar también en las aristas de
$s$ y hacia $t$. Así el corte mínimo es siempre el de alrededor de $s$, porque el medio
tiene muchas más aristas, y Dinic termina en **una sola fase** (el script lo muestra para
$w = 30$). Para que la familia diga algo, las aristas de $s$ y hacia $t$ valen
$100\,w$, y el corte mínimo queda adentro.

## Lo que se mide

Dinic (el trabajo es el número de aristas examinadas):

| familia | $V$ | $E$ | fases | aristas examinadas | $/(E\sqrt V)$ | $/(V^2E)$ | ms |
|:---|---:|---:|---:|---:|---:|---:|---:|
| escaleras | 74 | 136 | 8 | 3 485 | 2,98 | $4{,}7 \cdot 10^{-3}$ | 0,7 |
| escaleras | 274 | 528 | 16 | 25 453 | 2,91 | $6{,}4 \cdot 10^{-4}$ | 4,7 |
| escaleras | 602 | 1 176 | 24 | 82 813 | 2,87 | $1{,}9 \cdot 10^{-4}$ | 15,1 |
| escaleras | 1 058 | 2 080 | 32 | 192 461 | 2,84 | $8{,}3 \cdot 10^{-5}$ | 34,4 |
| escaleras | 2 354 | 4 656 | 48 | 636 205 | 2,82 | $2{,}5 \cdot 10^{-5}$ | 110,4 |
| escaleras | 4 162 | 8 256 | 64 | 1 491 853 | 2,80 | $1{,}0 \cdot 10^{-5}$ | 241,5 |
| embudo | 100 | 425 | 4 | 7 600 | 1,79 | $1{,}8 \cdot 10^{-3}$ | 1,4 |
| embudo | 200 | 851 | 3 | 11 862 | 0,99 | $3{,}5 \cdot 10^{-4}$ | 2,3 |
| embudo | 400 | 1 696 | 4 | 30 386 | 0,90 | $1{,}1 \cdot 10^{-4}$ | 6,2 |
| embudo | 800 | 3 400 | 4 | 61 041 | 0,63 | $2{,}8 \cdot 10^{-5}$ | 12,8 |
| embudo | 1 600 | 6 796 | 4 | 121 504 | 0,45 | $7{,}0 \cdot 10^{-6}$ | 26,1 |
| capas | 66 | 248 | 2 | 2 971 | 1,47 | $2{,}8 \cdot 10^{-3}$ | 0,7 |
| capas | 146 | 801 | 4 | 16 823 | 1,74 | $9{,}9 \cdot 10^{-4}$ | 4,0 |
| capas | 258 | 1 984 | 7 | 71 069 | 2,23 | $5{,}4 \cdot 10^{-4}$ | 16,3 |
| capas | 402 | 3 875 | 8 | 163 371 | 2,10 | $2{,}6 \cdot 10^{-4}$ | 37,3 |
| capas | 578 | 6 630 | 12 | 391 274 | 2,45 | $1{,}8 \cdot 10^{-4}$ | 89,4 |
| capas | 902 | 13 251 | 10 | 723 645 | 1,82 | $6{,}7 \cdot 10^{-5}$ | 189,1 |

FIFO con relabel global y gap:

| familia | $V$ | empujes | no saturantes | reetiquetados | subidas | trabajo | $/E$ | $/V^3$ | ms |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| escaleras | 74 | 236 | 0 | 74 | 208 | 1 620 | 11,9 | $4{,}0 \cdot 10^{-3}$ | 0,6 |
| escaleras | 274 | 946 | 0 | 274 | 794 | 6 387 | 12,1 | $3{,}1 \cdot 10^{-4}$ | 2,4 |
| escaleras | 602 | 2 162 | 0 | 602 | 1 754 | 14 517 | 12,3 | $6{,}7 \cdot 10^{-5}$ | 5,5 |
| escaleras | 1 058 | 3 822 | 0 | 1 058 | 3 110 | 25 682 | 12,3 | $2{,}2 \cdot 10^{-5}$ | 9,6 |
| escaleras | 2 354 | 8 726 | 0 | 2 354 | 6 963 | 58 213 | 12,5 | $4{,}5 \cdot 10^{-6}$ | 21,1 |
| escaleras | 4 162 | 15 640 | 0 | 4 162 | 12 354 | 103 781 | 12,6 | $1{,}4 \cdot 10^{-6}$ | 36,1 |
| embudo | 100 | 421 | 249 | 202 | 483 | 7 952 | 18,7 | $8{,}0 \cdot 10^{-3}$ | 1,8 |
| embudo | 200 | 776 | 461 | 333 | 714 | 12 179 | 14,3 | $1{,}5 \cdot 10^{-3}$ | 2,9 |
| embudo | 400 | 1 582 | 921 | 651 | 1 422 | 24 313 | 14,3 | $3{,}8 \cdot 10^{-4}$ | 6,4 |
| embudo | 800 | 3 460 | 2 103 | 1 530 | 3 586 | 54 335 | 16,0 | $1{,}1 \cdot 10^{-4}$ | 14,5 |
| embudo | 1 600 | 7 656 | 4 649 | 3 310 | 7 477 | 125 148 | 18,4 | $3{,}1 \cdot 10^{-5}$ | 32,1 |
| capas | 66 | 401 | 188 | 66 | 155 | 3 354 | 13,5 | $1{,}2 \cdot 10^{-2}$ | 0,8 |
| capas | 146 | 1 232 | 537 | 152 | 385 | 10 200 | 12,7 | $3{,}3 \cdot 10^{-3}$ | 2,2 |
| capas | 258 | 3 262 | 1 476 | 285 | 582 | 25 676 | 12,9 | $1{,}5 \cdot 10^{-3}$ | 5,5 |
| capas | 402 | 6 895 | 3 066 | 811 | 1 623 | 76 303 | 19,7 | $1{,}2 \cdot 10^{-3}$ | 15,2 |
| capas | 578 | 12 837 | 5 531 | 1 590 | 2 507 | 150 022 | 22,6 | $7{,}8 \cdot 10^{-4}$ | 30,5 |
| capas | 902 | 20 394 | 7 321 | 1 468 | 2 845 | 197 794 | 14,9 | $2{,}7 \cdot 10^{-4}$ | 41,1 |

Los exponentes, calculados entre el tamaño menor y el mayor de cada familia:

| familia | $E$ | fases de Dinic | trabajo de Dinic | trabajo de FIFO | $E\sqrt V$ | $V^2E$ | $V^3$ |
|:---|---:|---:|---:|---:|---:|---:|---:|
| escaleras | $V^{1{,}02}$ | $V^{0{,}52}$ | $V^{1{,}50}$ | $V^{1{,}03}$ | $V^{1{,}5}$ | $V^{3}$ | $V^3$ |
| embudo | $V^{1{,}00}$ | constante | $V^{1{,}00}$ | $V^{0{,}99}$ | $V^{1{,}5}$ | $V^{3}$ | $V^3$ |
| capas | $V^{1{,}52}$ | $V^{0{,}62}$ | $V^{2{,}10}$ | $V^{1{,}56}$ | $V^{2}$ | $V^{3{,}5}$ | $V^3$ |

![Trabajo contado de Dinic, en línea llena, y de FIFO, en línea punteada, contra V en ejes logarítmicos, para las tres familias. Dinic en las escaleras sube más empinado que FIFO; en el embudo los dos van casi juntos.](codigo/figuras/ej08_conteos.svg)

## Qué cota se aplica y qué tan cerca queda

![Cocientes entre lo medido y la cota aplicable, en ejes logarítmicos. Dinic sobre E por raíz de V en las escaleras es una recta horizontal en 2,8; todos los demás cocientes bajan.](codigo/figuras/ej08_cocientes.svg)

**Dinic en las escaleras: $O(E\sqrt V)$, y se alcanza.** La red bipartita es unitaria, y el
teorema da menos de $2\sqrt V + 1$ fases de costo $O(E)$. Las escaleras son la familia que
el capítulo 13 construyó para forzar fases: la escalera $m$ tiene su único camino de
aumento de largo $2m + 1$, así que con $k$ escaleras hay exactamente $k$ fases (el script lo
comprueba para $k \le 11$), y $k \approx \sqrt V$. Cada fase examina unas $2{,}8\,E$ aristas
($1\,491\,853 / 64 \approx 23\,300 \approx 2{,}8 \cdot 8\,256$). El cociente con $E\sqrt V$ va de
$2{,}98$ a $2{,}80$: en esta familia Dinic cuesta $\Theta(E\sqrt V)$, y la cota es ajustada
salvo la constante. La cota $O(V^2E)$ también vale, pero queda a un factor $V^{1{,}5}$.

**Dinic en el embudo y en las capas: $O(V^2E)$, y queda lejos.** Ninguna de las dos es
unitaria. La cota sale de $V - 1$ fases de $O(VE)$ cada una, y las dos cosas se pierden:

- En el **embudo** hay 3 o 4 fases para todos los tamaños: $t$ está a pocos pasos de $s$
  y la distancia no puede subir mucho. Y una fase no cuesta $VE$, porque el término $VE$
  del lema viene de hasta $E$ aumentos por caminos de hasta $V$ aristas, y aquí hay unos
  20 aumentos en total, por caminos cortos. El trabajo es unas $18\,E$, lineal; el
  cociente con $V^2E$ baja como $1/V^2$.
- En las **capas** las fases sí crecen, de 2 a 12 (como $V^{0{,}62}$), porque al
  saturarse las aristas del medio los caminos de aumento tienen que ir y volver entre
  capas. El trabajo es del orden de (fases) $\times\,E$, que crece como $V^{2{,}1}$, contra
  $V^{3{,}5}$ de la cota.

**FIFO: $O(V^3)$ en las tres familias, y queda muy lejos.** El trabajo es entre $12\,E$ y
$23\,E$ en todas, o sea lineal en $E$; el cociente con $V^3$ baja como $1/V^2$ en las
escaleras y el embudo, y como $1/V^{1{,}5}$ en las capas. La cota cuenta hasta $4V^2$
pasadas sobre la cola, y lo que la sostiene es que las alturas pueden subir en total hasta
$2V^2$. El relabel global pone las alturas de una vez en las distancias exactas, y desde
ahí el exceso baja casi sin rebotes: en las escaleras hay **cero** empujes no saturantes
(con capacidades 1, todo empuje satura) y exactamente $V$ reetiquetados en todos los
tamaños.

**¿Por qué FIFO le gana a Dinic en las escaleras?** Porque Dinic trabaja por fases y cada
fase vuelve a recorrer toda la red: $k$ fases de $2{,}8\,E$. FIFO no tiene fases. Una vez que
las alturas son distancias, cada vértice manda su unidad hacia abajo y el exceso que no
cabe vuelve a $s$ después de un relabel global o un gap.

## Las heurísticas, y una mal dosificada

FIFO sobre el embudo, en tres versiones: sin heurísticas, con relabel global cada $V$
reetiquetados y gap, y con relabel global al empezar cada pasada y gap. "Globales" es el
número de relabel globales.

| $V$ | sin: reetiq. | sin: trabajo | cada $V$: globales | cada $V$: trabajo | por pasada: globales | por pasada: trabajo |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 6 154 | 129 713 | 3 | 7 952 | 15 | 15 709 |
| 200 | 26 608 | 555 794 | 2 | 12 179 | 22 | 43 893 |
| 400 | 111 371 | 2 282 961 | 2 | 24 313 | 22 | 86 338 |
| 800 | 447 566 | 9 264 269 | 2 | 54 335 | 25 | 196 924 |
| 1600 | 1 688 129 | 34 799 915 | 3 | 125 148 | 40 | 597 056 |

![Trabajo de FIFO en el embudo contra V en ejes logarítmicos: sin heurísticas crece como V al cuadrado, muy por encima; con relabel global en cada pasada queda en el medio; con relabel global cada V reetiquetados y gap es la más baja.](codigo/figuras/ej08_heuristicas.svg)

- **Sin heurísticas**, FIFO hace unos $0{,}66\,V^2$ reetiquetados y unas $13{,}6\,V^2$
  operaciones: el exceso que no cabe por las 5 aristas hacia $t$ tiene que subir escalón a
  escalón por encima de $V$ para volver a $s$. Es cuadrático: lejos de $V^3$, pero 280 veces
  más que con heurísticas en $V = 1600$.
- **Con relabel global cada $V$ reetiquetados y gap**, bastan 2 o 3 relabel globales y el
  trabajo es lineal. El capítulo 14 cuenta por qué se mantiene $O(V^3)$: a lo sumo $2V$
  llamadas de $O(E)$.
- **Con relabel global en cada pasada**, las llamadas crecen con el número de pasadas (de
  15 a 40), y cada una es una BFS completa, de orden $E$. Cuesta entre 2 y 5 veces más
  (4,8 veces en $V = 1600$). En el peor caso serían hasta $4V^2$ llamadas, y se
  perdería el $O(V^3)$. Es el error de dosis que el capítulo 14 anuncia, y aquí se ve en
  los conteos.

## Por qué los conteos son más fiables que los segundos

1. **Los conteos no cambian; los segundos sí.** Corrí el script tres veces mientras la
   máquina hacía otras cosas. Dinic tardó 187, 382 y 242 ms en la escalera más grande,
   con exactamente las mismas 1 491 853 aristas examinadas. Dentro de una misma corrida,
   siete repeticiones sobre la misma red varían poco (entre 0,5 % y 2,4 %), y eso engaña:
   el ruido que importa es entre corridas, con la carga de la máquina.
2. **Los segundos mezclan constantes que la cota no ve.** En la última corrida, una
   arista examinada por Dinic costó entre 162 y 261 ns, y una operación de FIFO entre 208 y
   348 ns, según la familia. Un algoritmo con menos operaciones puede tardar más, como
   pasa en el embudo, donde FIFO hace menos trabajo que Dinic en $V = 400$ y $V = 800$ y
   tarda un poco más. Las cotas están escritas en operaciones, salvo constantes; para ver
   si lo medido sigue la forma de $E\sqrt V$ hace falta un número proporcional a lo que
   cuenta la demostración, no al costo de cada operación en Python.
3. **Los segundos de tamaños chicos son casi todo costo fijo** (crear listas, llamar
   funciones), y las cotas hablan del crecimiento. El conteo de $V = 74$ ya está en la
   recta; el tiempo de $V = 74$ no dice casi nada.

En estas familias los exponentes de los tiempos se parecen a los de los conteos (Dinic en
las escaleras: $V^{1{,}45}$ contra $V^{1{,}50}$), pero eso se sabe solo porque están los conteos
para comparar.

## Casos de prueba

[`codigo/ej08_flujos.py`](codigo/ej08_flujos.py) comprueba con `assert`, antes de medir:

1. **400 redes chicas** de cuatro tipos (al azar, embudos, capas en las dos versiones,
   escaleras): Dinic y FIFO en cinco configuraciones (sin heurísticas, solo gap, solo
   relabel global, las dos, y relabel global en cada pasada) dan el mismo flujo que
   **Edmonds-Karp**, que sirve de oráculo.
2. **El invariante de alturas** $h(u) \le h(v) + 1$ para toda arista residual $(u, v)$ se
   comprueba después de cada descarga de FIFO en esas 400 redes.
3. **Las escaleras fuerzan $k$ fases:** Dinic hace exactamente $k$ fases para $k \le 11$.
4. **Los dos algoritmos dan el mismo flujo** en cada red de las tablas.

Salida del script (los milisegundos cambian de corrida en corrida):

```
pruebas: 400 redes; Dinic y FIFO (con y sin cada heurística, invariante vigilado) coinciden con Edmonds-Karp; escaleras: k fases exactas

== escaleras
    V      E fases aristas D /(E√V)   /(V²E) empujes no sat reetiq subidas trabajo F    /E      /V³   ms D   ms F
   74    136     8      3485   2.98  4.7e-03     236      0     74     208      1620  11.9  4.0e-03    0.7    0.6
  274    528    16     25453   2.91  6.4e-04     946      0    274     794      6387  12.1  3.1e-04    4.7    2.4
  602   1176    24     82813   2.87  1.9e-04    2162      0    602    1754     14517  12.3  6.7e-05   15.1    5.5
 1058   2080    32    192461   2.84  8.3e-05    3822      0   1058    3110     25682  12.3  2.2e-05   34.4    9.6
 2354   4656    48    636205   2.82  2.5e-05    8726      0   2354    6963     58213  12.5  4.5e-06  110.4   21.1
 4162   8256    64   1491853   2.80  1.0e-05   15640      0   4162   12354    103781  12.6  1.4e-06  241.5   36.1
  exponentes en V (primer a último tamaño): E ~ V^1.02, Dinic ~ V^1.50, FIFO ~ V^1.03, fases ~ V^0.52; ms D ~ V^1.45, ms F ~ V^1.02

== embudo
    V      E fases aristas D /(E√V)   /(V²E) empujes no sat reetiq subidas trabajo F    /E      /V³   ms D   ms F
  100    425     4      7600   1.79  1.8e-03     421    249    202     483      7952  18.7  8.0e-03    1.4    1.8
  200    851     3     11862   0.99  3.5e-04     776    461    333     714     12179  14.3  1.5e-03    2.3    2.9
  400   1696     4     30386   0.90  1.1e-04    1582    921    651    1422     24313  14.3  3.8e-04    6.2    6.4
  800   3400     4     61041   0.63  2.8e-05    3460   2103   1530    3586     54335  16.0  1.1e-04   12.8   14.5
 1600   6796     4    121504   0.45  7.0e-06    7656   4649   3310    7477    125148  18.4  3.1e-05   26.1   32.1
  exponentes en V (primer a último tamaño): E ~ V^1.00, Dinic ~ V^1.00, FIFO ~ V^0.99, fases ~ V^0.00; ms D ~ V^1.05, ms F ~ V^1.03

== capas
    V      E fases aristas D /(E√V)   /(V²E) empujes no sat reetiq subidas trabajo F    /E      /V³   ms D   ms F
   66    248     2      2971   1.47  2.8e-03     401    188     66     155      3354  13.5  1.2e-02    0.7    0.8
  146    801     4     16823   1.74  9.9e-04    1232    537    152     385     10200  12.7  3.3e-03    4.0    2.2
  258   1984     7     71069   2.23  5.4e-04    3262   1476    285     582     25676  12.9  1.5e-03   16.3    5.5
  402   3875     8    163371   2.10  2.6e-04    6895   3066    811    1623     76303  19.7  1.2e-03   37.3   15.2
  578   6630    12    391274   2.45  1.8e-04   12837   5531   1590    2507    150022  22.6  7.8e-04   89.4   30.5
  902  13251    10    723645   1.82  6.7e-05   20394   7321   1468    2845    197794  14.9  2.7e-04  189.1   41.1
  exponentes en V (primer a último tamaño): E ~ V^1.52, Dinic ~ V^2.10, FIFO ~ V^1.56, fases ~ V^0.62; ms D ~ V^2.13, ms F ~ V^1.52

capas como en el capítulo 13 (extremos con capacidad al azar), w = k = 30: flujo 1574, 1 fase; el corte mínimo es el de s

FIFO en el embudo: sin heurísticas, relabel global cada V reetiquetados (con gap),
y relabel global al empezar cada pasada (con gap):
    V sin: reetiq sin: trabajo cada V: glob cada V: trabajo pasada: glob pasada: trabajo
  100        6154       129713            3            7952           15           15709
  200       26608       555794            2           12179           22           43893
  400      111371      2282961            2           24313           22           86338
  800      447566      9264269            2           54335           25          196924
 1600     1688129     34799915            3          125148           40          597056

nanosegundos por unidad contada, en el tamaño mayor de cada familia:
  escaleras: Dinic 162 ns por arista examinada, FIFO 348 ns por unidad de trabajo
  embudo: Dinic 215 ns por arista examinada, FIFO 256 ns por unidad de trabajo
  capas: Dinic 261 ns por arista examinada, FIFO 208 ns por unidad de trabajo

ruido: 7 corridas de la misma red embudo con V = 800 (los conteos no cambian)
  Dinic: min 12.8 ms, max 12.9 ms, desviación/media 0.5%
  FIFO: min 14.5 ms, max 15.4 ms, desviación/media 2.4%
```

Para reproducir los resultados y las figuras (las figuras usan solo los conteos):

```bash
python3 codigo/ej08_flujos.py
python3 codigo/ej08_figuras.py
```

## Conclusión

| familia | algoritmo | cota que se aplica | lo medido | qué tan cerca |
|:---|:---|:---|:---|:---|
| escaleras | Dinic | $O(E\sqrt V)$ | $k \approx \sqrt V$ fases, $2{,}8\,E\sqrt V$ | ajustada: cociente constante |
| escaleras | FIFO | $O(V^3)$ | $12{,}5\,E$ | lejos: cociente $\sim 1/V^2$ |
| embudo | Dinic | $O(V^2E)$ | 3 o 4 fases, $18\,E$ | lejos: cociente $\sim 1/V^2$ |
| embudo | FIFO | $O(V^3)$ | entre $14\,E$ y $19\,E$ | lejos: cociente $\sim 1/V^2$ |
| capas | Dinic | $O(V^2E)$ | fases $\sim V^{0{,}6}$, trabajo $\sim V^{2{,}1}$ | lejos: cociente $\sim V^{-1{,}4}$ |
| capas | FIFO | $O(V^3)$ | entre $13\,E$ y $23\,E$ | lejos: cociente $\sim V^{-1{,}5}$ |

Solo una de las seis combinaciones alcanza su cota, y es la que se construyó para eso: las
escaleras fuerzan a Dinic a hacer una fase por escalera. Las demás cotas son de peor caso,
y estas familias no lo son. En todas, FIFO con relabel global y gap hace un trabajo lineal
en $E$; en el embudo, sin las heurísticas, el trabajo es cuadrático en $V$. Para decir todo esto hacen
falta los conteos: los segundos cambian con la máquina y mezclan el costo de cada
operación, que la cota no mira.
