# Ejercicio 9 — Quickselect, Markov y un híbrido con la mediana de las medianas

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: quickselect y su costo esperado, desigualdad de Markov, mediana de las medianas en el peor caso, claves repetidas · Dificultad: ★★

---

## Enunciado

> (a) Corre quickselect 10 000 veces sobre una misma entrada de $n = 10^5$ elementos distintos buscando la mediana, y dibuja la distribución del número de comparaciones dividido entre $n$. Compara la fracción de corridas que pasan de $t$ veces la media con lo que permite Markov, para varios $t$.
> (b) Diseña un híbrido: quickselect que, si ya gastó $4n$ comparaciones, sigue con la mediana de las medianas sobre el pedazo que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también.
> (c) Mide el híbrido y los dos algoritmos originales con entradas al azar, ordenadas y con todas las claves iguales. ¿Qué hipótesis del análisis de quickselect hace falta revisar en el último caso?

---

## 1. Marco teórico y los dos algoritmos

El problema de **selección** es encontrar el $k$-ésimo menor de $n$ elementos sin ordenarlos todos; el caso más conocido es la mediana. Ordenar cuesta $\Theta(n \log n)$, y seleccionar se puede hacer en $O(n)$. El ejercicio compara dos formas de lograrlo: una aleatoria, rápida en promedio, y una determinista, segura pero más lenta. Después las combina.

### 1.1 La idea de quickselect

Es quicksort con una sola llamada recursiva. Se elige un pivote al azar, se reparten los elementos en menores, iguales y mayores, y se sigue **solo** por el lado donde está el buscado. Es como buscar a la persona número 50 por estatura en una fila: eliges a alguien al azar, separas a los más bajos y a los más altos, y como sabes cuántos hay en cada grupo, sabes en cuál seguir buscando. El otro grupo se descarta entero.

### 1.2 El argumento de los pivotes centrales

¿Por qué es lineal en promedio? Un pivote es **central** si deja los dos lados con a lo sumo $3/4$ de los elementos. La mitad de los pivotes posibles (los de rango entre el primer y el tercer cuarto) son centrales, así que en esperanza hacen falta 2 intentos para conseguir uno. Cada pivote central achica el problema a $3/4$, y la suma $2n\,(1 + \tfrac34 + (\tfrac34)^2 + \dots) = 8n$ es una serie geométrica. El peor caso, con pivotes malos una y otra vez, es $\Theta(n^2)$, pero es muy improbable.

### 1.3 La mediana de las medianas

Para garantizar $O(n)$ **siempre**, sin azar, hay que asegurar un buen pivote. La mediana de las medianas hace grupos de 5, toma la mediana de cada grupo y, por recursión, la mediana de esas medianas. Ese pivote deja al menos un $30\,\%$ de los elementos a cada lado, así que el lado que sigue tiene a lo sumo $7n/10$. El trabajo total cumple $T(n) \le T(n/5) + T(7n/10) + an$, y como $\tfrac15 + \tfrac{7}{10} < 1$, cada nivel de recursión hace menos trabajo que el anterior y la suma es lineal. El precio es una constante grande.

### 1.4 Markov, otra vez

La **desigualdad de Markov**, vista en el ejercicio 3, acota la cola de una variable no negativa usando solo su media: $\Pr[X \ge t\,\mathbb E[X]] \le 1/t$. Es universal pero débil, porque no sabe nada de la forma de la distribución. En (a) se mide cuánto más delgada es la cola real.

### 1.5 La hipótesis de claves distintas

Los análisis de quickselect suelen suponer que **todos los elementos son distintos**, porque así cada pivote tiene un rango bien definido. Con claves repetidas hay que revisar si el argumento sigue valiendo, y la respuesta depende de cómo se reparte: en dos partes o en tres. Es la pregunta de (c).

### 1.6 Los dos algoritmos

**Quickselect** elige un pivote $x$ al azar, cuenta $m - 1$ comparaciones por vuelta sobre un pedazo de $m$ elementos, y sigue solo por el lado donde está el $k$-ésimo. Los iguales al pivote salen todos de una vez.

```python
import random

def quickselect(A, k, cuenta, rng=random):
    while True:
        x = rng.choice(A)
        cuenta[0] += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]
```

