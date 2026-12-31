# Pregunta 4: 

Tienes un oráculo que, dado $(G, k)$, contesta en un paso si $G$ tiene un vertex cover de tamaño a lo sumo $k$. Diseña un algoritmo que **encuentre** un vertex cover mínimo con un número polinomial de llamadas al oráculo y trabajo polinomial fuera de ellas. Demuestra que es correcto y cuenta las llamadas.

---

**Notación.** $G = (V, E)$ con $V = \{0, \dots, n-1\}$, y $\tau(G)$ es el tamaño de una cobertura de vértices mínima. $G - v$ es $G$ sin las aristas que tocan $v$; $v$ se queda como vértice aislado, así que los nombres no cambian y una instancia de $G - v$ se escribe igual que una de $G$. El oráculo $\mathcal O(G, k)$ contesta si $\tau(G) \le k$.

## El algoritmo

```
cobertura-mínima(G):
    lo ← 0, hi ← n                         (V es una cobertura: τ(G) ≤ n)
    mientras lo < hi:                      (búsqueda binaria de τ)
        mid ← ⌊(lo + hi) / 2⌋
        si O(G, mid): hi ← mid  si no: lo ← mid + 1
    k ← lo,  C ← ∅
    para v = 0, 1, ..., n − 1:
        si k = 0: parar
        si O(G − v, k − 1):                (¿hay una cobertura mínima de G que usa v?)
            C ← C ∪ {v},  G ← G − v,  k ← k − 1
    devolver C
```

La idea es la autorreducibilidad: el oráculo no dice **cuál** es la cobertura, pero sí si poner a $v$ en ella todavía permite terminar con el tamaño óptimo. Un vértice que se acepta se compromete y sus aristas desaparecen; uno que se rechaza se deja.

## Correctitud

**Lema 1 (búsqueda binaria).** Al terminar la búsqueda, $k = \tau(G)$.

*Demostración.* $\mathcal O(G, j)$ es monótona en $j$: falsa para $j < \tau(G)$ y verdadera para $j \ge \tau(G)$. Se mantiene el invariante $\text{lo} \le \tau(G) \le \text{hi}$: vale al principio porque $0 \le \tau(G) \le n$; si $\mathcal O(G, \text{mid})$ es verdadera, $\tau(G) \le \text{mid}$ y se pone $\text{hi} = \text{mid}$; si es falsa, $\tau(G) > \text{mid}$ y se pone $\text{lo} = \text{mid} + 1$. El intervalo se achica en cada vuelta, y termina con $\text{lo} = \text{hi} = \tau(G)$. $\square$

Llamamos $G_t$, $k_t$ y $C_t$ al grafo, al valor de $k$ y al conjunto $C$ al empezar la vuelta del vértice $t$.

**Lema 2 (invariante).** En toda vuelta, $k_t = \tau(G_t)$, y $C_t \cup D$ es una cobertura de $G$ para toda cobertura $D$ de $G_t$, con $|C_t| + k_t = \tau(G)$.

*Demostración.* Al principio $G_0 = G$, $C_0 = \varnothing$ y $k_0 = \tau(G)$ por el Lema 1. Supongamos que vale al empezar la vuelta de $v$.

1. *Si el oráculo rechaza*, nada cambia y el invariante sigue valiendo.
2. *Si acepta*, $\tau(G_t - v) \le k_t - 1$. Por otro lado, $\tau(G_t - v) \ge \tau(G_t) - 1$: si $D'$ cubre $G_t - v$, entonces $D' \cup \{v\}$ cubre $G_t$, porque las únicas aristas de $G_t$ que no están en $G_t - v$ tocan $v$. Así que $\tau(G_t - v) = k_t - 1 = k_{t+1}$.
3. Si $D$ cubre $G_{t+1} = G_t - v$, entonces $D \cup \{v\}$ cubre $G_t$ (paso 2), y por la hipótesis $C_t \cup D \cup \{v\} = C_{t+1} \cup D$ cubre $G$.
4. $|C_{t+1}| + k_{t+1} = |C_t| + 1 + k_t - 1 = \tau(G)$. $\square$

**Lema 3 (al final no queda nada por cubrir).** Sea $G_f$ el grafo al terminar el recorrido. Entonces $G_f$ no tiene aristas.

*Demostración.*

