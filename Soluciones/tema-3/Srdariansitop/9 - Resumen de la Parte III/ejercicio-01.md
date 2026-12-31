# Pregunta 1: 

[traza] Sea $C_5$ el ciclo de vértices $0, 1, 2, 3, 4$ con aristas $(0,1), (1,2), (2,3), (3,4), (0,4)$, en ese orden. (a) Corre `cubrimiento_emparejamiento` del capítulo 21, §3. (b) Corre `cover_k` del capítulo 20, §8 con $k = 2$ y con $k = 3$, y dibuja los dos árboles con su número de nodos. (c) Encuentra el óptimo de la relajación lineal del capítulo 22, §10 y demuestra que lo es, y aplica el redondeo del teorema 7 del capítulo 22. (d) Con el lema 5 del capítulo 16, da un conjunto independiente máximo. Escribe en una tabla el tamaño que devuelve cada método, el óptimo y la razón. ¿Cuál de los métodos con garantía 2 queda más cerca de su garantía en esta entrada, y por qué? (16, 20, 21, 22)

---

El grafo es $C_5$, con $V = \{0, 1, 2, 3, 4\}$ y las aristas en el orden $(0,1), (1,2), (2,3), (3,4), (0,4)$. Todos los números salen de `extra 01/generate.py`, que usa el código de los capítulos sin cambios.

## (a) `cubrimiento_emparejamiento`

El algoritmo recorre las aristas y mete los dos extremos de cada arista que nadie cubre todavía:

| arista | ¿descubierta? | $C$ después |
|---|---|---|
| $(0,1)$ | sí: se agrega al emparejamiento | $\{0, 1\}$ |
| $(1,2)$ | no, la cubre 1 | $\{0, 1\}$ |
| $(2,3)$ | sí: se agrega | $\{0, 1, 2, 3\}$ |
| $(3,4)$ | no, la cubre 3 | |
| $(0,4)$ | no, la cubre 0 | |

Devuelve el emparejamiento $M = \{(0,1), (2,3)\}$ y el cubrimiento $C = \{0,1,2,3\}$, de tamaño 4. El orden no importa aquí: en $C_5$, todo emparejamiento maximal tiene 2 aristas, porque 3 aristas disjuntas necesitarían 6 vértices. Con los 120 órdenes posibles de las aristas, el tamaño es siempre 4.

## (b) `cover_k` con $k = 2$ y $k = 3$

`cover_k` ramifica en la primera arista que queda, $(u, v)$: prueba primero agregar $u$ y luego $v$, quitando las aristas que el vértice agregado cubre.

**$k = 2$: responde "no", con 7 nodos**, que es la cota $2^{k+1} - 1$. Las cuatro hojas fallan:

- Raíz con $k = 2$: ramifica en $(0,1)$.
  - Con $+0$, quedan $(1,2), (2,3), (3,4)$ y $k = 1$: ramifica en $(1,2)$.
    - $+1$: queda $(2,3), (3,4)$ con $k = 0$, **no**.
    - $+2$: queda $(3,4)$ con $k = 0$, **no**.
  - Con $+1$, quedan $(2,3), (3,4), (0,4)$ y $k = 1$: ramifica en $(2,3)$.
    - $+2$: queda $(3,4), (0,4)$, **no**.
    - $+3$: queda $(0,4)$, **no**.

**$k = 3$: responde "sí", con 5 nodos.** Elige $0$, luego $1$, luego, en la arista $(2,3)$, prueba $2$, que deja $(3,4)$ con $k = 0$ (**no**), y después $3$, que no deja aristas (**sí**). El cubrimiento encontrado es $\{0, 1, 3\}$. Como responde "sí" con $k = 3$ y "no" con $k = 2$, el cubrimiento mínimo vale 3. Por fuerza bruta, hay 5 cubrimientos óptimos, las rotaciones de $\{0, 1, 3\}$.

Los dos árboles están en `fig1_arboles_cover_k.png`. Con $k = 3$ la búsqueda se detiene en la primera hoja "sí", y por eso tiene menos nodos que con $k = 2$, aunque su cota $2^4 - 1 = 15$ es mayor.

## (c) La relajación lineal y el redondeo

El programa es $\min \sum_v x_v$ sujeto a $x_u + x_v \ge 1$ para cada arista y $0 \le x_v \le 1$.

**Lema A.** El óptimo de la relajación en $C_5$ es $x = (\tfrac12, \tfrac12, \tfrac12, \tfrac12, \tfrac12)$, con valor $\mathrm{LP} = 5/2$, y es el único.

**Demostración.** *Es factible:* cada arista suma $\tfrac12 + \tfrac12 = 1$. *Es óptimo:* cada vértice está en exactamente dos aristas del ciclo, así que sumar las cinco restricciones da

$$2(x_0 + x_1 + x_2 + x_3 + x_4) \ge 5, \qquad\text{es decir}\qquad \sum_v x_v \ge \tfrac52.$$

