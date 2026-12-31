# Pregunta 5: 

En **empaquetamiento en cajas** hay objetos de tamaños enteros $s_1, \dots, s_n$ y cajas de capacidad $C$, y se busca usar el menor número de cajas. (a) Demuestra que es fuertemente NP-duro con una reducción desde 3-PARTICIÓN. (b) La regla **Next Fit** mete cada objeto en la caja abierta si cabe, y si no, cierra esa caja y abre otra. Demuestra que usa a lo sumo $2\,\mathrm{OPT}$ cajas. (c) Con el ejercicio 4 del capítulo 21, explica la fila de empaquetamiento de la figura 93: qué casillas están tachadas y por qué.

---

## (a) Empaquetamiento es fuertemente NP-duro

**Teorema A.** Empaquetamiento en cajas es fuertemente NP-duro, incluso en su versión de decisión "¿caben los objetos en $k$ cajas?".

**Demostración.** Partimos de una instancia de 3-PARTICIÓN: enteros $a_1, \dots, a_{3q}$ y una meta $B$, con $B/4 < a_i < B/2$ y $\sum_i a_i = qB$. Construimos la instancia de empaquetamiento con objetos de tamaños $s_i = a_i$, capacidad $C = B$ y $k = q$ cajas. Es la misma construcción que la del teorema 4 para el makespan, con cajas en lugar de máquinas.

- *Si hay una 3-partición,* cada trío suma $B$ y llena una caja. Bastan $q$ cajas.
- *Si los objetos caben en $q$ cajas,* el volumen total es $qB$ y cada caja admite a lo sumo $B$, así que cada una carga exactamente $B$. Los contenidos de las cajas son grupos que suman $B$. Por las cotas $B/4 < a_i < B/2$, cada grupo tiene exactamente tres números, aunque la definición de 3-PARTICIÓN ya solo pide grupos de suma $B$. Es una 3-partición.

La construcción copia los números: el mayor número de la instancia nueva es $\max(\max_i a_i, B, q)$, y $B \le 4\max_i a_i$. Si los números de la instancia de 3-PARTICIÓN son polinomiales en su tamaño, también lo son los de la nueva. Como 3-PARTICIÓN restringido a números polinomiales es NP-completo (Garey y Johnson), empaquetamiento restringido a números polinomiales es NP-duro. La versión de optimización también lo es, porque el óptimo responde la pregunta. $\blacksquare$

`extra 05/generate.py` comprueba la equivalencia en 200 instancias de 3-PARTICIÓN, con $q$ de 2 a 4. "Hay 3-partición", por fuerza bruta, coincide con "caben en $q$ cajas de capacidad $B$", por vuelta atrás, en las 200. El ejemplo del capítulo, $6, 6, 7, 7, 7, 7$ con $B = 20$, cabe en 2 cajas.

## (b) Next Fit usa a lo sumo $2\,\mathrm{OPT}$ cajas

**Teorema B.** Si Next Fit usa $N$ cajas, entonces $N \le 2\lceil S/C \rceil - 1 \le 2\,\mathrm{OPT} - 1$, donde $S = \sum_i s_i$. Suponemos, como siempre, que cada objeto cabe solo: $s_i \le C$.

**Demostración.** Sean $c_1, \dots, c_N$ las cargas finales de las cajas, en el orden en que se abrieron. Next Fit abre la caja $j + 1$ solo cuando el objeto $x$ que llega no cabe en la caja $j$, es decir, cuando $c_j + x > C$. Ese $x$ es el primer objeto de la caja $j + 1$, así que $x \le c_{j+1}$, y entonces

$$c_j + c_{j+1} > C \qquad (1 \le j < N).$$

Si $N = 2k$ o $N = 2k + 1$, agrupamos las cajas en los pares disjuntos $(1, 2), (3, 4), \dots, (2k-1, 2k)$. Cada par suma más que $C$, así que $S \ge \sum_j c_j > kC$, y por tanto $\lceil S/C \rceil \ge k + 1$. Entonces $N \le 2k + 1 \le 2\lceil S/C \rceil - 1$.

Por último, toda solución necesita al menos $S/C$ cajas, porque cada una carga a lo sumo $C$. Así que $\mathrm{OPT} \ge \lceil S/C \rceil$, y $N \le 2\,\mathrm{OPT} - 1 < 2\,\mathrm{OPT}$. $\blacksquare$

Es la técnica del capítulo 21: comparar contra una cota calculable del óptimo, aquí el volumen $\lceil S/C \rceil$.

