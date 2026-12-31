# Pregunta 9: 

Implementa el doble árbol y Christofides y mide su razón real contra `held_karp` en puntos al azar del cuadrado unidad, para $n$ de 6 a 13, con al menos 50 entradas por tamaño. Grafica la peor razón y la promedio de cada algoritmo contra $n$. ¿Crece la diferencia entre los dos con $n$?

---

## Implementación y experimento

`extra 09/generate.py` copia del capítulo, sin cambios, `held_karp`, `prim`, `preorden`, `doble_arbol`, `euleriano`, `emparejamiento_minimo`, `atajos` y `christofides`. Para cada $n = 6, \dots, 13$, genera **60 entradas** de $n$ puntos uniformes en el cuadrado unidad, con semilla fija, y calcula la razón real $\mathrm{costo}/\mathrm{OPT}$ de cada algoritmo, con $\mathrm{OPT}$ dado por `held_karp`. En cada entrada comprueba que los dos resultados son recorridos y que cumplen las garantías de los teoremas 3 y 5: doble árbol $\le 2\,\mathrm{OPT}$, Christofides $\le \tfrac32\,\mathrm{OPT}$.

## Resultados

| $n$ | doble árbol, peor | doble árbol, promedio | Christofides, peor | Christofides, promedio | dif. promedios | dif. peores | Chr. mejor / igual / peor |
|---|---|---|---|---|---|---|---|
| 6 | 1.390 | 1.082 | 1.176 | 1.036 | 0.046 | 0.214 | 32 / 17 / 11 |
| 7 | 1.347 | 1.137 | 1.146 | 1.049 | 0.088 | 0.201 | 44 / 8 / 8 |
| 8 | 1.468 | 1.148 | 1.147 | 1.046 | 0.102 | 0.322 | 46 / 4 / 10 |
| 9 | 1.390 | 1.157 | 1.166 | 1.051 | 0.105 | 0.224 | 45 / 6 / 9 |
| 10 | 1.431 | 1.172 | 1.187 | 1.070 | 0.102 | 0.243 | 46 / 3 / 11 |
| 11 | 1.388 | 1.201 | 1.201 | 1.067 | 0.133 | 0.187 | 56 / 0 / 4 |
| 12 | 1.504 | 1.189 | 1.185 | 1.067 | 0.123 | 0.319 | 48 / 3 / 9 |
| 13 | 1.397 | 1.222 | 1.225 | 1.074 | 0.148 | 0.172 | 57 / 0 / 3 |

Sobre las 480 entradas, el promedio es $1.163$ para el doble árbol y $1.058$ para Christofides. Los peores casos son $1.504$ y $1.225$, lejos de las cotas 2 y $3/2$.

## Lectura

**Christofides es mejor casi siempre.** Su promedio queda por debajo del del doble árbol en todos los tamaños, y su peor caso también. Gana en la mayoría de las entradas de cada tamaño, de 32 de 60 con $n = 6$ a 57 de 60 con $n = 13$. Aun así, no gana en todas: con $n = 6$ pierde en 11 entradas. Su garantía es mejor, pero en una entrada concreta el doble árbol puede tener suerte con los atajos.

**El promedio del doble árbol empeora con $n$.** Pasa de $1.08$ a $1.22$. El de Christofides también sube, pero menos, de $1.04$ a $1.07$.

**¿Crece la diferencia?** La diferencia de promedios **crece** en este rango: de $0.046$ con $n = 6$ a $0.148$ con $n = 13$. La recta de mínimos cuadrados tiene pendiente $0.0117$ por ciudad. La explicación coincide con la §6: el doble árbol paga una vez más todo el árbol, mientras que Christofides paga solo el emparejamiento de los impares. Con más ciudades hay más atajos y más tramos donde el preorden se desvía del orden óptimo, y la pérdida del doble árbol se acumula más rápido.

La diferencia de **peores casos**, en cambio, no muestra tendencia. Oscila entre $0.17$ y $0.32$ porque el peor de 60 muestras es muy ruidoso. Con 60 entradas por tamaño, un solo caso malo, como el $1.504$ del doble árbol con $n = 12$, mueve la curva entera.

**Límites del experimento.** Esto vale para $n \le 13$ y puntos uniformes en el cuadrado. No permite extrapolar a $n$ grande: con 8 tamaños y 60 entradas, no se puede distinguir una diferencia que crece sin límite de una que se estabiliza en algún valor. Lo que sí muestra es que, en el rango medible con Held-Karp, la ventaja de Christofides en promedio aumenta con $n$.

**Conclusión.** En el cuadrado unidad, con $n$ de 6 a 13, Christofides tiene un promedio entre $1.04$ y $1.07$ y un peor caso de $1.23$. El doble árbol tiene un promedio entre $1.08$ y $1.22$ y un peor caso de $1.50$. La diferencia de promedios crece con $n$, unas $0.012$ por ciudad en este rango, y la diferencia de peores casos es demasiado ruidosa para mostrar tendencia. Las dos razones medidas quedan lejos de sus garantías, 2 y $3/2$.

## Código

**`fig1_razones.png` (las razones).** A la izquierda, la peor razón y la promedio de cada algoritmo contra $n$, con líneas llenas para el peor caso y discontinuas para el promedio. A la derecha, las diferencias entre los dos algoritmos, de promedios y de peores casos, con la recta ajustada a la diferencia de promedios.
