# Pregunta 10: 

**[implementar y medir]** Cuenta las aristas examinadas por Edmonds-Karp y por `dinic` en redes al azar densas y en redes de capas ($k$ capas de $w$ vértices). ¿Cómo crece el cociente con $k$ y con $w$? Explica por qué las cotas $O(VE^2)$ y $O(V^2E)$ no lo predicen.

---

## Qué se cuenta y cómo se mide

**Arista examinada** es una iteración de un bucle que mira una posición $e$ de una lista `ady[u]`: en la BFS de `camino_bfs` (Edmonds-Karp), en la BFS de `niveles` y en `empujar` (Dinic). Es la operación que cuentan el Lema 4 y la cota de Edmonds-Karp de la §11. Los dos algoritmos son el código del capítulo con un contador; Edmonds-Karp es `ford_fulkerson` con su BFS.

Las redes son las dos familias del capítulo (§8), con capacidades de 1 a 100:

- **densas al azar**: `red_al_azar` con probabilidad $0.6$ por par, $V = 10, \dots, 100$;
- **en capas**: `red_en_capas` con $k$ capas de $w$ vértices, cada arista entre capas consecutivas con probabilidad $1/2$; una serie con $w = 8$ y $k = 2, \dots, 64$, y otra con $k = 8$ y $w = 2, \dots, 32$.

Cada punto es el promedio de 5 redes, y en todas los dos algoritmos dan el mismo valor.

## Una observación que ordena todo: hacen los mismos aumentos

En todas las redes medidas, Edmonds-Karp y Dinic hacen el mismo número de aumentos $A$. No es casualidad.

**Lema.** Con las listas `ady` en el mismo orden, Edmonds-Karp y el `dinic` del capítulo aumentan por los mismos caminos, en el mismo orden y con las mismas cantidades.

*Demostración.* Ordenamos los caminos que salen de $s$ por el orden de exploración: dos caminos se comparan en el primer vértice donde se separan, y gana el que sigue por la posición que va antes en `ady` de ese vértice. Supongamos, por inducción, que hasta ahora hicieron los mismos aumentos, así que tienen la misma residual, y sea $d$ la distancia actual de $s$ a $t$.

1. *Edmonds-Karp toma el menor camino más corto.* En la BFS, los vértices de cada nivel salen de la cola en el orden de sus caminos del árbol: se encolan mientras se procesa el nivel anterior, en el orden de ese nivel y, dentro de cada vértice, en el orden de `ady`. El padre de $v$ es el primer vértice procesado con una arista residual a $v$, y la arista es la primera de su lista. Por inducción sobre el nivel, el camino del árbol a $v$ es el menor de los caminos más cortos a $v$: otro camino más corto llega a $v$ desde un $u'$ del nivel anterior, y su tramo hasta $u'$ no es menor que el camino del árbol a $u'$, que no es menor que el del padre $u$ (y si $u' = u$, la última arista no va antes). En particular, `camino_bfs` devuelve el menor camino de $s$ a $t$ con $d$ aristas en la residual.
2. *Dinic toma el mismo.* Dentro de una fase de distancia $d$, los caminos de $s$ a $t$ con $d$ aristas en la residual son exactamente los caminos del grafo de niveles con capacidad positiva en todas sus aristas: es el argumento del Lema 3 (un camino de $d$ aristas sube exactamente un nivel por paso, y las aristas nuevas bajan un nivel). `empujar` recorre cada lista en orden desde el puntero, y el puntero de $u$ solo pasa una posición si no es de nivel, si está saturada o si desde su punta ya no se llega a $t$ por el grafo de niveles. Las tres cosas siguen siendo ciertas el resto de la fase, porque dentro del grafo de niveles las capacidades solo bajan. Así que la búsqueda encuentra el menor camino con capacidad del grafo de niveles, que por lo anterior es el menor camino con $d$ aristas de la residual: el mismo que el del paso 1.
3. *Mandan lo mismo.* Los dos mandan el mínimo de las capacidades del camino (`empujar` arrastra ese mínimo con `min(x, cap[e])`).
4. *Cambian de distancia a la vez.* La fase de Dinic termina cuando no queda ningún camino de $d$ aristas, que es justo cuando la BFS de Edmonds-Karp encuentra una distancia mayor. Después los dos recalculan con una BFS sobre la misma residual. $\square$

El script lo comprueba en 3 000 redes al azar y en capas, registrando la sucesión de caminos (como posiciones) y cantidades de cada algoritmo: son iguales en todas.

Entonces la diferencia de costo no está en **qué** caminos se usan sino en **cómo se encuentran**. Edmonds-Karp hace una BFS completa por cada camino: $A + 1$ búsquedas, cada una de unas $2E$ examinaciones (el script mide exactamente $1.00 \cdot 2E$ por aumento). Dinic hace una BFS por fase, $P + 1$ búsquedas, más lo que cuesta `empujar`: a lo sumo $d$ pasos por camino y, por fase, a lo sumo $2E$ avances de puntero. Así que

