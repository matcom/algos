# Ejercicio 10 · Tareas unitarias con plazos en $m$ máquinas: un matroide y dos oráculos

**[modelar] ★** · capítulos 10 (§1, §4, §8) y 13 (§4, §6, §12) · Resumen de la Parte II

> Hay $n$ tareas de duración 1, la tarea $i$ con plazo $d_i$ y penalización $w_i$, y ahora hay $m$ máquinas iguales.
> (a) Modela la factibilidad de un conjunto como un emparejamiento bipartito entre tareas y turnos (máquina, instante).
> (b) Generaliza el Lema 3 del capítulo 10: demuestra que $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$. Para la dirección difícil, usa Max-Flow Min-Cut del capítulo 13 sobre la red de (a).
> (c) Demuestra que los conjuntos factibles forman un matroide.
> (d) Da el algoritmo que minimiza la penalización total y su costo, con dos oráculos: el conteo de (b) y Hopcroft-Karp sobre la red de (a). Da el costo de cada uno por consulta y en total. ¿Cuál conviene?

Todo lo que se afirma abajo está ejecutado: el código está en [`ejercicio_10.py`](ejercicio_10.py), las figuras y las mediciones las produce [`ejercicio_10_figuras.py`](ejercicio_10_figuras.py) y los 27 casos de prueba están en [`test_ejercicio_10.py`](test_ejercicio_10.py). La §7 dice de qué ejecución sale cada cifra.

## Respuestas

| parte | respuesta |
|---|---|
| (a) | Bipartito con las tareas a la izquierda y los $m\,n$ turnos $(j, t)$ a la derecha; la tarea $i$ se une a los turnos con $t \le d_i$. $S$ es factible $\iff$ hay un emparejamiento de tamaño $\lvert S\rvert$. Red de flujo: fuente → tarea → turno → sumidero, todo de capacidad 1, con $\lvert S\rvert + mn + 2$ vértices. |
| (b) | $S$ es factible $\iff N_t(S) \le m\,t$ para todo $t = 1, \dots, n$. La ida es un palomar; la vuelta muestra que **todo corte de la red de (a) cuesta al menos $\lvert S\rvert$**, y Max-Flow Min-Cut con integralidad entrega el emparejamiento. Más fuerte: el flujo máximo vale $\lvert S\rvert - \delta(S)$, con $\delta(S) = \max(0, \max_t (N_t(S) - m\,t))$. |
| (c) | Los conjuntos factibles son un matroide. Dos demostraciones: el intercambio por conteo del Lema 4 con $m\,t$ en lugar de $t$, y un camino de aumento en la red de $A \cup B$. La segunda no usa que las vecindades sean anidadas. |
| (d) | Goloso por penalización decreciente. **Conteo:** $O(n)$ por consulta, $O(n^2)$ en total. **Hopcroft-Karp desde cero:** $O(E\sqrt V) = O(m^{3/2} n^{5/2})$ por consulta y $O(m^{3/2} n^{7/2})$ en total. Con un solo camino de aumento por consulta: $O(m n^2)$ y $O(m n^3)$. **Conviene el conteo**: a $n = 320$, 141 081 operaciones contra 50 438 123. El flujo solo compensa si las tareas no tienen plazos anidados. |

---

## 0. Convenciones y la instancia que seguiremos

Como en el capítulo 10, §8: el turno $(j, t)$ es la máquina $j$ durante el intervalo $[t-1, t]$, de modo que una tarea hecha en él **termina** en $t$ y llega a tiempo si y solo si $t \le d_i$. Los plazos están en $\{1, \dots, n\}$ (uno mayor que $n$ se baja a $n$ sin cambiar nada). Para $S$ un conjunto de tareas,

$$N_t(S) = \#\{i \in S : d_i \le t\}.$$

Un conjunto es **factible** si sus tareas pueden hacerse todas a tiempo, cada una en un turno propio. Las demás tareas se hacen después, en cualquier turno, y pagan su penalización de todos modos. Entonces, como en el capítulo, minimizar la penalización total es **maximizar el peso de un conjunto factible**:

$$\text{penalización mínima} = \sum_i w_i - \max_{S \text{ factible}} w(S).$$

**La instancia de trabajo** ($m = 2$, $n = 8$, tareas numeradas por penalización decreciente):

| tarea | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| plazo $d_i$ | 2 | 2 | 2 | 1 | 1 | 3 | 3 | 3 |
| penalización $w_i$ | 80 | 70 | 60 | 50 | 40 | 30 | 20 | 10 |

Está elegida para que el goloso rechace una tarea **por un instante distinto de su plazo** (la 5) y otra **justo en su plazo** (la 8); esa diferencia es la de la §5.

## 1. (a) El modelo bipartito

**Definición.** Para un conjunto de tareas $S$, sea $G_S$ el grafo bipartito con

- a la izquierda, las tareas $i \in S$;
- a la derecha, los $m\,n$ turnos $(j, t)$, con $j = 1, \dots, m$ y $t = 1, \dots, n$;
- una arista $i - (j, t)$ si y solo si $t \le d_i$.

**Proposición.** $S$ es factible si y solo si $G_S$ tiene un emparejamiento que cubre todas las tareas de $S$ (es decir, de tamaño $\lvert S\rvert$).

*Demostración.* ($\Rightarrow$) Un horario a tiempo da a cada tarea $i$ un turno $(j, t)$ con $t \le d_i$ y no repite turnos: las parejas $i - (j, t)$ son aristas y forman un emparejamiento que cubre $S$. ($\Leftarrow$) Si $i$ queda emparejada con $(j, t)$, se la hace en la máquina $j$ y termina en $t \le d_i$; dos tareas no comparten turno porque un emparejamiento no repite vértices. $\square$

