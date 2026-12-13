## Metodología experimental

Para cada tamaño de red se genera una única instancia, que se mantiene fija durante todas las mediciones.

Se realiza una ejecución de calentamiento de cada algoritmo, cuyos tiempos no se contabilizan. Posteriormente se realizan diez ejecuciones medidas por algoritmo, alternando el orden de ejecución para reducir posibles sesgos asociados al orden de las pruebas.

El tiempo presentado corresponde a la mediana de las diez ejecuciones. Los contadores de operaciones se verifican en todas las ejecuciones y deben coincidir, puesto que ambos algoritmos son deterministas y trabajan sobre la misma instancia.

En todas las pruebas se comprueba también que Dinic y Push-relabel FIFO obtengan el mismo valor de flujo máximo.

## Resultados

### Escaleras bipartitas

| V | E | Fases Dinic | Aristas examinadas | Empujes FIFO | Subidas FIFO | Dinic (ms) | FIFO (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 10 | 2 | 73 | 13 | 8 | 0.07 | 0.10 |
| 22 | 36 | 4 | 493 | 70 | 40 | 0.41 | 0.75 |
| 74 | 136 | 8 | 3485 | 272 | 208 | 2.06 | 4.69 |
| 158 | 300 | 12 | 11101 | 618 | 448 | 6.05 | 9.71 |
| 274 | 528 | 16 | 25453 | 1082 | 794 | 17.12 | 45.75 |
| 602 | 1176 | 24 | 82813 | 2462 | 1754 | 22.22 | 98.22 |

Los flujos obtenidos fueron 3, 10, 36, 78, 136 y 300, respectivamente.

Dinic presenta menores tiempos en todas las instancias. La diferencia aumenta considerablemente en las redes grandes: para $V=602$, FIFO tarda aproximadamente 4.42 veces más.

### Embudos

| V | E | Fases Dinic | Aristas examinadas | Empujes FIFO | Subidas FIFO | Dinic (ms) | FIFO (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 43 | 2 | 284 | 28 | 54 | 0.12 | 0.20 |
| 100 | 119 | 1 | 415 | 51 | 99 | 0.15 | 0.18 |
| 200 | 486 | 3 | 5602 | 130 | 224 | 2.08 | 1.68 |
| 300 | 888 | 2 | 7611 | 304 | 430 | 2.38 | 10.06 |
| 500 | 2647 | 3 | 31771 | 1149 | 1464 | 11.39 | 98.04 |

Los flujos obtenidos fueron 128, 36, 94, 253 y 70, respectivamente.

En esta familia se observa que FIFO es ligeramente más rápido para $V=200$. Sin embargo, Dinic presenta una ventaja considerable en las redes mayores, alcanzando una diferencia de aproximadamente 8.61 veces para $V=500$.

### Redes aleatorias en cinco capas

| V | E | Fases Dinic | Aristas examinadas | Empujes FIFO | Subidas FIFO | Dinic (ms) | FIFO (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 27 | 40 | 2 | 316 | 40 | 36 | 0.22 | 0.27 |
| 42 | 92 | 3 | 1016 | 100 | 66 | 0.59 | 0.78 |
| 62 | 186 | 1 | 1291 | 281 | 172 | 0.97 | 3.12 |
| 82 | 322 | 2 | 2716 | 287 | 120 | 1.68 | 2.61 |
| 102 | 468 | 1 | 3350 | 488 | 276 | 2.17 | 4.58 |

Los flujos obtenidos fueron 15, 55, 107, 184 y 266, respectivamente.

En esta familia Dinic presenta tiempos inferiores en todas las instancias. La mayor diferencia se observa para $V=62$, donde FIFO tarda aproximadamente 3.22 veces más.

## Comparación general

De las 16 instancias evaluadas, Dinic obtiene el menor tiempo en 15, mientras que Push-relabel FIFO es más rápido en una instancia de la familia de embudos.

La diferencia es especialmente significativa en las escaleras bipartitas y en las redes de mayor tamaño. Esto sugiere que Dinic aprovecha mejor la estructura de las redes evaluadas.

No obstante, los resultados no permiten establecer que Dinic sea siempre más rápido que Push-relabel FIFO para cualquier red, ya que el rendimiento práctico depende de la estructura, las capacidades y la distribución de las conexiones.

## Cotas teóricas y comportamiento observado

Para las escaleras bipartitas, al tratarse de redes unitarias, se aplica la cota especial:

$$
O(E\sqrt{V}).
$$

El número de fases observado crece aproximadamente como $\sqrt{V}$. Para $V=602$ se obtienen 24 fases, frente a $\sqrt{V}\approx 24.54$.

El número de aristas examinadas también mantiene una relación aproximadamente constante respecto a $E\sqrt{V}$ en las instancias estudiadas.

Para los embudos y las redes aleatorias en capas se aplica la cota general de Dinic:

$$
O(V^2E).
$$

En Push-relabel FIFO se utiliza la cota:

$$
O(V^3).
$$

Las heurísticas de global relabel y gap se mantienen dentro del análisis cúbico de la implementación.

Los contadores registrados quedan muy por debajo de las expresiones de peor caso. Esto indica que las instancias probadas no reproducen necesariamente las condiciones más desfavorables de los algoritmos, pero no permite concluir que las cotas sean holgadas en el peor caso.

## Fiabilidad de las mediciones

Los tiempos corresponden a la mediana de diez ejecuciones sobre una misma instancia, precedidas por una ejecución de calentamiento.

Los contadores de operaciones son reproducibles para cada entrada fija y permiten comparar operaciones específicas de los algoritmos sin depender del procesador o de la carga del sistema.

Sin embargo, los contadores no representan exactamente el mismo tipo de trabajo: Dinic registra aristas residuales examinadas en BFS y DFS, mientras que Push-relabel FIFO registra empujes y actualizaciones ascendentes de altura.

Los tiempos también dependen de factores como las cachés, la frecuencia del procesador, la versión de Python y los procesos concurrentes. Por tanto, se utilizan como evidencia del rendimiento práctico y no como demostración de las cotas asintóticas.

## Conclusiones

Los experimentos confirman que ambas implementaciones calculan el mismo flujo máximo en todas las instancias evaluadas.

Dinic obtiene un mejor rendimiento práctico en la gran mayoría de las pruebas, especialmente en las escaleras bipartitas, donde se beneficia de la estructura unitaria y de su cota especial $O(E\sqrt{V})$.

Push-relabel FIFO presenta un comportamiento competitivo en algunas redes generales, como el embudo con $V=200$, pero sus tiempos aumentan considerablemente en las instancias mayores de esta familia.

Finalmente, los resultados ilustran que las cotas asintóticas describen garantías de peor caso y no predicen necesariamente el tiempo observado en cada instancia. La estructura particular de las redes tiene una influencia importante en el rendimiento práctico.