Hace a lo sumo $8n$ comparaciones **esperadas** para todo $k$ y toda entrada de elementos distintos: un pivote es **central** (deja lados de a lo sumo $3m/4$) con probabilidad al menos $1/2$, así que cada fase $(3/4)^{j+1} n < m \le (3/4)^j n$ dura en esperanza a lo sumo 2 vueltas, y $\sum_j 2\,(3/4)^j n = 8n$. Su peor caso es $\Theta(n^2)$.

**La mediana de las medianas** parte en grupos de 5, ordena cada grupo, calcula por recursión la mediana de las $\lceil n/5 \rceil$ medianas, la usa de pivote con tres cubetas y sigue en una. La recurrencia $T(n) \le T(n/5) + T(7n/10) + an$ es lineal porque $\frac15 + \frac{7}{10} < 1$: el peor caso es $O(n)$, con una constante bastante mayor que la de quickselect.

```python
def ordenar_grupo(G, cuenta):
    G = list(G)
    for i in range(1, len(G)):
        j = i
        while j > 0:
            cuenta[0] += 1
            if G[j] >= G[j - 1]:
                break
            G[j], G[j - 1] = G[j - 1], G[j]
            j -= 1
    return G

def mediana_de_medianas(A, k, cuenta):
    if len(A) <= 5:
        return ordenar_grupo(A, cuenta)[k]
    medianas = [ordenar_grupo(A[i:i + 5], cuenta)[(len(A[i:i + 5]) - 1) // 2]
                for i in range(0, len(A), 5)]
    x = mediana_de_medianas(medianas, (len(medianas) - 1) // 2, cuenta)
    menores, iguales, mayores = [], [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            (iguales if a == x else mayores).append(a)
    if k < len(menores):
        return mediana_de_medianas(menores, k, cuenta)
    if k < len(menores) + len(iguales):
        return x
    return mediana_de_medianas(mayores, k - len(menores) - len(iguales), cuenta)
```

## 2. (a) La distribución y Markov

**Desigualdad de Markov.** Si $X \ge 0$ y $t > 0$, $\Pr[X \ge t\,\mathbb E[X]] \le 1/t$. Solo usa la media, y por eso es débil. Si la nota media de una clase es 5, Markov solo puede asegurar que como mucho la mitad saca 10 o más, aunque en la práctica casi nadie lo haga.

Para correr 10 000 veces sobre $n = 10^5$ uso la misma vuelta de `quickselect` con arreglos de numpy (las comparaciones se cuentan igual, $m - 1$ por vuelta; numpy solo hace más rápido el reparto). La entrada es una sola permutación fija; lo único aleatorio son los pivotes.

```python
import numpy as np

def quickselect_np(A, k, rng):
    comps = 0
    while True:
        x = A[rng.integers(len(A))]
        comps += len(A) - 1
        menores = A[A < x]
        if k < len(menores):
            A = menores
            continue
        iguales = int(np.count_nonzero(A == x))
        if k < len(menores) + iguales:
            return x, comps
        k -= len(menores) + iguales
        A = A[A > x]

n = 10 ** 5
rng = np.random.default_rng(9)
entrada = rng.permutation(n)                     # n elementos distintos
mediana = n // 2
corridas = []
for _ in range(10_000):
    x, c = quickselect_np(entrada, mediana, rng)
    assert x == mediana                          # en una permutación de 0..n-1, el k-ésimo es k
    corridas.append(c / n)
corridas = np.array(corridas)
media = corridas.mean()
print(f"(a) 10 000 corridas, n = {n}: media {media:.3f} n,  desviación {corridas.std():.3f} n,"
      f"  mínimo {corridas.min():.3f} n,  máximo {corridas.max():.3f} n")
print(f"    percentiles 50 / 90 / 99 / 99.9: " +
      " / ".join(f"{np.percentile(corridas, q):.2f}" for q in (50, 90, 99, 99.9)))
print(f"\n{'t':>5} {'fracción > t·media':>19} {'Markov 1/t':>11}")
for t in (1.1, 1.25, 1.5, 2, 3):
    print(f"{t:5} {np.mean(corridas > t * media):19.4f} {1 / t:11.3f}")
print(f"\ncorridas que pasan de 4n: {np.sum(corridas > 4)} de 10 000;  de 8n: {np.sum(corridas > 8)}")
```

