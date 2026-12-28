# Ejercicio 2 - Contador binario que sube y baja


> Un contador binario de $k$ bits con `incrementar` y `decrementar`. Muestra una
> secuencia que cuesta $\Theta(k)$ por operación. ¿Qué cambia si solo se incrementa?

El costo de una operación es el número de bits que cambia. Un contador de $k$ bits
trabaja módulo $2^k$: incrementar $2^k - 1$ da 0, y decrementar 0 da $2^k - 1$.

- `incrementar` cambia a 0 los unos del final y el primer 0 a 1. Si el número termina
  en $t$ unos, cuesta $t + 1$ (o $k$ si son todos unos).
- `decrementar` es lo mismo al revés: cambia a 1 los ceros del final y el primer 1 a 0.
  Si termina en $t$ ceros, cuesta $t + 1$ (o $k$ si son todos ceros).

## Una secuencia de costo $\Theta(k)$ por operación

Empezando en 0, alternar `decrementar`, `incrementar`, `decrementar`, …

- `decrementar` desde $00\ldots0$ da $11\ldots1$: cambian los $k$ bits.
- `incrementar` desde $11\ldots1$ da $00\ldots0$: cambian los $k$ bits.

Cada operación cuesta exactamente $k$, desde la primera. $m$ operaciones cuestan
$mk$.

Si uno no quiere usar la vuelta módulo $2^k$, la misma idea funciona en el medio del
rango: entre $01\ldots1 = 2^{k-1} - 1$ y $10\ldots0 = 2^{k-1}$ también cambian los $k$
bits en cada paso. Lo único es que para llegar ahí desde 0 hacen falta
$2^{k-1} - 1$ incrementos, así que esa versión da $\Theta(k)$ por operación solo
cuando la parte alternada es mucho más larga que $2^k$.

```python
def incrementar(bits):            # bits[0] es el menos significativo
    i = 0
    while i < len(bits) and bits[i] == 1:
        bits[i] = 0; i += 1
    if i < len(bits):
        bits[i] = 1; i += 1
    return i                      # bits que cambiaron

def decrementar(bits):
    i = 0
    while i < len(bits) and bits[i] == 0:
        bits[i] = 1; i += 1
    if i < len(bits):
        bits[i] = 0; i += 1
    return i

for k in [8, 16, 32]:
    bits, total = [0] * k, 0
    for _ in range(1000):
        total += decrementar(bits)
        total += incrementar(bits)
    print(f"k = {k:>2}: {total / 2000:.1f} bits por operación")

for k in [8, 16, 32]:
    bits, m = [0] * k, 100_000
    total = sum(incrementar(bits) for _ in range(m))
    print(f"k = {k:>2}, solo incrementos: {total / m:.3f} bits por operación")
```

```
k =  8: 8.0 bits por operación
k = 16: 16.0 bits por operación
k = 32: 32.0 bits por operación
k =  8, solo incrementos: 1.992 bits por operación
k = 16, solo incrementos: 2.000 bits por operación
k = 32, solo incrementos: 2.000 bits por operación
```

## Si solo se incrementa

Entonces el costo es $O(1)$ amortizado, y la constante es 2. Con el potencial
$\Phi = $ número de unos del contador:

- Un `incrementar` que encuentra $t$ unos al final (y algún 0 después) cambia $t + 1$
  bits: $t$ unos pasan a 0 y un 0 pasa a 1. El potencial cambia en $1 - t$. Costo
  amortizado: $(t + 1) + (1 - t) = 2$.
- Si el contador está en $11\ldots1$, cambia los $k$ bits a 0 y el potencial baja $k$.
  Costo amortizado: $k - k = 0$.

$\Phi_0 = 0$ y $\Phi \ge 0$, así que $m$ incrementos desde 0 cuestan a lo sumo $2m$.
Es lo que se ve en la tabla: casi exactamente 2 bits por operación (para $k = 8$ sale
un poco menos porque el contador da la vuelta muchas veces, y la vuelta tiene costo
amortizado 0).

## Qué es lo que cambia

Con solo incrementos, una operación cara ($t$ grande) deja el contador lleno de ceros
al final, y hacen falta muchos incrementos baratos antes de que vuelva a haber $t$
unos al final. El potencial mide exactamente eso. Los incrementos baratos lo suben de
a poco y el caro lo gasta.

Con decrementos, la operación inversa **deshace** ese trabajo en un paso: después de un
incremento caro, un decremento vuelve a dejar todos los unos al final, y el siguiente
incremento vuelve a ser caro. Con el mismo potencial, un decremento que encuentra $t$
ceros al final sube $\Phi$ en $t - 1$, y su costo amortizado es $(t + 1) + (t - 1) =
2t$, que puede ser $2k$.

Y no es que haga falta un potencial más ingenioso. La secuencia de arriba cuesta $mk$
en total, y un costo amortizado es una cota del total para **toda** secuencia, así que
ninguna demostración puede dar menos de $k$ por operación. Es lo mismo que pasa en el
ejercicio 1 al reducir a la mitad: dos operaciones caras pegadas, sin nada en el
medio que acumule potencial.
