# Pregunta 10: 

Implementa la composición 3-SAT → ciclo hamiltoniano dirigido → no dirigido → TSP. Mide cuántas ciudades y distancias produce para $n$ variables y $k$ cláusulas, y escribe la fórmula exacta. Para fórmulas con $n = 3$ y $k = 1$, ¿puede la tabla de Held-Karp del capítulo 11 decidir la instancia de TSP en tu máquina? Estima cuánta memoria haría falta.

---

**Notación.** $\varphi$ es una fórmula de 3-SAT con $n$ variables y $k$ cláusulas, cada una con tres variables distintas. Los tres eslabones son:

1. la §3, 3-SAT → ciclo hamiltoniano dirigido $G_d = (V_d, A_d)$;
2. la §6, el triplicado, $G_d$ → ciclo hamiltoniano no dirigido $G_u$;
3. la §7, $G_u$ → TSP con distancia 1 en las aristas de $G_u$, 2 en los demás pares, y presupuesto igual al número de ciudades.

## La composición

Cada eslabón es una reducción polinomial correcta (teoremas 1, 3 y el de la §7), y la composición de reducciones polinomiales es una reducción polinomial. $\varphi$ es satisfacible si y solo si la instancia de TSP tiene un tour de costo a lo sumo $N$. `extra 10/generate.py` implementa las tres funciones y su composición `componer`:

- `a_hamiltoniano`: filas de $3k + 3$ vértices por variable, los vértices $s$ y $t$, y un vértice por cláusula;
- `triplica`: cada $v$ se vuelve $3v, 3v + 1, 3v + 2$, y cada arco $u \to v$ se vuelve la arista $\{3u + 2, 3v\}$;
- `a_tsp`: la matriz de distancias 1/2.

## Fórmula exacta del tamaño

**Proposición.** Para $n$ variables y $k$ cláusulas:

$$|V_d| = n(3k + 3) + k + 2, \qquad |A_d| = 6nk + 8n + 6k + 1,$$
$$N = 3|V_d| = 3n(3k + 3) + 3k + 6 \ \text{ciudades}, \qquad \binom{N}{2} \ \text{distancias},$$

de las cuales $|E_u| = 2|V_d| + |A_d|$ valen 1 y el resto vale 2.

*Demostración.* Se cuenta cada parte.

- **Vértices:** $n$ filas de $3k + 3$, más $s$, $t$ y las $k$ cláusulas.
- **Arcos:**
  - dentro de cada fila, ida y vuelta entre posiciones consecutivas: $2(3k + 2)$ por fila, que dan $6nk + 4n$;
  - $s$ a los dos extremos de la fila 1: 2;
  - 4 entre cada par de filas consecutivas: $4(n - 1)$;
  - los extremos de la fila $n$ a $t$: 2;
  - $t \to s$: 1;
  - 2 por cada literal: $6k$.

  En total, $6nk + 4n + 2 + 4n - 4 + 2 + 1 + 6k = 6nk + 8n + 6k + 1$.
- **El triplicado** da 3 vértices por vértice, 2 aristas internas por vértice y 1 arista por arco.
- **TSP** tiene una distancia por par de ciudades. $\square$

El script construye las instancias con $n = 3, \dots, 7$ y $k = 1, \dots, 6$, y los tamaños medidos coinciden con la fórmula en todas. Algunos valores:

| $n$ | $k$ | $\lvert V_d\rvert$ | $\lvert A_d\rvert$ | ciudades | distancias | de valor 1 |
|---|---|---|---|---|---|---|
| 3 | 1 | 21 | 49 | 63 | 1953 | 91 |
| 3 | 2 | 31 | 73 | 93 | 4278 | 135 |
| 5 | 5 | 97 | 221 | 291 | 42195 | 415 |
| 10 | 40 | 1272 | 2721 | 3816 | 7279020 | 5265 |

Las ciudades son $\Theta(nk)$, y las distancias $\Theta(n^2k^2)$: la composición es polinomial, cuadrática en el tamaño de $\varphi$.

