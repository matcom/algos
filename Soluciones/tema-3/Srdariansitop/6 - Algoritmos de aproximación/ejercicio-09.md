# Pregunta 9: 

En k-center, quita la desigualdad triangular: las distancias siguen siendo simétricas y positivas entre puntos distintos, pero nada más. Señala el paso de la demostración del teorema 6 que deja de valer. Después demuestra que, si P ≠ NP, no hay algoritmo polinomial de razón $\alpha$ para **ninguna** constante $\alpha \ge 1$.

---

## El paso que deja de valer

La demostración del teorema 6 tiene dos partes.

1. **Construir el certificado.** Si $q$ es el punto que realiza el radio $r$, los $k + 1$ puntos $c_1, \dots, c_k, q$ están a distancia al menos $r$ dos a dos. Esta parte **sigue valiendo** sin la desigualdad triangular. Solo usa que la distancia de $q$ al conjunto de centros no sube cuando el conjunto crece, y que cada $c_i$ era el más lejano en el momento en que se eligió. Las dos cosas son propiedades de un mínimo y de un máximo, no de la métrica.
2. **Comparar con el óptimo.** Dos de esos $k + 1$ puntos, $x$ e $y$, comparten centro óptimo $c^*$, y entonces
$$r \le d(x, y) \le d(x, c^*) + d(c^*, y) \le 2\,\mathrm{OPT}.$$
La segunda desigualdad **es** la desigualdad triangular, y este es el paso que se cae. Sin ella, que $x$ e $y$ estén cerca de $c^*$ no dice nada de $d(x, y)$, y el certificado ya no acota el óptimo.

**Ejemplo.** Tomemos tres puntos $a, b, c$ con $d(a, b) = d(b, c) = 1$ y $d(a, c) = D > 2$, y $k = 1$.

- El más lejano empieza en $a$ y termina, porque $k = 1$. Su radio es $d(a, c) = D$.
- El óptimo pone el centro en $b$, con radio 1.

La razón es $D$, tan grande como se quiera. Aquí $a$ y $c$ comparten el centro óptimo $b$, pero $d(a, c) = D$ no está acotada por $d(a, b) + d(b, c) = 2$. El certificado de $k + 1 = 2$ puntos lejanos, $a$ y $c$, existe, pero no prueba que el óptimo sea grande.

## No hay razón constante

**Teorema A.** Si P ≠ NP, para ninguna constante $\alpha \ge 1$ hay un algoritmo polinomial de razón $\alpha$ para k-center con distancias simétricas y positivas, sin desigualdad triangular.

**Demostración.** Usamos la reducción del teorema 7 desde **conjunto dominante**, que es NP-completo, cambiando la distancia 2 por una distancia $D$ más grande que $\alpha$. Fijamos $D = \lfloor \alpha \rfloor + 1$, que cumple $D > \alpha$ y es una constante.

Dada una instancia $(G, k)$ de conjunto dominante, con $G = (V, E)$ y $1 \le k \le |V|$, los puntos son los vértices, y las distancias son

$$d(u, v) = \begin{cases} 0 & u = v, \\ 1 & \{u, v\} \in E, \\ D & u \ne v,\ \{u, v\} \notin E. \end{cases}$$

Es simétrica y positiva entre puntos distintos, que es todo lo que se exige. Se construye en tiempo $O(|V|^2)$. En general no cumple la desigualdad triangular, porque $D > 1 + 1$ en cuanto $D \ge 3$, pero eso ya no se pide.

Sea $\mathrm{OPT}$ el radio óptimo con $k$ centros. Cada punto está a distancia 0, 1 o $D$ de su centro más cercano, así que $\mathrm{OPT} \in \{0, 1, D\}$. Vale 0 solo si $k = |V|$, que es un caso trivial: todo $V$ es dominante.

- **Si $G$ tiene un conjunto dominante de tamaño a lo sumo $k$,** lo completamos con vértices cualesquiera hasta tener $k$ centros. Todo vértice es centro o vecino de un centro, así que está a distancia a lo sumo 1, y $\mathrm{OPT} \le 1$.
- **Si no lo tiene,** cualquier elección de $k$ centros deja algún vértice que no es centro ni vecino de un centro. Ese vértice está a distancia $D$ de todos los centros, y $\mathrm{OPT} = D$.

Supongamos ahora que $A$ es un algoritmo polinomial de razón $\alpha$. En el primer caso, $A$ devuelve un radio a lo sumo $\alpha \cdot \mathrm{OPT} \le \alpha < D$. Como los radios posibles son 0, 1 y $D$, el radio que devuelve es a lo sumo 1. En el segundo caso, todo radio vale $D$. Por lo tanto, $G$ tiene un conjunto dominante de tamaño a lo sumo $k$ si y solo si el radio que devuelve $A$ es menor que $D$. Eso decide conjunto dominante en tiempo polinomial, y daría P = NP. $\blacksquare$

**Qué cambió respecto al teorema 7.** En el caso métrico, la desigualdad triangular obliga a que $D \le 1 + 1 = 2$, y el hueco entre las instancias "sí" y "no" es como mucho de 1 a 2. Por eso el resultado del capítulo es "no hay $2 - \varepsilon$". Sin la desigualdad triangular, $D$ es libre, el hueco se abre tanto como se quiera, y ninguna constante sirve. Lo mismo pasa con el TSP sin desigualdad triangular.

## Comprobación con código

`extra 09/generate.py` usa versiones de `mas_lejano`, `radio` y `radio_optimo` con una matriz de distancias en lugar de `math.dist`, y hace tres comprobaciones.

- **El certificado.** En 1000 matrices simétricas al azar, con pesos de 1 a 100, de las cuales 898 violan la desigualdad triangular, los $k$ centros y el punto $q$ están a distancia al menos $r$ dos a dos en todas. Sin embargo, el más lejano supera $2\,\mathrm{OPT}$ en 117 de ellas.
- **La reducción.** Para $D = 3, 10, 100$, en 300 grafos al azar por cada $D$, se compara el óptimo calculado por fuerza bruta con una búsqueda exhaustiva de conjunto dominante. El óptimo vale 1 si hay dominante y $D$ si no, sin ningún fallo. En las instancias "sí", el más lejano llega a razón $D$: 3, 10 y 100.
- **El camino $a - b - c$.** Con $k = 1$, el más lejano tiene radio $D$ y el óptimo 1, así que la razón es exactamente $D$.

**Conclusión.** El paso que se cae es $d(x, y) \le d(x, c^*) + d(c^*, y)$, que es lo que convierte los $k + 1$ puntos lejanos en una cota del óptimo. Esos puntos se siguen construyendo, pero ya no prueban nada. Sin la desigualdad triangular, la reducción desde conjunto dominante con distancias 1 y $D > \alpha$ deja el óptimo en 1 o en $D$. Un algoritmo de razón $\alpha$ distinguiría los dos casos, así que no existe para ninguna constante $\alpha$, salvo que P = NP. El experimento respalda la demostración, pero no la sustituye.

## Código

**`fig1_camino.png` (el paso que se cae).** Los tres puntos $a, b, c$ con $d(a, b) = d(b, c) = 1$ y $d(a, c) = D$. A la izquierda, el más lejano, que empieza en $a$ y tiene radio $D$. A la derecha, el óptimo, con centro $b$ y radio 1.
