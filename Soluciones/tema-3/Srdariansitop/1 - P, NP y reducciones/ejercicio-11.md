# Pregunta 11: 

Implementa tu algoritmo del ejercicio 4 con el oráculo de fuerza bruta de la §10, y cuenta las llamadas en grafos al azar con $n = 4, 6, 8, 10, 12$. Compara con la cota que demostraste. Busca un grafo que la alcance, o explica por qué no se puede.

---

**El algoritmo del ejercicio 4.** Primero una búsqueda binaria de $\tau(G)$ en $[0, n]$. Después, para $v = 0, \dots, n - 1$, mientras $k > 0$: si el oráculo acepta $(G - v, k - 1)$, $v$ entra en la cobertura, $G \leftarrow G - v$ y $k \leftarrow k - 1$. En el ejercicio 4 se demostró que devuelve una cobertura mínima con a lo sumo

$$n + \lceil \log_2(n + 1) \rceil$$

llamadas al oráculo. Aquí el oráculo es `decide_cover` de la §10: prueba todos los conjuntos de a lo sumo $k$ vértices.

## Llamadas en grafos al azar

Se generaron 150 grafos $G(n, p)$ por cada $n$, con $p \in \{0.15, 0.3, 0.5, 0.7, 0.9\}$ (30 de cada uno). En todos, la salida es una cobertura del tamaño $\tau$ que da una fuerza bruta independiente.

| $n$ | mínimo | promedio | máximo | cota | grafos que la alcanzan |
|---|---|---|---|---|---|
| 4 | 3 | 4.71 | 7 | 7 | 3 |
| 6 | 3 | 7.49 | 9 | 9 | 41 |
| 8 | 4 | 9.65 | 11 | 12 | 0 |
| 10 | 8 | 12.50 | 14 | 14 | 39 |
| 12 | 9 | 14.71 | 16 | 16 | 44 |

Ninguna corrida pasa la cota, que es lo que demuestra el ejercicio 4. La mayor parte de las llamadas viene del recorrido, que se detiene en cuanto $k = 0$ (figura 2, a la derecha).

## Un grafo que alcanza la cota

**Proposición.** Para $n \ge 3$, la estrella con centro en el **último** vértice, $E = \{v(n-1) : 0 \le v \le n - 2\}$, hace exactamente $n + \lceil \log_2(n+1) \rceil$ llamadas.

*Demostración.*

1. *La búsqueda binaria hace $\lceil \log_2(n + 1) \rceil$ llamadas cuando $\tau = 1$.* Con un intervalo de $N$ valores $[\text{lo}, \text{hi}]$, $\text{mid} = \lfloor (\text{lo} + \text{hi})/2 \rfloor$ deja a la izquierda $[\text{lo}, \text{mid}]$, que tiene $\lceil N/2 \rceil$ valores. Mientras $\text{lo} = 0$ y $N \ge 3$, la mitad izquierda tiene al menos 2 valores y contiene a $0$ y a $1$, así que con $\tau = 1$ la búsqueda va a la izquierda. Se llega así a $N = 2$, y una llamada más separa $0$ de $1$. Es el mismo número de llamadas que para $\tau = 0$, que siempre va a la izquierda: $f(N) = 1 + f(\lceil N/2 \rceil)$ con $f(1) = 0$, es decir, $f(N) = \lceil \log_2 N \rceil$. Con $N = n + 1$ son $\lceil \log_2(n+1) \rceil$.
2. *La estrella tiene $\tau = 1$:* el centro $n - 1$ cubre todo, y hay aristas.
3. *El recorrido hace $n$ llamadas.* Para $v < n - 1$, $G - v$ todavía tiene al menos una arista, porque quedan $n - 2 \ge 1$ hojas. Entonces $\tau(G - v) = 1 > 0 = k - 1$, y el oráculo rechaza; $k$ se queda en 1. Al llegar a $v = n - 1$, que es la $n$-ésima llamada del recorrido, $G - (n-1)$ no tiene aristas y el oráculo acepta.
4. El total es $\lceil \log_2(n+1) \rceil + n$. $\blacksquare$

