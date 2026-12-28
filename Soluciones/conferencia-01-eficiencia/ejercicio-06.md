# Ejercicio 6 - Fibonacci en operaciones de bits


> El siguiente algoritmo calcula el $n$-ésimo número de Fibonacci con $n$ sumas.
>
> ```python
> def fibonacci(n):
>     a, b = 0, 1
>     for _ in range(n):
>         a, b = b, a + b
>     return a
> ```
>
> Sabiendo que $F_n$ tiene $\Theta(n)$ bits, calcula su costo en operaciones de bits.
> Después exprésalo en función del tamaño de la entrada $b = \lfloor \log_2 n
> \rfloor + 1$. ¿Es polinomial?

## Costo en operaciones de bits

Antes de la vuelta número $k$ (contando desde 1) se tiene $a = F_{k-1}$ y $b = F_k$, y
la vuelta calcula $F_{k+1} = F_{k-1} + F_k$. Sumar dos números cuesta del orden del
largo del mayor, $\Theta(\text{bits de } F_k)$ (tabla de la sección 9). Las asignaciones
copian números de ese mismo tamaño, así que no cambian el orden.

Lo único que hace falta es que $F_k$ tiene $\Theta(k)$ bits, con constantes que no
dependen de $k$. Concretamente, $F_k < 2^k$ (inducción: $F_{k+1} = F_k + F_{k-1} <
2^k + 2^{k-1} < 2^{k+1}$), así que tiene a lo sumo $k$ bits. Y $F_k \ge \varphi^{k-2}$
con $\varphi = (1+\sqrt 5)/2$, así que tiene al menos $(k-2)\log_2\varphi \approx
0{,}694\,(k-2)$ bits. Entonces la vuelta $k$ cuesta entre $c_1 (k - 2)$ y $c_2 k$
operaciones de bits, y sumando

$$\sum_{k=1}^{n} \Theta(k) = \Theta\!\left(\frac{n(n+1)}{2}\right) = \Theta(n^2).$$

Para la cota de abajo basta mirar la segunda mitad de las vueltas: cada una cuesta al
menos $c_1(n/2 - 2)$, y son $n/2$, así que el total es $\Omega(n^2)$.

Medido, contando cada suma como el largo en bits del sumando mayor:

```python
def fibonacci_bits(n):
    a, b, bits = 0, 1, 0
    for _ in range(n):
        bits += max(a.bit_length(), b.bit_length())
        a, b = b, a + b
    return a, bits

print(f"{'n':>7} {'bits de F_n':>12} {'bits/n':>7} {'ops de bits':>13} {'ops/n^2':>8}")
for n in [1_000, 10_000, 100_000]:
    F, ops = fibonacci_bits(n)
    print(f"{n:>7} {F.bit_length():>12} {F.bit_length()/n:>7.3f} {ops:>13} {ops/n**2:>8.3f}")
```

```
      n  bits de F_n  bits/n   ops de bits  ops/n^2
   1000          694   0.694        346809    0.347
  10000         6942   0.694      34708959    0.347
 100000        69424   0.694    3471178185    0.347
```

Los bits de $F_n$ son $0{,}694\,n \approx n\log_2\varphi$, y el total de operaciones de
bits es $0{,}347\,n^2$, la mitad de esa constante por $n^2$, como sale de sumar
$\sum_k 0{,}694\,k \approx 0{,}694\,n^2/2$.

## En función del tamaño de la entrada

La entrada es el número $n$, que ocupa $b = \lfloor \log_2 n \rfloor + 1$ bits. De ahí
$2^{b-1} \le n < 2^b$, y entonces

$$4^{b-1} \le n^2 < 4^b, \qquad \text{o sea} \qquad n^2 = \Theta(4^b) = \Theta(2^{2b}).$$

El algoritmo cuesta $\Theta(2^{2b})$ operaciones de bits: es **exponencial** en el
tamaño de la entrada. No es polinomial. Es la misma trampa que la primalidad por
división de la sección 8: el costo es polinomial en el *valor* $n$, pero el valor es
exponencial en la cantidad de bits.

## Pero ningún algoritmo puede hacerlo polinomial

Hay una diferencia con la primalidad, y vale la pena decirla. Para la primalidad
existe un algoritmo polinomial en $b$. Para Fibonacci no puede existir ninguno, por una
razón muy simple: la salida $F_n$ tiene $\Theta(n) = \Theta(2^b)$ bits, y cualquier
algoritmo tiene que, como mínimo, escribirla. Así que todo algoritmo cuesta
$\Omega(2^b)$, exponencial en el tamaño de la entrada.

En casos así tiene más sentido medir en función del tamaño de la salida,
$s = \Theta(n)$. Ahí el algoritmo del enunciado cuesta $\Theta(s^2)$, y algoritmos
mejores (por ejemplo, la potencia de la matriz $\begin{pmatrix}1&1\\1&0\end{pmatrix}$
por cuadrados sucesivos, con multiplicación rápida) bajan a algo cercano a lineal en
$s$, hasta factores logarítmicos.
