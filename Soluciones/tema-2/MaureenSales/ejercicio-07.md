# Ejercicio 7 — El goloso del vértice más pesado en un árbol

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: conjunto independiente de peso máximo en un árbol, los dos valores por vértice, (I3) y los pesos que rompen al goloso, entrada que rompe · Dificultad: ★★

---

## Enunciado

> Para el conjunto independiente de peso máximo en un árbol se propone el goloso "toma el vértice de mayor peso, borra a sus vecinos y repite".
> (a) En un camino de tres vértices, encuentra los conjuntos $A$ y $B$ donde falla (I3), construye los pesos que rompen al goloso y compara lo que da el goloso con lo que da la recurrencia de dos valores por vértice.
> (b) Construye una familia de árboles donde el goloso obtiene una fracción del óptimo tan chica como se quiera.
> (c) Las estrellas no atraparon el error plantado "si no tomo $v$, tomo a sus hijos". ¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?

---

## 1. Marco teórico y planteamiento

El ejercicio enfrenta un goloso muy natural con una programación dinámica sobre árboles, y usa la teoría de matroides para explicar por qué el goloso pierde.

### 1.1 Conjuntos independientes en un grafo

Un **conjunto independiente** de vértices es uno sin dos vecinos. Con pesos en los vértices, se busca el de mayor peso. Piensa en invitar gente a una fiesta donde nadie quiere coincidir con su jefe directo: en un organigrama (un árbol), no se puede invitar a la vez a una persona y a su jefe, y cada persona aporta cierta alegría a la fiesta. En un grafo cualquiera el problema es NP-difícil; en un árbol se resuelve en tiempo lineal.

### 1.2 Programación dinámica con dos valores por vértice

En un árbol enraizado, la decisión sobre un vértice $v$ solo afecta a sus hijos: si $v$ entra, sus hijos no pueden entrar; si $v$ no entra, cada hijo decide libremente. Por eso basta guardar **dos** números por vértice, el mejor peso del subárbol de $v$ **con** $v$ y el mejor **sin** $v$, y combinarlos de las hojas hacia la raíz. Un solo número no alcanzaría: el padre necesita saber si el hijo está ocupado o no, igual que en el ejercicio 4 el estado tenía que decir "qué queda libre".

### 1.3 Por qué un goloso puede perder: (I3) otra vez

Los conjuntos independientes de un grafo forman un sistema de independencia (quitar vértices no crea vecinos). Si además fueran un matroide, el goloso "de mayor a menor peso" sería óptimo por Rado-Edmonds. Pero un vértice puede bloquear a varios vecinos a la vez, como el intervalo largo del ejercicio 4, y entonces falla (I3). Con el par que falla, los pesos $a + 2$ y $a + 1$ de Rado-Edmonds rompen al goloso.

### 1.4 Errores plantados y baterías de prueba

En el curso se estudió una versión **errónea a propósito** de la recurrencia ("si no tomo $v$, tomo a todos sus hijos") para ver qué pruebas la atrapan. Una batería de pruebas atrapa un error solo si contiene entradas que violan la hipótesis concreta que ese error rompe. El apartado (c) compara dos errores distintos frente a la misma batería, las estrellas.

### 1.5 El goloso y la recurrencia

El árbol tiene $n$ vértices con pesos $w(v) > 0$, enraizado en 0, con $\text{padre}(i) < i$. Un conjunto es independiente si no tiene dos vecinos.

**El goloso.** Tomar el vértice de mayor peso, borrar a sus vecinos y repetir es lo mismo que el goloso de los sistemas de independencia: recorrer los vértices de mayor a menor peso y agregar cada uno si el conjunto sigue siendo independiente. (Un vértice "borrado" es justo uno que tiene un vecino ya elegido.)

```python
def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos

def vecinos_de(padre):
    vec = [[] for _ in padre]
    for v in range(1, len(padre)):
        vec[v].append(padre[v]); vec[padre[v]].append(v)
    return vec

def goloso(padre, w):
    vec, dentro = vecinos_de(padre), set()
    for v in sorted(range(len(padre)), key=lambda v: -w[v]):   # empates: menor índice
        if not any(u in dentro for u in vec[v]):
            dentro.add(v)
    return dentro
```

