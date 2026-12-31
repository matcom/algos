# Pregunta 1: 

Ejecuta LPT a mano con $m = 3$ máquinas sobre las tareas de duraciones $5, 5, 4, 4, 3, 3, 3$, anotando las cargas después de cada tarea. Encuentra el makespan óptimo y demuestra que lo es con una cota del óptimo, sin enumerar asignaciones. Compara la razón obtenida con $4/3 - 1/(3m)$.

---

## La traza de LPT

LPT (§6) ordena las tareas de mayor a menor y aplica la regla de Graham (§5): cada tarea va a la máquina menos cargada en ese momento. Los empates se rompen por la máquina de menor número, como hace `min` en el código del capítulo. Las tareas ordenadas son $5, 5, 4, 4, 3, 3, 3$, con $m = 3$.

| tarea | duración | menos cargada | va a | cargas $(M_1, M_2, M_3)$ |
|---|---|---|---|---|
| 1 | 5 | todas en 0 | $M_1$ | $(5, 0, 0)$ |
| 2 | 5 | $M_2, M_3$ en 0 | $M_2$ | $(5, 5, 0)$ |
| 3 | 4 | $M_3$ en 0 | $M_3$ | $(5, 5, 4)$ |
| 4 | 4 | $M_3$ en 4 | $M_3$ | $(5, 5, 8)$ |
| 5 | 3 | $M_1, M_2$ en 5 | $M_1$ | $(8, 5, 8)$ |
| 6 | 3 | $M_2$ en 5 | $M_2$ | $(8, 8, 8)$ |
| 7 | 3 | todas en 8 | $M_1$ | $(11, 8, 8)$ |

El makespan de LPT es $L = 11$. Los empates no cambian nada: en cada paso empatan máquinas con la misma carga, y elegir otra solo cambia los nombres de las máquinas, no las cargas que resultan.

## El makespan óptimo

**Cota del óptimo.** La suma de las duraciones es $T = 5 + 5 + 4 + 4 + 3 + 3 + 3 = 27$. Por la cota de la §5, la mayor de las $m$ cargas es al menos su promedio:

$$\mathrm{OPT} \ge \frac{T}{m} = \frac{27}{3} = 9.$$

**Una asignación que la alcanza.** $M_1 = \{5, 4\}$, $M_2 = \{5, 4\}$ y $M_3 = \{3, 3, 3\}$, con cargas $9, 9, 9$. Su makespan es 9.

**Conclusión.** El óptimo es exactamente $\mathrm{OPT} = 9$: la asignación lo da por arriba y la cota $T/m$ por abajo. No hace falta enumerar asignaciones. El oráculo `carga_optima` del capítulo también da 9.

## Comparación con $4/3 - 1/(3m)$

$$\frac{L}{\mathrm{OPT}} = \frac{11}{9}, \qquad \frac43 - \frac{1}{3m} = \frac43 - \frac19 = \frac{12 - 1}{9} = \frac{11}{9}.$$

La razón de LPT en esta entrada es **exactamente** la cota del teorema 4. Es la entrada que, según la §7, prueba que la cota se alcanza para $m = 3$.

**Por qué falla LPT aquí.** Las cuatro tareas grandes $5, 5, 4, 4$ quedan repartidas $5 \mid 5 \mid 4{+}4$. Eso equilibra las cargas en 8 antes de las tres tareas de 3, que entonces no pueden ir todas juntas. La última cae sobre una máquina que ya carga 8. El óptimo, en cambio, empareja cada 5 con un 4 y junta las tres tareas de 3. Es el caso $t_j = 3 \le C^*/3 = 3$ de la demostración del teorema 4, y la desigualdad $L \le C^* + (1 - 1/m)\,C^*/3 = 9 + \frac23 \cdot 3 = 11$ se cumple con igualdad.

**La misma entrada para todo $m$.** La entrada es el caso $m = 3$ de la familia $2m-1, 2m-1, 2m-2, 2m-2, \dots, m+1, m+1, m, m, m$, que tiene $2m + 1$ tareas. El script comprueba que, para $m = 2, \dots, 6$, LPT da $4m - 1$, el óptimo es $3m = T/m$ y la razón es exactamente $4/3 - 1/(3m)$: $7/6$, $11/9$, $5/4$, $19/15$ y $23/18$.

**Conclusión.** LPT reparte las cargas como $(11, 8, 8)$, el óptimo es 9 por la cota $T/m = 9$ y la asignación $\{5,4\}, \{5,4\}, \{3,3,3\}$, y la razón $11/9$ es igual a $4/3 - 1/(3m)$ con $m = 3$: la cota del teorema 4 es justa.

## Código

`extra 01/generate.py` implementa `graham`, `lpt` y `carga_optima` como en el capítulo. Imprime la traza de arriba, el óptimo, la razón y la comprobación de la familia para $m = 2, \dots, 6$ (en `salida.txt`).

**`fig1_lpt_vs_optimo.png` (la traza y el óptimo).** Diagramas de Gantt de la asignación de LPT (makespan 11) y de la óptima (makespan 9), con la cota $T/m = 9$ en línea discontinua. Los colores distinguen las duraciones 5, 4 y 3.

**`fig2_traza_lpt.gif` (la traza, animación).** Un fotograma por tarea, con la máquina elegida y las cargas después de cada paso.
