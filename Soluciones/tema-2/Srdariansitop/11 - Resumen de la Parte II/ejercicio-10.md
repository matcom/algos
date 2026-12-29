# Pregunta 10: 

**[modelar] ★** (capítulos 10 y 13) Hay $n$ tareas de duración 1, la tarea $i$ con plazo $d_i$ y penalización $w_i$, y ahora hay $m$ máquinas iguales. (a) Modela la factibilidad de un conjunto como un emparejamiento bipartito entre tareas y turnos $(\text{máquina}, \text{instante})$. (b) Generaliza el Lema 3 del capítulo 10: demuestra que $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$. Para la dirección difícil, usa Max-Flow Min-Cut del capítulo 13 sobre la red de (a). (c) Demuestra que los conjuntos factibles forman un matroide. (d) Da el algoritmo que minimiza la penalización total y su costo, con dos oráculos: el conteo de (b) y Hopcroft-Karp sobre la red de (a). Da el costo de cada uno por consulta y en total. ¿Cuál conviene?

---

**Modelo.** Hay $m \ge 1$ máquinas iguales y el tiempo está partido en instantes $1, 2, \dots$: una tarea puesta en el **turno** $(j, \tau)$ ocupa la máquina $j$ durante $[\tau - 1, \tau)$ y termina en $\tau$. Los plazos $d_i$ son enteros. Un conjunto $S$ es **factible** si sus tareas se pueden poner en turnos distintos con $\tau \le d_i$ para cada una. Como en el capítulo 10, §8, $N_t(S)$ es el número de tareas de $S$ con $d_i \le t$, y la penalización $w_i \ge 0$ se paga si la tarea $i$ termina después de $d_i$. Como $|S| \le n$, ninguna tarea necesita un instante mayor que $n$, así que los plazos mayores que $n$ se pueden truncar a $n$ (por (b), la condición con $t \ge n$ se cumple sola: $N_t(S) \le n \le mt$).

**Ejemplo** que usamos en todo el ejercicio: $m = 2$ y ocho tareas.

| tarea | $a$ | $b$ | $c$ | $d$ | $e$ | $f$ | $g$ | $h$ |
|---|---|---|---|---|---|---|---|---|
| $d_i$ | 1 | 1 | 2 | 1 | 2 | 3 | 2 | 3 |
| $w_i$ | 70 | 60 | 50 | 40 | 30 | 25 | 20 | 10 |

## (a) La factibilidad como emparejamiento bipartito

Sea $T = \max_i \min(d_i, n)$. El grafo bipartito tiene a la izquierda las tareas de $S$ y a la derecha los $mT$ turnos $(j, \tau)$, con una arista entre la tarea $i$ y el turno $(j, \tau)$ si y solo si $\tau \le d_i$.

**Lema 1.** $S$ es factible si y solo si el grafo tiene un emparejamiento que cubre a todas las tareas de $S$.

*Demostración.* Un horario a tiempo pone cada tarea en un turno distinto con $\tau \le d_i$: las parejas (tarea, turno) son aristas del grafo y no comparten extremos, así que forman un emparejamiento que cubre $S$. Al revés, un emparejamiento que cubre $S$ le da a cada tarea un turno propio con $\tau \le d_i$, y poner cada tarea en su turno es un horario a tiempo, porque dos tareas nunca comparten turno. $\square$

**La red** es la del capítulo 13, §12: una fuente $s$ con un arco $s \to i$ de capacidad 1 a cada tarea, los arcos $i \to (j, \tau)$ del grafo con capacidad 1, y un arco $(j, \tau) \to t$ de capacidad 1 desde cada turno. Por la integralidad (§4), $S$ es factible si y solo si el flujo máximo vale $|S|$. Es una red unitaria: cada tarea tiene una sola entrada y cada turno una sola salida.

En el ejemplo, las seis tareas $a, b, c, e, f, h$ se emparejan con los seis turnos: $a$ y $b$ en el instante 1, $c$ y $e$ en el 2, $f$ y $h$ en el 3. Con las ocho tareas, el emparejamiento máximo tiene 6 (hay solo 6 turnos con $\tau \le 3$).

## (b) $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$

**Teorema 1.** $S$ es factible si y solo si $N_t(S) \le m t$ para todo entero $t \ge 0$.