**La recurrencia.** Con $\text{tom}(v)$ y $\text{no}(v)$ los mejores pesos de un independiente de $T_v$ con $v$ y sin $v$:

$$
\text{tom}(v) = w(v) + \sum_{c} \text{no}(c),
\qquad
\text{no}(v) = \sum_{c} \max\big(\text{tom}(c), \text{no}(c)\big),
$$

y el óptimo es $\max(\text{tom}(0), \text{no}(0))$, en $O(n)$.

Se lee así: si tomo $v$, sumo su peso y **obligo** a que cada hijo quede fuera, $\text{no}(c)$; si no tomo $v$, cada hijo queda **libre** y elige lo mejor de sus dos valores, $\max(\text{tom}(c), \text{no}(c))$. Cada vértice se visita una vez, de las hojas a la raíz.

```python
def dp(padre, w):
    hijos = hijos_de(padre)
    tom, no = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):          # los hijos antes que el padre
        tom[v] = w[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    return max(tom[0], no[0])
```

## 2. (a) El camino de tres vértices

Sea el camino $a - b - c$, enraizado en $b$ (así $b$ es la raíz y $a$, $c$ sus hijos).

**Dónde falla (I3).** Los independientes son $\emptyset$, $\{a\}$, $\{b\}$, $\{c\}$ y $\{a, c\}$. Tomo

$$
A = \{b\}, \qquad B = \{a, c\}.
$$

Los dos son independientes y $|A| = 1 < 2 = |B|$, pero $a$ y $c$ son vecinos de $b$: ni $\{a, b\}$ ni $\{b, c\}$ son independientes. El vértice del medio bloquea a los dos extremos, como la diagonal del diamante bloquea las dos aristas opuestas.

**Los pesos que lo rompen.** Con $a_0 = |A| = 1$, peso $a_0 + 2 = 3$ en $A$ y $a_0 + 1 = 2$ en $B \setminus A$:

$$
w(b) = 3, \qquad w(a) = w(c) = 2 .
$$

**El goloso** toma $b$, que pesa más, y borra a $a$ y a $c$: peso **3**.

**La recurrencia**, en las hojas: $\text{tom}(a) = 2$, $\text{no}(a) = 0$, igual para $c$. En la raíz:

$$
\text{tom}(b) = 3 + \text{no}(a) + \text{no}(c) = 3,
\qquad
\text{no}(b) = \max(2, 0) + \max(2, 0) = 4 .
$$

El óptimo es $\max(3, 4) = $ **4**, con $\{a, c\}$. La diferencia $4 - 3 = 1$ es la $c + 1$ de la construcción, con $c = |A \cap B| = 0$. La recurrencia acierta porque $\text{no}(b)$ compara **lo que pasa sin $b$**, y el goloso no lo mira nunca: decide por el peso de $b$ solo.

## 3. (b) Una familia donde la fracción tiende a cero

La idea es exagerar el fenómeno de (a): un vértice central que bloquea no a dos vecinos, sino a tantos como se quiera.

**Las estrellas.** $S_k$ tiene un centro de peso 2 y $k \ge 2$ hojas de peso 1.

- El goloso toma el centro (pesa 2, más que cualquier hoja) y borra las $k$ hojas: peso **2**.
- El óptimo toma las $k$ hojas: peso **$k$** (el centro solo pesa $2 \le k$).

$$
\frac{\text{goloso}}{\text{óptimo}} = \frac{2}{k} \xrightarrow[k \to \infty]{} 0 .
$$

Para cualquier $\varepsilon > 0$, con $k > 2/\varepsilon$ el goloso obtiene menos de $\varepsilon$ del óptimo. Es el par $A = \{\text{centro}\}$, $B = \{\text{las hojas}\}$ del caso anterior, con $B$ tan grande como se quiera.

**Esa es la única manera de perder tanto.** El goloso garantiza $1/\Delta$ del óptimo, con $\Delta$ el grado máximo: cada vértice $o$ del óptimo, o lo tomó el goloso, o lo borró un vecino $g$ que el goloso tomó antes, con $w(g) \ge w(o)$. A cada $g$ del goloso se le cargan a lo sumo $\max(1, \deg g) \le \Delta$ vértices del óptimo, cada uno con peso a lo sumo $w(g)$ (si $g$ está en el óptimo, ninguno de sus vecinos lo está y se carga solo a sí mismo). Así que $w(\text{óptimo}) \le \Delta \cdot w(\text{goloso})$. Para perder mucho hace falta grado grande, y la estrella es el árbol con mayor grado para su tamaño. En la estrella, $\Delta = k$ y el cociente $2/k$ está a un factor 2 de la cota.

