# Pregunta 2: 

**[entrada que rompe]** (a) Da una instancia de dos tareas donde la menor holgura no es óptima. (b) Demuestra que no existe ninguna instancia de dos tareas, sin empates en las duraciones ni en las holguras, donde la más corta primero y la menor holgura fallen a la vez.

---

## Convenciones

Las de la §2 y la §3. Con dos tareas $a$ y $b$ solo hay dos órdenes, $(a, b)$ y $(b, a)$. Escribimos $T = t_a + t_b$. En el orden $(a, b)$, $f_a = t_a$ y $f_b = T$, así que

$$L(a, b) = \max\bigl(0,\ t_a - d_a,\ T - d_b\bigr), \qquad L(b, a) = \max\bigl(0,\ t_b - d_b,\ T - d_a\bigr).$$

La **holgura** de la tarea $i$ es $d_i - t_i$ (§3). Una regla **falla** en una instancia si el orden que devuelve tiene $L$ estrictamente mayor que el óptimo.

## (a) Una instancia de dos tareas donde la menor holgura no es óptima

**Idea.** La holgura premia a la tarea que "no puede esperar", pero no mira cuánto atrasa a la otra. Si la tarea de menor holgura es larga y la otra es corta y con plazo cercano, ir primero con la larga empuja a la corta muy lejos de su plazo.

**Instancia.** $t = (1, 10)$, $d = (2, 10)$. Las holguras son $2 - 1 = 1$ y $10 - 10 = 0$.

- **Menor holgura**: atiende primero la tarea 2 (holgura 0). La tarea 2 termina en 10 y llega a tiempo; la tarea 1 termina en 11 con plazo 2: $\ell_1 = 9$. **$L = 9$.**
- **Orden 1, 2**: la tarea 1 termina en 1 (a tiempo); la tarea 2 termina en 11 con plazo 10: $\ell_2 = 1$. **$L = 1$.**

El óptimo es $L = 1$ (solo hay dos órdenes, y el script lo confirma), así que la menor holgura falla por 8. El orden óptimo es el del plazo más cercano ($d_1 = 2 < d_2 = 10$), como predice el teorema de la §5.

Si se buscan instancias con números lo más chicos posible, el script encuentra $t = (1, 3)$, $d = (1, 2)$: la holgura ordena $2, 1$ y da $L = 3$, mientras que $1, 2$ da $L = 2$. Es correcta, pero tiene una holgura negativa (la tarea 2 llega tarde haga lo que haga), por eso en el texto preferimos la de arriba.

## (b) La más corta primero y la menor holgura no fallan a la vez con dos tareas

**Teorema.** No existe ninguna instancia de dos tareas en que la más corta primero y la menor holgura fallen las dos. Más aún, esto vale con cualquier regla de desempate, así que la hipótesis "sin empates en las duraciones ni en las holguras" solo hace falta para que cada regla devuelva un orden bien definido.

**Demostración.**
1. Supongamos, por contradicción, que las dos reglas fallan en una instancia con tareas $a$ y $b$. Como solo hay dos órdenes y uno de ellos es óptimo, una regla que falla devuelve el **otro**, el que no es óptimo. Entonces las dos reglas devuelven el mismo orden; llamemos $a$ a la tarea que ponen primero. Así, $L(a, b) > L(b, a)$.
2. La más corta primero puso $a$ primero, así que $t_a \le t_b$ (con igualdad solo si hubo empate).
3. La menor holgura puso $a$ primero, así que $d_a - t_a \le d_b - t_b$.
4. Despejando en el paso 3 y usando el paso 2:
   $$d_a \;\le\; d_b + (t_a - t_b) \;\le\; d_b.$$
5. Comparamos los tres términos de $L(a, b)$ con $L(b, a)$, que es $\ge 0$ y $\ge T - d_a$:
   - $0 \le L(b, a)$;
   - $t_a - d_a \le T - d_a \le L(b, a)$, porque $t_a \le T$;
   - $T - d_b \le T - d_a \le L(b, a)$, por el paso 4.
   
   Entonces $L(a, b) \le L(b, a)$, que contradice el paso 1. $\blacksquare$

**Qué dice la demostración.** Si las dos reglas coinciden con dos tareas, coinciden también con el plazo más cercano: el paso 4 dice que $(a, b)$ no tiene inversiones, y el paso 5 es el Lema 3 de la §5 en miniatura (es lo que se gana al deshacer la única inversión posible). Cada una de las dos reglas por separado puede equivocarse, pero sus errores van en direcciones opuestas: la más corta falla cuando la tarea corta tiene un plazo lejano, y la menor holgura falla cuando la tarea de menor holgura es larga. Para fallar a la vez la tarea elegida tendría que ser a la vez corta y de poca holgura, y eso fuerza su plazo a ser el menor.

**Comprobación exhaustiva.** El script recorre todas las instancias con $t_i, d_i \in \{1, \dots, 12\}$: son 20 736, de ellas 17 996 sin empates. La más corta falla sola en 8 122, la menor holgura falla sola en 3 610, y las dos a la vez en **0**. Contando también las instancias con empates, y probando todos los desempates posibles de cada regla, siguen siendo 0, como dice el teorema.

**Con tres tareas sí pueden fallar a la vez.** El script encuentra $t = (1, 2, 3)$, $d = (1, 4, 2)$: la más corta da $L = 4$, la menor holgura da $L = 3$ y el óptimo es $L = 2$. El argumento se rompe porque con tres tareas las dos reglas pueden equivocarse eligiendo órdenes **distintos**, y el paso 1 ya no vale. (El ejemplo de cuatro tareas de la §3 también hace fallar a las dos.)

**Conclusión.** (a) Con $t = (1, 10)$ y $d = (2, 10)$, la menor holgura da $L = 9$ y el óptimo es 1. (b) Con dos tareas, si las dos reglas fallaran elegirían el mismo orden $(a, b)$, y de $t_a \le t_b$ y $d_a - t_a \le d_b - t_b$ sale $d_a \le d_b$: ese orden es el del plazo más cercano y es óptimo, lo que es una contradicción.

## Código

`extra 02/generate.py` implementa las tres reglas de la §3, enumera **todos** los desempates de cada una y compara con el óptimo por fuerza bruta. La salida queda en `salida.txt`.

**`fig1_instancias.png` ((a) y el comentario sobre tres tareas).** Arriba, la instancia de (a): a la izquierda el orden de la menor holgura, con la tarea 1 llegando 9 instantes tarde; a la derecha el óptimo, con $L = 1$. Abajo, la instancia de tres tareas donde las dos reglas fallan, cada una con un orden distinto. Azul es a tiempo, rojo con retraso y la raya gris es el plazo.

**`fig2_mapa_de_fallos.png` ((b), comprobación).** Con la tarea 1 fija en $t_1 = 3$, $d_1 = 6$, cada celda es una tarea 2 de duración $t_2$ y plazo $d_2$. Las zonas donde falla solo la más corta (morado, abajo: tarea 2 larga con plazo cercano) y solo la menor holgura (naranja: tarea 2 larga con plazo lejano pero poca holgura) no se tocan, y no hay ninguna celda roja. Respalda la demostración, pero no la sustituye.

**`fig3_demostracion_b.png` ((b)).** La cadena de la demostración: las dos fallan, luego eligen el mismo orden; las dos desigualdades de las reglas dan $d_a \le d_b$; un orden sin inversiones no es peor que el otro.
