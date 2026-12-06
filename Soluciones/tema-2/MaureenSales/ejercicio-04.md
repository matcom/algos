# Ejercicio 4 — Intervalos: un sistema de independencia que no es matroide

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: sistemas de independencia y matroides, el intercambio (I3), Rado-Edmonds, goloso por intercambio, programación dinámica y principio de optimalidad · Dificultad: ★★

---

## Enunciado

> Hay $n$ intervalos $[s_i, f_i)$, y llamamos independiente a un conjunto de intervalos que no se solapan dos a dos.
> (a) Demuestra que es un sistema de independencia y que no es un matroide.
> (b) Tomar el que termina primero da la mayor cantidad de intervalos (se demuestra por intercambio). ¿Por qué eso no contradice el teorema que dice que, si no hay matroide, hay pesos que rompen al goloso?
> (c) Ahora cada intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso falla y otra donde falla el que termina primero.
> (d) Resuelve el caso con pesos con una programación dinámica: di el estado, la recurrencia, demuestra el principio de optimalidad para ese estado y da el costo.

---

## 1. Marco teórico y modelo

El ejercicio pone a prueba la gran promesa de los golosos, el teorema de Rado-Edmonds, en un problema muy concreto: reservar una sala. Primero las herramientas, después el modelo.

### 1.1 Sistemas de independencia y matroides

Un **sistema de independencia** es un conjunto finito $E$ con una familia $\mathcal I$ de subconjuntos, los **independientes**, que cumple:

- **(I1)** $\emptyset \in \mathcal I$;
- **(I2) herencia**: si $B \in \mathcal I$ y $A \subseteq B$, entonces $A \in \mathcal I$. Quitar elementos nunca rompe la independencia.

Una **base** es un independiente maximal, al que no se le puede añadir nada. El sistema es un **matroide** si además cumple

- **(I3) intercambio**: si $A, B \in \mathcal I$ y $|A| < |B|$, hay algún $e \in B \setminus A$ con $A \cup \{e\} \in \mathcal I$.

Es decir, un independiente pequeño siempre se puede agrandar con algo de uno más grande. De ahí sale que en un matroide **todas las bases tienen el mismo tamaño**: si una base fuera más pequeña que otra, (I3) permitiría agrandarla. Los ejemplos clásicos son el matroide uniforme (los subconjuntos de tamaño $\le k$), el lineal (vectores linealmente independientes, de donde viene el nombre) y el gráfico (conjuntos de aristas sin ciclos). Para mostrar que algo **no** es un matroide basta un par $A, B$ que rompa (I3).

### 1.2 El goloso de Rado-Edmonds

Con pesos $w \ge 0$, el goloso genérico recorre los elementos **de mayor a menor peso** y agrega cada uno si el conjunto sigue siendo independiente. En el matroide gráfico es Kruskal. El teorema de Rado-Edmonds caracteriza cuándo funciona:

- **Teorema 1.** Si $(E, \mathcal I)$ es un matroide, el goloso es óptimo **para toda** $w \ge 0$, con cualquier desempate.
- **Teorema 2.** Si es un sistema de independencia que **no** es matroide, **existe** una $w \ge 0$ que lo hace fallar.

Matroide equivale a "el goloso funciona siempre". La letra pequeña del Teorema 2, **"existe"**, es la clave de (b).

### 1.3 "El que termina primero"

Sin pesos, para elegir la mayor cantidad de intervalos que no se solapan, el goloso clásico ordena por fin y toma cada intervalo compatible con los ya elegidos: terminar pronto deja libre el mayor tiempo posible. Se demuestra por intercambio. La primera elección del goloso termina no después que la primera de cualquier óptimo, así que se puede poner en su lugar sin solapar nada, y el goloso "va siempre por delante". Ese argumento usa la **geometría** de los intervalos, no el axioma (I3).

### 1.4 Programación dinámica y principio de optimalidad