![Ilustración](svgviewer-goloso-arbol.png)

## 4. (c) Las estrellas sí atrapan a este goloso

**Sí**: la familia de (b) son estrellas, y en $S_k$ el goloso pierde un factor $k/2$.

**Por qué la respuesta es distinta.** Una batería de pruebas es como un detector: cada una solo suena con el tipo de error para el que fue diseñada. Los dos algoritmos se equivocan por razones distintas, y cada una necesita una estructura distinta para aparecer.

- **El error plantado** cambia $\text{no}(v)$ por $\sum_c \text{tom}(c)$: cuando no toma $v$, **obliga** a tomar a los hijos. Solo puede perder cuando el óptimo deja fuera a un vértice **y** a su hijo, para tomar algo más abajo. Eso pide un camino de largo al menos 3 debajo de algún vértice. En una estrella no hay "más abajo": las dos opciones razonables son el centro o todas las hojas, y la variante las compara (con el centro fuera, tomar todas las hojas es lo mejor, que es justo lo que la variante obliga). La recurrencia rota coincide con la buena en las estrellas.
- **Este goloso** no deshace nunca una decisión: toma el vértice más pesado aunque bloquee a varios vecinos que juntos pesan más. Pierde exactamente cuando falla el intercambio: un vértice pesado contra un conjunto más grande de vecinos más livianos. La estrella es el ejemplo más puro de eso, porque el centro bloquea a todas las hojas.

Dicho con la demostración: el error plantado rompe el caso "$S \cap T_{c}$ no contiene a $c$" de la cota superior de $\text{no}(v)$, que en una estrella no hace falta; el goloso rompe (I3), y la estrella es donde (I3) falla con la mayor diferencia de tamaños. Una batería que atrapa un error no atrapa necesariamente al otro, y por eso las baterías se escriben pensando en qué hipótesis viola cada variante.

---

## 5. Casos de prueba

Uso las ocho baterías de cuatro formas de árbol (al azar, camino, estrella, altura 2) con pesos todos 1 o al azar, y paso por ellas a la recurrencia, al goloso y al error plantado, contra la fuerza bruta. Después el camino de tres de (a), la familia de (b) y la cota $1/\Delta$.

