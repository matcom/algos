# Solución Ejercicio 1

Sea:
V = {0, 1, 2, 3, 4}
E = {(0,1), (1,2), (2,3), (3,4), (0,4)}

## Inciso 1
El algorimto cubirmiento_emparejamiento recorre las aristas en orden y cunado encunetra una cuyos dos extremos no están cubiertos, agrega ambos al conjunto C

Arista          Decisión                    Conjunto C
--------------------------------------------------------
(0,1)          Agrega 0 y 1                     01
(1,2)         se omite 1, ya está               01
(2,3)          Agrega 2 y 3                    0123
(3,4)         Se omite 3, ya está              0123 
(0,4)         Se omite 0, ya está              0123


Por lo tanto C  = {0, 1, 2, 3} y |C| = 4

El emparejamiento encontrado es M = {(0,1), (2,3)} y |M| = 2

La garantía del algoritmo es: |C| = 2|M| <= 2OPT


## Inciso B
El algoritmo selecciona la primera arista disponible y crea dos ramas => incluir su priemr extremo o incluir su segundo extremo. Cada selección elimina las aristas incidentes en ese vértice.

1. Caso 1: k = 2

La ejecución comienza con la arista (0,1)
- Rama 0: quedan (1,2), (2,3), (3,4)
    - Rama 1: quedan (2,3), (3,4) pero k = 0, FALLA
    - Rama 2: queda (3,4) , k = 0. FALLA

- Rama 1: quedan (2,3), (3,4)
    - Rama 2: queda (3,4) con k = 0, FALLA
    - Rama 3: no quedan aristas => ÉXITO


El agoritmo devuelve True, porque encuentra un cubrimiento de tamaño 2 => C = {1,3}

2. Caso 2: k = 3
- RAma 0: quedan (1,2), (2,3), (3,4)
    - Rama 1: quedan (2,3), (3,4)
        - Rama 2: queda (3,4), k = 0 , FALLA
        - Rama 3: no quedan aristas => ÉXITO

El algoritmo devuelve TRUE y encuentra el cubrimiento => C = {0,1,3}

El número máximo de nodos para profundidad k es: 1 + 2 + ... + 2^k = 2^(k+1) - 1

=> para k = 2 el máximo es k y para k = 3 es 15. Los árobles anteriores muestram los nodos realmente visitados, considerando la terminación anticipada al encontrar una solución.


## Inciso C

El problema de Vertex Cover se formula como: min Σ x_v , v ∈ V

s.a : 
- x_0 + x_1 >= 1
- x_1 + x_2 >= 1
- x_2 + x_3 >= 1
- x_0 + x_4 >= 1
- x_v ∈ {0,1}

La relajación lineal sustituye la última condición por: 0 <= x_v <= 1

Encontrar el óptimo de la relajación
------------------------------------

Sumando las 5 restricciones: 2(x_0 + x_1 + x_2 + x_3 + x_4) >= 5

por ende Σ x_v >= 5/2

Consideremos ahora la solución: x_0 = x_1 = x_2 = x_3 = x_4 = 1/2

Esta solución satisface todas las restricciones, ya que cada pareja de vértices suma 1

Su valor objetivo es => Σ x_v = 5* (1/2) = 5/2

Como encontramos una cota inferior de 5/2 y una solución factible que la alcanza: LP = 5/2 = 2.5

Por lo tanto es óptima.

El teorema de Hochbaum establece que: C = {v ∈ V: x_v >= 1/2}

Como todos los vértices tienen valor 1/2, se selecciona todos, C = {0, 1, 2, 3, 4}

El tamaño del cubrimiento obtenido es: |C| = 5

la garantía del teorema es: |C| <= 2LP <= 2OPT

## Inciso D

sabemos que:

S es independiente <=> V - S es un Vertex Cover

Por tanto encontrar un conjunto independiente máximo equivale a encontrar el complemento de un cubrimiento mínimo

Para C_5 un conjunto independiente máximo es: S = {0, 2}, es independiente porque no existe ninguna arista entre los vértices 0 y 2

Además, su complemento es: V - S = {1, 3, 4}

Este conjunto cubre todas las aristas del ciclo. Como el cubrimiento mínimo tiene tamaño 3, el independiente máximo tiene tamaño: a(C_5) = 5 - 3 = 2

Tabla Comparativa de REsultados
-------------------------------

El óptimo de Vertex Cover es: OPT = 3.

Por ejemplo {0, 2, 3} es un cubrimiento mínimo

| Método | Resultado | Tamaño | Razón respecto al óptimo |
| :--- | :--- | :--- | :--- |
| cubrimiento_emparejamiento | 0123 | 4 | 4/3 |
| cover_k, k = 2 | No encuentra solución | — | No aplica |
| cover_k, k = 3 | 013 | 3 | 3/3 = 1 |
| Relajación + redondeo | 01234 | 5 | 5/3 |
| Óptimo (Vertex Cover) | 023 | 3 | 1 |
| Independiente máximo | 02 | 2 | Óptimo de independiente |

Los dos métodos con garantiía 2 son cubrimiento_emparejamineto y el redondeo de la relajación lineal.

Sus razones:

- R_emparejamiento = 4/3 ≈ 1.33

- R_redondeo = 5/3 ≈ 1.667

Por lo tanto el redondeo de la relajación lineal queda más cerca de su garantía 2 porque obtiene una razón de 5/3, mientras que el algoritmo de emparejamiento obtiene 4/3.