![El bipartito de la instancia de trabajo y su horario](ejercicio-10-fig-modelo.png)

*Figura 1. Izquierda: $G_S$ para las seis tareas que acepta el goloso, con los turnos agrupados por instante; en gris las aristas permitidas y en rojo el emparejamiento. Derecha: ese mismo emparejamiento leído como horario; las tareas 5 y 8 se hacen tarde y pagan 40 y 10.*

**Dos propiedades de $G_S$ que se usan después.**

1. **Las vecindades están anidadas.** La vecindad de la tarea $i$ es $\Gamma_{d_i} = \{(j, t) : t \le d_i\}$, que tiene $m\,d_i$ turnos, y $\Gamma_d \subseteq \Gamma_{d'}$ si $d \le d'$. En la Figura 1 se ve: las tareas de plazo 1 tocan los dos turnos del instante 1, las de plazo 2 tocan cuatro, las de plazo 3 tocan seis.
2. **Cualquier tarea es intercambiable con otra del mismo plazo.** Solo importa el plazo; es lo que hace que baste contar.

**La red de flujo.** Se agrega una fuente $s$ y un sumidero $z$ (la letra $t$ queda para el tiempo) y se pone:

$$s \xrightarrow{\,1\,} i \quad (i \in S), \qquad i \xrightarrow{\,1\,} (j, t) \quad (t \le d_i), \qquad (j, t) \xrightarrow{\,1\,} z.$$

Tiene $V = \lvert S\rvert + m\,n + 2$ vértices y $E = \lvert S\rvert + m\sum_{i \in S} d_i + m\,n$ aristas, es decir $O(m\,n^2)$ en el peor caso (plazos cercanos a $n$). Es una **red unitaria** en el sentido del capítulo 13, §12: capacidades 1, sin aristas antiparalelas, cada tarea con una sola arista de entrada y cada turno con una sola de salida. Por eso vale el teorema de Hopcroft-Karp de ese capítulo, que se usa en (d). Por la integralidad (capítulo 13, §4), un flujo de valor $\lvert S\rvert$ puede tomarse entero, y sus aristas $i \to (j, t)$ con flujo 1 son justamente un emparejamiento que cubre $S$.

## 2. (b) El Lema 3 con $m$ máquinas

**Teorema.** $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t = 1, \dots, n$.

Con $m = 1$ es el Lema 3 del capítulo 10: el único lugar donde aparece $m$ es el lado derecho.

### 2.1 Ida ($\Rightarrow$): un palomar

Si $S$ es factible, las $N_t(S)$ tareas con plazo $\le t$ ocupan turnos distintos con instante $\le t$, y hay $m\,t$ de esos turnos. Entonces $N_t(S) \le m\,t$. $\square$

### 2.2 Vuelta ($\Leftarrow$): todo corte cuesta al menos $\lvert S\rvert$

Supongamos $N_t(S) \le m\,t$ para todo $t$. Sea $(A, B)$ un corte cualquiera de la red de (a), con $s \in A$ y $z \in B$, y sean $S_A = S \cap A$ y $S_B = S \cap B$. Hay que mostrar que su capacidad $c(A, B)$ es al menos $\lvert S\rvert$. Las aristas que cruzan de $A$ a $B$ son de tres tipos, todos distintos entre sí:

1. $s \to i$ con $i \in S_B$: son $\lvert S_B\rvert$ aristas.
2. $i \to q$ con $i \in S_A$ y $q \in B$.
3. $q \to z$ con $q \in A$.

Si $S_A = \emptyset$, ya $c(A, B) \ge \lvert S_B\rvert = \lvert S\rvert$. Si no, sea $D = \max_{i \in S_A} d_i$. Como las vecindades están anidadas, la unión de las vecindades de $S_A$ es $\Gamma_D$, con exactamente $m\,D$ turnos. Cada turno $q \in \Gamma_D$ aporta **al menos una** arista cortada de tipo 2 o 3:

- si $q \in A$, cruza la arista $q \to z$ (tipo 3);
- si $q \in B$, como $q$ está en la vecindad de alguna $i \in S_A$, cruza la arista $i \to q$ (tipo 2).

Turnos distintos dan aristas distintas, así que los tipos 2 y 3 suman al menos $m\,D$. Por otro lado, todas las tareas de $S_A$ tienen plazo $\le D$, de modo que $\lvert S_A\rvert \le N_D(S) \le m\,D$ por la hipótesis. Juntando todo,

$$c(A, B) \;\ge\; \lvert S_B\rvert + m\,D \;\ge\; \lvert S_B\rvert + \lvert S_A\rvert \;=\; \lvert S\rvert.$$

Todos los cortes cuestan al menos $\lvert S\rvert$, así que por Max-Flow Min-Cut (capítulo 13, §6) el flujo máximo es al menos $\lvert S\rvert$. Es a lo sumo $\lvert S\rvert$, porque el corte $(\{s\}, \text{resto})$ cuesta $\lvert S\rvert$ (Lema 2 del capítulo 13). Entonces vale exactamente $\lvert S\rvert$, y por integralidad hay un flujo entero con ese valor: sus aristas $i \to (j, t)$ con flujo 1 cubren todas las tareas (cada $s \to i$ de capacidad 1 debe estar saturada) y no repiten turno (cada $q \to z$ tiene capacidad 1). Por la Proposición de la §1, $S$ es factible. $\square$

### 2.3 El certificado: el corte señala el instante violado

La misma cuenta, leída al revés, da un **certificado de infactibilidad** que cualquiera puede comprobar sin confiar en el algoritmo. Si $S$ no es factible, el flujo máximo es menor que $\lvert S\rvert$ y el corte mínimo $(A, B)$ (los vértices alcanzables desde $s$ en la red residual final) cuesta menos que $\lvert S\rvert$. Por la cadena de la §2.2, ese corte tiene $S_A \ne \emptyset$ y $m\,D \le c(A,B) - \lvert S_B\rvert < \lvert S_A\rvert \le N_D(S)$, es decir

$$N_D(S) > m\,D \qquad\text{con } D = \max\{d_i : i \in S_A\}.$$

En la instancia de trabajo, $S = \{1, 2, 3, 4\} \cup \{5\}$ no es factible. El flujo máximo es 4 de 5, el corte mínimo cuesta 4, las tareas alcanzables son $\{1, 2, 3, 4, 5\}$, $D = 2$ y $N_2(S) = 5 > 4 = m \cdot 2$: el corte señala exactamente el instante 2, que es donde se viola. Las pruebas lo verifican en 400 instancias al azar, más de 100 de ellas no factibles (`test_b_certificado_de_corte`).

### 2.4 Más fuerte: el flujo máximo vale $\lvert S\rvert - \delta(S)$

Sin suponer $\delta = 0$, la cuenta de la §2.2 da $c(A, B) \ge \lvert S_B\rvert + m\,D$ y $\lvert S_A\rvert \le N_D(S) \le m\,D + \delta(S)$, de donde $c(A, B) \ge \lvert S\rvert - \delta(S)$. Y no se puede más: si $t^*$ alcanza el máximo de $N_t - m\,t$, las $N_{t^*}$ tareas con plazo $\le t^*$ solo tocan $m\,t^*$ turnos, así que a lo sumo $m\,t^*$ se emparejan. Entonces

$$\text{máx. emparejamiento} = \lvert S\rvert - \delta(S), \qquad \delta(S) = \max\bigl(0,\ \max_t (N_t(S) - m\,t)\bigr).$$

Es el teorema de Hall con déficit para este grafo, y el caso $\delta = 0$ es (b). Se comprobó con flujo y con Hopcroft-Karp en 300 instancias (`test_b_valor_del_flujo_es_s_menos_delta`).

### 2.5 Una segunda demostración, directa y constructiva

El capítulo 10 demuestra su Lema 3 ordenando por plazo; eso se generaliza y entrega, además, el horario. Sea $S$ con $N_t(S) \le m\,t$ para todo $t$, ordenado por plazo creciente $d_{(1)} \le \dots \le d_{(k)}$. Se pone la $p$-ésima tarea en el instante $\lceil p/m \rceil$ de la máquina $((p - 1) \bmod m) + 1$.

- *No hay choques:* el par (máquina, instante) determina $p$.
- *Llega a tiempo:* las primeras $p$ tareas tienen plazo $\le d_{(p)}$, luego $p \le N_{d_{(p)}}(S) \le m\,d_{(p)}$, o sea $p/m \le d_{(p)}$, y como $d_{(p)}$ es entero, $\lceil p/m \rceil \le d_{(p)}$. $\square$

En el código, el criterio de conteo se contrasta con un oráculo de retroceso que no usa ni conteos ni flujos (`test_b_conteo_exhaustivo_pequeno`, que prueba **todos** los vectores de plazos con $n \le 4$, $m \le 3$, y `test_b_conteo_al_azar`), el flujo se contrasta con el conteo (`test_b_flujo_equivale_al_conteo`) y la construcción por plazo se verifica como horario válido (`test_b_horario_edf_es_valido`).

### 2.6 Dos consecuencias

- **Basta mirar hasta $T = \lceil n/m \rceil$ instantes.** Para $t \ge \lceil n/m \rceil$ se cumple $m\,t \ge n \ge \lvert S\rvert \ge N_t(S)$ sin hacer nada. Se pueden bajar los plazos a $T$ y descartar los turnos posteriores sin cambiar ninguna respuesta (`test_b_tope_ceil_n_sobre_m`). Esto achica la red de (a) hasta un factor cercano a $m$ en el peor caso, y se usa en (d).
- **Sobran máquinas si $m \ge n$.** Entonces $m\,t \ge n$ para todo $t \ge 1$ y todo conjunto es factible.

![N_t contra m·t en las consultas decisivas](ejercicio-10-fig-criterio.png)

*Figura 2. El criterio de (b) en la instancia de trabajo. Izquierda: el conjunto final cabe, con $N_2 = 4 = 2 \cdot 2$ y $N_3 = 6 = 2 \cdot 3$ al límite. Centro: al agregar la tarea 5 (plazo 1), $N_1 = 2 \le 2$ pasa, pero $N_2 = 5 > 4$ no. Derecha: al agregar la 8 se viola en $t = 3$, que es su propio plazo.*

## 3. (c) Los conjuntos factibles forman un matroide

**Teorema.** $\mathcal I = \{S : S \text{ es factible}\}$ cumple (I1) $\emptyset \in \mathcal I$, (I2) cerrado bajo subconjuntos, (I3) si $A, B \in \mathcal I$ y $\lvert A\rvert < \lvert B\rvert$, existe $x \in B \setminus A$ con $A \cup \{x\} \in \mathcal I$.

(I1) es inmediato ($N_t(\emptyset) = 0$) y (I2) también: si $S' \subseteq S$ entonces $N_t(S') \le N_t(S) \le m\,t$, y se usa (b). Falta (I3), y la damos de dos maneras independientes.

