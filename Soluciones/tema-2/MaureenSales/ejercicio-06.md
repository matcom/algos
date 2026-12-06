# Ejercicio 6 — Tareas con plazos y duraciones distintas

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: retraso máximo y el plazo más cercano, tareas unitarias con plazos como matroide, el intercambio (I3), los pesos que rompen al goloso · Dificultad: ★★

---

## Enunciado

> En las tareas con plazos y penalizaciones todas duran 1. Ahora la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$, y un conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una a tiempo.
> (a) Con el teorema del retraso máximo, da un oráculo de costo $O(n \log n)$ que decida si un conjunto es factible.
> (b) Demuestra que los conjuntos factibles ya no forman un matroide, con una instancia de tres tareas.
> (c) Construye con el teorema "sin intercambio, hay pesos que lo rompen" los pesos que hacen fallar al goloso en tu instancia, y comprueba que falla.
> (d) Si todas las tareas duran lo mismo, $t_i = t$, ¿se recupera el matroide? Demuéstralo o da un contraejemplo.

---

## 1. Marco teórico y modelo

El ejercicio toma un resultado conocido (las tareas unitarias con plazos forman un matroide) y pregunta qué se rompe al permitir que las tareas duren distinto. Hacen falta tres piezas, todas ya vistas en otros ejercicios del tema.

### 1.1 El retraso máximo y el plazo más cercano

Si una tarea termina en $f_i$ y su plazo es $d_i$, su **retraso** es $\max(0, f_i - d_i)$. El teorema del retraso máximo dice que atenderlas **por plazo creciente**, sin huecos, minimiza el mayor retraso. Se demuestra por intercambio: si dos tareas vecinas están en orden "equivocado" ($d_i > d_j$ e $i$ antes que $j$), cambiarlas no mueve a nadie más, $j$ termina antes, e $i$ termina cuando antes terminaba $j$ pero con un plazo más holgado. Es como estudiar primero para el examen más cercano: si así no llegas a tiempo a alguno, de ninguna otra forma llegas. Esa frase es justo el oráculo de (a).

### 1.2 Tareas unitarias: el lema del conteo y el matroide

Cuando todas duran 1, un conjunto $S$ se puede atender a tiempo si y solo si

$$
N_k(S) = |\{i \in S : d_i \le k\}| \le k \qquad \text{para todo } k :
$$

en las primeras $k$ unidades de tiempo caben como mucho $k$ tareas, así que no puede haber más de $k$ con plazo $\le k$. Por ejemplo, tres tareas con plazo 2 no caben, porque $N_2 = 3 > 2$. Con este conteo se demuestra que los conjuntos factibles cumplen (I3) y forman un **matroide**, y por Rado-Edmonds el goloso "de mayor a menor penalización, agregar si sigue siendo factible" es óptimo para toda penalización.

### 1.3 Matroides, (I3) y los pesos que rompen al goloso

Recordatorio del ejercicio 4. Un sistema de independencia es un **matroide** si cumple **(I3)**: si $|A| < |B|$, algún elemento de $B \setminus A$ se puede añadir a $A$. El teorema de Rado-Edmonds dice que, si (I3) falla para un par $A, B$ con $a = |A|$, los pesos $a + 2$ en $A$ y $a + 1$ en $B \setminus A$ hacen fallar al goloso: $A$ entra primero, después no entra nada de $B$, y $B$ pesa más. Ese es el plan de (b) y (c): encontrar el par y poner los pesos.

### 1.4 El modelo

Una máquina atiende tareas una a la vez, sin interrupciones, desde el instante 0. La tarea $i$ dura $t_i$, tiene plazo $d_i$ y penalización $w_i \ge 0$ si termina tarde. Como con tareas unitarias, minimizar la penalización total es lo mismo que **maximizar el peso de un conjunto que se puede atender entero a tiempo**: ese conjunto va primero, y las demás después, pagando. Llamo **factible** a ese conjunto. La pregunta es si los factibles forman un matroide, porque entonces el goloso "de mayor a menor penalización, agregar si sigue siendo factible" es óptimo para toda penalización.

## 2. (a) El oráculo: el plazo más cercano

**Teorema (retraso máximo).** Atender las tareas por plazo creciente, sin huecos, minimiza el retraso máximo $L = \max_i \max(0, f_i - d_i)$.

