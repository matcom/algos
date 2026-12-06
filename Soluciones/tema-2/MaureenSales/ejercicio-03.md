# Ejercicio 3 — De Monte Carlo a Las Vegas con un verificador

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: Las Vegas y Monte Carlo, esperanza de una variable geométrica, monedas nuevas, Freivalds, contracción de Karger, flujo máximo, Markov · Dificultad: ★★

---

## Enunciado

> Un algoritmo Monte Carlo $M$ corre en tiempo $T$ y devuelve un objeto (un corte, un producto, una asignación), que es correcto con probabilidad al menos $p > 0$ para toda entrada. Un verificador determinista decide en tiempo $T'$ si un objeto es correcto.
> (a) Construye con los dos un algoritmo Las Vegas y demuestra que su tiempo esperado es a lo sumo $(T + T')/p$ para toda entrada. ¿Qué tienen que cumplir las corridas de $M$?
> (b) ¿Por qué no se puede aplicar a Freivalds?
> (c) Aplícalo a la contracción de Karger con el verificador "calcula el corte mínimo global con $n - 1$ flujos máximos y compara". ¿Cuánto cuesta, y por qué no tiene sentido?
> (d) Truncar un Las Vegas con Markov va en la otra dirección. Si aplicas (a) al algoritmo que construye esa truncación, ¿qué obtienes?

---

## 1. Marco teórico

El ejercicio es un viaje entre los dos tipos de algoritmo aleatorizado, y en cada parada usa una herramienta distinta. Las presento todas aquí y en cada apartado indico cuál entra en juego.

### 1.1 Las dos garantías

Con $T(x, r)$ el tiempo con la entrada $x$ y las monedas $r$:

- **Las Vegas**: la respuesta es siempre correcta, y se garantiza $\max_x \mathbb E_r[T(x, r)]$.
- **Monte Carlo**: el tiempo está acotado para toda entrada y toda sucesión de monedas, y se garantiza $\max_x \Pr_r[\text{respuesta mal}] \le \delta$.

Las Vegas fija la respuesta y deja variar el tiempo; Monte Carlo fija el tiempo y deja variar la respuesta. El orden de los cuantificadores importa: **primero** un adversario elige la peor entrada $x$, y **después** el algoritmo tira sus monedas. Lo aleatorio son solo las monedas, nunca la entrada. El ejercicio construye el puente en las dos direcciones, y muestra que el de Monte Carlo a Las Vegas **necesita comprobar la respuesta barato**.

### 1.2 Verificar frente a resolver

Un **verificador** es un algoritmo determinista que recibe una entrada y una respuesta propuesta y dice, sin error, si la respuesta es correcta. A veces verificar es mucho más fácil que resolver: comprobar que una lista está ordenada cuesta $O(n)$ y ordenarla $O(n \log n)$; comprobar que $d$ divide a $N$ es una división, y encontrar un divisor puede ser muy difícil. Otras veces verificar es tan difícil como resolver, y esa diferencia decide los apartados (b) y (c).

### 1.3 Repetir hasta acertar: la variable geométrica

Si se lanza un dado hasta que sale un 6, se esperan 6 lanzamientos. En general, si cada intento acierta con probabilidad $p$ **independientemente** de los demás, el número $N$ de intentos hasta el primer acierto es una variable geométrica con $\mathbb E[N] = 1/p$. Una forma cómoda de calcularlo, válida para cualquier variable entera positiva, es sumar las colas:

$$
\mathbb E[N] = \sum_{i \ge 1} \Pr[N \ge i] ,
$$

porque un valor $N = 3$ se cuenta en $i = 1, 2, 3$, tres veces, como debe ser. Es la cuenta de (a).

### 1.4 Freivalds, un Monte Carlo que decide

Freivalds comprueba $AB = C$ comparando $A(Br)$ con $Cr$ para un vector $r$ al azar, en $O(n^2)$. Tiene error de un lado: un "no" trae un **testigo** $r$ y es seguro, y un "sí" puede ser suerte. Lo que importa para (b) es que **no devuelve un objeto**, sino una decisión.

### 1.5 El corte mínimo: Karger y los flujos

El **corte mínimo global** $\lambda(G)$ de un multigrafo es el menor número de aristas cuya eliminación lo desconecta. Hay dos maneras de atacarlo:

- **Contracción de Karger (Monte Carlo).** Se elige una arista al azar y se fusionan sus extremos, conservando las paralelas y borrando los lazos, hasta que quedan dos vértices. Las aristas entre ellos son un corte. Si el azar nunca toca una arista de un corte mínimo, ese corte sobrevive, y eso pasa con probabilidad al menos $2/(n(n-1)) = 1/\binom n2$: una corrida es rápida pero casi siempre se equivoca.
- **Flujos (determinista).** Por el teorema **Max-Flow Min-Cut**, el flujo máximo de $s$ a $t$ es igual al menor corte que separa $s$ de $t$, y Ford-Fulkerson lo calcula con caminos de aumento. El corte mínimo global separa a un vértice fijo $s$ de **algún** $t$, así que basta con $n - 1$ flujos.

Es el escenario de (c): un Monte Carlo barato y un verificador exacto pero caro.

### 1.6 Markov: de Las Vegas a Monte Carlo

Para $X \ge 0$, la **desigualdad de Markov** dice $\Pr[X \ge a] \le \mathbb E[X]/a$. Si la nota media de una clase es 5, como mucho la mitad puede sacar 10 o más; si fueran más, la media pasaría de 5. Aplicada al tiempo de un Las Vegas con media $T$: $\Pr[\text{tarda} \ge 2T] \le 1/2$. Cortarlo a los $2T$ pasos da un algoritmo de tiempo fijo que acierta al menos la mitad de las veces, un Monte Carlo. Es el puente en la otra dirección, y (d) pregunta qué pasa al recorrer los dos.

## 2. (a) Repetir hasta que el verificador apruebe

La idea es la del dado de 1.3: probar hasta que salga bien. Cada lanzamiento es una corrida de $M$, y el verificador dice si salió el 6.

```python
def las_vegas(x, M, V):
    """Corre M con monedas nuevas hasta que V aprueba. Devuelve el objeto y las corridas."""
    corridas = 0
    while True:
        corridas += 1
        y = M(x)                 # cada llamada tira sus propias monedas
        if V(x, y):
            return y, corridas
```

**Correctitud.** Solo devuelve un $y$ que el verificador aprobó, y el verificador es determinista y exacto, así que la respuesta es **siempre** correcta. Lo único aleatorio es cuántas vueltas da.

**Tiempo esperado.** Sea $N$ el número de corridas. Cada vuelta cuesta a lo sumo $T + T'$, así que el tiempo total es a lo sumo $(T + T')\,N$, y basta acotar $\mathbb E[N]$.

