# Pregunta 9: 

**[cambio de hipótesis]** Ahora cada tarea tiene además un instante de liberación $r_i$ antes del cual no puede empezar. La regla es: cada vez que la máquina queda libre, atender, entre las tareas ya liberadas, la de plazo más cercano. Da una instancia donde no es óptima. ¿Qué lema de las secciones 4 y 5 deja de valer, y por qué?

---

## Modelo

El de la §2 con una hipótesis menos: la tarea $i$ tiene duración $t_i$, plazo $d_i$ y un **instante de liberación** $r_i \ge 0$, y no puede empezar antes de $r_i$. Un horario asigna inicios $s_i \ge r_i$ con los intervalos $[s_i, s_i + t_i)$ disjuntos; $f_i = s_i + t_i$, $\ell_i = \max(0, f_i - d_i)$ y $L = \max_i \ell_i$, como antes. Ahora un horario puede necesitar dejar la máquina ociosa.

**La regla del enunciado.**

```
reloj ← 0
mientras queden tareas:
    si no hay ninguna liberada sin atender (r_i ≤ reloj): reloj ← la próxima liberación
    si no: atender la liberada de plazo más cercano, de reloj a reloj + t_i
```

Es la regla del plazo más cercano en línea: nunca deja la máquina ociosa si hay una tarea liberada esperando, y no mira las tareas que todavía no llegaron.

**El óptimo, para comparar.** Para un orden fijo, lo mejor es empezar cada tarea lo antes posible, $s_i = \max(r_i, \text{fin de la anterior})$: adelantar una tarea sin cambiar el orden no retrasa a ninguna (es el argumento del ejercicio 3, que sigue valiendo **dentro de un orden fijo**). Por eso el óptimo es el mínimo, sobre los $n!$ órdenes, de ese horario, y así lo calcula el script.

## Da una instancia donde no es óptima

$t = (4, 1)$, $d = (10, 2)$, $r = (0, 1)$.

- **La regla.** En el instante 0 solo está liberada la tarea 1, así que la atiende en $[0, 4)$. La tarea 2 se libera en 1, pero tiene que esperar a que la máquina quede libre: la atiende en $[4, 5)$, con plazo 2. $\ell_2 = 3$, **$L = 3$**.
- **El óptimo.** Dejar la máquina ociosa en $[0, 1)$, atender la tarea 2 en $[1, 2)$ (a tiempo) y la tarea 1 en $[2, 6)$ (plazo 10, a tiempo). **$L = 0$.**

La regla falla porque, en el instante 0, se compromete con la única tarea liberada sin saber que en el instante 1 llega otra mucho más urgente; una vez empezada, la tarea 1 no se puede interrumpir.

**No es solo la falta de espera.** Ordenar por plazo mirando todas las tareas y esperando las liberaciones (el horario del plazo más cercano con esperas) también falla: con $t = (3, 1)$, $d = (4, 3)$, $r = (0, 3)$, ese orden es $2, 1$; la tarea 2 no se puede empezar antes de 3, la 1 termina en 7 y $L = 3$, mientras que el orden $1, 2$ da $L = 1$. En 3000 instancias al azar (hasta 6 tareas), la regla del enunciado queda por encima del óptimo en 997 y el plazo más cercano con esperas en 793; la regla llega a perder por 5.

## ¿Qué lema de las secciones 4 y 5 deja de valer, y por qué?

La demostración del capítulo descansa en un hecho que aparece en dos lugares: **un bloque de tareas contiguas ocupa el mismo intervalo de tiempo sea cual sea su orden interno**. Con liberaciones eso es falso, y caen los dos lemas que lo usan.

**El Lema 3 (el intercambio de vecinas) deja de valer.** Su demostración dice: "las tareas que no son $i$ ni $j$ terminan donde terminaban: las de antes de la pareja no se tocaron, y las de después empiezan cuando termina la pareja, que ocupa el mismo intervalo", y luego "la tarea $j$ ahora va primero, así que termina antes". Las dos afirmaciones usan que $j$ puede empezar en el instante $S$ en que empezaba $i$. Con liberaciones, si $r_j > S$, la tarea $j$ no puede empezar en $S$: al cambiarlas, la pareja empieza en $r_j$, deja un hueco, termina más tarde y empuja a todas las posteriores.

