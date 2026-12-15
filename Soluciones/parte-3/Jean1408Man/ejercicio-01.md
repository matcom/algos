# Ejercicio 1: cuatro métodos sobre el ciclo $C_5$

## Enunciado

Sea $C_5$ el ciclo de vértices $0, 1, 2, 3, 4$ con aristas $(0,1), (1,2), (2,3), (3,4), (0,4)$, en ese orden. (a) Corre `cubrimiento_emparejamiento` del capítulo 21, §3. (b) Corre `cover_k` del capítulo 20, §8 con $k = 2$ y con $k = 3$, y dibuja los dos árboles con su número de nodos. (c) Encuentra el óptimo de la relajación lineal del capítulo 22, §10 y demuestra que lo es, y aplica el redondeo del teorema 7 del capítulo 22. (d) Con el lema 5 del capítulo 16, da un conjunto independiente máximo. Escribe en una tabla el tamaño que devuelve cada método, el óptimo y la razón. ¿Cuál de los métodos con garantía 2 queda más cerca de su garantía en esta entrada, y por qué? (16, 20, 21, 22)

## Respuesta corta

- **(a)** El algoritmo toma el emparejamiento $\{(0,1), (2,3)\}$ y devuelve $\{0, 1, 2, 3\}$, de tamaño 4. El óptimo es 3, así que la razón es $4/3$. Con cualquiera de las 120 órdenes de las aristas el tamaño es siempre 4.
- **(b)** Con $k = 2$ el árbol tiene 7 nodos y responde **no**. Con $k = 3$ tiene 5 nodos y responde **sí**, con el cubrimiento $\{0, 1, 3\}$.
- **(c)** El óptimo de la relajación es $5/2$, y se alcanza **solo** en $x = (\tfrac12, \tfrac12, \tfrac12, \tfrac12, \tfrac12)$. Por eso el redondeo toma los 5 vértices: razón $5/3$.
- **(d)** El complemento de $\{0, 1, 3\}$ es $\{2, 4\}$, un independiente máximo, de tamaño 2.
- **El que queda más cerca de su garantía** es el redondeo de la relajación, con $5/3 \approx 1{,}67$ de un máximo de 2. El emparejamiento queda en $4/3$.

## El problema y los métodos

**Entrada:** un grafo $G = (V, E)$. **Salida:** un vertex cover de tamaño mínimo, es decir un $C \subseteq V$ que toca todas las aristas. Aquí $G = C_5$, con $n = 5$ vértices y 5 aristas.

Para saber qué es "el óptimo", la fuerza bruta lo da: ningún conjunto de 2 vértices cubre las 5 aristas (cada vértice cubre 2 aristas, 2 vértices cubren a lo sumo 4), y $\{0, 1, 3\}$ sí cubre. Entonces $\mathrm{OPT} = 3$.

El código de los cuatro métodos, que reproduce el de los capítulos y anota cada nodo del árbol, está en [`codigo/ej01_ciclo5.py`](codigo/ej01_ciclo5.py).

## (a) El emparejamiento maximal

El algoritmo recorre las aristas en el orden dado y, cada vez que una arista no está tocada, mete sus dos extremos.

| Arista | Estado | Acción |
|:---|:---|:---|
| $(0,1)$ | descubierta | toma 0 y 1; $C = \{0, 1\}$ |
| $(1,2)$ | 1 está en $C$ | nada |
| $(2,3)$ | descubierta | toma 2 y 3; $C = \{0, 1, 2, 3\}$ |
| $(3,4)$ | 3 está en $C$ | nada |
| $(0,4)$ | 0 está en $C$ | nada |

Devuelve $C = \{0, 1, 2, 3\}$ con emparejamiento $M = \{(0,1), (2,3)\}$. El tamaño es $|C| = 2|M| = 4$, el óptimo es 3, y la razón es $4/3$.

**No depende del orden.** En $C_5$ todo emparejamiento maximal tiene exactamente 2 aristas: con una sola, las otras tres incluirían alguna arista con los dos extremos libres, y con 3 aristas se necesitarían 6 vértices. El script recorre las 120 órdenes de las 5 aristas y el tamaño es siempre 4. Entonces el resultado de esta entrada es siempre $4/3$.

## (b) Los dos árboles de `cover_k`

`cover_k(E, k)` mira la primera arista $(u, v)$ de lo que queda, y prueba tomar $u$ o tomar $v$, con un presupuesto de $k - 1$ para el resto. Si no quedan aristas, responde sí; si queda alguna y $k = 0$, responde no.

![Los dos árboles de cover_k sobre el ciclo C5. Con k igual a 2 hay 7 nodos y las cuatro hojas dicen no. Con k igual a 3 hay 5 nodos: una cadena de tres nodos que termina en una hoja que dice no y otra que dice sí.](codigo/figuras/ej01_arboles.svg)

