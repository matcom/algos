
# Solución ejercicio 8

## Inciso A

Primera cota: emparejamiento maximal
--------------------------------------

Sea M un emparejamiento del grafo, es decir un conjunto de aristas que no comparten vértices. Para cubrir cada arista necesitamos seleccionar al menos uno de sus extremos, como ninguna comparte vértices con otra, necesitamos al menos un vértice diferente por cada arista

Por lo tanto cualquier vertex cover C cumple: |C| >= |M|

Esto demuestra que el tamaño de un emparejamiento es una cota inferior válida para el vertex cover mínimo.

Segunda cota: relajación lineal
-----------------------------------

En el problema original, cada variable x_v solo puede tomar los valores 0 o 1. En la relajación lineal permitimos que tome cualquier valor entre 0 y 1.

Las restricciones son:

- Minimizar ∑ x_v
- x_u + x_v >= 1 para cada arista {u,v}
- 0 <= xᵥ <= 1

Al permitir más valores la relajación puede obtener un resultado igual o menor que el óptimo original 

Por lo tanto => LP <= OPT

Así, el óptimo de la relajación también es una cota inferior válida

Relación entre ambas cotas.
------------------------------

Sea M cualquier emparejamiento. Para cada arista {u,v} de M tenemos la restricción x_u + x_v >= 1.

Como las aristas no comparten vértices, podemos sumar estas restricciones sin repetir variables y obtenemos: ∑ xᵥ >= |M|

Por tanto el óptimo de la relajación también cumple: LP ≥ |M|

Esto demuestra que la relajación lineal proporciona una cota al menos tan fuerte como cualquier emparejamiento.

## Inciso B

El algoritmo comienza con un vertex cover válido como mejor solución inicial. Después selecciona una arista que todavía no está cubierta y crea dos ramas => una donde selecciona un extremo y otra donde selecciona el otro

Esto permite considerar todas las posibilidades ya que cualquier vertex cover debe contener al menos uno de los extremos de esa arista. Para podar ramas, sumamos los vértices ya seleccionados y la cota inferior del grafo restante. Si este resultado es igual o mayor que el tamaño de la mejor solución encontrada descartamos la rama porque no puede mejorarla.

Cuando ya no quedan aristas => tenemos un vertex cover completo y actualizamos la mejor solución si es necesario.

Por ende, el algoritmo es exacto porque considera todas las posibilidades necesarias y únicamente descarta ramas que no pueden mejorar la solución actual. Al finalizar, devuelve un vertex cover mínimo.

## Inciso C

Para comparar las dos cotas implementamos ambas versiones del algoritmo y las probamos con grafos aleatorios de entre 10 y 30 vértices

Utilizamos una probabilidad de 0.10 para generar cada arista y realizamos 10 repeticiones por cada tamaño. Se mide el número medio de nodos explorados y el tiempo medio de ejecución.

Los resultados fueron los siguientes:

| Vértices | Aristas medias | Óptimo medio | Nodos emp. | Tiempo emp. (s) | Nodos LP | Tiempo LP (s) |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 4.4 | 2.8 | 11.0 | 0.000028 | 10.0 | 0.002886 |
| 12 | 6.3 | 3.5 | 14.0 | 0.000037 | 13.4 | 0.005168 |
| 14 | 8.4 | 4.4 | 16.2 | 0.000047 | 15.6 | 0.012714 |
| 16 | 12.1 | 5.8 | 31.0 | 0.000074 | 28.2 | 0.026606 |
| 18 | 15.0 | 6.6 | 60.8 | 0.000140 | 41.8 | 0.057996 |
| 20 | 18.3 | 7.9 | 68.2 | 0.000209 | 39.4 | 0.069590 |
| 22 | 22.8 | 9.3 | 107.6 | 0.000309 | 63.2 | 0.170965 |
| 24 | 27.0 | 10.0 | 173.6 | 0.000480 | 90.4 | 0.264865 |
| 26 | 32.0 | 11.2 | 222.0 | 0.000714 | 81.6 | 0.489816 |
| 28 | 38.7 | 13.1 | 591.4 | 0.001976 | 252.2 | 1.419648 |
| 30 | 45.6 | 14.3 | 791.8 | 0.002961 | 196.0 | 1.960834 |

Análisis de los resultados.
----------------------------

Observamos que la variante con relajación lineal explora menos nodos en todos los tamaños probados. La diferencia aumenta especialmente en los grafos más grandes. Por ejemplo con 30 vértices pasa de 791.8 a 196 nodos de media, una reducción aproximada del 75.2 %. Sin embargo, esto no significa que sea más rápida. El cálculo de la relajación lineal tiene un costo mayor que obtener un emparejamiento maximal. Con 30 vértices por ejemplo, la primera variante tarda aproximadamente 0.003 segundos, mientras que la segunda tarda 1.96 segundos.

Por lo tanto aunque la relajación lineal consigue podar más ramas, su costo de cálculo no compensa esa reducción en nuestros experimentos