### 3.1 Demostración 1: intercambio por conteo (el Lema 4 con $m\,t$)

Sean $A, B$ factibles con $\lvert A\rvert < \lvert B\rvert$. Sea $k$ el **mayor** $t \in \{0, \dots, n\}$ con $N_t(B) \le N_t(A)$ (existe: $t = 0$ sirve, y $k < n$ porque $N_n(B) = \lvert B\rvert > \lvert A\rvert = N_n(A)$).

*Hay una tarea de $B \setminus A$ con plazo $> k$.* Las tareas de $B$ con plazo $> k$ son $\lvert B\rvert - N_k(B) \ge \lvert B\rvert - N_k(A) > \lvert A\rvert - N_k(A)$, que es el número de tareas de $A$ con plazo $> k$. Hay estrictamente más en $B$ que en $A$, así que alguna $x$ de $B$ con $d_x > k$ no está en $A$.

*$A \cup \{x\}$ es factible.* Agregar $x$ sube $N_t$ en 1 para $t \ge d_x$ y deja igual los demás.

- Para $t \le k$: $d_x > k \ge t$, así que $N_t(A \cup \{x\}) = N_t(A) \le m\,t$.
- Para $t > k$: por la maximalidad de $k$, $N_t(B) > N_t(A)$, o sea $N_t(A) + 1 \le N_t(B)$, y entonces $N_t(A \cup \{x\}) \le N_t(A) + 1 \le N_t(B) \le m\,t$.

