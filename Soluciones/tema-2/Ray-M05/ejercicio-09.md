# Ejercicio 9. Quickselect, mediana de medianas y un híbrido

> **Enunciado.** [implementar y medir] (capítulos 6 y 8) (a) Corre quickselect 10 000 veces sobre una misma entrada de $n = 10^5$ elementos distintos buscando la mediana, y dibuja la distribución del número de comparaciones dividido entre $n$. Compara la fracción de corridas que pasan de $t$ veces la media con lo que permite Markov (capítulo 8, §7), para varios $t$. (b) Diseña un híbrido: quickselect que, si ya gastó $4n$ comparaciones, sigue con la mediana de las medianas del capítulo 6 sobre el pedazo que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también. (c) Mide el híbrido y los dos algoritmos originales con entradas al azar, ordenadas y con todas las claves iguales. ¿Qué hipótesis del capítulo 8 hace falta revisar en el último caso?

## Respuesta

El código está en `ejercicio-09.py` (`python ejercicio-09.py` imprime las tablas de abajo). Cuenta comparaciones: una por elemento no pivote en cada partición, y $7$ por cada grupo de cinco en la mediana de medianas. No hay figuras, la distribución va en una tabla de intervalos.

- **(a)** La media es $3.39n$ comparaciones, con desviación $0.98n$. Las fracciones que pasan de $t$ veces la media quedan muy por debajo de $1/t$ (por ejemplo, $0.0024$ frente a $0.5$ en $t = 2$).
- **(b)** El peor caso del híbrido es a lo sumo $(5 + C)\,n$, con $C$ la constante lineal de la mediana de medianas. El costo esperado es a lo sumo $(c + \tfrac{c}{4}(5+C))\,n$, con $c\,n$ la cota esperada de quickselect.
- **(c)** Con entradas al azar u ordenadas, el híbrido cuesta lo mismo que quickselect, $3.4n$ a $3.6n$. Con todas las claves iguales, quickselect de dos partes hace $0.375\,n^2$ comparaciones y el híbrido $8n$. La hipótesis que hay que revisar es que las claves son distintas.

### (a) Distribución de quickselect

Quickselect elige un pivote al azar, reparte el resto en menores y mayores o iguales, y sigue solo por el lado que contiene a la posición buscada.

n = 100000, 10000 corridas, mediana (k = 50000)

comparaciones / n: media 3.392, desviación 0.983, mínimo 1.520, máximo 7.883

| comparaciones / n | corridas |
|:--|--:|
| [0, 1.5) | 0 |
| [1.5, 2) | 504 |
| [2, 2.5) | 1350 |
| [2.5, 3) | 1997 |
| [3, 3.5) | 2064 |
| [3.5, 4) | 1670 |
| [4, 5) | 1727 |
| [5, 6) | 547 |
| [6, 8) | 141 |
| [8, 10) | 0 |
| [10, 20) | 0 |
| ≥ 20 | 0 |

| t | fracción de corridas > t · media | cota de Markov 1/t |
|--:|--:|--:|
| 1.25 | 0.1839 | 0.8000 |
| 1.5 | 0.0615 | 0.6667 |
| 2 | 0.0024 | 0.5000 |
| 3 | 0.0000 | 0.3333 |
| 4 | 0.0000 | 0.2500 |
| 5 | 0.0000 | 0.2000 |

El valor teórico para la mediana es $2(1+\ln 2)\,n \approx 3.386\,n$, y lo medido, $3.392\,n$, lo confirma. La distribución se concentra alrededor de la media, con una cola derecha corta (máximo $7.9n$). Markov, $\Pr[X \ge t\,\mathbb{E}X] \le 1/t$, solo usa que $X \ge 0$ y su media. Por eso queda lejos de la cola real: la cola real cae muy rápido y la cota cae como $1/t$.

### (b) El híbrido

```
hibrido(a, k):
    gastadas ← 0
    mientras |a| > 1:
        si gastadas ≥ 4n: devolver mediana_de_medianas(a, k)   # sobre lo que queda
        elegir pivote al azar, partir a, gastadas += |a| − 1
        a, k ← el lado que contiene a la posición k
    devolver a[0]
```

Sigue siendo correcto: en todo momento el elemento buscado es el $k$-ésimo menor del pedazo actual, y los dos algoritmos devuelven ese elemento.

**Peor caso.** El control se hace antes de cada partición, así que justo antes de la última partición de la primera fase se habían gastado menos de $4n$, y esa partición cuesta menos de $n$: la primera fase cuesta menos de $5n$. Después, la mediana de medianas corre sobre un pedazo de tamaño a lo sumo $n$ y cuesta a lo sumo $C\,n$ (capítulo 6). Total: a lo sumo $(5 + C)\,n$, sin importar el azar ni la entrada.

**Costo esperado.** Sea $X$ el número de comparaciones que haría quickselect puro con los mismos pivotes. Por el capítulo 8, $\mathbb{E}[X] \le c\,n$. Si $X \le 4n$, el híbrido nunca cambia de método y cuesta $X$. Si no, cuesta menos de $(5+C)n$, y eso ocurre solo si $X > 4n$, un evento de probabilidad a lo sumo $\mathbb{E}[X]/(4n) \le c/4$ por Markov. Entonces

$$
\mathbb{E}[H] \le \mathbb{E}[X] + \Pr[X > 4n]\,(5 + C)\,n \le \Bigl(c + \tfrac{c}{4}(5 + C)\Bigr)\,n = O(n).
$$

El híbrido no mejora el costo esperado: cambia un poco de esperado por garantía en el peor caso.

### (c) Los tres algoritmos con tres entradas

Para ordenar cada grupo de cinco se usan $7$ comparaciones. La columna "3 vías" es quickselect con partición en menores, iguales y mayores.

n = 10000, mediana, comparaciones / n (media de 100 corridas; la mediana de medianas no usa azar)

| entrada | quickselect | quickselect 3 vías | mediana de medianas | híbrido | corridas del híbrido que cambian de método |
|:--|--:|--:|--:|--:|--:|
| al azar | 3.38 | 3.41 | 7.63 | 3.59 | 26 de 100 |
| ordenada | 3.42 | 3.39 | 7.57 | 3.40 | 20 de 100 |
| todas iguales | 3750.25 | 1.00 | 3.00 | 8.00 | 20 de 20 |

Todas iguales, quickselect de dos partes: comparaciones / n² según n

| n | comparaciones | comparaciones / n² |
|--:|--:|--:|
| 1000 | 375,249 | 0.375 |
| 2000 | 1,500,499 | 0.375 |
| 4000 | 6,000,999 | 0.375 |
| 8000 | 24,001,999 | 0.375 |

Peor entrada del híbrido (todas iguales): máximo observado / n = 8.00

- **Al azar y ordenada.** Quickselect cuesta lo mismo en las dos, $3.4n$: el pivote es al azar, y el orden de la entrada no influye. La mediana de medianas cuesta unas $7.6n$ en ambas. El híbrido cuesta un $6\,\%$ más que quickselect en la entrada al azar, el precio del seguro: en una de cada cuatro corridas gasta más de $4n$ y cambia de método.
- **Todas iguales.** Quickselect de dos partes, que manda los iguales al pivote a un lado, deja siempre un solo elemento menos: hace $\tfrac{3}{8}n^2$ comparaciones, como muestra la segunda tabla ($0.375$ para todo $n$). El híbrido lo acota en $8n$ (los $\approx 5n$ de la primera fase y $3n$ de la mediana de medianas), y la partición en tres lo resuelve en $n$.

