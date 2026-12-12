# Ejercicio 1: una computadora mil veces más rápida

## Enunciado

★ Una computadora mil veces más rápida. ¿Cuánto crece el tamaño de entrada que se
resuelve en una hora con un algoritmo $\Theta(n^2)$? ¿Y con uno $\Theta(n \log n)$?
Estima los dos factores. (C1)

## Respuesta corta

| Costo | Factor de crecimiento | ¿Depende del presupuesto? |
|:---|:---|:---|
| $c\,n^2$ | $\sqrt{1000} \approx 31{,}6$ | No |
| $c\,n \log_2 n$ | $\approx 791$ (una hora a $10^9$ op/s) | Sí: crece hacia 1000, despacio |

Para $n \log_2 n$ el factor $x$ queda siempre entre $1000L/(L + \log_2 1000)$ y $1000$,
donde $L = \log_2 n_0$ (proposición 2).

Mil veces más velocidad compra 31,6 veces más entrada al algoritmo cuadrático y casi mil
veces más al casi lineal. Mejorar el algoritmo rinde más que mejorar la máquina.

## Modelo

Trabajamos en el modelo RAM: el tiempo es el número de operaciones. La máquina original
hace $B$ operaciones en una hora. La nueva, mil veces más rápida, hace $1000B$.

**El tamaño que se resuelve en una hora.** Si un algoritmo hace $T(n)$ operaciones sobre
una entrada de tamaño $n$, con $T$ creciente, el mayor tamaño que resuelve con presupuesto
$P$ es

$$
N(P) = \max\{\, n \ge 1 : T(n) \le P \,\}.
$$

Escribimos $n_0 = N(B)$ para la máquina original y $n_1 = N(1000B)$ para la nueva. Lo que
pide el ejercicio es el **factor** $n_1 / n_0$.

**Qué costo suponemos.** La notación $\Theta$ esconde la constante, y, como se verá más
abajo, con solo $\Theta$ el factor no está determinado. Por eso respondemos primero para
costos exactos $T(n) = c\,n^2$ y $T(n) = c\,n \log_2 n$, con $c > 0$ cualquiera, y después
estudiamos qué queda cuando solo se sabe $\Theta$. En los cálculos tratamos $n$ como real.
Redondear $n_0$ y $n_1$ a enteros cambia el factor en $O(1/n_0)$, que con los tamaños de
aquí es despreciable (las pruebas del código lo comprueban con enteros exactos).

## Idea intuitiva

En escala log-log, un costo $c\,n^k$ es una recta de pendiente $k$. Multiplicar el
presupuesto por 1000 sube la recta horizontal del presupuesto en $\log 1000$, y para
alcanzarla el tamaño $n$ tiene que avanzar $\log 1000 / k$ hacia la derecha. **Cuanto más
empinada es la curva de costo, menos avanza $n$.**

![Costo contra tamaño en escala log-log. Las líneas grises son los presupuestos B (una hora a 10⁹ op/s) y 1000 B. Cada curva corta los dos presupuestos en n₀ y n₁, y el segmento grueso es cuánto avanza n.](codigo/figuras/ej01_presupuesto.svg)

La curva $n^2$ tiene pendiente 2, y $n$ avanza la mitad de $\log 1000$: un factor
$\sqrt{1000}$. La curva $n \log_2 n$ tiene pendiente apenas mayor que 1, y $n$ avanza casi
todo $\log 1000$: un factor algo menor que 1000. Ese "algo menor" es el factor
$\log_2 n$, que también crece cuando crece $n$, y por eso el resultado depende de dónde
estemos parados.

## Parte 1: costo $c\,n^2$

> **Proposición 1.** Si $T(n) = c\,n^2$, entonces $n_1 / n_0 = \sqrt{1000}$ para todo
> presupuesto $B$ y toda constante $c$.

*Demostración.* $n_0$ y $n_1$ son las soluciones de

$$
c\,n_0^2 = B, \qquad c\,n_1^2 = 1000B.
$$

Dividiendo la segunda ecuación entre la primera se cancelan $c$ y $B$:

