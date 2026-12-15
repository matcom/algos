# Ejercicio 4: el conjunto dominante

## Enunciado

Un **conjunto dominante** de $G$ es un $D \subseteq V$ tal que todo vértice está en $D$ o tiene un vecino en $D$. (a) Escribe el problema del dominante mínimo como un caso de set cover que conserva el costo de cada solución, y deduce un algoritmo polinomial de razón $H_n$. (b) El capítulo 21, §9 reduce el dominante a k-center con distancias 1 y 2, y k-center tiene una 2-aproximación. Un compañero concluye que el dominante mínimo tiene una aproximación de razón constante. Encuentra el paso que falla en su argumento: di qué mide la razón en cada problema y qué hace la reducción con cada medida. (18, 21)

## Respuesta corta

- **(a)** El universo es $V$, y hay un conjunto por vértice: la **vecindad cerrada** $N[v] = \{v\} \cup \{\text{vecinos de } v\}$, con costo 1. Una familia de vecindades cubre $V$ si y solo si los vértices correspondientes forman un dominante, y el costo de la familia es $|D|$. El goloso del capítulo 21 devuelve un dominante de tamaño a lo sumo $H_n \cdot \gamma(G)$, con $\gamma(G)$ el tamaño del dominante mínimo. De hecho, a lo sumo $H_{\Delta+1} \cdot \gamma(G)$.
- **(b)** El paso que falla es **usar la reducción en el sentido contrario al que sirve.** Esa reducción convierte el dominante en una entrada donde el óptimo de k-center vale 1 o 2, y eso alcanza para demostrar que no hay una $(2-\varepsilon)$-aproximación. No transporta algoritmos: la razón de k-center compara un **radio** (1 contra 2), la del dominante compara un **tamaño** ($|D|$ contra $\gamma$), y la reducción mete el tamaño en el parámetro $k$ y deja el radio como una pregunta de sí o no. Además, con distancias 1 y 2 **cualquier** elección de $k$ centros tiene radio a lo sumo 2, así que la garantía "razón 2" no dice nada.
- **La conclusión del compañero es falsa** si P $\ne$ NP: el dominante se reduce desde set cover conservando el óptimo, y aproximar set cover mejor que $(1-\varepsilon)\ln n$ es NP-duro. El goloso de (a) está, entonces, a un término de orden menor de lo mejor posible.

## (a) El dominante como set cover

**Set cover** con costos: un universo $U$, conjuntos $S_1, \dots, S_s \subseteq U$ con costos $c_j > 0$, y hay que elegir conjuntos de costo total mínimo cuya unión sea $U$.

**La reducción.** Dado $G = (V, E)$ con $n = |V|$:
- el universo es $U = V$;
- para cada vértice $v$ hay un conjunto $S_v = N[v]$, de costo $c_v = 1$.

> **Proposición 1.** Para todo $D \subseteq V$: $D$ es un conjunto dominante de $G$ si y solo si la familia $\{S_v : v \in D\}$ cubre $U$. Además, el costo de la familia es $|D|$.

*Demostración.* Un vértice $u$ está dominado por $D$ cuando $u \in D$ o algún vecino de $u$ está en $D$, es decir cuando existe $v \in D$ con $u \in N[v]$, que es lo mismo que $u \in S_v$ para algún $v \in D$. Entonces "todo $u \in V$ está dominado" es "todo $u \in U$ está en algún $S_v$ con $v \in D$". Como cada conjunto cuesta 1, el costo de la familia es $|D|$. $\square$

La correspondencia es una biyección entre dominantes y familias que cubren, y **conserva el costo exacto**, no solo el óptimo. Eso es lo que hace falta para que una aproximación de set cover sea una aproximación del dominante: si el goloso devuelve una familia de costo $\le \rho \cdot \mathrm{OPT}_{SC}$ y $\mathrm{OPT}_{SC} = \gamma(G)$, el dominante que se lee de ella tiene $|D| \le \rho \cdot \gamma(G)$.