En la medición, las estrellas dan exactamente la cota: 7, 9, 12, 14 y 16 llamadas para $n = 4, 6, 8, 10, 12$, y la cobertura que devuelven es $\{n - 1\}$.

## Por qué con $n = 8$ ningún grafo al azar la alcanzó

Alcanzar la cota exige dos cosas a la vez: que la búsqueda binaria haga $\lceil \log_2(n+1) \rceil$ llamadas y que el recorrido llegue al último vértice. Cuáles $\tau$ cumplen lo primero depende de $n$:

| $n$ | llamadas de la búsqueda para $\tau = 0, 1, \dots, n$ | máximo |
|---|---|---|
| 4 | 3 3 2 2 2 | 3 |
| 6 | 3 3 3 3 3 3 2 | 3 |
| 8 | 4 4 3 3 3 3 3 3 3 | 4 |
| 10 | 4 4 3 4 4 3 4 4 3 3 3 | 4 |
| 12 | 4 4 4 4 4 4 3 4 4 3 4 4 3 | 4 |

Con $n = 8$ (y con $n = 4$) solo $\tau \in \{0, 1\}$ llega al máximo. Con $\tau = 0$ no hay recorrido, porque $k$ ya es 0. Con $\tau = 1$ el grafo es una estrella con centro $c$, más vértices aislados. Si tiene al menos dos aristas, el argumento del paso 3 da $c + 1$ llamadas de recorrido, y la cota exige $c = n - 1$. Si tiene una sola arista $uw$ con $u < w$, el recorrido acepta $u$ y para, con $u + 1 \le n - 1$ llamadas. Así que, para $n = 4$ y $n = 8$, los grafos que alcanzan la cota son **exactamente** las estrellas con centro $n - 1$ y al menos dos hojas: $2^{n-1} - 1 - (n - 1)$ grafos.

- Con $n = 4$ son $2^3 - 1 - 3 = 4$, y la búsqueda exhaustiva sobre los 64 grafos con $n = 4$ encuentra exactamente 4.
- Con $n = 8$ son $2^7 - 8 = 120$ de los $2^{28}$ grafos etiquetados, y $G(8, p)$ con $p \ge 0.15$ casi nunca da una estrella.

Con $n = 6, 10, 12$ hay muchos más valores de $\tau$ que llegan al máximo, y los grafos al azar la alcanzan seguido. En los grafos con $n \le 5$, recorridos todos, ninguno pasa la cota.

**Conclusión.** En todos los grafos medidos las llamadas quedan dentro de $n + \lceil \log_2(n+1) \rceil$, y la estrella con centro en el último vértice la alcanza para todo $n \ge 3$, así que la cota del ejercicio 4 es exacta. Que con $n = 8$ ningún grafo al azar la alcance no es un accidente: para ese $n$ solo la alcanzan las estrellas centradas en el último vértice.

## Código

`extra 11/generate.py` implementa el oráculo de fuerza bruta de la §10 con contador, el algoritmo del ejercicio 4, las mediciones en grafos al azar, la estrella, las llamadas de la búsqueda binaria por $\tau$ y la búsqueda exhaustiva con $n \le 5$. La salida está en `salida.txt`. Las mediciones respaldan las demostraciones, pero no las sustituyen.

**`fig1_llamadas.png` (llamadas y el grafo que alcanza la cota).** Las llamadas de cada grafo al azar por $n$, la cota en rojo y la estrella con centro $n - 1$ como estrella verde, sobre la cota.

**`fig2_desglose.png` (por qué con $n = 8$).** A la izquierda, las llamadas de la búsqueda binaria para cada $\tau$ y cada $n$, en rojo las que llegan al máximo. A la derecha, el promedio de llamadas separado en búsqueda binaria y recorrido, junto a la cota.