Por (b), $A \cup \{x\}$ es factible. $\square$

La construcción está en `elemento_de_intercambio` y se probó con todos los pares $A, B$ de 80 instancias, más de 1000 pares (`test_c_intercambio_por_conteo`).

### 3.2 Demostración 2: un camino de aumento en la red de $A \cup B$

Se toma la red de (a) para el conjunto $A \cup B$. Como $A$ es factible, hay un emparejamiento $M_A$ que cubre $A$: es un flujo entero $f$ de valor $\lvert A\rvert$. Como $B$ es factible, existe un flujo de valor $\lvert B\rvert > \lvert A\rvert$, así que $f$ **no es máximo**. Por Max-Flow Min-Cut en su forma (1)$\Leftrightarrow$(2) (capítulo 13, §6) existe un camino de aumento de $s$ a $z$ en la red residual $G_f$.

- *Empieza en una tarea de $B \setminus A$.* La primera arista es $s \to x$ con capacidad residual positiva, es decir $f(s, x) = 0$: $x$ no está emparejada, o sea $x \notin A$, y $x$ está en la red, o sea $x \in A \cup B$. Luego $x \in B \setminus A$.
- *El resto de las tareas siguen cubiertas.* Un camino simple sale de $s$ una sola vez, así que aumentar solo cambia el flujo de $s \to x$ entre las aristas que salen de $s$. El nuevo flujo es entero (capacidad residual mínima 1), tiene valor $\lvert A\rvert + 1$ y sus aristas $s \to i$ saturadas son exactamente las de $A \cup \{x\}$.

Entonces $A \cup \{x\}$ tiene un emparejamiento que lo cubre y, por (a), es factible. $\square$

Se verificó, en 120 instancias, que para cada par de conjuntos factibles hay al menos una $x$ con camino de aumento, que el nuevo emparejamiento cubre **exactamente** $A \cup \{x\}$ y que $A \cup \{x\}$ cabe según el conteo, en más de 300 casos (`test_c_intercambio_por_camino_de_aumento`).

### 3.3 Qué aporta cada demostración

La primera usa la estructura (vecindades anidadas, conteo). **La segunda no la usa:** vale para *cualquier* bipartito. Es el matroide transversal (ejercicio 9 del capítulo 10): los conjuntos de tareas emparejables en un bipartito arbitrario son un matroide. Se comprobó por fuerza bruta en 150 bipartitos al azar, junto con que el goloso con Hopcroft-Karp como oráculo es óptimo (`test_c_matroide_en_un_bipartito_cualquiera`). La §4.4 explica para qué sirve esto.

### 3.4 Comprobación por fuerza bruta, y un control negativo

La familia completa de conjuntos factibles se construyó con el oráculo de retroceso en 150 instancias ($n \le 7$, $m \le 3$) y se verificaron (I1), (I2) e (I3) con el comprobador del capítulo 10, §4 (`test_c_matroide_por_fuerza_bruta`). Para saber que el comprobador sabe decir que **no**, se lo aplicó a los emparejamientos del camino de tres aristas $a - b - c - d$, que no son un matroide ($\{e_2\}$ no se agranda con $\{e_1, e_3\}$): lo rechaza (`test_c_el_comprobador_sabe_decir_que_no`).

## 4. (d) El algoritmo y su costo

### 4.1 El algoritmo y por qué es óptimo

```python
def tareas_multi(d, w, m, oraculo):
    A = []
    for x in sorted(range(n), key=lambda i: -w[i]):     # penalización decreciente
        if oraculo(A + [x]):                            # ¿A ∪ {x} sigue siendo factible?
            A.append(x)
    return A                                            # a tiempo; el resto paga su penalización
```

Es el algoritmo goloso del capítulo 10, §1, con "$A \cup \{x\} \in \mathcal I$" respondido por un oráculo. Como $\mathcal I$ es un matroide por (c), el Teorema 1 del capítulo (golosos y matroides) asegura que $A$ es un conjunto factible de peso máximo, con pesos no negativos cualesquiera, empates incluidos. Por la reducción de la §0, minimiza la penalización total. El horario se arma con la construcción de la §2.5 (la $p$-ésima tarea por plazo al instante $\lceil p/m \rceil$), y las tareas rechazadas se hacen después.