**El algoritmo.** Elegir en cada paso el vértice que domina más vértices todavía no dominados, hasta dominar todo:

```python
def dominante_goloso(n, aristas):
    U, S, c = a_set_cover(n, aristas)          # S[v] = N[v], costo 1
    return set(set_cover_goloso(U, S, c))      # el conjunto j corresponde al vértice j
```

> **Teorema 1.** El algoritmo devuelve un conjunto dominante $D$ con $|D| \le H_n \cdot \gamma(G)$, en tiempo $O(n(n + m))$, con $m = |E|$.

*Demostración.* Por la proposición 1, lo que devuelve el goloso es un dominante. El teorema 9 del capítulo 21 dice que el goloso paga a lo sumo $H_{|U|} \cdot \mathrm{OPT}_{SC}$ con $|U| = n$, y $\mathrm{OPT}_{SC} = \gamma(G)$ por la proposición 1. Cada iteración cubre al menos un vértice nuevo, así que hay a lo sumo $n$ iteraciones, y cada una recorre las $n$ vecindades, cuyo tamaño total es $n + 2m$: $O(n + m)$. $\square$

**Un poco más fino.** El lema 8 del capítulo 21 acota el precio de un conjunto $S$ por $c \cdot H_{|S|}$, y aquí cada conjunto tiene a lo sumo $\Delta + 1$ elementos, con $\Delta$ el grado máximo. Entonces la razón es $H_{\Delta + 1} \le H_n$: en un grafo de grado acotado es una constante. El script comprueba las dos cotas en 600 grafos al azar con $n \le 12$: el goloso siempre devuelve un dominante, y la peor razón medida es 1,50, lejos de $H_{\Delta+1}$.

El código de (a) y de (b) está en [`codigo/ej04_dominante.py`](codigo/ej04_dominante.py).

## (b) Dónde falla el compañero

**El argumento.** El capítulo 21, §9 hace $(G, k) \mapsto$ el espacio de puntos $V$ con $d(u, v) = 1$ si $\{u, v\} \in E$ y $d(u, v) = 2$ si no. Gonzalez, el recorrido del más lejano, da una 2-aproximación de k-center. El compañero concluye que el dominante mínimo tiene una aproximación de razón constante.

### Qué mide cada razón

| | Dominante mínimo | k-center |
|:---|:---|:---|
| Entrada | $G$ | puntos con distancias en $\{1, 2\}$ y un número $k$ |
| Qué se minimiza | el **tamaño** $\lvert D \rvert$ | el **radio** $r(C)$, con $\lvert C \rvert = k$ **fijo** |
| Razón de una solución | $\lvert D \rvert / \gamma(G)$ | $r(C) / r^*$ |
| Valores posibles de la medida | cualquier entero entre $\gamma$ y $n$ | $0$, $1$ o $2$ |

### Qué hace la reducción con cada medida

La reducción **convierte el tamaño en un dato de la entrada**: el parámetro $k$ del dominante pasa a ser el $k$ de k-center. Y convierte la pregunta "¿ese $D$ domina?" en "¿el radio es 1 o es 2?". Entonces:

- Un dominante de tamaño $\le k$ existe si y solo si $r^* = 1$. Eso es lo que usa el teorema 7: un algoritmo con razón $< 2$ distinguiría $r^* = 1$ de $r^* = 2$, y con eso decidiría el dominante.
- El tamaño del dominante **no aparece como medida de calidad** en ningún lado. Una solución de k-center tiene siempre exactamente $k$ centros.

### Los tres pasos que no se cumplen

