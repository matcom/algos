# Ejercicio 7 - $A_2$, $\log^*$ y $\alpha$


> Demuestra que $A_2(j) = 2^{j+1}(j + 1) - 1$ y calcula $\log^* n$ y $\alpha(n)$ para
> $n = 2^{16}$ y $n = 2^{65536}$.

Las definiciones son las de la sección 9: $A_0(j) = j + 1$, y $A_k(j)$ es aplicar
$A_{k-1}$ a $j$, $j + 1$ veces seguidas. Escribo $f^{(t)}$ para $f$ aplicada $t$ veces,
así que $A_k(j) = A_{k-1}^{(j+1)}(j)$.

## $A_1$

$A_0$ suma 1, así que aplicarla $t$ veces suma $t$: $A_0^{(t)}(x) = x + t$. Entonces

$$A_1(j) = A_0^{(j+1)}(j) = j + (j + 1) = 2j + 1.$$

## $A_2$

Ahora hay que iterar $f(x) = 2x + 1$. **Lema:** $f^{(t)}(x) = 2^t (x + 1) - 1$.

Por inducción sobre $t$. Para $t = 0$, $f^{(0)}(x) = x = 2^0(x+1) - 1$. Si vale para
$t$:

$$f^{(t+1)}(x) = f\big(f^{(t)}(x)\big) = 2\big(2^t(x+1) - 1\big) + 1
= 2^{t+1}(x + 1) - 1. \qquad \square$$

Un truco para verlo sin inducción: $f(x) + 1 = 2(x + 1)$, así que cada aplicación de
$f$ duplica $x + 1$.

Con $t = j + 1$ y $x = j$:

$$A_2(j) = f^{(j+1)}(j) = 2^{j+1}(j + 1) - 1. \qquad \square$$

Por ejemplo $A_2(1) = 4 \cdot 2 - 1 = 7$ y $A_2(7) = 2^8 \cdot 8 - 1 = 2047$.

## Los valores de $A_k(1)$

- $A_0(1) = 2$, $A_1(1) = 3$, $A_2(1) = 7$.
- $A_3(1) = A_2^{(2)}(1) = A_2(A_2(1)) = A_2(7) = 2047$.
- $A_4(1) = A_3^{(2)}(1) = A_3(A_3(1)) = A_3(2047)$.

$A_4(1)$ no se puede escribir, pero se puede acotar por abajo. $A_3(2047)$ es aplicar
$A_2$ unas 2048 veces a 2047. Como $A_2$ es creciente y $A_2(x) > x$, aplicarla 2048
veces da más que aplicarla dos:

$$A_4(1) = A_3(2047) \ge A_2(A_2(2047)).$$

Y $A_2(x) = 2^{x+1}(x+1) - 1 \ge 2^x$ para $x \ge 0$. Con eso:

- $A_2(2047) = 2^{2048} \cdot 2048 - 1$, un número de 2059 bits, mayor que $2^{2058}$.
- $A_2(A_2(2047)) \ge 2^{A_2(2047)} > 2^{2^{2058}}$.

O sea, $A_4(1) > 2^{2^{2058}}$, que es muchísimo más que $2^{65536} = 2^{2^{16}}$.

## $\log^* n$

$\log^* n$ es cuántas veces hay que aplicar $\log_2$ hasta llegar a 1 o menos.

- $n = 2^{16}$: $2^{16} \to 16 \to 4 \to 2 \to 1$. Son 4 pasos: $\log^* 2^{16} = 4$.
- $n = 2^{65536}$: $2^{65536} \to 65536 \to 16 \to 4 \to 2 \to 1$. Son 5 pasos:
  $\log^* 2^{65536} = 5$.

## $\alpha(n)$

$\alpha(n)$ es el menor $k$ con $A_k(1) \ge n$.

- $n = 2^{16} = 65536$: $A_3(1) = 2047 < 65536$, y $A_4(1) > 2^{2^{2058}} \ge 65536$.
  Así que $\alpha(2^{16}) = 4$.
- $n = 2^{65536}$: $A_3(1) = 2047 < 2^{65536}$, y $A_4(1) > 2^{2^{2058}} >
  2^{65536}$. Así que $\alpha(2^{65536}) = 4$.

| $n$ | $\log^* n$ | $\alpha(n)$ |
|---|---|---|
| $2^{16}$ | 4 | 4 |
| $2^{65536}$ | 5 | 4 |

Con el segundo ya se ve que $\alpha$ crece más despacio: $\log^*$ subió a 5 y $\alpha$
sigue en 4. Y $\alpha$ va a seguir en 4 para todo $n \le A_4(1)$.

Hay que tener cuidado con una cosa. La cota de la conferencia,
$A_4(1) > A_2(2047) = 2^{2048} \cdot 2048 - 1$, alcanza para decir que
$\alpha(n) \le 4$ cuando $n \le 2^{2048}$, y por tanto para $n = 2^{16}$. Pero no
alcanza para $n = 2^{65536}$, porque $A_2(2047)$ es de unos $2^{2059}$, **menos** que
$2^{65536}$. Para el segundo valor hace falta aplicar $A_2$ dos veces, como arriba.

Lo comprobé con la función `A` de la conferencia, en los rangos donde se puede
calcular:

```python
import math

def A(k, j):
    if k == 0:
        return j + 1
    for _ in range(j + 1):
        j = A(k - 1, j)
    return j

assert all(A(1, j) == 2 * j + 1 for j in range(50))
assert all(A(2, j) == 2 ** (j + 1) * (j + 1) - 1 for j in range(12))
print("A_k(1), k = 0..3:", [A(k, 1) for k in range(4)])

def log_estrella(n):
    k = 0
    while n > 1:
        n, k = math.log2(n), k + 1
    return k

print("log* 2^16 =", log_estrella(2 ** 16), "  log* 2^65536 =", log_estrella(2 ** 65536))
print("A_2(2047) tiene", (2 ** 2048 * 2048 - 1).bit_length(), "bits")
```

```
A_k(1), k = 0..3: [2, 3, 7, 2047]
log* 2^16 = 4   log* 2^65536 = 5
A_2(2047) tiene 2059 bits
```

$A_4(1)$ no se puede calcular así, y para $\alpha$ la cota de arriba es la que
decide.
