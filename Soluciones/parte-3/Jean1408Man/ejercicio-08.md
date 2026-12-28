# Ejercicio 8: branch and bound para vertex cover con dos cotas

## Enunciado

Escribe un branch and bound para vertex cover mínimo, que ramifica en una arista como `cover_k` y poda un nodo cuando lo elegido más una cota inferior del grafo que queda no mejora lo mejor visto. Usa dos cotas: el tamaño de un emparejamiento maximal del grafo que queda (21, lema 1), y el óptimo de la relajación lineal con `relajacion` del capítulo 22, §11. (a) Demuestra que las dos son cotas inferiores válidas, y que para todo emparejamiento $M$ de un grafo la relajación vale al menos $|M|$. (b) Demuestra que el algoritmo es exacto, adaptando el teorema 3 del capítulo 20 a minimizar. (c) Mide nodos y tiempo con cada cota en grafos al azar de 10 a 30 vértices, y di cuándo compensa la cota más fuerte su costo. (20, 21, 22)

## Respuesta corta

- **(a)** Si $C$ cubre el grafo, $|C| \ge |M|$ (lema 1 del capítulo 21) y $|C| \ge \mathrm{LP}$ (el vector característico de $C$ es factible). Para un emparejamiento $M$ y cualquier $x$ factible, $\sum_v x_v \ge \sum_{\{u,v\} \in M} (x_u + x_v) \ge |M|$, así que $\mathrm{LP} \ge |M|$. Como el óptimo es entero, también vale $\lceil \mathrm{LP} \rceil \le \mathrm{OPT}$, y entonces $|M| \le \lceil \mathrm{LP} \rceil \le \mathrm{OPT}$: la cota LP nunca es peor.
- **(b)** El tamaño que guarda el algoritmo siempre es el de un cubrimiento real, y una poda nunca descarta el camino hacia un óptimo.
- **(c)** La cota LP **reduce los nodos** (hasta 12 veces menos que el emparejamiento en $n = 30$), pero **no compensa en tiempo** en ningún tamaño de 10 a 30: calcularla cuesta unas $2 \cdot 10^4$ veces lo que cuesta el emparejamiento, y los nodos ahorrados son menos de $10^2$ veces.

## El algoritmo

Se ramifica como `cover_k` (capítulo 20): se toma la primera arista $\{u, v\}$ del grafo que queda, y todo cubrimiento contiene a $u$ o a $v$, así que hay dos hijos, uno donde entra $u$ y otro donde entra $v$ (con sus aristas quitadas). Un nodo es un par (aristas que quedan $R$, vértices elegidos $S$).

```python
def vertex_cover_bb(n, aristas, cota):
    mejor_set = cubrimiento_voraz(aristas)         # una solución factible de partida
    mejor = len(mejor_set)

    def rama(R, S):
        nonlocal mejor, mejor_set
        if not R:                                  # hoja: S cubre todo
            if len(S) < mejor:
                mejor, mejor_set = len(S), set(S)
            return
        if len(S) + cota(R) >= mejor:              # poda: no puede mejorar lo mejor visto
            return
        u, v = R[0]
        for x in (u, v):
            rama([(a, b) for a, b in R if x not in (a, b)], S + [x])
    rama(list(aristas), [])
    return mejor, mejor_set
```

(El código completo, con contadores, está en [`codigo/ej08_bb_cover.py`](codigo/ej08_bb_cover.py).) La solución inicial es el cubrimiento del emparejamiento (capítulo 21, §3), válido y barato. Hay tres cotas, intercambiables:

- **trivial:** 1 si queda alguna arista. Es la línea base.
- **emparejamiento:** el tamaño de un emparejamiento maximal de $R$, que se arma recorriendo la lista.
- **lp:** $\lceil \mathrm{LP}(R) \rceil$, con `simplex` y `relajacion` del capítulo 22, §11, sobre los vértices que tocan alguna arista de $R$.

## (a) Las dos cotas son inferiores válidas

Sea $R$ el grafo que queda en un nodo, y $\tau(R)$ el tamaño de su cubrimiento mínimo.

> **Lema 1.** $|M| \le \tau(R)$ para todo emparejamiento $M$ de $R$.

Es el lema 1 del capítulo 21: la función que a cada arista de $M$ le asigna un extremo que está en un cubrimiento $C$ es inyectiva, porque las aristas de $M$ no comparten extremos.

