# Ejercicio 9. La cola de quickselect y un híbrido de peor caso lineal

> **[implementar y medir]** (capítulos 6 y 8) (a) Corre quickselect 10 000 veces sobre
> una misma entrada de $n = 10^5$ elementos distintos buscando la mediana, y dibuja la
> distribución del número de comparaciones dividido entre $n$. Compara la fracción de
> corridas que pasan de $t$ veces la media con lo que permite Markov (capítulo 8, §7),
> para varios $t$. (b) Diseña un híbrido: quickselect que, si ya gastó $4n$
> comparaciones, sigue con la mediana de las medianas del capítulo 6 sobre el pedazo
> que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también.
> (c) Mide el híbrido y los dos algoritmos originales con entradas al azar, ordenadas
> y con todas las claves iguales. ¿Qué hipótesis del capítulo 8 hace falta revisar en
> el último caso?

## Resumen

La cola medida de quickselect sobre una permutación fija queda por debajo de
los valores de referencia $1/t$ de Markov. El híbrido reserva hasta $4n$
comparaciones para la fase aleatoria y usa selección determinista sobre el
subarreglo que quede. Así obtiene costo lineal en el peor caso y en esperanza.
Con claves repetidas, separar las iguales conserva el progreso de la selección.

[Capítulo 6. Divide y vencerás](../../../Lectures/2026/06-divide-y-venceras/notas.md) ·
[Capítulo 8. Algoritmos Las Vegas](../../../Lectures/2026/08-las-vegas/notas.md)

## 1. Distribución de comparaciones y Markov

Usé una sola permutación de los enteros de $0$ a $99\,999$ y busqué siempre el
rango $k=\lfloor(n-1)/2\rfloor$, la mediana inferior del capítulo 6, §8.
Cada corrida elige sus pivotes al azar sin modificar la entrada original. En el
modelo del capítulo 8, §8, una partición de tamaño $m$ cuesta $m-1$ comparaciones
ternarias de claves, una por cada elemento frente al pivote, excepto el propio
pivote. Las máscaras de NumPy clasifican en bloque y se usa el mismo modelo de
comparación para las tres variantes. La figura y las tablas cuentan comparaciones
lógicas, independientemente de cuántas instrucciones usa cada máscara.

Sea $C$ el número de comparaciones en una corrida. Markov (capítulo 8, §7) dice
que $\Pr(C>t\,\mathbb E[C])\le 1/t$. En el experimento uso la media muestral
$\bar C$ para fijar los umbrales. Por eso la comparación de columnas es empírica,
mientras que la desigualdad teórica se formula con $\mathbb E[C]$.

| $t$ | Corridas por encima del umbral | Proporción | $1/t$ |
|---:|---:|---:|---:|
| 1.10 | 3267 | 0.3267 | 0.9091 |
| 1.25 | 1851 | 0.1851 | 0.8000 |
| 1.50 | 633 | 0.0633 | 0.6667 |
| 2.00 | 33 | 0.0033 | 0.5000 |
| 2.50 | 1 | 0.0001 | 0.4000 |
| 3.00 | 0 | 0.0000 | 0.3333 |

La media fue de $3{,}3876$ comparaciones por elemento y el máximo, de $8{,}7158$.
Solo 33 de las 10 000 corridas superaron el doble de la media muestral.

![Figura 1](ejercicio-09.png)

*Figura 1. A la izquierda, distribución de las comparaciones por elemento. A la
derecha, fracción de corridas que supera cada múltiplo de la media muestral y la
referencia $1/t$.*

## 2. Diseño y análisis del híbrido

Se mantienen el subarreglo activo, el rango local buscado y un contador $c$ de
comparaciones de la fase aleatoria. Antes de partir un subarreglo de tamaño $m$,
se comprueba si $c+(m-1)>4n$. En ese caso se llama a la mediana de las medianas
con el subarreglo y el rango actuales. Si la partición cabe en el presupuesto,
se ejecuta y se actualiza el rango según las cubetas de menores, iguales y
mayores. Se permite completar una partición que deja $c=4n$. La comprobación
previa evita exceder el presupuesto en mitad de una partición.

El invariante es que el estadístico buscado en la entrada original es el del rango
local en el subarreglo activo. Contar los menores y los iguales conserva el
invariante, tanto al seguir en una cubeta estricta como al devolver el pivote. La
mediana de las medianas resuelve exactamente el mismo subproblema si se activa el
cambio. En la implementación, una partición aleatoria de tamaño $m\ge2$ tarda $O(m)$
y se carga a sus $m-1$ comparaciones. El prefijo cuesta $O(n)$. El algoritmo
determinista con grupos de cinco tiene costo $O(m)$ en peor caso por la recurrencia
del capítulo 6, §§9–10, y $m\le n$. La §10 demuestra que ese costo es a lo sumo $cm$
para una constante $c$, así que el total es a lo sumo el del prefijo, lineal en
$4n$, más $cn$. La suma es $O(n)$ para cualquier secuencia de pivotes, así que su
esperanza también es $O(n)$ para cada entrada fija.

