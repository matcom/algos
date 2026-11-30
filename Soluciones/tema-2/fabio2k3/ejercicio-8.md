# Ejercicio 8. Implementar y medir

Se comparan Dinic (capítulo 13) y Push-Relabel FIFO con relabel global y gap (capítulo 14) sobre tres familias de redes: escaleras bipartitas, embudos y redes aleatorias en capas.

## 1. Metodología

Se implementaron ambos algoritmos en Python y se probaron cinco tamaños por familia. Se utilizaron semillas fijas en las generaciones aleatorias y la mediana de tres ejecuciones para medir el tiempo.

Se registraron las fases y aristas examinadas de Dinic, y los empujes, reetiquetados e incrementos de altura de Push-Relabel. Se verificó que ambos algoritmos obtuvieran el mismo flujo máximo en las 15 instancias.

## 2. Resultados experimentales

### A. Escaleras bipartitas

| k | V | E | Flujo máx. | Fases | Aristas examinadas | Pushes totales | Relabels | Incremento alturas | Dinic (ms) | FIFO (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 14 | 21 | 6 | 3 | 220 | 34 | 9 | 34 | 0.0657 | 0.1015 |
| 5 | 32 | 55 | 15 | 5 | 923 | 111 | 34 | 541 | 0.2540 | 0.3542 |
| 7 | 58 | 105 | 28 | 7 | 2,386 | 212 | 60 | 2,379 | 0.6183 | 0.6200 |
| 9 | 92 | 171 | 45 | 9 | 4,873 | 349 | 94 | 4,278 | 1.6180 | 1.4244 |
| 11 | 134 | 253 | 66 | 11 | 8,648 | 522 | 136 | 5,993 | 2.5552 | 2.5058 |

En esta familia, Dinic requiere exactamente \(k\) fases. Como \(V=k^2+k+2\), el número de fases crece como \(\Theta(\sqrt V)\), aproximándose a la cota de fases de las redes unitarias. Push-Relabel presenta un aumento progresivo de empujes e incrementos de altura.

### B. Embudo

| V | E | Flujo máx. | Fases | Aristas examinadas | Pushes totales | Relabels | Gaps | Vértices elevados por gap | Incremento alturas | Dinic (ms) | FIFO (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 213 | 569 | 5 | 4,577 | 239 | 87 | 1 | 43 | 2,522 | 1.1617 | 1.4349 |
| 100 | 423 | 393 | 3 | 5,916 | 483 | 203 | 1 | 89 | 10,050 | 1.5761 | 2.6939 |
| 150 | 631 | 553 | 4 | 11,230 | 798 | 317 | 2 | 130 | 22,844 | 2.9472 | 4.6606 |
| 200 | 842 | 307 | 3 | 11,607 | 1,043 | 338 | 1 | 189 | 40,337 | 3.3855 | 4.8627 |
| 300 | 1,271 | 583 | 3 | 17,746 | 1,648 | 663 | 1 | 273 | 91,108 | 4.5498 | 8.9588 |

En el embudo, Dinic es más rápido en las cinco instancias probadas. Push-Relabel activa la heurística gap en todos los casos, elevando numerosos vértices que dejan de poder alcanzar el sumidero. No obstante, los empujes, reetiquetados e incrementos de altura aumentan considerablemente con el tamaño de la red.

### C. Redes aleatorias en capas

| Capas | V | E | Flujo máx. | Fases | Aristas examinadas | Pushes totales | Relabels | Gaps | Incremento alturas | Dinic (ms) | FIFO (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 20 | 40 | 12 | 1 | 215 | 65 | 19 | 1 | 248 | 0.1192 | 0.1856 |
| 4 | 26 | 46 | 13 | 1 | 286 | 86 | 28 | 1 | 649 | 0.1011 | 0.3514 |
| 5 | 32 | 62 | 9 | 1 | 381 | 74 | 19 | 1 | 988 | 0.1113 | 0.2326 |
| 6 | 38 | 67 | 12 | 1 | 430 | 141 | 40 | 0 | 1,578 | 0.1956 | 0.4586 |
| 7 | 44 | 78 | 8 | 1 | 491 | 120 | 46 | 2 | 2,060 | 0.1744 | 0.6156 |

Dinic resuelve las cinco redes en una sola fase. En esta familia presenta menos operaciones examinadas y menor tiempo que Push-Relabel. Sin embargo, al tratarse de redes aleatorias, estos resultados dependen de la conectividad y de las semillas utilizadas.

## 3. Comparación con las cotas teóricas

| Algoritmo | Familia | Cota |
|---|---|---|
| Dinic | Escaleras bipartitas unitarias | \(O(E\sqrt V)\) |
| Dinic | Embudo | \(O(V^2E)\) |
| Dinic | Redes aleatorias en capas | \(O(V^2E)\) |
| Push-Relabel FIFO | Escaleras | \(O(V^3)\) |
| Push-Relabel FIFO | Embudo | \(O(V^3)\) |
| Push-Relabel FIFO | Redes aleatorias en capas | \(O(V^3)\) |

En Dinic, cada fase cuesta \(O(VE)\), y en redes generales hay como máximo \(V-1\) fases, obteniendo \(O(V^2E)\). En las escaleras bipartitas unitarias se aplica la cota especializada \(O(E\sqrt V)\).

Push-Relabel FIFO tiene cota \(O(V^3)\). El relabel global y gap reducen el trabajo en la práctica, pero su costo también debe contabilizarse. En particular, el gap de esta implementación recorre los vértices, por lo que su costo no debe ignorarse al estudiar la complejidad.

## 4. Análisis

En las escaleras bipartitas, Dinic presenta un crecimiento del número de fases acorde con \(\sqrt V\), y resulta más rápido en los tamaños pequeños. En los dos tamaños mayores, Push-Relabel obtiene tiempos ligeramente inferiores.

En los embudos, Dinic es más rápido en todas las instancias medidas. Aunque Push-Relabel aprovecha el gap para elevar vértices que no pueden alcanzar el sumidero, el número de operaciones y los incrementos de altura aumentan con \(V\).

En las redes aleatorias en capas, Dinic resulta más eficiente en las instancias generadas, ya que alcanza el flujo máximo en una sola fase. Push-Relabel necesita más empujes y reetiquetados.

Los conteos son más fiables que los tiempos para comparar con las cotas, porque reflejan directamente el trabajo algorítmico y no dependen del hardware, del sistema operativo o de la carga de la máquina. Los tiempos permiten comparar el rendimiento práctico, pero en instancias pequeñas pueden verse afectados significativamente por constantes de implementación.

## 5. Conclusión

Los resultados muestran que Dinic es más eficiente en las redes embudo y aleatorias en capas probadas, mientras que Push-Relabel FIFO es competitivo en las escaleras bipartitas de mayor tamaño. Las heurísticas global relabel y gap reducen el trabajo de Push-Relabel, especialmente en redes con vértices que dejan de alcanzar el sumidero.

La comparación confirma que el rendimiento depende de la estructura de la red y que las cotas teóricas describen el peor caso, no necesariamente el comportamiento observado en las instancias experimentales.