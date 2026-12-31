# Pregunta 4: 

[demostración] Una regla de ramificación con **vector** $(a, b)$, $1 \le a \le b$, produce llamadas que cumplen $T(n) \le 1 + T(n - a) + T(n - b)$. Demuestra que $T(n) = O(\beta^n)$, donde $\beta$ es la única raíz mayor que 1 de $x^{-a} + x^{-b} = 1$. Calcula $\beta$ para los vectores $(1, 5)$ y $(3, 4)$.

---

## Modelo

**Hipótesis.** $T$ asigna a cada entero $n \ge 0$ un número $T(n) \ge 0$, que es el número de llamadas de un algoritmo sobre una entrada de medida $n$. Hay una constante $c \ge 1$ con

$$T(n) \le c \quad \text{para } 0 \le n < b, \qquad T(n) \le 1 + T(n - a) + T(n - b) \quad \text{para } n \ge b.$$

El 1 es la llamada actual, y los dos sumandos son sus dos ramas, que bajan la medida en $a$ y en $b$. Para $n \ge b$, los argumentos $n - a$ y $n - b$ son $\ge 0$, así que la recurrencia nunca sale del dominio. Es el mismo esquema que el teorema 7 del capítulo, con el vector $(1, 4)$.

## La raíz $\beta$ existe y es única

Sea $f(x) = x^{-a} + x^{-b}$ para $x > 0$.

**Lema 1.** La ecuación $f(x) = 1$ tiene exactamente una raíz $\beta > 1$, y $1 < \beta \le 2$.

**Demostración.**

1. $f$ es continua en $(0, \infty)$ y estrictamente decreciente, porque $x^{-a}$ y $x^{-b}$ lo son ($a, b \ge 1$).
2. $f(1) = 2 > 1$ y $f(2) = 2^{-a} + 2^{-b} \le \frac12 + \frac12 = 1$.
3. Por el teorema del valor intermedio hay una raíz en $(1, 2]$. Como $f$ es estrictamente decreciente, es la única en $(0, \infty)$, y en particular la única mayor que 1. $\beta = 2$ solo si $a = b = 1$. $\square$

## $T(n) = O(\beta^n)$

**Idea.** Se busca una cota de la forma $K\beta^n - 1$. El $-1$ absorbe la llamada actual, y $\beta^{-a} + \beta^{-b} = 1$ hace que las dos ramas sumen exactamente $K\beta^n$.

**Teorema 2.** Con $K = c + 1$, $T(n) \le K\beta^n - 1$ para todo $n \ge 0$. En particular, $T(n) = O(\beta^n)$.

**Demostración.** Por inducción fuerte sobre $n$.

1. *Casos base, $0 \le n < b$.* Como $\beta > 1$, $\beta^n \ge 1$, y entonces $K\beta^n - 1 \ge K - 1 = c \ge T(n)$.
2. *Paso, $n \ge b$.* Supongamos la cota para todo $m < n$. Como $0 \le n - b \le n - a < n$, la hipótesis vale para $n - a$ y para $n - b$:

   $$T(n) \le 1 + (K\beta^{n-a} - 1) + (K\beta^{n-b} - 1) = K\beta^n\bigl(\beta^{-a} + \beta^{-b}\bigr) - 1 = K\beta^n - 1,$$

   donde la última igualdad es la definición de $\beta$. $\blacksquare$

**La base no se puede mejorar.** Si la recurrencia se cumple con igualdad y $T(n) \ge 1$ en los casos base, entonces $T(n) \ge \kappa \beta^n$ con $\kappa = \beta^{-(b-1)}$. En los casos base, $\kappa\beta^n \le \kappa\beta^{b-1} = 1 \le T(n)$. En el paso, $T(n) \ge \kappa\beta^{n-a} + \kappa\beta^{n-b} = \kappa\beta^n$. Luego $T(n) = \Theta(\beta^n)$, y $\beta$ es la base correcta para el vector $(a, b)$.

## $\beta$ para $(1, 5)$

