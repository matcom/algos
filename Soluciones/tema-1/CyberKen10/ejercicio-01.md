# Ejercicio 1: la cola, paso a paso

## Enunciado

> **La cola, paso a paso** (capítulos 3 y 4). Traza la cola con dos pilas del
> capítulo 4, §2, sobre esta secuencia: encolar 1, 2, 3; desencolar; encolar 4, 5;
> desencolar tres veces; encolar 6; desencolar. Después de cada operación escribe el
> contenido de las dos pilas, el costo real y el potencial. Enuncia el invariante que
> relaciona el contenido de las dos pilas con el orden de la cola, y demuéstralo con
> los tres pasos del capítulo 3, §1.

## Algoritmo

La cola usa dos pilas, `entrada` y `salida`. `encolar` apila en `entrada`. `desencolar` desapila de `salida` y, si está vacía, antes vuelca en ella toda la `entrada`. El costo real cuenta cada `push` y cada `pop`, y el potencial es el del capítulo 4, §2, $\Phi = 2\cdot|\text{entrada}|$. El tope de cada pila es el final de la lista.

Código: [ejercicio_01.py](codigo/ejercicio_01.py).

## Comprobación

Salida de `python codigo/ejercicio_01.py`:

```text
operación       entrada      salida        costo   Φ  c + ΔΦ
(inicio)        []           []                    0
encolar 1       [1]          []                1   2       3
encolar 2       [1, 2]       []                1   4       3
encolar 3       [1, 2, 3]    []                1   6       3
desencolar → 1  []           [3, 2]            7   0       1
encolar 4       [4]          [3, 2]            1   2       3
encolar 5       [4, 5]       [3, 2]            1   4       3
desencolar → 2  [4, 5]       [3]               1   4       1
desencolar → 3  [4, 5]       []                1   4       1
desencolar → 4  []           [5]               5   0       1
encolar 6       [6]          [5]               1   2       3
desencolar → 5  [6]          []                1   2       1
costo real total: 21
100000 operaciones al azar: mismos resultados que collections.deque
invariante: se cumple en 100000 estados
```

## Demostraciones y análisis

### Orden de la cola

Sea $E$ la lista de entrada y $S$ la de salida, ambas escritas de la base al tope. Si $Q$ es la secuencia pendiente, del más viejo al más nuevo, el invariante es

```math
Q=\mathrm{rev}(S)\mathbin{\Vert}E.
```

El símbolo $\Vert$ indica concatenación. En particular, cuando ambas pilas tienen elementos, todos los de $S$ llegaron antes que los de $E$.

**Inicialización.** Las dos listas son vacías y su concatenación también. Representan exactamente la cola vacía.

**Mantenimiento.** Al encolar $x$, se añade $x$ al final de $E$ y, por tanto, de $Q$. Al desencolar con $S$ no vacía, su tope es el primer elemento de $\mathrm{rev}(S)$. Quitarlo borra solo el frente de $Q$.

Si $S$ está vacía y $E=[e_1,\ldots,e_k]$ con $k>0$, se transfieren primero $e_k$, luego $e_{k-1}$ y así hasta $e_1$. Cada paso reduce $|E|$ en uno. Al terminar, $S=[e_k,\ldots,e_1]$ y $E$ está vacía. La cola representada sigue siendo $[e_1,\ldots,e_k]$. Ya se puede aplicar el caso anterior.

**Conclusión.** Por inducción, cada extracción válida devuelve el elemento más antiguo. En la traza salen $1,2,3,4,5$ y queda únicamente $6$. Por ejemplo, tras encolar $5$ se lee $[2,3]\Vert[4,5]$.

### Costo real, amortizado y mínimo

Se cuenta una unidad por cada operación de pila. Con $\Phi=2|E|$, el costo amortizado es $\widehat c=c+\Phi_{\text{después}}-\Phi_{\text{antes}}$.

- **Encolar.** Cuesta $1$ y aumenta el potencial en $2$. Luego $\widehat c=3$.
- **Extraer sin traslado.** Cuesta $1$ y no cambia el potencial. Luego $\widehat c=1$.
- **Extraer con traslado.** Mover $k$ elementos cuesta $2k$ y sacar el frente cuesta $1$. El potencial baja en $2k$, de modo que $\widehat c=1$.

Las seis inserciones y cinco extracciones suman $6\cdot3+5\cdot1=23$ unidades amortizadas. Quedan dos unidades en la entrada, por lo que el costo real es $23-2=21$. Los dos traslados explican los costos $7$ y $5$.

En $m$ operaciones desde vacío, $\sum c=\sum\widehat c-\Phi_m\le3m$. Cada operación requiere al menos una acción, así que el total es $\Theta(m)$. El costo amortizado es óptimo, $\Theta(1)$, aunque una extracción individual puede costar $\Theta(k)$. Con $q$ elementos se usan $\Theta(q)$ celdas.
