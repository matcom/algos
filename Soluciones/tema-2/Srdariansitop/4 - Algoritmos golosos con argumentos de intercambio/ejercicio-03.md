# Pregunta 3: 

**[demostración]** Demuestra que, si se permite dejar la máquina ociosa entre tareas, existe un horario óptimo sin tiempo ocioso. ¿Qué hipótesis del modelo usas? El ejercicio 9 la quita.

---

## Modelo

Una instancia son $n$ tareas con duraciones $t_i > 0$ y plazos $d_i$, todas disponibles desde el instante 0, como en la §2. Un **horario** asigna a cada tarea un instante de inicio $s_i \ge 0$, de modo que los intervalos $[s_i, s_i + t_i)$ sean disjuntos dos a dos (una tarea a la vez, sin interrupciones). La tarea termina en $f_i = s_i + t_i$, su retraso es $\ell_i = \max(0, f_i - d_i)$, y $L(s) = \max_i \ell_i$.

El horario tiene **tiempo ocioso** si hay un instante en $[0, \max_i f_i)$ en el que no se atiende ninguna tarea. Un horario **sin tiempo ocioso** es exactamente lo que la §2 llama un orden: la primera tarea empieza en 0 y cada una empieza cuando termina la anterior.

## Existe un horario óptimo sin tiempo ocioso

**Idea.** Si la máquina está parada en algún momento, se pueden correr hacia la izquierda todas las tareas que vienen después, sin cambiar su orden. Nadie termina más tarde que antes, y como el retraso de una tarea solo puede crecer si termina más tarde, el retraso máximo no sube.

**Compactar.** Dado un horario $s$, sea $\pi = (\pi_1, \dots, \pi_n)$ el orden de las tareas por instante de inicio (los intervalos son disjuntos, así que es un orden total). Se define el horario compactado $s'$ por

$$s'_{\pi_1} = 0, \qquad s'_{\pi_{k+1}} = s'_{\pi_k} + t_{\pi_k} = f'_{\pi_k} \quad (1 \le k < n).$$

Es un horario sin tiempo ocioso, y es el orden $\pi$ de la §2.

**Lema 1.** Para toda tarea $i$, $s'_i \le s_i$, y por tanto $f'_i \le f_i$.

*Demostración.* Por inducción en $k$, probamos $s'_{\pi_k} \le s_{\pi_k}$.
1. $k = 1$: $s'_{\pi_1} = 0 \le s_{\pi_1}$, porque en un horario los inicios son $\ge 0$.
2. Paso: supongamos $s'_{\pi_k} \le s_{\pi_k}$. Entonces $f'_{\pi_k} = s'_{\pi_k} + t_{\pi_k} \le s_{\pi_k} + t_{\pi_k} = f_{\pi_k}$. Como $\pi_{k+1}$ empieza después que $\pi_k$ en $s$ y los intervalos son disjuntos, $f_{\pi_k} \le s_{\pi_{k+1}}$. Encadenando, $s'_{\pi_{k+1}} = f'_{\pi_k} \le f_{\pi_k} \le s_{\pi_{k+1}}$.

Sumando $t_i$ a los dos lados, $f'_i \le f_i$. $\square$

