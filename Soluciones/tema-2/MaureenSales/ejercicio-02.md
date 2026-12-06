# Ejercicio 2 — Dos golosos para el árbol binario de búsqueda óptimo

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: árbol binario de búsqueda óptimo, recurrencia de intervalos, argumento de intercambio, entrada que rompe · Dificultad: ★★

---

## Enunciado

> Para el árbol binario de búsqueda óptimo se proponen dos golosos que eligen la raíz y siguen por recursión en cada lado: (i) la clave más buscada; (ii) la clave que deja más liviano el más pesado de sus dos subárboles.
> (a) Para cada regla, encuentra frecuencias distintas entre sí, y sin empates en la regla (ii), donde no da el óptimo, y calcula los dos costos con la recurrencia.
> (b) Intenta para la regla (i) un argumento de intercambio como el del retraso máximo: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso no se puede escribir?

---

## 1. Marco teórico y planteamiento

El ejercicio junta tres herramientas del tema: la programación dinámica sobre intervalos, los algoritmos golosos y el argumento de intercambio. Las presento en el orden en que se usan.

### 1.1 Árboles binarios de búsqueda

En un árbol binario de búsqueda (ABB), para cada nodo con clave $k$, todo lo que cuelga a su izquierda es menor que $k$ y todo lo que cuelga a su derecha es mayor. Buscar es bajar desde la raíz eligiendo lado en cada comparación, y el recorrido en orden (izquierda, raíz, derecha) da las claves ordenadas.

Con las mismas claves hay muchos ABB. Con $1, 2, 3$ hay cinco, y con $n$ claves hay un número de Catalan de ellos, que crece exponencialmente. Si todas las claves se buscaran igual, convendría el más equilibrado. El ejercicio trata del caso en que no es así.

### 1.2 El costo cuando unas claves se buscan más que otras

Hay $n$ claves ordenadas $1 < 2 < \dots < n$, y la clave $k$ se busca $f_k$ veces. Buscar una clave a profundidad $p$ (la raíz tiene profundidad 0) cuesta $p + 1$ comparaciones, y se quiere el árbol binario de búsqueda que minimiza

$$
\sum_{k=1}^{n} f_k\,(p_k + 1).
$$

Con dos claves y $f = (1, 5)$, poner la 2 arriba cuesta $5 \cdot 1 + 1 \cdot 2 = 7$, y poner la 1 arriba cuesta $1 + 5 \cdot 2 = 11$. La tentación es generalizar: "lo más buscado, arriba". Con dos claves funciona siempre. Con tres ya no, como veremos en (a).

### 1.3 La recurrencia de intervalos

La propiedad de búsqueda obliga a algo muy útil: si la clave $k$ es la raíz de las claves $i+1, \dots, j$, a su izquierda van **exactamente** las claves $i+1, \dots, k-1$ y a su derecha las claves $k+1, \dots, j$. Cada lado es otra vez un **intervalo**, y el problema se parte en dos problemas del mismo tipo.

Con $c(i, j)$ el costo mínimo de un árbol con las claves $i+1, \dots, j$, $c(i, i) = 0$ y $w(i, j) = f_{i+1} + \dots + f_j$, la recurrencia es

$$
c(i, j) = w(i, j) + \min_{i < k \le j} \bigl( c(i, k-1) + c(k, j) \bigr).
$$

Al colgar los dos subárboles de la raíz $k$, cada clave del intervalo baja un nivel y paga una comparación más, y la raíz paga una: por eso se suma $w(i, j)$ entero, **sea cual sea el corte**. Los subárboles de un árbol óptimo son óptimos, porque cambiar uno por otro más barato no toca el resto de la cuenta. El óptimo es $c(0, n)$ y la tabla cuesta $\Theta(n^3)$.

