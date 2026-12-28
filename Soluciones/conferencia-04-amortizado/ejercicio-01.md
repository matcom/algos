# Ejercicio 1 - Arreglo dinámico que crece y se encoge


> Un arreglo dinámico que duplica su capacidad al llenarse y la reduce a la mitad
> cuando queda a un cuarto. Encuentra un potencial y demuestra $O(1)$ amortizado. Luego
> explica por qué reducir a la mitad cuando queda **a la mitad** no funciona: da una
> secuencia que cueste $\Theta(n)$ por operación.

## El modelo

El arreglo tiene $\text{num}$ elementos y capacidad $\text{cap}$, una potencia de 2, y
empieza con $\text{num} = 0$, $\text{cap} = 1$. El costo real cuenta 1 por escribir o
borrar un elemento, y 1 por cada elemento copiado al cambiar de capacidad:

- `agregar` con espacio libre cuesta 1. Si está lleno ($\text{num} = \text{cap}$),
  pide un bloque de $2\,\text{cap}$, copia los $\text{num}$ elementos y escribe el
  nuevo: cuesta $\text{num} + 1$.
- `quitar` cuesta 1. Si después de quitar queda $\text{num} = \text{cap}/4$ (y
  $\text{cap} \ge 4$), se pasa a un bloque de $\text{cap}/2$ copiando los
  $\text{num}$ elementos: cuesta $1 + \text{num}$.

## El potencial

La deuda está en lo lejos que está el arreglo de la mitad. Cuando está cerca de
lleno, se acerca una duplicación cara. Cuando está cerca de un cuarto, se acerca una
reducción cara. Justo después de cualquiera de las dos, el arreglo queda a la mitad y
no debe nada. Eso sugiere

$$\Phi = |2\,\text{num} - \text{cap}|.$$

Es 0 cuando el arreglo está exactamente a la mitad, vale $\text{cap}$ cuando está
lleno, y vale $\text{cap}/2$ cuando está a un cuarto. Nunca es negativo, y al principio
vale $\Phi_0 = 1$.

## Costo amortizado de cada operación

Recuerdo que $\hat c = c + \Phi_{\text{después}} - \Phi_{\text{antes}}$.

**Operaciones sin cambio de capacidad.** $\text{num}$ cambia en 1 y $\text{cap}$ no
cambia, así que $2\,\text{num} - \text{cap}$ cambia en 2 y su valor absoluto cambia en
a lo sumo 2. Con $c = 1$: $\hat c \le 3$.

**`agregar` que duplica.** Antes $\text{num} = \text{cap}$, así que
$\Phi_{\text{antes}} = \text{cap}$. Después la capacidad es $2\,\text{cap}$ y hay
$\text{cap} + 1$ elementos, así que $\Phi_{\text{después}} = |2\,\text{cap} + 2 -
2\,\text{cap}| = 2$. El costo real es $\text{cap} + 1$:

$$\hat c = (\text{cap} + 1) + 2 - \text{cap} = 3.$$

**`quitar` que reduce.** Antes de quitar hay $\text{num} = \text{cap}/4 + 1$, así que
$\Phi_{\text{antes}} = |\text{cap}/2 + 2 - \text{cap}| = \text{cap}/2 - 2$ (para
$\text{cap} \ge 4$ esto es $\ge 0$). Después hay $\text{cap}/4$ elementos en un bloque
de $\text{cap}/2$: $\Phi_{\text{después}} = 0$. El costo real es $1 + \text{cap}/4$:

$$\hat c = 1 + \frac{\text{cap}}{4} + 0 - \left(\frac{\text{cap}}{2} - 2\right)
= 3 - \frac{\text{cap}}{4} \le 2.$$

Así que toda operación tiene costo amortizado a lo sumo 3. Como $\Phi \ge 0$ y
$\Phi_0 = 1$, para cualquier secuencia de $m$ operaciones

$$\sum c_i = \sum \hat c_i - \Phi_m + \Phi_0 \le 3m + 1,$$

que es $O(1)$ amortizado por operación. $\square$