*Demostración.*

(⇒) Las $N_t(S)$ tareas con plazo a lo sumo $t$ tienen que ir en turnos distintos con $\tau \le t$, y de esos hay exactamente $mt$.

(⇐) Supongamos $N_t(S) \le mt$ para todo $t$. Con $t = 0$, ninguna tarea de $S$ tiene $d_i \le 0$, así que todas tienen al menos una arista.

1. *Una red con las mismas soluciones.* Cambiamos la capacidad de los arcos $i \to (j, \tau)$ de 1 a $\infty$. Los flujos factibles no cambian: por conservación, lo que sale de la tarea $i$ es lo que entra, a lo sumo 1, así que ningún arco del medio lleva más de 1 en ninguna de las dos redes. En particular, el flujo máximo vale lo mismo.
2. *Todo corte finito tiene capacidad al menos $|S|$.* Sea $(X, \bar X)$ un corte con $s \in X$ y $t \in \bar X$, de capacidad finita. Sean $S_X$ las tareas en $X$ y $S_{\bar X}$ las demás.
   - Los arcos $s \to i$ con $i \in S_{\bar X}$ cruzan el corte: aportan $|S_{\bar X}|$.
   - Si $S_X = \varnothing$, ya está: la capacidad es al menos $|S_{\bar X}| = |S|$.
   - Si no, sea $D = \max_{i \in S_X} \min(d_i, n)$ y sea $i^*$ una tarea de $S_X$ que lo alcanza. Como el corte es finito, ningún arco $\infty$ lo cruza, así que todos los turnos vecinos de $i^*$, los $mD$ turnos con $\tau \le D$, están en $X$. Cada uno tiene su arco hacia $t \in \bar X$, que cruza el corte: aportan $mD$.
   - Todas las tareas de $S_X$ tienen plazo (truncado) a lo sumo $D$, así que $|S_X| \le N_D(S) \le mD$ por la hipótesis.

   Sumando, la capacidad es al menos $|S_{\bar X}| + mD \ge |S_{\bar X}| + |S_X| = |S|$.
3. *Conclusión.* El corte $X = \{s\}$ tiene capacidad $|S|$, así que el corte mínimo vale $|S|$. Por Max-Flow Min-Cut (capítulo 13, §6), el flujo máximo de la red del paso 1, y por lo tanto el de la red de (a), vale $|S|$. Por la integralidad hay un flujo máximo entero, que es un emparejamiento que cubre $S$, y por el Lema 1, $S$ es factible. $\blacksquare$

Con $m = 1$ es el Lema 3 del capítulo 10. En el ejemplo, con las seis tareas aceptadas $N_1 = 2 \le 2$, $N_2 = 4 \le 4$ y $N_3 = 6 \le 6$; con las ocho, $N_1 = 3 > 2$.

**Un horario explícito.** Si $N_t(S) \le mt$ para todo $t$, ordenar $S$ por plazo y poner la $k$-ésima tarea ($k = 1, 2, \dots$) en el instante $\lceil k/m \rceil$, en la máquina $((k-1) \bmod m) + 1$, la termina a tiempo: si su plazo es $d$, hay al menos $k$ tareas con plazo $\le d$, así que $k \le N_d(S) \le md$, y como $d$ es entero, $\lceil k/m \rceil \le d$. Es la otra demostración de (⇐), sin flujos, y es la que usa (d) para armar el horario.

## (c) Los conjuntos factibles forman un matroide

**Teorema 2.** Los conjuntos factibles son los independientes de un matroide.

*Demostración.* Usamos la caracterización del Teorema 1.

