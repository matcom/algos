# Pregunta 10: 

Una ciudad quiere ubicar bases de ambulancias en algunas de sus 60 policlínicas. Se conocen los tiempos de viaje entre cada par de policlínicas por la red de calles. (a) La dirección de salud pide el menor número de bases tal que toda policlínica quede a lo sumo a 10 minutos de una base. (b) El presupuesto alcanza para 6 bases, y se quiere que el peor tiempo de llegada sea el menor posible. Modela cada versión como uno de los problemas del capítulo, di qué algoritmo usarías y qué garantía da. ¿Cumplen los tiempos de viaje la hipótesis que necesita el teorema 6 si se miden como caminos más cortos en la red, y qué cambia si se miden en un solo sentido de calles con dirección única?

---

## Notación

Sea $P$ el conjunto de las $n = 60$ policlínicas, y $t(u, v)$ el tiempo de viaje de $u$ a $v$, el del camino más rápido por la red de calles. Lo que importa para una ambulancia es el tiempo **desde la base hasta la policlínica**, $t(\text{base}, p)$.

## (a) El menor número de bases: set cover

**Modelo.** El universo es $U = P$. Cada policlínica $j$ define un conjunto

$$S_j = \{\, i \in P : t(j, i) \le 10 \,\},$$

las policlínicas a las que una base en $j$ llega en 10 minutos. Todos tienen costo 1. Un conjunto de bases $B$ deja a toda policlínica a 10 minutos o menos si y solo si $\bigcup_{j \in B} S_j = U$. Minimizar $|B|$ es exactamente **set cover sin pesos**, de la §10. Se puede ver también como conjunto dominante en el grafo "a 10 minutos o menos".

**Algoritmo y garantía.** Usaría el goloso de la §10 con costos 1, que en cada paso elige la base que cubre más policlínicas todavía descubiertas. Por el teorema 9, usa a lo sumo

$$H_{60} \cdot \mathrm{OPT} \approx 4.68 \cdot \mathrm{OPT}$$

bases. Mejor aún, $H_d \cdot \mathrm{OPT}$, donde $d$ es el mayor $|S_j|$, porque en la demostración del teorema 9 cada conjunto del óptimo paga a lo sumo $c_S H_{|S|}$. El tiempo es polinomial: calcular los tiempos cuesta un Dijkstra por policlínica, y el goloso hace a lo sumo 60 pasos. El teorema 9 **no usa ninguna propiedad de los tiempos**, ni simetría ni desigualdad triangular, así que esta garantía vale igual con calles de un solo sentido. Además, no se puede esperar algo esencialmente mejor en general, porque aproximar set cover mejor que $(1 - \varepsilon)\ln n$ es NP-duro (§11). Con solo 60 policlínicas, en la práctica también se puede calcular el óptimo exacto por ramificación, y el script lo hace.

**Una alternativa si se aflojan los 10 minutos.** Elegir una policlínica descubierta, ponerle base y dar por cubierto todo lo que está a 20 minutos o menos, y repetir.

**Lema A.** Si los tiempos son una métrica, este procedimiento usa a lo sumo $\mathrm{OPT}(10)$ bases, el óptimo de (a), con peor tiempo a lo sumo 20.

**Demostración.** Las policlínicas elegidas están a más de 20 minutos entre sí, porque cada una estaba descubierta cuando se eligió. Si dos de ellas, $x$ e $y$, quedaran a 10 minutos o menos de la misma base óptima $b$, entonces $t(x, y) \le t(x, b) + t(b, y) \le 20$, por la simetría y la desigualdad triangular. Eso es una contradicción. Así que cada base óptima atiende a lo sumo a una elegida, y hay a lo sumo $\mathrm{OPT}(10)$ elegidas. $\square$

Es la misma cuenta que la del teorema 6, y depende de la misma hipótesis. Solo es útil si la dirección acepta 20 minutos en lugar de 10.

## (b) Seis bases y el menor peor tiempo: k-center

**Modelo.** Se buscan $C \subseteq P$ con $|C| = 6$ que minimicen

