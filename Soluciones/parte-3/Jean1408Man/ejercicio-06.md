# Ejercicio 6: Christofides con las distancias del camino más corto

## Enunciado

Un compañero propone una aproximación para el TSP con distancias simétricas arbitrarias: reemplazar cada $d(u, v)$ por $d^*(u, v)$, el costo del camino más corto de $u$ a $v$, correr Christofides con $d^*$, y devolver el recorrido que sale. Dice que, como $d^*$ es métrica, la razón es $3/2$. (a) Demuestra que $d^*$ es métrica. (b) Su afirmación contradiría el teorema 1 del capítulo 22 si P ≠ NP. Encuentra el paso de su argumento que falla. Después construye una entrada de cuatro ciudades y una ejecución de Christofides con $d^*$ (un árbol mínimo, un emparejamiento mínimo y un circuito euleriano entre los que el algoritmo permite elegir cuando hay empates) cuyo recorrido, medido con $d$, cueste más que $3/2$ del óptimo. (c) Si se permite pasar más de una vez por una ciudad, y se quiere el paseo cerrado más barato que visite todas, demuestra que la propuesta sí da razón $3/2$. ¿Qué tiene que ver esto con los atajos del capítulo 22, §4? (19, 22)

## Respuesta corta

- **(a)** $d^*$ es simétrica, vale 0 solo en la diagonal, y cumple la desigualdad triangular porque pegar un camino mínimo de $u$ a $v$ con uno de $v$ a $w$ da un camino de $u$ a $w$.
- **(b)** El paso que falla es el último: la razón $3/2$ se demuestra para el costo medido con $d^*$, pero el recorrido se paga con $d$, y $d \ge d^*$. Cada tramo $u \to v$ del recorrido cuesta $d(u,v)$, y puede ser mucho mayor que $d^*(u,v)$. En cuatro ciudades con $d(2,3) = 4$ y las otras cinco distancias iguales a 1, hay una ejecución cuyo recorrido cuesta **7** con $d$, frente a un óptimo de **4**: $7 > 6 = \tfrac32 \cdot 4$.
- **(c)** Si cada tramo se reemplaza por el camino mínimo que representa, la salida es un paseo cerrado que visita todas las ciudades y cuesta en $d$ exactamente lo que el recorrido cuesta en $d^*$. Y el mejor paseo cerrado cuesta exactamente $\mathrm{OPT}^*$, el óptimo con $d^*$. Entonces la razón es $3/2$.
- **Relación con los atajos:** un atajo reemplaza un paseo por un salto directo, y solo es legal si el salto no es más caro que el paseo. $d^*$ hace eso verdad por construcción, pero solo para paseos. Un recorrido no puede deshacer sus saltos, porque deshacerlos repetiría ciudades.

## (a) $d^*$ es una métrica

Sea $d$ simétrica con $d(u, v) > 0$ para $u \ne v$, y sea $d^*(u, v)$ el menor costo de una sucesión $u = x_0, x_1, \dots, x_k = v$ con costo $\sum_i d(x_{i-1}, x_i)$.

> **Proposición 1.** $d^*$ es una métrica, y $d^* \le d$.

*Demostración.*
- **$d^* \le d$:** la sucesión $u, v$ es un camino de costo $d(u, v)$.
- **Simétrica:** el camino $x_k, \dots, x_0$ tiene el mismo costo que $x_0, \dots, x_k$, porque $d$ es simétrica.
- **Cero solo en la diagonal:** $d^*(u, u) = 0$ (el camino vacío). Si $u \ne v$, todo camino de $u$ a $v$ tiene un tramo, y cada tramo cuesta al menos $\min d > 0$, así que $d^*(u, v) > 0$.
- **Desigualdad triangular:** sean $P$ un camino mínimo de $u$ a $v$ y $Q$ uno de $v$ a $w$. Pegados, forman un camino de $u$ a $w$ de costo $d^*(u, v) + d^*(v, w)$, y $d^*(u, w)$ es el costo mínimo, así que es a lo sumo eso. $\square$

(Si $d$ pudiera valer 0 entre ciudades distintas, $d^*$ sería una pseudo-métrica, y a Christofides le alcanza con eso.) El script lo comprueba en 500 matrices al azar con $n \le 8$.

## (b) El paso que falla