$$
\left(\frac{n_1}{n_0}\right)^2 = 1000
\quad\Longrightarrow\quad
\frac{n_1}{n_0} = \sqrt{1000} \approx 31{,}62. \qquad \blacksquare
$$

**Con números.** A $10^9$ operaciones por segundo durante una hora,
$B = 3{,}6 \cdot 10^{12}$. Con $c = 1$:

$$
n_0 = \sqrt{3{,}6 \cdot 10^{12}} \approx 1{,}90 \cdot 10^6,
\qquad
n_1 = \sqrt{3{,}6 \cdot 10^{15}} = 6{,}0 \cdot 10^7.
$$

Se pasa de unos 1,9 millones de elementos a 60 millones.

El mismo argumento da, para $T(n) = c\,n^k$, el factor $1000^{1/k}$: 1000 para un algoritmo
lineal, 31,6 para uno cuadrático, 10 para uno cúbico.

## Parte 2: costo $c\,n \log_2 n$

### La ecuación del factor

Ahora $n_0$ y $n_1$ cumplen

$$
c\,n_0 \log_2 n_0 = B, \qquad c\,n_1 \log_2 n_1 = 1000B.
$$

Sean $x = n_1 / n_0$ el factor buscado y $L = \log_2 n_0$. Dividiendo las ecuaciones y
sustituyendo $n_1 = x\,n_0$:

$$
\frac{x\,n_0 \log_2(x\,n_0)}{n_0 \log_2 n_0} = 1000
\quad\Longrightarrow\quad
x\,(L + \log_2 x) = 1000\,L. \tag{$\ast$}
$$

La constante $c$ se cancela, pero **$L$ no**: a diferencia de la parte 1, el factor depende
del tamaño $n_0$, es decir, del presupuesto. La ecuación $(\ast)$ no tiene solución en
términos de funciones elementales, así que la acotamos y después la resolvemos
numéricamente.

### Cotas para el factor

> **Proposición 2.** Si $n_0 > 1$ (es decir, $L > 0$), la solución $x$ de $(\ast)$ con
> $x \ge 1$ es única y cumple
> $$\frac{1000\,L}{L + \log_2 1000} \;<\; x \;<\; 1000.$$

*Demostración.*

- **Existencia y unicidad.** La función $h(x) = x\,(L + \log_2 x)$ es continua y
  estrictamente creciente en $[1, \infty)$, con $h(1) = L < 1000\,L$ y
  $h(1000) = 1000\,(L + \log_2 1000) > 1000\,L$. Por el teorema del valor intermedio hay
  exactamente una solución, y está en $(1, 1000)$.
- **Cota superior.** Como $x > 1$, $\log_2 x > 0$, y de $(\ast)$,
  $x\,L < x\,(L + \log_2 x) = 1000\,L$. Luego $x < 1000$.
- **Cota inferior.** Como $x < 1000$, $\log_2 x < \log_2 1000$, y de $(\ast)$,
  $$
  x = \frac{1000\,L}{L + \log_2 x} > \frac{1000\,L}{L + \log_2 1000}. \qquad \blacksquare
  $$

Con $\log_2 1000 \approx 9{,}97$, la cota inferior dice que el factor pierde respecto de
1000 a lo sumo una fracción $\frac{9{,}97}{L + 9{,}97}$.

### El valor con una hora a $10^9$ op/s

Con $B = 3{,}6 \cdot 10^{12}$ y $c = 1$, el mayor $n$ con $n \log_2 n \le B$ es
$n_0 \approx 9{,}857 \cdot 10^{10}$, así que $L = \log_2 n_0 \approx 36{,}52$. La
proposición 2 da

$$
785{,}6 < x < 1000.
$$

Para el valor exacto iteramos $x_{t+1} = g(x_t)$ con $g(x) = \dfrac{1000\,L}{L + \log_2 x}$,
empezando en $x_0 = 1000$:

| $t$ | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| $x_t$ | 1000 | 785,6 | 791,5 | 791,4 |

La iteración converge porque $g$ es una contracción en el intervalo de la proposición 2:

$$
|g'(x)| = \frac{1000\,L}{(L + \log_2 x)^2\, x \ln 2} \le \frac{L + \log_2 1000}{L^2 \ln 2} \approx 0{,}05.
$$

