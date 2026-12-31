# Pregunta 1: 

**[traza]** Seis tareas tienen duraciones $t = (3, 2, 1, 4, 3, 2)$ y plazos $d = (6, 8, 9, 9, 14, 15)$. Aplica el plazo más cercano, escribe el instante de terminación y el retraso de cada tarea y calcula $L$. ¿Cambia algo si desempatas las tareas 3 y 4 al revés?

---

## Aplica el plazo más cercano

**Convenciones.** Las de la §2: la máquina empieza en el instante 0, atiende una tarea a la vez, sin interrupciones ni huecos; la tarea $i$ termina en $f_i$ y su retraso es $\ell_i = \max(0, f_i - d_i)$; $L = \max_i \ell_i$. Las tareas se numeran de 1 a 6 como en el enunciado.

**El orden.** El plazo más cercano ordena solo por $d_i$. Los plazos $d = (6, 8, 9, 9, 14, 15)$ ya están en orden no decreciente, con un único empate entre las tareas 3 y 4 (las dos con $d = 9$). Con el desempate natural (el índice menor primero, que es lo que hace el `sorted` estable de la §3), el orden es

$$1,\ 2,\ 3,\ 4,\ 5,\ 6.$$

## Instante de terminación y retraso de cada tarea

Se acumulan las duraciones: cada tarea empieza cuando termina la anterior.

| Tarea | $t_i$ | $d_i$ | Empieza | $f_i$ | $\ell_i = \max(0, f_i - d_i)$ |
|---|---|---|---|---|---|
| 1 | 3 | 6 | 0 | 3 | $\max(0, 3-6) = 0$ |
| 2 | 2 | 8 | 3 | 5 | $\max(0, 5-8) = 0$ |
| 3 | 1 | 9 | 5 | 6 | $\max(0, 6-9) = 0$ |
| 4 | 4 | 9 | 6 | 10 | $\max(0, 10-9) = 1$ |
| 5 | 3 | 14 | 10 | 13 | $\max(0, 13-14) = 0$ |
| 6 | 2 | 15 | 13 | 15 | $\max(0, 15-15) = 0$ |

## Calcula L

$$L = \max(0, 0, 0, 1, 0, 0) = 1.$$

Solo la tarea 4 llega tarde, un instante.

**No se puede hacer mejor.** El teorema de la §5 ya dice que el plazo más cercano es óptimo, pero aquí se ve directamente por qué $L = 0$ es imposible: las cuatro tareas con plazo $\le 9$ (las tareas 1 a 4) duran en total $3 + 2 + 1 + 4 = 10$. En cualquier orden sin huecos, la última de esas cuatro en atenderse termina en el instante 10 o después, y su plazo es a lo sumo 9, así que su retraso es al menos 1. Por tanto todo orden tiene $L \ge 1$, y el plazo más cercano alcanza la cota. El script lo confirma con fuerza bruta: de los $6! = 720$ órdenes, el mínimo es $L = 1$ y lo alcanzan 20.

## ¿Cambia algo si desempatas las tareas 3 y 4 al revés?

Con el orden $1, 2, 4, 3, 5, 6$:

| Tarea | $t_i$ | $d_i$ | Empieza | $f_i$ | $\ell_i$ |
|---|---|---|---|---|---|
| 1 | 3 | 6 | 0 | 3 | 0 |
| 2 | 2 | 8 | 3 | 5 | 0 |
| 4 | 4 | 9 | 5 | 9 | 0 |
| 3 | 1 | 9 | 9 | 10 | 1 |
| 5 | 3 | 14 | 10 | 13 | 0 |
| 6 | 2 | 15 | 13 | 15 | 0 |

$L = 1$ otra vez. **El retraso máximo no cambia**; lo que cambia es **quién** llega tarde: ahora es la tarea 3 en lugar de la 4. Las tareas 1, 2, 5 y 6 terminan exactamente en los mismos instantes que antes.

**Por qué no cambia (Lema 1 de la §4).** Los dos órdenes no tienen inversiones y difieren solo dentro del bloque de plazo $\delta = 9$, formado por las tareas 3 y 4. En los dos órdenes el bloque empieza en $3 + 2 = 5$ (la suma de las duraciones de las tareas de plazo menor) y termina en $F = 5 + 1 + 4 = 10$. Las dos tareas del bloque tienen el mismo plazo 9, así que el mayor retraso del bloque es el de la que termina última, $\max(0, F - \delta) = \max(0, 10 - 9) = 1$, sea cual sea. Fuera del bloque nada se mueve. Este es exactamente el argumento del Lema 1 aplicado a esta instancia.

**Comentario.** Lo que sí puede depender del desempate son otras medidas: aquí la suma de los retrasos es 1 en los dos órdenes, pero la suma de los instantes de terminación es $3+5+6+10+13+15 = 52$ con la 3 primero y $3+5+9+10+13+15 = 55$ con la 4 primero. El plazo más cercano solo promete el retraso máximo, y para ese el desempate es indiferente.

**Conclusión.** El plazo más cercano da el orden $1, 2, 3, 4, 5, 6$, con terminaciones $3, 5, 6, 10, 13, 15$ y un único retraso, $\ell_4 = 1$, así que $L = 1$, que es óptimo. Desempatar 3 y 4 al revés cambia la tarea que llega tarde (ahora la 3), pero no $L$, como garantiza el Lema 1.

## Código

`extra 01/generate.py` usa las funciones `detalle` y `retraso` de la §2, ordena por plazo con `sorted` (estable) y recorre los 720 órdenes con `itertools.permutations` para el óptimo. Imprime las dos tablas; la salida queda en `salida.txt`.

**`fig1_horarios_dos_desempates.png` (las dos tablas y el desempate).** Los dos horarios como diagramas de Gantt, uno al lado del otro. Cada barra es una tarea, azul si llega a tiempo y roja si llega tarde; la raya gris vertical es su plazo, y a la derecha se leen $d_i$, $f_i$ y $\ell_i$. El borde naranja marca el bloque de plazo 9: en los dos órdenes ocupa el intervalo $[5, 10)$, y lo único que cambia es cuál de las dos tareas queda al final y llega tarde.

**`fig2_traza_plazo_mas_cercano.gif` (animación paso a paso).** Construye el horario del plazo más cercano agregando una tarea por fotograma, con el instante en que la máquina queda libre y el $L$ acumulado en el título. El $L$ sube de 0 a 1 al colocar la tarea 4 y ya no cambia.

**`fig3_fuerza_bruta.png` (calcula L, comprobación).** Histograma de $L$ sobre los 720 órdenes. El mínimo es $L = 1$ (en verde, 20 órdenes), lo que confirma que el plazo más cercano es óptimo en esta instancia. Respalda el argumento de la cota, pero no lo sustituye.