```python
from functools import lru_cache

def prefijos(f):
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)               # w(i, j) = pre[j] - pre[i]
    return pre

def abb_optimo(f):
    """c(0, n) con la recurrencia de intervalos, y una raíz óptima de cada intervalo."""
    n, pre = len(f), prefijos(f)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    raiz = [[0] * (n + 1) for _ in range(n + 1)]
    for d in range(1, n + 1):                 # d = j - i claves
        for i in range(n - d + 1):
            j = i + d
            mejor = min(range(i + 1, j + 1), key=lambda k: c[i][k - 1] + c[k][j])
            raiz[i][j] = mejor
            c[i][j] = pre[j] - pre[i] + c[i][mejor - 1] + c[mejor][j]
    return c[0][n], raiz
```

El `min` es la parte cara y la importante: la recurrencia **prueba todas las raíces** de cada intervalo, con el costo exacto de cada lado, y se queda con la mejor.

### 1.4 Golosos: cambiar el `min` por una regla

Un algoritmo goloso toma en cada paso la decisión que parece mejor localmente, sin mirar las consecuencias y sin volver atrás. Es rápido, pero no siempre acierta. Para afirmar que un goloso es correcto hay que demostrarlo. Para afirmar que no lo es basta **un contraejemplo**, una entrada concreta donde pierde. Eso es lo que pide (a).

Los dos golosos usan la **misma** forma: eligen la raíz de $[i, j]$ con una regla local, sin mirar la tabla, y siguen por recursión. La única diferencia con la recurrencia es que el `min` sobre todas las raíces se reemplaza por una elección:

- **regla (i)**: la $k$ con mayor $f_k$;
- **regla (ii)**: la $k$ que minimiza $\max\big(w(i, k-1),\, w(k, j)\big)$, el peso del subárbol más pesado.

```python
def mas_buscada(f, pre, i, j):
    return max(range(i + 1, j + 1), key=lambda k: f[k - 1])

def mas_equilibrada(f, pre, i, j):
    return min(range(i + 1, j + 1), key=lambda k: max(pre[k - 1] - pre[i], pre[j] - pre[k]))

def goloso(f, regla):
    """Árbol (raíz, izquierdo, derecho) que construye la regla, y su costo."""
    pre = prefijos(f)
    def construir(i, j):
        if i == j:
            return None
        k = regla(f, pre, i, j)
        return (k, construir(i, k - 1), construir(k, j))
    arbol = construir(0, len(f))
    return arbol, costo(arbol, f)

def costo(arbol, f, nivel=1):
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] * nivel + costo(izq, f, nivel + 1) + costo(der, f, nivel + 1)
```

La regla (ii) parece más lista que la (i): la (i) mira solo la clave candidata, y la (ii) mira el peso de lo que queda a cada lado, como quien busca el punto de apoyo que equilibra una balanza. Veremos que las dos pierden, por razones distintas.

### 1.5 El argumento de intercambio: el molde del retraso máximo

Es la técnica habitual para **demostrar** que un goloso acierta: tomar un óptimo, cambiarlo poco a poco hacia la solución golosa y comprobar que ningún cambio empeora el costo. En el retraso máximo (tareas con duración y fecha límite en una sola máquina, minimizar el mayor retraso), el goloso ordena por fecha límite, y la demostración tiene cuatro piezas:

| | pieza | en el retraso máximo |
|---|---|---|
| ① | un óptimo que difiere del goloso | hay dos tareas vecinas $i, j$ con $d_i > d_j$ en orden "equivocado" |
| ② | un cambio **legal** | intercambiarlas: cualquier orden es una solución válida |
| ③ | **lo demás no se mueve** | la pareja ocupa el mismo intervalo de tiempo, así que las otras tareas terminan igual |
| ④ | la hipótesis del goloso alcanza | $j$ termina antes; $i$ termina cuando antes terminaba $j$, pero $d_i > d_j$ |

Cada intercambio quita una inversión sin subir el máximo, y repitiendo se llega al orden goloso. En (b) intentaremos copiar estas cuatro piezas para la regla (i).

### 1.6 Rotaciones: la única forma legal de subir una clave