**El argumento del compañero.**
1. $d^*$ es métrica (por (a)).
2. Christofides con $d^*$ devuelve un recorrido $H$ con $d^*(H) \le \tfrac32\,\mathrm{OPT}^*$, donde $d^*(H)$ es su costo con $d^*$ y $\mathrm{OPT}^*$ el mejor recorrido con $d^*$.
3. Como $d^* \le d$, $\mathrm{OPT}^* \le \mathrm{OPT}$, con $\mathrm{OPT}$ el mejor recorrido con $d$.
4. Entonces $d(H) \le \tfrac32\,\mathrm{OPT}$.

Los pasos 1 a 3 son correctos. **El paso 4 no se sigue**: lo que acotan los pasos anteriores es $d^*(H)$, no $d(H)$. Y como $d^* \le d$, lo que se tiene es
$$d^*(H) \le d(H),$$
que va en el sentido contrario al que hace falta. El recorrido $H$ es una lista de ciudades, y cada salto $u \to v$ que da cuesta $d(u, v)$ en el mundo real, no $d^*(u, v)$.

**Por qué el teorema 1 lo impide.** Si el argumento valiera, se tendría una $3/2$-aproximación polinomial del TSP con distancias simétricas arbitrarias, y el teorema 1 dice que no existe, salvo que P = NP. En la reducción de ese teorema las no-aristas cuestan $c = (\alpha - 1)n + 2$, y $d^*$ las "arregla" pasando por otra ciudad: pero el recorrido no puede pasar por esa otra ciudad sin repetirla.

### La instancia y la ejecución

Cuatro ciudades $0, 1, 2, 3$ con $d(2, 3) = 4$ y las otras cinco distancias iguales a 1. Es simétrica, y no es métrica: $d(2,3) = 4 > d(2,0) + d(0,3) = 2$. Las distancias del camino más corto son $d^*(2,3) = 2$ (pasando por 0 o por 1) y las otras cinco no cambian.

- **Óptimo.** Un recorrido de cuatro ciudades usa cuatro de las seis aristas. Evitando la de costo 4 se puede: $0 \to 2 \to 1 \to 3 \to 0$ cuesta $1 + 1 + 1 + 1 = 4$, y es el óptimo con $d$ (con $d^*$ también vale 4).
- **Christofides con $d^*$.** El árbol mínimo con $d^*$ tiene costo 3 y puede ser la **estrella de 0**: aristas $(0,1), (0,2), (0,3)$. Como las seis distancias de $d^*$ valen 1 salvo $d^*(2,3) = 2$, **hay empate** entre varios árboles. Con la estrella, los cuatro vértices tienen grado impar ($0$ tiene grado 3 y las hojas grado 1), y el emparejamiento perfecto de costo mínimo cuesta 2: lo alcanzan $\{(0,2), (1,3)\}$ y $\{(0,3), (1,2)\}$, mientras que $\{(0,1), (2,3)\}$ cuesta 3. **Otro empate.** Elegimos $M = \{(0,2), (1,3)\}$.
- **El circuito euleriano** de $T + M$ (la estrella más $(0,2)$ y $(1,3)$) puede ser $0 \to 1 \to 3 \to 0 \to 2 \to 0$. Sus atajos dan el recorrido $0, 1, 3, 2$.
- **El costo.** Con $d^*$: $1 + 1 + 2 + 1 = 5 \le \tfrac32 \cdot 4 = 6$, como dice el teorema de Christofides. Con $d$: $d(0,1) + d(1,3) + d(3,2) + d(2,0) = 1 + 1 + 4 + 1 = \mathbf{7} > 6$.

![Tres paneles con cuatro ciudades. A la izquierda la instancia: cinco distancias valen 1 y d de 2 a 3 vale 4, mientras que la distancia mínima de 2 a 3 es 2. En el medio, el árbol que es la estrella de 0 en azul y el emparejamiento de 0 con 2 y de 1 con 3 en naranja. A la derecha, el recorrido 0, 1, 3, 2 con costos 1, 1, 4 y 1, que suman 7.](codigo/figuras/ej06_ejecucion.svg)

**Es lo mínimo con enteros chicos.** El script busca en los $5^6 = 15\,625$ asignaciones de pesos en $\{1, \dots, 5\}$ para las seis aristas, recorre **todas** las ejecuciones posibles de Christofides con $d^*$ (todos los árboles mínimos, todos los emparejamientos mínimos, todos los circuitos eulerianos) y toma la peor. Hay 48 instancias donde esa peor supera $3/2$ del óptimo. Las de menor peso máximo son seis, todas son la instancia de arriba con la arista cara en alguna de las seis posiciones. Con $d(2,3) = 4$ hay 24 ejecuciones distintas, que cuestan 4 o 7 con $d$ (5 o 4 con $d^*$).

