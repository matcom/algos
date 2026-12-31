# Ejercicio 10 solución

## Inciso A

Teenmos 200 trabajos cada uno con una duración de p_i y 4 servidores idénticos. El objetivo es asignar todos los trabajos de manera que el tiempo de finalización del último servidor sea lo menor posible

es decir queremos minimizar => C_max = max(C_1, C_2, C_3, C_4) , donde C_i es la carga total asiganda al serividor i.

para esto usamos LPT que es Longest Processing Time que tiene una razón de aproximación

=> C_max(LPT) / OPT <= 4/3 - 1/(3m)

con 4 servidores seria => 4/3 - 1/ 12 = 5/4, por lo tanto la garantía es 5/4, es decir el makespan obtenido no supera 1.25 veces el óptimo

Analicemos el tiemp de ejecicución:
- Ordenar los trabajos => O(n log n)
- Asignar cada trabajo al servidor menos cargado mediante una cola de prioridad => O(log m) por trabajo 
por lo tanto la complejidad total => O(n*log n + n*log m)

¿Cambia lago si tenemos 200 servidores?
---------------------------------------

nuestro problema sigue siendo el mismo pero en este caso el número de máquinas aumenta, siguiendo utilizando LPT la garantía para a ser: 4/3 - 1/(3*200) ≈ 1.3317

el tiempo sigue siendo el mismo que vimos anteriormente por lo que el algoritmo continúa siendo polinomial

la diferencia con nuestro problema anterior es que ya no tenemos una cantidad fija de servidores, esto nos importa  a la hora de considerar algoritmos exactos y esquemas de aproximación diseñados para un número fijo de máquinas

## inciso B

Ahora tenemos un solo servidor con una capacidad máxima de 8 horas, cada trabajo tiene una duración t_i y un beneficio b_i. El objetivo es seleccionar los trabajos que produzcan el mayor beneficio total sin superar las 8 horas disponibles

nuestra función objetivo sería: max(∑b_i*x_i)

s.a:
- ∑(t_i*x_i) <= 8
x_i ∈ {0, 1} para todo i ∈ {1, ..., n}

donde (x_i = 1) indica que el trabajo i es seleccionado, mientras que x = 0 es que no se selecciona

Este problema corresponde al de mochila 0/1, donde las duraciones representan los pesoso de los elementos, los beneficios representan sus valroes y las 8 horas representan la capacidad máxima

Para resolverlo vamos a usar programación dinámica exacta. La idea consistiría en construir una tabla donde cada estado representa el beneficio máximo que podemos ibtener considerando los primeros i trbajos y una capacidad determinada, para cada trabajo tenemos 2 posibildiades seleccionarlo siempre que no suepre el limite o no hacerlo.

La complejidad temporal es O(n*8) considerando que la capacidad está expresada en unidades enteras y la complejidad espacial O(n*8) utilizando una tabla completa, este algoritmo nos permite encontrar una solución óptima, es decir, el mayor beneficio posible sin superar las 8 horas disponibles