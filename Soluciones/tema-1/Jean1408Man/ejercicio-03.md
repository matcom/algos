# Ejercicio 3: una pila con mínimo en $O(1)$

## Enunciado

★ Una pila con una operación `minimo` que cuesta $O(1)$ en el peor caso. Diseña la
estructura, enuncia el invariante que la hace correcta y da el costo de cada operación.
(C3)

## Respuesta corta

Cada nodo de la pila guarda, además de su valor, **el mínimo de él y de todo lo que tiene
debajo**. Al apilar, ese mínimo se calcula con una comparación contra el mínimo del tope
anterior. `minimo` lo lee del tope.

| Operación | Costo en el peor caso | Comparaciones |
|:---|:---|:---|
| `apilar(x)` | $O(1)$ | 1 |
| `desapilar()` | $O(1)$ | 0 |
| `minimo()` | $O(1)$ | 0 |

**Invariante:** en todo momento, el campo `minimo` de cada nodo es el mínimo de los valores
desde el fondo de la pila hasta ese nodo, inclusive.

Hay una variante que ahorra memoria con una segunda pila de "récords". Es correcta con la
condición $x \le$ tope, pero falla si se escribe $x <$ tope, y las pruebas con valores
distintos no lo detectan nunca.

## Modelo

- **Valores** de un orden total, comparables con $<$ y $\le$.
- **Operaciones:** `apilar(x)`, `desapilar()`, que devuelve el tope y lo quita, y
  `minimo()`, que devuelve el menor valor de la pila sin quitarlo. `desapilar` y `minimo`
  sobre una pila vacía son errores.
- **Costo:** operaciones de la RAM, en el **peor caso por operación**, no amortizado.

Este último punto obliga a cuidar la implementación de la pila misma. Si la pila se guarda
en un arreglo dinámico que duplica su capacidad al llenarse, apilar cuesta $O(1)$ solo
**amortizado**, porque de vez en cuando copia todo. Para $O(1)$ en el peor caso usamos
**nodos enlazados**: cada nodo apunta al de abajo y apilar es crear un nodo. Un arreglo de
capacidad fija también sirve, si se conoce de antemano el tamaño máximo.

## Idea intuitiva

El problema de una pila normal es que, si se quita el mínimo, hay que buscar el siguiente,
y eso cuesta recorrerla. Pero en una pila los elementos solo salen **por arriba**, así que
mientras un nodo esté en la pila, todo lo que tiene debajo sigue igual. El mínimo "de este
nodo hacia abajo" nunca cambia mientras el nodo exista. Se puede calcular una sola vez, al
apilarlo, y guardarlo en el nodo.

![Los dos diseños después de apilar 5, 3, 7, 3, 2, 8. A la izquierda, cada nodo guarda su valor y el mínimo hasta él; a la derecha, la pila P y la pila M de récords, que guarda solo los valores que eran menores o iguales que todo lo de abajo al apilarse.](codigo/figuras/ej03_pilas.svg)

## Diseño 1: cada nodo guarda el mínimo hasta él

```python
def apilar(self, x):
    m = x if self.tope is None or x < self.tope.minimo else self.tope.minimo
    self.tope = Nodo(x, m, self.tope)

def desapilar(self):
    x, self.tope = self.tope.valor, self.tope.abajo
    return x

def minimo(self):
    return self.tope.minimo
```

La implementación completa está en
[`codigo/ej03_pila_minimo.py`](codigo/ej03_pila_minimo.py).

### El invariante

Escribimos la pila, de abajo hacia arriba, como $v_1, v_2, \dots, v_k$, y llamamos $m_j$ al
campo `minimo` del nodo $j$.

> **Invariante $I$.** Para todo $j = 1, \dots, k$: $m_j = \min(v_1, \dots, v_j)$.

A diferencia del invariante de un ciclo, este es un **invariante de la estructura**: tiene
que valer antes y después de cada operación. Lo demostramos con los mismos tres pasos.

**Inicialización.** La pila vacía ($k = 0$) cumple $I$ trivialmente.

**Mantenimiento.** Supongamos que $I$ vale antes de una operación.

- **`apilar(x)`.** Los nodos $1, \dots, k$ no cambian, así que siguen cumpliendo $I$. El nodo
  nuevo, $k + 1$, tiene $v_{k+1} = x$ y $m_{k+1} = x$ si la pila estaba vacía, o
  $m_{k+1} = \min(x, m_k)$ si no. En el segundo caso, por $I$,
  $m_k = \min(v_1, \dots, v_k)$, de modo que
  $m_{k+1} = \min(x, \min(v_1, \dots, v_k)) = \min(v_1, \dots, v_{k+1})$.
- **`desapilar()`.** Quita el nodo $k$. Los nodos $1, \dots, k-1$ no cambian, ni sus valores
  ni sus campos `minimo`, ni lo que tienen debajo, así que siguen cumpliendo $I$.