Sea $E_t$ el evento "la corrida $t$ devuelve un objeto incorrecto". El algoritmo da una vuelta más después de la corrida $i - 1$ solo si las $i - 1$ primeras fallaron:

$$
\Pr[N \ge i] = \Pr[E_1 \cap \dots \cap E_{i-1}] = \prod_{t=1}^{i-1} \Pr[E_t] \le (1 - p)^{i-1}.
$$

La igualdad del producto es el paso que necesita la hipótesis: **las corridas usan monedas nuevas e independientes**. Con eso, y como $N$ es un entero positivo,

$$
\mathbb E[N] = \sum_{i \ge 1} \Pr[N \ge i] \le \sum_{i \ge 1} (1-p)^{i-1} = \frac{1}{p},
\qquad
\mathbb E[\text{tiempo}] \le (T + T')\,\mathbb E[N] \le \frac{T + T'}{p}.
$$

La cota vale para **toda entrada**, porque la de $M$ vale para toda entrada: el adversario elige $x$, y después el algoritmo tira las monedas. Termina con probabilidad 1, porque $\Pr[N \ge i] \to 0$: puede haber rachas malas, pero la probabilidad de que una dure para siempre es cero.

Por ejemplo, si $M$ acierta una de cada cuatro veces ($p = 1/4$), tarda $T = 10$ y verificar cuesta $T' = 2$, el Las Vegas tarda en promedio a lo sumo $(10 + 2) \cdot 4 = 48$.

Las hipótesis sobre $M$ salen de mirar qué pasos de la demostración se usaron: el producto pide independencia, la cota $1 - p$ por factor pide la garantía en cada corrida, y "cada vuelta cuesta a lo sumo $T + T'$" pide el tiempo acotado.