## Comprobación de los eslabones

- **3-SAT → dirigido:** en 60 fórmulas chicas, incluidas insatisfacibles, la existencia de ciclo hamiltoniano, buscada por backtracking, coincide con la satisfacibilidad en todas.
- **Dirigido → no dirigido:** en 150 grafos dirigidos de 2 a 7 vértices, el ciclo dirigido existe si y solo si existe en el grafo triplicado, sin diferencias.
- **No dirigido → TSP:** en 150 grafos de 3 a 9 vértices, Held-Karp encuentra un tour de costo $\le N$ si y solo si hay ciclo hamiltoniano, sin diferencias.
- **La composición entera:** se probaron tres fórmulas con $n = 3$, $k = 1$ (63 ciudades) y una insatisfacible con $n = 2$, $k = 4$. Como un tour de costo $N$ usa solo distancias 1, se decide buscando un ciclo hamiltoniano entre las aristas de costo 1. El backtracking poda los vértices con menos de dos vecinos disponibles y fuerza los de grado 2. Hubo 0 diferencias en 4.

## ¿Puede Held-Karp decidirla?

Held-Karp (capítulo 11) guarda $C(S, v)$ para cada conjunto $S \subseteq \{1, \dots, N - 1\}$ y cada $v \in S$: son $(N - 1)\,2^{N-2}$ entradas, y se hacen unas $N^2 2^N$ operaciones. El script mide la tabla real para $N = 8, \dots, 15$, y tiene exactamente ese número de entradas. Con $N = 15$ tarda 0.23 s.

Para $n = 3$, $k = 1$ hay $N = 63$ ciudades:

- **Entradas:** $62 \cdot 2^{61} \approx 1.43 \cdot 10^{20}$.
- **Memoria:** con 8 bytes por entrada son $1.14 \cdot 10^{21}$ bytes, unos **1.1 zettabytes**. Aunque fuera 1 bit por entrada, harían falta $1.79 \cdot 10^{19}$ bytes.
- **Esta máquina** tiene 15.7 GiB ($1.69 \cdot 10^{10}$ bytes). La tabla es $6.8 \cdot 10^{10}$ veces más grande. La mayor instancia cuya tabla de 8 bytes por entrada cabe es de **28 ciudades**.
- **Tiempo:** unas $3.7 \cdot 10^{22}$ operaciones, que a $10^9$ por segundo son $1.2 \cdot 10^{6}$ años.

**No, Held-Karp no puede decidirla.** Una fórmula con 3 variables y 1 cláusula, que se resuelve a mano probando sus asignaciones, se vuelve una instancia de TSP que ningún computador puede resolver con la tabla del capítulo 11.

**Conclusión.** La composición da $N = 3(n(3k + 3) + k + 2)$ ciudades y $\binom{N}{2}$ distancias, de las cuales $2|V_d| + |A_d|$ valen 1. Es polinomial, como debe ser una reducción. Pero "polinomial" no significa "chica": para $n = 3$, $k = 1$ salen 63 ciudades, y Held-Karp necesitaría alrededor de 1.1 zettabytes. Las reducciones sirven para probar dureza, no para resolver: traducir una fórmula a TSP y resolver el TSP es muchísimo peor que resolver la fórmula directamente.

## Código

`extra 10/generate.py` implementa las tres reducciones y su composición. Compara los tamaños con la fórmula, comprueba cada eslabón y la composición entera, y mide Held-Karp en esta máquina para extrapolar su memoria. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_ciudades.png` (fórmula exacta del tamaño).** Ciudades de la instancia de TSP en función de $k$ para $n = 3, 5, 7$: rectas, como dice la fórmula.

**`fig2_memoria.png` (¿puede Held-Karp decidirla?).** Bytes de la tabla de Held-Karp en escala logarítmica, con las entradas medidas para $N \le 15$, la memoria de esta máquina y la instancia de 63 ciudades.
