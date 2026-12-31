# Solución ejercicio 9

## Inciso A

Se ejecutó Quickselect 10 000 veces sobre una misma entrada aleatoria de n=10^5 elementos distintos, buscando la mediana. En cada ejecución se contabilizaron las comparaciones y se normalizaron dividiéndolas entre n.

Los resultados obtenidos fueron:

- Media: 339237.92 comparaciones
- Media normalizada: 3.39238
- Mínimo: 150819.
- Máximo: 827203.
- Desviación estándar: 97161.16.

La desigualdad de Markov establece que, para t>1, P(C > tE[C]) <= (1/t)


Comparando la probabilidad empírica con la cota:
------------------------------------------------

| t | Probabilidad empírica | Cota de Markov |
|---:|---:|---:|
| 1.5 | 0.0547 | 0.6667 |
| 2 | 0.0029 | 0.5000 |
| 3 | 0 | 0.3333 |
| 4 | 0 | 0.2500 |
| 5 | 0 | 0.2000 |
| 10 | 0 | 0.1000 |

La probabilidad empírica de superar t veces la media es considerablemente menor que la cota de Markov, que resulta bastante conservadora.


## Inciso B

El híbrido ejecuta Quickselect aleatorio hasta alcanzar 4n comparaciones. Si supera este presupuesto, continúa con mediana de las medianas sobre el subproblema restante.

Peor caso:
----------

Quickselect realiza como máximo 4n+O(n) comparaciones antes de activar el algoritmo determinista. Mediana de las medianas sobre el subproblema restante cuesta O(n) en el peor caso (se busca en ese pedazo el elemento de rango k - lo, donde lo es el inicio del pedazo; y como el presupuesto se comprueba entre particiones, se pasa de 4n comparaciones como máximo en una partición, o sea a lo sumo n más).

Por lo tanto: T(n) <= 4n + O(n) = O(n).


Costo esperado:
---------------

Como el algoritmo está acotado por su costo en el peor caso, que es O(n), su costo esperado también es: E[T(n)] = O(n).


## inciso C

Se compararon Quickselect, mediana de las medianas y el híbrido con entradas aleatorias, ordenadas y con claves iguales, usando n=10^5.

Comparaciones realizadas
--------------------------

| Entrada | Quickselect | Mediana de medianas | Híbrido |
|---|---:|---:|---:|
| Aleatoria | 338,776 | 819,670 | 337,456 |
| Ordenada | 278,090 | 582,685 | 349,995 |
| Claves iguales | 100,000 | 224,998 | 100,000 |

Tiempos medios (ms)
------------------------

| Entrada | Quickselect | Mediana de medianas | Híbrido |
|---|---:|---:|---:|
| Aleatoria | 113.74 | 290.98 | 107.03 |
| Ordenada | 67.69 | 173.88 | 90.77 |
| Claves iguales | 20.68 | 60.39 | 20.77 |

En entradas aleatorias, el híbrido obtuvo resultados similares a Quickselect (la pequeña diferencia es ruido). En entradas ordenadas, Quickselect obtuvo menos comparaciones en esta experimentación, pero esa diferencia no es significativa: con pivote aleatorio la distribución del costo no depende del orden de la entrada, y la desviación estándar por corrida (aprox. 0.97n, según el inciso A) es mayor que esa diferencia, así que se debe al ruido de pocas repeticiones. 
La mediana de las medianas fue el algoritmo más costoso en las tres entradas, aunque garantiza un peor caso lineal.

En el caso de claves iguales, Quickselect y el híbrido necesitaron exactamente n comparaciones gracias a la partición de tres vías

La hipótesis del capítulo 8 que debe revisarse es la de **claves distintas**, necesaria para que el pivote aleatorio tenga un rango uniformemente distribuido. Con claves iguales, esta hipótesis no se cumple, por lo que el análisis probabilístico habitual de Quickselect no se aplica directamente. La partición en tres vías lo arregla: con claves repetidas el pedazo que queda es a lo sumo el que quedaría con claves distintas, así que el costo esperado no empeora (con una partición en dos que deje los iguales de un lado, en cambio, el costo se vuelve cuadrático, como en el capítulo 8, §6).
 