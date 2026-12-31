# Pregunta 5: 

**[traza]** Siete tareas unitarias tienen plazos $d = (2, 2, 1, 4, 3, 4, 2)$ y penalizaciones $w = (60, 50, 45, 40, 35, 30, 25)$. Corre el goloso a mano: para cada tarea di si entra y, si se rechaza, qué $N_t$ supera a $t$. Da el horario final y la penalización. ¿Qué elegiría el atajo de la §9?

---

## Modelo

Las tareas son $1, \dots, 7$, cada una de duración 1, con plazo $d_i$ y penalización $w_i$ si termina después de su plazo (§8). Un conjunto $A$ de tareas **cabe** (se puede hacer todo a tiempo) si y solo si

$$N_t(A) = |\{\, i \in A : d_i \le t \,\}| \;\le\; t \qquad \text{para todo } t = 1, \dots, n$$

(Lema 3), y entonces basta ordenarlas por plazo (Lema 4). Los conjuntos que caben forman un matroide, así que el goloso es óptimo: recorre las tareas por penalización decreciente y agrega cada una si el conjunto sigue cabiendo. Minimizar la penalización de las tardías es maximizar la penalización de las que caben.

| tarea | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| $d_i$ | 2 | 2 | 1 | 4 | 3 | 4 | 2 |
| $w_i$ | 60 | 50 | 45 | 40 | 35 | 30 | 25 |

Las penalizaciones ya vienen en orden decreciente, así que el goloso examina las tareas en el orden $1, 2, \dots, 7$.

## Corre el goloso a mano

En cada paso se escriben los conteos $N_1, \dots, N_7$ del conjunto aceptado **con** la tarea nueva, y se compara cada $N_t$ con $t$.

| paso | tarea ($d$, $w$) | $N_1 \dots N_7$ con ella | resultado |
|---|---|---|---|
| 1 | 1 (2, 60) | 0, 1, 1, 1, 1, 1, 1 | **entra** |
| 2 | 2 (2, 50) | 0, 2, 2, 2, 2, 2, 2 | **entra** |
| 3 | 3 (1, 45) | 1, 3, 3, 3, 3, 3, 3 | se rechaza: $N_2 = 3 > 2$ |
| 4 | 4 (4, 40) | 0, 2, 2, 3, 3, 3, 3 | **entra** |
| 5 | 5 (3, 35) | 0, 2, 3, 4, 4, 4, 4 | **entra** |
| 6 | 6 (4, 30) | 0, 2, 3, 5, 5, 5, 5 | se rechaza: $N_4 = 5 > 4$ |
| 7 | 7 (2, 25) | 0, 3, 4, 5, 5, 5, 5 | se rechaza: $N_2 = 3 > 2$, $N_3 = 4 > 3$ y $N_4 = 5 > 4$ |

Lectura de los rechazos:

- **Tarea 3.** Con $N_1 = 1 \le 1$ ella sola cabría en el instante 1. Pero las tareas 1 y 2 ya ocupan los instantes 1 y 2, y con la 3 habría tres tareas de plazo a lo sumo 2 para dos instantes.
- **Tarea 6.** Las tareas 1, 2, 5 y 4 llenan exactamente los instantes 1 a 4 ($N_4 = 4$), y la 6 sería una quinta tarea de plazo a lo sumo 4.
- **Tarea 7.** Tiene plazo 2, así que suma uno a todos los $N_t$ con $t \ge 2$. Ya estaban en el límite $N_2 = 2$, $N_3 = 3$ y $N_4 = 4$, y los tres se pasan.

## Horario final y penalización

El conjunto aceptado es $A = \{1, 2, 4, 5\}$, con penalización aceptada $60 + 50 + 40 + 35 = 185$. Ordenado por plazo (Lema 4; los empates entre 1 y 2 se rompen en cualquier orden):

| instante | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| tarea | 1 | 2 | 5 | 4 | 3 | 6 | 7 |
| plazo | 2 | 2 | 3 | 4 | 1 | 4 | 2 |
| ¿a tiempo? | sí | sí | sí | sí | no | no | no |