> **Lema 2.** $\mathrm{LP}(R) \le \tau(R)$, y por tanto $\lceil \mathrm{LP}(R) \rceil \le \tau(R)$.

*Demostración.* La relajación minimiza $\sum_v x_v$ con $x_u + x_v \ge 1$ para cada arista y $0 \le x_v \le 1$. El vector característico de un cubrimiento óptimo es factible, y vale $\tau(R)$. Como el mínimo no supera el valor de un factible, $\mathrm{LP}(R) \le \tau(R)$ (es el lema 6 del capítulo 22). Como $\tau(R)$ es entero, el techo de algo menor o igual también lo es. $\square$

> **Proposición 3.** Para todo emparejamiento $M$ de $R$, $\mathrm{LP}(R) \ge |M|$. En particular, $|M| \le \lceil \mathrm{LP}(R) \rceil$.

*Demostración.* Sea $x$ factible para la relajación. Las aristas de $M$ no comparten extremos, así que los conjuntos $\{u, v\}$ con $\{u, v\} \in M$ son disjuntos, y como todo $x_w \ge 0$,
$$\sum_{w} x_w \;\ge\; \sum_{\{u,v\} \in M} (x_u + x_v) \;\ge\; \sum_{\{u,v\} \in M} 1 \;=\; |M|.$$
Vale para cada $x$ factible, en particular el óptimo. Como $|M|$ es entero, $|M| \le \lceil \mathrm{LP}(R) \rceil$. $\square$

La demostración usa lo mismo que el lema 1: que $M$ sea un emparejamiento. Si dos aristas compartieran un extremo, el término $x_w$ se contaría dos veces, y la desigualdad falla (en un triángulo con las tres aristas, la suma $\sum (x_u + x_v)$ da 3 con $x = (1/2,1/2,1/2)$, y la relajación vale $3/2$).

**La cota LP es estrictamente mejor a veces.** En el ciclo de 5 vértices, un emparejamiento maximal tiene 2 aristas, el óptimo de la relajación es $5/2$ (todos en $1/2$), y el techo da 3, que es el óptimo del cubrimiento. El script lo comprueba en **todos** los nodos del árbol completo de 150 grafos al azar de 3 a 8 vértices: $|M| \le \mathrm{LP} \le \tau$, $\lceil \mathrm{LP} \rceil \le \tau$, y $\mathrm{LP} \ge |M|$ para **todos** los emparejamientos del grafo (no solo el maximal que usa el algoritmo). En 284 de 1893 nodos, $\lceil \mathrm{LP} \rceil > |M|$.

## (b) El algoritmo es exacto

> **Teorema 4.** `vertex_cover_bb` devuelve el tamaño de un cubrimiento mínimo y un cubrimiento de ese tamaño, con cualquiera de las tres cotas.

*Demostración.* Es la del teorema 3 del capítulo 20, con las desigualdades al revés.

*El resultado no es menor que el óptimo.* `mejor` empieza siendo el tamaño de un cubrimiento (el del emparejamiento), y solo cambia en una hoja, donde $R$ está vacío y $S$ cubre todas las aristas. Así que `mejor` es siempre el tamaño de un cubrimiento, y $\ge \mathrm{OPT}$.

*El resultado no es mayor que el óptimo.* Sea $C^*$ un cubrimiento mínimo. Seguimos un camino en el árbol que mantiene $S \subseteq C^*$: en la raíz $S = \emptyset$. En un nodo con aristas, la primera $\{u, v\}$ está cubierta por $C^*$, así que $u \in C^*$ o $v \in C^*$, y bajamos por ese hijo. Entonces $S$ sigue contenido en $C^*$. Hay dos casos:

- **El camino llega a una hoja.** Allí $S$ es un cubrimiento y $|S| \le |C^*|$, así que `mejor` $\le |C^*|$ después de visitarla.
- **Algún nodo del camino se poda.** En él, $|S| + \text{cota}(R) \ge$ `mejor`. Las aristas de $R$ no tienen extremos en $S$, así que las cubre $C^* \setminus S$, y por la validez de la cota (lemas 1 y 2), $\text{cota}(R) \le \tau(R) \le |C^* \setminus S|$. Entonces
$$\text{mejor} \;\le\; |S| + \text{cota}(R) \;\le\; |S| + |C^* \setminus S| \;=\; |C^*|.$$

`mejor` nunca sube, así que al terminar vale a lo sumo $|C^*|$. En los dos casos, `mejor` $\le \mathrm{OPT}$. Juntando las dos desigualdades, es igual. $\square$