Cuando ningún goloso sirve, una programación dinámica necesita cuatro piezas: un **estado** (un subproblema descrito por pocos parámetros), una **recurrencia** (normalmente, decidir si un elemento entra o no), la demostración del **principio de optimalidad** (que lo que queda de una solución óptima es óptimo para su subproblema) y el **costo** (estados por trabajo por estado). La pregunta que guía el diseño del estado es: **¿qué necesita saber el resto de la solución sobre lo que ya se decidió?** Si el estado guarda menos de lo necesario, la recurrencia combina piezas incompatibles. En (d) eso decide el orden de los intervalos.

### 1.5 El modelo

$E$ es el conjunto de los $n$ intervalos, con $s_i < f_i$. Dos intervalos $[s_i, f_i)$ y $[s_j, f_j)$ **se solapan** si comparten algún punto, es decir, si $s_i < f_j$ y $s_j < f_i$. Como son semiabiertos, $[0, 5)$ y $[5, 10)$ **no** se solapan, igual que una reunión de 9 a 10 y otra de 10 a 11 pueden ocupar la misma sala. $\mathcal I$ es la familia de los conjuntos de intervalos que no se solapan dos a dos.

```python
def se_solapan(a, b):
    return a[0] < b[1] and b[0] < a[1]

def independiente(S):
    return all(not se_solapan(S[i], S[j]) for i in range(len(S)) for j in range(i + 1, len(S)))
```

## 2. (a) Sistema de independencia, pero no matroide

**(I1)** $\emptyset \in \mathcal I$: no hay dos intervalos que se solapen.

**(I2) Herencia.** Si $B \in \mathcal I$ y $A \subseteq B$, cada par de intervalos de $A$ es un par de $B$, y no se solapa. Entonces $A \in \mathcal I$. Si ninguna reunión de una agenda choca con otra, cancelar algunas no crea choques.

**(I3) falla.** La idea es un intervalo largo que choque con dos cortos compatibles entre sí. Tomo

$$
A = \{[0, 10)\}, \qquad B = \{[0, 5),\; [5, 10)\}.
$$

Los dos son independientes ($[0,5)$ y $[5,10)$ solo se tocan en el borde abierto), y $|A| = 1 < 2 = |B|$. Pero los dos elementos de $B \setminus A$ se solapan con $[0, 10)$, así que ningún $A \cup \{e\}$ con $e \in B \setminus A$ es independiente. El intercambio dice que un independiente chico siempre se puede agrandar con algún elemento de uno más grande; aquí $A$ es una base (no se puede agrandar) de tamaño 1 y $B$ es una base de tamaño 2. En un matroide todas las bases tienen el mismo tamaño, y aquí no.

Es el mismo fenómeno que los emparejamientos del diamante: la diagonal $ac$ bloquea las dos aristas opuestas, y aquí el intervalo largo bloquea a los dos cortos.

![Ilustración](svgviewer-intervalos.png)

## 3. (b) Por qué el que termina primero no contradice el teorema

El teorema de Rado-Edmonds tiene dos mitades:

- **Teorema 1.** Si $(E, \mathcal I)$ es un matroide, el goloso "de mayor a menor peso, agregar lo que deja el conjunto independiente" es óptimo **para toda** función de peso $w \ge 0$.
- **Teorema 2.** Si $(E, \mathcal I)$ es un sistema de independencia que **no** es matroide, **existe** una función de peso $w \ge 0$ para la que ese goloso falla.

A primera vista hay una paradoja: los intervalos no forman un matroide, el Teorema 2 dice que entonces el goloso falla, y sin embargo "el que termina primero" es un goloso que funciona. El resultado de los intervalos no contradice el Teorema 2 por dos razones, y las dos importan:

1. **Habla de un solo peso.** Contar intervalos es la función de peso constante $w_i = 1$. El Teorema 2 afirma que *alguna* $w$ rompe al goloso, no que las rompa todas. Para los intervalos, la $w$ que lo rompe es la de la construcción: con $a = |A| = 1$, peso $a + 2 = 3$ a $[0, 10)$ y $a + 1 = 2$ a cada intervalo de $B \setminus A$. El goloso toma primero $[0, 10)$ y se queda en 3; $B$ pesa 4. Los pesos $a + 2$ y $a + 1$ no son casuales: hacen que $A$ entre entero primero y que, por el fallo de (I3), después no entre nada de $B$. El goloso suma $a(a+2) = a^2 + 2a$, mientras que $B$, con al menos $a + 1$ elementos de peso al menos $a + 1$, suma al menos $(a+1)^2 = a^2 + 2a + 1$.
2. **El goloso no es el mismo.** El goloso de Rado-Edmonds ordena por peso. Con $w_i = 1$ todos empatan, y el orden queda **sin especificar**: si los empates se rompen al revés, tomando primero $[0, 10)$, el goloso de Rado-Edmonds devuelve 1 intervalo donde se podían 2. "El que termina primero" es una regla de desempate **particular**, y la optimalidad sale de un argumento de intercambio que usa la geometría de los intervalos (la primera elección del goloso termina no después que la primera de cualquier óptimo, y se puede cambiar por ella), no del intercambio (I3). En un matroide el desempate no importa; aquí es todo.

Dicho de otro modo: el Teorema 1 garantiza un goloso que funciona **para todos los pesos y con cualquier desempate**. Sin (I3) se pierde esa garantía uniforme, y lo que queda son resultados para pesos y órdenes concretos, que hay que demostrar uno por uno.

## 4. (c) Dos instancias con pesos

**El goloso por peso falla.** Es la del Teorema 2:

| intervalo | $[0, 10)$ | $[0, 5)$ | $[5, 10)$ |
|---|---|---|---|
| peso | 3 | 2 | 2 |

Toma $[0, 10)$ (peso 3) y los otros dos se solapan con él: **3**. El óptimo toma $[0, 5)$ y $[5, 10)$: **4**.

**El que termina primero falla.**

| intervalo | $[0, 5)$ | $[0, 10)$ |
|---|---|---|
| peso | 1 | 10 |

Toma $[0, 5)$, que termina primero, y descarta $[0, 10)$, que se solapa: **1**. El óptimo es $[0, 10)$ solo: **10**. La regla ignora los pesos, y por eso pierde todo lo que se quiera: con peso $W$ en el intervalo largo, el cociente es $1/W$.

Lo curioso es que cada goloso resuelve bien la instancia del otro:

| | pesos $3, 2, 2$ | pesos $1, 10$ |
|---|---|---|
| goloso por peso | 3 de 4 | 10 de 10 |
| el que termina primero | 4 de 4 | 1 de 10 |

El de peso mira cuánto vale un intervalo y no cuánto tiempo bloquea; el de fin mira cuánto tiempo deja libre y no cuánto vale. El óptimo depende de las dos cosas a la vez, y eso pide comparar las opciones con su valor real, que es lo que hace la programación dinámica.

## 5. (d) Programación dinámica

**Orden.** Numero los intervalos por fin no decreciente, $f_1 \le f_2 \le \dots \le f_n$, y defino

$$
p(j) = \max\{\, i < j : f_i \le s_j \,\} \quad(\text{o } 0 \text{ si no hay}),
$$

el último intervalo que termina antes de que empiece $j$.

**Estado.** $\text{OPT}(j)$ es el mayor peso de un independiente formado por intervalos de $\{1, \dots, j\}$, con $\text{OPT}(0) = 0$. El estado es lo que una parte de la solución le tiene que contar al resto, y nada más: si la solución toma $j$, lo único que el resto necesita saber es "nada puede terminar después de $s_j$", y eso es exactamente "el prefijo $1, \dots, p(j)$".

**Recurrencia.**

$$
\text{OPT}(j) = \max\big(\,\text{OPT}(j-1),\;\; w_j + \text{OPT}(p(j))\,\big).
$$

