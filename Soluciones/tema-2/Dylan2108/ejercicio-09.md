# Ejercicio 9: ¿cuándo conviene abandonar quickselect?

> 9. **[implementar y medir]** (capítulos 6 y 8) (a) Corre quickselect 10 000 veces sobre
>    una misma entrada de $n = 10^5$ elementos distintos buscando la mediana, y dibuja la
>    distribución del número de comparaciones dividido entre $n$. Compara la fracción de
>    corridas que pasan de $t$ veces la media con lo que permite Markov (capítulo 8, §7),
>    para varios $t$. (b) Diseña un híbrido: quickselect que, si ya gastó $4n$
>    comparaciones, sigue con la mediana de las medianas del capítulo 6 sobre el pedazo
>    que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también.
>    (c) Mide el híbrido y los dos algoritmos originales con entradas al azar, ordenadas
>    y con todas las claves iguales. ¿Qué hipótesis del capítulo 8 hace falta revisar en
>    el último caso?

**Código:** [`ejercicio-09.py`](ejercicio-09.py). `python3 ejercicio-09.py` prueba
los tres modos contra `sorted` para cada rango de todos los arreglos de longitud
1 a 7 sobre $\{0,1,2\}$, imprime las mediciones y regenera el histograma.

**Resultado.** El híbrido garantiza tiempo lineal aun si el azar escoge siempre
el mínimo. La idea es limitar el trabajo acumulado: cinco particiones de casi
$n$ elementos ya pueden costar más que toda una sucesión de particiones que
reducen el tamaño a la mitad.

## (a) ¿Cuánto se aleja una corrida de la media?

Barajé una vez los enteros de 0 a 99 999 (semilla 91). En las 10 000 corridas
busqué la mediana inferior, de rango $k=49\,999$ contando desde cero. Dejé fija
la lista y avancé un mismo generador de posiciones uniformes (semilla 90).
Cada corrida hizo las particiones completas y comprobé que devolviera 49 999.

Como en el capítulo 8, §8, cuento una comparación entre claves por clasificar
un elemento respecto del pivote en menor, igual o mayor, aunque Python pueda
evaluar dos condiciones. Quickselect conoce la posición del pivote y la omite:
una partición de tamaño $m$ cuesta $m-1$. Sea $C$ la suma de esos costos y
$X=C/n$.

![Histograma del costo por elemento de las 10 000 selecciones](ejercicio-09-distribucion.png)

Para aplicar Markov a los datos, elijo una de las 10 000 corridas con
probabilidad uniforme. Su esperanza es justamente la media muestral $\bar X$.
Como $X\ge 0$, la fracción con $X>t\bar X$ es a lo sumo $1/t$: cada una de
esas corridas aporta más de $t\bar X$ a la suma $10\,000\bar X$.
Para una corrida futura la desigualdad usa la esperanza verdadera, que aquí
solo estimamos.

| $t$ | Corridas por encima | Fracción | Markov $1/t$ |
|---:|---:|---:|---:|
| 1.25 | 1861 | 0.1861 | 0.8000 |
| 1.50 | 574 | 0.0574 | 0.6667 |
| 1.75 | 145 | 0.0145 | 0.5714 |
| 2.00 | 30 | 0.0030 | 0.5000 |
| 2.50 | 0 | 0.0000 | 0.4000 |

La media fue $\bar X=3.389845$. Solo 30 de las 10 000 corridas superaron el
doble de esa media, aunque Markov permitiría hasta 5 000. La cola observada
cae mucho más rápido que la cota. Que ninguna corrida superara $2.5\bar X$
tampoco prueba que sea imposible.

## (b) Un presupuesto para la fase aleatoria

Si quedan $m$ claves, llamo $l$ y $g$ a las cantidades estrictamente menores
y mayores que el pivote $p$. En el arreglo ordenado las copias de $p$ ocupan
el intervalo $[l,m-g)$. De ahí salen las tres decisiones:

- Si $k<l$, sigo entre las menores con el mismo $k$.
- Si $l\le k<m-g$, devuelvo $p$.
- Si $k\ge m-g$, sigo entre las mayores con rango $k-(m-g)$.

Así se conserva la clave buscada y cada paso que continúa descarta por lo
menos el pivote. La regla vale para cualquier elección de $p$.

El híbrido empieza con $4n$ comparaciones disponibles, donde $n$ es el tamaño
original. Si el saldo llega a cero al terminar una partición, aplico la regla
anterior y resuelvo lo que quede con mediana de medianas. Si se agota **durante**
una partición, descarto las listas parciales y paso a mediana de medianas con
el mismo arreglo y rango que tenía al empezar esa partición. Todavía no sé
cuántos menores hay, así que sería prematuro descartar un lado.