El resultado es

$$
x \approx 791{,}4, \qquad n_1 \approx 7{,}80 \cdot 10^{13}.
$$

Con el algoritmo $n \log_2 n$, la máquina mil veces más rápida resuelve entradas unas
**791 veces** más grandes: de unos $9{,}9 \cdot 10^{10}$ elementos a unos
$7{,}8 \cdot 10^{13}$.

### Cómo depende del presupuesto

La cota inferior tiende a 1000 cuando $L \to \infty$. Por tanto **el factor tiende a 1000
cuando el presupuesto crece**, pero despacio: de $(\ast)$,

$$
1000 - x = \frac{1000\,\log_2 x}{L + \log_2 x} = \Theta\!\left(\frac{1000}{\log n_0}\right),
$$

porque $\log_2 x$ queda entre $\log_2 500$ y $\log_2 1000$ en cuanto $L \ge 10$.

Para presupuestos realistas el factor queda entre 600 y 900:

![Factor de crecimiento contra el presupuesto B. La curva naranja continua es el factor medido para n log₂ n, y la discontinua la cota inferior de la proposición 2. La recta azul es el factor de n², que no depende de B.](codigo/figuras/ej01_factor.svg)

## Qué queda cuando solo se sabe $\Theta$

El enunciado dice $\Theta(n^2)$, no $c\,n^2$. Hay dos preguntas distintas.

**Términos de orden menor.** Si $T(n) = c\,n^2\,(1 + o(1))$, por ejemplo
$T(n) = 3n^2 + 1000n$, el factor tiende a $\sqrt{1000}$ cuando $B \to \infty$. Los
términos menores pesan cada vez menos cuando $n$ crece. Las pruebas del código lo
comprueban con $3n^2 + 1000n$: el error respecto de $\sqrt{1000}$ baja al crecer $B$.

**Solo $\Theta$.** Si lo único que se sabe es $c_1 n^2 \le T(n) \le c_2 n^2$, el factor
**no** queda determinado.

> **Proposición 3.** Si $c_1 n^2 \le T(n) \le c_2 n^2$ para todo $n$, con $T$ creciente,
> entonces, cuando $B \to \infty$,
> $$\sqrt{1000\,\frac{c_1}{c_2}} \;\lesssim\; \frac{n_1}{n_0} \;\lesssim\; \sqrt{1000\,\frac{c_2}{c_1}}.$$

*Demostración.* Por definición, $T(n_0) \le B < T(n_0 + 1)$. Con las cotas de $T$:
$c_1 n_0^2 \le B$ y $B < c_2 (n_0 + 1)^2$, es decir,
$\sqrt{B/c_2} - 1 < n_0 \le \sqrt{B/c_1}$. Lo mismo con $1000B$:
$\sqrt{1000B/c_2} - 1 < n_1 \le \sqrt{1000B/c_1}$. Dividiendo,

$$
\frac{\sqrt{1000B/c_2} - 1}{\sqrt{B/c_1}} < \frac{n_1}{n_0} < \frac{\sqrt{1000B/c_1}}{\sqrt{B/c_2} - 1},
$$

y los dos extremos tienden a $\sqrt{1000\,c_1/c_2}$ y $\sqrt{1000\,c_2/c_1}$. $\blacksquare$

Las cotas se alcanzan en la práctica. El costo
$T(n) = \bigl(2^{\lceil \log_2 n \rceil}\bigr)^2$, el cuadrado de la menor potencia de 2 que
es $\ge n$, es creciente y cumple $n^2 \le T(n) \le 4n^2$. Con él, $n_0$ y $n_1$ son
siempre potencias de 2, y el factor sale **16 o 32 según el presupuesto**, nunca 31,6.
Ambos valores están dentro del intervalo $[15{,}8;\ 63{,}2]$ de la proposición 3.

Así que la respuesta "$\sqrt{1000}$" supone que el costo es $c\,n^2$ con una constante fija,
o al menos $c\,n^2(1 + o(1))$, que es lo que se quiere decir en la práctica. Con la
notación $\Theta$ sola, el factor solo se puede acotar.

## Casos de prueba

