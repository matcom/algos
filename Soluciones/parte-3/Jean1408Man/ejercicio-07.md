# Ejercicio 7: todos los números en unario

## Enunciado

Supón que todos los números de la entrada se escriben en unario, de modo que el número $a$ ocupa $a$ símbolos. (a) Decide cuáles de estos problemas quedan en P: suma de subconjuntos, partición, mochila, 3-PARTICIÓN, el makespan con $m$ parte de la entrada, y el TSP con distancias 1 y 2. Justifica cada uno con un algoritmo o con un teorema del libro. (b) ¿Sigue siendo polinomial la reducción de 3-SAT a suma de subconjuntos del capítulo 19, §8, si su salida se escribe en unario? ¿Y la de 3-PARTICIÓN al makespan del capítulo 23, §8? (c) ¿Qué pasa con el FPTAS de la mochila del capítulo 23 en este modelo? (16, 19, 20, 23)

## Respuesta corta

| Problema (versión de decisión) | En unario | Por qué |
|:---|:---|:---|
| suma de subconjuntos | **en P** | tabla de sumas $O(nT)$ |
| partición | **en P** | es suma de subconjuntos con $T = S/2$ |
| mochila | **en P** | tabla por pesos $O(nW)$ o por valores $O(nV)$ |
| 3-PARTICIÓN | **no, salvo P = NP** | fuertemente NP-completa (Garey y Johnson) |
| makespan con $m$ libre | **no, salvo P = NP** | teorema 4 del cap. 23 |
| TSP con distancias 1 y 2 | **no, salvo P = NP** | NP-completo con números chicos (cap. 19, §7) |

- **(b)** La reducción de 3-SAT a suma de subconjuntos **no** es polinomial en unario: sus números tienen $n + k$ dígitos y valen del orden de $10^{n+k}$. Si lo fuera, 3-SAT estaría en P. La de 3-PARTICIÓN al makespan **sí** lo es: copia los números y no los agranda.
- **(c)** El FPTAS sigue siendo correcto y polinomial, pero deja de servir: la tabla exacta ya es polinomial, y cuando $v_{\max} < n/\varepsilon$ el FPTAS es incluso **más lento** que ella.

## Qué cambia al escribir en unario

El capítulo 23, §7 dice que un algoritmo es **pseudopolinomial** si corre en tiempo polinomial en $|I|$ y $\mathrm{Max}(I)$, y que eso es lo mismo que ser polinomial sobre la codificación en unario. En unario, el tamaño de la entrada cumple $\mathrm{Max}(I) \le |I|_{\text{un}}$, y entonces:

> **Lema 1.** Un problema con un algoritmo pseudopolinomial está en P cuando sus números se escriben en unario.

*Demostración.* Si el tiempo es a lo sumo $q(|I|, \mathrm{Max}(I))$, y $|I|, \mathrm{Max}(I) \le |I|_{\text{un}}$, entonces es a lo sumo $q(|I|_{\text{un}}, |I|_{\text{un}})$, un polinomio en el tamaño en unario. $\square$

> **Lema 2.** Si un problema es fuertemente NP-duro, sigue NP-duro cuando sus números se escriben en unario.

*Demostración.* Por definición, restringido a las entradas con $\mathrm{Max}(I) \le p(|I|)$ ya es NP-duro. En esas entradas el tamaño en unario es a lo sumo $|I| \cdot p(|I|)$, un polinomio en $|I|$, así que un algoritmo polinomial en unario sería polinomial sobre ellas, y daría P = NP. $\square$

Con estos dos lemas, el resultado de cada problema depende de una sola pregunta: ¿tiene algoritmo pseudopolinomial, o es fuertemente NP-duro?

## (a) Cuáles quedan en P

### Suma de subconjuntos, partición y mochila: sí

**Suma de subconjuntos.** Dados $a_1, \dots, a_n$ y una meta $T$, se marca qué sumas de $0$ a $T$ se pueden formar: cada número $a_i$ recorre la tabla de derecha a izquierda y marca $s$ si $s - a_i$ estaba marcada. Son $O(nT)$ celdas con trabajo constante cada una (capítulo 16, ejercicio 10). Con la meta en unario, $T \le |I|_{\text{un}}$ y $n \le |I|_{\text{un}}$, y es polinomial. Si $T > \sum a_i$, la respuesta es no sin tabla.