![Ilustración](svgviewer-quickselect-distribucion.png)

La distribución está concentrada alrededor de unas $3{,}4\,n$ comparaciones, con desviación de casi $1\,n$ y una cola derecha que llega a $8n$ una sola vez en 10 000 corridas: es la cota del argumento de fases, y lo medido la toca solo en el extremo. Markov permite que el 50 % de las corridas pase del doble de la media; pasa el 0,2 %. Permite que el 33 % pase del triple; no pasa ninguna. Solo cerca de la media ($t = 1{,}1$) la fracción medida, 33 %, es comparable a algo, y aun así Markov permite el 91 %. La cola real es mucho más delgada que la que Markov garantiza, porque Markov no sabe nada de la forma de la distribución: la cota $1/t$ se alcanza solo para una variable que vale 0 casi siempre y $t\,\mathbb E[X]$ el resto de las veces.

## 3. (b) El híbrido

La idea es la de un **paracaídas**: se usa quickselect, que casi siempre es rápido, pero con un presupuesto. Si se pasa, se abre el paracaídas, la mediana de las medianas, que es más lenta pero garantiza terminar en tiempo lineal sobre lo que queda. Así se conserva lo bueno del caso típico sin arriesgar el peor caso cuadrático.

```python
def hibrido(A, k, cuenta, presupuesto):
    """Quickselect hasta gastar el presupuesto; después, mediana de las medianas."""
    gastado = 0
    while True:
        if gastado + len(A) - 1 > presupuesto:          # esta vuelta pasaría de 4n
            cuenta[1] = 1                               # marca: hubo cambio
            return mediana_de_medianas(A, k, cuenta)
        x = random.choice(A)
        cuenta[0] += len(A) - 1
        gastado += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]
```

**Correctitud.** Las dos partes conservan el invariante de la selección: el $k$-ésimo del arreglo original es el $k$-ésimo del pedazo actual (con el $k$ corregido). La mediana de las medianas es correcta sobre cualquier pedazo, así que el resultado es correcto.

**Peor caso $O(n)$.** Sea $C_{mm}(m) \le c\,m$ el peor caso de la mediana de las medianas sobre $m$ elementos (la recurrencia lineal da una constante $c$; el árbol de recursión da $10a$ y la sustitución $20a$, con $a$ las comparaciones por elemento de un nivel). El híbrido:

- gasta en la parte de quickselect **a lo sumo $4n$** comparaciones, porque antes de cada vuelta comprueba que no se pasa;
- si cambia, corre la mediana de las medianas sobre un pedazo de $m \le n$ elementos: a lo sumo $c\,m \le c\,n$.

$$
C_{\text{híbrido}} \le 4n + c\,n = O(n) \quad \text{para toda entrada y toda sucesión de monedas.}
$$

**Costo esperado $O(n)$.** Como el peor caso es $O(n)$ para toda sucesión de monedas, la esperanza también: $\mathbb E[C] \le 4n + cn$. Pero se puede decir más, comparando con quickselect corrido con **las mismas monedas**: hasta el cambio, el híbrido hace exactamente las vueltas que haría quickselect, y si no cambia, termina igual que él. Con $C_{qs}$ el costo de quickselect con esas monedas,

$$
C_{\text{híbrido}} \le C_{qs} + c\,n\cdot[\text{cambia}],
\qquad
\mathbb E[C_{\text{híbrido}}] \le 8n + c\,n \cdot \Pr[\text{cambia}] .
$$

Cuánto vale $\Pr[\text{cambia}]$ no lo dice ninguna cota que tengamos, y la medición de (a) dice que **no es chica**: una de cada cuatro corridas de quickselect pasa de $4n$, porque $4n$ está a menos de una desviación por encima de la media. Así que el híbrido con presupuesto $4n$ cambia a menudo, y cada cambio paga la constante grande de la mediana de las medianas sobre el pedazo que queda. Tiene las dos garantías ($O(n)$ en el peor caso y en esperanza), pero en esperanza es algo peor que quickselect solo; con un presupuesto de $8n$, que en (a) superó una corrida de 10 000, el término de corrección casi desaparece y el peor caso sigue siendo $O(n)$.

