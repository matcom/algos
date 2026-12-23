# Conferencia 1: qué significa que un algoritmo es eficiente — Soluciones de los ejercicios

Diseño y Análisis de Algoritmos · Ciencia de la Computación · MatCom · 2026

> Las soluciones usan solo las definiciones y resultados de la propia conferencia. Las comprobaciones numéricas (ejercicios 4, 6 y 7) están hechas con el código del apéndice, que también se entrega como `verificacion.py`. Las figuras están en `img/`.
>
> Notación: $\log$ es $\log_2$ salvo que se indique otra cosa (la base no importa dentro de $O$, $\Omega$, $\Theta$).

---

## Ejercicio 1

**Enunciado.** Demuestra con la definición, dando $c$ y $n_0$, que $3n^2+10n\log_2 n+7\in\Theta(n^2)$.

**Solución.** Sea $f(n)=3n^2+10n\log_2 n+7$. Para $n\ge1$, todos los términos son no negativos.

- **Cota inferior** ($\Omega$): $f(n)\ge 3n^2$. Basta $c_1=3$ y $n_0=1$.
- **Cota superior** ($O$): para $n\ge 1$ se cumple $\log_2 n\le n$ y $7\le 7n^2$. Entonces
  $$f(n)\le 3n^2+10n\cdot n+7n^2=20n^2.$$
  Basta $c_2=20$ y $n_0=1$.

Así, para todo $n\ge1$: $3n^2\le f(n)\le 20n^2$. Por tanto $f\in\Omega(n^2)\cap O(n^2)=\Theta(n^2)$. ∎

---

## Ejercicio 2

**Enunciado.** Decide si cada afirmación es verdadera o falsa y demuéstralo: $2^{n+1}\in O(2^n)$; $2^{2n}\in O(2^n)$; $\log_2(n!)\in\Theta(n\log n)$; $n^{\log_2 n}\in O(2^n)$.

### (a) $2^{n+1}\in O(2^n)$ — **Verdadera**

$2^{n+1}=2\cdot 2^n$, luego $c=2$ y $n_0=0$.

### (b) $2^{2n}\in O(2^n)$ — **Falsa**

Supongamos que existen $c>0$ y $n_0$ tales que $4^n\le c\,2^n$ para todo $n\ge n_0$. Dividiendo por $2^n>0$ queda $2^n\le c$ para todo $n\ge n_0$, lo cual es imposible porque $2^n\to\infty$. Es el caso general del error 3 de la sección 5: la base de una exponencial sí importa. ∎

### (c) $\log_2(n!)\in\Theta(n\log n)$ — **Verdadera**

- **Cota superior.** $n!=\prod_{k=1}^n k\le n^n$, luego $\log_2 n!\le n\log_2 n$ para $n\ge1$ ($c_2=1$).
- **Cota inferior.** Los factores $\lceil n/2\rceil,\dots,n$ son $\lfloor n/2\rfloor+1\ge n/2$ factores y cada uno es $\ge n/2$. Para $n\ge2$ se tiene $n/2\ge 1$, así que elevar a un exponente mayor no reduce el valor:
  $$n!\ \ge\ \Big(\frac n2\Big)^{\lfloor n/2\rfloor+1}\ \ge\ \Big(\frac n2\Big)^{n/2}.$$
  Tomando $\log_2$: $\log_2 n!\ge \frac n2(\log_2 n-1)$. Si $n\ge 4$, entonces $\log_2 n\ge 2$, de donde $\log_2 n-1\ge \tfrac12\log_2 n$ y
  $$\log_2 n!\ \ge\ \tfrac14\,n\log_2 n.$$

Con $c_1=\tfrac14$, $c_2=1$ y $n_0=4$ se obtiene $\Theta(n\log n)$. ∎

### (d) $n^{\log_2 n}\in O(2^n)$ — **Verdadera**

Como $n=2^{\log_2 n}$, se tiene $n^{\log_2 n}=2^{(\log_2 n)^2}$. Basta probar $(\log_2 n)^2\le n$ para $n\ge16$, porque entonces $n^{\log_2 n}\le 2^n$ con $c=1$.

Sea $g(n)=n-(\log_2 n)^2$. En $n=16$: $g(16)=16-4^2=0$. Además
$$g'(n)=1-\frac{2\log_2 n}{n\ln 2}.$$
El cociente $\log n/n$ es decreciente para $n>e$, y en $n=16$ vale $\frac{2\cdot 4}{16\ln 2}\approx 0.72<1$, así que $g'(n)>0$ para $n\ge16$. Luego $g$ es creciente desde $g(16)=0$, y $g(n)\ge 0$ para todo $n\ge 16$.