**La razón crece sin cota.** Con $d(2,3) = M$ en lugar de 4, la misma ejecución cuesta $3 + M$ con $d$ y el óptimo sigue siendo 4. El script lo comprueba: con $M = 5$ la peor ejecución cuesta 8 (razón 2), con $M = 20$ cuesta 23 (razón 5,75) y con $M = 100$ cuesta 103 (razón 25,75); la razón es $(3 + M)/4$. Es coherente con el teorema 1: no hay ninguna constante.

## (c) Con visitas repetidas la propuesta sí da $3/2$

El problema es ahora: dadas las ciudades y $d$, hallar un **paseo cerrado** (una sucesión de ciudades que empieza y termina en la misma, y pasa por todas, pudiendo repetir) de costo mínimo. Escribimos $\mathrm{OPT}_{\text{paseo}}$ para ese mínimo, con las distancias $d$.

**Expansión.** A cada tramo $u \to v$ del recorrido que devuelve Christofides se lo reemplaza por un camino mínimo de $u$ a $v$ en $d$. El resultado es un paseo cerrado que visita todas las ciudades (porque las del recorrido ya estaban), y su costo con $d$ es exactamente el del recorrido con $d^*$.

> **Lema 2.** $\mathrm{OPT}^* = \mathrm{OPT}_{\text{paseo}}$.

*Demostración.* *Primero, $\mathrm{OPT}_{\text{paseo}} \le \mathrm{OPT}^*$.* Se expande un recorrido óptimo para $d^*$: se obtiene un paseo cerrado que visita todas, de costo en $d$ igual a $\mathrm{OPT}^*$. Entonces $\mathrm{OPT}_{\text{paseo}} \le \mathrm{OPT}^*$.

*Después, $\mathrm{OPT}^* \le \mathrm{OPT}_{\text{paseo}}$.* Sea $W$ un paseo cerrado óptimo. Recorriéndolo, se anota cada ciudad la primera vez que aparece: queda un recorrido $H$ (una permutación). Entre dos ciudades consecutivas de $H$, $W$ pasa por un tramo que es un camino en $d$, y $d^*$ entre esas ciudades es a lo sumo el costo de ese tramo. Los tramos son disjuntos y juntos forman $W$. Sumando, $d^*(H) \le d(W) = \mathrm{OPT}_{\text{paseo}}$, y entonces $\mathrm{OPT}^* \le d^*(H)$. $\square$

> **Teorema 1.** Christofides con $d^*$, expandido, devuelve un paseo cerrado que visita todas las ciudades y cuesta a lo sumo $\tfrac32\,\mathrm{OPT}_{\text{paseo}}$.

*Demostración.* $d^*$ es métrica (proposición 1), así que el teorema de Christofides (capítulo 22, §8) da un recorrido $H$ con $d^*(H) \le \tfrac32\,\mathrm{OPT}^*$. Su expansión es un paseo cerrado de costo (con $d$) igual a $d^*(H)$, y por el lema 2, $\mathrm{OPT}^* = \mathrm{OPT}_{\text{paseo}}$. $\square$

La diferencia con (b) es que ahora **lo que se paga y lo que se acota son lo mismo**: el costo del paseo expandido con $d$ es $d^*(H)$, no un número mayor.

**Verificación.** El script calcula $\mathrm{OPT}_{\text{paseo}}$ con una búsqueda sobre estados (ciudades visitadas, ciudad actual) que usa solo las distancias $d$, sin tocar $d^*$, y comprueba en 300 matrices con $3 \le n \le 6$ que coincide con el mejor recorrido para $d^*$ (el lema 2). Para $n \le 5$ prueba además **todas** las ejecuciones de Christofides: la peor razón medida es 1,143, por debajo de 1,5.

### Qué tiene que ver con los atajos

En el capítulo 22, §4, el circuito euleriano de $T + M$ visita ciudades repetidas, y un **atajo** salta de $u$ directo a $w$ cuando el circuito iría $u \to v \to w$ con $v$ ya visitada. El único paso que usa la desigualdad triangular es ese: el atajo no puede costar más que el paseo que reemplaza.

- Con $d^*$ la desigualdad triangular se cumple **por definición**, porque $d^*(u, w)$ es el costo del mejor paseo de $u$ a $w$. Un atajo con $d^*$ nunca alarga.
- Pero un atajo con $d^*$ es "gratis" **solo si después se puede devolver el paseo**: el salto $u \to w$ con costo $d^*(u,w)$ representa un camino que pasa por ciudades intermedias. Si el objetivo es un paseo cerrado, está bien pasar por ellas otra vez, y la expansión lo hace. Si el objetivo es un recorrido, **no se puede**: visitar dos veces una ciudad no es un recorrido.

