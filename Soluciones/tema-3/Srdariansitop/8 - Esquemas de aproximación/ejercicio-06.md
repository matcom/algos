# Pregunta 6: 

★ Construye un FPTAS para el makespan con $m$ fijo. Primero escribe una tabla exacta que, tarea por tarea, guarde el conjunto de vectores de cargas alcanzables, y acota su tamaño en función de $n$, $m$ y $T = \sum t_j$. Después redondea las duraciones con un paso proporcional a $\varepsilon\,T/(mn)$, y demuestra que el makespan real de la asignación que sale es a lo sumo $(1 + \varepsilon)\,\mathrm{OPT}$. Cuenta el tiempo como un polinomio en $n$ y $1/\varepsilon$ cuyo grado depende de $m$. ¿Es eso compatible con el teorema 4?

---

Notación: hay $n$ tareas de duraciones enteras positivas $t_1, \dots, t_n$, $m$ máquinas iguales y $T = \sum_j t_j$. Una asignación se resume en su **vector de cargas** $(c_1, \dots, c_m)$, y su makespan es $\max_i c_i$.

## La tabla exacta de vectores de cargas

Sea $\mathcal{C}_k$ el conjunto de vectores de cargas que se pueden obtener asignando las tareas $1, \dots, k$:

$$\mathcal{C}_0 = \{(0, \dots, 0)\}, \qquad \mathcal{C}_k = \{\, c + t_k e_i \;:\; c \in \mathcal{C}_{k-1},\ 1 \le i \le m \,\},$$

donde $e_i$ es el vector con un 1 en la coordenada $i$. El makespan óptimo es $\min_{c \in \mathcal{C}_n} \max_i c_i$. Para recuperar la asignación, cada vector guarda de qué vector de la capa anterior vino y a qué máquina fue la tarea.

**Lema A (corrección).** $\mathcal{C}_k$ es exactamente el conjunto de vectores de cargas de las asignaciones de las $k$ primeras tareas.

**Demostración.** Por inducción en $k$. Toda asignación de las $k$ primeras tareas es una asignación de las $k - 1$ primeras más una máquina $i$ para la tarea $k$, y su vector es el anterior más $t_k e_i$. Recíprocamente, cada elemento de $\mathcal{C}_k$ se construye así. $\square$

**Lema B (tamaño).** $|\mathcal{C}_k| \le (T + 1)^{m-1}$, y la tabla se llena en tiempo $O(n\,m\,(T+1)^{m-1})$, con un diccionario de vectores para no repetirlos.

**Demostración.** En $\mathcal{C}_k$, cada coordenada es un entero de $[0, T]$, y las coordenadas suman exactamente $t_1 + \dots + t_k$. Así, las $m - 1$ primeras determinan la última, y hay a lo sumo $(T+1)^{m-1}$ vectores distintos. Cada capa se obtiene probando $m$ máquinas para cada vector de la capa anterior, y hay $n$ capas. $\square$

Como las máquinas son iguales, se puede guardar cada vector **ordenado**: dos vectores que difieren en una permutación tienen el mismo makespan y las mismas continuaciones. Eso divide el número de estados por hasta $m!$, sin cambiar la cota en orden. También vale $|\mathcal{C}_k| \le m^k$, así que la tabla nunca es peor que la fuerza bruta.

Esta tabla es **pseudopolinomial**: el factor $T^{m-1}$ es polinomial en el valor de los números, no en sus bits. Es la tabla de §8 del capítulo.

## El redondeo

Con un paso $\mu = \dfrac{\varepsilon T}{m n}$, redondeamos $t'_j = \lfloor t_j/\mu \rfloor$. Llenamos la tabla exacta con las $t'_j$, tomamos la asignación $A$ de menor makespan redondeado, y devolvemos $A$, evaluada con las duraciones reales.

**Teorema C.** El makespan real de $A$ es a lo sumo $(1 + \varepsilon)\,\mathrm{OPT}$.

**Demostración.** Usamos dos hechos del redondeo, como en el teorema 1:

$$t_j - \mu < \mu\, t'_j \le t_j.$$

Escribimos $L(B)$ y $L'(B)$ para el makespan de una asignación $B$ con las duraciones reales y con las redondeadas. Sea $A^*$ una asignación óptima para las reales, con $L(A^*) = \mathrm{OPT}$.

