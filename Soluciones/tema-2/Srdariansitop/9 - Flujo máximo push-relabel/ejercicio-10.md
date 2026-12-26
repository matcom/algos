# Pregunta 10: 

**Cambio de hipótesis.** Inicializa con $h(s) = k$ en lugar de $V$. ¿Para qué valores de $k$ sigue siendo correcto? Explora con el oráculo de la §4 y demuestra lo que encuentres. ¿Cómo cambian las cotas de las §6 a §8?

---

## Qué sigue valiendo con cualquier $k \ge 0$

Con $h(s) = k$ el algoritmo es el mismo; solo cambia la altura de $s$. Repasamos qué partes del capítulo no dependen del valor de $V$:

- **El invariante (§3)**, con $h(s) = k$ en lugar de $V$. Al empezar, las aristas que salen de $s$ están saturadas y no son residuales; las que entran a $s$ salen de vértices a altura 0, y $0 \le k + 1$. Empujar y reetiquetar se tratan igual que en la §3. Y las alturas nunca bajan.
- **El lema del camino de vuelta (§4)** no usa alturas: todo activo tiene un camino residual a $s$.
- **La terminación.** El lema de la §6 da, con la misma demostración, $h(u) \le h(s) + (V - 1) = k + V - 1$. Las alturas están acotadas, y las cuentas de las §6 a §8 (con los números cambiados, ver al final) dicen que el algoritmo termina. Al terminar no hay activos, así que el preflujo es un flujo.

Lo único que depende de $k$ es la última línea de la §4: que al terminar no quede camino residual de $s$ a $t$. Un flujo sin camino de aumento es máximo, y uno con camino de aumento no lo es. Así que **$k$ es correcto exactamente cuando garantiza que al terminar no hay camino residual de $s$ a $t$**. El script comprueba esa equivalencia en todas las corridas: el flujo coincide con el oráculo si y solo si no queda camino.

## Exploración

El script corre el genérico del capítulo (parámetro `h_s`) sobre 3 000 redes al azar de 3 a 8 vértices, con cada $k$ de 0 a $2V$, y compara con el corte mínimo por fuerza bruta. Los fallos:

| $V$ | $k = 0$ | 1 | 2 | 3 | $k \ge V - 2$ |
|---|---|---|---|---|---|
| 3 | 92 | | | | 0 |
| 4 | 118 | 9 | | | 0 |
| 5 | 119 | 10 | 2 | | 0 |
| 6 | 119 | 16 | 0 | 0 | 0 |
| 7 | 137 | 17 | 3 | 0 | 0 |
| 8 | 113 | 25 | 3 | 0 | 0 |

Dos cosas se ven: **con $k \ge V - 2$ no falla nunca**, y por debajo los fallos son cada vez más raros al acercarse a $V - 2$. En redes al azar, $k = V - 3$ solo falló para $V \le 5$. Pero búsquedas más largas encontraron redes donde $k = V - 3$ falla para $V = 3, 4, 5, 6, 7$, y el script las verifica.

## $k \ge V - 2$ es correcto

**Lema.** En todo momento, si $(s, w)$ es una arista residual, entonces $w \ne t$ y $h(w) \ge k + 1$.

*Demostración.*

1. Al terminar la inicialización, ninguna arista residual sale de $s$: las aristas originales de $s$ están saturadas, y las inversas de las aristas que entran a $s$ tienen capacidad residual igual a su flujo, que es 0.
2. La capacidad residual de una arista $(s, w)$ solo crece con un empuje en sentido contrario, de $w$ a $s$, por la arista pareja. Ese empuje exige que $w$ sea activo, así que $w \ne t$ ($t$ nunca empuja), y que $h(w) = h(s) + 1 = k + 1$ en ese momento.
3. Las alturas nunca bajan, así que desde entonces $h(w) \ge k + 1$. Y la arista sigue siendo de $s$ a ese mismo $w \ne t$. $\square$