```python
import random

def fuerza_bruta(padre, w):
    n, mejor = len(padre), 0
    for m in range(1 << n):
        if any(m >> v & 1 and m >> padre[v] & 1 for v in range(1, n)):
            continue
        mejor = max(mejor, sum(w[v] for v in range(n) if m >> v & 1))
    return mejor

def forma(nombre, n, rng):
    if nombre == "azar":
        return [-1] + [rng.randrange(i) for i in range(1, n)]
    if nombre == "camino":
        return [-1] + list(range(n - 1))
    if nombre == "estrella":
        return [-1] + [0] * (n - 1)
    padre = [-1]                                     # altura 2
    for i in range(1, n):
        padre.append(rng.choice([0] + [j for j in range(1, i) if padre[j] == 0]))
    return padre

def dp_con_error(p, ws):
    hijos = hijos_de(p)
    t, n_ = [0] * len(p), [0] * len(p)
    for v in reversed(range(len(p))):
        t[v] = ws[v] + sum(n_[c] for c in hijos[v])
        n_[v] = sum(t[c] for c in hijos[v])         # el hijo no queda libre
    return max(t[0], n_[0])

def peso_goloso(p, ws):
    return sum(ws[v] for v in goloso(p, ws))

rng = random.Random(11)
print(f"{'forma':9} {'pesos':8} {'DP':>4} {'goloso':>7} {'error plantado':>15}")
for nombre in ["azar", "camino", "estrella", "altura 2"]:
    for pesos in ["unos", "al azar"]:
        mal = {"dp": 0, "goloso": 0, "error": 0}
        for _ in range(100):
            n = rng.randint(1, 10)
            p = forma(nombre, n, rng)
            ws = [1] * n if pesos == "unos" else [rng.randint(1, 9) for _ in range(n)]
            opt = fuerza_bruta(p, ws)
            mal["dp"] += dp(p, ws) != opt
            mal["goloso"] += peso_goloso(p, ws) != opt
            mal["error"] += dp_con_error(p, ws) != opt
        print(f"{nombre:9} {pesos:8} {mal['dp']:4} {mal['goloso']:7} {mal['error']:15}")

# (a) el camino a - b - c enraizado en b: vértices b = 0, a = 1, c = 2
p3, w3 = [-1, 0, 0], [3, 2, 2]
print(f"\n(a) camino con w(b)=3, w(a)=w(c)=2: goloso {peso_goloso(p3, w3)}"
      f" (toma {sorted('bac'[v] for v in goloso(p3, w3))}), recurrencia {dp(p3, w3)}")
assert peso_goloso(p3, w3) == 3 and dp(p3, w3) == 4

# (b) las estrellas S_k: centro 2, hojas 1
print(f"\n{'k':>6} {'goloso':>7} {'óptimo':>7} {'fracción':>9} {'1/Δ':>7}")
for k in (2, 5, 10, 100, 1000):
    p, ws = [-1] + [0] * k, [2] + [1] * k
    g, o = peso_goloso(p, ws), dp(p, ws)
    print(f"{k:6} {g:7} {o:7} {g / o:9.4f} {1 / k:7.4f}")
    assert g == 2 and o == k

# la cota 1/Δ en árboles al azar
peor = 1.0
for _ in range(3000):
    n = rng.randint(2, 12)
    p = forma(rng.choice(["azar", "camino", "estrella", "altura 2"]), n, rng)
    ws = [rng.randint(1, 20) for _ in range(n)]
    Delta = max(len(v) for v in vecinos_de(p))
    g, o = peso_goloso(p, ws), dp(p, ws)
    assert Delta * g >= o
    peor = min(peor, Delta * g / o)
print(f"\ncota goloso >= óptimo/Δ en 3000 árboles; menor Δ·goloso/óptimo = {peor:.3f}")
```

### Salida

```text
forma     pesos      DP  goloso  error plantado
azar      unos        0      26               9
azar      al azar     0      25              28
camino    unos        0       0               0
camino    al azar     0      16              19
estrella  unos        0      86               0
estrella  al azar     0      27               0
altura 2  unos        0      23              15
altura 2  al azar     0      27              30

(a) camino con w(b)=3, w(a)=w(c)=2: goloso 3 (toma ['b']), recurrencia 4

     k  goloso  óptimo  fracción     1/Δ
     2       2       2    1.0000  0.5000
     5       2       5    0.4000  0.2000
    10       2      10    0.2000  0.1000
   100       2     100    0.0200  0.0100
  1000       2    1000    0.0020  0.0010

cota goloso >= óptimo/Δ en 3000 árboles; menor Δ·goloso/óptimo = 1.000
```

La tabla dice lo de la sección 4 con números. La recurrencia no falla nunca. El error plantado no falla en las estrellas, ni en los caminos sin pesos, y sí en los árboles al azar con pesos. El goloso es al revés en las estrellas: con pesos al azar las estrellas lo atrapan a menudo, porque basta que el centro pese más que cada hoja y menos que todas juntas. Con todos los pesos 1, el goloso desempata por el menor índice, que en las estrellas es el centro, y pierde también. Las dos variantes fallan en baterías distintas porque violan hipótesis distintas.

## 6. Conclusión

| pregunta | respuesta |
|---|---|
| (a) (I3) | $A = \{b\}$, $B = \{a, c\}$ en el camino $a - b - c$ |
| (a) pesos | $w(b) = 3$, $w(a) = w(c) = 2$: goloso 3, recurrencia $\max(\text{tom}(b), \text{no}(b)) = \max(3, 4) = 4$ |
| (b) familia | estrellas $S_k$, centro 2 y hojas 1: fracción $2/k \to 0$; nunca peor que $1/\Delta$ |
| (c) estrellas | sí atrapan al goloso (falla (I3) con el centro contra las hojas); no atrapan al error plantado, que solo pierde cuando hay que saltarse un vértice y su hijo |

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
