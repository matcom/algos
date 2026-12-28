# Ejercicio 7 - Radix sort y la cota de ordenamiento


> Radix sort ordena $n$ enteros de $b$ bits en $O(n b / \log n)$ pasos usando dígitos
> de $\log_2 n$ bits. ¿En qué modelo? ¿Contradice la sección 3?

## De dónde sale el $O(nb/\log n)$

Radix sort (la versión que empieza por el dígito menos significativo) parte cada
número en dígitos de $r$ bits y hace una pasada por dígito, del menos al más
significativo. Cada pasada es un ordenamiento por conteo **estable** sobre ese dígito,
como el de la sección 9: los valores del dígito van de 0 a $2^r - 1$, así que la
pasada cuesta $O(n + 2^r)$. Hay $\lceil b / r \rceil$ pasadas.

Con $r = \lceil \log_2 n \rceil$, se tiene $2^r < 2n$, cada pasada cuesta $O(n)$, y el
total es

$$O\!\left(\frac{b}{\log n} \cdot n\right) = O\!\left(\frac{nb}{\log n}\right).$$

Ese $r$ es el que equilibra: con dígitos más chicos hay más pasadas, y con dígitos más
grandes la tabla de conteo de tamaño $2^r$ pasa a dominar.

## En qué modelo

En la **word RAM** de la conferencia 1, sección 9: memoria de acceso directo y
operaciones de costo 1 sobre palabras de $w \ge \log_2 n$ bits. Radix sort usa dos
cosas que ese modelo tiene y el de comparaciones no:

- **Extraer un dígito** con desplazamientos y máscaras, `(x >> s) & (2^r - 1)`, o con
  división y resto. Eso mira los bits del número, no lo compara con otro.
- **Usar el dígito como índice** del arreglo de conteo: `cuenta[d] += 1`. Es
  direccionamiento indirecto, lo mismo que hace el ordenamiento por conteo.

Para que extraer un dígito cueste $O(1)$ hace falta que el número quepa en una
cantidad constante de palabras, o sea $b = O(w)$, que es el caso normal (enteros de 32
o 64 bits).

## ¿Contradice la sección 3?

No. El teorema de la sección 3 es sobre algoritmos del **modelo de comparaciones**:
algoritmos que solo acceden a los datos preguntando "¿$a_i < a_j$?". Radix sort no
hace ninguna de esas preguntas. Su árbol de ejecuciones no es un árbol de decisión de
comparaciones, porque en cada paso ramifica según el valor de un dígito, que puede
tomar $2^r \approx n$ valores, y no según una respuesta de sí o no. Es exactamente la
situación de la sección 9 con el conteo, y de la rejilla de la conferencia 2: la cota
vale en su modelo, y el algoritmo trabaja en otro más poderoso.

Que no contradice nada se ve también en los números. Sin mirar constantes, radix sort
gana cuando $nb/\log n < n \log n$, es decir, cuando $b < (\log n)^2$. Para enteros de tamaño
polinomial en $n$ ($b = O(\log n)$) es $O(n)$, lineal. Pero si los números son muy
largos, por ejemplo $b = n$, radix sort cuesta $O(n^2 / \log n)$, peor que mergesort.
La cota de comparaciones no depende de $b$, y radix sort sí, porque trabaja con los
bits.

## Un experimento

Conté los pasos (una lectura o escritura del arreglo de conteo o de la salida por cada
elemento, y uno por cada casilla del conteo) y los puse al lado de
$\lceil \log_2 n! \rceil$, el mínimo de comparaciones de cualquier algoritmo de
comparaciones. Son unidades distintas, así que la tabla no dice cuál es más rápido en
segundos, pero sí cómo crece cada uno:

```python
import math, random

def radix_sort(A, b):
    n = len(A)
    r = max(1, math.ceil(math.log2(n)))
    base = 1 << r
    pasadas = pasos = 0
    for desplazamiento in range(0, b, r):
        cuenta = [0] * base
        for x in A:
            cuenta[(x >> desplazamiento) & (base - 1)] += 1
        for d in range(1, base):
            cuenta[d] += cuenta[d - 1]
        salida = [0] * n
        for x in reversed(A):                     # de atrás para adelante: estable
            d = (x >> desplazamiento) & (base - 1)
            cuenta[d] -= 1
            salida[cuenta[d]] = x
        A = salida
        pasadas += 1
        pasos += 2 * n + base
    return A, pasadas, pasos

random.seed(5)
print(f"{'n':>8} {'b':>3} {'pasadas':>8} {'pasos':>11} {'⌈log2 n!⌉':>11}")
for n in [2**10, 2**16, 2**20]:
    for b in [32, 64]:
        A = [random.getrandbits(b) for _ in range(n)]
        S, pasadas, pasos = radix_sort(A, b)
        assert S == sorted(A)
        info = math.ceil(math.lgamma(n + 1) / math.log(2))
        print(f"{n:>8} {b:>3} {pasadas:>8} {pasos:>11,} {info:>11,}")
```

```
       n   b  pasadas       pasos   ⌈log2 n!⌉
    1024  32        4      12,288       8,770
    1024  64        7      21,504       8,770
   65536  32        2     393,216     954,037
   65536  64        4     786,432     954,037
 1048576  32        2   6,291,456  19,458,756
 1048576  64        4  12,582,912  19,458,756
```

Con $b$ fijo, al crecer $n$ los dígitos se hacen más anchos y hacen falta **menos**
pasadas (de 4 a 2 para 32 bits). Los pasos por elemento bajan, mientras que
$\log_2 n!$ por elemento sube como $\log_2 n$. Para $n = 1024$ la cota de
comparaciones todavía es más chica que los pasos de radix sort; para $n = 2^{20}$ ya es
más del triple con 32 bits, y una vez y media con 64.