Por ejemplo, al buscar el máximo de $0,\ldots,99$ y forzar siempre el mínimo,
las primeras cuatro particiones gastan $99+98+97+96=390$. Solo quedan diez
comparaciones para la quinta. El programa verifica que tras gastarlas el costo
restante coincide con seleccionar el rango 95 entre $4,\ldots,99$.

**Peor caso.** Cada partición completa con $m\ge 2$ toma tiempo
$O(m)=O(m-1)$, así que juntas toman $O(4n)$. Incluso si copiar el arreglo para
la única partición interrumpida cuesta $O(n)$, el total sigue siendo lineal.

En la fase determinista ordeno por inserción grupos de cinco y selecciono
recursivamente la mediana inferior de sus medianas. Por cada lado hay al menos
la mitad de las medianas en sentido no estricto. Salvo el posible grupo
incompleto, cada una garantiza tres claves de ese lado. Por tanto, al menos
$3m/10-3$ claves son $\ge p$ y otras tantas son $\le p$ (pueden coincidir).
El lado estricto elegido tiene tamaño a lo sumo $7m/10+3$. Para $m$ grande,

$$
T(m)\le T(\lceil m/5\rceil)+T(\lfloor 7m/10+3\rfloor)+cm.
$$

Los tamaños suman a lo sumo $0.9m+4\le 0.95m$ para $m\ge80$. Por inducción
$T(m)\le Am$ tomando $A\ge20c$ y ampliándolo para cubrir los casos menores.
El híbrido hace una sola transición y quedan a lo sumo $n$ claves. Su tiempo
total está acotado por una constante por $n$ **para toda secuencia de pivotes**;
al tomar esperanza se conserva la misma cota.

## (c) Las tres entradas

Usé la permutación de (a), su versión creciente y 100 000 copias de 49 999.
Para cada par de entrada y algoritmo hice 20 selecciones de la mediana inferior
(semillas de 0 a 19, las mismas para quickselect y el híbrido). En la fase
determinista conté también las comparaciones de inserción y de la selección
recursiva. Como de las medianas solo conservo el valor del pivote, clasifico
las $m$ claves en cada partición determinista.

La tabla da la media de $C/n$ y la mediana de los milisegundos por selección
medidos con `perf_counter`, sin generar la entrada. Los tiempos son orientativos:
Linux 6.17 x86-64, AMD Ryzen 5 3500U, Python 3.12.3 y Matplotlib 3.9.2.

| Entrada | Algoritmo | Media de $C/n$ | Tiempo (ms) |
|---|---|---:|---:|
| Azar | Quickselect | 3.03061 | 40.11 |
| Azar | Mediana de medianas | 8.23672 | 146.78 |
| Azar | Híbrido | 3.16473 | 37.33 |
| Creciente | Quickselect | 3.34943 | 19.87 |
| Creciente | Mediana de medianas | 5.84747 | 76.72 |
| Creciente | Híbrido | 3.55994 | 20.01 |
| Iguales | Quickselect | 0.99999 | 4.72 |
| Iguales | Mediana de medianas | 2.24998 | 27.49 |
| Iguales | Híbrido | 0.99999 | 4.61 |

El híbrido pagó algo más en comparaciones que quickselect en las dos entradas
sin empates, pero mucho menos que construir siempre el pivote determinista.
El límite de $4n$ solo rige la fase aleatoria: el costo de terminar con mediana
de medianas se suma a lo ya gastado.

En orden creciente, escoger una **posición uniforme** sigue dando un rango
uniforme. Por eso con claves distintas quickselect tiene la misma distribución
de costos para ambos órdenes, aunque las 20 muestras puedan diferir. En cambio,
la inserción en un grupo ya ordenado termina cada búsqueda tras una comparación.

**¿Y si hay empates?** El lema de pivotes centrales del capítulo 8, §9,
supone claves distintas: un rango $r$ daba exactamente $r$ menores y $m-1-r$
mayores. Para recuperar el argumento, desempato mentalmente por posición.
Un índice uniforme vuelve a dar un rango uniforme. Al borrar el desempate,
los dos lados estrictos solo pueden achicarse, así que al menos la mitad de
las posiciones sigue dando pivotes centrales. Con todas las claves iguales
ambos lados están vacíos: quickselect y el híbrido terminan en $n-1$
comparaciones. Mediana de medianas también termina tras su primera partición
exterior, pero antes debe construir el pivote.