**Teorema.** Si $k \ge V - 2$, al terminar el genérico con $h(s) = k$ no hay camino residual de $s$ a $t$, y el flujo es máximo.

*Demostración.*

1. Supongamos que hay uno, y tomémoslo simple: $s = w_0, w_1, \dots, w_m = t$.
2. Por el lema, $w_1 \ne t$ y $h(w_1) \ge k + 1 \ge V - 1$.
3. El tramo $w_1, \dots, w_m$ es simple y no pasa por $s$: tiene a lo sumo $V - 1$ vértices y $V - 2$ aristas. Por el invariante sumado sobre ese tramo, $h(w_1) \le h(t) + (V - 2) = V - 2$.
4. Los pasos 2 y 3 se contradicen. No hay camino de aumento y, por Max-Flow Min-Cut, el flujo es máximo. $\blacksquare$

**¿Por qué la §4 pide más?** La última línea de la §4 cuenta todo el camino, $h(s) \le h(t) + (V - 1)$, y por eso necesita $h(s) \ge V$. Pero la primera arista de un camino residual que sale de $s$ es especial: solo existe si su otro extremo devolvió exceso a $s$, y para eso tuvo que subir por encima de $s$. Contar desde $w_1$, que está a altura $\ge k + 1$, ahorra dos unidades: una por la arista $(s, w_1)$ que no hay que recorrer, y otra porque $w_1$ está un escalón **por encima** de $s$.

El script comprueba el lema con `assert` en cada estado de cada corrida (todas las redes, todos los $k$).

## $k \le V - 3$ no es correcto en general

**Contraejemplo con $V = 4$ y $k = 1$.** Vértices $s, a, b, t$, todas las aristas de capacidad 1, creadas en este orden: $a \to s$, $b \to a$, $s \to b$, $b \to t$. El flujo máximo es 1, por $s \to b \to t$. El genérico con $h(s) = 1$:

1. Satura $s \to b$: $e(b) = 1$.
2. Reetiqueta $b$: sus aristas residuales llevan a $a$ (altura 0), a $s$ (1) y a $t$ (0), así que $h(b) = 1$. La primera admisible en su lista es $b \to a$, creada antes que $b \to t$.
3. Empuja la unidad a $a$ (saturante).
4. Reetiqueta $a$: sus residuales son $a \to s$ (altura 1) y la inversa $a \to b$ (altura 1), así que $h(a) = 2 = k + 1$.
5. Empuja la unidad a $s$ por $a \to s$ (saturante). No quedan activos.

Termina con flujo 0 y alturas $(1, 2, 1, 0)$. Queda el camino residual $s \to a \to b \to t$ (inversas de $a \to s$ y de $b \to a$, y $b \to t$): el lema se cumple ($h(a) = 2 = k + 1$), pero el tramo $a \to b \to t$ tiene 2 aristas y $h(a) = 2 \le 0 + 2$ no da contradicción. Con $k = V - 2 = 2$, en cambio, $a$ tendría que subir a 3, y el tramo de 2 aristas no lo permite.

**Más vértices.** El script verifica redes en que $k = V - 3$ falla para $V = 3, 4, 5, 6, 7$ (la de $V = 3$ es $s \to a \to t$ con $k = 0$; las demás están en `generate.py`). En las de $V = 5$, $6$ y $7$ fallan además todos los $k$ menores, y en la de $V = 4$ también $k = 0$. Agregar vértices aislados no cambia la ejecución: el script lo comprueba hasta $V = 12$. Entonces, **para todo $V$ y todo $k \le \min(4, V - 3)$ hay una red de $V$ vértices en que $h(s) = k$ da un flujo que no es máximo**: se toma el contraejemplo de $k + 3$ vértices y se le agregan $V - k - 3$ vértices aislados.