En un ABB no se pueden cambiar de sitio dos claves sin más, porque la posición de cada clave está atada a su valor. La operación que sube un hijo $x$ por encima de su padre $y$ sin romper el orden es la **rotación**:

```text
        y                x
       / \              / \
      x   C    ──►     A   y
     / \                  / \
    A   B                B   C
```

Se conserva $A < x < B < y < C$, pero se mueven **subárboles enteros**: $A$ sube con $x$, $C$ baja con $y$, y $B$ cambia de padre sin cambiar de profundidad. Esa observación es la respuesta de (b).

## 2. (a) La regla (i): la clave más buscada

**Dónde buscar.** Con dos claves la regla (i) acierta siempre: si $f_a > f_b$, poner $a$ arriba cuesta $f_a + 2f_b < f_b + 2f_a$. Hacen falta tres. Subir una clave tiene un precio, que es que las demás bajan. Si la más buscada está en un extremo, las otras dos quedan del mismo lado, una debajo de la otra, y si juntas pesan más que ella, el precio es alto.

**Instancia.** Tres claves con $f = (2, 3, 4)$, distintas entre sí, con la más buscada en el extremo y $2 + 3 > 4$.

**Lo que hace el goloso.** En $[0, 3]$ la más buscada es la 3 ($f_3 = 4$), que queda de raíz con las claves 1 y 2 a su izquierda. En $[0, 2]$ la más buscada es la 2. Queda un camino $3 \to 2 \to 1$:

$$
\text{costo} = 4 \cdot 1 + 3 \cdot 2 + 2 \cdot 3 = 16 .
$$

**La recurrencia.** Los intervalos de una clave valen su frecuencia: $c(0,1) = 2$, $c(1,2) = 3$, $c(2,3) = 4$. Con dos claves:

$$
c(0, 2) = w(0,2) + \min\big(c(0,0) + c(1,2),\; c(0,1) + c(2,2)\big) = 5 + \min(3, 2) = 7,
$$
$$
c(1, 3) = w(1,3) + \min\big(c(1,1) + c(2,3),\; c(1,2) + c(3,3)\big) = 7 + \min(4, 3) = 10 .
$$

Y con las tres:

$$
c(0, 3) = 9 + \min\big(\underbrace{c(0,0) + c(1,3)}_{k=1:\;10},\;
\underbrace{c(0,1) + c(2,3)}_{k=2:\;6},\;
\underbrace{c(0,2) + c(3,3)}_{k=3:\;7}\big) = 9 + 6 = 15 .
$$

El óptimo pone de raíz la 2, la **menos** buscada de las dos de arriba, y cuesta $15 < 16$. La regla (i) pierde porque la recurrencia no compara frecuencias sueltas: compara $c(0,1) + c(2,3) = 6$ contra $c(0,2) + c(3,3) = 7$, es decir, lo que cuesta cada lado entero. Clave por clave, del óptimo al goloso:

| clave | profundidad: óptimo → goloso | cambio de costo |
|---|---|---|
| 3 ($f = 4$) | 1 → 0 | $-4$ |
| 2 ($f = 3$) | 0 → 1 | $+3$ |
| 1 ($f = 2$) | 1 → 2 | $+2$ |
| | | **$+1$** |

Subir la 3 le ahorra 4 a ella y le cuesta 5 a las claves 1 y 2, que bajan un nivel cada una. La regla (i) ve el ahorro y no ve el precio.

## 3. (a) La regla (ii): el subárbol más pesado lo más liviano posible

**Dónde buscar.** Para equilibrar, la regla (ii) tiende a poner de raíz la clave del medio. Hará daño si esa clave es liviana: estará gastando el mejor sitio del árbol en una clave que casi nadie busca.

**Instancia.** Tres claves con $f = (4, 2, 5)$, distintas entre sí, con la liviana en el medio. La regla mira el peso del subárbol más pesado de cada raíz posible en $[0, 3]$, con $w(0, 3) = 11$:

| raíz $k$ | izquierdo $w(0, k-1)$ | derecho $w(k, 3)$ | el más pesado |
|---|---|---|---|
| 1 | 0 | 7 | 7 |
| **2** | 4 | 5 | **5** |
| 3 | 6 | 0 | 6 |

No hay empates: el mínimo, 5, es único, y elige la 2. Los subárboles son hojas:

$$
\text{costo} = 2 \cdot 1 + 4 \cdot 2 + 5 \cdot 2 = 20 .
$$

**La recurrencia.** $c(0,1) = 4$, $c(1,2) = 2$, $c(2,3) = 5$; $c(0, 2) = 6 + \min(2, 4) = 8$ y $c(1, 3) = 7 + \min(5, 2) = 9$. Entonces

$$
c(0, 3) = 11 + \min\big(\underbrace{0 + 9}_{k=1},\;
\underbrace{4 + 5}_{k=2},\;
\underbrace{8 + 0}_{k=3}\big) = 11 + 8 = 19 .
$$

El óptimo pone de raíz la 3 y debajo el árbol óptimo de $\{1, 2\}$, con raíz 1: $5 \cdot 1 + 4 \cdot 2 + 2 \cdot 3 = 19 < 20$.

La regla (ii) equilibra **pesos**, y el costo no depende solo del peso de cada lado sino de cómo se reparte dentro. La regla confunde el peso de un lado con su costo:

| lado izquierdo | con raíz 2 (goloso) | con raíz 3 (óptimo) |
|---|---|---|
| claves | $\{1\}$ | $\{1, 2\}$ |
| peso | 4 | 6, más pesado |
| costo de su mejor árbol | 4 | 8 |

 Con raíz 2 los dos lados son hojas y cuestan $4 + 5 = 9$; con raíz 3 el lado izquierdo pesa 6, más que 5, pero su árbol óptimo cuesta 8 porque la clave pesada, la 1, queda arriba. Subir la 3 ahorra lo que pesa ella, 5, y la 2 solo paga 2 al bajar.

![Ilustración](svgviewer-abb-golosos.png)

Las dos instancias son las más chicas posibles: la sección 5 recorre todas las frecuencias distintas en $\{1, \dots, 9\}$ con dos claves (donde las dos reglas aciertan siempre) y con tres, y estas son las de menor suma total entre las que fallan.

## 4. (b) El intercambio que no se puede escribir

Por (a) ya sabemos que la regla (i) es incorrecta, así que la demostración **tiene que** romperse. La pregunta no es si se rompe, sino en qué pieza del molde de 1.5.

El argumento del retraso máximo es: tomar un óptimo, encontrar dónde difiere del goloso, cambiar **dos tareas vecinas** y comprobar dos cosas, que la medida (las inversiones) baja en uno y que el costo no sube. La copia para la regla (i) sería:

> Sea $T$ un árbol óptimo con raíz $r$ y sea $m$ la clave más buscada, $f_m \ge f_r$. Intercambiar $r$ con $m$ no aumenta el costo, porque $m$ sube a profundidad 0 y $r$ baja a la profundidad que tenía $m$, y $f_m \cdot 1 + f_r (p_m + 1) \le f_r \cdot 1 + f_m (p_m + 1)$.

La desigualdad es cierta, pero **el árbol que resulta no es un árbol de búsqueda**. Si $r < m$, $m$ estaba en el subárbol derecho de $r$; al cambiarlas de lugar, $r$ queda en el subárbol derecho de $m$ siendo menor que $m$, y las claves entre $r$ y $m$ quedan del lado equivocado. Intercambiar etiquetas solo es válido cuando el orden de las claves no importa, y en un árbol de búsqueda es la estructura entera. En el óptimo de $(2, 3, 4)$, cambiar la 2 con la 3 deja la 2 a la derecha de la 3:

```text
   antes (ABB)            después (no es ABB)
       2                      3
      / \                    / \
     1   3                  1   2
```