(También se sigue de la jerarquía de la sección 5: $(\log n)^2\in o(n)$. En realidad $n^{\log n}\in o(2^n)$.) ∎

---

## Ejercicio 3

**Enunciado.** Da dos funciones $f$ y $g$ tales que $f\notin O(g)$ y $g\notin O(f)$.

**Solución.** Definimos
$$f(n)=\begin{cases}n & n\text{ par}\\ 1 & n\text{ impar}\end{cases}\qquad\qquad g(n)=\begin{cases}1 & n\text{ par}\\ n & n\text{ impar.}\end{cases}$$

- **$f\notin O(g)$.** Si existieran $c,n_0$ con $f(n)\le c\,g(n)$ para todo $n\ge n_0$, tomamos $n$ par con $n\ge\max(n_0,\,c+1)$. Entonces $f(n)=n>c=c\,g(n)$: contradicción.
- **$g\notin O(f)$.** Simétrico: tomamos $n$ impar con $n\ge\max(n_0,\,c+1)$, y $g(n)=n>c=c\,f(n)$.

**Observación.** El orden asintótico "$\le$" no es total. Cuando existe $\lim f(n)/g(n)$ siempre se pueden comparar, pero aquí el cociente oscila entre $n$ y $1/n$ y el límite no existe. ∎

---

## Ejercicio 4

**Enunciado.** Una computadora 100 veces más rápida, ¿cuánto aumenta el tamaño de entrada que resuelve en una hora un algoritmo de costo $n\log_2 n$? Estima el factor y compruébalo modificando el programa de la sección 7.

### Estimación

Sea $n$ el tamaño actual y $n'=f\,n$ el nuevo. Con presupuesto $100B$ debe cumplirse $n'\log n'=100\,n\log n$, es decir
$$f\,(\log n+\log f)=100\log n\ \Longrightarrow\ f=\frac{100}{1+\dfrac{\log_2 f}{\log_2 n}}.$$

Para $n=9.86\cdot10^{10}$ (valor de la tabla de la sección 7), $\log_2 n\approx 36.5$. Iterando desde $f=100$ se converge a $f\approx 85$. El factor es menor que 100 pero cercano: $n\log n$ es *casi* lineal. Cuando $n\to\infty$, $\log f/\log n\to0$ y $f\to100$, pero muy despacio.

### Comprobación (programa de la sección 7 con $k=100$)

| | $n$ máximo en una hora | factor |
|---|---|---|
| computadora actual | $9.86\cdot 10^{10}$ | 1 |
| 100× más rápida | $8.39\cdot 10^{12}$ | **85.07** |

La iteración de punto fijo da $85.0678$, que coincide con el programa. También coincide con la tabla de la conferencia: para $10\times$ el factor es $9.19$ y para $1000\times$ es $791.4$. Para otros costos, el factor con $100\times$ es: $n\to100$, $n^2\to10$, $n^3\to100^{1/3}\approx4.64$.

![Factor de aumento de n según el factor de velocidad](img/ej4_factor.png)

*Figura 1.* En escala log-log, $n$ y $n\log n$ casi se superponen (pendiente 1). $n^2$ y $n^3$ tienen pendiente $1/2$ y $1/3$. Para $2^n$, mil veces más velocidad solo pasa de $n=41$ a $n=51$ (la $\times$ al pie).

---

## Ejercicio 5

**Enunciado.** Demuestra que un algoritmo que corre $T(n)$ pasos en el modelo RAM usa $O(T(n))$ celdas de memoria además de la entrada.

**Convención** (sección 4). La memoria es el número de celdas *distintas* que el algoritmo usa (lee o escribe), sin contar las celdas de la entrada. Se cuentan celdas tocadas, no la dirección más alta: de lo contrario una sola instrucción que escriba en la celda $10^9$ ya "usaría" $10^9$ celdas.

**Demostración.**

1. Cada instrucción del modelo RAM toca un número acotado de celdas. Una aritmética o una comparación tiene a lo sumo dos operandos y un destino. Con direccionamiento indirecto, cada uno de ellos añade su celda puntero. Hay entonces una constante $k$ del conjunto de instrucciones (por ejemplo $k=6$) tal que cada instrucción toca a lo sumo $k$ celdas. Los saltos tocan 0.
2. Un algoritmo que ejecuta $T(n)$ instrucciones toca a lo sumo $k\,T(n)$ celdas distintas, porque la unión de $T(n)$ conjuntos de tamaño $\le k$ tiene tamaño $\le k\,T(n)$.
3. Las celdas que usa además de la entrada forman un subconjunto de las tocadas, así que son a lo sumo $k\,T(n)=O(T(n))$. ∎

