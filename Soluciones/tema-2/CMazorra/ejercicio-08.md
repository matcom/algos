# Ejercicio 8. Medición de Dinic y push-relabel FIFO

> **[implementar y medir]** (capítulos 13 y 14) Corre Dinic (capítulo 13, §8) y
> push-relabel FIFO con relabel global y gap (capítulo 14, §9 y §11) sobre tres
> familias: las escaleras bipartitas del capítulo 13, §12, el embudo del capítulo 14,
> §11, y redes en capas al azar. Cuenta fases y aristas examinadas en Dinic, y empujes
> y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para
> cada familia y cada algoritmo, di cuál de las cotas $O(E \sqrt V)$, $O(V^2 E)$ y
> $O(V^3)$ se aplica y qué tan cerca queda lo medido. Informa los tiempos también, y
> explica por qué los conteos son más fiables que los segundos para comparar con las
> cotas.

## Resumen

Medí ambos algoritmos en 35 redes, con cinco tamaños por familia. En las
escaleras, la razón entre las aristas examinadas por Dinic y $E\sqrt V$ se
mantiene cerca de $2{,}9$. En los embudos y en las redes por capas, Dinic hace
pocas fases en los tamaños probados y sus conteos quedan lejos de la escala
$V^2E$. Para FIFO con las dos heurísticas, los conteos normalizados por $V^3$
bajan entre los extremos medidos de las tres familias.

[Capítulo 13. Flujo máximo con Dinic](../../../Lectures/2026/13-dinic/notas.md) ·
[Capítulo 14. Push-relabel](../../../Lectures/2026/14-push-relabel/notas.md)

## 1. Instancias y protocolo de medición

- **Escaleras bipartitas.** Para cada $k$ se unen las escaleras de tamaños
  $1,\ldots,k$ de §12 del capítulo 13. Se conserva el orden de las listas de la
  conferencia, que induce las fases separadas. La red tiene $V=k(k+1)+2$
  vértices y $E=2k(k+1)-k$ aristas dirigidas originales de capacidad uno.
- **Embudo.** Se usa el generador de §11 del capítulo 14, con $V$ como parámetro.
  Genera aristas al azar, añade $\lfloor V/4\rfloor$ aristas desde la fuente
  de capacidad $100$ y añade cinco aristas hacia el sumidero de capacidad entre
  $1$ y $100$. Se permiten aristas paralelas, como en el código de la conferencia.
- **Capas al azar.** Se usa el generador del capítulo 13 con seis capas internas,
  ancho variable, probabilidad $1/2$ de insertar cada arista entre dos capas
  consecutivas y capacidades enteras entre $1$ y $20$. La fuente llega a todos
  los vértices de la primera capa y todos los de la última llegan al sumidero.

Cada tamaño aleatorio usa tres semillas fijas $(4,17,31)$. Por instancia y método
hice una corrida de calentamiento y cinco cronometradas, alternando el orden de los
métodos y tomando la mediana. Para los tamaños aleatorios, la tabla toma la mediana
de las tres instancias, por columna. Los tiempos en milisegundos incluyen construir
la red residual y mantener los contadores, en Windows con Python 3.13.17. Las
verificaciones se hacen fuera de la medición.

## 2. Algoritmos y contadores

**Dinic.** Una fase exitosa calcula los niveles con BFS y obtiene un flujo
bloqueante con los punteros de arista del capítulo 13, §8. El conteo $D$ incluye
cada inspección de una posición de la lista residual en BFS o en la búsqueda
del flujo bloqueante, incluidas aristas inversas y revisitas. La BFS final, que
ya no alcanza el sumidero, entra en $D$ y no añade una fase.