$$r(C) = \max_{p \in P}\ \min_{c \in C} t(c, p).$$

Es **k-center** de la §8, con $k = 6$ y los puntos candidatos a centro igual a los puntos que hay que atender.

**Algoritmo y garantía.** Usaría el más lejano de la §8: empezar con cualquier policlínica y agregar cada vez la que está más lejos de las bases ya elegidas, hasta tener 6. Si $t$ es una métrica, el teorema 6 garantiza que $r(C) \le 2\,\mathrm{OPT}$, en tiempo $O(nk)$, sin contar el cálculo de los tiempos. Por el teorema 7, ningún algoritmo polinomial garantiza menos que 2 en general, salvo que P = NP. Con 60 policlínicas y 6 bases, el óptimo exacto también es calculable, recorriendo los radios posibles y resolviendo para cada uno un set cover con a lo sumo 6 conjuntos. Así lo calcula el script para comparar.

**Relación entre (a) y (b).** Las dos versiones son el mismo problema visto desde lados distintos. El óptimo de (b) es el menor $r$ tal que el set cover de (a) con umbral $r$ tiene solución con 6 bases o menos.

## ¿Cumplen los tiempos la hipótesis del teorema 6?

El teorema 6 necesita que $t$ sea una **métrica**: $t(u, u) = 0$, $t(u, v) > 0$ si $u \ne v$, simetría, y desigualdad triangular.

**Con calles de doble sentido, sí.**

- *Desigualdad triangular.* $t(x, z) \le t(x, y) + t(y, z)$, porque un camino rápido de $x$ a $y$ seguido de uno de $y$ a $z$ es *un* camino de $x$ a $z$, y el más rápido no puede tardar más que ese. Esto vale para cualquier red con tiempos no negativos, por ser tiempos de caminos más cortos.
- *Simetría.* Si toda cuadra se recorre en el mismo tiempo en los dos sentidos, el camino de $u$ a $v$ recorrido al revés es un camino de $v$ a $u$ del mismo tiempo, así que $t(u, v) = t(v, u)$.
- *Positividad.* Si cada cuadra tarda más de 0 y no hay dos policlínicas en la misma esquina, $t(u, v) > 0$ entre policlínicas distintas.

Hay una salvedad práctica. Si los tiempos de ida y vuelta de una misma calle difieren, por ejemplo por pendientes o por el tráfico de la hora, la simetría falla aunque no haya calles de sentido único.

**Con calles de sentido único, la desigualdad triangular se mantiene, pero se pierde la simetría.** Los tiempos de caminos más cortos en una red dirigida siguen cumpliendo $t(x, z) \le t(x, y) + t(y, z)$, con el mismo argumento de concatenar caminos, pero $t(u, v) \ne t(v, u)$ en general. La demostración del teorema 6 se cae en el paso

$$r \le t(x, y) \le t(x, c^*) + t(c^*, y),$$

porque lo que se sabe de $x$ e $y$ es que están cerca **desde** su base óptima: $t(c^*, x) \le \mathrm{OPT}$ y $t(c^*, y) \le \mathrm{OPT}$. El término $t(x, c^*)$ va en el sentido contrario y puede ser enorme. Además, el certificado del más lejano mide distancias entre centros en un sentido fijo, y ya no da cota del óptimo.

**Ejemplo.** Tres policlínicas $a, b, c$, con calles $b \to a$ y $b \to c$ de 1 minuto, y calles de vuelta $a \to b$ y $c \to b$ de $L$ minutos, por un desvío largo de sentido único. Los tiempos cumplen la desigualdad triangular. Con $k = 1$, la base óptima es $b$, con peor tiempo 1. El más lejano empieza en $a$ y llega a $c$ en $t(a, c) = L + 1$. La razón es $L + 1$, sin cota. El script lo comprueba con $L = 5, 20, 100$, donde la razón es 6, 21 y 101.

**Qué cambia en la práctica.**

