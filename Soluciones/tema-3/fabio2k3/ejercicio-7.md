# Solución ejercicio 7

## Inciso A

| Problema | ¿Está en P con entrada unaria? | Justificación |
| :--- | :--- | :--- |
| Suma de subconjuntos | Sí | Programación dinámica O(nT). |
| Partición | Sí | Programación dinámica O(nT). |
| Mochila | Sí | Programación dinámica O(nW). |
| 3-PARTICIÓN | No, salvo que P = NP | Es fuertemente NP-completo incluso en unario. |
| Makespan con m parte de la entrada | No, salvo que P = NP | Es fuertemente NP-duro. |
| TSP con distancias 1 y 2 | No, salvo que P = NP | Es NP-completo incluso con esas distancias. |


Analicemos cada caso:
---------------------

1. Suma de subconjunto (pertenece a P)

El capítulo 16 presenta una programación dinámica que determina qué sumas se pueden formar hasta alcanzar la meta T

Su complejidad es: O(nT)

con codificación binaria, T puede ser exponenecial respecto al número de bits que lo representa, pero con condición unaria, la entrada ya ocupa al menos T símbolos

Por lo tatno, O(nT) es polinomial en el tamaño de la entrada unaria

2. Partición (pertenece a P)

Utilizamos la misma idea de suma de subconjuntos.

Sea => ∑ai  (con i = 1 hasta)

Existe una partición en dos grupos de igual suma <=> T es par y existe un subconjunto cuya suma sea T/2

la programación dinámica cuesta: O(nT) 

Como los números están codificados en unario, este tiempo es polinomial en el tamaño de la entrada

3. Mochila => pertenece a P

El capítulo 20 presenta una programación dinámica con complejidad: O(nW), donde W es la capacidad de la mochila

Con codificación unaria, W\ está acotado por el tamaño de la entrada. Por lo tanto el algoritmo es polinomial.

Esto no contradice que mochila sea NP-completo con codificación binaria => precisamente, su dificultad depende de que los números puedan ser enormes respecto a su representación.

4. 3-Partición (no pertenece a, a menos que P = NP)

El capítulo 23, §8 establece que 3-PARTICIÓN es fuertemente NP-completo. En particular, se indica que sigue siendo NP-completo incluso cuando sus números se escriben en unario.

=> cambiar la representación a unario no elimina su dificultad:

3-PARTICIÓN ∉ P, si P != NP 

5. Makespan con m parte de la entrada (no pertenece a, a menos que P = NP)

El teorema 4 del capítulo 23 demuestra que el problema es fuertemente NP-duro mediante una reducción desde 3-PARTICIÓN.

La reducción construye:
- 3q con duraciones ti = ai
- m = q máquinas
- un límite de makespan B

COmo los números se copian sin agrandarlos, la reducción sigue siendo polinomial cuando las duraciones están escritas en unario. Así, el problema continúa siendo NP-duro con codificación unaria: Makespan con m libre ∉ P, si P != NP

6. TSP con distancias 1 y 2 (no pertenece a, a menos que P = NP)

El teorema 4 del capítulo 19 demuestra que CICLO-HAMILTONIANO se reduce polinomialmente a TSP incluso cuando las distancias solo pueden valer 1 o 2:

d(u, v) = - 1 si {u, v} ∈ E
          - 2 si {u, v} ∉ E

La reducción establece un presupuesto B = n. Existe un recorrido de costo como máximo n si y solo si el grafo original tiene un ciclo hamiltoniano. Como los únicos valores utilizados son 1 y 2, su representación unaria tiene tamaño constante por distancia. La reducción sigue siendo polinomial.

Por lo tanto => TSP continúa siendo NP-completo incluso con distancias unarias de 1 y 2

## Inciso B

1. Reducción de 3-SAT a suma de subconjuntos => NO

En el capítulo 19, §8–9, la reducción construye:
- 2n + 2k números
- cada número tiene n + k dígitos
- una meta T tiene n + k dígitos

Con representación binaria o decimal, el tamaño de esos números se mide por su cantidad de dígitos, por lo que la reducción es polinomial. Pero en el propio cap. 19 se señala que: T es del orden de 10^(n + k)

Con representación unaria, escribir T requiere T símbolos. Por tanto, la salida tendría tamaño exponencial: Θ(10^(n + k))

Así que la reducción deja de ser polinomial cuando su salida se escribe en unario. Esto explica por qué la reducción no contradice que suma de subconjuntos esté en P con codificación unaria

2. Reducción de 3-PARTICIÓN a makespan => SÍ

El capítulo 23, §8 construye la instancia de makespan copiando directamente los números de 3-PARTICIÓN: ti = ai, m = q

No aumenta los valores numéricos de las tareas.

Además, 3-PARTICIÓN sigue siendo NP-completo cuando su entrada está escrita en unario. 

Por lo tanto partiendo de esa versión unaria, la construcción produce una instancia de makespan cuyo tamaño también es polinomial en el tamaño de la entrada.

En consecuencia, la reducción sigue siendo polinomial con codificación unaria. Esta es precisamente la diferencia entre las dos reducciones => la 1ra genera números exponencialmente grandes, la 2da simplemente copia los números de entrada.

## Inciso C

EL FFTAS de mochila del cap 23 sigue siendo válido y continúa teniendo tiempo => O(n^3/𝜖)

Por tanto sigue siendo un FPTAS en el modelo unario. Sin embargo ahora tenemos algo más fuerte => podemos resolver mochia exactamente en tiempo polinomial utilizando la programación dinámica => O(nW)

Esto ocurre porque W, al estar escrito en unario, está acotado por el tamaño de la entrada.

En consecuencia:
- El FPTAS sigue proporcionando una solución con valor de al menos (1-𝜖)OPT.
- Pero ya no encesitamos aproximar, podemos ontener el óptimo exacto en tiempo polinomial
- En este modelo el FPTAS pierde buena parte de su utilidad práctica como herramienta para evitar la resolcuión exacta

El FPTAS puede obtener la solución exacta eligiendo 𝜖 = 1/(n*v_max + 1)

como OPT <= n*v_max

la aproximación tiene un error menor que 1. Como los valores son enteros, necesariamente devuelve el óptimo. Con entrada unaria, este valor de 1/𝜖 también está acotado polinomialmente por el tamaño de la entrada.