1. **La garantía "razón 2" no dice nada en estas instancias.** Todas las distancias son 0, 1 o 2, así que **cualquier** elección de $k$ centros tiene radio a lo sumo 2, y cuando $r^* = 1$, "radio $\le 2 \cdot 1$" no excluye nada. El script lo verifica: en 300 grafos al azar, con $k$ centros al azar para cada $k$, el radio nunca pasa de 2. La 2-aproximación se cumple también para el algoritmo que devuelve $k$ vértices cualesquiera.
2. **Una solución de k-center con radio 2 no es un dominante.** Un radio de 2 significa que algún vértice no tiene ningún centro vecino. Para un dominante hay que llegar a radio 1, y la garantía de factor 2 permite justo lo que no sirve. Con $k = \gamma(G)$ y el peor vértice inicial, el recorrido del más lejano queda en radio 2 aunque $r^* = 1$ en 82 de 116 grafos de 6 vértices, y en 117 de 120 con 14 vértices.
3. **Aunque se repita para $k = 1, 2, 3, \dots$ hasta llegar a radio 1, el tamaño no es razonable.** En la estrella con $m$ hojas, $\gamma = 1$ (el centro). Si el recorrido empieza en una hoja, toma otra hoja, y otra: el centro ya está dominado por la primera, pero las otras hojas están a distancia 2 de todas las hojas elegidas. Necesita **$m$ centros** para llegar a radio 1. La razón es $m = n - 1$, sin cota.

![La estrella con 7 hojas en tres paneles. A la izquierda, un solo centro en la hoja 1 deja el radio en 2. En el medio, el recorrido del más lejano toma las siete hojas para llegar a radio 1. A la derecha, el óptimo es el centro, con un vértice.](codigo/figuras/ej04_estrella.svg)

| Hojas $m$ | Radio con $k = 1$ (desde una hoja) | Centros hasta radio 1 (desde una hoja) | Desde el centro |
|---:|---:|---:|---:|
| 2 | 2 | 2 | 1 |
| 8 | 2 | 8 | 1 |
| 32 | 2 | 32 | 1 |
| 64 | 2 | 64 | 1 |

![Razón entre el tamaño del dominante que sale del recorrido del más lejano y el dominante mínimo, según el número de vértices, en escala logarítmica. La recta roja, la de las estrellas, crece como n menos 1. Los puntos azules, el peor caso en grafos al azar de 6 a 14 vértices, quedan entre 2,5 y 4.](codigo/figuras/ej04_razon.svg)

El segundo paso del argumento es el que el compañero da por hecho: que un algoritmo para el problema de llegada, k-center, sirve para el problema de partida. Una reducción de este tipo **transporta algoritmos** solo cuando viene con dos cosas más, y esta no las tiene:

- una forma de **convertir la solución** de k-center en una del dominante (aquí un conjunto de $k$ centros con radio 2 no es un dominante);
- una cota sobre **cómo cambia la razón** al convertir (aquí la razón del dominante no depende de la de k-center).

Una reducción que cumple las dos se llama preservadora de aproximaciones. La del capítulo 21, §9 es una reducción de Karp entre problemas de decisión, que demuestra dureza y nada más.

### La conclusión es falsa si P $\ne$ NP

No es solo que el argumento falla. La **conclusión** también es falsa, por la reducción inversa: de set cover al dominante.

**Construcción.** Dado un universo $U$ y conjuntos $S_1, \dots, S_m$ que lo cubren, el grafo $G'$ tiene un vértice $s_j$ por conjunto, todos unidos entre sí en un clique, y un vértice $e$ por elemento, unido a los $s_j$ con $e \in S_j$.