- **$k = 2$: 7 nodos, responde no.** Es el árbol completo de profundidad 2, el peor caso $2^{k+1} - 1 = 7$ del libro. Las cuatro hojas llegan a $k = 0$ con aristas todavía sin cubrir. Tomar $\{0, 1\}$ deja $(2,3)$ y $(3,4)$; tomar $\{0, 2\}$ deja $(3,4)$; tomar $\{1, 2\}$ deja $(3,4)$ y $(0,4)$; tomar $\{1, 3\}$ deja $(0,4)$.
- **$k = 3$: 5 nodos, responde sí.** Toma 0, luego 1, luego mira $(2,3)$. La rama "toma 2" llega a $k = 0$ con $(3,4)$ sin cubrir y falla; la rama "toma 3" deja el grafo sin aristas y responde sí. El cubrimiento es $\{0, 1, 3\}$, y el script comprueba que cubre las 5 aristas.

Como $k = 2$ responde no y $k = 3$ responde sí, el menor $k$ que responde sí es $\mathrm{OPT} = 3$.

## (c) La relajación lineal

La relajación, con pesos 1, es: minimizar $\sum_v x_v$ sujeto a $x_u + x_v \ge 1$ para cada arista y $0 \le x_v \le 1$.

> **Proposición.** El óptimo de la relajación de $C_5$ es $5/2$, y se alcanza únicamente en $x = (\tfrac12, \tfrac12, \tfrac12, \tfrac12, \tfrac12)$.

*Demostración.* **Cota superior:** $x = (\tfrac12, \dots, \tfrac12)$ es factible, porque cada arista suma $\tfrac12 + \tfrac12 = 1$, y vale $5 \cdot \tfrac12 = \tfrac52$. **Cota inferior:** sea $x$ factible cualquiera. Sumando las 5 restricciones de arista,
$$\sum_{\{u,v\} \in E} (x_u + x_v) \ge 5.$$
En un ciclo cada vértice está en exactamente 2 aristas, así que el lado izquierdo es $2 \sum_v x_v$. Entonces $\sum_v x_v \ge \tfrac52$. (Es lo mismo que el certificado dual $y_e = \tfrac12$ en cada arista.)

**Unicidad:** si $\sum_v x_v = \tfrac52$, las 5 desigualdades de arista valen con igualdad: $x_{i+1} = 1 - x_i$ para $i = 0, \dots, 4$ (con los índices módulo 5). Aplicándolo 5 veces, $x_0 = 1 - x_0$ (un número impar de pasos), así que $x_0 = \tfrac12$ y entonces todos valen $\tfrac12$. $\square$

El script lo confirma de dos maneras independientes. El simplex en fracciones devuelve exactamente ese punto con valor $5/2$. Y la enumeración de los vértices del poliedro (12 en total) muestra que $5/2$ se alcanza en uno solo.

**Redondeo (teorema 7).** Toma $v$ si $x_v \ge \tfrac12$. Como todas las coordenadas valen $\tfrac12$, toma los 5 vértices: $C = \{0, 1, 2, 3, 4\}$, de tamaño 5. La razón es $5/3$. Como el óptimo de la relajación es único, esto no depende de qué vértice devuelva el simplex.

## (d) El conjunto independiente máximo

Por el lema 5, $S$ es independiente si y solo si $V - S$ es un vertex cover. Entonces los independientes máximos son los complementos de los cubrimientos mínimos. Con el cubrimiento $\{0, 1, 3\}$ de `cover_k`, el independiente es $S = \{2, 4\}$, de tamaño $5 - 3 = 2$. La fuerza bruta confirma que $\alpha(C_5) = 2$.

Con las respuestas aproximadas, el mismo lema da independientes más chicos:

| Cubrimiento | Complemento (independiente) | Tamaño |
|:---|:---|---:|
| $\{0, 1, 2, 3\}$ (emparejamiento) | $\{4\}$ | 1 |
| $\{0, 1, 2, 3, 4\}$ (redondeo) | vacío | 0 |
| $\{0, 1, 3\}$ (`cover_k`, óptimo) | $\{2, 4\}$ | 2 |

![El ciclo C5 dibujado cuatro veces: con el cubrimiento por emparejamiento (vértices 0, 1, 2, 3), con el cubrimiento óptimo de cover_k (0, 1, 3), con el redondeo de x igual a un medio (los cinco vértices) y con el independiente máximo (2 y 4).](codigo/figuras/ej01_metodos.svg)

Esto ya anticipa el ejercicio 3: un cubrimiento con razón 2 puede dar un independiente muy malo, aunque aquí solo se ve en tamaño 1 y 0.

## La tabla

