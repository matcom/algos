# Ejercicio 11: la mochila entera y el tamaño de la entrada

## Enunciado

★★ La mochila entera se resuelve con programación dinámica en $O(nW)$, donde $W$ es la
capacidad (lo vieron en Estructuras de Datos). Mide el tamaño de la entrada en bits, como en
la sección 8 de la conferencia 1. ¿Es polinomial ese algoritmo? ¿En qué se parece a la
primalidad por división? (C1)

## Respuesta corta

- **Tamaño de la entrada:** $b = \Theta\bigl(\sum_i (\log w_i + \log v_i) + \log W\bigr)$ bits.
  La capacidad $W$ aporta solo $\lfloor \log_2 W \rfloor + 1$ bits.
- **No es polinomial.** La tabla tiene $(n + 1)(W + 1)$ celdas, y $W$ puede ser exponencial en
  sus propios bits. Con $n = 10$ objetos fijos, cada bit más de $W$ duplica la tabla, mientras
  la entrada crece en un bit: el costo es $\Theta(2^b)$. Con $n$ objetos de $n$ bits y
  $W = 2^n - 1$, la entrada tiene $b = \Theta(n^2)$ bits y la tabla $2^{\Theta(\sqrt b)}$ celdas,
  que tampoco es polinomial. El algoritmo es **pseudopolinomial**: polinomial en $n$ y en el
  **valor** de $W$, no en el tamaño de la entrada.
- **El parecido con la primalidad por división:** las dos usan un número de la entrada como
  **cota de un ciclo** ($W$ columnas, $\sqrt N$ divisiones). Las dos son polinomiales en el valor
  del número y exponenciales en sus bits. Las dos serían polinomiales si los números se
  escribieran en unario.
- **La diferencia:** la primalidad tiene un algoritmo polinomial en los bits (AKS, 2002). La
  mochila es NP-difícil, y no se espera que lo tenga.

## El problema y el algoritmo

- **Entrada:** $n$ objetos con pesos $w_1, \dots, w_n$ y valores $v_1, \dots, v_n$ enteros
  positivos, y una capacidad $W$ entera.
- **Salida:** el mayor valor total de un subconjunto de objetos con peso total a lo sumo $W$.

La programación dinámica llama $T[i][c]$ al mejor valor usando solo los $i$ primeros objetos con
capacidad $c$:

$$
T[0][c] = 0, \qquad T[i][c] = \begin{cases} T[i-1][c] & \text{si } w_i > c, \\ \max\bigl(T[i-1][c],\ T[i-1][c - w_i] + v_i\bigr) & \text{si } w_i \le c. \end{cases}
$$

La respuesta es $T[n][W]$. La recurrencia es correcta porque el mejor subconjunto de los $i$
primeros objetos con capacidad $c$ o no usa el objeto $i$ (y entonces es el mejor de los $i - 1$
primeros con capacidad $c$), o lo usa (y el resto es el mejor de los $i - 1$ primeros con
capacidad $c - w_i$). El algoritmo llena las $(n + 1)(W + 1)$ celdas con $O(1)$ operaciones
aritméticas cada una: tiempo $\Theta(nW)$ operaciones de la RAM.

![La tabla de la mochila para tres objetos y W = 7: 4 filas y 8 columnas. La respuesta, 9, está en la esquina inferior derecha. W = 7 se escribe con 3 bits, pero la tabla tiene 8 columnas.](codigo/figuras/ej11_tabla.svg)

La implementación está en [`codigo/ej11_mochila.py`](codigo/ej11_mochila.py).

## El tamaño de la entrada en bits

Un algoritmo se mide en función del **tamaño** de su entrada, lo que ocupa escrita, y no del
valor de los números que contiene. En binario, un entero positivo $x$ ocupa
$\lfloor \log_2 x \rfloor + 1$ bits. La entrada de la mochila ocupa entonces

