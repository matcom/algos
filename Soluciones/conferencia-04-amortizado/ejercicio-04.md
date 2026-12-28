# Ejercicio 4 - Subir a la raíz sobre un camino


> Demuestra que, empezando desde un camino de $n$ nodos, acceder a las claves
> $1, \dots, n$ en orden cuesta $\Theta(n^2)$ en total con subir a la raíz.

Uso el camino de la conferencia: $n$ en la raíz, y cada clave $k$ es hija izquierda de
$k + 1$. El costo de un acceso es el número de rotaciones, que es la profundidad del
nodo (o 1 si ya es la raíz, cosa que aquí no pasa).

Voy a calcular el costo **exacto**. Para eso necesito saber cómo queda el árbol
después de cada acceso.

## Qué pasa al subir un nodo por una cadena de hijos izquierdos

Supongamos que $x$ está al fondo de una cadena $y_1, y_2, \dots, y_r$ donde cada uno es
hijo izquierdo del siguiente y $x$ es hijo izquierdo de $y_1$, y que $x$ no tiene hijo
derecho. Al rotar $x$ con $y_1$, el padre baja a hijo derecho de $x$. Al rotar otra vez
con $y_2$, el hijo derecho de $x$ (que es $y_1$) pasa a ser hijo izquierdo de $y_2$, y
$y_2$ pasa a ser hijo derecho de $x$. Siguiendo así, después de las $r$ rotaciones $x$
está arriba y su subárbol derecho es la **misma cadena** $y_r, y_{r-1}, \dots, y_1$,
otra vez de hijos izquierdos, con $y_r$ arriba. Subir a la raíz no acorta la cadena:
solo la cuelga del otro lado.

## El invariante

**Afirmación.** Para $1 \le j \le n$, después de acceder a $1, \dots, j$:

- la raíz es $j$;
- su subárbol derecho es la cadena $n, n-1, \dots, j+1$ ($n$ arriba, cada uno hijo
  izquierdo del anterior);
- su subárbol izquierdo tiene las claves $1, \dots, j - 1$.

*Caso $j = 1$.* En el camino inicial, $1$ está al fondo de la cadena $2, 3, \dots, n$ y
no tiene hijos. Por lo de arriba, después de $n - 1$ rotaciones queda $1$ en la raíz,
con la cadena $n, \dots, 2$ a la derecha y nada a la izquierda.

*De $j$ a $j + 1$.* La clave $j + 1$ es el fondo de la cadena derecha
$n, n-1, \dots, j+1$, así que está a profundidad $1 + (n - j - 1) = n - j$, y no tiene
hijos. Subirla por la cadena $j+2, \dots, n$ cuesta $n - j - 1$ rotaciones y la deja
como hija derecha de $j$, con la cadena $n, \dots, j+2$ como subárbol derecho y nada a
la izquierda. La última rotación la sube por encima de $j$: $j$ pasa a ser su hijo
izquierdo, conservando su propio subárbol izquierdo (las claves $1, \dots, j - 1$), y
el subárbol izquierdo vacío de $j + 1$ pasa a ser el derecho de $j$. Queda $j + 1$ en
la raíz, con la cadena $n, \dots, j+2$ a la derecha y las claves $1, \dots, j$ a la
izquierda. $\square$

## La cuenta

El primer acceso cuesta $n - 1$, y el acceso a $j + 1$ cuesta $n - j$ para
$j = 1, \dots, n - 1$:

$$T(n) = (n - 1) + \sum_{j=1}^{n-1} (n - j) = (n - 1) + \frac{n(n-1)}{2}.$$

Eso es $\Theta(n^2)$: es al menos $n(n-1)/2$ y a lo sumo $n^2$. En promedio, cada
acceso cuesta alrededor de $n/2$, que es lo que mide la sección 6 de la conferencia.
$\square$

Con $n = 8$, los costos de cada acceso son $7, 7, 6, 5, 4, 3, 2, 1$. Los dos primeros
son iguales: el acceso a 1 no le sirvió de nada al acceso a 2, que sigue al fondo de
una cadena del mismo largo.

## Y después de la ronda

Al terminar ($j = n$), la cadena derecha está vacía y $n$ está en la raíz. Siguiendo el
invariante hacia atrás, cada $j + 1$ tiene a $j$ como hijo izquierdo, así que el árbol
es el camino $n, n-1, \dots, 1$ de hijos izquierdos: **exactamente el árbol inicial**.
La segunda ronda cuesta lo mismo que la primera, y la tercera también. Por eso la
sección 6 mide $n/2$ por acceso sin importar cuántas rondas haga.

Lo comprobé con el código de la conferencia:

```python
# camino, buscar, subir_a_la_raiz: los de la conferencia 4
def forma(x):
    return None if x is None else (x.clave, forma(x.izq), forma(x.der))

print(f"{'n':>5} {'ronda 1':>9} {'ronda 2':>9} {'(n-1) + n(n-1)/2':>17}")
for n in [10, 100, 200, 400, 800]:
    raiz = camino(n)
    inicial = forma(raiz)
    rondas = []
    for _ in range(2):
        total = 0
        for clave in range(1, n + 1):
            x = buscar(raiz, clave)
            total += max(subir_a_la_raiz(x), 1)
            raiz = x
        rondas.append(total)
    assert forma(raiz) == inicial      # vuelve a ser el camino
    print(f"{n:>5} {rondas[0]:>9} {rondas[1]:>9} {(n - 1) + n * (n - 1) // 2:>17}")
```

```
    n   ronda 1   ronda 2  (n-1) + n(n-1)/2
   10        54        54                54
  100      5049      5049              5049
  200     20099     20099             20099
  400     80199     80199             80199
  800    320399    320399            320399
```

## Comparación con splay

Splay sobre la misma secuencia cuesta una constante por acceso (sección 6). La
diferencia se ve en la cadena: subir a la raíz la cuelga entera del otro lado, y el
splay, rotando primero el padre en cada zig-zig, la va doblando y deja cada nodo del
camino de acceso a más o menos la mitad de su profundidad.