Las tareas 1, 2, 5 y 4 terminan en los instantes 1, 2, 3 y 4, todas dentro de su plazo. Las rechazadas 3, 6 y 7 van después, en cualquier orden, y llegan tarde. La **penalización** es

$$w_3 + w_6 + w_7 = 45 + 30 + 25 = 100.$$

Es óptima por el Teorema 1 aplicado al matroide de las tareas, y el script lo confirma con `penalizacion_minima` del capítulo, que prueba los $7! = 5040$ órdenes: el mínimo es 100.

## Qué elegiría el atajo de la §9

El atajo cambia la prueba de `cabe` por una sola cuenta: acepta $x$ si las tareas ya elegidas con plazo **a lo sumo $d_x$**, más $x$, son a lo sumo $d_x$. Es decir, mira solo $N_{d_x}$ y no los $N_t$ con $t > d_x$, que la tarea nueva también aumenta.

| tarea ($d$) | elegidas con plazo $\le d_x$, más ella | resultado |
|---|---|---|
| 1 (2) | $0 + 1 = 1 \le 2$ | entra |
| 2 (2) | $1 + 1 = 2 \le 2$ | entra |
| 3 (1) | $0 + 1 = 1 \le 1$ | **entra** (aquí falla) |
| 4 (4) | $3 + 1 = 4 \le 4$ | entra |
| 5 (3) | $3 + 1 = 4 > 3$ | rechazo |
| 6 (4) | $4 + 1 = 5 > 4$ | rechazo |
| 7 (2) | $3 + 1 = 4 > 2$ | rechazo |

El atajo elige $\{1, 2, 3, 4\}$. En la tarea 3 mira solo $N_1 = 1 \le 1$ y no ve que $N_2$ pasa a 3. Ese conjunto **no cabe**: ordenado por plazo, el horario es $3, 1, 2, 4$, y la tarea 2 termina en el instante 3 con plazo 2. La penalización real es la de la tarea 2, que llega tarde, más la de las rechazadas:

$$w_2 + w_5 + w_6 + w_7 = 50 + 35 + 30 + 25 = 140 > 100.$$

El atajo cree que pagaría 90 (solo las rechazadas) y en realidad paga 140. Es el error de la §9: al agregar una tarea de plazo corto se revisa su propio plazo, pero esa tarea empuja hacia adelante a las de plazo mayor, y eso hay que comprobarlo en todos los $t \ge d_x$.

**Conclusión.** El goloso acepta las tareas 1, 2, 4 y 5 y rechaza la 3 ($N_2 = 3 > 2$), la 6 ($N_4 = 5 > 4$) y la 7 ($N_2$, $N_3$ y $N_4$ se pasan). El horario es $1, 2, 5, 4$ seguido de las rechazadas, con penalización 100, que es la mínima. El atajo acepta la tarea 3 porque solo mira $N_1$, termina con un conjunto que no cabe y paga 140.

## Código

`extra 05/generate.py` usa `goloso`, `cabe`, `tareas`, `penalizacion_minima`, `cabe_atajo`, `tareas_atajo` y `penalizacion_real` del capítulo, tal cual. En cada paso calcula los conteos $N_1, \dots, N_7$ con la tarea nueva y los $t$ que se violan, y comprueba con `assert` que coinciden con `cabe`. La salida queda en `salida.txt`, y las tablas de arriba salen de ella.

**`fig1_traza_goloso.gif` (Corre el goloso a mano).** Un cuadro por tarea: las barras son los $N_t$ con la tarea nueva, la línea punteada es la cota $N_t \le t$, y en rojo van los $t$ que la violan. A la derecha se acumula la lista de decisiones.

**`fig2_horario_final.png` (Horario final y penalización).** Las tareas aceptadas en orden de plazo, todas a tiempo (verde), y después las rechazadas (pálidas), con penalización 100.

**`fig3_atajo.png` (Qué elegiría el atajo).** Arriba, el horario del goloso con `cabe` (penalización 100). Abajo, el del atajo: la tarea 2 queda en el instante 3 y llega tarde (rojo), y la penalización es 140.
