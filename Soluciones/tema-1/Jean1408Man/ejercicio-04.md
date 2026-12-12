# Ejercicio 4: el contador binario en una máquina de Turing

## Enunciado

★★ El contador binario en una máquina de Turing, del ejercicio 7 de la conferencia 1.
Demuestra con un potencial que $m$ incrementos desde 0 cuestan $O(m)$ pasos en total,
aunque uno solo pueda costar $\Theta(\log m)$. Es la pregunta que la conferencia 1 dejó
abierta. (C1, C4)

## Respuesta corta

- Un incremento sobre un número $x$ que termina en $t$ unos cuesta exactamente $2t + 2$
  pasos: $t + 1$ para llevar el acarreo y $t + 1$ para volver al bit menos significativo.
- **Potencial:** $\Phi = 2 \cdot (\text{cantidad de unos en la cinta})$.
- **Costo amortizado:** exactamente $4$ en cada incremento.
- **Total:** $m$ incrementos desde 0 cuestan exactamente $4m - 2\,s_2(m) \le 4m$ pasos,
  donde $s_2(m)$ es la cantidad de unos de $m$ en binario.
- **Un solo incremento** puede costar $2\lfloor \log_2 m \rfloor + 2 = \Theta(\log m)$, por
  ejemplo $0111\cdots1 + 1$.
- **La deuda que mide $\Phi$:** cada 1 de la cinta es un acarreo pendiente. Algún incremento
  futuro va a tener que pasar por encima de él **dos veces**: una para convertirlo en 0 y otra
  al volver. Por eso cada 1 vale 2.

## La máquina

**Convenciones.** Alfabeto de cinta $\{0, 1, \sqcup\}$, donde $\sqcup$ es el blanco. El
número se escribe en binario, con el bit más significativo a la izquierda y el menos
significativo (LSB) a la derecha, sin ceros a la izquierda. El 0 se escribe como una celda
con `0`. Numeramos las celdas respecto del LSB: la posición 0 es el LSB, la posición $j$ es
el bit de peso $2^j$ (hacia la izquierda), y la posición $-1$ es el blanco a la derecha del
LSB. Cada aplicación de la función de transición es un **paso**. El cabezal empieza en el
LSB y tiene que terminar en él.

| Estado | Lee | Escribe | Mueve | Nuevo estado | Significado |
|:---|:---|:---|:---|:---|:---|
| acarreo | `1` | `0` | izquierda | acarreo | $1 + 1 = 10$: el acarreo sigue |
| acarreo | `0` | `1` | derecha | regreso | $0 + 1 = 1$: se acaba el acarreo |
| acarreo | $\sqcup$ | `1` | derecha | regreso | el número crece un bit |
| regreso | `0` o `1` | igual | derecha | regreso | volver hacia el LSB |
| regreso | $\sqcup$ | $\sqcup$ | izquierda | fin | se pasó el LSB: retroceder y parar |

La implementación y el simulador están en
[`codigo/ej04_contador_turing.py`](codigo/ej04_contador_turing.py).

### Costo de un incremento

Sea $t(x)$ la cantidad de **unos finales** de $x$: el mayor $t$ tal que los bits de las
posiciones $0, \dots, t-1$ valen 1.

> **Lema 1.** Sobre la cinta con $x$ escrito, la máquina deja escrito $x + 1$, termina con el
> cabezal en el LSB y da exactamente $2\,t(x) + 2$ pasos.

*Demostración.* Sea $t = t(x)$.

- **Acarreo.** En las posiciones $0, \dots, t-1$ la máquina lee 1, escribe 0 y va a la
  izquierda: $t$ pasos. En la posición $t$ lee `0`, o $\sqcup$ si $x = 2^t - 1$, escribe `1` y
  va a la derecha: 1 paso. La cinta queda con los bits de $x$ en las posiciones mayores que
  $t$, un 1 en la posición $t$ y ceros debajo. Eso es $x + 1$, porque sumarle 1 a
  $\cdots 0\,1^t$ da $\cdots 1\,0^t$.
