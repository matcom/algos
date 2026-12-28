# Ejercicio 1 - El lema de la recta, con empates


> Demuestra formalmente el lema de la sección 3, cubriendo el caso de empates: si hay
> varios pares mínimos, ¿la demostración sigue funcionando?

## Qué hay que demostrar exactamente

El lema de la sección 3 dice "el par más cercano es consecutivo". Con empates esa frase
es ambigua, porque puede haber varios pares más cercanos, y con valores repetidos es
incluso falsa: en $5, 5, 5$ el par $(x_1, x_3)$ está a distancia 0, es mínimo y no es
consecutivo. Lo que el algoritmo necesita, y lo que voy a demostrar, es esto:

**Lema.** Sean $x_1 \le x_2 \le \dots \le x_n$, con $n \ge 2$ y repeticiones
permitidas, y sea $\delta = \min_{i<j} (x_j - x_i)$. Entonces existe un $i$ con
$x_{i+1} - x_i = \delta$.

Con esto, el algoritmo (ordenar y tomar el mínimo de los $n - 1$ huecos consecutivos)
devuelve exactamente $\delta$, y un par que lo alcanza, que es lo que pide el enunciado
del problema ("si varios pares alcanzan el mínimo, devolvemos cualquiera").

## Demostración

Como los pares consecutivos son pares, $\min_i (x_{i+1} - x_i) \ge \delta$. Falta ver
que algún par consecutivo alcanza $\delta$.

Entre todos los pares $(i, j)$ con $i < j$ y $x_j - x_i = \delta$ (hay al menos uno,
porque el mínimo de un conjunto finito se alcanza), elijo uno con $j - i$ **lo más
chico posible**. Supongamos que $j - i \ge 2$. Entonces $i < i + 1 < j$, y como la
sucesión está ordenada, $x_i \le x_{i+1} \le x_j$, de donde

$$x_j - x_{i+1} \le x_j - x_i = \delta.$$

Como $\delta$ es el mínimo, también $x_j - x_{i+1} \ge \delta$, así que
$x_j - x_{i+1} = \delta$. Pero entonces $(i + 1, j)$ es un par mínimo con
$j - (i+1) < j - i$, y eso contradice cómo elegí $(i, j)$. Luego $j = i + 1$. $\square$

## ¿Funciona la demostración de la conferencia con empates?

Sí, y vale la pena ver por qué, porque es fácil escribir una versión que no funciona.

La demostración de la conferencia compara con $\le$: dice que $(x_{i+1}, x_j)$ es
"al menos tan cercano" y repite. Esa desigualdad no estricta es justo lo que hace
falta con empates. Un par al menos tan cercano como uno mínimo también es mínimo, así
que en cada repetición seguimos teniendo un par mínimo. Lo que en la conferencia queda
implícito es por qué la repetición se acaba: en cada paso $j - i$ baja en 1, y un
entero positivo no puede bajar para siempre. Es el potencial de la conferencia 3, y en
mi versión aparece como "elijo el de $j - i$ mínimo".

La versión que **no** funciona es la que busca una contradicción estricta: "si el par
mínimo no fuera consecutivo, $(x_{i+1}, x_j)$ sería *más* cercano, contradicción". Eso
necesita $x_{i+1} > x_i$, y con valores repetidos puede pasar que $x_{i+1} = x_i$ y no
haya nada estrictamente mejor.

Con valores distintos (un conjunto, como en el enunciado del problema) sí vale la
versión fuerte: **todo** par mínimo es consecutivo, aunque haya varios. Si
$j \ge i + 2$, entonces $x_i < x_{i+1} < x_j$, y $x_j - x_{i+1} < x_j - x_i = \delta$,
lo que contradice que $\delta$ es el mínimo. Así que los empates entre pares distintos
no molestan. Lo único que rompe la frase "el par más cercano es consecutivo" son los
valores repetidos, y ni siquiera eso rompe el algoritmo.

Dos detalles más que el empate toca:

- **El orden entre iguales.** Si hay valores repetidos, ordenar no da un orden único.
  El lema solo usa $x_1 \le \dots \le x_n$, así que vale para cualquiera de esos
  órdenes.
- **Qué par se devuelve.** Si hay varios huecos consecutivos iguales a $\delta$, el
  algoritmo devuelve uno de ellos, el primero que encuentre. Es correcto porque la
  especificación pide uno cualquiera.

Lo comprobé contra la fuerza bruta con valores enteros chicos, que generan muchos
repetidos y muchos empates:

```python
import random
from itertools import combinations

random.seed(1)
for _ in range(20_000):
    n = random.randint(2, 9)
    xs = sorted(random.randint(0, 6) for _ in range(n))
    todos = min(abs(a - b) for a, b in combinations(xs, 2))
    consecutivos = min(xs[i + 1] - xs[i] for i in range(n - 1))
    assert todos == consecutivos
print("sin fallos")
```

```
sin fallos
```