**Nota.** El recíproco es falso (sección 6): la LCS usa $\Theta(n^2)$ celdas, pero hay formas de resolverla con $O(n)$ de memoria.

---

## Ejercicio 6

**Enunciado.** El algoritmo `fibonacci(n)` calcula $F_n$ con $n$ sumas. Sabiendo que $F_n$ tiene $\Theta(n)$ bits, calcula su costo en operaciones de bits. Después exprésalo en función del tamaño de la entrada $b=\lfloor\log_2 n\rfloor+1$. ¿Es polinomial?

```python
def fibonacci(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

### Cota para los bits de $F_i$

Con $F_1=F_2=1$ y $\varphi=\frac{1+\sqrt5}{2}$ se prueba por inducción que
$$\varphi^{\,i-2}\ \le\ F_i\ \le\ 2^{\,i-1}.$$

- Inferior: $F_i=F_{i-1}+F_{i-2}\ge \varphi^{i-3}+\varphi^{i-4}=\varphi^{i-4}(\varphi+1)=\varphi^{i-2}$, usando $\varphi^2=\varphi+1$. Los casos base $F_1=1\ge\varphi^{-1}$ y $F_2=1\ge\varphi^0$ son ciertos.
- Superior: $F_i\le 2F_{i-1}\le 2^{i-1}$.

Por tanto $0.69\,(i-2)\le \log_2\varphi\,(i-2)\le \text{bits}(F_i)\le i$, es decir, $\text{bits}(F_i)=\Theta(i)$.

### Costo en operaciones de bits

En la iteración $i$ se suma $F_{i-1}+F_i$, dos números de $\Theta(i)$ bits. Por la tabla de la sección 9, la suma cuesta $\Theta(i)$ operaciones de bits, y el intercambio de variables cuesta a lo sumo lo mismo. Entonces
$$T(n)=\sum_{i=1}^{n}\Theta(i)=\Theta\!\Big(\frac{n(n+1)}{2}\Big)=\Theta(n^2).$$

Más fino: $T(n)/n^2\to\tfrac12\log_2\varphi\approx 0.3471$. El programa del apéndice da $0.3442,\ 0.3468,\ 0.3471$ para $n=10^2,10^3,10^4$.

### En función del tamaño de la entrada

Como $b=\lfloor\log_2 n\rfloor+1$, se tiene $2^{b-1}\le n<2^{b}$, luego
$$T=\Theta(n^2)=\Theta(4^{b})=2^{\Theta(b)}.$$

**No es polinomial en $b$**: es exponencial en el tamaño de la entrada, aunque sea polinomial en el valor $n$ (es pseudopolinomial, sección 8).

### Observaciones

- En el modelo RAM con costo unitario saldrían $\Theta(n)$ operaciones, lo que parecería lineal. Es el mismo error de la sección 9: los números crecen y no caben en una palabra.
- Aquí la causa es el tamaño de la **salida**: $F_n$ tiene $\Theta(n)=\Theta(2^b)$ bits, así que cualquier algoritmo necesita $\Omega(2^b)$ solo para escribirla. Ninguna mejora lo vuelve polinomial en $b$. ∎

---

## Ejercicio 7

**Enunciado.** Diseña una máquina de Turing de una cinta que sume 1 a un número escrito en binario, con el cabezal empezando en el bit menos significativo (LSB) y volviendo a él al terminar. ¿Cuántos pasos da en el peor caso? Si se aplica $m$ veces seguidas empezando desde 0, ¿cuántos pasos da en total?

### Diseño

Alfabeto $\{0,1,\_\}$ con $\_$ = blanco. El bit más significativo está a la izquierda, y el cabezal empieza sobre el LSB. Estados: $q_0$ (propagar el acarreo), $q_r$ (volver a la derecha), $q_f$ (final, el cabezal está sobre el LSB).

| estado | lee | escribe | mueve | siguiente |
|---|---|---|---|---|
| $q_0$ | 1 | 0 | L | $q_0$ |
| $q_0$ | 0 | 1 | R | $q_r$ |
| $q_0$ | $\_$ | 1 | R | $q_r$ |
| $q_r$ | 0 | 0 | R | $q_r$ |
| $q_r$ | 1 | 1 | R | $q_r$ |
| $q_r$ | $\_$ | $\_$ | L | $q_f$ |

### Correctitud

En $q_0$ los 1 del final se cambian por 0 propagando el acarreo hacia la izquierda. El primer 0 (o el blanco a la izquierda del MSB, si todos eran 1) pasa a 1 y el acarreo se absorbe: eso es sumar 1. Después $q_r$ camina a la derecha hasta el blanco que sigue al LSB, y el último paso retrocede una celda, de modo que el cabezal termina sobre el LSB.

### Pasos de un incremento

Sea $t$ el número de unos al final del número (bits 1 consecutivos que terminan en el LSB). Contamos un paso por cada aplicación de la función de transición:

- $t$ pasos de acarreo ($1\to0$, a la izquierda),
- $1$ paso que escribe el 1 y se mueve a la derecha,
- $t$ pasos de vuelta, por las $t$ celdas ya recorridas,
- $1$ paso en el blanco, que retrocede.

Total: $\boxed{2t+2}$ pasos. Con $t=0$ (el LSB es 0) son 2 pasos.

### Peor caso

Para un número de $b$ bits, $t\le b$, y se alcanza con $1^b$ (el valor $2^b-1$). El peor caso es $\boxed{2b+2}$ pasos, que en función del valor $v$ es $\Theta(\log v)$.

### $m$ incrementos desde 0

Al pasar de $v$ a $v+1$, el número de unos finales de $v$ es $t(v)=\nu_2(v+1)$, el exponente de 2 en $v+1$. Entonces
$$T_{\text{total}}(m)=\sum_{v=0}^{m-1}\big(2\nu_2(v+1)+2\big)=2m+2\sum_{j=1}^{m}\nu_2(j)=2m+2\,\nu_2(m!).$$

Por la fórmula de Legendre, $\nu_2(m!)=m-s_2(m)$, donde $s_2(m)$ es el número de unos de $m$ en binario. Por tanto
$$\boxed{T_{\text{total}}(m)=4m-2\,s_2(m)}$$

Como $1\le s_2(m)\le\log_2 m+1$, se tiene $4m-2\log_2 m-2\le T_{\text{total}}(m)<4m$, es decir, $\Theta(m)$.

**Interpretación.** La cota ingenua "$m$ incrementos $\times$ peor caso $\approx 2\log_2 m$" daría $O(m\log m)$, que no es ajustada. El costo **amortizado** por incremento es menor que 4 pasos, aunque un incremento aislado pueda costar $\Theta(\log m)$. Esto es lo que retoma la conferencia 4.

![Costo total de m incrementos](img/ej7_total.png)

*Figura 2.* El total simulado coincide con $4m-2s_2(m)$ y crece linealmente, muy por debajo de la cota ingenua.

### Comprobación

Se simuló la máquina para todas las entradas de hasta 12 bits: incrementa correctamente, usa exactamente $2t+2$ pasos y el cabezal vuelve al LSB. Los totales coinciden con la fórmula:

| $m$ | 1 | 2 | 3 | 4 | 7 | 8 | 100 | 1000 | 1023 | 1024 |
|---|---|---|---|---|---|---|---|---|---|---|
| total simulado $=4m-2s_2(m)$ | 2 | 6 | 8 | 14 | 22 | 30 | 394 | 3988 | 4072 | 4094 |

---

## Apéndice: código de verificación

Es el contenido de `verificacion.py`. Cubre el ejercicio 4 (variante de la sección 7 con $k=1,10,100,1000$ y el punto fijo), el ejercicio 6 (bits de $F_n$ y costo de las sumas) y el ejercicio 7 (simulador de la máquina de Turing).

```python
import math