Por qué no se puede acotar $\Pr[\text{cambia}]$ con lo demostrado: por Markov, $\Pr[C_{qs} \ge 4n] \le 8n/4n = 2$, que no dice nada. La cota $8n$ es demasiado holgada para usarla así; lo que sí se puede afirmar sin medir es la cota de peor caso.

## 4. (c) Tres entradas y la hipótesis de claves distintas

Mido con $n = 20\,000$ (en Python puro, para contar con las mismas funciones de las secciones 1 y 3) y la mediana como objetivo, sobre tres entradas: una permutación al azar, la lista ordenada y $n$ copias del mismo valor. Agrego una variante de quickselect que reparte en **dos** partes (menores, y mayores o iguales), la que muchos libros escriben.

Las tres entradas tienen un papel cada una: la permutación al azar es el caso típico; la ordenada es la trampa clásica de quicksort con pivote fijo (aquí el pivote es al azar, así que no debería importar); y la de claves iguales ataca directamente una hipótesis del análisis.

**La hipótesis que hay que revisar** es la de **claves distintas**. El lema de los pivotes centrales cuenta rangos $0, \dots, m-1$ distintos, y con repetidos el rango de un pivote no está definido. Lo que salva al quickselect de tres cubetas es que **todos los iguales al pivote salen de una vez**: los dos lados que quedan solo tienen elementos estrictamente menores o mayores, así que los repetidos "solo achican los lados", y el argumento de fases sigue valiendo. Con todas las claves iguales, la primera vuelta ya devuelve la respuesta. Con dos partes, en cambio, los iguales quedan siempre del mismo lado: con $n$ copias, cada vuelta quita un solo elemento y el costo es cuadrático, con pivotes al azar y todo.

La entrada ordenada no rompe nada: el pivote lo pone el algoritmo, y el adversario no ve las monedas. La garantía esperada vale para toda entrada, incluida la ordenada.

```python
def quickselect_dos(A, k, cuenta, rng=random):
    """Dos partes: menores, y mayores o iguales (sin el pivote)."""
    while True:
        i = rng.randrange(len(A))
        x, resto = A[i], A[:i] + A[i + 1:]
        cuenta[0] += len(resto)
        menores = [a for a in resto if a < x]
        if k < len(menores):
            A = menores
        elif k == len(menores):
            return x
        else:
            k -= len(menores) + 1
            A = [a for a in resto if a >= x]

random.seed(3)
for _ in range(2000):                            # oráculo: sorted
    A = [random.randrange(random.choice([3, 30, 10 ** 6])) for _ in range(random.randint(1, 80))]
    k = random.randrange(len(A))
    for f in (quickselect, mediana_de_medianas, quickselect_dos):
        assert f(A, k, [0]) == sorted(A)[k]
    assert hibrido(A, k, [0, 0], 4 * len(A)) == sorted(A)[k]
    assert hibrido(A, k, [0, 0], 0) == sorted(A)[k]           # cambia enseguida
print("\n(c) quickselect, dos partes, mediana de las medianas e híbrido == sorted en 2000 casos")

n = 20_000
entradas = {"al azar": random.sample(range(n), n), "ordenada": list(range(n)), "todas iguales": [7] * n}
R = 30
print(f"\n{'entrada':>14} {'quickselect':>12} {'máx':>6} {'híbrido':>9} {'máx':>6} {'cambios':>8} {'med. de med.':>13}")
for nombre, A in entradas.items():
    k = n // 2
    qs, hb, cambios = [], [], 0
    for _ in range(R):
        c = [0]; quickselect(A, k, c); qs.append(c[0] / n)
        c = [0, 0]; hibrido(A, k, c, 4 * n); hb.append(c[0] / n); cambios += c[1]
    c = [0]; mediana_de_medianas(A, k, c); mm = c[0] / n
    print(f"{nombre:>14} {sum(qs) / R:12.2f} {max(qs):6.2f} {sum(hb) / R:9.2f} {max(hb):6.2f}"
          f" {cambios:>5}/{R} {mm:13.2f}")

# el peor caso forzado: presupuesto agotado, el híbrido termina con la mediana de las medianas
c = [0, 0]
hibrido(entradas["al azar"], n // 2, c, 0)
print(f"\nhíbrido con presupuesto 0 (siempre cambia): {c[0] / n:.2f} n comparaciones")

# dos partes con todas las claves iguales: cuadrático
print(f"\n{'n':>6} {'dos partes, iguales':>20} {'/ n':>8} {'tres partes, iguales':>21}")
for m in (500, 1000, 2000, 4000):
    c2, c3 = [0], [0]
    quickselect_dos([7] * m, m // 2, c2)
    quickselect([7] * m, m // 2, c3)
    print(f"{m:6} {c2[0]:20} {c2[0] / m:8.1f} {c3[0]:21}")
```