## 3. Comparación de las tres variantes

Medí las tres variantes con $n=100\,000$ sobre la misma permutación fija de la
sección 1, una secuencia creciente y una secuencia con todas las claves iguales.
Cada fila resume 31 corridas después de un calentamiento. Se alternó el orden de los
métodos y se usaron las mismas semillas en cada par quickselect e híbrido. Se
cronometró la selección, con sus contadores y sus arreglos auxiliares, en Windows
con Python 3 y NumPy. La selección determinista ordena cada grupo mediante
comparaciones e intercambios adyacentes, contabilizados además de las particiones.
Elegí una secuencia fija de comparaciones para los grupos. La versión de la
conferencia usa inserción y puede ahorrar comparaciones cuando el grupo ya está
ordenado. Además, el capítulo 6 cuenta hasta dos comparaciones por elemento al
repartir, y aquí se cuenta una ternaria. Por eso estos valores no se comparan
directamente con los de su tabla.

| Entrada | Método | Mediana de $C/n$ | Mediana (ms) | Cambios al determinista |
|---|---|---:|---:|---:|
| Aleatoria | Quickselect | 3.0050 | 1.34 | 0 |
| Aleatoria | Híbrido | 3.0050 | 1.29 | 5 |
| Aleatoria | Mediana de medianas | 9.7911 | 46.18 | 0 |
| Ordenada | Quickselect | 2.9677 | 0.47 | 0 |
| Ordenada | Híbrido | 2.9677 | 0.42 | 5 |
| Ordenada | Mediana de medianas | 9.7274 | 45.18 | 0 |
| Todas iguales | Quickselect | 1.0000 | 0.06 | 0 |
| Todas iguales | Híbrido | 1.0000 | 0.06 | 0 |
| Todas iguales | Mediana de medianas | 3.7498 | 1.25 | 0 |

El híbrido cambió a la mediana de las medianas en 5 de las 31 corridas de cada
entrada con claves distintas. En la entrada con todas iguales, ambos métodos
aleatorios terminaron en su primera partición y el híbrido nunca cambió.

Las medianas no muestran cuánto cuesta cambiar de método. Para verlo, corrí 4000
veces quickselect y el híbrido con las mismas semillas sobre la permutación de la
sección 1. El híbrido cambió en 927 corridas, el $23{,}2\,\%$.

| $C/n$ | Quickselect | Híbrido |
|---|---:|---:|
| Media | 3.36 | 3.77 |
| Percentil 95 | 5.04 | 7.91 |
| Percentil 99 | 6.04 | 9.97 |
| Máximo | 7.83 | 12.43 |

El híbrido no mejora lo que se observa en la práctica. Cuando cambia, paga la
constante mayor de la mediana de las medianas sobre lo que queda. Lo que compra es
una garantía: ninguna secuencia de pivotes lo lleva a $n(n-1)/2$ comparaciones, que
es el peor caso de quickselect.

Quickselect elige una posición uniforme entre las activas. Para claves distintas,
eso produce un rango uniforme, independientemente del orden de entrada. Una
entrada ordenada puede cambiar el tiempo de las operaciones con arreglos y el
resultado de una muestra finita, pero la distribución teórica de las
comparaciones es la misma que con una permutación fija de las mismas claves.

## 4. La hipótesis de claves distintas

El argumento de los pivotes centrales del capítulo 8, §9, usa que cada rango
corresponde a una clave distinta. Con repetidos, se pueden ordenar las
apariciones de cada clave por un desempate fijo solo para el análisis. Elegir
una posición sigue eligiendo uniformemente un rango entre todas las apariciones.
Cuando el rango es central, las cubetas de menores y mayores **estrictos**
quedan a lo sumo tan grandes como las que se usarían con el desempate. Por tanto,
la prueba de progreso sigue funcionando con tres cubetas. Con todas las claves
iguales, quickselect y el híbrido resuelven la selección en una sola partición,
con $n-1$ comparaciones lógicas. La selección determinista también puede cerrar
el subproblema en su primera partición principal, pero antes calcula su pivote.

En una variante que guarda solo un ejemplar del pivote y manda todos los demás
iguales al mismo lado, un arreglo de claves idénticas se reduce de $m$ a $m-1$
por paso. Buscar la mediana requiere entonces $\Theta(n^2)$ comparaciones en
quickselect sin presupuesto, aunque el pivote se elija al azar. Es el mismo
problema de partición que anticipa el capítulo 8, §6, con quicksort.

## 5. Reproducción

El cuaderno [`ejercicio-09.ipynb`](ejercicio-09.ipynb) ejecuta la batería, comprueba
contra ordenamiento todos los rangos de arreglos pequeños con repetidos y fuerza
una secuencia de malos pivotes para comprobar el cambio. Para reproducir los
resultados y la figura hacen falta Python 3, NumPy y `matplotlib`.