**Traza en la instancia de trabajo.**

| tarea | $d$ | $w$ | $N_1, N_2, N_3$ con ella | $m\,t$ | decisión |
|---:|---:|---:|---|---|---|
| 1 | 2 | 80 | 0, 1, 1 | 2, 4, 6 | entra |
| 2 | 2 | 70 | 0, 2, 2 | 2, 4, 6 | entra |
| 3 | 2 | 60 | 0, 3, 3 | 2, 4, 6 | entra |
| 4 | 1 | 50 | 1, 4, 4 | 2, 4, 6 | entra |
| 5 | 1 | 40 | 2, **5**, 5 | 2, 4, 6 | **rechazada** ($N_2 > 4$) |
| 6 | 3 | 30 | 1, 4, 5 | 2, 4, 6 | entra |
| 7 | 3 | 20 | 1, 4, 6 | 2, 4, 6 | entra |
| 8 | 3 | 10 | 1, 4, **7** | 2, 4, 6 | **rechazada** ($N_3 > 6$) |

Quedan $\{1, 2, 3, 4, 6, 7\}$, la penalización es $40 + 10 = 50$, y la fuerza bruta sobre todos los subconjuntos confirma que 50 es el mínimo. En este caso el conjunto final llena los 6 turnos de los instantes 1 a 3, así que no puede crecer.

### 4.2 Costo, oráculo por oráculo

Notación: la red de (a) con $T$ instantes tiene $V = \lvert S\rvert + m\,T + 2$ vértices y $E \le n + n\,m\,T + m\,T$ aristas. En el modelo literal $T = n$, con lo que $V = O(m\,n)$ y $E = O(m\,n^2)$. Con el tope de la §2.6, $T = \lceil n/m \rceil$ y (suponiendo $m \le n$, lo que no pierde generalidad) $m\,T < 2n$, con lo que $V = O(n)$ y $E = O(n^2)$.

**Oráculo 1: el conteo de (b).** Repartir los plazos de $S \cup \{x\}$ en cubetas ($\lvert S\rvert + 1$ pasos) y recorrer los instantes acumulando ($n$ pasos, o $T$ con el tope): $O(n)$ **por consulta**, sin depender de $m$. Son $n$ consultas, más ordenar por penalización: $O(n \log n + n^2) = \mathbf{O(n^2)}$ **en total**.

**Oráculo 2: Hopcroft-Karp sobre la red de (a).** La red es unitaria (§1), así que el teorema del capítulo 13, §12 da $O(E\sqrt V)$ por consulta:

- *Desde cero en cada consulta* (se arma la red de $S \cup \{x\}$ y se corre Hopcroft-Karp): $O(E\sqrt V) = O\bigl(m\,n^2 \cdot \sqrt{m\,n}\bigr) = O(m^{3/2} n^{5/2})$ por consulta y $\mathbf{O(m^{3/2} n^{7/2})}$ en total. Con el tope: $O(n^{5/2})$ y $O(n^{7/2})$.
- *Bien usado* (se conserva el emparejamiento de $S$, que ya cubre $S$, y cada consulta busca **un solo camino de aumento** que salga de $x$; es la demostración 2 de (c) convertida en algoritmo): una búsqueda cuesta $O(E)$, es decir $O(m\,n^2)$ por consulta y $\mathbf{O(m\,n^3)}$ en total. Con el tope: $O(n^2)$ y $O(n^3)$. Es correcto porque, por (a), $S \cup \{x\}$ es factible si y solo si el flujo máximo de su red vale $\lvert S\rvert + 1$. El emparejamiento de $S$ es un flujo de valor $\lvert S\rvert$ en esa red, y por Ford-Fulkerson no es máximo si y solo si hay un camino de aumento; como las demás tareas ya están saturadas, ese camino solo puede empezar en $x$. Si no existe, se rechaza $x$ y el emparejamiento queda como estaba.

| oráculo | por consulta | total ($n$ consultas) | con el tope $T = \lceil n/m \rceil$ |
|---|---|---|---|
| conteo | $O(n)$ | $O(n^2)$ | igual |
| Hopcroft-Karp desde cero | $O(m^{3/2} n^{5/2})$ | $O(m^{3/2} n^{7/2})$ | $O(n^{5/2})$ / $O(n^{7/2})$ |
| un camino de aumento | $O(m\,n^2)$ | $O(m\,n^3)$ | $O(n^2)$ / $O(n^3)$ |

El tope no cambia el orden en $n$ pero sí un factor cercano a $m$ en las aristas: con $n = 120$, $m = 4$ y plazos uniformes en $1..n$, las aristas tarea→turno bajan de 32 556 a 13 136.

### 4.3 Qué se midió

Se contaron las operaciones (aristas o pasos examinados, incluida la construcción de la red) de los tres oráculos sobre instancias *tensas* (plazos en $1..\lfloor n/2m \rfloor + 1$, de modo que caben a lo sumo la mitad de las tareas y muchas consultas fallan después de recorrer toda la red), promedio de 5 instancias por tamaño. Los tres aceptan **exactamente las mismas tareas** en cada una (se comprueba en la propia medición).

| $n$ | conteo | un camino de aumento | Hopcroft-Karp desde cero | HK / conteo |
|---:|---:|---:|---:|---:|
| 10 | 145 | 126 | 783 | 5 |
| 20 | 579 | 953 | 7 309 | 13 |
| 40 | 2 246 | 4 637 | 54 572 | 24 |
| 80 | 8 907 | 37 388 | 499 933 | 56 |
| 160 | 35 434 | 270 279 | 5 088 253 | 144 |
| 320 | 141 081 | 2 171 647 | 50 438 123 | 358 |