$$\frac{\text{EK}}{\text{Dinic}} \approx \frac{(A + 1)\cdot 2E}{(P + 1)\cdot 2E + A\,d + (\text{avances de puntero})} \;\le\; \frac{A + 1}{P + 1}.$$

## Las mediciones

**Capas, $w = 8$, variando $k$:**

| $k$ | $V$ | $E$ | EK | aumentos $A$ | Dinic | fases $P$ | EK/Dinic | $E/V$ |
|---|---|---|---|---|---|---|---|---|
| 2 | 18 | 47 | 1 810 | 18.8 | 462 | 2.4 | 3.91 | 2.62 |
| 4 | 34 | 113 | 5 260 | 23.2 | 537 | 1.2 | 9.79 | 3.33 |
| 8 | 66 | 236 | 21 603 | 45.4 | 1 795 | 1.6 | 12.04 | 3.58 |
| 16 | 130 | 487 | 78 826 | 79.8 | 3 649 | 1.0 | 21.60 | 3.75 |
| 32 | 258 | 999 | 285 079 | 141.6 | 10 593 | 1.0 | 26.91 | 3.87 |
| 64 | 514 | 2 020 | 614 406 | 151.6 | 20 586 | 1.0 | 29.85 | 3.93 |

**Capas, $k = 8$, variando $w$:**

| $w$ | $V$ | $E$ | EK | aumentos $A$ | Dinic | fases $P$ | EK/Dinic | $E/V$ |
|---|---|---|---|---|---|---|---|---|
| 2 | 18 | 19 | 36 | 0.2 | 47 | 0.2 | 0.77 | 1.06 |
| 4 | 34 | 64 | 1 455 | 11.0 | 372 | 1.0 | 3.92 | 1.89 |
| 8 | 66 | 249 | 20 797 | 41.8 | 1 278 | 1.0 | 16.28 | 3.77 |
| 16 | 130 | 937 | 184 714 | 98.4 | 4 090 | 1.0 | 45.16 | 7.20 |
| 24 | 194 | 2 058 | 688 322 | 167.2 | 8 334 | 1.0 | 82.60 | 10.61 |
| 32 | 258 | 3 660 | 1 656 226 | 225.6 | 18 618 | 1.0 | 88.96 | 14.19 |

**Densas al azar, $p = 0.6$:**

| $V$ | $E$ | EK | aumentos $A$ | Dinic | fases $P$ | EK/Dinic | $E/V$ |
|---|---|---|---|---|---|---|---|
| 10 | 45 | 850 | 8.4 | 511 | 2.4 | 1.66 | 4.52 |
| 20 | 206 | 8 890 | 21.2 | 2 432 | 3.0 | 3.65 | 10.28 |
| 40 | 903 | 97 573 | 53.4 | 11 194 | 3.0 | 8.72 | 22.57 |
| 60 | 2 065 | 303 962 | 73.2 | 23 015 | 2.8 | 13.21 | 34.42 |
| 80 | 3 677 | 739 738 | 100.4 | 39 013 | 2.8 | 18.96 | 45.96 |
| 100 | 5 780 | 1 453 985 | 125.8 | 53 395 | 2.6 | 27.23 | 57.80 |

Con $w = 2$ casi todas las redes de 8 capas quedan desconectadas (cada arista entre capas existe con probabilidad $1/2$ y hay solo cuatro por par de capas), por eso hay en promedio 0.2 aumentos y el cociente baja de 1: solo se paga la BFS inicial, que Dinic hace con un poco más de trabajo.

## ¿Cómo crece el cociente con $k$ y con $w$?

- **Con $w$ (y $k$ fijo) crece casi linealmente**: 3.92, 16.28, 45.16, 82.60, 88.96 para $w = 4, 8, 16, 24, 32$. Dinic hace una sola fase, así que el cociente es aproximadamente el número de aumentos, que crece con el ancho: hay más caminos en paralelo (11, 42, 98, 167 y 226 aumentos). Cada uno le cuesta a Edmonds-Karp una BFS de $2E \propto w^2$ examinaciones, y a Dinic solo los $k + 1$ pasos del camino, que con $k = 8$ son pocos frente a $E$. En $w = 32$ el crecimiento se frena (de 82.60 a 88.96): el trabajo de Dinic se duplica de un punto al otro (de 8 334 a 18 618 examinaciones) y el de Edmonds-Karp se multiplica por 2.4. Con 5 redes por punto, parte de ese salto es variación entre redes.
- **Con $k$ (y $w$ fijo) crece y se estanca**: 3.91, 9.79, 12.04, 21.60, 26.91, 29.85. Los aumentos crecen al principio y se estancan (142 y 152 con $k = 32$ y $64$), porque el flujo máximo lo limita la capa más pobre, y con $w = 8$ esa cota no sube mucho al agregar capas. Al mismo tiempo, cada camino tiene $k + 1$ aristas, así que el trabajo de `empujar` crece como $A\,k$, igual que $E$: numerador y denominador crecen linealmente en $k$, y el cociente tiende a una constante. En el último punto, `empujar` hace 13 336 examinaciones y la BFS de Dinic 7 250.
- **En las densas** el cociente crece con $V$, de 1.66 a 27.23, porque los aumentos crecen con $V$ (de 8.4 a 125.8) y las fases se quedan en 2 o 3.