Lo que **no** demostramos: que para cada $V$ grande y cada $k$ entre 5 y $V - 3$ exista una red que falle. Los datos apuntan a que sí, pero no encontramos una familia general, y no lo afirmamos. Lo que sí está demostrado es que el umbral exacto entre "siempre correcto" y "no siempre correcto" está en $V - 2$ para $V \le 7$, y que $V - 2$ siempre es correcto. La §5 es un caso particular de lo que pasa por debajo: allí $k = d(s, t)$, que suele ser mucho menor que $V - 2$.

## Cómo cambian las cotas de las §6 a §8

Sea $H = k + V - 1$ la cota de alturas (§6 con $h(s) = k$). Las tres demostraciones solo usan la cota de alturas, así que se repiten cambiando $2V - 1$ por $H$:

| | con $h(s) = V$ (capítulo) | con $h(s) = k$ |
|---|---|---|
| altura máxima (§6) | $2V - 1$ | $H = k + V - 1$ |
| reetiquetados (§6) | $(2V - 1)(V - 2)$ | $H\,(V - 2)$ |
| saturantes por par (§7) | $2V - 1$ | $H$ |
| saturantes en total (§7) | $(2V - 1)E$ | $H\,E$ |
| no saturantes (§8) | $(2V - 1)(V - 2) + (2V - 1) \cdot 2VE$ | $H(V - 2) + H \cdot H E$ |

En la §7, la suma $h(u) + h(v)$ sobre un par empieza en al menos 1, no pasa de $2H - 1$ y sube de a 2: a lo sumo $H$ saturantes por par. En la §8, cada saturante que activa sube $\Phi$ a lo sumo $H$, y hay a lo sumo $HE$ saturantes.

- Con $k = V - 2$, $H = 2V - 3$: las cotas mejoran un poco en la constante.
- Con $k$ grande, las cotas crecen, linealmente en $k$ las de reetiquetados y saturantes, y como $k^2$ la de no saturantes. **El costo real también crece**: devolver exceso a $s$ exige subir por encima de $k$. En un embudo con $V = 30$, los reetiquetados pasan de 448 con $k = V - 2$ a 485 con $k = V$, 907 con $k = 2V$ y 2 131 con $k = 5V$; saturantes y no saturantes también crecen linealmente (de 160 a 758 y de 504 a 2 200 entre $k = 28$ y $k = 150$). Elegir $k$ mayor que $V - 2$ no gana nada y cuesta.

**Conclusión.** Con $h(s) = k$ el invariante, el camino de vuelta y la terminación siguen valiendo para cualquier $k \ge 0$, y la correctitud depende solo de que al terminar no quede camino de aumento. Eso está garantizado para todo $k \ge V - 2$: la primera arista de un camino residual desde $s$ lleva a un vértice que subió por encima de $s$, a altura $\ge k + 1$, y desde él el camino hasta $t$ tiene a lo sumo $V - 2$ aristas. Para $k \le V - 3$ hay contraejemplos (verificados para $V \le 7$ y, con vértices aislados, para todo $V$ si $k \le 4$). Las cotas de las §6 a §8 se repiten cambiando $2V - 1$ por $k + V - 1$, y el costo medido crece con $k$.

## Código

`extra 10/generate.py` usa el `generico` del capítulo con su parámetro `h_s` y el corte mínimo por fuerza bruta de la §4. La salida está en `salida.txt`.

**`fig1_fallos_por_k.png` (exploración).** Para cada $V$ de 3 a 8 y cada $k$ de 0 a $2V$, cuántas de las redes al azar dieron un flujo que no es máximo, con el color según la fracción. La línea verde separa $k \ge V - 2$, donde el teorema garantiza que no hay fallos. Respalda la demostración, pero no la sustituye.

**`fig2_contraejemplo.png` (el contraejemplo).** La red de 4 vértices a las alturas finales con $k = 1$ y, al lado, su red residual final, con el camino de aumento $s \to a \to b \to t$ en rojo.

**`fig3_costo_segun_k.png` (el costo).** En el embudo con $V = 30$, los reetiquetados medidos para $k$ de $V - 2$ a $5V$, contra la cota $(k + V - 1)(V - 2)$. Los dos crecen linealmente con $k$.