Las pendientes en escala log-log son **1,98** (conteo), **2,79** (un camino de aumento) y **3,18** (Hopcroft-Karp desde cero), con $m = 2$.

![Costos medidos de los tres oráculos](ejercicio-10-fig-costos.png)

*Figura 3. Izquierda: operaciones de todo el goloso contra $n$, en escala log-log, con las rectas $n^2$ y $n^3$ de referencia. Derecha: contra el número de máquinas con $n = 120$; casi no cambia porque el generador reescala los plazos con $m$ (así las instancias siguen igual de tensas).*

**Cómo leer la medición.** Las cotas son superiores, no valores. El conteo, con pendiente 1,98, **sí** sigue su cota $n^2$ (hace $\lvert S\rvert + 1 + n$ pasos por consulta). Los otros dos quedan *por debajo* de $m^{3/2} n^{7/2}$ y $m\,n^3$ (3,18 y 2,79 contra 3,5 y 3): esas cotas suponen que cada consulta recorre una red de $m\,n^2$ aristas y que Hopcroft-Karp usa todas sus $\sqrt V$ fases, y en estas instancias la red es más chica (los plazos son $\approx n/2m$) y las fases son pocas. Lo que no cambia es el orden: conteo $\ll$ un camino $\ll$ desde cero, y la brecha **crece** con $n$. En tiempo de reloj, a $n = 320$: 0,003 s, 0,29 s y 3,4 s (en esta máquina; las operaciones son lo reproducible).

### 4.4 ¿Cuál conviene?

**El conteo, sin discusión, para este problema.** Por consulta cuesta $O(n)$ contra $O(n^2)$ del mejor uso del flujo (con el tope; $O(m\,n^2)$ sin él), y en total $n^2$ contra $n^3$ o $n^{7/2}$. En la medición, a $n = 320$ es 15 veces menos que el camino de aumento y 358 veces menos que Hopcroft-Karp desde cero. Además es el único que se explica con una línea y se comprueba a mano, y su cota no depende de $m$.

**Entonces, ¿para qué sirve el oráculo de flujo?** Para lo que el conteo **no puede hacer**. El conteo es exacto porque las vecindades están anidadas (§1, propiedad 1); si las tareas tuvieran **fechas de liberación** (una ventana $[r_i, d_i]$ en lugar de $t \le d_i$) o **máquinas permitidas** (la tarea $i$ solo corre en un subconjunto de máquinas), los turnos admisibles dejan de estar anidados, el criterio $N_t \le m\,t$ deja de ser exacto, pero el conjunto de tareas emparejables sigue siendo un matroide (§3.3) y el goloso con el oráculo de emparejamiento sigue siendo óptimo. Eso es exactamente lo que verifica `test_c_matroide_en_un_bipartito_cualquiera`. La regla es: el conteo cuando hay estructura que contar, el emparejamiento cuando solo se tiene el grafo.

Si se usa el flujo, **conviene el incremental** y no rearmar Hopcroft-Karp en cada consulta: la demostración 2 de (c) garantiza que un solo camino de aumento decide la consulta, y se ahorran las fases de Hopcroft-Karp y la reconstrucción de la red (medido: 23 veces menos operaciones a $n = 320$).

## 5. Tres tentaciones, y qué paso de la demostración rompe cada una

El capítulo 10 recomienda probar la regla *casi correcta* contra instancias donde la correcta se distingue. Estas son las tres reglas tentadoras para $m$ máquinas, medidas contra la penalización óptima (instancias donde la regla paga **más** que el óptimo, de 1500 por batería; "tensas" son las del §4.3, y las dos últimas son las baterías hechas a mano del capítulo 10: plazos todos distintos y tareas urgentes ordenadas de más a menos caras):

| regla | tensas | al azar | plazos distintos | urgentes caras |
|---|---:|---:|---:|---:|
| comprobar solo en $d_x$ (atajo) | 253 | 73 | 0 | 0 |
| olvidar las máquinas ($N_t \le t$) | 1010 | 509 | 0 | 541 |
| primer ajuste por máquina | 50 | 2 | 0 | 0 |

1. **El atajo** ($N_{d_x}(S \cup \{x\}) \le m\,d_x$, como si agregar $x$ solo afectara a $t = d_x$). Agregar $x$ sube $N_t$ en 1 para **todo** $t \ge d_x$, no solo en $d_x$. En la instancia de trabajo acepta la tarea 5 ($N_1 = 2 \le 2$) y arma el conjunto $\{1, \dots, 6\}$, que viola $N_2 = 5 > 4$ y no cabe. Las dos baterías hechas a mano **no lo atrapan**, y es una trampa: con plazos distintos todo conjunto cabe, y con tareas urgentes primero el único $t$ que cambia es $d_x$. Es la misma lección del capítulo 10 con $m = 1$, y se mantiene con $m$ máquinas.
2. **Olvidar las máquinas** ($N_t \le t$, el oráculo de una máquina). Rechaza conjuntos que caben: en la instancia de trabajo acepta solo $\{1, 2, 6\}$ y paga 180 en vez de 50. Solo la batería de plazos distintos lo deja pasar (todo conjunto cabe ahí con cualquier criterio); las otras tres lo atrapan.
3. **Primer ajuste por máquina** (reducir a $m$ problemas de una máquina: cada tarea, por penalización decreciente, va a la primera máquina donde su conjunto sigue cabiendo con el Lema 3). Contraejemplo mínimo con $m = 2$, plazos $(2, 2, 1, 1)$ y penalizaciones $(4, 3, 2, 1)$:

   | paso | tarea (plazo) | máquina 1 | máquina 2 |
   |---|---|---|---|
   | 1 | 1 (2) | entra | |
   | 2 | 2 (2) | entra ($N_2 = 2 \le 2$) | |
   | 3 | 3 (1) | no ($N_2 = 3 > 2$) | entra |
   | 4 | 4 (1) | no | no ($N_1 = 2 > 1$) |

   El primer ajuste rechaza la tarea 4 y paga 1. El óptimo paga **0**: las dos tareas de plazo 1 en el instante 1 (una por máquina) y las dos de plazo 2 en el instante 2. El error es de fondo: el oráculo del Teorema 1 debe responder si el **conjunto** $A \cup \{x\}$ es factible, y aquí responde si $x$ cabe en un reparto **ya hecho**. Decidir la máquina al aceptar la tarea compromete una estructura que el matroide no tiene.