La idea es no probar todos los órdenes posibles, que son $|S|!$, sino solo uno: el que el teorema garantiza que es el mejor. Un conjunto $S$ es factible si y solo si algún orden de $S$ tiene $L = 0$. Por el teorema, eso pasa si y solo si **el orden por plazo creciente** tiene $L = 0$. El oráculo ordena $S$ por plazo y comprueba que cada tarea termina a tiempo:

```python
def factible(S, t, d):
    """¿Se puede atender S entero a tiempo? Plazo más cercano primero."""
    fin = 0
    for i in sorted(S, key=lambda i: d[i]):
        fin += t[i]
        if fin > d[i]:
            return False
    return True
```

**Correctitud.** Si devuelve `True`, el orden por plazo es un horario con todas a tiempo. Si devuelve `False`, el orden por plazo tiene $L > 0$, y como minimiza $L$, todo orden tiene $L > 0$: ninguno las atiende a todas a tiempo. Los órdenes con huecos no ayudan: quitar un hueco adelanta tareas y no atrasa ninguna.

**Costo.** Ordenar, $O(|S| \log |S|)$, más un recorrido $O(|S|)$: $O(n \log n)$. (El goloso hace $n$ consultas; si las tareas se ordenan por plazo una vez al principio, cada consulta se puede hacer en $O(n)$ insertando la tarea nueva en su lugar.)

Con $t_i = 1$ el oráculo es el conteo $N_k(S) \le k$ de las tareas unitarias: la tarea en la posición $p$ del orden por plazo termina en $p$, y llega a tiempo si $p \le d$.

## 3. (b) Ya no es un matroide

La instancia se busca igual que en los intervalos del ejercicio 4: un elemento "largo" que ocupa el sitio de dos "cortos". Aquí el largo es una tarea que dura 2.

Las herencias valen: $\emptyset$ es factible, y si $S$ es factible, quitar tareas de un horario a tiempo y correr las demás hacia adelante no atrasa a ninguna. Falla el intercambio con tres tareas:

| tarea | duración $t_i$ | plazo $d_i$ |
|---|---|---|
| 1 | 2 | 2 |
| 2 | 1 | 2 |
| 3 | 1 | 2 |

$$
A = \{1\}, \qquad B = \{2, 3\}.
$$

- $A$ es factible: la tarea 1 termina en 2.
- $B$ es factible: las tareas 2 y 3 terminan en 1 y en 2.
- $|A| = 1 < 2 = |B|$, pero $A \cup \{2\}$ y $A \cup \{3\}$ ocupan 3 unidades de tiempo y las dos tareas tienen plazo 2: el orden por plazo termina la segunda en 3. Ninguna se puede agregar.

(I3) falla, así que no es un matroide. Lo que rompe el intercambio es que el intercambio **cuenta elementos**, y aquí lo que se gasta es **tiempo**: la tarea 1 ocupa lo mismo que las dos cortas juntas. Con tareas unitarias, contar tareas y contar tiempo es lo mismo, y por eso allí el Lema del conteo daba un matroide.

![Ilustración](svgviewer-tareas-duracion.png)

## 4. (c) Los pesos que rompen al goloso

La construcción toma un par $A, B$ donde falla (I3), con $a = |A|$, y pone

$$
w(e) = \begin{cases} a + 2 & e \in A, \\ a + 1 & e \in B \setminus A, \\ 0 & \text{en otro caso.} \end{cases}
$$

Con $a = 1$: $w_1 = 3$, $w_2 = w_3 = 2$.

**El goloso.** Examina primero la tarea 1 (peso 3) y la toma. Después la 2: $\{1, 2\}$ no es factible, la rechaza. Después la 3: $\{1, 3\}$ no es factible, la rechaza. Peso **3**; paga de penalización $w_2 + w_3 = 4$.

**El óptimo.** $\{2, 3\}$ pesa **4**; paga $w_1 = 3$.

$$
w(B) - w(\text{goloso}) = 4 - 3 = 1 = c + 1, \quad c = |A \cap B| = 0,
$$

que es exactamente la diferencia que da la demostración. Los pesos tienen que separar $a + 2$ de $a + 1$: con el mismo peso en las tres tareas, el goloso podría examinar primero las cortas y acertar.

## 5. (d) Duraciones iguales: sí se recupera el matroide

**Afirmación.** Si $t_i = t$ para toda tarea, los conjuntos factibles son los independientes de un matroide.

La intuición: si todas duran lo mismo, contar tareas vuelve a medir el tiempo, que es justo lo que se había perdido en (b). Basta cambiar de unidad de medida, como pasar de minutos a "turnos de $t$ minutos".

