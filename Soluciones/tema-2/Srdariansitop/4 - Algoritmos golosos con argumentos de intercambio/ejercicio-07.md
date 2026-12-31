# Pregunta 7: 

**[demostración]** Cada tarea tiene una duración $t_i$ y un peso $w_i > 0$, y se quiere minimizar $\sum_i w_i f_i$. Demuestra con un intercambio de vecinas que es óptimo atenderlas en orden decreciente de $w_i / t_i$ (la regla de Smith). Explica qué papel juegan los empates.

---

## Modelo

El de la §2: una máquina, $n$ tareas, sin interrupciones ni huecos desde el instante 0, así que una solución es un orden y la tarea $i$ termina en $f_i = \sum_{j \text{ antes de } i} t_j + t_i$. Cada tarea tiene duración $t_i > 0$ y peso $w_i > 0$, y el costo de un orden es

$$C = \sum_i w_i f_i.$$

Los horarios con huecos no hacen falta: el objetivo es no decreciente en cada $f_i$ (porque $w_i > 0$), y por el ejercicio 3 compactar un horario no lo empeora.

**La regla de Smith.** Atender las tareas en orden **decreciente** de la razón $\rho_i = w_i / t_i$. Para no usar flotantes, se compara $w_i t_j$ con $w_j t_i$: $\rho_i > \rho_j \iff w_i t_j > w_j t_i$ (las duraciones son positivas). Cuesta $O(n \log n)$.

**Inversión.** Un orden tiene una **inversión** si una tarea $i$ va antes que otra $j$ con $\rho_i < \rho_j$ (estrictamente): la de razón menor va primero. Es la definición de la §4 con $\rho$ en lugar del plazo y el sentido de la desigualdad dado vuelta. Un orden sin inversiones es uno con razones no crecientes, es decir, un orden que la regla de Smith puede devolver con algún desempate.

## El intercambio de vecinas

**Lema 1.** Sean $i$ y $j$ vecinas, con $i$ justo antes que $j$, y sea $C'$ el costo después de cambiarlas de lugar. Entonces

$$C - C' = w_j t_i - w_i t_j.$$

En particular, si la pareja está invertida ($\rho_i < \rho_j$), el intercambio **baja estrictamente** el costo; si $\rho_i = \rho_j$, el costo no cambia.

*Demostración.* Sea $S$ el instante en que termina la tarea anterior a la pareja.
1. **Las demás tareas no se mueven.** Las anteriores a la pareja no se tocan. La pareja ocupa el intervalo $[S, S + t_i + t_j)$ en los dos órdenes, así que las posteriores empiezan en el mismo instante. Igual que en el Lema 3 de la §5, esto vale porque $i$ y $j$ son **vecinas**.
2. **La pareja.** Antes, $f_i = S + t_i$ y $f_j = S + t_i + t_j$. Después, $f'_j = S + t_j$ y $f'_i = S + t_i + t_j$. Entonces
   $$C - C' = w_i(S + t_i) + w_j(S + t_i + t_j) - w_j(S + t_j) - w_i(S + t_i + t_j) = w_j t_i - w_i t_j.$$
3. Dividiendo por $t_i t_j > 0$, $C - C' > 0 \iff w_j/t_j > w_i/t_i \iff \rho_j > \rho_i$, y $C = C'$ si $\rho_i = \rho_j$. $\square$

**Lema 2.** Si un orden tiene una inversión, tiene una inversión entre dos tareas vecinas, y cambiar esas dos quita exactamente una inversión.

*Demostración.* La primera parte es el Lema 2 de la §5: si ninguna pareja de vecinas está invertida, las razones son no crecientes de cada tarea a la siguiente, y por transitividad de cualquiera a cualquiera posterior. La segunda es la parte de inversiones del Lema 3 de la §5: el intercambio cambia el orden relativo de la pareja y de ninguna otra, porque cualquier otra tarea queda del mismo lado de las dos. $\square$

## Es óptimo atenderlas en orden decreciente de w_i / t_i

**Teorema.** La regla de Smith minimiza $\sum_i w_i f_i$. Más aún, un orden es óptimo **si y solo si** no tiene inversiones.

**Demostración.**
1. **Todo óptimo es un orden sin inversiones.** Sea $O$ un orden óptimo (hay $n!$ órdenes, así que existe). Si $O$ tuviera una inversión, el Lema 2 daría una pareja vecina invertida y el Lema 1 un orden de costo estrictamente menor, lo que contradice la optimalidad.
2. **Todos los órdenes sin inversiones tienen el mismo costo** (es el análogo del Lema 1 de la §4, y lo demostramos en la sección de los empates, abajo).
3. Por 1, hay un orden sin inversiones que es óptimo. Por 2, todo orden sin inversiones, en particular el que devuelve la regla de Smith con cualquier desempate, tiene ese mismo costo, así que es óptimo. Y por 1 y 2, los óptimos son exactamente los órdenes sin inversiones. $\blacksquare$

**La medida que decrece** es el número de inversiones, como en la §5. En este problema la demostración es aún más fuerte que la del retraso máximo: cada intercambio de una pareja invertida baja **estrictamente** el costo, no solo "no lo sube", y por eso basta el paso 1 por contradicción, sin tener que transformar el óptimo paso a paso. La transformación también funciona: desde cualquier orden, intercambiar vecinas invertidas mientras haya llega a un orden de Smith después de exactamente tantos pasos como inversiones tenía (a lo sumo $\binom{n}{2}$), bajando el costo en cada paso.

**Ejemplo.** $t = (3, 1, 2, 4, 3)$ y $w = (2, 3, 2, 5, 3)$. Las razones son $\rho = (2/3,\ 3,\ 1,\ 5/4,\ 1)$, así que la regla de Smith atiende $2, 4$, luego $3$ y $5$ (empatadas en $\rho = 1$) y al final $1$.