## 6. Casos de prueba y cómo correrlos

```
python ejercicio_10.py            # el informe: instancia de trabajo, certificado, tentaciones
python ejercicio_10_figuras.py    # regenera las figuras y las mediciones (semillas fijas)
python test_ejercicio_10.py       # 27 pruebas, sin dependencias
pytest test_ejercicio_10.py       # las mismas, con pytest
```

El oráculo de las pruebas es `factible_bruto`, que busca por retroceso una asignación de tareas a turnos y **no usa** ni $N_t$, ni flujos, ni emparejamientos máximos: así ninguno de los oráculos del texto se prueba contra sí mismo.

| parte | pruebas | qué respaldan |
|---|---|---|
| §0, §4 | `test_instancia_de_trabajo`, `test_traza_de_rechazos` | el resultado (50), los rechazos y el instante violado de cada uno |
| (a) | `test_a_horario_equivale_a_emparejamiento`, `test_a_vecindades_anidadas`, `test_a_tamano_de_la_red` | la Proposición (todos los subconjuntos de 120 instancias), el anidamiento y el tamaño de la red |
| (b) | `test_b_conteo_exhaustivo_pequeno`, `test_b_conteo_al_azar`, `test_b_flujo_equivale_al_conteo`, `test_b_valor_del_flujo_es_s_menos_delta`, `test_b_certificado_de_corte`, `test_b_horario_edf_es_valido`, `test_b_con_una_maquina_es_el_capitulo_10`, `test_b_tope_ceil_n_sobre_m` | el Teorema por enumeración completa ($n \le 4$) y al azar, la fórmula $\lvert S\rvert - \delta$, el certificado de corte, la prueba constructiva, que $m = 1$ es el capítulo 10 (incluida su instancia, penalización 60) y el tope |
| (c) | `test_c_matroide_por_fuerza_bruta`, `test_c_el_comprobador_sabe_decir_que_no`, `test_c_intercambio_por_conteo`, `test_c_intercambio_por_camino_de_aumento`, `test_c_matroide_en_un_bipartito_cualquiera` | los tres axiomas, el control negativo, las dos demostraciones de (I3) y su generalización |
| (d) | `test_d_goloso_es_optimo`, `test_d_los_cuatro_oraculos_aceptan_lo_mismo`, `test_d_oraculos_por_consulta`, `test_d_hk_cumple_el_teorema_del_capitulo_13`, `test_d_incremental_cuesta_a_lo_sumo_e_por_consulta`, `test_d_el_conteo_crece_como_n_cuadrado` | optimalidad contra fuerza bruta; los cuatro oráculos (conteo, flujo, Hopcroft-Karp, incremental) coinciden; menos de $2\sqrt V + 1$ fases y $\le 2E$ por fase; el costo incremental; el crecimiento medido |
| §5 | `test_t1_el_atajo_pierde_solo_con_baterias_al_azar`, `test_t2_olvidar_las_maquinas_rechaza_conjuntos_que_caben`, `test_t3_primer_ajuste_por_maquina_no_es_optimo` | las tres tentaciones y las cifras de la tabla |

**¿Las pruebas de verdad detectan errores?** Una batería que nunca falla no prueba nada. Se plantaron seis errores, uno por vez, en una copia del código; los seis se atrapan:

| error plantado | pruebas que fallan |
|---|---|
| el conteo ignora $m$ ($N_t \le t$) | 12 de 27 |
| el conteo con un $+1$ de más ($N_t \le m\,t + 1$) | 13 de 27 |
| el horario usa $\lfloor p/m \rfloor$ en vez de $\lceil p/m \rceil$ | 1 de 27 |
| el intercambio de (I3) toma el menor $k$ en vez del mayor | 1 de 27 |
| la consulta incremental no sigue caminos alternantes | 3 de 27 |
| la red de (a) no restringe $t \le d_i$ | 9 de 27 |

<details>
<summary>Salida de <code>python ejercicio_10.py</code></summary>