[`codigo/ej01_crecimiento.py`](codigo/ej01_crecimiento.py) calcula $N(P)$ con enteros exactos, por
búsqueda binaria, y comprueba todo lo anterior con `assert`:

1. **$N(P)$ a mano:** el mayor $n$ con $n^2 \le 99$ es 9, y con $n^2 \le 100$ es 10. El
   mayor $n$ con $n \log_2 n \le 24$ es 8 ($8 \cdot 3 = 24$, y $9 \log_2 9 \approx 28{,}5$).
   Además comprueba que $T(N(P)) \le P < T(N(P) + 1)$ para varios presupuestos.
2. **Proposición 1:** $n_0 = \lfloor \sqrt{B} \rfloor$ y el factor es $\sqrt{1000}$, salvo
   el redondeo, para $B$ entre $10^8$ y $10^{15}$.
3. **Proposición 2:** para $B$ entre $10^6$ y $10^{30}$, el factor medido está entre las dos
   cotas y coincide con la iteración de punto fijo.
4. **La constante no importa:** con $c = 1, 5, 1000$ el factor de $c\,n^2$ es el mismo.
5. **Términos menores:** con $3n^2 + 1000n$, el error respecto de $\sqrt{1000}$ decrece con
   $B$.
6. **Proposición 3:** con el costo escalonado, el factor siempre está en
   $[\sqrt{250}, \sqrt{4000}]$.

Salida:

```
pruebas: todas pasan

Presupuesto: una hora a 10^9 op/s, B = 3.6e+12 operaciones

     costo           n0 (B)        n1 (1000 B)   n1 / n0   fórmula
       n^2        1,897,366         60,000,000     31.62     31.62
  n log2 n   98,574,774,544 78,008,697,597,778    791.37    791.37

n log n: L = log2 n0 = 36.52; cotas 785.6 < x < 1000

El factor de n log n depende del presupuesto (el de n^2 no):
       B           n0  log2 n0  factor n log n  cota inf.  factor n^2
    10^6     6.27e+04     15.9           631.4      615.3       31.62
    10^9     3.96e+07     25.2           726.4      716.9       31.62
   10^12     2.88e+10     34.7           783.3      777.1       31.62
   10^15     2.25e+13     44.4           820.9      816.5       31.62
   10^18     1.85e+16     54.0           847.5      844.3       31.62
   10^24     1.36e+22     73.5           882.5      880.6       31.62
   10^30     1.07e+28     93.1           904.6      903.3       31.62

Con solo Theta(n^2): costo (2^ceil(log2 n))^2, entre n^2 y 4 n^2
   B = 1,000,000,000,000   factor  32
   B = 1,099,511,627,776   factor  16
   B = 1,121,501,860,331   factor  16
   B = 1,154,487,209,164   factor  32
   B = 4,398,046,511,104   factor  16
```

Las figuras las genera [`codigo/ej01_figuras.py`](codigo/ej01_figuras.py). Para reproducir todo, solo
hace falta Python 3 con la biblioteca estándar:

```bash
python3 codigo/ej01_crecimiento.py
python3 codigo/ej01_figuras.py
```

## Conclusión

- Con costo $c\,n^2$, la máquina mil veces más rápida resuelve entradas
  $\sqrt{1000} \approx 31{,}6$ veces más grandes, para cualquier presupuesto y cualquier
  constante.
- Con costo $c\,n \log_2 n$, el factor es la solución de $x(L + \log_2 x) = 1000\,L$. Está
  siempre entre $1000L/(L + 9{,}97)$ y 1000, y vale unos **791** para una hora a $10^9$
  op/s. Tiende a 1000 cuando crece el presupuesto, pero despacio, como $1/\log n_0$.
- Con solo $\Theta$, el factor de un algoritmo cuadrático queda acotado entre
  $\sqrt{1000\,c_1/c_2}$ y $\sqrt{1000\,c_2/c_1}$, pero no determinado.

La diferencia entre las dos respuestas es la razón de fondo para preferir un mejor
algoritmo antes que una mejor máquina. El algoritmo cuadrático desperdicia casi toda la
aceleración ($31{,}6$ de 1000), y el casi lineal la aprovecha casi entera.