Buscar la 2 en el segundo árbol falla: $2 < 3$ manda a la izquierda, $2 > 1$ manda a la derecha de la 1, y ahí no hay nada. Se rompe la pieza ② del molde: el cambio no es legal.

La manera legal de subir $m$ es con **rotaciones**, y ahí es donde el argumento se rompe. Una rotación que sube un hijo $x$ por encima de su padre $y$:

- sube un nivel a $x$ y a su subárbol exterior $A$: ahorra $f_x + w(A)$;
- baja un nivel a $y$ y a su otro subárbol $C$: cuesta $f_y + w(C)$;
- el subárbol interior $B$ cambia de padre y queda a la misma profundidad.

$$
\Delta\,\text{costo} = \big(f_y + w(C)\big) - \big(f_x + w(A)\big).
$$

Para que la rotación no suba el costo hace falta $f_x + w(A) \ge f_y + w(C)$, y la hipótesis del goloso, $f_x \ge f_y$, **no dice nada sobre $w(A)$ ni $w(C)$**. En la instancia $(2, 3, 4)$, subir la 3 sobre la raíz óptima 2 da $\Delta = (3 + 2) - (4 + 0) = +1$: el árbol pasa de 15 a 16, que es justo el del goloso.

Pieza por pieza:

| pieza del molde | retraso máximo | ABB con la regla (i) |
|---|---|---|
| ② cambio legal | intercambiar vecinas | intercambiar etiquetas no lo es; hay que rotar |
| ③ lo demás no se mueve | la pareja ocupa el mismo intervalo | la rotación baja el subárbol $C$ entero |
| ④ la hipótesis alcanza | $d_i > d_j$ basta | $f_x \ge f_y$ no controla $w(A)$ ni $w(C)$ |

**El paso que no se puede escribir** es el análogo de "las demás tareas terminan donde terminaban". En el retraso máximo, intercambiar dos vecinas no mueve a nadie más, porque la pareja ocupa el mismo intervalo antes y después; por eso basta comparar los dos retrasos de la pareja, y la hipótesis $d_i > d_j$ alcanza. En el árbol, cualquier cambio legal que sube $m$ **mueve a otras claves**: baja un subárbol entero, el del otro lado. El costo cambia en pesos de subárboles, no en frecuencias sueltas, y la regla (i) solo mira frecuencias sueltas. No hay una medida que decrezca sin que el costo pueda subir, porque la instancia de la sección 2 muestra que ningún árbol con la 3 en la raíz alcanza el óptimo.

Lo que la recurrencia hace, y el intercambio no puede, es comparar **todas** las raíces con el costo exacto de cada lado. Eso es lo que dice "la recurrencia es correcta pero cara": el `min` sobre las $j - i$ raíces es justo la información que la regla local tira.

---

## 5. Casos de prueba

El oráculo enumera todos los árboles de búsqueda con las claves dadas y les calcula el costo con la definición. Compruebo:

1. que la recurrencia coincide con la enumeración;
2. los costos de las secciones 2 y 3, y que las dos instancias son las mínimas;
3. la rotación de la sección 4 y la fórmula de su $\Delta$, en árboles al azar;
4. que intercambiar etiquetas rompe la propiedad de árbol de búsqueda;
5. con qué frecuencia falla cada regla en instancias al azar.