- **`minimo()`.** No modifica la pila.

**Conclusión.** Si la pila no está vacía, `minimo()` devuelve
$m_k = \min(v_1, \dots, v_k)$, que es el mínimo de toda la pila. `desapilar()` devuelve
$v_k$, el último apilado, como debe hacer una pila. $\square$

La razón de fondo de que `desapilar` sea tan fácil es que el invariante de cada nodo **solo
habla de lo que está debajo de él**, y una pila nunca modifica lo que está debajo del tope.

### El costo

Ninguna operación tiene ciclos ni llamadas recursivas:

- `apilar` hace una comparación ($x < m_k$), crea un nodo y mueve un puntero;
- `desapilar` mueve un puntero;
- `minimo` lee un campo.

Las tres cuestan $O(1)$ **en el peor caso**, no solo amortizado. La memoria es de dos valores
por elemento: $2k$ en lugar de $k$.

## Diseño 2: una pila de récords

Para ahorrar memoria, en lugar de guardar el mínimo en cada nodo se usa una segunda pila
$M$ que guarda solo los valores que, al apilarse, eran **menores o iguales** que todo lo de
abajo:

```python
def apilar(self, x):
    self.P.apilar(x)
    if self.M.vacia() or x <= self.M.mirar():
        self.M.apilar(x)

def desapilar(self):
    x = self.P.desapilar()
    if x == self.M.mirar():
        self.M.desapilar()
    return x

def minimo(self):
    return self.M.mirar()
```

**Récords.** Si $P = v_1, \dots, v_k$, el elemento $v_j$ es un récord si
$v_j \le \min(v_1, \dots, v_{j-1})$. El primero siempre lo es.

> **Invariante $J$.** $M$ es la subsecuencia de récords de $P$, en el mismo orden.

Como los récords forman una sucesión no creciente y el último récord es el mínimo de $P$,
el tope de $M$ es el mínimo de $P$.

**Inicialización.** Las dos pilas vacías cumplen $J$.

**Mantenimiento.**

- **`apilar(x)`.** Los récords de $v_1, \dots, v_k$ no cambian. El nuevo $x$ es récord si y
  solo si $x \le \min(v_1, \dots, v_k)$, y por $J$ ese mínimo es el tope de $M$. El código
  apila $x$ en $M$ exactamente en ese caso.
- **`desapilar()`.** Quita $v_k$. Los récords de $v_1, \dots, v_{k-1}$ son los mismos que
  antes, sin $v_k$ si lo era. Falta ver que el código quita el tope de $M$ exactamente
  cuando $v_k$ era récord.
  - Si $v_k$ era récord, por $J$ es el último elemento de $M$, y $v_k = $ tope de $M$.
  - Si no lo era, $v_k > \min(v_1, \dots, v_{k-1})$, que es el tope de $M$. Entonces
    $v_k \ne$ tope de $M$, y el código no toca $M$.
- **`minimo()`.** No modifica nada.

**Conclusión.** `minimo()` devuelve el tope de $M$, que es el mínimo de $P$. $\square$

**Costo:** las tres operaciones son $O(1)$ en el peor caso, con a lo sumo una comparación
cada una. La memoria es $k + r$, donde $r$ es el número de récords. En el peor caso, con una
secuencia decreciente, todos son récords y $r = k$. El ahorro depende de la entrada: con
valores al azar, el número esperado de récords en una secuencia de largo $k$ es
$1 + 1/2 + \dots + 1/k \approx \ln k$.

## El error plantado: $<$ en vez de $\le$

¿Por qué $x \le$ tope y no $x <$ tope? Con $<$, un valor igual al mínimo actual **no** se
apila en $M$. Al desapilarlo, el código ve que es igual al tope de $M$ y lo quita de todos
modos, aunque esa copia de $M$ correspondía al otro elemento igual, que sigue en $P$. El
contraejemplo más chico tiene tres operaciones:

```
contraejemplo mínimo: apilar 3, apilar 3, desapilar, minimo -> error (pila de mínimos vacía)
```

Después de apilar 3 dos veces, $M = [3]$. Desapilar el segundo 3 vacía $M$, y la pila queda
con un 3 y sin mínimo. En la demostración, lo que falla es el caso "si $v_k$ no era récord,
$v_k \ne$ tope de $M$": con la definición estricta de récord, un valor igual al mínimo no es
récord, **pero sí es igual al tope de $M$**. El paso de mantenimiento de `desapilar` deja de
valer.

**Qué pruebas lo atrapan.** El error solo aparece cuando hay valores **repetidos**. El script
lo prueba con tres generadores de valores, en 2000 secuencias aleatorias de 30 operaciones
cada uno:

![Fracción de secuencias aleatorias que detectan la versión con < según el generador de valores. Con valores distintos, ninguna.](codigo/figuras/ej03_fallos.svg)