**Partición.** Es suma de subconjuntos con $T = S/2$, donde $S = \sum a_i$ (si $S$ es impar, no). Es la misma tabla.

**Mochila (decisión: ¿hay un subconjunto de peso $\le W$ y valor $\ge K$?).** La tabla `mochila_dp` del capítulo 20, §2 guarda el mejor valor para cada capacidad $c \le W$, en $O(nW)$. La tabla por valores del capítulo 23, §2 cuesta $O(nV)$ con $V = \sum v_i$. Cualquiera de las dos es polinomial en unario, porque $W$ y $V$ están acotados por el tamaño de la entrada. (Si los pesos son grandes y los valores chicos, sirve la segunda; si es al revés, la primera.)

El capítulo 19 demostró las tres NP-completas. Eso no contradice nada: con números en binario, la tabla de $T$ celdas es exponencial en el largo de $T$, que es $\log T$. La NP-completitud de la mochila (capítulo 19, §11) usa una meta de $10^{n+k}$, que en unario no cabe.

### 3-PARTICIÓN y el makespan con $m$ libre: no, salvo P = NP

**3-PARTICIÓN** es fuertemente NP-completa: sigue siéndolo aunque los números se escriban en unario (Garey y Johnson, 1979; capítulo 23, §8, que no la demuestra). Por el lema 2 no está en P a menos que P = NP.

**Makespan con $m$ libre.** El teorema 4 del capítulo 23 lo reduce desde 3-PARTICIÓN copiando los números ($t_i = a_i$, $m = q$, meta $B$), así que es fuertemente NP-duro. Por el lema 2, no está en P a menos que P = NP.

Una tabla "natural" sí existe, y es pseudopolinomial para $m$ **fijo**: guarda las cargas de las máquinas y tiene $O(T^{m-1})$ entradas. Con $m$ libre es exponencial en $m$ aunque los números sean chicos. El script cuenta los estados de esa tabla, con los vectores de cargas ordenados, sobre instancias de sí de 3-PARTICIÓN con $B = 40$ y $m = q$:

| $q$ | 2 | 3 | 4 | 5 | 6 |
|:---|---:|---:|---:|---:|---:|
| tareas | 6 | 9 | 12 | 15 | 18 |
| máximo de estados por capa | 4 | 6 | 42 | 130 | 620 |

Crece rápido con $q$. No es una demostración de dificultad (otro algoritmo podría ser mejor), pero es lo que dice el teorema 3 con un ejemplo: con $m$ libre no hay un algoritmo pseudopolinomial, salvo P = NP.

### TSP con distancias 1 y 2: no, salvo P = NP

El capítulo 19, §7 demostró que la versión de decisión del TSP es NP-completa aun con distancias 1 y 2: reduce el ciclo hamiltoniano dando 1 a las aristas del grafo y 2 a las que faltan, con meta $n$. Esos números son $1$ y $2$, y en unario ocupan lo mismo. Es fuertemente NP-completo, y por el lema 2 no está en P a menos que P = NP. (El capítulo 23, §7 lo dice así: "TSP también lo es, aunque tenga distancias".)

## (b) Las reducciones con la salida en unario

Una reducción es polinomial en unario si, dada una entrada de tamaño $|I|$, escribe la salida (con sus números en unario) en tiempo polinomial en $|I|$. Para eso la salida tiene que medir un polinomio de $|I|$.

### 3-SAT a suma de subconjuntos: no

La entrada de 3-SAT no tiene números: mide $O(k \log n)$ con $k$ cláusulas y $n$ variables. La reducción del capítulo 19, §8 construye $2n + 2k$ números de $n + k$ dígitos en base 10, y una meta de $n + k$ dígitos, de modo que la columna de cada variable y de cada cláusula no tenga acarreos. Su valor es del orden de $10^{n+k}$, y en unario cada uno ocupa tantos símbolos como su valor.

> **Proposición 3.** Con la salida en unario, la reducción de 3-SAT a suma de subconjuntos escribe $\Theta(10^{n+k})$ símbolos, y no es polinomial.

