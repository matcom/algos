# Pregunta 8: 

Implementa un buscador de malas entradas para LPT con $m = 2$: búsqueda al azar, o local sobre las duraciones, de entradas de a lo sumo 7 tareas con duraciones en $[1, 30]$, que maximice la razón contra `carga_optima`. ¿Llegas a la cota $4/3 - 1/(3m)$? Haz lo mismo para la regla de Graham con el orden de llegada como parte de la búsqueda, y compara las dos razones máximas que encuentres con las medidas en §6.

---

## El buscador

`extra 08/generate.py` usa `graham`, `lpt` y `carga_optima` tal como están en el capítulo, con $m = 2$. El espacio de búsqueda son las listas de 2 a 7 tareas con duraciones enteras en $[1, 30]$. El objetivo es la razón exacta $L / \mathrm{OPT}$, como fracción, y el óptimo se guarda en caché por multiconjunto de duraciones. Cada búsqueda hace 20 000 evaluaciones y se prueban tres buscadores.

- **Al azar.** Cada evaluación es una lista nueva: un largo al azar y duraciones al azar.
- **Local.** Es un ascenso con reinicios cada 400 pasos. El vecino se obtiene de una de estas formas: mover una duración $\pm 1, 2, 3$, cambiarla por otra al azar, insertar una tarea o quitar una. Para Graham, además, se pueden intercambiar dos posiciones, porque el orden de llegada es parte de la entrada. Se acepta todo vecino que no empeore la razón.
- **Local + copiar.** Es igual que la local, con un movimiento más: $t_i \leftarrow t_j$, que copia una duración en otra posición. Favorece las duraciones repetidas.

## LPT con $m = 2$: ¿se llega a $7/6$?

La cota del teorema 4 con $m = 2$ es $4/3 - 1/6 = 7/6 \approx 1.1667$.

| buscador | razón máxima | entrada | evaluación |
|---|---|---|---|
| al azar | $61/53 \approx 1.1509$ | $[25, 16, 28, 20, 17]$ | 9004 |
| local | $22/19 \approx 1.1579$ | $[28, 19, 18, 29, 20]$ | 12 245 |
| local + copiar | $7/6 \approx 1.1667$ | $[3, 3, 2, 2, 2]$ | 8956 |

Sí se llega, pero solo con el tercer buscador. En $[3, 3, 2, 2, 2]$, LPT reparte las tareas en $\{3, 2, 2\}$ y $\{3, 2\}$, con makespan 7, mientras que el óptimo es $\{3, 3\}$ y $\{2, 2, 2\}$, con makespan $6 = T/2$. Es el caso $m = 2$ de la familia del ejercicio 1.

No se puede pasar de ahí: el teorema 4 dice que ninguna entrada da más que $7/6$. Por lo tanto, **el máximo exacto de la razón en este espacio es $7/6$**. La cota lo acota por arriba y $[3, 3, 2, 2, 2]$ lo alcanza. El buscador encuentra el valor, y el teorema garantiza que no hay uno mayor.

**Por qué cuesta encontrarlo.** Las entradas que alcanzan la cota son rígidas: tienen que valer exactamente $T/m = \mathrm{OPT}$ en el óptimo, y la última tarea de LPT tiene que valer $\mathrm{OPT}/3$. Para $m = 2$, en este espacio, eso pide duraciones proporcionales a $3, 3, 2, 2, 2$. Las entradas que lo cumplen son muy pocas entre las $\sim 30^7$ del espacio, y una perturbación de $\pm 1$ en una sola duración las rompe. La búsqueda local sin copia se queda en $22/19$, cerca de entradas "casi proporcionales" con números grandes. Copiar duraciones crea los pares iguales que la estructura necesita.

## Graham con $m = 2$, con el orden como parte de la búsqueda

La cota del teorema 3 con $m = 2$ es $2 - 1/2 = 3/2$.

| buscador | razón máxima | entrada (en orden de llegada) | evaluación |
|---|---|---|---|
| al azar | $3/2$ | $[9, 9, 18]$ | 15 929 |
| local | $3/2$ | $[6, 6, 12]$ | 125 |
| local + copiar | $3/2$ | $[8, 2, 5, 7, 6, 28]$ | 152 |

Los tres buscadores llegan a la cota, y la búsqueda local lo hace en solo 125 evaluaciones. Todas las entradas tienen la forma del ejercicio 2: las tareas chicas igualan las dos máquinas, y la grande llega al final. En $[6, 6, 12]$ quedan cargas $6 \mid 6$ y luego $18$, contra $\mathrm{OPT} = 12 = \max t_j$. En $[8, 2, 5, 7, 6, 28]$ quedan cargas $14 \mid 14$ antes del 28, y el makespan es $42 = \tfrac32 \cdot 28$.

Graham es mucho más fácil de romper que LPT. La condición de igualdad del teorema 3 solo pide que las cargas queden iguales antes de una tarea de tamaño $\mathrm{OPT}$, y muchas entradas la cumplen. Por el teorema 3, $3/2$ es también el máximo exacto.

## Comparación con la §6

El script reproduce, con su misma semilla, el experimento de la §6: 2000 entradas al azar, con $m$ de 2 a 4 y duraciones de 1 a 20. Con $m = 2$ da:

| | §6, al azar | buscador | cota |
|---|---|---|---|
| LPT | $9/8 = 1.125$ | $7/6 \approx 1.167$ | $7/6$ |
| Graham | $22/15 \approx 1.467$ | $3/2 = 1.5$ | $3/2$ |

Con $m = 3$, la §6 da $17/15 \approx 1.133$ para LPT, que es el 1.133 que cita el capítulo.

La búsqueda dirigida sube los dos peores casos hasta las cotas: de 1.125 a $7/6$ para LPT, y de 1.467 a $3/2$ para Graham. Las entradas al azar de la §6 sugieren el orden de magnitud correcto, pero no alcanzan las cotas, porque las entradas que las alcanzan tienen una estructura exacta que el azar casi nunca produce. Lo que no cambia es la diferencia entre los algoritmos: Graham llega a $1.5$, mientras que LPT no pasa de $1.167$. Ordenar las tareas reduce la razón en el peor caso a un tercio de lo que Graham pierde ($1/6$ contra $1/2$).

**Conclusión.** Para LPT con $m = 2$, el buscador llega a la cota $7/6$ con $[3, 3, 2, 2, 2]$, pero solo con el movimiento que copia duraciones. Para Graham, con el orden incluido en la búsqueda, llega a $3/2$ en unas pocas evaluaciones. Las dos razones máximas coinciden con las cotas de los teoremas 3 y 4, que muestran que no se puede pasar de ahí, y superan las medidas al azar de la §6 (1.125 y 1.467). La búsqueda respalda los teoremas, pero no los sustituye.

## Código

**`fig1_busqueda.png` (la búsqueda).** La mejor razón encontrada contra el número de evaluaciones, en escala logarítmica, para los tres buscadores. A la izquierda, LPT; a la derecha, Graham. Se marcan la cota de cada uno y el peor caso de la §6 con $m = 2$.