| Orden $2, 4, 3, 5, 1$ | 2 | 4 | 3 | 5 | 1 |
|---|---|---|---|---|---|
| $f_i$ | 1 | 5 | 7 | 10 | 13 |
| $w_i f_i$ | 3 | 25 | 14 | 30 | 26 |

$C = 3 + 25 + 14 + 30 + 26 = 98$, que es el óptimo según la fuerza bruta sobre los 120 órdenes. La más corta primero, que ignora los pesos, da $2, 3, 1, 5, 4$ con $C = 113$. Desde ese orden, los intercambios de vecinas invertidas son: cambiar 1 y 5 (baja $w_5 t_1 - w_1 t_5 = 9 - 6 = 3$, a 110), cambiar 1 y 4 (baja $15 - 8 = 7$, a 103), cambiar 5 y 4 (baja $15 - 12 = 3$, a 100) y cambiar 3 y 4 (baja $10 - 8 = 2$, a 98). Cuatro inversiones, cuatro intercambios, y cada uno baja exactamente lo que dice el Lema 1.

## Explica qué papel juegan los empates

**Lema 3.** Todos los órdenes sin inversiones tienen el mismo costo.

*Demostración.* Dos órdenes sin inversiones ponen las tareas en orden de razón no creciente, así que solo difieren en el orden de las tareas de igual razón. Fijemos una razón $\rho$: las tareas con $\rho_i = \rho$ forman un bloque contiguo en los dos órdenes. Cualquier permutación del bloque se obtiene con una sucesión de intercambios de vecinas dentro del bloque (por ejemplo, ordenando por burbuja hacia el orden deseado), y por el Lema 1, cada uno de esos intercambios cambia el costo en $w_j t_i - w_i t_j = t_i t_j(\rho_j - \rho_i) = 0$. Haciendo esto bloque por bloque se pasa de un orden al otro sin cambiar el costo. $\square$

Así, los empates juegan tres papeles:

1. **El desempate no importa para el costo.** Las tareas de igual razón se pueden atender en cualquier orden: en el ejemplo, $2, 4, 3, 5, 1$ y $2, 4, 5, 3, 1$ cuestan los dos 98, aunque las tareas 3 y 5 terminan en instantes distintos (7 y 10, o 10 y 8). Lo que se compensa es exacto: retrasar la 3 en $t_5 = 3$ cuesta $w_3 t_5 = 6$, y adelantar la 5 en $t_3 = 2$ ahorra $w_5 t_3 = 6$.
2. **Por eso la inversión se define con desigualdad estricta.** Si se contaran como inversiones las parejas empatadas, el intercambio de una de ellas no bajaría el costo, y el paso 1 del teorema ("un óptimo no puede tener inversiones") sería falso: hay óptimos con las tareas empatadas en cualquier orden. Con la definición estricta, el Lema 1 da una baja estricta y la contradicción funciona.
3. **Con empates el óptimo no es único**, pero el conjunto de óptimos es exactamente el conjunto de órdenes que la regla puede devolver con algún desempate. Sin empates, el óptimo es único.

**Una observación sobre las hipótesis.** La identidad del Lema 1 vale para cualquier peso real. La positividad de $w_i$ se usa para poder trabajar con órdenes sin huecos (ejercicio 3), y $t_i > 0$ para que la razón exista y para dividir en el paso 3. Con pesos iguales, la regla de Smith es la más corta primero, que la §3 mencionaba como la regla que minimiza la suma de los tiempos de terminación.

**Conclusión.** Cambiar dos vecinas $i, j$ cambia el costo en exactamente $w_j t_i - w_i t_j$, que es positivo si $j$ tiene mayor razón $w/t$. Por eso un óptimo no puede tener dos vecinas con la de menor razón primero, y por transitividad no tiene inversiones: va en orden decreciente de $w_i/t_i$. Los empates en la razón son exactamente los intercambios que no cambian el costo: el desempate es indiferente, y por eso las inversiones se cuentan solo con desigualdad estricta.

## Código

`extra 07/generate.py` implementa el costo, la regla de Smith comparando $w_i t_j$ con $w_j t_i$ en enteros, la fuerza bruta y la cadena de intercambios, con `assert` de la fórmula exacta del Lema 1 y de que se quita una inversión por paso. En 3000 instancias al azar (hasta 7 tareas) comprueba que Smith es óptimo, que **todos** los desempates dan el mismo costo y que los óptimos son exactamente los órdenes sin inversiones; se comprobaron 11 510 intercambios y 1064 instancias tenían más de un orden de Smith. La salida queda en `salida.txt`.

**`fig1_ejemplo.png` (el ejemplo).** Los dos órdenes de Smith del ejemplo, que difieren solo en el empate entre 3 y 5 y cuestan los dos 98, y la más corta primero, que cuesta 113. Bajo cada barra se lee el producto $w_i \cdot f_i$.

**`fig2_intercambio_vecinas.png` (Lema 1).** El intercambio de dos vecinas: la pareja ocupa el mismo intervalo $[S, S + t_i + t_j)$, las demás tareas no se mueven, y la diferencia de costo es $w_j t_i - w_i t_j$.

**`fig3_cadena_intercambios.gif` (animación paso a paso).** Desde la más corta primero, cada fotograma cambia la primera pareja vecina invertida; el título dice cuánto baja el costo y cuántas inversiones quedan, de 4 a 0, mientras el costo baja de 113 a 98.

**`fig4_todos_los_ordenes.png` (comprobación).** El histograma del costo de los 5040 órdenes de una instancia al azar de 7 tareas, con el costo de la regla de Smith en verde, que coincide con el mínimo (315). Respalda la demostración, pero no la sustituye.