**Qué tienen que cumplir las corridas de $M$:**

1. **Monedas nuevas en cada corrida.** Si $M$ reutiliza las monedas, todas las corridas devuelven el mismo $y$; si la primera falla, fallan todas y el algoritmo no termina. Es el mismo error plantado de Freivalds con "la misma moneda $k$ veces": el producto de probabilidades pide independencia.
2. **La cota $p$ para la misma entrada en cada corrida**, sin que $M$ dependa de lo que pasó antes. Si cada corrida es independiente de las anteriores y acierta con probabilidad $\ge p$ en esa entrada, la cuenta vale.
3. **Tiempo acotado por $T$ en toda corrida**, no solo en promedio (si fuera solo en promedio, por linealidad de la esperanza la cuenta sigue valiendo con $\mathbb E[\text{tiempo de } M]$, pero eso ya no es un Monte Carlo).

![Ilustración](svgviewer-montecarlo-lasvegas.png)

## 3. (b) Freivalds no tiene verificador barato

Freivalds no devuelve un objeto sino una **decisión**: "sí, $AB = C$" o "no". El error es de un lado:

- Un **"no"** viene con un testigo, el vector $r$ con $A(Br) \ne Cr$, que se comprueba en $3n^2$ multiplicaciones. Ese lado ya es siempre correcto: no hace falta verificarlo.
- Un **"sí"** no viene con nada: dice que $k$ vectores al azar no vieron diferencia. Un verificador determinista de "sí" tiene que decidir si $AB = C$, que es **el problema de partida**. El mejor que se conoce sin azar es calcular $AB$, con $n^3$ multiplicaciones el escolar.

Es la diferencia entre encontrar las llaves y no encontrarlas. Encontrarlas en un cajón prueba que están en casa, y cualquiera lo comprueba. No encontrarlas después de mirar tres habitaciones al azar no prueba que no estén, y asegurarlo obliga a revisar la casa entera.

| respuesta | ¿trae prueba? | costo de verificarla | ¿hace falta verificarla? |
|---|---|---|---|
| "no" | sí, el testigo $r$ | $O(n^2)$ | no: ya es siempre correcta |
| "sí" | no | lo mismo que decidir $AB = C$ | sí, y es lo caro |

Así que $T' \ge$ el costo de resolver el problema sin azar, y la construcción de (a) cuesta $(3n^2 + T')/p \ge T'$: peor que no usar Freivalds. Además, cuando $AB = C$ la ronda dice "sí" con probabilidad 1 y lo único que hace (a) es pagar el verificador caro. El argumento de (a) necesita que $T'$ sea **mucho más barato que resolver**, y en Freivalds la asimetría es justo al revés: comprobar un "no" es barato, comprobar un "sí" es tan caro como calcular.

## 4. (c) Karger con el verificador de flujos

Aquí, a diferencia de (b), el verificador existe y es polinomial: son los $n - 1$ flujos de 1.5. Hace falta ver cuánto cuesta y si compensa.

**El verificador.** Se fija un vértice $s$ de grado mínimo $\delta$. El corte mínimo global separa a $s$ de algún $t$, así que

$$
\lambda(G) = \min_{t \ne s} \big(\text{corte } s\text{-}t \text{ mínimo}\big),
$$

y por Max-Flow Min-Cut cada término es un flujo máximo. Con aristas de capacidad 1 en los dos sentidos, cada flujo vale a lo sumo $\delta$, Ford-Fulkerson hace a lo sumo $\delta$ aumentos de costo $O(m)$, y como $n\delta \le 2m$ los $n - 1$ flujos cuestan $T' = O(m^2)$. El verificador compara el valor del corte devuelto con $\lambda(G)$.

**La contracción.** Contraer aristas al azar en orden equivale a barajar las aristas una vez y recorrerlas, uniendo los extremos que todavía están en componentes distintas hasta que quedan dos. Una corrida baraja las aristas y las recorre con union-find: $T = O(m \log^* n)$. Devuelve un corte mínimo con probabilidad al menos $p = 2/(n(n-1))$.

**El costo de (a).**