El paso que no se debe saltar es la validez de la cota (lemas 1 y 2): es lo único que se usa para pasar de la poda a $|C^*|$. Redondear $\mathrm{LP}$ hacia arriba es legítimo porque $\tau$ es entero. Podar con `>` en vez de `>=` también sería correcto, y solo podaría menos.

El script comprueba el teorema: 300 grafos de hasta 11 vértices, y las tres variantes devuelven el tamaño de la fuerza bruta y un conjunto que cubre.

## (c) Medición

Grafos al azar $G(n, p)$ con $p = d/(n-1)$, donde $d$ es el grado medio. Para cada $n$ y $d$, 10 grafos, la misma entrada para las tres variantes, con las respuestas comparadas entre sí.

**Costo de calcular cada cota una vez**, sobre el grafo completo:

```
      n   grado   aristas   emparejamiento        lp   lp / emparejamiento
     10       3        16              0.6       1571           2543
     20       3        31              1.1      19001          17320
     30       3        52              1.8      47288          26834
     20       6        62              1.9      38372          20301
```

La relajación cuesta de $2 \cdot 10^3$ a $2.7 \cdot 10^4$ veces lo que cuesta el emparejamiento. Es un `simplex` en fracciones exactas, en Python, y el emparejamiento es una pasada por la lista.

**Nodos y tiempo**, promedio de 10 grafos por fila (`—`: no se midió con la cota LP, porque cada grafo tarda minutos):

```
    grado medio 3, promedio de 10 grafos  (nodos / segundos)
      n   trivial                emparejamiento        lp
     10          52 /  0.000         26 /  0.000         20 /  0.010
     14         166 /  0.000         43 /  0.000         25 /  0.018
     18         992 /  0.000        170 /  0.000         44 /  0.093
     22        2266 /  0.001        141 /  0.000         60 /  0.114
     26        6074 /  0.003        182 /  0.000         65 /  0.183
     30       29762 /  0.013        886 /  0.001         74 /  0.317

    grado medio 6, promedio de 10 grafos  (nodos / segundos)
      n   trivial                emparejamiento        lp
     10         135 /  0.000         69 /  0.000         31 /  0.043
     14         620 /  0.000        171 /  0.000         53 /  0.172
     18        3762 /  0.002        582 /  0.001        106 /  1.048
     22       19602 /  0.013       1563 /  0.004        204 /  3.130
     26      116261 /  0.081       7653 /  0.018                   —
     30      599026 /  0.401      17953 /  0.046                   —
```

![Gráfico con escala logarítmica en vertical. Nodos del árbol en función de n de 10 a 30, con grado medio 3. La cota trivial, en gris, sube de unos 50 a casi 30 mil. El emparejamiento, en azul, sube de 26 a unos 900. La cota LP, en rojo, sube de 20 a 74.](codigo/figuras/ej08_nodos.svg)

![Gráfico con escala logarítmica en vertical. Segundos en función de n, con grado medio 3. La cota LP, en rojo, va de 0,01 a 0,3 segundos. El emparejamiento, en azul, va de menos de 0,0001 a 0,0014. La cota trivial, en gris, queda en medio de las dos desde n igual a 18. Lo que baja de 0,0001 se dibuja sobre el piso del gráfico.](codigo/figuras/ej08_tiempo.svg)

**Lo que se lee.**
1. **En nodos, LP gana siempre y la ventaja crece con $n$.** Contra el emparejamiento, el árbol con LP tiene 1,3 veces menos nodos con $n = 10$ y 12 con $n = 30$ (grado 3); con grado 6, 2,2 veces con $n = 10$ y 7,7 con $n = 22$. Contra la cota trivial, la ventaja es de $2{,}6$ a $400$ veces.
2. **En tiempo, LP pierde siempre.** Es de decenas a miles de veces más lento que el emparejamiento en toda la tabla (de 0,01 s contra menos de 0,0005 s con $n = 10$, a 3,1 s contra 0,004 s con $n = 22$ y grado 6), y el emparejamiento es el más rápido o empata en todas las filas. Un nodo con LP cuesta unas $10^4$ veces un nodo con emparejamiento, y LP ahorra menos de $10^2$ veces los nodos.
3. **La trivial pierde contra el emparejamiento** o empata en todas las filas (hasta 13 veces más tiempo con $n = 30$ y grado 3): el emparejamiento cuesta lo mismo en orden y poda mucho más.

