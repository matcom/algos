# Ejercicio 1 - $3n^2 + 10n\log_2 n + 7 \in \Theta(n^2)$


> Demuestra con la definición, dando $c$ y $n_0$, que $3n^2 + 10 n \log_2 n + 7 \in
> \Theta(n^2)$.

Sea $f(n) = 3n^2 + 10n\log_2 n + 7$. Hay que dar dos cotas: una de $O(n^2)$ y otra de
$\Omega(n^2)$, cada una con su $c$ y su $n_0$.

**Cota inferior.** Para $n \ge 1$ se tiene $\log_2 n \ge 0$, así que los dos últimos
términos son no negativos y

$$f(n) \ge 3n^2 \qquad \text{para todo } n \ge 1.$$

Entonces $f \in \Omega(n^2)$ con $c = 3$ y $n_0 = 1$.

**Cota superior.** Uso dos desigualdades que valen para todo $n \ge 1$:

- $\log_2 n \le n$, porque $n < 2^n$ (inducción: $1 < 2$, y si $n < 2^n$ entonces
  $n + 1 \le 2^n < 2^{n+1}$). Multiplicando por $10n$: $10 n \log_2 n \le 10 n^2$.
- $7 \le 7n^2$.

Sumando, $f(n) \le 3n^2 + 10n^2 + 7n^2 = 20n^2$ para todo $n \ge 1$. Entonces
$f \in O(n^2)$ con $c = 20$ y $n_0 = 1$.

Las dos juntas dan $3n^2 \le f(n) \le 20n^2$ para $n \ge 1$, o sea
$f \in \Theta(n^2)$. $\square$

## Sobre la elección de $c$

El 20 es holgado. Si se quiere una constante más cerca de 3, hay que pagarlo con un
$n_0$ más grande, porque el término $10 n\log_2 n$ pesa mucho para $n$ chico. Por
ejemplo, con $c = 4$ hace falta $10 n \log_2 n + 7 \le n^2$, es decir

$$g(n) = n - 10\log_2 n - \frac{7}{n} \ge 0.$$

La derivada es $g'(n) = 1 - \frac{10}{n \ln 2} + \frac{7}{n^2}$, positiva para
$n \ge 15$, así que $g$ es creciente de ahí en adelante, y $g(59) \approx 0{,}05 \ge 0$.
Luego $f(n) \le 4n^2$ para $n \ge 59$. Lo comprobé numéricamente:

```python
import math

def f(n):
    return 3 * n * n + 10 * n * math.log2(n) + 7

assert all(3 * n * n <= f(n) <= 20 * n * n for n in range(1, 10**6 + 1))
malos = [n for n in range(1, 2000) if f(n) > 4 * n * n]
print("f(n) > 4n^2 para n =", malos[0], "...", malos[-1])
print(", ".join(f"n={n}: {f(n)/n**2:.3f}" for n in [1, 10, 59, 1000, 10**6]))
```

```
f(n) > 4n^2 para n = 1 ... 58
n=1: 10.000, n=10: 6.392, n=59: 3.999, n=1000: 3.100, n=1000000: 3.000
```

El cociente $f(n)/n^2$ baja hacia 3, que es lo que dice $\Theta(n^2)$: lo único que
importa a la larga es el $3n^2$, y cualquier $c > 3$ sirve si se toma $n_0$
suficientemente grande.