El $+1$ sale de que el arreglo empieza con capacidad 1 y potencial 1. Es el mismo
detalle que la conferencia señala en el splay: si $\Phi_0 > 0$, hay que pagarlo aparte,
una vez.

Lo comprobé con una secuencia larga al azar, vigilando el costo amortizado en cada
paso:

```python
import random

class Arreglo:
    def __init__(self, reducir_en=4):
        self.cap, self.num = 1, 0
        self.reducir_en = reducir_en      # 4: reducir a un cuarto; 2: a la mitad
    def agregar(self):
        costo = 1
        if self.num == self.cap:          # lleno: duplicar y copiar
            costo += self.num
            self.cap *= 2
        self.num += 1
        return costo
    def quitar(self):
        self.num -= 1
        costo = 1
        if self.cap >= self.reducir_en and self.num == self.cap // self.reducir_en:
            self.cap //= 2                # reducir a la mitad y copiar
            costo += self.num
        return costo
    def potencial(self):
        return abs(2 * self.num - self.cap)

random.seed(1)
a, peor, total, m = Arreglo(), 0, 0, 200_000
for _ in range(m):
    antes = a.potencial()
    c = a.agregar() if a.num == 0 or random.random() < 0.5 else a.quitar()
    assert c + a.potencial() - antes <= 3
    total += c
    peor = max(peor, c)
print(f"{m:,} operaciones al azar: la más cara costó {peor}, total {total:,} "
      f"<= 3m + 1 = {3 * m + 1:,}")
```

```
200,000 operaciones al azar: la más cara costó 257, total 205,563 <= 3m + 1 = 600,001
```

## Por qué reducir a la mitad cuando queda a la mitad no sirve

El problema es que después de duplicar el arreglo queda **justo en el umbral de
reducir**, y después de reducir queda **justo en el umbral de duplicar**. No hay ningún
margen entre las dos operaciones caras para acumular potencial.

La secuencia: llenar el arreglo hasta $n = 2^k$ elementos, con capacidad $n$. Después,
repetir `agregar`, `quitar`, `agregar`, `quitar`, …

- `agregar` encuentra el arreglo lleno: duplica a $2n$ y copia $n$ elementos. Ahora
  hay $n + 1$ en un bloque de $2n$.
- `quitar` deja $n$ elementos, que es la mitad de $2n$: reduce a $n$ y copia $n$.
  Ahora está lleno otra vez.

Cada operación de la parte alternada cuesta $n + 1$. Son $\Theta(n)$ por operación, y
$m$ operaciones cuestan $\Theta(mn)$, no $O(m)$.

```python
def alternar(reducir_en, n, veces):
    a = Arreglo(reducir_en)
    for _ in range(n):
        a.agregar()                       # n = 2^k: queda lleno
    total = 0
    for _ in range(veces):
        total += a.agregar()
        total += a.quitar()
    return total / (2 * veces)

print(f"{'n':>8} {'reducir a 1/4':>14} {'reducir a 1/2':>14}")
for n in [2**10, 2**13, 2**16]:
    print(f"{n:>8} {alternar(4, n, n):>14.1f} {alternar(2, n, n):>14.1f}")
```

```
       n  reducir a 1/4  reducir a 1/2
    1024            1.5         1025.0
    8192            1.5         8193.0
   65536            1.5        65537.0
```

Con el umbral de un cuarto, la misma secuencia paga una sola duplicación y después
nada (el 1,5 es esa duplicación repartida entre las $2n$ operaciones). Con el umbral de
la mitad, cada operación cuesta $n + 1$.

Leído en el potencial: después de una duplicación, $\Phi$ queda en 2, y la reducción
que viene un paso después cuesta $n$. Para pagarla, $\Phi$ tendría que haber subido
hasta del orden de $n$ en un solo paso, y una operación barata no puede subirlo más que
una constante. Funciona cualquier umbral de reducción fijo por debajo de la mitad, un
tercio o un octavo por ejemplo. Lo que importa es que, después de cambiar de capacidad,
el arreglo quede lejos de los dos umbrales, a una fracción constante de la capacidad.
Un cuarto es lo más simple porque deja el arreglo exactamente a la mitad.