**Cuándo compensa la cota más fuerte.** Hay dos cotas $A$ (barata) y $B$ (fuerte). $B$ gana en tiempo si
$$\frac{\text{nodos}_A}{\text{nodos}_B} \;>\; \frac{\text{costo por nodo con } B}{\text{costo por nodo con } A}.$$
Aquí el lado derecho es del orden de $10^4$ y el izquierdo no pasa de 12. Compensaría si se cumple una de estas dos cosas:
- **La cota fuerte se hace barata.** Con un LP en coma flotante, que se actualiza de un nodo al siguiente sin partir de cero, el costo por nodo bajaría varios órdenes. Aquí no se probó, y es la diferencia que decide.
- **El árbol con la cota barata es enorme.** La razón de nodos crece con $n$ (de 1,3 a 12 en la primera tabla), pero lento. Con estos datos haría falta un árbol con millones de nodos para la cota barata, y con $n \le 30$ ese árbol tiene unos cientos o miles.

Para un tamaño de 10 a 30 vértices, **el emparejamiento es la mejor opción**. LP es mejor cuando lo que se cuenta son nodos, y ese es el indicador que más engaña: el árbol queda más chico pero cada nodo cuesta más.

## Casos de prueba

[`codigo/ej08_bb_cover.py`](codigo/ej08_bb_cover.py) comprueba con `assert`:

1. **(a)** las desigualdades $|M| \le \mathrm{LP} \le \tau$ y $\lceil \mathrm{LP} \rceil \le \tau$ en 1893 nodos, y $\mathrm{LP} \ge |M|$ para todos los emparejamientos.
2. **(b)** el óptimo de las tres variantes contra la fuerza bruta en 300 grafos, y que el conjunto devuelto cubre.
3. **(c)** que las tres variantes dan el mismo tamaño en cada grafo medido.

Salida del script:

```
(a) 1893 nodos de 150 grafos: |M| <= LP <= tau, ceil(LP) <= tau, y LP >= |M| para todos los emparejamientos; ceil(LP) > |M| en 284 nodos
(b) 300 grafos de hasta 11 vértices: las tres variantes devuelven el óptimo y un cubrimiento

(c) costo de calcular cada cota una vez, sobre el grafo completo (microsegundos)
      n   grado   aristas   emparejamiento        lp   lp / emparejamiento
     10       3        16              0.6       1571           2543
     20       3        31              1.1      19001          17320
     30       3        52              1.8      47288          26834
     20       6        62              1.9      38372          20301

    grado medio 3, promedio de 10 grafos  (nodos / segundos)
      n   trivial                emparejamiento        lp
     10          52 /  0.000         26 /  0.000         20 /  0.010
     14         166 /  0.000         43 /  0.000         25 /  0.018
     18         992 /  0.000        170 /  0.000         44 /  0.093
     22        2266 /  0.001        141 /  0.000         60 /  0.114
     26        6074 /  0.003        182 /  0.000         65 /  0.183
     30       29762 /  0.013        886 /  0.001         74 /  0.317

    grado medio 6, promedio de 10 grafos  (nodos / segundos)
      n   trivial                emparejamiento        lp
     10         135 /  0.000         69 /  0.000         31 /  0.043
     14         620 /  0.000        171 /  0.000         53 /  0.172
     18        3762 /  0.002        582 /  0.001        106 /  1.048
     22       19602 /  0.013       1563 /  0.004        204 /  3.130
     26      116261 /  0.081       7653 /  0.018                   —
     30      599026 /  0.401      17953 /  0.046                   —
```

Para reproducir los resultados y las figuras (la medición tarda unos dos minutos):

```bash
python3 codigo/ej08_bb_cover.py
python3 codigo/ej08_figuras.py
```

## Conclusión

Las dos cotas son inferiores válidas: $|M| \le \lceil \mathrm{LP} \rceil \le \mathrm{OPT}$ en cada nodo, y por eso el branch and bound es exacto con cualquiera de ellas. La relajación vale al menos cualquier emparejamiento, así que poda más. En grafos al azar de 10 a 30 vértices, el árbol con LP tiene hasta 12 veces menos nodos que con el emparejamiento. Pero calcular LP cuesta unas $10^4$ veces más, y con estos tamaños el emparejamiento es siempre el más rápido. La cota fuerte compensa solo si su costo por nodo baja, o si el árbol de la cota barata se vuelve muy grande.