**Lema 2.** $L(s') \le L(s)$.

*Demostración.* La función $f \mapsto \max(0, f - d_i)$ es no decreciente. Por el Lema 1, $\ell'_i = \max(0, f'_i - d_i) \le \max(0, f_i - d_i) = \ell_i$ para cada $i$, y el máximo de números más chicos es más chico: $L(s') = \max_i \ell'_i \le \max_i \ell_i = L(s)$. $\square$

**Teorema.** Si se permiten horarios con tiempo ocioso, existe un horario óptimo que no tiene tiempo ocioso.

**Demostración.** Hay infinitos horarios (los inicios son números reales), así que no se puede tomar directamente "el mejor"; en cambio hay solo $n!$ órdenes. Sea $O^*$ el orden de menor $L$ entre los $n!$ órdenes sin huecos (existe porque son finitos).
1. Para cualquier horario $s$, su compactado $s'$ es uno de esos órdenes, así que $L(O^*) \le L(s')$, y por el Lema 2, $L(s') \le L(s)$. Entonces $L(O^*) \le L(s)$ para **todo** horario $s$.
2. $O^*$ también es un horario (sin huecos), así que alcanza el mínimo sobre todos los horarios.

Por tanto $O^*$ es un horario óptimo sin tiempo ocioso. Además, compactar un horario óptimo cualquiera da otro óptimo sin tiempo ocioso. $\blacksquare$

Los casos borde no dan problemas: con $n = 0$ no hay nada que probar, y con $n = 1$ compactar es empezar la única tarea en 0. Si el horario ya no tiene huecos, $s' = s$.

**Ejemplo.** Con $t = (3, 2, 4, 1, 2)$, $d = (6, 4, 12, 9, 10)$ y el horario $s = (5, 0, 12, 3, 8)$, que deja la máquina parada en $[2, 3)$, $[4, 5)$ y $[10, 12)$, las terminaciones son $f = (8, 2, 16, 4, 10)$ y $L = 4$ (la tarea 3 termina en 16 con plazo 12). Compactando en el mismo orden $2, 4, 1, 5, 3$ queda $s' = (3, 0, 8, 2, 6)$, $f' = (6, 2, 12, 3, 8)$ y $L = 0$. Aquí $L$ bajó; el lema solo promete que no sube.

## ¿Qué hipótesis del modelo usas?

La demostración usa exactamente tres cosas, y conviene señalar dónde:

1. **Todas las tareas están disponibles desde el instante 0** (no hay instantes de liberación). Se usa en la definición de $s'$: adelantar una tarea a $s'_i < s_i$ tiene que estar permitido. Si la tarea $i$ no pudiera empezar antes de $r_i$, el horario compactado podría empezarla antes de $r_i$ y no sería válido. Esta es la hipótesis que quita el ejercicio 9.
2. **La máquina está libre desde el instante 0** y los horarios empiezan en $s_i \ge 0$. Se usa en el caso base del Lema 1.
3. **El objetivo es no decreciente en cada $f_i$** (un objetivo *regular*). Se usa en el Lema 2: $\ell_i$ no crece si $f_i$ no crece, y el máximo tampoco. Por eso el mismo argumento vale, sin cambiar nada, para $\sum_i \ell_i$, para $\sum_i w_i f_i$ con $w_i \ge 0$ (ejercicio 7) o para el número de tareas tarde. No vale para objetivos que castigan terminar **antes** de tiempo (como penalizar la anticipación $\max(0, d_i - f_i)$), donde esperar puede convenir.

No hace falta, en cambio, nada sobre las duraciones o los plazos (pueden ser reales, y los plazos incluso negativos), ni sobre la no interrupción más allá de que cada tarea ocupe un intervalo.

**Sin la hipótesis 1 el teorema es falso.** Con $t = (5, 1)$, $d = (100, 2)$ y liberaciones $r = (0, 1)$: en $[0, 1)$ solo está liberada la tarea 1, así que un horario sin huecos tiene que empezar con ella, y la tarea 2 termina en 6, con $L = 4$. En cambio, esperar un instante, atender la tarea 2 en $[1, 2)$ y la 1 en $[2, 7)$ da $L = 0$. El tiempo ocioso es necesario para el óptimo. El ejercicio 9 muestra qué otra parte del capítulo se cae con esto.

**Conclusión.** Compactar un horario hacia la izquierda, conservando el orden, no retrasa ninguna tarea, y como el retraso es no decreciente en el instante de terminación, no sube $L$. Así, el mejor de los $n!$ órdenes sin huecos es óptimo entre todos los horarios. La demostración usa que todas las tareas están disponibles desde 0, que la máquina empieza en 0 y que el objetivo es monótono en los $f_i$; la primera es la que quita el ejercicio 9.

## Código

`extra 03/generate.py` implementa `compactar` y un verificador de horarios, y comprueba los Lemas 1 y 2 sobre 5000 horarios al azar con huecos (ningún $f_i$ creció ni $L$ subió en ninguno, y $L$ bajó estrictamente en 2950). Para el caso con liberaciones, el óptimo se calcula probando todos los órdenes y empezando cada tarea lo antes posible. La salida queda en `salida.txt`.

**`fig1_compactar.png` (Existe un horario óptimo sin tiempo ocioso).** Arriba, el horario del ejemplo, con los huecos en amarillo y $L = 4$; abajo, el mismo orden compactado, con $L = 0$. Cada barra es una tarea (rojo si llega tarde) y la raya gris es su plazo. Todas las barras se mueven a la izquierda o se quedan, nunca a la derecha (Lema 1).

**`fig2_compactar_paso_a_paso.gif` (animación paso a paso).** La compactación tarea por tarea, en el orden de inicio: cada fotograma corre una tarea hasta el final de la anterior. Ilustra la inducción del Lema 1.

**`fig3_experimento.png` (comprobación del Lema 2).** Para 600 horarios al azar, $L$ antes de compactar contra $L$ después. Todos los puntos quedan en la diagonal o por debajo. Respalda la demostración, pero no la sustituye.

**`fig4_con_liberaciones.png` (¿Qué hipótesis del modelo usas?).** El contraejemplo con liberaciones. El punteado verde marca $r_i$. Arriba, el único horario sin huecos posible, con $L = 4$; abajo, el horario que espera un instante, con $L = 0$.