$$
b = \sum_{i=1}^{n} \bigl(\lfloor \log_2 w_i \rfloor + 1\bigr) + \sum_{i=1}^{n} \bigl(\lfloor \log_2 v_i \rfloor + 1\bigr) + \lfloor \log_2 W \rfloor + 1,
$$

más los separadores entre números, que agregan $O(n)$ y no cambian nada de lo que sigue. En
particular $b \ge n$ y $b > \log_2 W$, así que $W < 2^b$. **$W$ puede ser exponencial en $b$**, y el
algoritmo es tan rápido como $W$ es chico.

## ¿Es polinomial? No

Un algoritmo es **polinomial** si su costo está acotado por $b^k$ para alguna constante $k$ y
toda entrada de tamaño $b$. Para ver que la programación dinámica no lo es, basta una familia de
entradas en la que el costo crece más rápido que cualquier polinomio en $b$.

> **Proposición.** El costo $\Theta(nW)$ no está acotado por ningún polinomio en $b$.

*Demostración con $n$ fijo.* Tomemos $n = 10$ objetos con pesos y valores de a lo sumo 8 bits, y
$W = 2^k - 1$. Entonces $b = c_0 + k$, con $c_0$ una constante (los 20 números chicos), y la tabla
tiene $11 \cdot 2^k = 11 \cdot 2^{b - c_0}$ celdas. Esto es $\Theta(2^b)$: **exponencial** en el tamaño de
la entrada. Cada bit que se agrega a $W$ duplica el trabajo.

*Demostración con $n$ creciendo.* Tomemos $n$ objetos con pesos y valores de exactamente $n$ bits,
y $W = 2^n - 1$. La entrada tiene $2n$ números de $n$ bits más los $n$ bits de $W$, así que
$b = \Theta(n^2)$ (el script comprueba $2n^2 \le b \le 2n^2 + 3n + 1$ con separadores). La tabla
tiene $(n + 1) \cdot 2^n$ celdas, y como $n = \Theta(\sqrt b)$, son $2^{\Theta(\sqrt b)}$, que crece más
rápido que cualquier $b^k$. $\square$

Las dos familias son razonables: no hay nada raro en una mochila con capacidad de 40 bits. Con
$W \approx 10^{12}$ la tabla de 10 objetos tiene $1{,}1 \cdot 10^{13}$ celdas, aunque la entrada se
escribe en unos 200 bits.

**Pseudopolinomial.** El costo sí es polinomial en $n$ y en el **valor** de $W$. Un algoritmo así
se llama pseudopolinomial. Es útil en la práctica cuando las capacidades son chicas (por ejemplo,
$W \le n^3$), y en ese caso es genuinamente polinomial.

![Operaciones en función de los bits del número que hace de cota del ciclo, en escala logarítmica: la mochila con 10 objetos y la división de prueba sobre un primo son rectas (exponenciales en los bits), mientras que b² y b³ se aplanan.](codigo/figuras/ej11_crecimiento.svg)

## El parecido con la primalidad por división

La división de prueba decide si $N$ es primo probando los divisores $2, 3, \dots, \lfloor \sqrt N \rfloor$.
Hace a lo sumo $\sqrt N$ divisiones. Con $b = \lfloor \log_2 N \rfloor + 1$ bits, $N \ge 2^{b-1}$, y si $N$
es primo (por el postulado de Bertrand siempre hay un primo de $b$ bits) hace las
$\lfloor \sqrt N \rfloor - 1 \ge 2^{(b-1)/2} - 2$ divisiones: exponencial en $b$.

| | Mochila (programación dinámica) | Primalidad por división |
|:---|:---|:---|
| Número que hace de cota | la capacidad $W$ | el candidato $N$ |
| Costo | $\Theta(nW)$ | $\Theta(\sqrt N)$ en el peor caso |
| En el valor del número | polinomial | polinomial |
| En los bits de la entrada | exponencial | exponencial |
| Si los números se escriben en unario | polinomial | polinomial |
| ¿Se conoce algo polinomial en bits? | no: es NP-difícil | sí: AKS (2002) |