# ---------- Ej 4: programa de la sección 7 con k = 1, 100 ----------
def mayor_n(costo, presupuesto):
    alto = 2
    while costo(alto) <= presupuesto:
        alto *= 2
    bajo = alto // 2
    while bajo + 1 < alto:
        medio = (bajo + alto) // 2
        if costo(medio) <= presupuesto:
            bajo = medio
        else:
            alto = medio
    return bajo

hora = 3600 * 10**9
c = lambda n: n * math.log2(n)
n1 = mayor_n(c, hora)
n100 = mayor_n(c, hora * 100)
print("n log n: actual", n1, " 100x", n100, " factor", n100 / n1)
for k in (10, 1000):
    print("  k =", k, "factor", mayor_n(c, hora * k) / n1)
# estimación por punto fijo f = 100/(1+log2 f / log2 n)
f = 100.0
for _ in range(20):
    f = 100 / (1 + math.log2(f) / math.log2(n1))
print("estimacion punto fijo f =", f)
# comparación con otros costos
for nombre, cc in {"n": lambda n: n, "n^2": lambda n: n**2, "n^3": lambda n: n**3}.items():
    a, b = mayor_n(cc, hora), mayor_n(cc, hora * 100)
    print(nombre, b / a)

# ---------- Ej 6: coste en bits de Fibonacci ----------
def fib_bits(n):
    a, b = 0, 1
    total = 0
    for _ in range(n):
        total += max(a.bit_length(), b.bit_length())   # coste de la suma ~ bits del mayor
        a, b = b, a + b
    return total, a.bit_length()