```python
import itertools, random

def arboles(i, j):
    """Todos los árboles con las claves i+1..j, como (raíz, izquierdo, derecho)."""
    if i == j:
        yield None
        return
    for k in range(i + 1, j + 1):
        for izq in arboles(i, k - 1):
            for der in arboles(k, j):
                yield (k, izq, der)

def empate_en_ii(f):
    """¿Hay empate en la regla (ii) en algún intervalo que visita el goloso?"""
    pre = prefijos(f)
    def visita(i, j):
        if i == j:
            return False
        vals = sorted(max(pre[k - 1] - pre[i], pre[j] - pre[k]) for k in range(i + 1, j + 1))
        if len(vals) > 1 and vals[0] == vals[1]:
            return True
        k = mas_equilibrada(f, pre, i, j)
        return visita(i, k - 1) or visita(k, j)
    return visita(0, len(f))

# 1) recurrencia contra enumeración
random.seed(2)
for n in range(1, 8):
    for _ in range(30):
        f = [random.randint(0, 9) for _ in range(n)]
        assert abb_optimo(f)[0] == min(costo(a, f) for a in arboles(0, n))
print("recurrencia == enumeración en 210 instancias de 1 a 7 claves")

# 2) las instancias de las secciones 2 y 3
for nombre, regla, f in [("(i) ", mas_buscada, [2, 3, 4]), ("(ii)", mas_equilibrada, [4, 2, 5])]:
    arbol, cg = goloso(f, regla)
    co, raiz = abb_optimo(f)
    print(f"regla {nombre} f = {f}: goloso {arbol} costo {cg}   óptimo {co} (raíz {raiz[0][3]})")
assert goloso([2, 3, 4], mas_buscada)[1] == 16 and abb_optimo([2, 3, 4])[0] == 15
assert goloso([4, 2, 5], mas_equilibrada)[1] == 20 and abb_optimo([4, 2, 5])[0] == 19
assert not empate_en_ii([4, 2, 5])

# ... y son las mínimas: frecuencias distintas en 1..9, sin empates en (ii)
for nombre, regla in [("(i) ", mas_buscada), ("(ii)", mas_equilibrada)]:
    fallos = {}
    for n in (2, 3):
        for f in itertools.permutations(range(1, 10), n):
            f = list(f)
            if regla is mas_equilibrada and empate_en_ii(f):
                continue
            if goloso(f, regla)[1] > abb_optimo(f)[0]:
                fallos.setdefault(n, []).append(f)
    menor = min(fallos[3], key=sum)
    print(f"regla {nombre}: fallos con 2 claves: {len(fallos.get(2, []))};"
          f" con 3 claves: {len(fallos[3])}; el de menor suma: {menor}")

# 3) la rotación: Δ = (f_y + w(C)) - (f_x + w(A))
def rotar_derecha(arbol):
    """Sube el hijo izquierdo x de la raíz y. ((x, A, B), y, C) -> (x, A, (y, B, C))."""
    y, (x, A, B), C = arbol
    return (x, A, (y, B, C))

def peso(arbol, f):
    return 0 if arbol is None else f[arbol[0] - 1] + peso(arbol[1], f) + peso(arbol[2], f)

def claves(arbol):
    return [] if arbol is None else claves(arbol[1]) + [arbol[0]] + claves(arbol[2])

co, raiz = abb_optimo([2, 3, 4])                 # óptimo: 2 en la raíz, 1 y 3 hojas
optimo = (2, (1, None, None), (3, None, None))
rotado = (3, (2, (1, None, None), None), None)    # subir la 3: rotación izquierda
print(f"\nsección 4: óptimo {costo(optimo, [2, 3, 4])}, con la 3 arriba {costo(rotado, [2, 3, 4])}")

comprobadas = 0
for _ in range(3000):
    n = random.randint(2, 9)
    f = [random.randint(0, 20) for _ in range(n)]
    arbol = random.choice(list(itertools.islice(arboles(0, n), 200)))
    if arbol[1] is None:
        continue
    y, (x, A, B), C = arbol
    nuevo = rotar_derecha(arbol)
    assert claves(nuevo) == claves(arbol)        # sigue siendo de búsqueda
    delta = (f[y - 1] + peso(C, f)) - (f[x - 1] + peso(A, f))
    assert costo(nuevo, f) - costo(arbol, f) == delta
    comprobadas += 1
print(f"fórmula de la rotación comprobada en {comprobadas} árboles al azar")

# 4) intercambiar etiquetas rompe el orden
def cambiar_etiquetas(arbol, a, b):
    if arbol is None:
        return None
    k, izq, der = arbol
    k = b if k == a else a if k == b else k
    return (k, cambiar_etiquetas(izq, a, b), cambiar_etiquetas(der, a, b))

malo = cambiar_etiquetas(optimo, 2, 3)
print(f"cambiar las etiquetas 2 y 3 en el óptimo: {malo}, en orden simétrico {claves(malo)}")
assert claves(malo) != sorted(claves(malo))

# 5) con qué frecuencia falla cada regla
print(f"\n{'n':>3} {'regla (i) falla':>16} {'peor cociente':>14} {'regla (ii) falla':>17} {'peor cociente':>14}")
random.seed(9)
for n in (4, 8, 16, 32):
    res = []
    for regla in (mas_buscada, mas_equilibrada):
        fallan, peor = 0, 1.0
        for _ in range(500):
            f = random.sample(range(1, 1000), n)          # distintas entre sí
            g, o = goloso(f, regla)[1], abb_optimo(f)[0]
            fallan += g > o
            peor = max(peor, g / o)
        res += [fallan / 500, peor]
    print(f"{n:3} {res[0]:16.1%} {res[1]:14.3f} {res[2]:17.1%} {res[3]:14.3f}")
```