```python
from bisect import bisect_right

def intervalos_con_peso(I, w):
    """Mayor peso de un conjunto de intervalos sin solapes, y el conjunto."""
    orden = sorted(range(len(I)), key=lambda i: I[i][1])          # por fin
    fines = [I[i][1] for i in orden]
    p = [bisect_right(fines, I[orden[j]][0], 0, j) for j in range(len(orden))]
    # p[j]: cuántos intervalos (en el orden) terminan antes de que empiece el j-ésimo
    OPT = [0] * (len(orden) + 1)
    for j in range(1, len(orden) + 1):
        i = orden[j - 1]
        OPT[j] = max(OPT[j - 1], w[i] + OPT[p[j - 1]])
    S, j = [], len(orden)                                          # reconstrucción
    while j > 0:
        i = orden[j - 1]
        if w[i] + OPT[p[j - 1]] >= OPT[j - 1]:
            S.append(i)
            j = p[j - 1]
        else:
            j -= 1
    return OPT[-1], sorted(S)
```

`bisect_right(fines, s_j, 0, j)` cuenta los intervalos anteriores a $j$ con $f_i \le s_j$; como `fines` está ordenado, son exactamente los primeros, y ese número es $p(j)$.

**Un ejemplo a mano.** Cuatro intervalos, ya ordenados por fin:

| $j$ | intervalo | $w_j$ | $p(j)$ | no tomar: $\text{OPT}(j-1)$ | tomar: $w_j + \text{OPT}(p(j))$ | $\text{OPT}(j)$ |
|---|---|---|---|---|---|---|
| 1 | $[0, 3)$ | 2 | 0 | 0 | $2 + 0 = 2$ | 2 |
| 2 | $[2, 5)$ | 4 | 0 | 2 | $4 + 0 = 4$ | 4 |
| 3 | $[4, 7)$ | 4 | 1 | 4 | $4 + 2 = 6$ | 6 |
| 4 | $[6, 9)$ | 3 | 2 | 6 | $3 + 4 = 7$ | 7 |

Para reconstruir se recorre hacia atrás: en $j = 4$ ganó "tomar", así que el 4 entra y se salta a $p(4) = 2$; en $j = 2$ ganó "tomar", el 2 entra y se salta a $p(2) = 0$. La solución es $\{[2,5), [6,9)\}$ con peso 7. Los golosos no la encuentran: el de peso puede abrir con $[4, 7)$ y quedarse en 6, y el de fin abre con $[0, 3)$ y también se queda en 6.

La recurrencia parece evidente, pero hay que demostrar que no combina piezas incompatibles. La demostración se apoya en un lema que dice que el prefijo $1, \dots, p(j)$ es **exactamente** lo que es compatible con $j$: ni más ni menos.

**Lema (la frontera).** Sea $j \ge 1$.
(a) Si $S \subseteq \{1, \dots, j\}$ es independiente y $j \in S$, entonces $S \setminus \{j\} \subseteq \{1, \dots, p(j)\}$.
(b) Si $S' \subseteq \{1, \dots, p(j)\}$ es independiente, $S' \cup \{j\}$ es independiente.

*Demostración.* (a) Sea $i \in S$, $i \ne j$. Entonces $i < j$, así que $f_i \le f_j$, y no se solapa con $j$: o bien $f_i \le s_j$, o bien $f_j \le s_i$. Lo segundo daría $s_i \ge f_j \ge f_i$, imposible porque $s_i < f_i$. Así que $f_i \le s_j$. Por el orden, todos los intervalos con $f_i \le s_j$ e $i < j$ son de índice a lo sumo $p(j)$.
(b) Todo $i \le p(j)$ cumple $f_i \le f_{p(j)} \le s_j$, así que termina antes de que empiece $j$ y no se solapa con él. Los de $S'$ no se solapan entre sí porque $S'$ es independiente. $\square$