### Salida

```text
(a) 10 000 corridas, n = 100000: media 3.384 n,  desviación 0.974 n,  mínimo 1.513 n,  máximo 8.068 n
    percentiles 50 / 90 / 99 / 99.9: 3.26 / 4.72 / 6.13 / 7.03

    t  fracción > t·media  Markov 1/t
  1.1              0.3284       0.909
 1.25              0.1846       0.800
  1.5              0.0586       0.667
    2              0.0021       0.500
    3              0.0000       0.333

corridas que pasan de 4n: 2454 de 10 000;  de 8n: 1

(c) quickselect, dos partes, mediana de las medianas e híbrido == sorted en 2000 casos

       entrada  quickselect    máx   híbrido    máx  cambios  med. de med.
       al azar         3.28   6.46      3.82   7.95     8/30          9.77
      ordenada         3.45   6.07      3.43   7.73     6/30          7.38
 todas iguales         1.00   1.00      1.00   1.00     0/30          3.50

híbrido con presupuesto 0 (siempre cambia): 9.77 n comparaciones

     n  dos partes, iguales      / n  tres partes, iguales
   500                93874    187.7                   499
  1000               375249    375.2                   999
  2000              1500499    750.2                  1999
  4000              6000999   1500.2                  3999
```

**Lectura.**

- **Al azar y ordenada** dan lo mismo para quickselect, unas $3{,}3$ a $3{,}5\,n$ comparaciones: el orden de la entrada no importa porque el pivote es al azar. El híbrido cambia en 6 u 8 de las 30 corridas, como anunciaba (a), y por eso cuesta en promedio algo más que quickselect, aunque su máximo queda acotado. La mediana de las medianas, sin azar, cuesta unas $7$ a $10\,n$, entre dos y tres veces lo que quickselect.
- **Todas iguales**: quickselect de tres cubetas y el híbrido terminan en la primera vuelta, con $n - 1$ comparaciones. La mediana de las medianas queda en $3{,}5\,n$: sigue siendo lineal porque también usa tres cubetas, y paga ordenar los grupos y calcular el pivote.
- **El presupuesto en 0** muestra el peor caso del híbrido: la mediana de las medianas entera, $9{,}77\,n$.
- **Dos partes con iguales**: las comparaciones divididas por $n$ crecen linealmente con $n$ (se duplican al duplicar $n$): el costo es $\Theta(n^2)$, unas $3n^2/8$ para la mediana. La versión de tres partes queda en $n - 1$. La hipótesis "claves distintas" es la que la variante de dos partes no puede quitarse.

## 5. Conclusión

| | quickselect | mediana de las medianas | híbrido |
|---|---|---|---|
| peor caso | $\Theta(n^2)$ | $O(n)$ | $4n + O(n) = O(n)$ |
| esperado | $\le 8n$ (medido $\approx 3{,}4n$) | $= $ peor caso (medido $7$ a $10\,n$) | $\le \mathbb E[C_{qs}] + c\,n \Pr[\text{cambia}]$ (medido $\approx 3{,}4$ a $3{,}8\,n$) |
| claves iguales | $n - 1$ con tres cubetas; $\Theta(n^2)$ con dos | lineal | como quickselect de tres cubetas |

**(a)** La cola de quickselect es mucho más delgada que la que permite Markov: el 0,2 % de las corridas pasa del doble de la media, donde Markov permite la mitad. **(b)** El presupuesto $4n$ está muy cerca de la media, y el híbrido cambia una de cada cuatro veces; la garantía de peor caso no depende de eso. **(c)** La hipótesis a revisar es "elementos distintos": se puede quitar si los iguales al pivote salen todos de una vez, y no si se reparte en dos partes.

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