- **(a)** **No cambia nada**: se define $S_j$ con $t(j, i)$, en el sentido base → policlínica, y el goloso mantiene su garantía $H_n$, que nunca usó la métrica. Lo que se pierde es la alternativa del lema A.
- **(b)** El más lejano **pierde su garantía de 2**. Un remedio es simetrizar con $t'(u, v) = \max\{t(u, v), t(v, u)\}$, que sí es una métrica, porque el máximo de dos funciones que cumplen la desigualdad triangular la cumple. El más lejano sobre $t'$ da un peor tiempo real a lo sumo $2\,\mathrm{OPT}'$, donde $\mathrm{OPT}'$ es el óptimo con tiempos de ida y vuelta. Pero $\mathrm{OPT}'$ puede ser mucho mayor que el óptimo real: en el ejemplo de arriba, $\mathrm{OPT}' = L$ y $\mathrm{OPT} = 1$. Con asimetría fuerte no hay una garantía constante para este algoritmo. Si la asimetría es moderada, con $t(v, u) \le \beta\, t(u, v)$ siempre, la misma demostración da $r \le (1 + \beta)\,\mathrm{OPT}$: $t(x, c^*) \le \beta\, t(c^*, x) \le \beta\,\mathrm{OPT}$.

## Comprobación con código

`extra 10/generate.py` construye una ciudad sintética. Es una cuadrícula de $15 \times 15$ esquinas, con cada cuadra de 1 a 3 minutos y 60 esquinas al azar como policlínicas. Calcula los tiempos con Dijkstra y compara cada algoritmo con el óptimo exacto.

| | doble sentido | 40 % de sentido único |
|---|---|---|
| pares con $t(u,v) \ne t(v,u)$ | 0 de 1770 | 1465 de 1770 |
| ternas que violan la desigualdad triangular | 0 | 0 |
| (a) goloso / óptimo (bases a 10 minutos o menos) | 6 / 5 | 7 / 6 |
| (a) radio doble: bases y peor tiempo | 3 bases, 18 min | 4 bases, 17 min |
| (b) más lejano / óptimo (peor tiempo, 6 bases) | 11 / 9 min ($1.22$) | 12 / 10 min ($1.20$) |

Con sentido único, el más lejano aplicado sobre la simetrización $t'$ da un peor tiempo real de 12 minutos (14 en $t'$, por debajo de $2\,\mathrm{OPT}' = 24$), frente a un óptimo real de 10. En otras 12 ciudades, con 25 policlínicas y $k = 4$, la peor razón del más lejano fue 1.56 con doble sentido y 1.92 con un 60 % de sentido único.

En calles al azar, la asimetría rara vez es extrema. Por eso hay que construir el ejemplo dirigido de razón $L + 1$ para ver que la garantía realmente se pierde.

**Conclusión.**

- **(a)** es set cover con conjuntos "a 10 minutos o menos de la base $j$". El goloso de la §10 garantiza a lo sumo $H_{60} \approx 4.68$ veces el número mínimo de bases, sin pedir nada a los tiempos.
- **(b)** es k-center con $k = 6$. El más lejano garantiza un peor tiempo a lo sumo el doble del óptimo, y por el teorema 7 no se puede garantizar menos.
- **Los tiempos por la red.** Con calles de doble sentido, los tiempos medidos como caminos más cortos son una métrica, y el teorema 6 se aplica. Con calles de sentido único se mantiene la desigualdad triangular, pero se pierde la simetría. Con eso cae el paso $t(x, y) \le t(x, c^*) + t(c^*, y)$ y la garantía de 2 de (b), mientras que (a) no cambia.

El experimento respalda estas afirmaciones, pero no las sustituye.

## Código

**`fig1_ciudad.png` (la ciudad).** La ciudad sintética con las policlínicas en azul.

1. **(a)** Las 6 bases del goloso, en rojo, y las 5 del óptimo, en verde.
2. **(b)** Las 6 bases del más lejano, con peor tiempo de 11 minutos, y las óptimas, con 9 minutos.
3. **Sentido único.** La misma ciudad con las cuadras de sentido único en naranja, donde el más lejano tiene peor tiempo de 12 minutos y el óptimo 10.