Toda solución factible vale al menos $5/2$, y $x = \tfrac12 \mathbf{1}$ lo alcanza. *Es único:* una solución de valor $5/2$ cumple la suma con igualdad, así que cumple cada una de las cinco restricciones con igualdad: $x_i + x_{i+1} = 1$ alrededor del ciclo, con índices módulo 5. Entonces $x_{i+2} = 1 - x_{i+1} = x_i$, y recorriendo el ciclo de dos en dos, que como 5 es impar visita los cinco vértices, todos los $x_i$ son iguales. Con $2x_i = 1$, queda $x_i = \tfrac12$. $\square$

El simplex del capítulo devuelve ese mismo punto, y la enumeración de los vértices del poliedro (§10), que da 12, confirma que el mínimo $5/2$ se alcanza solo ahí.

**Redondeo del teorema 7.** El teorema toma $C = \{v : x_v \ge \tfrac12\}$. Aquí todos valen exactamente $\tfrac12$, así que $C = V$, de tamaño 5. Es la situación del "al menos" que el capítulo señala: con `round`, o con "$> \tfrac12$", no se tomaría ninguno.

## (d) Independiente máximo con el lema 5

Por el lema 5 del capítulo 16, $S$ es independiente si y solo si $V - S$ es un vertex cover. Un independiente máximo es, por tanto, el complemento de un cubrimiento mínimo: $V - \{0, 1, 3\} = \{2, 4\}$, de tamaño $5 - 3 = 2$. La fuerza bruta confirma que $\alpha(C_5) = 2$.

## La tabla

| método | tamaño | óptimo | razón | garantía |
|---|---|---|---|---|
| `cubrimiento_emparejamiento` | 4 | 3 | $4/3 \approx 1.33$ | 2 |
| redondeo de la relajación | 5 | 3 | $5/3 \approx 1.67$ | 2 |
| `cover_k` (exacto) | decide $\le 3$: sí, $\le 2$: no | 3 | 1 | exacto, $O(2^k(n+m))$ |
| relajación (cota inferior) | $\mathrm{LP} = 5/2$ | 3 | $\mathrm{OPT}/\mathrm{LP} = 6/5$ | |
| independiente por el lema 5 | 2 | $\alpha = 2$ | 1 | exacto a partir de un cubrimiento exacto |

**¿Cuál de los de garantía 2 queda más cerca?** El **redondeo**, con $5/3$ frente a $4/3$. Cada algoritmo se compara contra su propia cota inferior, y esa cota explica la diferencia:

- El redondeo paga a lo sumo $2\,\mathrm{LP}$, y aquí paga **exactamente** $2\,\mathrm{LP} = 5$: la cadena del teorema 7, $w(C) \le \sum_{v \in C} 2x_v \le 2\,\mathrm{LP}$, se cumple con igualdad, porque todos los $x_v$ valen $\tfrac12$ y todos entran en $C$. Un ciclo impar es la estructura donde la relajación es más fraccionaria: el óptimo único es todo $\tfrac12$, y redondear toma todos los vértices.
- El emparejamiento paga $2|M| = 4$, y su cota es $|M| = 2$. Esa cota queda lejos del óptimo, $|M| = 2 < 3$, pero el algoritmo también: paga el doble de $|M|$, y $|M|$ es chico. La relación $4/3$ refleja que $2|M| = 4$ supera en poco a $\mathrm{OPT} = 3$.

En los dos casos, el algoritmo paga exactamente el doble de su cota: $2|M| = 4$ y $2\,\mathrm{LP} = 5$. La diferencia es la cota misma. La relajación da $5/2$, más cerca del óptimo que $|M| = 2$, y por eso su doble, 5, se aleja más de 3. Paradójicamente, la cota más fuerte produce aquí la peor solución, porque el redondeo no aprovecha que $\mathrm{LP}$ está cerca de $\mathrm{OPT}$: toma todo lo que vale $\tfrac12$.

**Conclusión.** En $C_5$, el emparejamiento da 4, `cover_k` determina que el óptimo es 3, con árboles de 7 nodos ("no") para $k = 2$ y 5 nodos ("sí") para $k = 3$, la relajación vale $5/2$ con el único óptimo $x = \tfrac12\mathbf 1$, el redondeo da 5, y el independiente máximo es $\{2, 4\}$. El método de garantía 2 que más se le acerca es el redondeo, $5/3$, porque en un ciclo impar la cadena del teorema 7 es una igualdad: todos los vértices valen $\tfrac12$ y entran.

## Código

**`fig1_arboles_cover_k.png` (los árboles de `cover_k`).** Los árboles para $k = 2$ (7 nodos, todos "no") y $k = 3$ (5 nodos, el último "sí"), con la arista en la que ramifica cada nodo y el vértice agregado en cada rama.

**`fig2_soluciones_c5.png` (las soluciones en $C_5$).** Las cuatro soluciones sobre el ciclo: el emparejamiento y su cubrimiento, un cubrimiento óptimo, la relajación con todos los valores en $\tfrac12$ y su redondeo, y el independiente máximo.