- **(I1)** $\varnothing$ es factible: $N_t(\varnothing) = 0 \le mt$.
- **(I2)** Si $B \subseteq A$, entonces $N_t(B) \le N_t(A) \le mt$ para todo $t$.
- **(I3)** Sean $A$ y $B$ factibles con $|A| < |B|$. Sea la **holgura** $h(t) = mt - N_t(A) \ge 0$, y sea $t_0$ el mayor $t \in \{0, 1, \dots, n\}$ con $h(t_0) = 0$; existe, porque $h(0) = 0$.
  1. *$B$ tiene más tareas que $A$ con plazo mayor que $t_0$.* Como $h(t_0) = 0$, $N_{t_0}(B) \le m t_0 = N_{t_0}(A)$. Entonces
     $$|B| - N_{t_0}(B) \ \ge\ |B| - N_{t_0}(A)\ >\ |A| - N_{t_0}(A).$$
     El lado izquierdo cuenta las tareas de $B$ con plazo mayor que $t_0$, y el derecho las de $A$. Así que hay una tarea $x \in B \setminus A$ con $d_x > t_0$.
  2. *$A \cup \{x\}$ es factible.* Agregar $x$ sube $N_t$ en 1 solo para $t \ge d_x$, y no cambia nada para $t < d_x$. Para $t_0 < t \le n$, $h(t) \ge 1$ por la elección de $t_0$, así que $N_t(A \cup \{x\}) = N_t(A) + 1 \le mt$ para todo $t \ge d_x$ hasta $n$. Para $t > n$, $N_t \le n \le mt$. Por el Teorema 1, $A \cup \{x\}$ es factible. $\blacksquare$

Con $m = 1$ es el Lema 4 del capítulo 10. (También sale de que es un matroide transversal, la familia de los conjuntos de tareas que se pueden emparejar en el grafo de (a); el argumento con la holgura es directo y usa solo el conteo.) El script comprueba (I3) por fuerza bruta en 400 instancias al azar (hasta 6 tareas, $m$ de 1 a 3) sin fallas.

## (d) El algoritmo que minimiza la penalización

**Minimizar la penalización es maximizar el peso de un factible.** En un horario cualquiera, las tareas que terminan a tiempo forman un conjunto factible $F$, y la penalización es $w(\text{todas}) - w(F)$. Al revés, dado un factible $F$, se pone $F$ a tiempo con el horario explícito de (b) y las demás en los turnos que quedan después, y se paga exactamente $w(\text{todas}) - w(F)$. Entonces la penalización mínima es $w(\text{todas}) - \max_F w(F)$.

**El algoritmo** es el goloso del capítulo 10, §1 sobre el matroide de (c), que por el Teorema 1 de ese capítulo da un independiente de peso máximo:

```
ordenar las tareas por w_i de mayor a menor
A ← ∅
para cada tarea x en ese orden:
    si cabe(A ∪ {x}):  A ← A ∪ {x}
poner A con el horario de (b) y las demás después
```

**En el ejemplo** ($m = 2$): $a$, $b$ y $c$ entran. $d$ se rechaza porque daría $N_1 = 3 > 2$. $e$ entra ($N_2 = 4 \le 4$) y $f$ entra ($N_3 = 5 \le 6$). $g$ se rechaza porque daría $N_2 = 5 > 4$. $h$ entra ($N_3 = 6 \le 6$). Quedan $a, b$ en el instante 1, $c, e$ en el 2 y $f, h$ en el 3, con $d$ y $g$ tarde: penalización $40 + 20 = 60$, igual que la fuerza bruta.

**Los oráculos y su costo.** Ordenar cuesta $O(n \log n)$, y el goloso hace $n$ consultas.

1. **El conteo de (b).** Con los plazos truncados a $n$, se cuentan las tareas por plazo en un arreglo de $n + 1$ casillas y se recorren las sumas acumuladas comparando con $mt$, como el `cabe` del capítulo 10, §8. Cuesta $O(n)$ por consulta y $O(n^2)$ en total.
2. **Hopcroft-Karp sobre la red de (a).** La red de $A \cup \{x\}$ tiene $V \le n + mn + 2 = O(mn)$ vértices y $E \le n + m n^2 + mn = O(mn^2)$ arcos (cada tarea tiene hasta $mn$ turnos). Es unitaria, así que Hopcroft-Karp cuesta $O(E\sqrt V) = O(mn^2\sqrt{mn})$ por consulta, y $O(m^{3/2} n^{7/2})$ en total. Guardar el emparejamiento entre consultas y buscar un solo camino de aumento por consulta ($O(E)$) lo baja a $O(mn^3)$ en total, todavía mucho más que $O(n^2)$. (Truncar los plazos a $\lceil n/m \rceil$, que también es válido por (b), deja unos $n$ turnos y $E = O(n^2)$, y aun así cada consulta cuesta más que el conteo.)