1. *Real contra redondeado en $A$.* En cada máquina $i$, con $n_i$ tareas, la carga real es $\sum_{j \in i} t_j < \sum_{j \in i} \mu(t'_j + 1) = \mu\, c'_i + n_i \mu \le \mu\, L'(A) + n\mu$. Entonces $L(A) \le \mu\, L'(A) + n\mu$.
2. *$A$ es óptima para las redondeadas:* $L'(A) \le L'(A^*)$, porque la tabla es exacta, por el lema A.
3. *Redondeado contra real en $A^*$:* $\mu\, L'(A^*) \le L(A^*) = \mathrm{OPT}$, porque $\mu\, t'_j \le t_j$ en cada tarea.

Encadenando,

$$L(A) \;\le\; \mu\, L'(A^*) + n\mu \;\le\; \mathrm{OPT} + n\mu \;=\; \mathrm{OPT} + \frac{\varepsilon T}{m}.$$

Falta la cota del óptimo: $\mathrm{OPT} \ge T/m$, porque alguna máquina carga al menos el promedio. Con eso, $L(A) \le \mathrm{OPT} + \varepsilon\,\mathrm{OPT} = (1 + \varepsilon)\,\mathrm{OPT}$. $\blacksquare$

El paso tiene que ser proporcional a $T/(mn)$ por la misma razón que en la mochila. El error acumulado es $n\mu$, porque cada tarea pierde menos de un paso, y se compara contra una cota calculable del óptimo, aquí $T/m$ en lugar de $v_{\max}$.

## El tiempo

**Teorema D.** El algoritmo corre en tiempo $O\bigl(n\,m\,(mn/\varepsilon + 1)^{m-1}\bigr)$. Para $m$ fijo, es un polinomio en $n$ y $1/\varepsilon$ de grado $m$ en $n$ y $m - 1$ en $1/\varepsilon$: un FPTAS.

**Demostración.** La suma de las duraciones redondeadas es

$$T' = \sum_j t'_j \le \sum_j \frac{t_j}{\mu} = \frac{T}{\mu} = \frac{mn}{\varepsilon}.$$

Por el lema B aplicado a las $t'_j$, cada capa tiene a lo sumo $(T' + 1)^{m-1} \le (mn/\varepsilon + 1)^{m-1}$ vectores, y llenar la tabla cuesta $O(n\,m\,(T'+1)^{m-1})$. El redondeo, la reconstrucción y la evaluación real son $O(nm)$. Para $m$ constante, $(mn/\varepsilon + 1)^{m-1} = O((n/\varepsilon)^{m-1})$, y el total es $O(n^m/\varepsilon^{m-1})$. $\blacksquare$

## ¿Es compatible con el teorema 4?

Sí. El teorema 4 dice que el makespan es fuertemente NP-duro **cuando $m$ es parte de la entrada**, y, con el corolario 6, que entonces no hay un FPTAS cuyo tiempo sea polinomial en $n$, en $1/\varepsilon$ **y en $m$**, si P ≠ NP. El algoritmo de este ejercicio tiene tiempo $(mn/\varepsilon)^{m-1}$: $m$ está en el **exponente**. Como función de las tres variables, no es un polinomio, así que no contradice nada.

Visto por el teorema 5: con $\varepsilon = 1/(T + 1)$, este FPTAS da el óptimo exacto en tiempo $(mn(T+1))^{m-1}$. Eso es pseudopolinomial para cada $m$ fijo, como la tabla de §8 del capítulo, y exponencial en $m$, que es justo lo que el teorema 4 exige si P ≠ NP: con $m$ libre no hay algoritmo pseudopolinomial. La figura 93 del capítulo pone por eso dos filas, "Makespan, $m$ fijo" con FPTAS y "Makespan, $m$ libre" con PTAS.

## Experimento

`extra 06/generate.py` implementa la tabla de vectores ordenados, con su reconstrucción, y el redondeo en aritmética entera.

- **Tabla exacta.** En 200 instancias, con $m = 2, 3$ y $n \le 9$, el makespan coincide con `carga_optima` del capítulo, y la asignación reconstruida lo alcanza. Hubo 0 fallos.
- **Razón**, en 200 instancias por $\varepsilon$ con $t_j \le 10^6$:

| $\varepsilon$ | 1 | 1/2 | 1/4 | 1/10 |
|---|---|---|---|---|
| peor razón medida | 1.314 | 1.138 | 1.072 | 1.018 |
| cota $1 + \varepsilon$ | 2 | 1.5 | 1.25 | 1.1 |

  No hubo violaciones de la cota, ni de $T' \le mn/\varepsilon$, ni de estados $\le (T'+1)^{m-1}$.
- **Duraciones grandes.** Con $n = 12$, $m = 2$ y $T = 3\,628\,743$, la tabla exacta llega a 2048 vectores por capa, que es la cota $2^{n-1}$ con vectores ordenados, porque todas las sumas son distintas. El FPTAS con $\varepsilon = 1/10$ usa 96, con razón 1.0036. La tabla exacta crece como $\min(2^{n-1}, T)$ y el FPTAS como $n/\varepsilon$.
- **El grado depende de $m$.** Con $n = 20$, los estados de la capa más grande contra $1/\varepsilon \in \{2, \dots, 32\}$ fueron 36 → 602 con $m = 2$, y 1008 → 221 204 con $m = 3$. Las pendientes log-log entre $1/\varepsilon = 4$ y 32 son 1.01 y 1.90, cerca de $m - 1 = 1$ y 2. Contra $n$, con $\varepsilon = 1/4$, los estados pasan de 11 a 151 con $m = 2$, y de 40 a 17 787 con $m = 3$, al ir de $n = 5$ a $n = 40$.

**Conclusión.** La tabla de vectores de cargas resuelve exacto con a lo sumo $(T+1)^{m-1}$ vectores por capa. Redondear con $\mu = \varepsilon T/(mn)$ pierde menos de $n\mu = \varepsilon T/m \le \varepsilon\,\mathrm{OPT}$, y deja $T' \le mn/\varepsilon$. El resultado es un FPTAS de tiempo $O(n\,m\,(mn/\varepsilon+1)^{m-1})$ para cada $m$ fijo. No contradice el teorema 4, porque $m$ queda en el exponente: con $m$ libre, ni este algoritmo ni ningún otro es polinomial en $n$, $m$ y $1/\varepsilon$ a la vez, si P ≠ NP. El experimento respalda la demostración, pero no la sustituye.

## Código

**`fig1_estados.png` (estados contra $1/\varepsilon$).** El número de vectores de la capa más grande contra $1/\varepsilon$, en escala log-log, con $n = 20$ y $m = 2, 3$. Las rectas punteadas tienen pendiente $m - 1$.