```
Error plantado (< en vez de <=): fracción de secuencias de 30 operaciones que lo atrapan
                     generador  correcta  con error
    valores distintos (0..10⁹)      0.0%       0.0%
        alfabeto de 10 valores      0.0%      31.9%
         alfabeto de 3 valores      0.0%      65.0%
```

Con valores tomados de un rango grande casi nunca hay repetidos, y la versión con error pasa
**todas** las pruebas. La demostración dice dónde mirar: el paso que falla habla de valores
iguales al mínimo, y por tanto hay que probar con alfabetos chicos. El diseño 1 no tiene
este problema, porque compara $x < m_k$ solo para **calcular** un mínimo, y con valores
iguales $\min(x, m_k)$ da lo mismo uno que otro.

## Casos de prueba

[`codigo/ej03_pila_minimo.py`](codigo/ej03_pila_minimo.py) comprueba con `assert`:

1. **Caso a mano:** apilar 5, 3, 7, 3, 2, 8 deja los pares
   $(5,5), (3,3), (7,3), (3,3), (2,2), (8,2)$, y al desapilar todo, los mínimos sucesivos
   son 2, 2, 3, 3, 3, 5.
2. **Contra un oráculo:** 1500 secuencias aleatorias por diseño (500 con cada generador, de
   hasta 60 operaciones) comparan cada respuesta de `desapilar` y `minimo` con una lista de
   Python y `min(lista)`.
3. **Invariantes vigilados:** después de cada operación se comprueba $I$ (diseño 1) o $J$
   (diseño 2) recorriendo la estructura entera.
4. **Error plantado:** la tabla de arriba, y el contraejemplo de tres operaciones.

La traza del caso a mano, con los dos diseños en paralelo:

```
Traza: apilar 5, 3, 7, 3, 2, 8 y desapilar hasta vaciar
  apilar 5:  pares [(5, 5)]   M = [5]   mínimo 5
  apilar 3:  pares [(5, 5), (3, 3)]   M = [5, 3]   mínimo 3
  apilar 7:  pares [(5, 5), (3, 3), (7, 3)]   M = [5, 3]   mínimo 3
  apilar 3:  pares [(5, 5), (3, 3), (7, 3), (3, 3)]   M = [5, 3, 3]   mínimo 3
  apilar 2:  pares [(5, 5), (3, 3), (7, 3), (3, 3), (2, 2)]   M = [5, 3, 3, 2]   mínimo 2
  apilar 8:  pares [(5, 5), (3, 3), (7, 3), (3, 3), (2, 2), (8, 2)]   M = [5, 3, 3, 2]   mínimo 2
  desapilar 8:  pares [(5, 5), (3, 3), (7, 3), (3, 3), (2, 2)]   M = [5, 3, 3, 2]   mínimo 2
  desapilar 2:  pares [(5, 5), (3, 3), (7, 3), (3, 3)]   M = [5, 3, 3]   mínimo 3
  desapilar 3:  pares [(5, 5), (3, 3), (7, 3)]   M = [5, 3]   mínimo 3
  desapilar 7:  pares [(5, 5), (3, 3)]   M = [5, 3]   mínimo 3
  desapilar 3:  pares [(5, 5)]   M = [5]   mínimo 5
  desapilar 5:  pares []   M = []   mínimo -
```

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej03_pila_minimo.py
python3 codigo/ej03_figuras.py
```

## Observación: por qué funciona con una pila y no con cualquier estructura

El truco depende de que una pila solo quita **el último** elemento. ¿Se podría tener
`insertar` y `extraer_minimo` las dos en $O(1)$, es decir, quitar el mínimo y no el tope?
En el modelo de comparaciones, no. Con esas dos operaciones se ordenan $n$ elementos
insertándolos todos y extrayendo el mínimo $n$ veces, con $O(n)$ operaciones, y eso
contradice la cota $\lceil \log_2 n! \rceil = \Omega(n \log n)$ para ordenar por
comparaciones. La pila con mínimo no contradice esa cota porque `minimo` **consulta** el
mínimo pero no lo quita, y lo que se quita es siempre el tope, cuyo reemplazo como mínimo
ya está calculado en el nodo de abajo.

## Conclusión

- **Estructura:** una pila enlazada en la que cada nodo guarda su valor y el mínimo desde el
  fondo hasta él.
- **Invariante:** $m_j = \min(v_1, \dots, v_j)$ para cada nodo $j$. Se conserva porque
  apilar calcula $m_{k+1} = \min(x, m_k)$ y desapilar no toca lo que queda debajo.
- **Costo:** `apilar`, `desapilar` y `minimo` cuestan $O(1)$ en el peor caso, con 1, 0 y 0
  comparaciones. La memoria es $2k$, o $k + r$ con la pila de récords.
- La variante compacta necesita $\le$ y no $<$. Una prueba con valores distintos no ve la
  diferencia, y la demostración dice por qué hay que probar con repetidos.