1. Si el recorrido paró porque $k = 0$, entonces $\tau(G_f) = 0$ por el Lema 2: $G_f$ no tiene aristas.
2. Si recorrió los $n$ vértices, supongamos que $G_f$ tiene una arista. Sea $D$ una cobertura mínima de $G_f$, $|D| = k_f \ge 1$, y sea $w \in D$.
3. Sea $t$ la vuelta en que se probó $w$, y $S$ el conjunto de vértices aceptados **después** de $t$. Si $w$ hubiera sido aceptado, no tendría aristas en $G_f$ y $D \setminus \{w\}$ también cubriría $G_f$, contra la minimalidad de $D$. Así que $w$ fue rechazado, $G_f = G_t - S$, y $|S| = k_t - k_f$.
4. $D \cup S$ cubre $G_t$: una arista de $G_t$ que toca $S$ está cubierta por $S$, y una que no toca $S$ está en $G_f$ y la cubre $D$. Tiene a lo sumo $k_f + (k_t - k_f) = k_t$ vértices, y contiene a $w$.
5. Entonces $(D \cup S) \setminus \{w\}$ cubre $G_t - w$ con a lo sumo $k_t - 1$ vértices, y el oráculo tendría que haber aceptado $(G_t - w, k_t - 1)$. Contradicción. $\square$

**Teorema.** El algoritmo devuelve una cobertura de vértices mínima de $G$.

*Demostración.* Por el Lema 3, $G_f$ no tiene aristas, así que $D = \varnothing$ lo cubre, y por el Lema 2, $C_f = C_f \cup \varnothing$ cubre $G$. Por el Lema 2, $|C_f| = \tau(G) - k_f = \tau(G) - \tau(G_f) = \tau(G) - 0$. Es una cobertura de tamaño $\tau(G)$, es decir, mínima. $\blacksquare$

## Llamadas y costo

- *Búsqueda binaria:* el intervalo $[\text{lo}, \text{hi}]$ empieza con $n + 1$ valores y cada llamada lo deja con a lo sumo $\lceil \cdot / 2 \rceil$ de ellos: a lo sumo $\lceil \log_2 (n + 1) \rceil$ llamadas.
- *Recorrido:* una llamada por vértice, a lo sumo $n$.
- *Total:* a lo sumo $n + \lceil \log_2(n + 1) \rceil$ llamadas, $O(n)$.
- *Fuera del oráculo:* armar $G - v$ cuesta $O(n + m)$ por llamada, y cada instancia que se le pasa al oráculo no es más grande que la entrada: $O(n(n + m))$ de trabajo en total, polinomial.

La búsqueda binaria se puede cambiar por una lineal, $\mathcal O(G, 0), \mathcal O(G, 1), \dots$, con hasta $n + 1$ llamadas: sigue siendo polinomial.

**Ejemplo.** El grafo de la figura tiene las aristas $01, 12, 23, 34, 13, 45$. La búsqueda binaria hace 3 llamadas y da $\tau = 3$. El recorrido:

| $v$ | $k$ | ¿$\tau(G - v) \le k - 1$? | |
|---|---|---|---|
| 0 | 3 | no | 0 queda fuera |
| 1 | 3 | sí | 1 entra |
| 2 | 2 | sí | 2 entra |
| 3 | 1 | no | 3 queda fuera |
| 4 | 1 | sí | 4 entra; $k = 0$, para |

La salida es $C = \{1, 2, 4\}$, de tamaño $\tau = 3$, con 8 llamadas: justo la cota $6 + \lceil \log_2 7 \rceil = 9$ menos la del vértice 5, que no hizo falta.

**Comprobación.** Con un oráculo de fuerza bruta que cuenta sus llamadas, en los 1 100 grafos etiquetados con $n \le 5$ y en 360 grafos al azar con $n$ de 6 a 14: todas las salidas cubren el grafo y tienen el tamaño $\tau$ que da una fuerza bruta independiente, y ninguna corrida pasa de $n + \lceil \log_2(n+1) \rceil$ llamadas. La cota se alcanza: el máximo medido es 8 con $n = 5$, 14 con $n = 10$ y 18 con $n = 14$, iguales a la cota.

**Conclusión.** Primero se halla $\tau$ con búsqueda binaria, y después cada vértice se prueba una vez: entra si $\tau(G - v) \le k - 1$. El invariante $k = \tau(G_t)$ y el argumento de intercambio del Lema 3 prueban que la salida es una cobertura mínima. Son a lo sumo $n + \lceil \log_2(n+1) \rceil$ llamadas al oráculo y $O(n(n + m))$ de trabajo fuera de él.

## Código

`extra 04/generate.py` implementa el oráculo de fuerza bruta con un contador de llamadas, el algoritmo y una fuerza bruta independiente para $\tau$, y los compara en todos los grafos con $n \le 5$ y en grafos al azar hasta $n = 14$. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_traza.png` (el ejemplo).** Cada panel es una llamada del recorrido: el vértice probado con borde rojo, los ya elegidos en naranja, y en gris las aristas que ya están cubiertas. El último panel muestra la cobertura $\{1, 2, 4\}$.

**`fig2_llamadas.png` (llamadas y costo).** El máximo y el promedio de llamadas por $n$, junto a la cota $n + \lceil \log_2(n + 1) \rceil$ y a los $2^n$ subconjuntos que miraría una búsqueda exhaustiva, en escala logarítmica.