- **Regreso.** El cabezal está en la posición $t - 1$. Recorre hacia la derecha las
  posiciones $t - 1, \dots, 0$ ($t$ pasos), lee el blanco de la posición $-1$, retrocede y
  para (1 paso). Termina en la posición 0.

En total, $(t + 1) + (t + 1) = 2t + 2$ pasos. $\square$

La figura muestra los seis pasos de $1011 + 1 = 1100$, donde $t = 2$:

![La cinta antes y después de sumar 1 a 1011, con el recorrido del cabezal. Los pasos 1 a 3 llevan el acarreo hacia la izquierda; los pasos 4 a 6 vuelven al bit menos significativo.](codigo/figuras/ej04_cinta.svg)

### Un incremento puede ser caro

Si $x = 2^k - 1$ (todos unos), entonces $t(x) = k$ y el incremento cuesta $2k + 2$ pasos. Entre
los $m$ primeros incrementos, que se aplican a $x = 0, 1, \dots, m - 1$, el número
$2^k - 1$ con $k = \lfloor \log_2 m \rfloor$ aparece, porque $2^k - 1 \le m - 1$. Por tanto el
incremento más caro cuesta

$$
2 \lfloor \log_2 m \rfloor + 2 = \Theta(\log m).
$$

Multiplicar este peor caso por $m$ da la cota $O(m \log m)$ para el total. Es correcta, pero
no es ajustada: los incrementos caros son raros.

## Idea intuitiva

Un incremento caro es el que encuentra muchos unos al final. Pero esos unos no aparecieron
gratis: cada uno lo escribió un incremento anterior, que fue barato. La idea del potencial
es que **cada incremento, al escribir un 1, deje pagado el trabajo que ese 1 va a costar en
el futuro**. Cuando un acarreo largo pasa por encima de $t$ unos, usa lo que esos unos
tenían ahorrado.

¿Cuánto cuesta en el futuro un 1? Cuando un acarreo lo alcanza, la máquina pasa por su celda
**dos veces**: una al ir hacia la izquierda, convirtiéndolo en 0, y otra al volver hacia el
LSB. Por eso cada 1 tiene que guardar 2 pasos de ahorro.

## La demostración con el potencial

> **Potencial.** $\Phi = 2 \cdot U$, donde $U$ es la cantidad de unos escritos en la cinta.

**Las dos condiciones del método.**

- $\Phi \ge 0$ siempre.
- Al empezar, la cinta tiene `0`, así que $\Phi_0 = 0$. Por tanto **el potencial termina al
  menos donde empezó**: $\Phi_m \ge 0 = \Phi_0$.

> **Lema 2.** El costo amortizado de cada incremento es exactamente 4.

*Demostración.* Sea $t = t(x)$. Por el lema 1, el costo real es $c = 2t + 2$. En la cinta, los
$t$ unos finales pasan a ser ceros y la posición $t$, que tenía un 0 o un blanco, pasa a
tener un 1. Ninguna otra celda cambia. Entonces $\Delta U = 1 - t$, así que
$\Delta\Phi = 2 - 2t$, y

$$
\hat c = c + \Delta\Phi = (2t + 2) + (2 - 2t) = 4. \qquad \square
$$

> **Teorema.** $m$ incrementos desde 0 cuestan exactamente $4m - 2\,s_2(m)$ pasos, y en
> particular a lo sumo $4m = O(m)$.

*Demostración.* Sumando $\hat c_i = c_i + \Phi_i - \Phi_{i-1}$ para $i = 1, \dots, m$, los
potenciales se cancelan en cadena:

$$
\sum_{i=1}^{m} c_i = \sum_{i=1}^{m} \hat c_i - \Phi_m + \Phi_0 = 4m - \Phi_m.
$$