**Teorema (principio de optimalidad).** Para todo $j$, el valor de la recurrencia es el mayor peso de un independiente de $\{1, \dots, j\}$.

*Demostración.* Por inducción en $j$. Para $j = 0$ el único independiente es el vacío. Supongamos el enunciado para todo $j' < j$, y sea $S$ un independiente de peso máximo dentro de $\{1, \dots, j\}$.

*Cota superior.* Si $j \notin S$, $S$ es un independiente de $\{1, \dots, j-1\}$ y pesa a lo sumo $\text{OPT}(j-1)$. Si $j \in S$, por el lema (a) $S \setminus \{j\}$ es un independiente (por herencia) de $\{1, \dots, p(j)\}$ y pesa a lo sumo $\text{OPT}(p(j))$; entonces $w(S) \le w_j + \text{OPT}(p(j))$. En los dos casos, $w(S)$ es a lo sumo el máximo de la recurrencia.

*Alcanzabilidad.* El mejor independiente de $\{1, \dots, j-1\}$ es un independiente de $\{1, \dots, j\}$. Y si $S'$ es el mejor de $\{1, \dots, p(j)\}$, por el lema (b) $S' \cup \{j\}$ es independiente y pesa $w_j + \text{OPT}(p(j))$. Las dos opciones de la recurrencia se alcanzan. $\square$

El paso fácil de saltarse es el lema (a): que **todo** lo compatible con $j$ y anterior a él está en el prefijo $p(j)$. Vale porque el orden es **por fin**. Si se ordenara por inicio, un intervalo anterior a $j$ en el orden podría terminar después de $s_j$, y "los compatibles con $j$" dejarían de ser un prefijo: el estado "un prefijo" contaría menos de lo necesario, y la recurrencia sería falsa (lo prueba la sección 6).

**Costo.** Ordenar, $O(n \log n)$; cada $p(j)$ con búsqueda binaria, $O(\log n)$; la tabla, $O(1)$ por entrada; la reconstrucción, $O(n)$. Total **$O(n \log n)$** en tiempo y $O(n)$ en memoria.

---

## 6. Casos de prueba

1. Los axiomas, con el comprobador por fuerza bruta: las familias de intervalos son sistemas de independencia, y la de la sección 2 no es matroide.
2. La construcción del Teorema 2, automatizada: en familias al azar que no son matroide, busco el par $A, B$ que rompe (I3), pongo los pesos $a + 2$ y $a + 1$ y compruebo que el goloso falla.
3. Las dos instancias de (c).
4. La DP contra la fuerza bruta, y los golosos contra la DP.
5. Con pesos 1, el que termina primero es óptimo; el goloso de Rado-Edmonds con un desempate malo no lo es.
6. El error de ordenar por inicio.

