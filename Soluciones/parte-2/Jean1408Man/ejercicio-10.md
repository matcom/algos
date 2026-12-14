# Ejercicio 10: tareas con plazos en m máquinas

## Enunciado

**[modelar] ★** (capítulos 10 y 13) Hay $n$ tareas de duración 1, la tarea $i$ con
plazo $d_i$ y penalización $w_i$, y ahora hay $m$ máquinas iguales. (a) Modela la
factibilidad de un conjunto como un emparejamiento bipartito entre tareas y turnos
$(\text{máquina}, \text{instante})$. (b) Generaliza el Lema 3 del capítulo 10:
demuestra que $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$. Para la
dirección difícil, usa Max-Flow Min-Cut del capítulo 13 sobre la red de (a).
(c) Demuestra que los conjuntos factibles forman un matroide. (d) Da el algoritmo
que minimiza la penalización total y su costo, con dos oráculos: el conteo de (b) y
Hopcroft-Karp sobre la red de (a). Da el costo de cada uno por consulta y en
total. ¿Cuál conviene?

## Respuesta corta

- **(a) Modelo:** un turno es un par $(j, t)$: la máquina $j$ atiende una tarea entre los
  instantes $t - 1$ y $t$. La tarea $i$ es vecina de los turnos con $t \le d_i$. $S$ es
  factible si y solo si hay un emparejamiento que cubre a $S$. Como red de flujo:
  fuente → tarea → turno → sumidero, todo con capacidad 1.
- **(b) Lema 3 generalizado:** $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$.
  La ida es contar turnos. Para la vuelta se demuestra que **todo corte de la red tiene
  capacidad al menos $|S|$**. La clave está en la tarea de $S$ con mayor plazo $\tau$ que
  queda del lado de la fuente: cada uno de sus $m\tau$ turnos vecinos aporta una arista
  al corte.
- **(c) Matroide:** (I1) y (I2) son inmediatos. (I3) sale de la misma demostración que en
  una máquina, con $m\,t$ en lugar de $t$.
- **(d) Algoritmo:** el goloso del matroide, de mayor a menor penalización.
  - Con el conteo, cada consulta cuesta $O(n)$ y el total es $O(n^2)$.
  - Con Hopcroft-Karp, cada consulta cuesta $O(E\sqrt V) = O(n^{2.5})$, porque la red tiene
    $O(n)$ vértices y $O(n^2)$ aristas, y el total es $O(n^{3.5})$.
  - **Conviene el conteo.** En las mediciones crece como $n^2$, contra $n^{3.3}$ de
    Hopcroft-Karp. El emparejamiento solo vale la pena si los turnos dejan de ser una
    rejilla regular, y entonces el conteo deja de ser correcto.

## Modelo

- **Entrada:** $n$ tareas, la tarea $i$ con plazo $d_i \ge 1$ entero y penalización
  $w_i \ge 0$, y $m \ge 1$ máquinas iguales. Todas las tareas duran 1 y se empieza en el
  instante 0.
- **Horario:** a cada tarea se le da una máquina $j$ y un instante final $t$: la máquina
  $j$ la atiende entre $t - 1$ y $t$. Dos tareas no pueden compartir máquina e instante.
  La tarea llega a tiempo si $t \le d_i$; si no, se paga $w_i$.
- **Factible:** un conjunto $S$ es factible si hay un horario donde todas sus tareas
  llegan a tiempo.
- **Conteo:** $N_t(S)$ es la cantidad de tareas de $S$ con plazo a lo sumo $t$.
- **Horizonte:** sea $D = \lceil n/m \rceil$. Un plazo mayor que $D$ se puede bajar a $D$ sin
  cambiar nada. Hay dos razones:
  - todo horario se puede compactar para terminar en $D$;
  - para $t \ge D$, la condición $N_t \le m\,t$ se cumple siempre, porque $N_t \le n \le m D$.

  Desde aquí todos los plazos están en $\{1, \dots, D\}$. Suponemos también $m \le n$,
  porque las máquinas que sobran no se usan.

Igual que con una máquina, minimizar lo que se paga es lo mismo que **maximizar el peso
de un conjunto factible**. Las tareas de ese conjunto van a tiempo, y las demás se ponen
después, en cualquier máquina, pagando su penalización.

## (a) La factibilidad como emparejamiento

Los **turnos** son los $mD$ pares $(j, t)$, con $1 \le j \le m$ y $1 \le t \le D$. Para un
conjunto $S$, el grafo bipartito $G_S$ tiene a las tareas de $S$ de un lado y a los
turnos del otro. La tarea $i$ es vecina del turno $(j, t)$ si y solo si $t \le d_i$.