**Push-relabel FIFO.** Un vértice activo vuelve al final de la cola al terminar
la descarga si conserva exceso después de un reetiquetado local. Se aplica
relabel global al principio y cada $V$ reetiquetados locales, usando las distancias
residuales del capítulo 14, §11. Gap eleva a $V+1$ las alturas que quedan por
encima de un hueco y por debajo de $V$. Los empujes incluyen la saturación inicial
de las aristas de la fuente. Cada cambio que aumenta la altura de un vértice
cuenta como una subida, sea local, por gap o por relabel global. La asignación
inicial $h(s)=V$ queda fuera del conteo. Para comparar con el término cúbico se
usa $F$, la suma de empujes, subidas e inspecciones de aristas o de vértices.
Así también se refleja el trabajo de las búsquedas globales y los barridos de gap.

## 3. Resultados

| Familia | Parámetro | $V$ | $E$ | Fases | $D$ | Empujes | Subidas | Dinic (ms) | FIFO (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Escaleras | 4 | 22 | 36 | 4 | 493 | 70 | 40 | 0.06 | 0.10 |
| Escaleras | 8 | 74 | 136 | 8 | 3485 | 272 | 208 | 0.38 | 0.44 |
| Escaleras | 16 | 274 | 528 | 16 | 25453 | 1082 | 794 | 2.49 | 1.72 |
| Escaleras | 24 | 602 | 1176 | 24 | 82813 | 2462 | 1754 | 8.05 | 3.98 |
| Escaleras | 32 | 1058 | 2080 | 32 | 192461 | 4350 | 3110 | 18.74 | 8.10 |
| Embudo | 50 | 50 | 207 | 5 | 4468 | 217 | 233 | 0.52 | 0.73 |
| Embudo | 100 | 100 | 423 | 3 | 5915 | 420 | 366 | 0.66 | 1.21 |
| Embudo | 200 | 200 | 847 | 3 | 11766 | 738 | 781 | 1.26 | 2.16 |
| Embudo | 300 | 300 | 1271 | 3 | 17717 | 1261 | 1108 | 1.99 | 3.79 |
| Embudo | 500 | 500 | 2124 | 4 | 38076 | 2082 | 1930 | 5.67 | 7.34 |
| Capas | 4 | 26 | 47 | 1 | 313 | 81 | 81 | 0.05 | 0.17 |
| Capas | 8 | 50 | 178 | 1 | 728 | 88 | 55 | 0.18 | 0.20 |
| Capas | 16 | 98 | 669 | 1 | 2299 | 173 | 106 | 0.33 | 0.45 |
| Capas | 24 | 146 | 1497 | 1 | 4678 | 263 | 161 | 0.65 | 0.91 |
| Capas | 32 | 194 | 2625 | 1 | 7945 | 416 | 223 | 1.04 | 1.56 |

Los flujos de ambos algoritmos coincidieron en las 35 redes medidas. En cada
red se verificaron las capacidades y la conservación del flujo reconstruido
desde la residual. Además, los vértices alcanzables desde la fuente al terminar
determinaron un corte del mismo valor. En otras 200 redes pequeñas se contrastó
la respuesta con la enumeración de cortes.

## 4. Comparación con las cotas

En las escaleras, Dinic satisface la cota $O(E\sqrt V)$ de redes unitarias
(capítulo 13, §12). En las otras dos familias vale la cota general $O(V^2E)$
(§11). Sus capacidades y estructura no cumplen las hipótesis de la cota de
redes unitarias. Para FIFO corresponde $O(V^3)$ en las tres familias. Como
explica el capítulo 14, §§9 y 11, las subidas de ambas heurísticas entran en
el presupuesto total de aumentos de altura. Cada relabel global cuesta
$O(V+E)$ y, con la frecuencia elegida, hay $O(V)$ llamadas. El barrido de gap
cuesta $O(V)$ por hueco y hay a lo sumo $O(V^2)$ huecos, pues cada barrido sigue
a un reetiquetado local. En estas familias $E=O(V^2)$, aun contando las
aristas paralelas del embudo, así que los costos de las heurísticas quedan
dentro de $O(V^3)$.

| familia | escala de Dinic | $D$ dividido por esa escala, menor y mayor tamaño | $F/V^3$, menor y mayor tamaño |
|---|---|---:|---:|
| Escaleras | $E\sqrt V$ | $2{,}92\ \to\ 2{,}84$ | $0{,}0383\ \to\ 0{,}0000261$ |
| Embudo | $V^2E$ | $0{,}00860\ \to\ 0{,}0000717$ | $0{,}0347\ \to\ 0{,}000267$ |
| Capas | $V^2E$ | $0{,}00985\ \to\ 0{,}0000804$ | $0{,}0418\ \to\ 0{,}00124$ |

- **Escaleras.** Dinic hizo exactamente $k$ fases y $\sqrt V$ crece como $k$.
  El cociente $D/(E\sqrt V)$ se mantuvo estable. En FIFO, $F/V^3$ cayó unos
  tres órdenes de magnitud entre los extremos. Sus empujes pasaron de $70$ a
  $4350$ y sus subidas de $40$ a $3110$.
- **Embudo.** Dinic hizo entre tres y cinco fases en las medianas por tamaño.
  Entre los extremos, multiplicar $V$ por diez elevó $D$ unas ocho veces y
  los empujes y las subidas de FIFO unas diez y ocho veces, respectivamente.
  Los cocientes de ambas cotas disminuyeron en más de dos órdenes de magnitud.
- **Capas.** Dinic hizo una sola fase en las 15 redes. Por eso esta familia no pone
  a prueba el factor de las fases en $V^2E$: con una fase, el Lema 4 del capítulo 13
  ya da $O(VE)$. El conteo $D$ creció mucho menos que $V^2E$, mientras los empujes
  de FIFO pasaron de $81$ a $416$ y sus subidas de $81$ a $223$. Las inspecciones de
  FIFO incluyen el costo de recorrer las aristas de las capas cuando se calculan las
  distancias.

Estos cocientes comparan la escala de crecimiento observada con los términos de las
cotas. Cinco tamaños y unas pocas semillas no bastan para identificar el orden
asintótico de los tiempos.

Las constantes del tiempo total no están fijadas, pero los capítulos sí dan cotas
explícitas para algunas operaciones. En las escaleras, Dinic hace menos de
$2\sqrt V+1$ fases: con $k=32$ hizo $32$ y la cota es $66{,}1$, cerca de la mitad. En FIFO,
las subidas son menos de $2V^2$. En el mayor tamaño de cada familia se midió el
$0{,}14\,\%$ de esa cota en las escaleras, el $0{,}39\,\%$ en el embudo y el
$0{,}30\,\%$ en las capas.

## 5. Reproducción e interpretación de los tiempos

El cuaderno [`ejercicio-08.ipynb`](ejercicio-08.ipynb) contiene los generadores, las
variantes instrumentadas, las verificaciones, la tabla y la figura. En la corrida de la tabla, FIFO fue más
rápido en los tres tamaños mayores de escaleras. Dinic fue más rápido en las
medianas de los cinco tamaños del embudo y de las redes en capas. Los conteos se
repiten exactamente al usar las mismas aristas, su mismo orden y las mismas reglas
de desempate. Al repetir el cuaderno en la misma máquina, todos los conteos salieron
iguales y muchos tiempos se duplicaron. En la escalera $k=16$ cambió incluso el
método más rápido. Los tiempos también recogen el costo por operación, la asignación
de memoria y efectos del intérprete, del sistema operativo y de la memoria caché.
Por eso sirven para comparar las implementaciones en esta máquina, mientras que los
conteos permiten contrastar directamente las fases, los recorridos de aristas y las
operaciones que aparecen en las demostraciones. Python 3 y `matplotlib` permiten
reproducir el experimento.

![Figura 1](ejercicio-08.png)

*Figura 1. Arriba, conteos normalizados por el término de la cota aplicable a
cada método. Abajo, medianas de los tiempos en milisegundos. Los ejes son
logarítmicos.*
