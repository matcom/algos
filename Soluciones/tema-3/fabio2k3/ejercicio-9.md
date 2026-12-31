# Ejercicio 9 — Reducción de 3-SAT a conjunto independiente

## Metodología que usé en el experimento

Para realizar el experimento, combiné la reducción de 3-SAT a conjunto independiente del capítulo 18, §2, con el algoritmo independiente_max del capítulo 20, §10.

Generé fórmulas aleatorias con las siguientes características:
- Número de variables: n ∈ {3, 4, 5, 6}.
- Número de cláusulas: m = 2n y m = 4n.
- Cada cláusula contiene tres variables distintas, con signos elegidos aleatoriamente.
- Se generaron 30 fórmulas para cada combinación.
- Se utilizó la semilla 42 para poder repetir el experimento.

La reducción construye un grafo con tres vértices por cada cláusula. Por tanto, el grafo resultante tiene N = 3m vértices. Los vértices de una misma cláusula se conectan entre sí, y también se conectan aquellos que representan literales contradictorios.

La propiedad fundamental de esta reducción es => una fórmula 3-SAT es satisfacible si y solo si el grafo tiene un conjunto independiente de tamaño al menos m.

Es decir: φ es satisfacible <=> α(G) ≥ m

Para comprobar que la implementación era correcta, comparé el resultado de la reducción con una solución por fuerza bruta que prueba todas las asignaciones posibles de las variables. En las 240 fórmulas generadas, ambos métodos dieron la misma respuesta.

Los resultados obtenidos fueron los siguientes:
------------------------------------------------


| n | m | N = 3m | Fórmulas SAT | Llamadas medias a rec | Mínimo | Máximo | 2ⁿ | 2αᴺ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 6 | 18 | 30/30 | 30.67 | 11 | 53 | 8 | 661.34 |
| 3 | 12 | 36 | 28/30 | 304.60 | 173 | 437 | 8 | 218,686.25 |
| 4 | 8 | 24 | 30/30 | 91.87 | 19 | 205 | 16 | 4,573.24 |
| 4 | 16 | 48 | 28/30 | 1,680.07 | 617 | 2,687 | 16 | 10,457,277.94 |
| 5 | 10 | 30 | 30/30 | 205.27 | 59 | 381 | 32 | 31,624.44 |
| 5 | 20 | 60 | 26/30 | 7,515.53 | 2,721 | 11,981 | 32 | 500,052,744.00 |
| 6 | 12 | 36 | 30/30 | 581.20 | 155 | 1,409 | 64 | 218,686.25 |
| 6 | 24 | 72 | 25/30 | 40,193.13 | 7,995 | 78,429 | 64 | 23,911,839,038.02 |

La constante utilizada para calcular la cota teórica fue α ≈ 1.380278.


## Comparación con la fuerza bruta y la cota teórica

Fuerza bruta
--------------

La fuerza bruta sobre una fórmula 3-SAT prueba las 2ⁿ asignaciones posibles.

Por otro lado, independiente_max trabaja sobre el grafo generado por la reducción y realiza distintas llamadas recursivas para encontrar un conjunto independiente máximo.

Los resultados muestran que el número medio de llamadas a rec es superior al número de asignaciones de fuerza bruta en todas las combinaciones.

Por ejemplo, para n = 6:

- Con m = 12, la fuerza bruta prueba 64 asignaciones, mientras que independiente_max realiza una media de 581.20 llamadas recursivas.
- Con m = 24, la fuerza bruta sigue probando 64 asignaciones, pero el algoritmo realiza una media de 40,193.13 llamadas.

Se aprecia que aumentar el número de cláusulas incrementa considerablemente el trabajo del algoritmo sobre el grafo.

Hay que tener en cuenta que las llamadas recursivas y las asignaciones de fuerza bruta no representan exactamente la misma cantidad de operaciones. Esta comparación permite observar el tamaño de la exploración, pero no establecer directamente una comparación de tiempos de ejecución.


Comparación con la cota del teorema 7
--------------------------------------

El teorema 7 del capítulo 20 establece que el número de llamadas recursivas está acotado por:

T(N) ≤ 2α^N

donde α ≈ 1.380278.

En los experimentos, todas las mediciones quedaron por debajo de esta cota.

Por ejemplo, para n = 6 y m = 24:

- Llamadas medias observadas: 40,193.13.
- Cota teórica: 2α⁷² ≈ 23,911,839,038.02.

La diferencia es bastante grande, pero esto es normal => la cota representa un límite superior para el peor caso y no una estimación de lo que necesariamente ocurrirá con entradas aleatorias.


¿Por qué influye tanto el tamaño de la instancia generada?
------------------------------------------------------------

La principal razón del crecimiento observado es que la reducción aumenta el tamaño de la instancia. La fórmula original tiene n variables y m cláusulas, pero el grafo resultante tiene N = 3m vértices.

Por tanto:

- Si m = 2n, el grafo tiene 6n vértices.

- Si m = 4n, el grafo tiene 12n vértices.


Esto significa que al duplicar el número de cláusulas, también se duplica el número de vértices del grafo. Además, las conexiones entre literales de distintas cláusulas pueden generar una cantidad cuadrática de aristas respecto a m.

Esto explica por qué el algoritmo recursivo termina trabajando sobre una instancia mucho mayor que la fórmula original. Se observa claramente en el caso n = 6: al pasar de 12 a 24 cláusulas, las llamadas medias aumentan de 581.20 a 40,193.13.

Por tanto, el tamaño de la instancia generada por la reducción tiene un efecto importante en el rendimiento del algoritmo.


¿Por qué el teorema 8 puede utilizar esta reducción para pasar la ETH?
-----------------------------------------------------------------------

Aunque la combinación de la reducción con independiente_max no sea especialmente eficiente en la práctica, eso no impide utilizarla en una demostración teórica.

La diferencia está en lo que se quiere demostrar. En el experimento medimos el comportamiento de un algoritmo concreto, mientras que el teorema 8 estudia la relación entre la complejidad de 3-SAT y la de conjunto independiente.

La reducción conserva la respuesta de la instancia y genera un grafo con N = 3m vértices.

Para aplicar este razonamiento a la ETH se consideran instancias dispersas de 3-SAT, en las que el número de cláusulas cumple m = O(n). En consecuencia:

N = 3m = O(n)

Supongamos que existiera un algoritmo para conjunto independiente con tiempo de ejecución subexponencial respecto al número de vértices, es decir, 2^N.

Podríamos combinarlo con la reducción de 3-SAT a conjunto independiente. Como la reducción tiene tamaño polinomial y N = O(n), obtendríamos un algoritmo subexponencial para 3-SAT:

2^N = 2^n

Esto contradiría la ETH, que establece que no existe un algoritmo subexponencial para 3-SAT.

Por eso, la reducción permite transferir la dificultad de 3-SAT a conjunto independiente, aunque el algoritmo concreto utilizado en el experimento no sea práctico.

Además, el algoritmo estudiado tiene una cota exponencial O(αᴺ), no subexponencial, por lo que sus resultados no contradicen la ETH.
