# Pregunta 2: 

Entradas ajustadas. (a) Para cada $n \ge 1$, da un grafo en el que `cubrimiento_emparejamiento` devuelve exactamente el doble del óptimo **sea cual sea el orden** en que recorre las aristas. (b) Para cada $m \ge 2$, da una lista de tareas, en un orden de llegada, en la que la regla de Graham da un makespan exactamente $2 - 1/m$ veces el óptimo. Demuestra en los dos casos cuánto vale el óptimo.

---

## (a) Vertex cover: el doble en todo orden

**La entrada.** Para cada $n \ge 1$, sea $G_n$ el grafo de $n$ aristas disjuntas, $\{0,1\}, \{2,3\}, \dots, \{2n-2, 2n-1\}$, con $2n$ vértices. Es $n$ copias de $K_2$.

**Lo que devuelve el algoritmo.** Sea cual sea el orden de las aristas, y la orientación con que se escribe cada una, `cubrimiento_emparejamiento` devuelve los $2n$ vértices.

*Demostración.* Por inducción sobre el número de aristas ya recorridas: antes de mirar una arista $\{u, v\}$, $C$ contiene solo extremos de las aristas ya recorridas. Ninguna de ellas comparte extremos con $\{u, v\}$, así que $u, v \notin C$, la arista está descubierta, y el algoritmo mete los dos extremos. Al final, $C$ tiene los dos extremos de cada una de las $n$ aristas, es decir, $|C| = 2n$. $\square$

**El óptimo es $n$.**

- *Cota inferior.* Las $n$ aristas forman un emparejamiento, y por el lema 1 todo cover tiene al menos $n$ vértices.
- *Un cover de tamaño $n$.* $\{0, 2, 4, \dots, 2n-2\}$, un extremo de cada arista, toca todas las aristas.

Luego $\mathrm{OPT} = n$ y $|C| = 2n = 2\,\mathrm{OPT}$ en todo orden. $\blacksquare$

**Por qué esta familia.** El algoritmo siempre devuelve $|C| = 2|M|$, y por el lema 1, $|M| \le \mathrm{OPT}$. La razón es exactamente 2 cuando el emparejamiento que encuentra tiene tamaño $\mathrm{OPT}$. En $G_n$, el único emparejamiento maximal es el de todas las aristas, de tamaño $n = \mathrm{OPT}$, así que eso pasa en todo orden.

## (b) Graham: exactamente $2 - 1/m$

**La entrada.** Para cada $m \ge 2$: primero llegan $m(m-1)$ tareas de duración 1 y al final una de duración $m$. La suma es $T = m(m-1) + m = m^2$.

**Lema A.** Después de que la regla de Graham reparte las $q$ primeras tareas de duración 1, las cargas son todas $\lfloor q/m \rfloor$ o $\lceil q/m \rceil$.

*Demostración.* Por inducción en $q$. Con $q = 0$, todas valen 0. Supongamos que vale para $q$ y sea $a = \lfloor q/m \rfloor$. Hay $r = q - am$ máquinas con carga $a + 1$ (si $r > 0$) y $m - r \ge 1$ con carga $a$. La menos cargada tiene carga $a$, y pasa a $a + 1$. Si $r + 1 < m$, las cargas siguen siendo $a$ o $a + 1$, con $\lfloor (q+1)/m \rfloor = a$. Si $r + 1 = m$, todas valen $a + 1 = (q+1)/m$. $\square$

**Lo que da Graham.** Con $q = m(m-1)$, el lema A deja todas las cargas en $m - 1$. La última tarea, de duración $m$, va a una máquina de carga $m - 1$:

$$L = (m - 1) + m = 2m - 1.$$

**El óptimo es $m$.**

- *Cotas inferiores (§5).* $\mathrm{OPT} \ge \max_j t_j = m$, y también $\mathrm{OPT} \ge T/m = m$.
- *Una asignación de makespan $m$.* La tarea larga sola en $M_1$, y las $m(m-1)$ tareas de 1 repartidas de a $m$ en las otras $m - 1$ máquinas. Todas las cargas valen $m$.

Luego $\mathrm{OPT} = m$ y

$$\frac{L}{\mathrm{OPT}} = \frac{2m - 1}{m} = 2 - \frac1m. \qquad \blacksquare$$

**Dónde se alcanza la demostración del teorema 3.** La desigualdad $m(L - t_j) \le T - t_j$ se cumple con igualdad, porque antes de la última tarea todas las máquinas cargan exactamente $L - t_j = m - 1$. Además las dos cotas del óptimo, $T/m$ y $t_j$, valen las dos $m$. Es la razón por la que el $-1/m$ de la cota no se puede quitar. El orden importa: con la tarea larga primero, que es lo que haría LPT, el makespan sería $m$.

## Comprobación con código

`extra 02/generate.py` usa `cubrimiento_emparejamiento`, `graham` y `carga_optima` del capítulo.

- **(a)** Para $n \le 4$ prueba todos los órdenes y orientaciones: $2, 8, 48$ y $384$ casos, siempre con $|C| = 2n$, y el óptimo por fuerza bruta es $n$. Para $n = 5, \dots, 10$ prueba 2000 órdenes al azar, y también siempre da $2n$.
- **(b)** Para $m = 2, \dots, 8$, las cargas antes de la última tarea son todas $m - 1$, Graham da $2m - 1$, el oráculo da $\mathrm{OPT} = m$, y la razón es $3/2, 5/3, 7/4, \dots, 15/8$, exactamente $2 - 1/m$.

**Conclusión.** Con $n$ aristas disjuntas, el algoritmo toma los $2n$ extremos en todo orden y el óptimo es $n$. Con $m(m-1)$ tareas unitarias y después una de duración $m$, Graham termina en $2m - 1$ y el óptimo es $m$. Las dos razones del capítulo, 2 y $2 - 1/m$, son justas.

## Código

**`fig1_aristas_disjuntas.png` ((a)).** $G_4$: a la izquierda, los 8 vértices que toma el algoritmo, en rojo. A la derecha, un cover óptimo de 4 vértices, en verde.

**`fig2_graham_ajustado.png` ((b)).** Para $m = 4$: arriba, Graham reparte las doce tareas de 1 en cargas $3, 3, 3, 3$ y la de 4 deja $M_1$ en 7. Abajo, el óptimo, con makespan 4.