> **Observación.** $S$ es factible si y solo si $G_S$ tiene un emparejamiento que cubre a todas las tareas de $S$.

Un horario de $S$ a tiempo le da a cada tarea un turno con $t \le d_i$, que es una arista
de $G_S$. Y dos tareas nunca comparten turno. Eso es exactamente un emparejamiento que
cubre a $S$, y al revés, cada emparejamiento así se lee como un horario.

Como flujo, la red $R_S$ tiene:

- una fuente $s$ con una arista $s \to i$ a cada tarea $i \in S$;
- una arista $i \to (j, t)$ por cada arista de $G_S$;
- una arista $(j, t) \to z$ de cada turno al sumidero $z$.

Todas las capacidades valen 1. Llamamos $z$ al sumidero para no confundirlo con los
instantes $t$. La red es **unitaria**: cada tarea tiene una sola arista de entrada y cada
turno una sola de salida. Por la integralidad de Ford-Fulkerson con capacidades enteras,
hay un flujo máximo entero. Sus aristas tarea → turno con flujo 1 forman un emparejamiento
del mismo tamaño. Entonces:

> $S$ es factible si y solo si el flujo máximo de $R_S$ vale $|S|$.

![La red del ejemplo con m = 2 y S = 1, 2, 4, 5, 6: la fuente, cinco tareas con su plazo, ocho turnos (máquina, instante) y el sumidero z. Cada tarea está unida a los turnos con instante menor o igual que su plazo. En naranja, un flujo máximo de valor 5.](codigo/figuras/ej10_red.svg)

## (b) El Lema 3 con m máquinas

> **Lema 3'.** $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t = 1, \dots, D$.

*Ida.* En un horario a tiempo, las $N_t(S)$ tareas con plazo a lo sumo $t$ ocupan turnos
distintos con instante a lo sumo $t$. Hay $m\,t$ turnos así, porque son $m$ máquinas por
$t$ instantes. Entonces $N_t(S) \le m\,t$.

*Vuelta.* Supongamos $N_t(S) \le m\,t$ para todo $t$. Vamos a demostrar que **todo corte de
$R_S$ tiene capacidad al menos $|S|$**.

Sea $(A, B)$ un corte, con $s \in A$ y $z \in B$, y sea $X = S \cap A$ el conjunto de tareas
del lado de la fuente. Las aristas que cruzan de $A$ a $B$ son de tres clases:

1. $s \to i$ con $i \in S \cap B$: son $|S| - |X|$;
2. $i \to (j, t)$ con $i \in X$ y $(j, t) \in B$;
3. $(j, t) \to z$ con $(j, t) \in A$.

Si $X$ es vacío, las de la clase 1 ya suman $|S|$. Si no, sea $x \in X$ una tarea de plazo
máximo dentro de $X$, y $\tau = d_x$. Ahora miramos los $m\tau$ turnos $(j, t)$ con $t \le \tau$.
Todos son vecinos de $x$.

- Si el turno está en $B$, la arista $x \to (j, t)$ cruza el corte (clase 2).
- Si está en $A$, la arista $(j, t) \to z$ cruza el corte (clase 3).

Turnos distintos dan aristas distintas, así que las clases 2 y 3 aportan al menos $m\tau$.
Además, todas las tareas de $X$ tienen plazo a lo sumo $\tau$, por la elección de $x$. Así
que $|X| \le N_\tau(S) \le m\tau$, y

$$c(A, B) \;\ge\; (|S| - |X|) + m\tau \;\ge\; |S| - |X| + |X| \;=\; |S|.$$

El corte $(\{s\}, \text{resto})$ tiene capacidad exactamente $|S|$, así que el corte mínimo
vale $|S|$. Por Max-Flow Min-Cut, el flujo máximo también vale $|S|$, y por (a), $S$ es
factible. $\square$

El paso que no se ve a primera vista es **elegir la tarea de mayor plazo** dentro de $X$.
Con cualquier otra, sus turnos vecinos no alcanzan para pagar las tareas de $X$ con
plazo mayor. Con la de plazo máximo, sus $m\tau$ turnos pagan todo $X$ de una vez, y la
hipótesis se usa una sola vez, en $t = \tau$.