**La constante 2 es justa.** Con $C = 100$ y la sucesión $50, 1, 50, 1, \dots$ de $m$ pares, cada caja de Next Fit recibe un 50 y un 1. El siguiente 50 ya no entra, porque $51 + 50 > 100$, así que Next Fit usa $m$ cajas. El óptimo junta los 50 de dos en dos y pone todos los unos en una caja: con $m$ par y $m \le 100$, son $m/2 + 1$ cajas, que coincide con la cota de volumen $\lceil 51m/100 \rceil$ y por tanto es óptimo.

| $m$ | 4 | 8 | 16 | 32 | 64 |
|---|---|---|---|---|---|
| Next Fit | 4 | 8 | 16 | 32 | 64 |
| OPT | 3 | 5 | 9 | 17 | 33 |
| razón | 1.333 | 1.600 | 1.778 | 1.882 | 1.939 |

La razón $2m/(m + 2)$ tiende a 2. En 500 instancias aleatorias, la cota $N \le 2\lceil S/C \rceil - 1 \le 2\,\mathrm{OPT} - 1$ se cumplió siempre, con peor razón 1.75.

## (c) La fila de empaquetamiento en la figura 93

La fila marca "razón cte." como la mejor garantía, y tacha **exacto**, **FPTAS** y **PTAS**. Cada casilla tachada tiene su motivo:

1. **Exacto en tiempo polinomial: tachado.** Por (a), el problema es NP-duro. Un algoritmo exacto polinomial daría P = NP.
2. **FPTAS: tachado, por el corolario 6.** El problema es fuertemente NP-duro por (a). El objetivo, el número de cajas, es entero, y está acotado por un polinomio: $\mathrm{OPT} \le n$, porque una caja por objeto siempre sirve. Si P ≠ NP no hay FPTAS. Esta casilla ya queda tachada por la de PTAS, pero (a) da una razón independiente y es el argumento del capítulo.
3. **PTAS: tachado, por el ejercicio 4 del capítulo 21.** Escalando PARTICIÓN, las instancias "sí" caben en 2 cajas y las "no" necesitan al menos 3, de modo que ningún algoritmo polinomial tiene razón menor que $3/2$ si P ≠ NP. Un PTAS con $\varepsilon = 1/4$ tendría razón $5/4 < 3/2$. Es el mismo argumento de brecha que el ejercicio 4 de esta clase usa para la coloración: la dificultad vive en un óptimo pequeño, 2 contra 3.
4. **Razón constante: lograda.** Next Fit da razón 2, por (b).

Así, la primera casilla sin tachar es "razón cte.", y el punto está ahí: la clase es la mejor posible si P ≠ NP. El valor exacto no lo es: Next Fit da 2, y la imposibilidad publicada es $3/2$.

**Nota sobre lo que la fila no dice.** La brecha de $3/2$ usa instancias con $\mathrm{OPT} = 2$. Para instancias con óptimo grande sí hay esquemas: Fernandez de la Vega y Lueker dieron un algoritmo que usa $(1 + \varepsilon)\,\mathrm{OPT} + 1$ cajas ("Bin packing can be solved within $1 + \varepsilon$ in linear time", *Combinatorica* 1(4), 1981). Es un **PTAS asintótico**, no un PTAS: el "$+1$" es justo lo que evita contradecir la brecha entre 2 y 3.

**Conclusión.** (a) Con capacidad $B$ y $q$ cajas, 3-PARTICIÓN se reduce a empaquetamiento sin agrandar los números, así que empaquetamiento es fuertemente NP-duro. (b) En Next Fit, cada dos cajas consecutivas cargan más de $C$, así que $N \le 2\lceil S/C\rceil - 1 \le 2\,\mathrm{OPT} - 1$, y la familia $50, 1, 50, 1, \dots$ muestra que el 2 es justo. (c) En la fila de la figura 93, lo exacto queda tachado por ser NP-duro; el FPTAS, por el corolario 6, con $\mathrm{OPT} \le n$; y el PTAS, por la brecha de $3/2$ entre 2 y 3 cajas. Queda la razón constante, que Next Fit alcanza. Los experimentos respaldan las demostraciones, pero no las sustituyen.

## Código

**`fig1_next_fit.png` (Next Fit).** Los objetos $50, 1, 50, 1, \dots$ con $m = 4$. Next Fit usa 4 cajas medio vacías, y el óptimo usa 3: dos con pares de 50 y una con los unos.