| Método | Tamaño | Óptimo | Razón | Garantía |
|:---|---:|---:|---:|---:|
| `cubrimiento_emparejamiento` | 4 | 3 | 1,333 | 2 |
| `cover_k` con $k = 3$ | 3 | 3 | 1,000 | exacto |
| redondeo de la relajación | 5 | 3 | 1,667 | 2 |
| relajación (cota inferior, no es un cubrimiento) | 2,5 | 3 | 0,833 | |
| independiente por el lema 5 (del óptimo) | 2 | 2 | 1,000 | exacto |

## ¿Cuál queda más cerca de su garantía, y por qué?

**El redondeo de la relajación**, con $5/3$ frente a $4/3$. La razón es que el análisis de cada método pierde en lugares distintos.

- **Redondeo.** Su demostración tiene dos pasos: $w(C) \le 2\,\mathrm{LP}$ y $\mathrm{LP} \le \mathrm{OPT}$. En $C_5$ el primero es una **igualdad**, porque todas las coordenadas valen $\tfrac12$ y el redondeo las sube todas a 1: $5 = 2 \cdot \tfrac52$. Y el segundo pierde poco, porque $\mathrm{LP} = 2{,}5$ está cerca de $\mathrm{OPT} = 3$ (la brecha es $6/5$). Con el simplex pasando por el punto $(\tfrac12, \dots, \tfrac12)$, el redondeo paga casi el doble del óptimo.
- **Emparejamiento.** Su demostración es $|C| = 2|M|$ y $|M| \le \mathrm{OPT}$. El primer paso también es una igualdad ($4 = 2 \cdot 2$), pero el segundo pierde mucho: un emparejamiento de un ciclo impar nunca es perfecto, así que $|M| = 2$ queda por debajo de $\mathrm{OPT} = 3$. Esa pérdida de $2$ contra $3$ es la que lo aleja de la garantía.

En los dos casos el último paso de la demostración se cumple con igualdad. La diferencia está en la cota que usan: el emparejamiento mide el óptimo con una cota que se queda corta por un ciclo impar (2 contra 3), y la relajación con una cota que casi lo alcanza (2,5 contra 3).

## Casos de prueba

[`codigo/ej01_ciclo5.py`](codigo/ej01_ciclo5.py) comprueba con `assert`: que los tres cubrimientos cubren las 5 aristas, que el óptimo es 3 por fuerza bruta, que $\alpha(C_5) = 2 = n - \mathrm{OPT}$, que `cover_k` responde no con $k = 2$ y sí con $k = 3$, que el simplex da $5/2$ con $x$ constante, que ese es el único vértice del poliedro que lo alcanza, y que el tamaño del emparejamiento es 4 con las 120 órdenes de las aristas.

Salida del script:

```
(a) emparejamiento [(0, 1), (2, 3)], cubrimiento [0, 1, 2, 3] (tamaño 4), óptimo 3
    con las 120 órdenes de las aristas el tamaño es siempre [4]

(b) cover_k con k = 2: no, 7 nodos
(b) cover_k con k = 3: sí, 5 nodos
    cubrimiento encontrado: [0, 1, 3]

(c) simplex: LP = 5/2, x = ['1/2', '1/2', '1/2', '1/2', '1/2']
    el poliedro tiene 12 vértices; el mínimo 5/2 se alcanza en 1: [['1/2', '1/2', '1/2', '1/2', '1/2']]
    certificado dual: y_e = 1/2 en las 5 aristas, cada vértice suma 1, valor 5/2
    redondeo: [0, 1, 2, 3, 4] (tamaño 5)

(d) independiente máximo = complemento de [0, 1, 3]: [2, 4] (tamaño 2; fuerza bruta 2)
    complemento del cubrimiento por emparejamiento: [4] (tamaño 1)
    complemento del cubrimiento por redondeo: [] (tamaño 0)

Tabla (vertex cover):
método                      tamaño  óptimo   razón garantía
emparejamiento maximal           4       3   1.333         2
cover_k (k = 3)                  3       3   1.000         1
redondeo de la relajación        5       3   1.667         2
LP (cota inferior)             2.5       3   0.833
```

(La salida completa del script incluye además el detalle nodo por nodo de los dos árboles.)

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej01_ciclo5.py
python3 codigo/ej01_figuras.py
```

## Conclusión

En $C_5$ los tres métodos aproximados dan 4, 3 (el exacto) y 5, contra un óptimo de 3, y el máximo independiente es 2. El redondeo de la relajación es el que más se acerca a su garantía de 2 ($5/3$), porque en un ciclo impar la relajación pone todo en $\tfrac12$ y el redondeo lo sube todo a 1. El emparejamiento queda más lejos ($4/3$) porque en un ciclo impar su cota $|M|$ se queda un vértice por debajo del óptimo.