### Salida

```text
recurrencia == enumeración en 210 instancias de 1 a 7 claves
regla (i)  f = [2, 3, 4]: goloso (3, (2, (1, None, None), None), None) costo 16   óptimo 15 (raíz 2)
regla (ii) f = [4, 2, 5]: goloso (2, (1, None, None), (3, None, None)) costo 20   óptimo 19 (raíz 3)
regla (i) : fallos con 2 claves: 0; con 3 claves: 96; el de menor suma: [2, 3, 4]
regla (ii): fallos con 2 claves: 0; con 3 claves: 28; el de menor suma: [4, 2, 5]

sección 4: óptimo 15, con la 3 arriba 16
fórmula de la rotación comprobada en 1273 árboles al azar
cambiar las etiquetas 2 y 3 en el óptimo: (3, (1, None, None), (2, None, None)), en orden simétrico [1, 3, 2]

  n  regla (i) falla  peor cociente  regla (ii) falla  peor cociente
  4            40.4%          1.226             15.2%          1.239
  8            81.4%          1.415             49.2%          1.231
 16            97.8%          1.705             85.2%          1.137
 32           100.0%          1.717             98.6%          1.129
```

La última tabla muestra la diferencia entre las dos reglas. La regla (i) falla en el 40 % de las instancias con 4 claves y en todas con 32, y llega a pagar un 70 % más que el óptimo: mirar solo la frecuencia de la raíz ignora el peso de todo lo que baja. La regla (ii) falla menos a menudo y por menos (nunca más de un 24 % en estas pruebas), porque al menos mira pesos de subárboles; pero sigue sin mirar cómo se reparte el peso **dentro** de cada lado, y por eso no es óptima. Ninguna de las dos reemplaza al `min` de la recurrencia.

## 6. Conclusión

| | regla (i): la más buscada | regla (ii): subárbol más pesado mínimo |
|---|---|---|
| instancia mínima | $f = (2, 3, 4)$ | $f = (4, 2, 5)$ |
| goloso | raíz 3, costo 16 | raíz 2, costo 20 |
| óptimo $c(0, 3)$ | raíz 2, costo 15 | raíz 3, costo 19 |
| qué ignora | el peso de lo que baja al subir la raíz | cómo se reparte el peso dentro de cada lado |

**(b)** El intercambio no se puede escribir porque cambiar de lugar dos claves no da un árbol de búsqueda, y el cambio legal, la rotación, mueve un subárbol entero. Falta el paso "las demás no se mueven" del retraso máximo, y sin él la hipótesis $f_m \ge f_r$ no controla el cambio de costo $\big(f_y + w(C)\big) - \big(f_x + w(A)\big)$.

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