```
== Instancia de trabajo: m = 2, n = 8 ==
d = [2, 2, 2, 1, 1, 3, 3, 3]  w = [80, 70, 60, 50, 40, 30, 20, 10]
aceptadas (por plazo): [4, 1, 2, 3, 6, 7]  rechazadas: [5, 8]
penalización: 50  fuerza bruta: 50

== Traza del goloso ==
tarea 1 (d=2, w=80): N_1..N_3 = [0, 1, 1]  m·t = [2, 4, 6]  -> entra
tarea 2 (d=2, w=70): N_1..N_3 = [0, 2, 2]  m·t = [2, 4, 6]  -> entra
tarea 3 (d=2, w=60): N_1..N_3 = [0, 3, 3]  m·t = [2, 4, 6]  -> entra
tarea 4 (d=1, w=50): N_1..N_3 = [1, 4, 4]  m·t = [2, 4, 6]  -> entra
tarea 5 (d=1, w=40): N_1..N_3 = [2, 5, 5]  m·t = [2, 4, 6]  -> se rechaza (N_2 > 4)
tarea 6 (d=3, w=30): N_1..N_3 = [1, 4, 5]  m·t = [2, 4, 6]  -> entra
tarea 7 (d=3, w=20): N_1..N_3 = [1, 4, 6]  m·t = [2, 4, 6]  -> entra
tarea 8 (d=3, w=10): N_1..N_3 = [1, 4, 7]  m·t = [2, 4, 6]  -> se rechaza (N_3 > 6)

== Horario EDF ==
tarea 4: máquina 1, instante 1 (plazo 1)
tarea 1: máquina 2, instante 1 (plazo 2)
tarea 2: máquina 1, instante 2 (plazo 2)
tarea 3: máquina 2, instante 2 (plazo 2)
tarea 6: máquina 1, instante 3 (plazo 3)
tarea 7: máquina 2, instante 3 (plazo 3)
válido: True

== Certificado de corte para S + {tarea 5} ==
flujo máximo 4 de 5; corte de capacidad 4; tareas en A: [1, 2, 3, 4, 5]; D = 2; N_D = 5 > m·D = 4

== Las tres tentaciones: instancias donde pierden (de 1500) ==
regla                                         tensas           al azar  plazos distintos    urgentes caras
comprobar solo en d_x (atajo)                253 de 1500            73 de 1500             0 de 1500             0 de 1500
olvidar las máquinas (N_t <= t)             1010 de 1500           509 de 1500             0 de 1500           541 de 1500
primer ajuste por máquina                     50 de 1500             2 de 1500             0 de 1500             0 de 1500
```

</details>

<details>
<summary>Salida de <code>python test_ejercicio_10.py</code></summary>

```
ok    test_a_horario_equivale_a_emparejamiento
ok    test_a_tamano_de_la_red
ok    test_a_vecindades_anidadas
ok    test_b_certificado_de_corte
ok    test_b_con_una_maquina_es_el_capitulo_10
ok    test_b_conteo_al_azar
ok    test_b_conteo_exhaustivo_pequeno
ok    test_b_flujo_equivale_al_conteo
ok    test_b_horario_edf_es_valido
ok    test_b_tope_ceil_n_sobre_m
ok    test_b_valor_del_flujo_es_s_menos_delta
ok    test_c_el_comprobador_sabe_decir_que_no
ok    test_c_intercambio_por_camino_de_aumento
ok    test_c_intercambio_por_conteo
ok    test_c_matroide_en_un_bipartito_cualquiera
ok    test_c_matroide_por_fuerza_bruta
ok    test_d_el_conteo_crece_como_n_cuadrado
ok    test_d_goloso_es_optimo
ok    test_d_hk_cumple_el_teorema_del_capitulo_13
ok    test_d_incremental_cuesta_a_lo_sumo_e_por_consulta
ok    test_d_los_cuatro_oraculos_aceptan_lo_mismo
ok    test_d_oraculos_por_consulta
ok    test_instancia_de_trabajo
ok    test_t1_el_atajo_pierde_solo_con_baterias_al_azar
ok    test_t2_olvidar_las_maquinas_rechaza_conjuntos_que_caben
ok    test_t3_primer_ajuste_por_maquina_no_es_optimo
ok    test_traza_de_rechazos

27 de 27 pruebas pasan
```

</details>

<details>
<summary>Contenido de <code>ejercicio-10-mediciones.txt</code></summary>

```
m = 2, plazos 1..n//(2m)+1, promedio de 5 instancias por tamaño; operaciones (aristas/pasos examinados)
    n       conteo  incremental             hk  hk/conteo  s conteo   s incr     s hk
   10          145          126            783          5    0.0000    0.000    0.000
   20          579          953           7309         13    0.0000    0.000    0.001
   40         2246         4637          54572         24    0.0001    0.001    0.004
   80         8907        37388         499933         56    0.0002    0.014    0.035
  160        35434       270279        5088253        144    0.0007    0.038    0.350
  320       141081      2171647       50438123        358    0.0028    0.285    3.414
pendientes log-log: conteo 1.98  incremental 2.79  hk 3.18

n = 120, promedio de 5 instancias, según el número de máquinas
  m     conteo  incremental           hk  hk/conteo
  1      19837        99720      1806100         91
  2      19933       114523      1852110         93
  4      20090       134501      1838894         92
  8      20070       140194      1705405         85
```

</details>

## 7. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-10.md` | este documento |
| `ejercicio_10.py` | el modelo bipartito, los cuatro oráculos (conteo, flujo, Hopcroft-Karp, incremental), el goloso, la fuerza bruta, las tres tentaciones y el informe |
| `test_ejercicio_10.py` | los 27 casos de prueba |
| `ejercicio_10_figuras.py` | genera las figuras y `ejercicio-10-mediciones.txt` (semillas fijas) |
| `ejercicio-10-fig-modelo.png` | Figura 1 |
| `ejercicio-10-fig-criterio.png` | Figura 2 |
| `ejercicio-10-fig-costos.png` | Figura 3 |
| `ejercicio-10-mediciones.txt` | las tablas de operaciones |