En (b), el tramo $3 \to 2$ que da el atajo cuesta $d^*(3,2) = 2$ pero el tramo real es la arista $(3,2)$ de costo $d = 4$. Sin repetir ciudades no se puede recorrer el camino mínimo $3 \to 0 \to 2$. De hecho, en el circuito euleriano $0 \to 1 \to 3 \to 0 \to 2 \to 0$ el paseo ya pasaba por $3 \to 0 \to 2$: es el atajo el que lo cambió por la arista cara.

## Casos de prueba

[`codigo/ej06_christofides.py`](codigo/ej06_christofides.py) comprueba con `assert`:

1. **(a)** 500 matrices al azar, $n \le 8$: $d^*$ es simétrica, $d^* \le d$, positiva fuera de la diagonal, con la desigualdad triangular.
2. **(b)** la búsqueda exhaustiva sobre los pesos $1..5$ de las 6 aristas de 4 ciudades, con todas las ejecuciones; la instancia $d(2,3) = 4$ tiene una ejecución de costo 7 contra óptimo 4, y **todas** las ejecuciones cumplen $d^*(H) \le \tfrac32\,\mathrm{OPT}^*$.
3. **(c)** 300 matrices con $3 \le n \le 6$: $\mathrm{OPT}^* = \mathrm{OPT}_{\text{paseo}}$ (calculado de forma independiente), y para $n \le 5$ toda ejecución cumple $d^*(H) \le \tfrac32\,\mathrm{OPT}_{\text{paseo}}$.

Salida del script:

```
(a) d* es simétrica, <= d, positiva fuera de la diagonal y cumple la desigualdad triangular en 500 matrices (n <= 8)

(b) pesos en 1..5 sobre las 6 aristas de 4 ciudades: 48 instancias admiten una ejecución con costo > 3/2 del óptimo
    las menores: (4, 9, (1, 1, 1, 1, 1, 4), 4, 7) ...

    la instancia: d(2,3) = 4 y las otras cinco distancias valen 1
    d  = [[0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 4], [1, 1, 4, 0]]
    d* = [[0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 2], [1, 1, 2, 0]]   (d*(2,3) = 2, por la ciudad 0 o la 1)
    óptimo con d: 4 (recorridos [(0, 2, 1, 3), (0, 3, 1, 2)]); con d*: 4
    24 ejecuciones posibles; pares (costo en d, costo en d*): [(4, 4), (7, 5)]
    ejecución mala: árbol ((0, 1), (0, 2), (0, 3)), emparejamiento ((0, 2), (1, 3)), circuito (0, 1, 3, 0, 2, 0), recorrido (0, 1, 3, 2)
    costo en d* = 5 <= 3/2 * 4 = 6.0;  costo en d = 7 > 3/2 * 4 = 6.0

    con d(2,3) = M, la peor ejecución (el óptimo sigue siendo 4):
      M =   4: costo   7, razón 1.75
      M =   5: costo   8, razón 2.00
      M =   8: costo  11, razón 2.75
      M =  20: costo  23, razón 5.75
      M = 100: costo 103, razón 25.75

(c) 300 matrices (n entre 3 y 6): el mejor paseo cerrado (Dijkstra sobre estados, con d) es igual al mejor recorrido con d*; peor razón de toda ejecución: 1.143 <= 1,5
```

Para reproducir los resultados y la figura:

```bash
python3 codigo/ej06_christofides.py
python3 codigo/ej06_figuras.py
```

## Conclusión

$d^*$ es métrica, y Christofides con $d^*$ cumple $3/2$ para el costo medido con $d^*$. Pero un recorrido se paga con $d$, y $d \ge d^*$: el paso que el compañero se salta es pasar de acotar $d^*(H)$ a acotar $d(H)$. En cuatro ciudades con una distancia de 4 y el resto de 1, una ejecución permitida por los empates cuesta 7 contra un óptimo de 4. Si el objetivo es el mejor paseo cerrado, la expansión de los saltos deja de ser un problema, el costo en $d$ es el costo en $d^*$, y la razón $3/2$ sí vale: la métrica $d^*$ hace verdadera la desigualdad triangular que los atajos necesitan, pero solo si volver a pasar por una ciudad está permitido.