**Comprobación constructiva.** Hay también un horario explícito. Se ordena $S$ por plazo
creciente, y la tarea en la posición $p$ (contando desde 1) va al instante $\lceil p/m \rceil$,
en la máquina $(p - 1) \bmod m$. Si su plazo es $d$, las $p$ primeras tienen plazo a lo sumo
$d$, así que $p \le N_d(S) \le m d$, y entonces $\lceil p/m \rceil \le d$: llega a tiempo. Es la
misma demostración del Lema 3 con turnos de $m$ en $m$, y el script la usa para comprobar
cada conjunto aceptado.

## (c) Los conjuntos factibles forman un matroide

> **Lema 4'.** Los conjuntos factibles son los independientes de un matroide sobre las $n$ tareas.

*Demostración.*

- **(I1).** $N_t(\emptyset) = 0 \le m\,t$.
- **(I2).** Si $B$ es factible y $A \subseteq B$, entonces $N_t(A) \le N_t(B) \le m\,t$ para todo $t$.
- **(I3).** Sean $A$ y $B$ factibles con $|A| < |B|$.
  1. Sea $k$ el mayor instante en $\{0, \dots, D\}$ con $N_k(B) \le N_k(A)$. Existe porque
     $N_0 = 0$ para los dos, y es $k < D$ porque $N_D(B) = |B| > |A| = N_D(A)$.
  2. Las tareas de $B$ con plazo mayor que $k$ son $|B| - N_k(B)$, más que las
     $|A| - N_k(A)$ de $A$. Entonces alguna de ellas, $x$, no está en $A$.
  3. Al agregar $x$ a $A$, el conteo $N_t$ no cambia para $t < d_x$ y sube en 1 para
     $t \ge d_x$.
     - Para $t \le k$ no cambia, porque $d_x > k$.
     - Para $t > k$, la elección de $k$ da $N_t(A) < N_t(B)$, así que
       $N_t(A \cup \{x\}) \le N_t(A) + 1 \le N_t(B) \le m\,t$.

  Por el Lema 3', $A \cup \{x\}$ es factible. $\square$

La demostración es la de una máquina sin cambiar una línea, salvo $t \to m\,t$: lo único
que usa de la cota es que no depende del conjunto. Es además un caso del **matroide
transversal**, cuyos independientes son los conjuntos de un lado de un bipartito que se
pueden cubrir con un emparejamiento (Edmonds y Fulkerson, 1965). Ese resultado vale para
cualquier bipartito, no solo para esta rejilla de turnos, pero aquí no hace falta.

## (d) El algoritmo y sus dos oráculos

Por el Lema 4' y el teorema del goloso sobre matroides, el goloso da un conjunto factible
de peso máximo, y por lo tanto la penalización mínima:

```python
def goloso(d, w, m, oraculo):
    d, D = recortar(d, m)                       # plazos mayores que ceil(n/m) bajan a D
    S = []
    for i in sorted(range(len(d)), key=lambda i: -w[i]):
        if oraculo(S + [i], d, m, D):
            S.append(i)
    return S                                    # se paga la suma de w fuera de S
```

El horario sale de la comprobación constructiva de (b): las tareas de $S$ por plazo, de
$m$ en $m$, y las rechazadas después. El código completo, con los tres oráculos, está en
[`codigo/ej10_maquinas.py`](codigo/ej10_maquinas.py).

El costo es $O(n \log n)$ por ordenar, más $n$ consultas al oráculo.

**Oráculo por conteo.** Se cuentan las tareas por plazo y se recorre $t = 1, \dots, D$
acumulando y comparando con $m\,t$. Cuesta $O(|S| + D) = O(n)$ por consulta, y
$O(n \log n + n^2) = O(n^2)$ en total.

**Oráculo por Hopcroft-Karp.** Sobre la red $R_S$, que es unitaria, Dinic hace menos de
$2\sqrt V + 1$ fases de $O(E)$. Hay que contar vértices y aristas:

- $V = |S| + mD + 2 = O(n)$, porque $mD < n + m \le 2n$;
- $E = |S| + \sum_{i \in S} m\,d_i + mD \le n + n \cdot mD + mD = O(n^2)$, porque cada tarea puede
  tener hasta $mD \approx n$ turnos vecinos.

Cada consulta cuesta entonces $O(E\sqrt V) = O(n^{2.5})$, y el total es $O(n^{3.5})$.

| Oráculo | Por consulta | Total del goloso | Medido (total) |
|:---|:---:|:---:|:---:|
| conteo | $O(n)$ | $O(n^2)$ | $\approx n^{2}$ |
| Hopcroft-Karp | $O(n^{2.5})$ | $O(n^{3.5})$ | $\approx n^{3.3}$ |