*Demostración.* Reduzco al caso unitario. Defino el plazo en unidades de $t$:

$$
d'_i = \Big\lfloor \frac{d_i}{t} \Big\rfloor .
$$

En el orden por plazo, la tarea en la posición $p$ termina en $p\,t$, y llega a tiempo si y solo si $p\,t \le d_i$, es decir, $p \le d_i / t$, y como $p$ es entero, $p \le d'_i$. (El orden por $d$ y el orden por $d'$ son compatibles: $d$ no decreciente implica $d'$ no decreciente.) Así que $S$ es factible con duraciones $t$ y plazos $d$ si y solo si es factible como conjunto de tareas **unitarias** con plazos $d'$, y por el lema del conteo eso es

$$
N_k(S) \le k \quad \text{para todo } k, \qquad N_k(S) = |\{i \in S : d'_i \le k\}| .
$$

Por ejemplo, con $t = 3$ y plazos $7, 6, 2$, los plazos en turnos son $2, 2, 0$: las dos primeras caben (terminan en 3 y 6), y la tercera no cabe nunca. Esos conjuntos forman un matroide (el resultado de las tareas unitarias). La familia de factibles es **la misma** familia, así que también es un matroide. $\square$

Un detalle: si $d_i < t$, entonces $d'_i = 0$ y la tarea no cabe nunca, ni sola. Es un elemento que no está en ningún independiente (un **lazo**, en el lenguaje de matroides), y no rompe nada: la demostración del intercambio con tareas unitarias toma $k \in \{0, \dots, n\}$ con $N_0 = 0$ para los dos conjuntos, y en un factible no hay tareas con $d' = 0$.

**Consecuencia.** Con duraciones iguales, el goloso de mayor a menor penalización con el oráculo de (a) es óptimo para toda penalización. Con duraciones distintas no hay garantía: (c) construye una entrada donde falla. La hipótesis "todas duran 1" de las tareas unitarias no era por comodidad: es la que hace que contar tareas mida el tiempo.

---

## 6. Casos de prueba

1. El oráculo contra la fuerza bruta sobre todas las permutaciones.
2. El comprobador de matroides por fuerza bruta: la instancia de (b) no lo es; con duraciones al azar una parte no lo es; con duraciones iguales, todas lo son.
3. La construcción de (c), sobre la instancia de (b) y automatizada sobre instancias al azar.
4. El goloso contra la fuerza bruta, con duraciones iguales y distintas.

```python
import itertools, random

def factible_bruto(S, t, d):
    for orden in itertools.permutations(S):
        fin, ok = 0, True
        for i in orden:
            fin += t[i]
            ok = ok and fin <= d[i]
        if ok:
            return True
    return False

def familia(n, t, d):
    return {frozenset(C) for r in range(n + 1)
            for C in itertools.combinations(range(n), r) if factible(C, t, d)}

def es_matroide(I):
    if frozenset() not in I or any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A) for A in I for B in I if len(A) < len(B))

def par_que_rompe(I):
    return next((A, B) for A in I for B in I
                if len(A) < len(B) and not any(A | {e} in I for e in B - A))

def goloso(n, w, t, d):
    S = []
    for e in sorted(range(n), key=lambda e: -w[e]):
        if factible(S + [e], t, d):
            S.append(e)
    return S

def mejor(n, w, t, d):
    return max(sum(w[i] for i in C) for C in familia(n, t, d))

# 1) el oráculo
rng = random.Random(6)
for _ in range(3000):
    n = rng.randint(1, 6)
    t = [rng.randint(1, 4) for _ in range(n)]
    d = [rng.randint(1, 12) for _ in range(n)]
    S = [i for i in range(n) if rng.random() < 0.6]
    assert factible(S, t, d) == factible_bruto(S, t, d)
print("oráculo == fuerza bruta en 3000 conjuntos")

# 2) la instancia de (b)
t, d = [2, 1, 1], [2, 2, 2]
I = familia(3, t, d)
print("(b) factibles:", sorted(sorted(i + 1 for i in C) for C in I), "  matroide:", es_matroide(I))
A, B = par_que_rompe(I)
print("    par que rompe (I3): A =", sorted(i + 1 for i in A), " B =", sorted(i + 1 for i in B))

no_matroides = 0
for _ in range(500):
    n = rng.randint(2, 6)
    tt = [rng.randint(1, 4) for _ in range(n)]
    dd = [rng.randint(1, 12) for _ in range(n)]
    no_matroides += not es_matroide(familia(n, tt, dd))
print(f"duraciones al azar: {no_matroides} de 500 instancias no son matroide")

iguales_ok = 0
for _ in range(500):
    n, T = rng.randint(2, 6), rng.randint(1, 4)
    dd = [rng.randint(0, 12) for _ in range(n)]
    I = familia(n, [T] * n, dd)
    assert es_matroide(I)
    # (d) la reducción: factible con duración T y plazo d <=> unitaria con plazo d // T
    assert I == familia(n, [1] * n, [x // T for x in dd])
    iguales_ok += 1
print(f"duraciones iguales: {iguales_ok} de 500 son matroide, y coinciden con las unitarias de plazo ⌊d/t⌋")

# 3) los pesos del teorema, en la instancia de (b)
a = len(A)
w = [a + 2 if e in A else a + 1 if e in B else 0 for e in range(3)]
G = goloso(3, w, t, d)
print(f"(c) pesos {w}: el goloso toma {sorted(i + 1 for i in G)} (peso {sum(w[i] for i in G)}),"
      f" el óptimo pesa {mejor(3, w, t, d)}")
assert sum(w[i] for i in G) == 3 and mejor(3, w, t, d) == 4

fallan = probadas = 0
for _ in range(500):
    n = rng.randint(2, 6)
    tt = [rng.randint(1, 4) for _ in range(n)]
    dd = [rng.randint(1, 12) for _ in range(n)]
    I = familia(n, tt, dd)
    if es_matroide(I):
        continue
    A2, B2 = par_que_rompe(I)
    ww = [len(A2) + 2 if e in A2 else len(A2) + 1 if e in B2 else 0 for e in range(n)]
    probadas += 1
    fallan += sum(ww[i] for i in goloso(n, ww, tt, dd)) < mejor(n, ww, tt, dd)
print(f"    la construcción hace fallar al goloso en {fallan} de {probadas} instancias no matroide")

# 4) el goloso con penalizaciones al azar
for nombre, durac in [("duraciones distintas", lambda n: [rng.randint(1, 4) for _ in range(n)]),
                      ("duraciones iguales", lambda n: [rng.randint(1, 4)] * n)]:
    malas = 0
    for _ in range(1000):
        n = rng.randint(1, 7)
        tt = durac(n)
        dd = [rng.randint(1, 14) for _ in range(n)]
        ww = [rng.randint(1, 50) for _ in range(n)]
        malas += sum(ww[i] for i in goloso(n, ww, tt, dd)) < mejor(n, ww, tt, dd)
    print(f"{nombre:22}: el goloso no es óptimo en {malas} de 1000")
```

### Salida

```text
oráculo == fuerza bruta en 3000 conjuntos
(b) factibles: [[], [1], [2], [2, 3], [3]]   matroide: False
    par que rompe (I3): A = [1]  B = [2, 3]
duraciones al azar: 61 de 500 instancias no son matroide
duraciones iguales: 500 de 500 son matroide, y coinciden con las unitarias de plazo ⌊d/t⌋
(c) pesos [3, 2, 2]: el goloso toma [1] (peso 3), el óptimo pesa 4
    la construcción hace fallar al goloso en 81 de 81 instancias no matroide
duraciones distintas  : el goloso no es óptimo en 16 de 1000
duraciones iguales    : el goloso no es óptimo en 0 de 1000
```

La última línea es la consecuencia de (d) medida: con duraciones iguales el goloso acierta siempre, como garantiza el teorema del goloso sobre un matroide; con duraciones distintas falla en pocas instancias al azar (16 de 1000: penalizaciones al azar rara vez caen en los pesos malos), y sin embargo la construcción de (c) lo hace fallar en **todas** las que no son matroide. Una batería al azar casi no ve el problema; la demostración dice dónde buscarlo.

## 7. Conclusión

| pregunta | respuesta |
|---|---|
| (a) oráculo | ordenar por plazo y comprobar que todas terminan a tiempo; correcto porque el plazo más cercano minimiza el retraso máximo; $O(n \log n)$ |
| (b) no matroide | $t = (2, 1, 1)$, $d = (2, 2, 2)$: $A = \{1\}$ y $B = \{2, 3\}$ rompen (I3) |
| (c) pesos | $w = (3, 2, 2)$: el goloso toma $\{1\}$ y pesa 3, el óptimo $\{2, 3\}$ pesa 4 |
| (d) $t_i = t$ | sí es matroide: es el de las tareas unitarias con plazos $\lfloor d_i/t \rfloor$ |

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