```python
import itertools, random

def familia(E, independiente):
    return {frozenset(C) for r in range(len(E) + 1)
            for C in itertools.combinations(E, r) if independiente(list(C))}

def es_sistema(I):
    return frozenset() in I and all(A - {x} in I for A in I for x in A)

def es_matroide(I):
    return es_sistema(I) and all(any(A | {e} in I for e in B - A)
                                 for A in I for B in I if len(A) < len(B))

def goloso_por_peso(E, w, ind):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):          # empates: el orden de E
        if ind(S + [e]):
            S.append(e)
    return S

def el_que_termina_primero(E):
    S = []
    for e in sorted(E, key=lambda e: e[1]):
        if all(not se_solapan(e, x) for x in S):
            S.append(e)
    return S

def bruta(I, w):
    return max(sum(w[i] for i in C) for r in range(len(I) + 1)
               for C in itertools.combinations(range(len(I)), r)
               if independiente([I[i] for i in C]))

def intervalos_al_azar(n, rng, L=12):
    res = set()
    while len(res) < n:
        s = rng.randrange(L)
        res.add((s, rng.randint(s + 1, L)))
    return sorted(res)

# 1) axiomas
E2 = [(0, 10), (0, 5), (5, 10)]
I2 = familia(E2, independiente)
print("sección 2: sistema de independencia:", es_sistema(I2), "  matroide:", es_matroide(I2))
rng = random.Random(4)
sistemas = matroides = 0
for _ in range(300):
    E = intervalos_al_azar(rng.randint(2, 6), rng)
    I = familia(E, independiente)
    assert es_sistema(I)
    sistemas += 1
    matroides += es_matroide(I)
print(f"300 familias al azar: todas sistemas de independencia; {matroides} son matroides")

# 2) la construcción del Teorema 2 en las que no son matroide
fallan = probadas = 0
for _ in range(300):
    E = intervalos_al_azar(rng.randint(3, 6), rng)
    I = familia(E, independiente)
    if es_matroide(I):
        continue
    A, B = next((A, B) for A in I for B in I
                if len(A) < len(B) and not any(A | {e} in I for e in B - A))
    w = {e: len(A) + 2 if e in A else len(A) + 1 if e in B else 0 for e in E}
    probadas += 1
    g = sum(w[e] for e in goloso_por_peso(E, w, independiente))
    fallan += g < max(sum(w[e] for e in C) for C in I)
print(f"Teorema 2: el goloso por peso falla en {fallan} de {probadas} familias no matroide")
assert fallan == probadas

# 3) las dos instancias de (c)
w = {(0, 10): 3, (0, 5): 2, (5, 10): 2}
print("(c) goloso por peso:", goloso_por_peso(E2, w, independiente),
      "peso", sum(w[e] for e in goloso_por_peso(E2, w, independiente)),
      "  DP:", intervalos_con_peso(E2, [w[e] for e in E2])[0])
E3, w3 = [(0, 5), (0, 10)], [1, 10]
print("(c) el que termina primero:", el_que_termina_primero(E3),
      "peso", sum(w3[E3.index(e)] for e in el_que_termina_primero(E3)),
      "  DP:", intervalos_con_peso(E3, w3))

# 4) DP contra fuerza bruta, y los golosos contra la DP
falla_peso = falla_fin = 0
for _ in range(2000):
    I = intervalos_al_azar(rng.randint(1, 9), rng, L=20)
    w = [rng.randint(0, 9) for _ in I]
    v, S = intervalos_con_peso(I, w)
    assert v == bruta(I, w) and independiente([I[i] for i in S]) and sum(w[i] for i in S) == v
    wd = dict(zip(I, w))
    falla_peso += sum(wd[e] for e in goloso_por_peso(I, wd, independiente)) < v
    falla_fin += sum(wd[e] for e in el_que_termina_primero(I)) < v
print(f"DP == fuerza bruta en 2000 instancias;  el goloso por peso falla en {falla_peso},"
      f" el que termina primero en {falla_fin}")

# 5) con pesos 1
desempate_malo = 0
for _ in range(2000):
    I = intervalos_al_azar(rng.randint(1, 9), rng, L=20)
    uno = {e: 1 for e in I}
    v = intervalos_con_peso(I, [1] * len(I))[0]
    assert len(el_que_termina_primero(I)) == v
    largos_primero = sorted(I, key=lambda e: e[0] - e[1])          # desempate: el más largo
    desempate_malo += len(goloso_por_peso(largos_primero, uno, independiente)) < v
print(f"pesos 1: el que termina primero es óptimo en las 2000;"
      f" Rado-Edmonds desempatando por el más largo falla en {desempate_malo}")

# 6) el error: ordenar por inicio en vez de por fin
def dp_por_inicio(I, w):
    orden = sorted(range(len(I)), key=lambda i: I[i][0])
    OPT = [0] * (len(I) + 1)
    for j in range(1, len(I) + 1):
        i = orden[j - 1]
        p = max([k for k in range(j - 1) if I[orden[k]][1] <= I[i][0]], default=-1) + 1
        OPT[j] = max(OPT[j - 1], w[i] + OPT[p])
    return OPT[-1]

malas = sum(dp_por_inicio(I, w) != intervalos_con_peso(I, w)[0]
            for I, w in ((I, [rng.randint(0, 9) for _ in I])
                         for I in (intervalos_al_azar(rng.randint(2, 9), rng, L=20)
                                   for _ in range(2000))))
print(f"la misma recurrencia ordenando por inicio: {malas} de 2000 respuestas equivocadas")
I6, w6 = [(0, 3), (1, 2), (2, 3)], [2, 1, 1]
print("ejemplo:", I6, "pesos", w6, ": por inicio", dp_por_inicio(I6, w6),
      "  por fin", intervalos_con_peso(I6, w6)[0], "  fuerza bruta", bruta(I6, w6))
assert dp_por_inicio(I6, w6) == 3 and bruta(I6, w6) == 2
```