**Conviene el conteo:** es más simple, más rápido por un factor $n^{1.5}$ en la cota, y en
la medición, con $n = 200$, hace 29 457 pasos contra casi 16 millones de aristas
examinadas. El conteo aprovecha que todos los turnos con instante $\le t$ son iguales para
todas las tareas que llegan hasta $t$. El emparejamiento no aprovecha nada de esa
estructura.

¿Cuándo conviene el emparejamiento? Cuando los turnos dejan de ser una rejilla. Por
ejemplo, si cada máquina tiene sus propios instantes libres, o si ciertas tareas solo
pueden correr en ciertas máquinas. Entonces el Lema 3' deja de valer, pero el modelo de
(a) y el matroide transversal siguen en pie, y el goloso con Hopcroft-Karp sigue siendo
correcto. El conteo es la versión especializada, y el emparejamiento la general.

Se puede bajar el costo de los dos. El de Hopcroft-Karp baja si se conserva el
emparejamiento entre consultas y solo se busca un camino de aumento para la tarea nueva:
$O(E)$ por consulta y $O(n^3)$ en total, todavía peor que el conteo. El del conteo baja a
$O(n \log n)$ guardando $m\,t - N_t$ en un árbol de segmentos con mínimo por rango, pero con
$O(n^2)$ ya se ve la diferencia.

![Operaciones totales del goloso, en escala logarítmica, con los dos oráculos con m = 4 y n de 25 a 400: el conteo crece como n al cuadrado y Hopcroft-Karp con pendiente cercana a 3,3.](codigo/figuras/ej10_costos.svg)

## Un ejemplo

Con $m = 2$, siete tareas con plazos $1, 1, 1, 2, 3, 2, 2$ y penalizaciones
$70, 60, 50, 40, 30, 20, 10$ (ya ordenadas de mayor a menor), el goloso hace esto:

- Toma 1 y 2: hay dos turnos en el instante 1.
- **Rechaza 3:** sería la tercera tarea de plazo 1, con $N_1 = 3 > 2$, aunque penaliza 50.
- Toma 4, 5 y 6.
- **Rechaza 7:** con ella habría cinco tareas de plazo a lo sumo 2 para cuatro turnos.

La penalización es $50 + 10 = 60$, igual a la de la fuerza bruta.

![Barras de los conteos N_t para t de 1 a 4 al probar la tarea 7: con ella N_2 vale 5 y supera la línea m t = 4, así que se rechaza; en los demás instantes queda por debajo.](codigo/figuras/ej10_conteo.svg)

## El error plantado: mirar solo el plazo de la tarea nueva

El atajo del capítulo 10 tienta igual con $m$ máquinas. Como $S$ ya era factible, se
comprueba solo el instante donde cae la tarea nueva $x$: $N_{d_x}(S \cup \{x\}) \le m\,d_x$.

```python
def cabe_error(S, d, m, D):
    x = S[-1]
    return sum(1 for i in S if d[i] <= d[x]) <= m * d[x]
```

La demostración de (I3) dice por qué falla: agregar $x$ sube $N_t$ **para todo $t \ge d_x$**, no
solo en $t = d_x$. La instancia más chica con $m = 2$ tiene plazos $1, 2, 2, 2, 1$ y
penalizaciones $5, 4, 3, 2, 1$.

- Las tareas 1 a 4 entran, con $N_1 = 1$ y $N_2 = 4$.
- La 5 tiene plazo 1. El atajo mira $N_1 = 2 \le 2$ y la acepta.
- Pero ahora $N_2 = 5 > 4$: el conjunto no es factible. El goloso dice "penalización 0",
  y el óptimo es 1.

En 2000 instancias al azar con $n \le 8$, el atajo da un resultado no óptimo en 44. Es un 2 %:
un banco de pruebas chico puede no verlo. Lo atrapan los otros dos oráculos, porque el
script compara los tres en cada conjunto.

## Casos de prueba

[`codigo/ej10_maquinas.py`](codigo/ej10_maquinas.py) comprueba con `assert`:

1. **Tres oráculos que coinciden** en 4000 conjuntos al azar, con $n \le 9$ y $m \le 4$: el
   conteo, Hopcroft-Karp y una fuerza bruta. La fuerza bruta prueba por retroceso los turnos
   $(j, t)$ uno por uno, sin usar el conteo. En cada conjunto factible, los dos horarios (el
   constructivo y el que sale del emparejamiento) se verifican turno por turno.