## ¿Por qué las cotas $O(VE^2)$ y $O(V^2E)$ no lo predicen?

Si las cotas fueran la medida, el cociente sería $VE^2/(V^2E) = E/V$. La columna $E/V$ no se parece al cociente medido: con $w = 8$ fijo, $E/V$ se queda en 3.6 a 3.9 mientras el cociente va de 3.9 a 29.9; con $k = 8$ fijo, $E/V$ llega a 14.2 y el cociente a 89; en las densas, $E/V$ vale entre 2 y 3 veces el cociente. Las razones:

1. **Son cotas de peor caso, y los dos factores que deciden el costo están muy lejos de su peor caso.** El costo real depende de $A$ y de $P$. Las cotas los reemplazan por $VE$ y $V - 1$. En las redes medidas (sin contar las casi vacías de $w = 2$), $A$ está entre 45 y 7 000 veces por debajo de $VE$ (por ejemplo, 151.6 aumentos con $VE = 1\,038\,280$ en la red de 64 capas), y $P$ vale 1, 2 o 3, cuando $V - 1$ llega a 513. Un cociente de dos cotas que fallan por factores tan distintos no dice nada del cociente real.
2. **$A$ depende de los números de la entrada, que las cotas no miran.** El número de aumentos lo limitan el valor del flujo y la estructura de los cortes (cuántas aristas distintas se saturan), no solo $V$ y $E$. Con $w$ fijo, $E$ crece con $k$ pero $A$ se estanca, porque el corte mínimo no crece.
3. **El cociente real es, en lo esencial, $(A + 1)/(P + 1)$.** Por el Lema, los dos algoritmos hacen los mismos $A$ aumentos; lo único que cambia es que Edmonds-Karp paga una BFS por aumento y Dinic una por fase. Así que la ganancia de Dinic es cuántos aumentos caben en una fase, y eso depende de cuántos caminos más cortos disjuntos en aristas saturables tiene la red. En las redes en capas todos los caminos tienen la misma longitud $k + 1$ y caben todos en una fase, y el cociente crece con los caminos. Las cotas solo dicen "a lo sumo $E$ aumentos por fase" y "a lo sumo $V - 1$ fases", y no pueden distinguir una red con una fase de 200 aumentos de una con 200 fases de un aumento.

**Conclusión.** En las redes medidas, Edmonds-Karp examina entre 1.7 y 89 veces más aristas que Dinic (salvo las redes casi vacías de $w = 2$). El cociente crece casi linealmente con el ancho $w$ de las capas y se estanca con su número $k$. Los dos algoritmos hacen exactamente los mismos aumentos, así que el cociente es aproximadamente aumentos por fase, una cantidad que depende de los caminos y las capacidades de cada red. Las cotas $O(VE^2)$ y $O(V^2E)$ son de peor caso, y con el número real de aumentos y de fases tan lejos de $VE$ y de $V - 1$, su cociente $E/V$ no predice nada.

## Código

`extra 10/generate.py` implementa Edmonds-Karp y `dinic` del capítulo con un contador de aristas examinadas y un registro de los aumentos. Primero comprueba el Lema en 3 000 redes y después mide las tres series. La salida está en `salida.txt`; los tiempos no se usan, solo cuentas, así que los números se repiten exactamente en cada ejecución.

**`fig1_cocientes.png` (el cociente).** Para las tres series, el cociente EK/Dinic medido (naranja), el cociente de las cotas $E/V$ (morado) y el cociente aumentos/fases (gris). El naranja sigue al gris y no al morado.

**`fig2_medido_vs_cotas.png` (lo medido y las cotas).** En escala logarítmica, las aristas examinadas por cada algoritmo y sus cotas $VE^2$ y $V^2E$: las mediciones quedan varios órdenes de magnitud por debajo, y la distancia a la cota es distinta para cada algoritmo.

**`fig3_aumentos_y_fases.png` (por qué).** A la izquierda, los aumentos de Edmonds-Karp contra su cota $VE$; a la derecha, las fases de Dinic contra $V - 1$. Los dos están muy por debajo de sus cotas, y las fases casi no cambian con $V$.