**Conviene el conteo.** Mide exactamente lo que importa, sin construir la red, y cuesta $O(n)$ contra $O(mn^2\sqrt{mn})$ por consulta. Se puede mejorar todavía: por (b), si $A$ es factible, $A \cup \{x\}$ lo es si y solo si la holgura $mt - N_t(A)$ es al menos 1 para todo $t \ge d_x$; un árbol de segmentos con suma en un rango y mínimo en un rango responde eso en $O(\log n)$ y lo actualiza en $O(\log n)$ al aceptar, y el goloso queda en $O(n \log n)$. Hopcroft-Karp sirve cuando los turnos no son intercambiables (máquinas distintas, turnos prohibidos), donde el conteo deja de valer.

**Medido** ($m = 3$, plazos al azar en $1..\lfloor n/3 \rfloor$, penalizaciones en $1..1000$; los tres oráculos aceptan las mismas tareas):

| $n$ | conteo | árbol de segmentos | Hopcroft-Karp | aristas examinadas por H-K |
|---|---|---|---|---|
| 50 | 0.0005 s | 0.0003 s | 0.0300 s | 158 006 |
| 100 | 0.0017 s | 0.0008 s | 0.3000 s | 1 765 008 |
| 200 | 0.0056 s | 0.0015 s | 3.0295 s | 17 277 123 |
| 400 | 0.0257 s | 0.0040 s | | |
| 800 | 0.1140 s | 0.0095 s | | |
| 1 600 | 0.4767 s | 0.0212 s | | |
| 3 200 | | 0.0521 s | | |

Con $n = 200$, Hopcroft-Karp tarda unas 540 veces lo que el conteo, y sus aristas examinadas crecen 11.2 y 9.8 veces en las dos duplicaciones de $n$, como $n^{3.3}$ a $n^{3.5}$: lo que da la cota $n \cdot O(E\sqrt V)$ con $E \approx n^2$. El conteo crece como $n^2$ (unas 4 veces por duplicación a partir de $n = 400$) y el árbol casi linealmente. Los tiempos cambian entre ejecuciones; el orden entre los tres no.

En 500 instancias al azar (hasta 9 tareas, $m$ de 1 a 3), los tres oráculos dan la penalización mínima de la fuerza bruta. El conteo coincide con Hopcroft-Karp en 3 000 conjuntos al azar y con la fuerza bruta (todas las asignaciones a turnos) en los de hasta 5 tareas.

**Conclusión.** Con $m$ máquinas, un conjunto es factible si y solo si sus tareas se emparejan con turnos (máquina, instante) de instante no mayor que su plazo, y eso pasa si y solo si $N_t(S) \le mt$ para todo $t$: la dirección difícil sale de que todo corte de la red mide al menos $|S|$. La holgura $mt - N_t$ da el intercambio, y los factibles forman un matroide. El goloso por penalización decreciente minimiza la penalización total; con el conteo cuesta $O(n)$ por consulta y $O(n^2)$ en total (y $O(n \log n)$ con un árbol de segmentos), y con Hopcroft-Karp $O(mn^2\sqrt{mn})$ por consulta. Conviene el conteo.

## Código

`extra 10/generate.py` implementa el conteo, Hopcroft-Karp sobre la red de turnos, la fuerza bruta de las asignaciones, el árbol de segmentos de la holgura y el goloso con los tres oráculos. Comprueba el Teorema 1, (I3) y el goloso contra la fuerza bruta. La salida está en `salida.txt`. Las pruebas respaldan las demostraciones, pero no las sustituyen.

**`fig1_turnos_y_conteo.png` (a y b).** A la izquierda, las ocho tareas del ejemplo y los seis turnos de las dos máquinas, con todas las aristas $\tau \le d_i$ (gris), el horario de las aceptadas (azul) y las rechazadas $d$ y $g$ (rojo). A la derecha, $N_t$ de las aceptadas y de todas contra $m t$: las aceptadas tocan la recta sin pasarla, y todas juntas la pasan desde $t = 1$.

**`fig2_oraculos.png` (d).** A la izquierda, el tiempo total del goloso con los tres oráculos, en escala logarítmica. A la derecha, las aristas examinadas por Hopcroft-Karp en todo el goloso, contra $mn^3$ y $n^2$.