Multiplicando $x^{-1} + x^{-5} = 1$ por $x^5$:

$$x^5 - x^4 - 1 = 0, \qquad x^5 - x^4 - 1 = (x^2 - x + 1)(x^3 - x - 1).$$

La factorización se comprueba al multiplicar: $x^5 - x^4 + x^3 - x^3 + x^2 - x^2 + x - x - 1$. El factor $x^2 - x + 1$ tiene discriminante $-3$ y no tiene raíces reales. Luego $\beta$ es la raíz real de $x^3 = x + 1$, el **número plástico**. Por Cardano:

$$\beta_{(1,5)} = \sqrt[3]{\tfrac12 + \sqrt{\tfrac{23}{108}}} + \sqrt[3]{\tfrac12 - \sqrt{\tfrac{23}{108}}} \approx 1.324718.$$

## $\beta$ para $(3, 4)$

Multiplicando $x^{-3} + x^{-4} = 1$ por $x^4$:

$$x^4 = x + 1, \qquad \beta_{(3,4)} \approx 1.220744.$$

**Comparación.** El teorema 7 usa el vector $(1, 4)$, con $\beta \approx 1.380278$. Alargar la rama larga a 5 baja la base a $1.3247$. El vector $(3, 4)$ da una base todavía menor, $1.2207$: un vector equilibrado rinde más que uno con una rama de 1, porque la rama corta es la que manda. Las tres bases son las de $T(n) = O(\beta^n)$, y cuanto más cerca de 1, mejor.

## Comprobación con código

`extra 04/generate.py` calcula $\beta$ por bisección en $[1, 2]$, donde el lema 1 garantiza una sola raíz: $1.324718$ para $(1, 5)$, $1.220744$ para $(3, 4)$ y $1.380278$ para $(1, 4)$, el mismo valor que imprime el capítulo. Comprueba la factorización de $x^5 - x^4 - 1$, y que los $\beta$ calculados cumplen $x^3 = x + 1$ y $x^4 = x + 1$ con error menor que $10^{-12}$. Después itera la recurrencia con igualdad, $C(n) = 1 + C(n - a) + C(n - b)$ con $C(n) = 1$ para $n < b$, hasta $n = 120$:

- se cumple $C(n) \le 2\beta^n - 1$ (la cota del teorema 2 con $c = 1$) para todo $n \le 120$, con igualdad en $n = 0$;
- el cociente $C(120)/C(119)$ es $1.324718$, $1.220744$ y $1.380278$, es decir, $\beta$ con seis cifras.

La comprobación respalda la demostración, pero no la sustituye.

**Conclusión.** Para un vector $(a, b)$, la ecuación $x^{-a} + x^{-b} = 1$ tiene una sola raíz $\beta \in (1, 2]$, y la inducción con la cota $K\beta^n - 1$ da $T(n) = O(\beta^n)$, que es justa si la recurrencia se cumple con igualdad. Para $(1, 5)$, $\beta \approx 1.3247$, la raíz real de $x^3 = x + 1$. Para $(3, 4)$, $\beta \approx 1.2207$, la raíz de $x^4 = x + 1$.

## Código

**`fig1_raices.png` (la raíz $\beta$ existe y es única).** Las curvas $x^{-a} + x^{-b}$ en $[1, 2]$ para los vectores $(1, 1)$, $(2, 2)$, $(1, 4)$, $(1, 5)$ y $(3, 4)$. Todas valen 2 en $x = 1$, bajan y cruzan la recta 1 una sola vez, en $\beta$ (el punto marcado).

**`fig2_recurrencia.png` ($T(n) = O(\beta^n)$).** A la izquierda, $C(n)$ para $(1, 4)$, $(1, 5)$ y $(3, 4)$, en escala logarítmica, con la cota $2\beta^n - 1$ en línea discontinua. Las rectas paralelas muestran que la base es exactamente $\beta$. A la derecha, el cociente $C(n)/C(n-1)$, que oscila al principio y se estabiliza en $\beta$ (línea punteada).