### Salida

```text
sección 2: sistema de independencia: True   matroide: False
300 familias al azar: todas sistemas de independencia; 145 son matroides
Teorema 2: el goloso por peso falla en 170 de 170 familias no matroide
(c) goloso por peso: [(0, 10)] peso 3   DP: 4
(c) el que termina primero: [(0, 5)] peso 1   DP: (10, [1])
DP == fuerza bruta en 2000 instancias;  el goloso por peso falla en 305, el que termina primero en 911
pesos 1: el que termina primero es óptimo en las 2000; Rado-Edmonds desempatando por el más largo falla en 959
la misma recurrencia ordenando por inicio: 412 de 2000 respuestas equivocadas
ejemplo: [(0, 3), (1, 2), (2, 3)] pesos [2, 1, 1] : por inicio 3   por fin 2   fuerza bruta 2
```

Lo que muestran las cifras. Cerca de la mitad de las familias chicas al azar resultan ser matroides, por casualidad: con pocos intervalos a menudo ninguno bloquea a dos que sean compatibles entre sí (por ejemplo, si todos se solapan con todos, los independientes son los de a lo sumo un elemento, un matroide uniforme). En **todas** las que no lo son la construcción del Teorema 2 rompe al goloso, como dice la demostración. Con pesos, los dos golosos fallan a menudo: el de peso porque un intervalo largo y pesado bloquea a varios, el de fin porque no mira los pesos. Con pesos 1, el que termina primero acierta siempre, y el goloso de Rado-Edmonds con el desempate "el más largo primero" falla: es el punto 2 de la sección 3 medido.

La última prueba es el error que anunciaba el lema (a): con el orden por inicio, la recurrencia sobre prefijos da respuestas equivocadas. En el ejemplo, el orden por inicio es $[0,3), [1,2), [2,3)$. Al considerar $[2,3)$, el último anterior que termina antes de 2 es $[1,2)$, en la posición 2, y la recurrencia suma $w = 1$ a $\text{OPT}(2) = 2$, que es el valor de $\{[0,3)\}$: pero $[0,3)$ se solapa con $[2,3)$. Responde 3, el peso de un conjunto que no es independiente, cuando el óptimo es 2. El prefijo de un orden por inicio contiene intervalos que terminan **después** de $s_j$, y el lema (a) deja de valer.

## 7. Conclusión

| pregunta | respuesta |
|---|---|
| (a) | (I1) y (I2) valen; (I3) falla con $A = \{[0,10)\}$, $B = \{[0,5), [5,10)\}$ |
| (b) | el teorema dice que **algún** peso rompe al goloso por peso, y el resultado es para pesos 1 y un desempate particular |
| (c) goloso por peso | pesos $3, 2, 2$: da 3, el óptimo 4 |
| (c) el que termina primero | $[0,5)$ con peso 1 y $[0,10)$ con peso 10: da 1, el óptimo 10 |
| (d) | estado: prefijo por fin; $\text{OPT}(j) = \max(\text{OPT}(j-1),\, w_j + \text{OPT}(p(j)))$; $O(n \log n)$ |

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