*Contraejemplo.* $t = (3, 1)$, $d = (4, 3)$, $r = (0, 3)$. El orden $1, 2$ tiene una inversión entre vecinas ($d_1 = 4 > d_2 = 3$) y $L = 1$: la tarea 1 en $[0, 3)$, la 2 en $[3, 4)$ con $\ell_2 = 1$. Cambiándolas, la tarea 2 no puede empezar antes de 3, así que va en $[3, 4)$ y la 1 en $[4, 7)$: $L = 3$. El intercambio que el lema promete inofensivo **sube** $L$. En órdenes al azar, de 2576 intercambios de vecinas invertidas, 462 subieron $L$.

**El Lema 1 (todos los órdenes sin inversiones tienen el mismo $L$) también deja de valer.** Su demostración dice que el bloque de tareas con el mismo plazo "empieza en el mismo instante en los dos órdenes y termina en el mismo instante $F$". Con liberaciones, el fin del bloque depende de su orden interno.

*Contraejemplo.* $t = (1, 1)$, $d = (4, 4)$, $r = (0, 3)$. Los dos órdenes no tienen inversiones (mismo plazo). En el orden $1, 2$: la tarea 1 en $[0, 1)$, la 2 en $[3, 4)$, $L = 0$. En el orden $2, 1$: la tarea 2 en $[3, 4)$, la 1 en $[4, 5)$, $L = 1$. El desempate ahora importa.

**La observación "sin tiempo ocioso" de la §4** (el ejercicio 3) también se pierde, como allí se anunció: en la instancia del apartado anterior, el único horario óptimo deja la máquina parada en $[0, 1)$. Es la hipótesis "todas las tareas están disponibles desde el instante 0" del ejercicio 3, y es la que permite hablar de órdenes en lugar de horarios.

**El Lema 2 sigue valiendo**: "si un orden tiene una inversión, tiene una entre vecinas" es una afirmación sobre sucesiones de plazos y no mira los tiempos. Lo que se pierde es que esa inversión vecina se pueda deshacer sin daño. Sin el Lema 3, la medida (el número de inversiones) puede bajar mientras $L$ sube, y la cadena de intercambios del teorema ya no lleva de un óptimo a la regla.

**Conclusión.** Con $t = (4, 1)$, $d = (10, 2)$ y $r = (0, 1)$, la regla atiende la tarea 1 en 0 porque es la única liberada y da $L = 3$, mientras que esperar a la tarea 2 da $L = 0$. El lema que se rompe es el Lema 3: al intercambiar dos vecinas, la que pasa adelante puede no estar liberada todavía, así que la pareja ya no ocupa el mismo intervalo y las tareas siguientes se corren. Por la misma razón cae el Lema 1, porque el desempate dentro de un bloque de igual plazo cambia cuándo termina el bloque; el Lema 2 sigue valiendo, pero sin el Lema 3 no alcanza.

## Código

`extra 09/generate.py` implementa la regla del enunciado, el horario "lo antes posible" de un orden, el óptimo por fuerza bruta sobre los órdenes y el plazo más cercano con esperas, y busca intercambios de vecinas invertidas que suben $L$. La salida queda en `salida.txt`.

**`fig1_la_regla_falla.png` (Da una instancia donde no es óptima).** Arriba, el horario de la regla, con la tarea 2 llegando 3 instantes tarde; abajo, el óptimo, que deja la máquina ociosa (amarillo) en $[0, 1)$. El punteado verde es la liberación y la raya gris el plazo; el plazo 10 de la tarea 1 queda fuera del dibujo.

**`fig2_lemas_que_fallan.png` (¿Qué lema deja de valer?).** A la izquierda, el contraejemplo del Lema 3: cambiar las vecinas invertidas sube $L$ de 1 a 3, porque la tarea 2 no puede empezar antes de 3 y la pareja ya no ocupa el mismo intervalo. A la derecha, el del Lema 1: dos órdenes sin inversiones, que difieren en el desempate de dos tareas de igual plazo, con $L = 0$ y $L = 1$.

**`fig3_experimento.png` (comprobación).** Para 3000 instancias al azar, el histograma (en escala logarítmica) de cuánto supera al óptimo la regla del enunciado y el plazo más cercano con esperas. La barra en 0 son las instancias donde aciertan; las demás muestran que el fallo no es un caso raro. Respalda los contraejemplos, que son los que demuestran la falla.
