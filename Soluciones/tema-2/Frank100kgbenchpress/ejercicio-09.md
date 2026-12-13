# Ejercicio 9: Quickselect, mediana de medianas e híbrido

## (a) Distribución de Quickselect

Se utilizó una única permutación fija de $n=100\,000$ claves distintas y se ejecutó Quickselect 10 000 veces. En cada corrida se generó una secuencia nueva de pivotes aleatorios.

- Media muestral: **5.0836 comparaciones por elemento**.
- Mínimo observado: **2.0707 comparaciones por elemento**.
- Máximo observado: **14.3184 comparaciones por elemento**.
- Tiempo de las 10 000 corridas: **23.64 s**.

El histograma está en [ejercicio-09.svg](./ejercicio-09-code/ejercicio-09.svg). La línea vertical indica la media muestral.

| $t$ | Fracción observada con $X>t\bar X$ | Cota de Markov $1/t$ |
|---:|---:|---:|
| 1.5 | 6.4200% | 66.6667% |
| 2 | 0.3800% | 50.0000% |
| 3 | 0.0000% | 33.3333% |
| 4 | 0.0000% | 25.0000% |
| 5 | 0.0000% | 20.0000% |
| 8 | 0.0000% | 12.5000% |

Definimos $X=C/n$, donde $C$ es el número de comparaciones de una corrida; $\bar X$ es la media muestral de esa variable. Markov establece $\Pr(X\ge t\mathbb E[X])\le 1/t$ para una variable aleatoria no negativa. Como $\mathbb E[X]$ no se conoce exactamente, la tabla utiliza $\bar X$ como estimación empírica: es una comparación experimental, no una verificación rigurosa de la cota teórica. La fracción se calcula con la desigualdad estricta $X>t\bar X$, que está contenida en el evento acotado por Markov cuando se usa la media teórica.

## (b) Híbrido y análisis de complejidad

El híbrido ejecuta Quickselect hasta que el contador alcanza o supera $4n$. En ese momento termina la partición que estaba realizando y aplica mediana de las medianas al subarreglo que todavía contiene el rango buscado. Si el rango buscado cae en el bloque de claves iguales, devuelve el pivote directamente.

**Peor caso.** En cada partición de tres vías, cada elemento se compara con el pivote como máximo dos veces. Por tanto, una partición cuesta a lo sumo $2n$ comparaciones. Antes de la partición que cruza el umbral se han realizado menos de $4n$ comparaciones; después de ella, el total es menor que $6n$. La mediana de las medianas aplicada al subarreglo restante cuesta $O(n)$ en el peor caso, pues ese subarreglo tiene a lo sumo $n$ elementos. Así, el coste total del híbrido está acotado por $6n+O(n)=O(n)$, independientemente de los pivotes aleatorios.

**Esperanza.** Como el coste está acotado por $O(n)$ para toda secuencia de pivotes, su esperanza también está acotada por $O(n)$. No hace falta apoyarse en la esperanza de Quickselect original.

## (c) Mediciones

Se usaron entradas de $n=50\,000$ elementos. Cada combinación entrada/algoritmo se ejecutó 20 veces; la tabla muestra los promedios de comparaciones y tiempo. Quickselect y el híbrido usan semillas emparejadas en cada repetición. Los tiempos incluyen la copia de la entrada cuando el algoritmo la necesita.

| Entrada | Algoritmo | Comparaciones promedio | Tiempo promedio (ms) |
|---|---|---:|---:|
| Al azar | Quickselect | 250283.2 | 1.092 |
| Al azar | Mediana de las medianas | 494734.0 | 6.623 |
| Al azar | Híbrido | 299565.2 | 2.188 |
| Ordenada | Quickselect | 244629.2 | 0.525 |
| Ordenada | Mediana de las medianas | 369515.0 | 2.746 |
| Ordenada | Híbrido | 274777.8 | 0.990 |
| Todas iguales | Quickselect | 100000.0 | 0.168 |
| Todas iguales | Mediana de las medianas | 174991.0 | 1.044 |
| Todas iguales | Híbrido | 100000.0 | 0.138 |

En la entrada con todas las claves iguales, la hipótesis de claves distintas que suele simplificar el análisis clásico de Quickselect no se cumple. Esto no invalida la desigualdad de Markov, que solo requiere una variable aleatoria no negativa con esperanza finita. Además, esta implementación usa partición en tres vías: identifica el bloque de claves iguales y termina en una sola pasada, por lo que el caso sigue costando $O(n)$.

**Convención de conteo:** se cuenta cada evaluación de una comparación entre dos claves. Por eso una clasificación puede consumir una o dos comparaciones; el contador no se limita a contar elementos inspeccionados.
