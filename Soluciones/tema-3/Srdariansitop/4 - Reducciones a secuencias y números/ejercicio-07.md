# Pregunta 7: 

CAMINO-MÁS-LARGO pregunta si un grafo no dirigido con pesos positivos tiene un camino simple de peso al menos $L$. Demuestra que es NP-completo. Puedes usar que camino hamiltoniano es NP-completo (capítulo 16, ejercicio 6, más el teorema 3). ¿Por qué no contradice que el camino más **corto** se calcule en tiempo polinomial?

---

**Notación.** Una instancia de CAMINO-MÁS-LARGO es $(G, w, L)$, con $G = (V, E)$ no dirigido de $n$ vértices, pesos $w : E \to \mathbb{Z}_{>0}$ y una cota $L$. El peso de un camino es la suma de los pesos de sus aristas, y un camino es **simple** si no repite vértices. CAMINO-HAMILTONIANO pregunta si $G$ tiene un camino simple que pasa por todos los vértices.

## Está en NP

El certificado es la sucesión de vértices del camino. Se comprueba en tiempo $O(n + |E|)$ que no repite vértices, que cada par consecutivo es una arista y que la suma de los pesos es al menos $L$.

## CAMINO-HAMILTONIANO es NP-completo

Se encadenan tres resultados:

1. el teorema 1, 3-SAT $\le_p$ CICLO-HAMILTONIANO dirigido;
2. el teorema 3, que pasa de dirigido a no dirigido;
3. el ejercicio 6 del capítulo 16, CICLO-HAMILTONIANO $\le_p$ CAMINO-HAMILTONIANO, que copia un vértice y cuelga una hoja de cada copia.

Por transitividad, CAMINO-HAMILTONIANO (no dirigido) es NP-completo.

## La reducción

Dado $G$, se devuelve $(G, w \equiv 1, L = n - 1)$: el mismo grafo, todos los pesos 1 y la cota $n - 1$.

**Teorema.** $G$ tiene un camino hamiltoniano si y solo si tiene un camino simple de peso al menos $n - 1$ con pesos 1. Por lo tanto, CAMINO-MÁS-LARGO es NP-completo.

*Demostración.* Con pesos 1, el peso de un camino es su número de aristas. Un camino simple con $\ell$ aristas pasa por $\ell + 1$ vértices distintos, así que $\ell \le n - 1$.

- (⇒) Un camino hamiltoniano pasa por los $n$ vértices y tiene $n - 1$ aristas: peso $n - 1$.
- (⇐) Un camino simple de peso $\ge n - 1$ tiene $\ell \ge n - 1$ aristas, y con la cota anterior, $\ell = n - 1$. Pasa por $n$ vértices distintos, es decir, por todos: es hamiltoniano.

La reducción copia el grafo y escribe un número, así que es lineal. Con la pertenencia a NP, CAMINO-MÁS-LARGO es NP-completo, incluso con todos los pesos iguales a 1. $\blacksquare$

**Comprobación.** Se tomaron 300 grafos al azar con 1 a 8 vértices: 118 tienen camino hamiltoniano y 182 no. "Hay un camino de peso $\ge n - 1$ con pesos 1" coincide con "hay camino hamiltoniano" en todos. El camino más largo se calculó con una programación dinámica sobre subconjuntos de vértices, que es exponencial.

## Por qué no contradice que el más corto sea polinomial

Son problemas distintos, y lo que hace fácil al más corto no vale para el más largo.

**El más corto tiene subestructura óptima.** Con pesos positivos, cada tramo de un camino más corto es un camino más corto entre sus extremos. Si no lo fuera, se lo cambiaría por uno más corto, y el resultado seguiría siendo un camino, porque un recorrido más corto que repitiera un vértice se podría acortar más quitando el ciclo. Dijkstra y Bellman-Ford se apoyan en eso. La restricción "simple" no cuesta nada: un recorrido más corto con pesos positivos ya es simple.

**El más largo no la tiene.** En el ejemplo de la figura, de $s$ a $t$, con aristas $s - u$ y $u - t$ de peso 1, $s - v$ de peso 1, y $v - t$ y $u - v$ de peso 5:

- el más corto de $s$ a $t$ es $s - u - t$, de peso 2;
- el más largo de $s$ a $t$ es $s - u - v - t$, de peso 11;
- pero su tramo $s - u - v$, de peso 6, **no** es el camino más largo de $s$ a $v$. Ese es $s - u - t - v$, de peso 7, que pasa por $t$ y no se puede extender hasta $t$ sin repetir vértices.

El camino más largo hasta un vértice intermedio puede gastar los vértices que el resto del camino necesita. La parte difícil es la restricción "simple": sin ella, con un ciclo el peso crece sin cota. Cambiar los pesos por $-w$ tampoco ayuda, porque convierte el problema en un camino más corto **simple** con ciclos negativos, donde Bellman-Ford no sirve.

No hay contradicción: la NP-completitud se refiere al más largo, y el más corto se resuelve por un camino, la subestructura óptima, que el más largo no tiene. Que dos problemas se parezcan en el enunciado no dice que tengan la misma dificultad. Con pesos 1, el más corto es una BFS y el más largo contiene a CAMINO-HAMILTONIANO.

**Conclusión.** Con pesos 1 y $L = n - 1$, un camino simple de peso $\ge L$ tiene que pasar por todos los vértices: es un camino hamiltoniano. Así que CAMINO-MÁS-LARGO es NP-completo, incluso con pesos unitarios. No contradice que el más corto esté en P, porque el más corto tiene subestructura óptima y es automáticamente simple, y el más largo no: su mejor tramo hasta un vértice intermedio puede usar vértices que el resto del camino necesita.

## Código

`extra 07/generate.py` compara, en grafos al azar, el camino hamiltoniano por fuerza bruta con el camino simple más pesado con pesos 1. En el ejemplo, calcula el más corto con Dijkstra y el más largo entre dos vértices con la programación dinámica. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_corto_largo.png` (por qué no contradice que el más corto sea polinomial).** El ejemplo con el camino más corto de $s$ a $t$ en azul y el más largo en naranja.

**`fig2_comprobacion.png` (la reducción).** Los 300 grafos, con y sin camino hamiltoniano, con 0 fallos.