> **Proposición 2.** $\gamma(G') = \mathrm{OPT}_{SC}$, y de todo dominante $D$ se obtiene una cobertura de tamaño a lo sumo $|D|$.

*Demostración.* Si $T$ cubre $U$, entonces $D = \{s_j : j \in T\}$ domina: cada $s_j$ es vecino de los demás (clique) o está en $D$, y cada elemento $e$ está en algún $S_j$ con $j \in T$, así que es vecino de $s_j \in D$. Entonces $\gamma(G') \le \mathrm{OPT}_{SC}$. Al revés, sea $D$ un dominante. Armamos $T$ así: por cada $s_j \in D$ ponemos $j$ en $T$, y por cada vértice-elemento $e \in D$ ponemos en $T$ **un** conjunto que contiene a $e$ (existe, porque los conjuntos cubren). Entonces $|T| \le |D|$. Cada elemento $e$ está dominado: o está en $D$, y su conjunto elegido lo cubre, o tiene un vecino $s_j \in D$ con $e \in S_j$, y $j \in T$. Entonces $T$ cubre $U$, y $\mathrm{OPT}_{SC} \le \gamma(G')$. $\square$

Esta sí es una reducción que preserva aproximaciones: de un dominante de tamaño $\rho \cdot \gamma$ sale una cobertura de tamaño a lo sumo $\rho \cdot \mathrm{OPT}_{SC}$. Por lo tanto, una aproximación de razón $\rho$ del dominante da una de razón $\rho$ de set cover. Dinur y Steurer (STOC 2014, citado en el capítulo 21, §11) demostraron que aproximar set cover con razón $(1 - \varepsilon)\ln n$ es NP-duro. Las instancias difíciles tienen $m$ polinomial en $|U|$, así que $\ln|V(G')| = \Theta(\ln|U|)$, y el dominante **tampoco** admite razón constante, ni siquiera $o(\log n)$, salvo que P = NP. Con (a): $\ln n$ es el orden justo.

El script comprueba la proposición 2 en 300 instancias al azar: $\gamma(G') = \mathrm{OPT}_{SC}$ en todas.

## Casos de prueba

[`codigo/ej04_dominante.py`](codigo/ej04_dominante.py) comprueba con `assert`:

1. **(a)** 600 grafos con $n \le 12$: el goloso devuelve un dominante, con razón $\le H_{\Delta+1} \le H_n$ contra la fuerza bruta.
2. **(b)** 300 grafos: con distancias 1 y 2, toda elección de $k$ centros tiene radio $\le 2$.
3. **(b)** las estrellas con 2 a 64 hojas: desde una hoja el recorrido necesita $m$ centros, desde el centro 1.
4. **(b)** grafos al azar con $6 \le n \le 14$, con el peor vértice inicial, y $\gamma$ por fuerza bruta.
5. **reducción inversa**: $\gamma(G') = \mathrm{OPT}_{SC}$ en 300 instancias.

Salida del script:

```
(a) 600 grafos con n <= 12: el goloso siempre domina; peor razón 1.50; nunca supera H_(Delta+1) ni H_n

(b) 300 grafos: toda elección de k centros tiene radio <= 2 (la garantía 2 no excluye nada)

estrella K_{1,m}: gamma = 1 (el centro)
    m  k=1 desde una hoja: radio  centros hasta radio 1 (hoja)  (desde el centro)
    2                          2                              2                  1
    4                          2                              4                  1
    8                          2                              8                  1
   16                          2                             16                  1
   32                          2                             32                  1
   64                          2                             64                  1

grafos al azar: tamaño del dominante que sale de Gonzalez (peor inicio) / gamma
   n  grafos  razón media  razón máxima   k=gamma tiene radio 2
   6     116         1.41          4.00                82 de 116
   8     120         1.43          2.50                96 de 120
  10     120         1.52          3.00               110 de 120
  12     120         1.69          4.00               119 de 120
  14     120         1.77          3.50               117 de 120

set cover -> dominante: en 300 instancias, gamma(G) = óptimo de set cover
```

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej04_dominante.py
python3 codigo/ej04_figuras.py
```

## Conclusión

El dominante es un caso de set cover con costo 1 por vecindad cerrada, y el goloso da razón $H_n$ (en realidad $H_{\Delta+1}$). El compañero se equivoca al transportar la 2-aproximación de k-center: la razón de k-center mide un radio que vale 1 o 2, la del dominante mide un tamaño, la reducción solo preserva el sí o no, y con distancias 1 y 2 cualquier elección de centros ya cumple la garantía. El resultado correcto es el contrario: el dominante es tan difícil de aproximar como set cover, es decir, no mejor que $\ln n$.
