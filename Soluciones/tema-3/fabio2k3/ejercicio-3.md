# Solución Ejercicio 3

Sea G = (V, E) con n = |V|

El algoritmo considerado:

1. Calcula un vertex cover C mediante cubrimiento_emparejamiento
2. Devuelve S = V - C

Vamos usar la relación fundamental entre ambos problemas:

S es independeinte <=> V - S es un vertex cover

## Inciso a

Sea S = V - C, donde C es un vertex cover

Supongamos que S no es independiente, entonces existen dos vértices u,v ∈ tales que: (u , v) ∈ E

Como C es un vertex cover, debe contener al menos uno de los extremos de cada arista.

Sin embargo u,v ∉ C, porque ambos pertenecen a S = V - C

Esto contradice que C sea un vertex cover, por lo tanto S = V - C es un conjunto independiente

## INciso B

Consideremos las familia de grafos formada por n/2 aristas disjuntas, para cada n par: Gn = (V, E)

donde: V = {v1, v2, ..., vn}  y E = {(v1, v2), (v3, v4), ..., (v_(n-1), vn)}

Ejecutamos el algoritmo:
Como todas las aristas son disjuntas, el algoritmo selecciona ambos extremos de cada una => C = V

Por lo tanto, devuelve: S = V - C = ∅

Sin embargo un conjunto independiente máximo puede seleccionar exactamente un extremo de cada arista: S* = {v1, v3, ..., v_(n-1)}

Así => OPT = a(Gn) = n/2

=> El algoritmo devuelve 0 vértices mientras que el óptimo tiene n/2 vértices. Su razón de aproximación para maximización no puede acotarse por ninguna constatne finita, pues el algoritmo puede devolver una solución vacía con óptimo positivo

Por lo tanto: El algoritmo no tienen razón de aproximación constante

## Inciso C

Sea  T(G) el tamaño del vertex cover mínimo

El algoritmo cubrimiento_emparejamineto slecciona ambos extremos de cada arista de un emparejamiento maximal M.

Como las aristas de un emparejamiento no comparten extremos, cualquier vertex cover debe seleccionar al menos un extremo de cada arista

Por lo tanto => |M| <= T(G)

Como el algoritmo slecciona dos vértices por cada arista del emparejamiento: |C| = 2|M| <= 2T(G)

El conjunto independiente devuelto tiene tamaño: |S| = n - |C|

Por consiguiente: |S| >= n - 2T(G)

El tamaño del conjunto independiente máximo es: a(G) = n - T(G), ahora utilizando la hipótesis T(G) <= n/3

Tenemos: n - 2T(G) >= (n - T(G)) / 2

ya que esta desigualdad equivale a: n >= 3T(G), que se cumple por hipótesis

Finalmente |S| >= n - 2T(G) >= (n - T(G)) / 2

por lo tanto => |S| >= a(G)/2

Por ende bajo la condición indicada, el algoritmo devuelve un conjunto independiente de al menos la mitad del óptimo

## Inciso D

Sabemos que (por el teorema 6 del cap. 16): conjunto independiente <=_p vertex cover

Lo cual se transfomra en: (G, K) -> (G, n - k)

La reducción es: S independiente <=> V - S es vertex cover

¿Qué conserva?
--------------

Conserva la respuesta de decisión: a(G) >= k <=> T(G) <= n - k

Es decir, existe un conjunto independiente de tamaño al menos k si y solo si existe un vertex cover de tamaño como máximo n-k

Además, existe una correspondencia entre las soluciones mediante el complemento: S = V - C

¿Qué no conserva?
------------------

No conserva directamente la razón de aproximación.

Una aproximación para vertex cover no garantiza automáticamente una aproximación para conjunto independiente, porque los objetivos se relacionan mediante una resta: |S| = n - |C|

Por ejemplo un vertex cover puede estar dentro de un factor 2 del óptimo y, aun así, su complemento puede ser muy pequeño o incluso vacío, como se demuestra en el inciso(b)

¿Por qué no contradice que la reducción sea correcta?
-----------------------------------------------------

Porque el teorema 6 demuestra una reducción polinómica entre problemas de decisión: conserva las respuestas sí/no y permite transformar las soluciones correspondientes. No afirma que conserve las garantías de aproximación de los algoritmos.

Por lo tanto = que una reducción sea correcta para demostrar equivalencia de decisión no implica que preserve la calidad de las soluciones aproximadas.

Reducción correcta no implica reducción que preserve aproximaciones