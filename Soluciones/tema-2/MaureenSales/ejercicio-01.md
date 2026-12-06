# Ejercicio 1 — Comprobar un producto de polinomios en $\mathbb Z_{17}$

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: Monte Carlo con error de un lado, polinomios sobre un cuerpo finito, amplificación con monedas nuevas · Dificultad: ★

---

## Enunciado

> Alguien afirma que
> $$(1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3.$$
> (a) Comprueba la afirmación evaluando los dos lados en $r = 4$ en $\mathbb Z_{17}$.
> (b) Encuentra todos los $r \in \mathbb Z_{17}$ para los que la comprobación dice "sí", y compara esa fracción con la cota $d/p$.
> (c) Da un polinomio de grado 3, distinto del producto también en $\mathbb Z_{17}$, que pase la comprobación con la mayor probabilidad posible. ¿Alcanza la cota? ¿Qué afirmaciones falsas sobre los enteros no ve nunca la comprobación módulo 17?
> (d) ¿Cuántas rondas independientes hacen falta, según la cota, para que el error baje de $10^{-6}$? ¿Y si las rondas usan todas el mismo $r$?

---

## 1. Marco teórico y planteamiento

Llamo $A(x) = 1 + 2x + 3x^2$, $B(x) = 4 + 5x$ y $C(x) = 6 + 10x + 23x^2 + 15x^3$, el lado derecho que alguien afirma. Es la misma pregunta que Freivalds hace con matrices: recibimos un resultado calculado por otro y queremos saber si nos podemos fiar, **sin recalcularlo**. Antes de responder hacen falta cinco ideas. Cada una entra en el ejercicio en un sitio concreto.

### 1.1 Comprobar en lugar de recalcular: Monte Carlo con error de un lado

Un algoritmo aleatorizado lanza monedas mientras se ejecuta. Si el tiempo es aleatorio pero la respuesta siempre es correcta, es **Las Vegas**. Si el tiempo está acotado pero la respuesta **puede estar mal**, es **Monte Carlo**. El nuestro es de los segundos:

> **Una ronda:** sortear $r$ uniforme en $\mathbb Z_p$, calcular $A(r)\,B(r)$ y $C(r)$, y responder "sí" si coinciden.

Funciona porque **evaluar respeta sumas y productos**: si $AB = C$ como polinomios, entonces $A(r)B(r) = C(r)$ para *todo* $r$. Por eso el error es **de un solo lado**, como en Freivalds:

- Si la afirmación es verdadera, la ronda dice "sí" siempre. Nunca se equivoca.
- Si dice "no", el $r$ es un **testigo**: $A(r)B(r) \ne C(r)$ demuestra que $AB \ne C$, y cualquiera puede repetir la cuenta.

El único fallo posible es un **"sí" a una afirmación falsa**. Todo el ejercicio trata de medir cuánto de probable es ese fallo.

### 1.2 Dónde se evalúa: el cuerpo $\mathbb Z_p$

$\mathbb Z_p = \{0, 1, \dots, p-1\}$ son los restos al dividir entre $p$. Se suma y se multiplica como siempre y luego uno se queda con el resto, como las horas en un reloj: en $\mathbb Z_{17}$, $10 + 9 = 19 \equiv 2$. Trabajar módulo $p$ tiene tres ventajas:

- **Los números no crecen:** todo se queda en $[0, p)$.
- **Hay un conjunto finito del que sortear**, así que "$r$ uniforme" tiene sentido.
- **Si $p$ es primo, $\mathbb Z_p$ es un cuerpo**: si $ab \equiv 0$, entonces $a \equiv 0$ o $b \equiv 0$. En $\mathbb Z_6$ esto falla, porque $2 \cdot 3 \equiv 0$. Lo usaremos en (b) para leer las raíces de un producto factorizado.

En este ejercicio el enunciado fija $p = 17$ para que las cuentas se hagan a mano. En la práctica, **$p$ lo elige quien diseña el algoritmo**: un primo bastante mayor que el grado, para que la cota del apartado 1.4 sea pequeña.

### 1.3 Cómo se evalúa: la regla de Horner

Para evaluar un polinomio se saca factor común $x$ una y otra vez:

$$
a_3x^3 + a_2x^2 + a_1x + a_0 \;=\; \big((a_3\,x + a_2)\,x + a_1\big)\,x + a_0 .
$$

La receta es: tomar los coeficientes **de mayor a menor grado** (con un $0$ en cada potencia que falte), empezar por el primero y repetir **"multiplico por $r$ y sumo el siguiente"**. Módulo $p$ se reduce en cada paso y los números nunca pasan de $p^2$. Por ejemplo, $2x^3 + 5x^2 + 3x + 7$ en $r = 2$:

$$
2 \;\xrightarrow{\times 2 + 5}\; 9 \;\xrightarrow{\times 2 + 3}\; 21 \;\xrightarrow{\times 2 + 7}\; 49 .
$$

Cuesta $d$ multiplicaciones y $d$ sumas, es decir, $O(d)$. Multiplicar con el método escolar cuesta $O(d^2)$. **Comprobar evaluando es más barato que rehacer el producto**, y esa diferencia es la razón de ser del algoritmo.

### 1.4 El teorema de las raíces y la cota $d/p$

Si la afirmación es falsa, ¿cuándo dice "sí" la ronda por error? Basta con reescribir la condición:

$$
\text{"sí"} \iff A(r)B(r) = C(r) \iff D(r) = 0, \qquad D(x) = C(x) - A(x)B(x).
$$

**Fallar es exactamente sortear una raíz de la diferencia $D$.** La probabilidad de fallar es, entonces, (número de raíces de $D$)$/p$. El problema es que no conocemos $D$: para conocerlo habría que calcular $AB$, que es justo lo que queremos evitar. Aquí entra el teorema del factor, el mismo que da la unicidad del polinomio interpolante:

> **Un polinomio no nulo de grado a lo sumo $d$ sobre un cuerpo tiene a lo sumo $d$ raíces.**

(Cada raíz $r$ permite escribir $D(x) = (x - r)\,Q(x)$ con $\deg Q$ una unidad menor, y eso no puede repetirse más de $d$ veces.) Sea cual sea el error que cometió quien hizo la cuenta, nos queda un **techo**:

$$
\Pr_r\big[\,A(r)B(r) = C(r)\,\big] \;=\; \frac{\#\{\text{raíces de } D\}}{p} \;\le\; \frac{d}{p} \qquad\text{si } AB \ne C \text{ en } \mathbb Z_p[x].
$$

Una imagen que ayuda: una diana con $p$ casillas, en la que un tramposo puede pintar de rojo **como mucho $d$**. Sin saber cuáles pintó, sabemos que un dardo al azar cae en rojo con probabilidad $\le d/p$. Si pintó menos casillas, la probabilidad es menor. Eso pasará en (b). Si pintó todas las que podía, se alcanza la cota. Eso lo construiremos en (c).

Aquí $p = 17$ y los dos lados tienen grado a lo sumo $d = 3$, así que la cota es $3/17 \approx 0{,}176$.

Dos letras pequeñas que aparecerán más adelante:

- El teorema pide $D \ne 0$ **en el cuerpo donde se evalúa**. Un error que desaparece módulo $p$ es invisible (final de (c)).
- La cota solo dice algo si $d < p$: $x^{17} - x$ se anula en todo $\mathbb Z_{17}$ (Fermat) sin ser el polinomio cero.

### 1.5 Amplificación: repetir con monedas nuevas

Si una ronda falla con probabilidad $\le \varepsilon$ y se hacen $k$ rondas **independientes**, cada una con su propio $r$, el algoritmo solo se equivoca si fallan todas:

$$
\Pr[\text{las } k \text{ fallan}] \le \varepsilon^k ,
\qquad\text{así que basta}\qquad
k \ge \frac{\log(1/\delta)}{\log(1/\varepsilon)}
\ \text{ para un error } \le \delta .
$$

La palabra que sostiene ese producto es **independientes**. En (d) veremos qué pasa si se reutiliza la moneda.

## 2. (a) La ronda con $r = 4$

Es una ronda del algoritmo de 1.1 en la que la moneda ya viene dada. Evalúo los tres polinomios con Horner (1.3), reduciendo módulo 17 en cada paso. Los coeficientes van de mayor a menor grado:

| polinomio | coeficientes | pasos de Horner en $r = 4$ (mód 17) | valor |
|---|---|---|---|
| $A$ | $3,\ 2,\ 1$ | $3 \to 3\cdot4+2 = 14 \to 14\cdot4+1 = 57 \equiv 6$ | $6$ |
| $B$ | $5,\ 4$ | $5 \to 5\cdot4+4 = 24 \equiv 7$ | $7$ |
| $C$ | $15,\ 23,\ 10,\ 6$ | $15 \to 83 \equiv 15 \to 70 \equiv 2 \to 2\cdot4+6 = 14$ | $14$ |

Así que $A(4)\,B(4) = 6 \cdot 7 = 42 \equiv 8$, mientras que $C(4) = 14$. Si se evaluara sin reducir, $C(4) = 6 + 40 + 368 + 960 = 1374 \equiv 14$, el mismo resultado pero con números mucho mayores. Con Horner módulo 17 nunca aparece nada por encima de 83.

$8 \ne 14$: la comprobación dice **"no"**, y $r = 4$ es un testigo de que la afirmación es falsa. No hace falta nada más: el "no" de un error de un lado nunca se equivoca. Si la afirmación fuera verdadera, *ningún* $r$ podría separar los dos lados.

Por curiosidad, el producto verdadero es

$$
A(x)B(x) = 4 + 13x + 22x^2 + 15x^3 ,
$$

que difiere de la afirmación en tres coeficientes; pero la comprobación no lo necesitó.

## 3. (b) Todos los $r$ que dicen "sí"

En (a) encontramos un $r$ que descubre el error. Ahora la pregunta es la contraria: ¿cuántos de los 17 valores **no** lo descubren? Por 1.4, son exactamente las raíces de la diferencia $D = C - AB$. Para *analizar* el algoritmo sí calculamos el producto verdadero, aunque el algoritmo nunca lo hace:

| | $x^0$ | $x^1$ | $x^2$ | $x^3$ |
|---|---|---|---|---|
| $C$ (afirmado) | 6 | 10 | 23 | 15 |
| $AB$ (verdadero) | 4 | $5 + 8 = 13$ | $10 + 12 = 22$ | 15 |
| $D = C - AB$ | **2** | **−3** | **1** | **0** |

$$
D(x) = x^2 - 3x + 2 = (x - 1)(x - 2).
$$

En $\mathbb Z_{17}$, que es un cuerpo (1.2), un producto vale cero solo si un factor vale cero, así que las raíces son $r = 1$ y $r = 2$, y ninguna otra. Se puede comprobar directamente: en $r = 1$, $A(1)B(1) = 6 \cdot 9 = 54 \equiv 3$ y $C(1) = 54 \equiv 3$; en $r = 2$, $A(2) = 17 \equiv 0$ y $C(2) = 238 = 14 \cdot 17 \equiv 0$. Los dos dicen "sí", y los dos se equivocan.

![Ilustración](svgviewer-raices-z17.png)

$$
\Pr[\text{"sí"}] = \frac{2}{17} \approx 0{,}118 \;<\; \frac{d}{p} = \frac{3}{17} \approx 0{,}176 .
$$

**Por qué no se alcanza la cota.** La cota $d/p$ cuenta las raíces que **podría** tener la diferencia de dos polinomios de grado a lo sumo 3. Aquí los términos $15x^3$ coinciden, la diferencia tiene grado 2 y solo puede tener 2 raíces. En la imagen de la diana, el tramposo podía pintar tres casillas y solo pintó dos. En general, la probabilidad de un "sí" falso es (número de raíces distintas de $D$ en $\mathbb Z_p$)$/p$, que está acotada por $\deg D / p \le d/p$.

## 4. (c) El polinomio falso más difícil de atrapar

Ahora hacemos de tramposo. Para pasar con la mayor probabilidad, $D = C' - AB$ tiene que tener **tantas raíces distintas como permita su grado**. Como $C'$ tiene grado 3, $D$ tiene grado a lo sumo 3 y, por el teorema de 1.4, a lo sumo 3 raíces: el techo es $3/17$.

El truco es **construir primero la diferencia y despejar después**. Elijo $D$ con las tres raíces que quiera, por ejemplo $1, 2, 3$, y tomo $C' = AB + D$. Así $C'$ coincide con el producto exactamente donde $D$ se anula:

$$
C'(x) = A(x)B(x) + (x-1)(x-2)(x-3) = (4 + 13x + 22x^2 + 15x^3) + (x^3 - 6x^2 + 11x - 6),
$$

$$
\boxed{\;C'(x) = -2 + 24x + 16x^2 + 16x^3\;}
$$

Comprobaciones:

- **Grado 3**, también módulo 17: el coeficiente principal es $16 \not\equiv 0$.
- **Distinto del producto en $\mathbb Z_{17}$**: la diferencia $(x-1)(x-2)(x-3)$ no es el polinomio cero módulo 17 (su coeficiente principal es 1).
- **Pasa con probabilidad $3/17$**: dice "sí" justo en $r \in \{1, 2, 3\}$.

Así que **sí, la cota se alcanza**, y no se puede pasar de ella: cualquier $C'$ de grado 3 distinto de $AB$ en $\mathbb Z_{17}$ da una diferencia no nula de grado a lo sumo 3, con a lo sumo 3 raíces. La cota $d/p$ no es una estimación pesimista de más: es **la mejor posible**. Igual que en Freivalds, donde la cota $1/2$ se alcanza con una sola entrada mala, aquí se alcanza eligiendo a propósito las raíces de la diferencia.

Hay dos detalles fáciles de pasar por alto al construir $C'$:

- **Las raíces tienen que ser distintas.** $D = (x-1)^2(x-2)$ tiene grado 3 pero solo dos raíces distintas, así que pasa con $2/17$.
- **No hay que romper el grado.** Con $D = c\,(x-1)(x-2)(x-3)$, el coeficiente principal de $C'$ es $15 + c$. Con $c = 2$ vale $17 \equiv 0$, y $C'$ queda de grado 2.

**Lo que la comprobación módulo 17 no ve nunca.** La afirmación es sobre polinomios con coeficientes **enteros**, y la comprobación solo mira restos módulo 17. Si $C - AB$ tiene **todos** sus coeficientes múltiplos de 17, entonces $C \equiv AB$ en $\mathbb Z_{17}[x]$ y la ronda dice "sí" para los 17 valores de $r$, aunque la afirmación sea falsa en los enteros. Por ejemplo

$$
21 + 13x + 22x^2 + 15x^3 \quad(\text{el } 4 \text{ cambiado por } 4 + 17), \qquad 4 + 30x + 22x^2 + 32x^3 .
$$

Por ejemplo, con el primero y $r = 4$, Horner da $15 \to 82 \equiv 14 \to 69 \equiv 1 \to 25 \equiv 8$, justo el $A(4)B(4) = 8$ de (a). Esos errores no tienen testigo en $\mathbb Z_{17}$: el teorema de las raíces exige $D \ne 0$ **en el cuerpo donde se evalúa**. Es la misma advertencia que hace la NTT: calcula cada coeficiente módulo $p$ sin error, y da el número entero solo si los coeficientes caben en $[0, p)$. Para comprobar la afirmación sobre los enteros hay que tomar $p$ mayor que el doble del mayor coeficiente en valor absoluto que pueda aparecer en $C - AB$, o sortear también el primo.

(Si el grado no estuviera acotado por 3 habría otra trampa: $x^{17} - x$ se anula en los 17 elementos de $\mathbb Z_{17}$ sin ser el polinomio cero. La cota $d/p$ solo dice algo cuando $d < p$.)

## 5. (d) Cuántas rondas

Una ronda puede equivocarse hasta un $17{,}6\,\%$ de las veces, demasiado para fiarse. El remedio natural es la amplificación de 1.5: repetir.

**Qué probabilidad por ronda.** El enunciado dice "según la cota", así que se usa $\varepsilon = d/p = 3/17$ y no el $2/17$ de (b). No es un detalle: **el algoritmo no sabe qué afirmación tiene delante**, y su garantía tiene que valer también contra el tramposo de (c), que pasa con $3/17$. Las garantías se dan siempre para el peor caso.

**Con monedas nuevas.** Cada ronda sortea su propio $r$, independiente de los anteriores. El algoritmo solo se equivoca si **todas** las rondas dicen "sí" a una afirmación falsa, porque basta un "no" para atraparla. La probabilidad de que $k$ rondas fallen es el producto:

$$
\Pr[\text{las } k \text{ dicen sí}] \le \Big(\frac{3}{17}\Big)^k \le 10^{-6}
\iff \Big(\frac{17}{3}\Big)^k \ge 10^{6}
\iff k \ge \frac{6}{\log_{10}(17/3)} = \frac{6}{0{,}7533} \approx 7{,}97 .
$$

El paso intermedio invierte los dos lados para trabajar con una base mayor que 1. Si se despeja directamente, $\log(3/17)$ es negativo y al dividir entre él la desigualdad cambia de sentido, un error fácil de cometer.

Como $k$ es entero, se redondea hacia arriba: hacen falta **$k = 8$ rondas**. $(3/17)^8 \approx 9{,}4 \cdot 10^{-7}$, mientras que con 7 rondas queda $\approx 5{,}3 \cdot 10^{-6}$. Cuestan $8$ evaluaciones de cada lado, $O(8d)$ operaciones: el error baja exponencialmente y el coste solo crece linealmente con $k$.

**Con el mismo $r$ en todas.** Las $k$ rondas repiten exactamente la misma cuenta, con los mismos polinomios y el mismo $r$. Si la primera dice "sí", lo dicen todas. Los eventos "la ronda $t$ dice sí" son **el mismo evento**, y

$$
\Pr[\text{las } k \text{ dicen sí}] = \Pr[\text{la primera dice sí}] \le \frac{3}{17}
$$

para todo $k$: con 8 rondas o con mil, el error se queda en $3/17$ para $C'$ (y en $2/17$ para la afirmación del enunciado). El producto de probabilidades necesita la palabra **independientes**, y reutilizar la moneda la rompe. Es como dar a revisar un examen a ocho correctores y entregarles ocho fotocopias de la misma corrección: se obtiene una sola opinión repetida ocho veces. Es el error plantado de Freivalds con polinomios.

**Una observación propia de los polinomios.** Si en lugar de monedas independientes se eligen 4 puntos **distintos**, la comprobación deja de equivocarse: un polinomio no nulo de grado a lo sumo 3 no puede anularse en 4 puntos distintos, que es el mismo argumento de la unicidad del interpolante ($d + 1$ puntos determinan el polinomio). Con $d + 1 = 4$ evaluaciones la respuesta es determinista.

¿Por qué no hacerlo siempre así? Por el coste. Cada evaluación con Horner cuesta $O(d)$, y la versión determinista necesita $d + 1$ de ellas: $(d+1) \cdot O(d) = O(d^2)$, lo mismo que multiplicar con el algoritmo escolar, que era justo lo que se quería evitar. La versión aleatoria hace un número de rondas $k$ que **no depende de $d$**, sino solo del error que se tolere: $k = \lceil \log(1/\delta) / \log(p/d) \rceil$. Su coste es $O(k\,d)$, lineal en $d$. Con $d = 10^6$, un primo $p \approx 10^{9}$ y $\delta = 10^{-6}$, basta con $k = 2$ rondas: unos $4 \cdot 10^6$ pasos de Horner contra unos $10^{12}$ de la versión determinista.

---

## 6. Casos de prueba

Compruebo cada número de las secciones anteriores: la ronda en $r = 4$, las raíces de $D$, que $C'$ pasa en exactamente 3 puntos y que **ningún** polinomio de grado 3 distinto de $AB$ pasa en más; las afirmaciones invisibles módulo 17; y, midiendo, el efecto de las monedas nuevas contra el mismo $r$.

```python
import itertools, random

P = 17

def evaluar(c, r, p=P):
    """Horner: c[0] + c[1] r + c[2] r^2 + ... módulo p."""
    v = 0
    for coef in reversed(c):
        v = (v * r + coef) % p
    return v

def producto(a, b):                     # el escolar, sobre los enteros
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c

def ronda(a, b, c, r, p=P):
    return evaluar(a, r, p) * evaluar(b, r, p) % p == evaluar(c, r, p)

A, B = [1, 2, 3], [4, 5]
C = [6, 10, 23, 15]                     # la afirmación
AB = producto(A, B)
print("producto verdadero:", AB)

# (a) r = 4
print(f"(a) r = 4: A(4)B(4) = {evaluar(A, 4) * evaluar(B, 4) % P},  C(4) = {evaluar(C, 4)}"
      f"  -> {'sí' if ronda(A, B, C, 4) else 'no'}")
assert not ronda(A, B, C, 4)

# (b) todos los r que dicen sí
si = [r for r in range(P) if ronda(A, B, C, r)]
print(f"(b) dicen sí: {si}  fracción {len(si)}/{P} = {len(si) / P:.3f}   cota d/p = 3/17 = {3 / P:.3f}")
assert si == [1, 2]

# (c) C' = AB + (x-1)(x-2)(x-3)
D3 = producto(producto([-1, 1], [-2, 1]), [-3, 1])
Cp = [x + y for x, y in zip(AB, D3)]
si_p = [r for r in range(P) if ronda(A, B, Cp, r)]
print(f"(c) C' = {Cp}: dicen sí {si_p}  fracción {len(si_p)}/{P}")
assert Cp[3] % P != 0 and any((x - y) % P for x, y in zip(Cp, AB)) and si_p == [1, 2, 3]

# nadie pasa de 3/17: todos los C' de grado 3 en Z_17 distintos de AB
peor, cuantos = 0, 0
ab = [x % P for x in AB]
for cp in itertools.product(range(P), repeat=4):
    if cp[3] == 0 or list(cp) == ab:
        continue
    pasa = sum(ronda(A, B, cp, r) for r in range(P))
    peor = max(peor, pasa)
    cuantos += pasa == 3
print(f"    entre los {16 * P ** 3 - 1} polinomios de grado 3 distintos de AB: "
      f"el que más pasa lo hace en {peor} de 17 ({cuantos} alcanzan la cota)")
assert peor == 3

# afirmaciones falsas en Z que módulo 17 no se ven nunca
for falsa in ([21, 13, 22, 15], [4, 30, 22, 32]):
    assert falsa != AB and all(ronda(A, B, falsa, r) for r in range(P))
print("    [21, 13, 22, 15] y [4, 30, 22, 32] son falsas en Z y pasan los 17 r")
assert all(evaluar([0, -1] + [0] * 15 + [1], r) == 0 for r in range(P))   # x^17 - x
print("    x^17 - x se anula en todo Z_17 (grado 17 >= p)")

# (d) rondas
k = 1
while (3 / P) ** k > 1e-6:
    k += 1
print(f"(d) rondas para error <= 1e-6: k = {k}   (3/17)^{k - 1} = {(3 / P) ** (k - 1):.2e},"
      f"  (3/17)^{k} = {(3 / P) ** k:.2e}")
assert k == 8

random.seed(1)
T = 200_000
def pasa_k(c, k, misma_moneda):
    if misma_moneda:
        r = random.randrange(P)
        return all(ronda(A, B, c, r) for _ in range(k))
    return all(ronda(A, B, c, random.randrange(P)) for _ in range(k))

print(f"\n{'k':>3} {'monedas nuevas':>15} {'(3/17)^k':>10} {'mismo r':>9}")
for k in [1, 2, 3, 4]:
    nuevas = sum(pasa_k(Cp, k, False) for _ in range(T)) / T
    misma = sum(pasa_k(Cp, k, True) for _ in range(T)) / T
    print(f"{k:3} {nuevas:15.5f} {(3 / P) ** k:10.5f} {misma:9.4f}")

# 4 puntos distintos: determinista para grado <= 3
fallos = 0
for cp in itertools.product(range(P), repeat=4):
    if list(cp) != ab and all(ronda(A, B, cp, r) for r in (0, 1, 2, 3)):
        fallos += 1
print(f"\ncon los 4 puntos distintos 0, 1, 2, 3: {fallos} polinomios de grado <= 3 falsos pasan")
assert fallos == 0
```

### Salida

```text
producto verdadero: [4, 13, 22, 15]
(a) r = 4: A(4)B(4) = 8,  C(4) = 14  -> no
(b) dicen sí: [1, 2]  fracción 2/17 = 0.118   cota d/p = 3/17 = 0.176
(c) C' = [-2, 24, 16, 16]: dicen sí [1, 2, 3]  fracción 3/17
    entre los 78607 polinomios de grado 3 distintos de AB: el que más pasa lo hace en 3 de 17 (10200 alcanzan la cota)
    [21, 13, 22, 15] y [4, 30, 22, 32] son falsas en Z y pasan los 17 r
    x^17 - x se anula en todo Z_17 (grado 17 >= p)
(d) rondas para error <= 1e-6: k = 8   (3/17)^7 = 5.33e-06,  (3/17)^8 = 9.41e-07

  k  monedas nuevas   (3/17)^k   mismo r
  1         0.17621    0.17647    0.1772
  2         0.03134    0.03114    0.1760
  3         0.00528    0.00550    0.1766
  4         0.00099    0.00097    0.1767

con los 4 puntos distintos 0, 1, 2, 3: 0 polinomios de grado <= 3 falsos pasan
```

El conteo de (c) recorre los $16 \cdot 17^3$ polinomios de grado exactamente 3 en $\mathbb Z_{17}$: ninguno pasa en más de 3 puntos. Los que alcanzan la cota son $\binom{17}{3}\cdot 15 = 10\,200$: la diferencia tiene que ser $D = c\,(x-r_1)(x-r_2)(x-r_3)$ con tres raíces distintas, y de los 16 valores de $c \ne 0$ hay que quitar $c = 2$, que anula el coeficiente principal $15 + c$ de $C'$ y lo deja de grado 2.

La tabla de (d) muestra las dos curvas: con monedas nuevas la fracción medida sigue a $(3/17)^k$, porque $C'$ es una entrada donde la cota se alcanza; con el mismo $r$ se queda en $3/17 \approx 0{,}176$ con cualquier $k$.

## 7. Conclusión

| pregunta | respuesta |
|---|---|
| (a) $r = 4$ | $A(4)B(4) = 8$, $C(4) = 14$: "no", y $r = 4$ es un testigo |
| (b) $r$ que dicen "sí" | $\{1, 2\}$, fracción $2/17 < d/p = 3/17$, porque la diferencia tiene grado 2 |
| (c) el falso más difícil | $C' = AB + (x-1)(x-2)(x-3) = -2 + 24x + 16x^2 + 16x^3$, pasa con $3/17$: alcanza la cota |
| (c) invisibles módulo 17 | toda $C$ con $C - AB$ de coeficientes múltiplos de 17 |
| (d) monedas nuevas | $k = 8$ rondas, error $\le (3/17)^8 \approx 9{,}4\cdot 10^{-7}$ |
| (d) mismo $r$ | el error se queda en $3/17$ con cualquier $k$ |

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