**Lo que tienen en común** es el error de medir el costo en función del número y no de su
escritura. Las dos recorren todos los valores hasta un número de la entrada, y un número de $b$
bits puede valer hasta $2^b - 1$. La "n" de "$O(n)$" o de "$O(\sqrt n)$" engaña si $n$ es un **valor**
y no un tamaño. En unario, $W$ ocuparía $W$ símbolos, la entrada sería de tamaño al menos $W$, y
el mismo algoritmo pasaría a ser polinomial.

**Dónde se separan.** La primalidad tiene algoritmos polinomiales en $b$: Miller-Rabin
(aleatorio) y AKS (determinista). Para la mochila no se conoce ninguno, y su versión de decisión
es NP-completa, así que tenerlo implicaría P = NP. Que la programación dinámica sea
pseudopolinomial dice que la mochila es difícil **solo cuando los números son grandes**: es
NP-difícil en sentido débil.

## Casos de prueba

[`codigo/ej11_mochila.py`](codigo/ej11_mochila.py) comprueba con `assert`:

1. **La programación dinámica es correcta:** 400 instancias al azar de hasta 10 objetos, contra
   la fuerza bruta que prueba los $2^n$ subconjuntos.
2. **Cuenta exactamente** $(n + 1)(W + 1)$ celdas.
3. **El tamaño de la familia con $n$ creciendo** está entre $2n^2$ y $2n^2 + 3n + 1$ bits.
4. **La división de prueba** decide bien la primalidad para todo $N < 3000$.

Salida del script:

```
Mochila: la familia con pesos de n bits y W = 2^n - 1
  n  bits b  celdas (n+1)(W+1)  log2(celdas)  sqrt(b/2)      b^2
  4      45                 80           6.3        4.7    2,025
  8     153              2,304          11.2        8.7   23,409
 12     325             53,248          15.7       12.7  105,625
 16     561          1,114,112          20.1       16.7  314,721
 18     703          4,980,736          22.2       18.7  494,209
 20     861         22,020,096          24.4       20.7  741,321

Mismos n = 10 objetos, W con cada vez más bits (pesos de a lo sumo 8 bits)
 bits de W  bits b         celdas
         8     165          2,816
        12     169         45,056
        16     173        720,896
        20     177     11,534,336
        24     181    184,549,376

Primalidad por división: divisiones con un primo de b bits
   b        primo  divisiones   2^(b/2)
   8          149          11        16
  12         2269          46        64
  16        58771         241       256
  20       865933         929     1,024
  24     16165363       4,019     4,096
  28    230224201      15,172    16,384
  32   2647940797      51,457    65,536
```

En la primera tabla, $\log_2(\text{celdas})$ sigue a $\sqrt{b/2}$ y las celdas pasan a $b^2$ a partir de
$n = 16$. En la segunda, la entrada crece 4 bits por fila y la tabla se multiplica por 16. En la
tercera, las divisiones siguen a $2^{b/2}$.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej11_mochila.py
python3 codigo/ej11_figuras.py
```

## Conclusión

- **Tamaño:** la entrada de la mochila mide $\Theta\bigl(\sum (\log w_i + \log v_i) + \log W\bigr)$ bits, y
  $W$ aporta solo $\log W$.
- **No es polinomial:** con $n$ fijo el costo es $\Theta(2^b)$, y con $n$ objetos de $n$ bits es
  $2^{\Theta(\sqrt b)}$. Es pseudopolinomial: polinomial en el valor de $W$.
- **Como la división de prueba:** las dos recorren todos los valores hasta un número de la
  entrada, son exponenciales en sus bits y serían polinomiales en unario. La diferencia es que la
  primalidad tiene un algoritmo polinomial en los bits y la mochila, que es NP-difícil, no se
  espera que lo tenga.