$$
\mathbb E[\text{tiempo}] \le \frac{T + T'}{p} = \binom{n}{2}\big(O(m\log^* n) + O(m^2)\big) = O(n^2 m^2).
$$

**Por qué no tiene sentido.** El verificador **ya resuelve el problema**: para decidir si un corte es mínimo calcula $\lambda(G)$, y de la residual final del flujo que alcanza el mínimo se lee un corte con ese valor (los alcanzables desde $s$). Llamarlo una vez cuesta $O(m^2)$ y da la respuesta; el Las Vegas lo llama en promedio hasta $\binom{n}{2}$ veces y cuesta un factor $n^2$ más. Incluso guardando $\lambda(G)$ después de la primera llamada (verificar sería entonces contar las aristas del corte, $O(m)$), el total es $O(m^2) + \binom n2 O(m \log^* n)$, que no mejora al verificador solo.

La lección: el puente de (a) sirve cuando **verificar es más barato que resolver**. En el corte mínimo no se conoce un verificador que lo sea: comprobar que un corte es **mínimo** pide saber $\lambda(G)$, y saber $\lambda(G)$ es resolver. Por eso la contracción se queda como Monte Carlo y se amplifica repitiendo y quedándose con el menor corte, sin verificar.

## 5. (d) Ida y vuelta: Las Vegas → Monte Carlo → Las Vegas

Este apartado cierra el círculo: Markov (1.6) lleva de Las Vegas a Monte Carlo, y (a) lleva de vuelta. La pregunta es si el viaje sale gratis.

**La truncación.** Sea $L$ un Las Vegas con tiempo esperado a lo sumo $T$ para toda entrada. $L_{2T}$ corre $L$ durante $2T$ pasos; si terminó, devuelve su respuesta, y si no, dice "no sé". Por Markov, $\Pr[\text{tiempo} \ge 2T] \le 1/2$, así que $L_{2T}$ es un Monte Carlo que termina siempre en $2T$ y responde bien con probabilidad al menos $p = 1/2$. Su error es de un tipo especial: cuando responde, la respuesta es correcta.

**Aplicar (a).** El verificador de $L_{2T}$ es trivial: aprueba toda respuesta que no sea "no sé", en $T' = O(1)$, porque cuando $L$ termina su respuesta es correcta. Entonces (a) da un Las Vegas con

$$
\mathbb E[\text{tiempo}] \le \frac{2T + O(1)}{1/2} = 4T + O(1).
$$

**Qué se obtiene:** otra vez un Las Vegas, con la misma respuesta siempre correcta y una cota **cuatro veces peor** que la de partida. Es el algoritmo de partida con reinicios: correr $L$, y si a los $2T$ pasos no terminó, tirarlo y volver a empezar con monedas nuevas. La ida y vuelta no gana nada en la cota; pierde un factor 4 por usar Markov, que solo mira la media. (Los reinicios sí pueden servir en la práctica para algoritmos de cola muy pesada, pero eso no lo dice esta cuenta.)

---

## 6. Casos de prueba

Pruebo la construcción de (a) en tres situaciones:

1. un Monte Carlo sintético con $p$ conocido, para comparar $\mathbb E[N]$ medido con $1/p$, y la versión con monedas repetidas que no termina;
2. Karger con el verificador de flujos sobre multigrafos chicos: el Las Vegas siempre acierta, y cuento corridas y trabajo contra el verificador solo;
3. la ida y vuelta de (d) con quickselect, cuyo costo esperado está acotado por $8n$ comparaciones.

```python
import math, random
from collections import deque

# 1) Monte Carlo sintético: acierta con probabilidad p
def mc_sintetico(p, rng):
    return lambda x: "bien" if rng.random() < p else "mal"
verifica = lambda x, y: y == "bien"

print(f"{'p':>6} {'E[N] medido':>12} {'1/p':>7}")
rng = random.Random(3)
for p in (0.5, 0.1, 0.01):
    M = mc_sintetico(p, rng)
    media = sum(las_vegas(None, M, verifica)[1] for _ in range(20000)) / 20000
    print(f"{p:6} {media:12.2f} {1 / p:7.1f}")

# las mismas monedas en cada corrida: si la primera falla, fallan todas
def mc_misma_moneda(p, semilla):
    return lambda x: "bien" if random.Random(semilla).random() < p else "mal"
atascadas = 0
for semilla in range(1000):
    M = mc_misma_moneda(0.3, semilla)
    if not any(verifica(None, M(None)) for _ in range(100)):
        atascadas += 1
print(f"monedas repetidas, p = 0.3: {atascadas} de 1000 no aprueban en 100 corridas"
      f" (con monedas nuevas: {1000 * 0.7 ** 100:.1e} esperadas)")
```

Karger con el verificador de flujos. El flujo es Ford-Fulkerson con búsqueda en anchura, aristas de capacidad 1 en los dos sentidos; cuento las aristas examinadas como medida de trabajo.

```python
def karger(n, aristas, rng):
    padre = list(range(n))
    def raiz(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x
    orden = aristas[:]
    rng.shuffle(orden)
    vertices = n
    for u, v in orden:
        if vertices == 2:
            break
        a, b = raiz(u), raiz(v)
        if a != b:
            padre[b] = a
            vertices -= 1
    return [(u, v) for u, v in aristas if raiz(u) != raiz(v)]

def flujo_max(n, aristas, s, t, trabajo):
    cap = [dict() for _ in range(n)]
    for u, v in aristas:
        cap[u][v] = cap[u].get(v, 0) + 1
        cap[v][u] = cap[v].get(u, 0) + 1
    valor = 0
    while True:
        previo = {s: None}
        cola = deque([s])
        while cola and t not in previo:
            u = cola.popleft()
            for v, c in cap[u].items():
                trabajo[0] += 1
                if c > 0 and v not in previo:
                    previo[v] = u
                    cola.append(v)
        if t not in previo:
            return valor
        v = t
        while previo[v] is not None:
            u = previo[v]
            cap[u][v] -= 1
            cap[v][u] += 1
            v = u
        valor += 1

def lambda_por_flujos(n, aristas, trabajo):
    grado = [0] * n
    for u, v in aristas:
        grado[u] += 1; grado[v] += 1
    s = min(range(n), key=grado.__getitem__)          # grado mínimo
    return min(flujo_max(n, aristas, s, t, trabajo) for t in range(n) if t != s)

def multigrafo(n, extra, rng):
    E = [(v, rng.randrange(v)) for v in range(1, n)]   # un árbol: conexo
    E += [tuple(rng.sample(range(n), 2)) for _ in range(extra)]
    return E

rng = random.Random(15)
print(f"\n{'n':>3} {'m':>4} {'corridas medias':>16} {'cota n(n-1)/2':>14} "
      f"{'trabajo LV / verificador solo':>30}")
for n, extra in [(6, 8), (8, 14), (10, 25), (12, 40)]:
    corridas_tot, cociente_tot, G = 0, 0, 40
    for _ in range(G):
        E = multigrafo(n, extra, rng)
        trabajo_solo = [0]
        lam = lambda_por_flujos(n, E, trabajo_solo)
        trabajo = [0]
        def V(x, corte):                               # el verificador del enunciado
            return len(corte) == lambda_por_flujos(n, E, trabajo)
        corte, corridas = las_vegas(None, lambda x: karger(n, E, rng), V)
        assert len(corte) == lam                       # Las Vegas: siempre correcto
        corridas_tot += corridas
        cociente_tot += trabajo[0] / trabajo_solo[0]
    print(f"{n:3} {len(E):4} {corridas_tot / G:16.2f} {n * (n - 1) // 2:14} "
          f"{cociente_tot / G:30.2f}")
```

La ida y vuelta de (d). Quickselect es Las Vegas, con a lo sumo $8n$ comparaciones esperadas por el argumento de fases; lo trunco en $2T = 16n$ comparaciones y le aplico `las_vegas`.

```python
class SinPresupuesto(Exception):
    pass

def quickselect(A, k, rng, presupuesto):
    """El k-ésimo menor (k desde 0). Cuenta comparaciones y se rinde si pasa el presupuesto."""
    comps = 0
    while True:
        if len(A) == 1:
            return A[0], comps
        pivote = A[rng.randrange(len(A))]
        menores = [x for x in A if x < pivote]
        mayores = [x for x in A if x > pivote]
        comps += len(A) - 1
        if comps > presupuesto:
            raise SinPresupuesto
        if k < len(menores):
            A = menores
        elif k >= len(A) - len(mayores):
            k -= len(A) - len(mayores)
            A = mayores
        else:
            return pivote, comps

n = 2000
A = random.Random(4).sample(range(10 ** 6), n)
mediana = sorted(A)[n // 2]
T = 8 * n
rng = random.Random(8)

def truncado(x):                                       # Monte Carlo: termina en 2T
    try:
        return quickselect(A, n // 2, rng, 2 * T)
    except SinPresupuesto:
        return "no sé"

def acepta(x, y):                                      # verificador O(1)
    return y != "no sé"

libre = [quickselect(A, n // 2, rng, math.inf)[1] for _ in range(3000)]
no_se = sum(truncado(None) == "no sé" for _ in range(3000))
ida_vuelta = []
for _ in range(3000):
    (valor, comps), corridas = las_vegas(None, truncado, acepta)
    assert valor == mediana
    ida_vuelta.append(comps + 2 * T * (corridas - 1))  # las corridas tiradas gastaron 2T
print(f"\nquickselect libre: {sum(libre) / len(libre) / n:.2f} n comparaciones en promedio"
      f" (cota T = 8n)")
print(f"truncado en 2T = 16n: 'no sé' en {no_se} de 3000 (Markov permite hasta 1500)")
print(f"ida y vuelta: {sum(ida_vuelta) / len(ida_vuelta) / n:.2f} n en promedio (cota 4T = 32n)")
```

### Salida

```text
     p  E[N] medido     1/p
   0.5         2.00     2.0
   0.1        10.06    10.0
  0.01       100.84   100.0
monedas repetidas, p = 0.3: 690 de 1000 no aprueban en 100 corridas (con monedas nuevas: 3.2e-13 esperadas)

  n    m  corridas medias  cota n(n-1)/2  trabajo LV / verificador solo
  6   13             2.83             15                           2.83
  8   21             2.85             28                           2.85
 10   34             4.00             45                           4.00
 12   51             3.40             66                           3.40

quickselect libre: 3.36 n comparaciones en promedio (cota T = 8n)
truncado en 2T = 16n: 'no sé' en 0 de 3000 (Markov permite hasta 1500)
ida y vuelta: 3.36 n en promedio (cota 4T = 32n)
```

**Lo que muestra cada parte.**

- El sintético da $\mathbb E[N] \approx 1/p$: la cota de (a) se alcanza cuando la probabilidad de éxito es exactamente $p$. Con monedas repetidas, un 70 % de las semillas no aprueba nunca: es la falta de independencia, igual que en Freivalds.
- En Karger el Las Vegas acierta siempre, con muchas menos corridas que la cota $\binom n2$ (en multigrafos al azar el corte mínimo suele ser aislar un vértice, y hay varios cortes mínimos). Pero el trabajo es varias veces el del verificador solo, y ese cociente es exactamente el número de corridas: cada vuelta vuelve a calcular $\lambda(G)$. Es la sección 4 medida.
- En la ida y vuelta, quickselect casi nunca llega a $16n$ comparaciones (Markov permite la mitad de las corridas; en la práctica la cola es mucho más delgada), así que el Las Vegas reconstruido cuesta lo mismo que el original. La cota de (d), $4T$, es lo que se puede **garantizar** con Markov, no lo que pasa.

## 7. Conclusión

| | Monte Carlo usado | $T$ | $T'$ | $p$ | cota de (a) | ¿sirve? |
|---|---|---|---|---|---|---|
| (a) en general | $M$ | $T$ | $T'$ | $p$ | $(T + T')/p$ | si $T' \ll$ resolver |
| (b) Freivalds | una ronda | $3n^2$ | verificar "sí" = calcular $AB$ | — | $\ge T'$ | no: verificar un "sí" es resolver |
| (c) Karger | una contracción | $O(m \log^* n)$ | $O(m^2)$ con $n - 1$ flujos | $\frac{2}{n(n-1)}$ | $O(n^2 m^2)$ | no: el verificador ya da la respuesta en $O(m^2)$ |
| (d) Las Vegas truncado | $L_{2T}$ | $2T$ | $O(1)$ | $\frac12$ | $4T$ | se recupera el Las Vegas, 4 veces peor |

Las corridas de $M$ tienen que usar **monedas nuevas e independientes**, con la misma garantía $p$ en cada una.

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