Después de $m$ incrementos desde 0, la cinta tiene escrito $m$, que tiene $s_2(m)$ unos.
Entonces $\Phi_m = 2\,s_2(m)$, y el total es $4m - 2\,s_2(m)$. Como $\Phi_m \ge 0$, es a lo sumo
$4m$. $\blacksquare$

Es decir: **aunque un incremento cueste $\Theta(\log m)$, el promedio sobre cualquier
secuencia de $m$ incrementos desde 0 es menor que 4.** La cuenta da el valor exacto, no solo
una cota, porque el costo amortizado sale constante y $\Phi_m$ se puede calcular.

La figura muestra los primeros 64 incrementos. Cada pico del costo real (las barras) coincide
con una caída del potencial (la escalera) del mismo tamaño, y la suma de los dos es siempre 4:

![Costo real de los primeros 64 incrementos (barras), potencial Φ después de cada uno (escalera) y costo amortizado constante 4 (línea discontinua). Cuando un incremento es caro, el potencial baja lo mismo que sube el costo.](codigo/figuras/ej04_potencial.svg)

### La misma cuenta como ahorro (método contable)

El potencial se puede leer como una cuenta de ahorro: cada incremento paga 4 y cada 1 de la
cinta guarda 2.

- Los $t$ unos finales pagan, con sus 2 pasos ahorrados, el paso de ida (convertirlos en 0)
  y el paso de vuelta sobre su celda: $2t$ pasos.
- De los 4 que paga el incremento, 2 cubren los dos pasos que no son sobre esos unos (escribir
  el 1 en la posición $t$ y leer el blanco final), y los otros 2 quedan ahorrados en el 1
  nuevo.

### Por qué el factor 2

Con $\Phi = U$, un solo crédito por 1, el costo amortizado sería
$(2t + 2) + (1 - t) = t + 3$, que no es constante. El factor 2 no es arbitrario: es el número
de veces que la máquina pasa por cada celda de la cola de unos. Si la máquina no tuviera que
volver al LSB, cada 1 se pisaría una sola vez, y bastaría $\Phi = U$ con costo amortizado 2,
como en el contador binario de la RAM.

### Comprobación por el método agregado

El mismo valor sale contando directamente:
$\sum_{x=0}^{m-1} t(x) = \sum_{j \ge 1} \lfloor m / 2^j \rfloor = m - s_2(m)$, porque $t(x) \ge j$
exactamente cuando los $j$ bits más bajos de $x$ son 1, y eso pasa una vez en cada bloque de
$2^j$ números consecutivos. Entonces el total es
$\sum (2t(x) + 2) = 2(m - s_2(m)) + 2m = 4m - 2\,s_2(m)$, igual que con el potencial. El
potencial llega al mismo resultado sin calcular ninguna suma.

## Cuándo la amortización no ayuda: el cabezal en el otro extremo

El enunciado pide que el cabezal empiece y termine en el **LSB**, y eso es lo que hace barato
el incremento típico. Si el cabezal tuviera que empezar y terminar en el bit **más
significativo**, cada incremento tendría que ir hasta el LSB y volver: al menos $2\ell(x)$
pasos, donde $\ell(x) = \lfloor \log_2 x \rfloor + 1$ es la cantidad de bits. Entonces el
total es al menos

$$
\sum_{x=1}^{m-1} 2\ell(x) \ \ge\ 2 \sum_{x=1}^{m-1} \log_2 x = \Theta(m \log m),
$$

y ningún potencial puede bajarlo, porque el costo amortizado acota la suma de los costos
reales, y aquí **todos** los incrementos son caros. La amortización sirve cuando las
operaciones caras son raras, no cuando todas lo son. El script simula también esta variante:

![Pasos por incremento, en promedio, para m incrementos desde 0. Con el cabezal en el LSB el promedio tiende a 4; con el cabezal en el bit más significativo crece como 2 log₂ m.](codigo/figuras/ej04_total.svg)

## Casos de prueba

[`codigo/ej04_contador_turing.py`](codigo/ej04_contador_turing.py) simula la máquina celda a
celda y comprueba con `assert`:

1. **Casos a mano:** $0 \to 1$ en 2 pasos, $1 \to 10$ en 4, $1011 \to 1100$ en 6,
   $111 \to 1000$ en 8 y $100 \to 101$ en 2, siempre terminando en el LSB.
2. **Lema 1:** en 5000 incrementos desde 0, cada uno escribe $x + 1$, termina en el LSB y da
   $2t(x) + 2$ pasos.
3. **Lema 2:** en cada uno de esos incrementos, $c + \Phi_{\text{después}} - \Phi_{\text{antes}} = 4$.
4. **Teorema:** para cada $m \le 5000$, el total es exactamente $4m - 2\,s_2(m) \le 4m$.
5. **Peor caso de un incremento:** para cada $m \le 5000$, el más caro de los $m$ primeros
   cuesta $2\lfloor \log_2 m \rfloor + 2$.
6. **Variante con el cabezal en el bit más significativo:** suma bien y termina en ese bit, y
   el promedio por incremento crece con $m$.

La traza de $1011 + 1$ y la tabla de los primeros incrementos:

```
Traza de una aplicación: 1011 + 1 (posición 0 = LSB, negativas a la izquierda)
  paso 1: posición  0, lee 1, escribe 0
  paso 2: posición -1, lee 1, escribe 0
  paso 3: posición -2, lee 0, escribe 1
  paso 4: posición -1, lee 0, escribe 0
  paso 5: posición  0, lee 0, escribe 0
  paso 6: posición  1, lee _, escribe _
  resultado 1100

   x  binario  t(x)  pasos  Φ antes  Φ después  amortizado
   0        0     0      2        0          2           4
   1        1     1      4        2          2           4
   2       10     0      2        2          4           4
   3       11     2      6        4          2           4
   4      100     0      2        2          4           4
   5      101     1      4        4          4           4
   6      110     0      2        4          6           4
   7      111     3      8        6          2           4
   8     1000     0      2        2          4           4
   9     1001     1      4        4          4           4
  10     1010     0      2        4          6           4
  11     1011     2      6        6          4           4
  12     1100     0      2        4          6           4
  13     1101     1      4        6          6           4
  14     1110     0      2        6          8           4
  15     1111     4     10        8          2           4
```

Y el total para varios $m$, con la variante MSB al lado:

```
       m  total LSB  4m - 2 s2(m)  total/m  más caro  total MSB   MSB/m
      10         36            36    3.600         8         75    7.50
     100        394           394    3.940        14      1,354   13.54
    1000      3,988         3,988    3.988        20     19,965   19.96
    4096     16,382        16,382    4.000        26     98,320   24.00
   10000     39,990        39,990    3.999        28    267,249   26.72
   65536    262,142       262,142    4.000        34  2,097,172   32.00
```

Con $m = 65\,536$ el incremento más caro cuesta 34 pasos, pero el promedio es 4.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej04_contador_turing.py
python3 codigo/ej04_figuras.py
```

## Conclusión

- Un incremento cuesta $2t(x) + 2$ pasos, y puede llegar a $2\lfloor \log_2 m \rfloor + 2$.
- Con $\Phi = 2 \cdot (\text{unos en la cinta})$ el costo amortizado es exactamente 4, porque
  los $t$ unos que borra un acarreo largo liberan $2t$, justo lo que cuesta pasar dos veces
  sobre ellos.
- Como $\Phi_0 = 0 \le \Phi_m$, $m$ incrementos desde 0 cuestan a lo sumo $4m = O(m)$, y de
  hecho exactamente $4m - 2\,s_2(m)$.
- La deuda que mide el potencial son los acarreos pendientes, que valen dos pasos cada uno
  porque la máquina tiene que volver al LSB. Si el cabezal estuviera en el otro extremo,
  todos los incrementos serían caros y el total sería $\Theta(m \log m)$: la amortización
  solo reparte el costo de operaciones caras que son raras.