*Demostración.* El número $y_1$ tiene un 1 en la columna de $x_1$, que es el dígito de mayor peso, y la meta tiene un 1 en esa misma columna, así que la meta vale al menos $10^{n+k-1}$ y en unario ocupa al menos eso. Escribir $10^{n+k-1}$ símbolos toma ese tiempo, que no es polinomial en $n + k$. $\square$

Y no puede ser de otra forma, por una razón que no depende de este caso:

> **Proposición 4.** Si 3-SAT se redujera a suma de subconjuntos en tiempo polinomial con la salida en unario, entonces P = NP.

*Demostración.* Reducir y después correr la tabla de suma de subconjuntos, que es polinomial en unario (lema 1), decidiría 3-SAT en tiempo polinomial. $\square$

La razón es una asimetría: suma de subconjuntos no es fuertemente NP-dura. Es lo mismo que dice el teorema 3 del capítulo 23: un problema con un algoritmo pseudopolinomial, si fuera fuertemente NP-duro, daría P = NP. La reducción del capítulo 19 funciona precisamente porque la meta es un número **grande**, y la base 10 existe para que los acarreos no mezclen columnas.

El script copia la reducción y comprueba, en 120 fórmulas con 3 variables y hasta 3 cláusulas, que su respuesta coincide con la de 3-SAT. Después mide el tamaño en unario de la salida con $k = 2n$:

```
      n   cláusulas  dígitos   bits de T   símbolos en unario   unario / 10^(n+k)
      3          6        9          27            334111128           0.33
      4          8       12          37         333411111134           0.33
      5         10       15          47      333341111111140           0.33
      6         12       18          57   333334111111111146           0.33
      7         14       21          67 333333411111111111152           0.33
      8         16       24          77 333333341111111111111158           0.33
      9         18       27          87 333333334111111111111111164           0.33
     10         20       30          97 333333333411111111111111111170           0.33
```

Los **bits** de la meta crecen en forma lineal (de 27 a 97), y por eso la reducción es polinomial con los números en binario. En unario, la salida mide casi exactamente $0{,}33 \cdot 10^{n+k}$: en la columna de cada variable suman dos números (el $y_i$ y el $z_i$) y la meta pone otro 1, y $2 + 1 = 3$ es el primer dígito.

### 3-PARTICIÓN al makespan: sí

Con la entrada de 3-PARTICIÓN **también en unario** (es lo que dice la hipótesis: todos los números de la entrada), la construcción del teorema 4 del capítulo 23 produce las tareas $t_i = a_i$, el número de máquinas $m = q$ y la meta $B$.

> **Proposición 5.** La salida mide $|I|_{\text{un}} + q$ símbolos, a lo sumo el doble de la entrada.

*Demostración.* Copia los $3q$ números y la meta $B$, que ya estaban escritos en unario, y añade el número $q$, que es a lo sumo $3q$, y el tamaño de la entrada es al menos $3q$ (un símbolo por número como mínimo). $\square$

Es lo que significa "la construcción copia los números y no los agranda" en la demostración del teorema 4: una reducción que no agranda los números es polinomial en unario, y lo es porque la entrada **ya tenía** esos números en unario. Garey y Johnson las llaman reducciones pseudopolinomiales, y son las que transportan la NP-dureza fuerte. El script mide la razón salida/entrada para $q$ de 2 a 10 con $B = 40$: se queda en 1,02.

(Si la entrada estuviera en binario y la salida en unario, la respuesta cambiaría, porque copiar un número de $b$ bits en unario ocupa $2^b$ símbolos. Pero ese no es el modelo de la hipótesis.)

![Gráfico con escala logarítmica vertical. La salida en unario de la reducción de 3-SAT a suma de subconjuntos, en rojo, sube en línea recta de 10 a la 8 en n igual a 3 hasta 10 a la 30 en n igual a 10, es decir, crece de forma exponencial. La de 3-PARTICIÓN al makespan, en azul, queda pegada al fondo cerca de 10 a la 2.](codigo/figuras/ej07_tamanos.svg)

## (c) El FPTAS de la mochila en este modelo