2. **El goloso es óptimo:** en 1500 instancias, con los dos oráculos, su penalización es la
   mínima entre **todos** los subconjuntos, cada uno decidido por fuerza bruta.
3. **El intercambio (I3)** se cumple en 2000 pares de conjuntos factibles al azar.
4. **El error plantado** y su menor contraejemplo, con $m = 1$ y con $m = 2$.
5. **La medición de costos** de los dos oráculos, que cuenta pasos del conteo y aristas
   examinadas por Hopcroft-Karp, con $m = 4$.

Salida del script (los segundos dependen de la máquina; los conteos no):

```
pruebas: todas pasan (4000 conjuntos con los tres oráculos, 1500 instancias del goloso contra fuerza bruta, 2000 pruebas de intercambio)

ejemplo: m = 2, plazos [1, 1, 1, 2, 3, 2, 2], penalizaciones [70, 60, 50, 40, 30, 20, 10], horizonte ceil(7/2) = 4
  tarea 1 (plazo 1, w = 70): N_1..N_4 = [1, 1, 1, 1] contra [2, 4, 6, 8] -> entra
  tarea 2 (plazo 1, w = 60): N_1..N_4 = [2, 2, 2, 2] contra [2, 4, 6, 8] -> entra
  tarea 3 (plazo 1, w = 50): N_1..N_4 = [3, 3, 3, 3] contra [2, 4, 6, 8] -> se rechaza
  tarea 4 (plazo 2, w = 40): N_1..N_4 = [2, 3, 3, 3] contra [2, 4, 6, 8] -> entra
  tarea 5 (plazo 3, w = 30): N_1..N_4 = [2, 3, 4, 4] contra [2, 4, 6, 8] -> entra
  tarea 6 (plazo 2, w = 20): N_1..N_4 = [2, 4, 5, 5] contra [2, 4, 6, 8] -> entra
  tarea 7 (plazo 2, w = 10): N_1..N_4 = [2, 5, 6, 6] contra [2, 4, 6, 8] -> se rechaza
  elegidas [1, 2, 4, 5, 6], penalización 60, fuerza bruta 60
  instante 1: máquina 1 -> tarea 1, máquina 2 -> tarea 2
  instante 2: máquina 1 -> tarea 4, máquina 2 -> tarea 6
  instante 3: máquina 1 -> tarea 5

error plantado (solo mira el plazo de la tarea nueva): no óptimo en 44 de 2000
  menor contraejemplo con m = 1 (plazos, penalizaciones, m, elegidas): ([2, 2, 1], [3, 2, 1], 1, [0, 1, 2])
  menor contraejemplo con m = 2 (plazos, penalizaciones, m, elegidas): ([1, 2, 2, 2, 1], [5, 4, 3, 2, 1], 2, [0, 1, 2, 3, 4])

   n  m  pasos conteo  s conteo   aristas HK     s HK
  25  4           500    0.0001       17 709     0.00
  50  4         1 925    0.0002      136 177     0.03
 100  4         7 540    0.0007    1 594 824     0.31
 200  4        29 457    0.0025   15 899 806     2.86
 400  4       120 075    0.0109            -        -
```

En la tabla, al duplicar $n$, los pasos del conteo se multiplican por unos 4, como $n^2$. Las
aristas de Hopcroft-Karp se multiplican por 8 a 11, una pendiente de $\log_2(15\,899\,806 / 1\,594\,824) \approx 3{,}3$.
Queda por debajo de la cota $n^{3.5}$ porque las fases reales son pocas, no $2\sqrt V$. Con
$n = 400$, Hopcroft-Karp ya no se corre.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej10_maquinas.py
python3 codigo/ej10_figuras.py
```

## Conclusión

| Parte | Respuesta |
|:---|:---|
| (a) Modelo | tareas contra turnos $(j, t)$, arista si $t \le d_i$; factible si hay emparejamiento que cubre a $S$ |
| (b) Lema 3' | $N_t(S) \le m\,t$ para todo $t$; la vuelta acota todo corte con la tarea de mayor plazo |
| (c) Matroide | (I3) con la misma demostración que en una máquina, cambiando $t$ por $m\,t$ |
| (d) Algoritmo | goloso por penalización: $O(n^2)$ con el conteo, $O(n^{3.5})$ con Hopcroft-Karp |

Con $m$ máquinas no cambia nada importante, salvo la cota $m\,t$. El conteo es la forma
especializada del emparejamiento, y por eso gana. Max-Flow Min-Cut es lo que convierte la
condición numérica de (b) en un horario.
