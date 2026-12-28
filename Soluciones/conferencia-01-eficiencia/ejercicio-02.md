# Ejercicio 2 - Verdadero o falso


> Decide si cada afirmación es verdadera o falsa y demuéstralo: $2^{n+1} \in O(2^n)$;
> $2^{2n} \in O(2^n)$; $\log_2(n!) \in \Theta(n \log n)$; $n^{\log_2 n} \in O(2^n)$.

## a) $2^{n+1} \in O(2^n)$: verdadero

$2^{n+1} = 2 \cdot 2^n$ para todo $n$, así que sirven $c = 2$ y $n_0 = 0$. Cambiar el
exponente en una constante sumada solo multiplica por una constante.

## b) $2^{2n} \in O(2^n)$: falso

Supongamos que existen $c > 0$ y $n_0$ con $2^{2n} \le c \cdot 2^n$ para todo
$n \ge n_0$. Dividiendo por $2^n$ queda $2^n \le c$ para todo $n \ge n_0$, y eso es
imposible porque $2^n$ no está acotada (basta tomar $n \ge \max(n_0, \log_2 c + 1)$).

Aquí la constante multiplica al exponente, y eso cambia la base: $2^{2n} = 4^n$. Es el
mismo fenómeno que $3^n \notin O(2^n)$ de la sección 5.

## c) $\log_2(n!) \in \Theta(n \log n)$: verdadero

**Arriba.** $n! = 1 \cdot 2 \cdots n \le n^n$, así que $\log_2 n! \le n \log_2 n$ para
$n \ge 1$. Con $c = 1$, $n_0 = 1$.

**Abajo.** Los $\lceil n/2 \rceil$ factores más grandes de $n!$ son todos al menos
$n/2$, y los demás son al menos 1, así que $n! \ge (n/2)^{n/2}$ y

$$\log_2 n! \ge \frac{n}{2}\log_2 \frac{n}{2} = \frac{n}{2}(\log_2 n - 1).$$

Para $n \ge 4$ se tiene $\log_2 n \ge 2$, o sea $1 \le \frac{1}{2}\log_2 n$, y entonces
$\log_2 n - 1 \ge \frac{1}{2}\log_2 n$. Queda

$$\log_2 n! \ge \frac{n}{4}\log_2 n \qquad \text{para } n \ge 4.$$

Con $c = 1/4$, $n_0 = 4$. Las dos cotas dan $\Theta(n \log n)$. (La base del logaritmo
no importa dentro de $\Theta$.)

La constante de abajo es floja: el cociente $\log_2(n!) / (n \log_2 n)$ sube hacia 1,
aunque despacio, porque la diferencia es un término lineal (es la cota
$n\log_2 n - 1{,}443\,n$ de la conferencia 5).

```python
import math
print(f"{'n':>8} {'log2(n!)/(n log2 n)':>20}")
for n in [10, 100, 10**4, 10**6]:
    log2_fact = math.lgamma(n + 1) / math.log(2)
    print(f"{n:>8} {log2_fact / (n * math.log2(n)):>20.3f}")
```

```
       n  log2(n!)/(n log2 n)
      10                0.656
     100                0.790
   10000                0.891
 1000000                0.928
```

## d) $n^{\log_2 n} \in O(2^n)$: verdadero

Escribo las dos funciones como potencias de 2: $n^{\log_2 n} = (2^{\log_2 n})^{\log_2 n}
= 2^{(\log_2 n)^2}$. Así que basta ver que $(\log_2 n)^2 \le n$ a partir de algún
$n_0$, y entonces vale con $c = 1$.

Sea $t = \log_2 n$, y $h(t) = 2^t - t^2$. Quiero $h(t) \ge 0$ para $t \ge 4$, es decir,
para $n \ge 16$.

- $h(4) = 16 - 16 = 0$.
- $h'(t) = 2^t \ln 2 - 2t$, y $h'(4) = 16 \ln 2 - 8 \approx 3{,}09 > 0$.
- $h''(t) = 2^t (\ln 2)^2 - 2$, y para $t \ge 4$ es al menos $16 \cdot 0{,}48 - 2 > 0$.
  Entonces $h'$ crece en $[4, \infty)$ y sigue siendo positiva, así que $h$ crece y
  nunca baja de $h(4) = 0$.

Luego $n^{\log_2 n} \le 2^n$ para todo $n \ge 16$: $c = 1$, $n_0 = 16$.

El $n_0$ no se puede bajar mucho. La desigualdad $(\log_2 n)^2 \le n$ vale para
$n \le 4$, falla en todo el tramo de 5 a 15, y vuelve a valer desde 16:

```python
import math
print([n for n in range(2, 200) if math.log2(n) ** 2 > n])
```

```
[5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
```

De hecho es más que $O$: $2^{(\log_2 n)^2} / 2^n = 2^{(\log_2 n)^2 - n} \to 0$, así
que $n^{\log_2 n} \in o(2^n)$. Esta función, que crece más rápido que cualquier
polinomio y más despacio que cualquier exponencial, se llama cuasipolinomial.