for n in (100, 1000, 10000):
    t, bl = fib_bits(n)
    print(f"n={n}: bits(F_n)={bl}  bits/n={bl/n:.4f}  suma bits={t}  t/n^2={t/n**2:.4f}")
print("log2(phi)=", math.log2((1+5**0.5)/2), " log2(phi)/2=", math.log2((1+5**0.5)/2)/2)

# ---------- Ej 7: simulador de la MT incrementadora ----------
delta = {
 ('q0','1'): ('q0','0','L'),
 ('q0','0'): ('qr','1','R'),
 ('q0','_'): ('qr','1','R'),
 ('qr','0'): ('qr','0','R'),
 ('qr','1'): ('qr','1','R'),
 ('qr','_'): ('qf','_','L'),
}
def run(tape_str):
    tape = {i: ch for i, ch in enumerate(tape_str)}   # índice 0 = MSB
    head = len(tape_str) - 1                          # empieza en LSB
    state, steps = 'q0', 0
    while state != 'qf':
        s = tape.get(head, '_')
        state, w, mv = delta[(state, s)]
        tape[head] = w
        head += 1 if mv == 'R' else -1
        steps += 1
    lo = min(tape); hi = max(tape)
    out = ''.join(tape.get(i, '_') for i in range(lo, hi + 1)).strip('_')
    # el cabezal debe terminar en el LSB (la última celda no blanca)
    last = max(i for i in tape if tape[i] != '_')
    return out, steps, head == last

# todas las entradas hasta 12 bits: pasos == 2t+2
ok = True
for v in range(0, 4096):
    s = bin(v)[2:]
    out, steps, back = run(s)
    t = len(s) - len(s.rstrip('1'))
    ok &= (out == bin(v + 1)[2:]) and (steps == 2 * t + 2) and back
print("TM correcta, pasos=2t+2, cabezal vuelve al LSB:", ok)
for b in (1, 5, 10):
    print("peor caso b =", b, "->", run('1' * b)[1], "pasos (2b+2 =", 2*b+2, ")")

# m incrementos desde 0
def total(m):
    v, tot = 0, 0
    s = '0'
    for _ in range(m):
        out, st, _ = run(s)
        tot += st
        s = out
    return tot
for m in (1, 2, 3, 4, 7, 8, 100, 1000, 1023, 1024):
    s2 = bin(m).count('1')
    print(f"m={m:5}: total={total(m):6}  4m-2*s2(m)={4*m-2*s2:6}")
```

**Salida obtenida:**

```text
n log n: actual 98574774544  100x 8385540898686  factor 85.06781717205973
  k = 10 factor 9.194202949441747
  k = 1000 factor 791.3657216934126
estimacion punto fijo f = 85.06781717127662
n 100.0
n^2 10.000002635232212
n^3 4.6415894558267
n=100: bits(F_n)=69  bits/n=0.6900  suma bits=3442  t/n^2=0.3442
n=1000: bits(F_n)=694  bits/n=0.6940  suma bits=346809  t/n^2=0.3468
n=10000: bits(F_n)=6942  bits/n=0.6942  suma bits=34708959  t/n^2=0.3471
log2(phi)= 0.6942419136306174  log2(phi)/2= 0.3471209568153087
TM correcta, pasos=2t+2, cabezal vuelve al LSB: True
peor caso b = 1 -> 4 pasos (2b+2 = 4 )
peor caso b = 5 -> 12 pasos (2b+2 = 12 )
peor caso b = 10 -> 22 pasos (2b+2 = 22 )
m=    1: total=     2  4m-2*s2(m)=     2
m=    2: total=     6  4m-2*s2(m)=     6
m=    3: total=     8  4m-2*s2(m)=     8
m=    4: total=    14  4m-2*s2(m)=    14
m=    7: total=    22  4m-2*s2(m)=    22
m=    8: total=    30  4m-2*s2(m)=    30
m=  100: total=   394  4m-2*s2(m)=   394
m= 1000: total=  3988  4m-2*s2(m)=  3988
m= 1023: total=  4072  4m-2*s2(m)=  4072
m= 1024: total=  4094  4m-2*s2(m)=  4094
```