El FPTAS del capítulo 23 redondea cada valor a $v'_i = \lfloor n v_i / (\varepsilon\, v_{\max}) \rfloor$, resuelve exacto con la tabla por valores en $O(n \cdot V')$ con $V' \le n \lfloor n/\varepsilon \rfloor$, y devuelve el conjunto, de valor al menos $(1 - \varepsilon)\,\mathrm{OPT}$. Su tiempo es $O(n^3/\varepsilon)$ (teorema 2).

**Sigue siendo correcto y polinomial.** El redondeo no depende de cómo se escriben los números, y el tiempo es polinomial en $n$ y $1/\varepsilon$, y entonces en $|I|_{\text{un}}$ y $1/\varepsilon$. Cumple la definición de FPTAS en este modelo, también.

**Pero ya no hace falta.** Por el lema 1, la mochila está en P en unario: la tabla exacta cuesta $O(n \cdot V)$ con $V \le n\,v_{\max}$, es decir $O(n^2 v_{\max})$, y $v_{\max} \le |I|_{\text{un}}$. Un esquema de aproximación existe para dar algo cuando lo exacto es demasiado caro, y aquí lo exacto es polinomial. Concretamente:

1. **Más lento cuando $v_{\max} < n/\varepsilon$.** El FPTAS **infla** los valores: el objeto más valioso queda con $v' = \lfloor n/\varepsilon \rfloor$, que es mayor que $v_{\max}$ cuando los valores son menores que $n/\varepsilon$. La tabla del FPTAS tiene $n \cdot V'$ celdas contra las $n \cdot V$ de la exacta. En unario los valores son chicos, y es el caso habitual.
2. **El teorema 5 al revés.** Con $\varepsilon = 1/(n\,v_{\max} + 1)$ el FPTAS da el óptimo. Ese es un algoritmo exacto en $O(n^4 v_{\max})$, peor que la tabla de $O(n^2 v_{\max})$: ya lo decía el capítulo ("como algoritmo exacto es malo").
3. **La distinción desaparece.** En binario, la mochila es el mejor caso posible para un problema NP-duro: no se puede resolver exacto (si P ≠ NP), pero sí aproximar tanto como se quiera. En unario se puede resolver exacto, y el esquema de aproximación no aporta nada.

El script mide ambas tablas con $n = 30$ y valores de a lo sumo $n$:

```
     1/eps   celdas exactas   celdas FPTAS   t exacta (s)   t FPTAS (s)   FPTAS / opt
         2            10830          22770         0.0005        0.0036        1.000
         4            10830          45930         0.0005        0.0039        1.000
        10            10830         115320         0.0005        0.0109        1.000
        20            10830         231030         0.0005        0.0120        1.000
```

El FPTAS usa de 2 a 21 veces más celdas, y en las cuatro devuelve el valor exactamente óptimo (razón 1,000): con $\mu \le 1/2$ cada objeto pierde menos de $\mu$, y en estas instancias eso no cambió la respuesta. Si se fija $1/\varepsilon = 10$ y se sube $v_{\max}$, el cruce está donde predice la cuenta:

```
     vmax   exactas   FPTAS
        10      5340  159330
        30     13980  139530
       100     47760  143220
       300    151380  151380
      1000    543540  162690
      3000   1393740  138990
```

Con $v_{\max} = 300 = n/\varepsilon$ las dos tablas tienen exactamente las mismas celdas. A la izquierda gana la exacta, a la derecha el FPTAS, porque su tabla no depende de $v_{\max}$. Pero con números en unario, $v_{\max} = 3000$ ya son 3000 símbolos **por cada objeto grande**; la ganancia está en una región que el modelo excluye en la práctica, y aun ahí la tabla exacta sigue siendo polinomial.

![Gráfico con escalas logarítmicas. En azul, las celdas de la tabla exacta de la mochila con n igual a 30, que suben de unas 5 mil con vmax igual a 10 a casi un millón y medio con vmax igual a 3000. En naranja, las del FPTAS con 1/epsilon igual a 10, que se quedan casi planas cerca de 150 mil. Se cruzan en vmax igual a 300, igual a n sobre epsilon.](codigo/figuras/ej07_fptas.svg)

## Casos de prueba

[`codigo/ej07_unario.py`](codigo/ej07_unario.py) comprueba con `assert`:

1. **(a)** 400 instancias de suma de subconjuntos, partición y mochila contra la fuerza bruta, y que las celdas de la tabla son a lo sumo $nT$ y $nT \le |I|_{\text{un}}^2$.
2. **(a)** que el makespan con $m = q$ resuelve 3-PARTICIÓN en instancias de sí, y cuenta los estados.
3. **(b)** que la copia de la reducción coincide con 3-SAT en 120 fórmulas, y los tamaños en unario de las dos reducciones.
4. **(c)** que el FPTAS cumple $\mathrm{val} \ge (1 - \varepsilon)\,\mathrm{OPT}$ y que la tabla exacta es la óptima, y las celdas de ambos.

Salida del script:

```
(a) 400 instancias: suma de subconjuntos, partición y mochila coinciden con la fuerza bruta

    tabla de suma de subconjuntos con n números y T en unario: celdas <= n T
        n        T   tamaño unario   celdas    n*T
       10      150             461     1209   1500
       20      239             737     4322   4780
       40      476            1469    18127  19040
       80     1011            3114    78937  80880

    makespan con m = q máquinas sobre 3-PARTICIÓN de sí, B = 40 (todo en unario):
      q   tareas   estados de la tabla (máximo por capa)
      2        6          4
      3        9          6
      4       12         42
      5       15        130
      6       18        620

(b) 3-SAT -> suma de subconjuntos (base 10), m = 2n cláusulas; tamaño en unario de la salida
    (la copia de la reducción coincide con 3-SAT en 120 fórmulas pequeñas)
      n   cláusulas  dígitos   bits de T   símbolos en unario   unario / 10^(n+k)
      3          6        9          27            334111128           0.33
      4          8       12          37         333411111134           0.33
      5         10       15          47      333341111111140           0.33
      6         12       18          57   333334111111111146           0.33
      7         14       21          67 333333411111111111152           0.33
      8         16       24          77 333333341111111111111158           0.33
      9         18       27          87 333333334111111111111111164           0.33
     10         20       30          97 333333333411111111111111111170           0.33

    3-PARTICIÓN (unario) -> makespan (unario): tamaño de entrada y de salida
      q   símbolos de entrada   símbolos de salida   salida/entrada
      2                  126                  128          1.016
      3                  169                  172          1.018
      4                  212                  216          1.019
      5                  255                  260          1.020
      6                  298                  304          1.020
      7                  341                  348          1.021
      8                  384                  392          1.021
      9                  427                  436          1.021
     10                  470                  480          1.021

(c) mochila con valores en unario (vmax <= n): tabla exacta contra FPTAS, n = 30
     1/eps   celdas exactas   celdas FPTAS   t exacta (s)   t FPTAS (s)   FPTAS / opt
         2            10830          22770         0.0004        0.0032        1.000
         4            10830          45930         0.0004        0.0040        1.000
        10            10830         115320         0.0004        0.0096        1.000
        20            10830         231030         0.0004        0.0121        1.000
    el FPTAS usa más celdas que la tabla exacta en 4 de 4 valores de eps

    con 1/eps = 10 fijo y n = 30, ¿desde qué vmax gana el FPTAS?  (celdas)
     vmax   exactas   FPTAS
       10      5340  159330
       30     13980  139530
      100     47760  143220
      300    151380  151380
     1000    543540  162690
     3000   1393740  138990
```

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej07_unario.py
python3 codigo/ej07_figuras.py
```

## Conclusión

Con los números en unario, lo que tiene algoritmo pseudopolinomial pasa a P: suma de subconjuntos, partición y mochila, por sus tablas de $O(nT)$, $O(nT)$ y $O(nW)$. Lo que es fuertemente NP-duro sigue donde estaba, salvo que P = NP: 3-PARTICIÓN, el makespan con $m$ libre y el TSP con distancias 1 y 2. La reducción de 3-SAT a suma de subconjuntos deja de ser polinomial, porque su meta vale $10^{n+k}$, y no podía serlo, o 3-SAT estaría en P. La de 3-PARTICIÓN al makespan sigue siéndolo porque copia números sin agrandarlos. Y el FPTAS de la mochila sigue funcionando pero sobra: en unario hay algoritmo exacto polinomial, y mientras $v_{\max} < n/\varepsilon$ el FPTAS es más lento.
