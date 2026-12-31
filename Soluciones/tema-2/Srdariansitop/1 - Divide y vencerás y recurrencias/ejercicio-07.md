# Pregunta 7: 

Con el parámetro umbral de Karatsuba, mide para varios umbrales y varios n cuál es el mejor en tu máquina. ¿Coincide con el cruce de la figura 35? ¿Por qué no tendría que coincidir?

---

## Convenciones

Usamos el `karatsuba` de la §3 sin cambios, con su parámetro `umbral`: si el factor más largo tiene `n <= umbral` dígitos, la llamada usa la `escolar` de la §2; si no, parte y hace tres llamadas. `umbral=1` es Karatsuba puro y `umbral` $\ge n$ es la escolar. Los tiempos se miden como en la §5, con `time.perf_counter` y el mínimo de varias repeticiones, sobre números de $n$ dígitos al azar. Para que el ruido de la máquina moleste menos, el script intercala las mediciones (una ronda mide una vez cada umbral, y se repite) y apaga el recolector de basura mientras mide.

**Máquina.** Intel64 Family 6 Model 158 (un Intel Core de la familia Coffee Lake) con Windows 11 y Python 3.12.3. Todos los tiempos de esta solución son de la corrida guardada en `extra 07/salida.txt`. **Otra corrida da números algo distintos**, y eso es parte de la respuesta.

---

## Mide para varios umbrales y varios n cuál es el mejor

**El experimento.** 14 umbrales, de 1 a 256, y $n = 64, 128, 256, 512, 1024$. Tiempos en milisegundos (de `salida.txt`):

| $n$ | 1 | 4 | 8 | 16 | 24 | 32 | 48 | 64 | 96 | 128 | 256 | escolar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 64 | 11,06 | 2,57 | 1,41 | 1,07 | 0,95 | **0,90** | 1,00 | 1,16 | | | | 1,08 |
| 128 | 30,86 | 7,32 | 4,41 | 3,35 | 3,21 | 3,01 | **2,91** | 3,11 | 3,24 | 3,88 | | 3,93 |
| 256 | 84,29 | 21,40 | 13,50 | 10,09 | 9,33 | 9,19 | **9,06** | 9,75 | 9,98 | 11,45 | 16,37 | 16,39 |
| 512 | 257,59 | 66,41 | 42,57 | 32,22 | 29,43 | 28,86 | **28,44** | 30,28 | 31,30 | 35,41 | 46,14 | 72,14 |
| 1024 | 821,95 | 206,45 | 129,32 | 100,44 | 92,54 | 91,26 | **89,07** | 92,74 | 96,68 | 106,41 | 138,67 | 301,82 |

(Omitimos las columnas 2, 12 y 192, que están en `salida.txt` y no cambian la conclusión.)

**Resultado.** En esta máquina el mejor umbral es **48** para $n = 128$ hasta $1024$, y 32 para $n = 64$. El mínimo es plano: los umbrales que quedan a menos de un 10% del mejor son $\{24, 32, 48, 64\}$ para $n = 256$ y $512$, y $\{24, 32, 48, 64, 96\}$ para $n = 1024$. Lejos del mínimo el costo sube rápido por los dos lados: Karatsuba puro es 9 veces más lento que el mejor con $n = 1024$, y la escolar 3,4 veces.

**Lo que dice la tabla.**
1. *El mejor umbral casi no depende de $n$.* Con umbral $t$, todas las hojas del árbol tienen entre $t/2$ y $t$ dígitos, más o menos, sea cual sea $n$: el umbral elige **el tamaño de las hojas**, y el mejor tamaño de hoja es una propiedad de la máquina, no de $n$.
2. *Hay un tamaño desde el que conviene partir.* El script mide también una sola división (la raíz parte, y sus tres hijos van con la escolar) contra la escolar:

| $n$ | 4 | 8 | 16 | 24 | 32 | 48 | 64 | 128 | 256 |
|---|---|---|---|---|---|---|---|---|---|
| una división / escolar | 3,73 | 2,17 | 1,48 | 1,16 | 1,03 | **0,93** | 0,90 | 0,82 | 0,74 |

Partir una vez gana desde $n = 48$, y en todos los $n$ medidos mayores. Así que conviene partir solo los números de unos 48 dígitos o más, y eso es justo lo que hace el umbral 48 (o 32, que queda a menos del 10%).

**Un modelo que lo explica.** Sea $E(n) \approx \alpha n^2$ el tiempo de la escolar y $\beta n$ el trabajo propio de una división (`partir`, las tres sumas y restas, `desplazar` y crear las listas). Una división con los hijos por la escolar cuesta $3\alpha(n/2)^2 + \beta n$, y su razón contra la escolar es
$$\frac{3\alpha n^2/4 + \beta n}{\alpha n^2} = \frac34 + \frac{\beta/\alpha}{n}.$$
Partir gana si y solo si esa razón es menor que 1, es decir, si $n > n_1 := 4\beta/\alpha$. De la tabla, $\beta/\alpha \approx n\,(\text{razón} - 3/4)$ da $4 \cdot 2{,}98 \approx 11{,}9$ con $n = 4$, $16 \cdot 0{,}73 \approx 11{,}7$ con $n = 16$, $32 \cdot 0{,}28 \approx 9{,}0$ con $n = 32$ y $64 \cdot 0{,}15 \approx 9{,}6$ con $n = 64$. Con $\beta/\alpha$ entre 9 y 12, $n_1 = 4\beta/\alpha$ queda entre 36 y 48, que es donde está el mejor umbral medido. (El modelo ignora el dígito extra del acarreo y los términos de orden menor de la escolar, y por eso no es exacto: con $n = 256$ la razón medida ya baja de $3/4$.) La moraleja: el mejor umbral es el $n_1$ en que **una** división empieza a pagar, porque por encima de $n_1$ partir ahorra, y por debajo cuesta.

---

## ¿Coincide con el cruce de la figura 35?

**No.** El cruce de la figura 35 es 128: con umbral 16, Karatsuba le gana a la escolar desde 128 dígitos. El mejor umbral en esta máquina es 48. Y el cruce mismo, medido con el código de la §5 y la misma semilla, **no se repite**: en cinco corridas del experimento de la §5, una detrás de otra, salió

$$256,\ 256,\ 32,\ 128,\ 256 .$$

En la corrida 1 (figura 2), la escolar y el umbral 16 tardan $3{,}843$ y $4{,}311$ ms con 128 dígitos, y $16{,}885$ y $13{,}634$ ms con 256. Karatsuba puro pierde en todos los tamaños medidos en las cinco corridas, como en el libro.

---

## ¿Por qué no tendría que coincidir?

Hay cuatro razones, y la primera es la de fondo: **son dos preguntas distintas**.

**1. El cruce y el mejor umbral miden cosas diferentes.** El cruce de la figura 35 es el menor $n$ desde el que `karatsuba(umbral=16)` le gana a la escolar **en todo el árbol**. El mejor umbral es el tamaño desde el que **una** división paga. Con umbral 16 y $16 < n_1 \approx 48$, el algoritmo parte también números de 17 a 47 dígitos, donde partir **pierde** (la razón de la tabla es $1{,}03$ a $1{,}48$). Esas pérdidas se repiten en todas las llamadas de los niveles bajos, que son muchas, y solo se compensan con lo que ganan los niveles de arriba cuando $n$ es bastante más grande que $n_1$. Por eso el cruce de un híbrido con umbral **mal elegido** queda por encima de $n_1$: 128 en el libro, entre 128 y 256 en casi todas las corridas de aquí. Si el umbral fuera el bueno, el híbrido sería la escolar hasta $n_1$ y le ganaría desde ahí: el cruce de un híbrido con buen umbral **es** el mejor umbral. Esa es la única situación en que las dos cosas coinciden.

**2. El costo que cuenta el libro no es el que mide el reloj.** En multiplicaciones de un dígito, el modelo de la §4, el mejor umbral es **1**: con $n = 1024$, umbral 1 hace $115\,201$ multiplicaciones, umbral 48 hace $255\,126$ y la escolar $1\,048\,576$ (con $n = 256$, $12\,699$ contra $28\,329$ y $65\,536$). Cuanto más se parte, menos se multiplica. Pero el reloj cobra también las sumas, las restas, los desplazamientos y, sobre todo en Python, crear listas y hacer llamadas: con $n = 256$, umbral 1 hace $19\,048$ llamadas en 11 niveles y umbral 16 solo 229 en 6. Es lo que advertía el capítulo 1, §2 y §4, y lo que dice la §5: contar operaciones esconde constantes. El umbral óptimo es el punto en que esas constantes ($\beta$) dejan de pesar más que las multiplicaciones que se ahorran ($\alpha n^2/4$), y por eso depende del cociente $\beta/\alpha$.

**3. Ese cociente depende de la máquina.** $\alpha$ y $\beta$ dependen del procesador, de la versión de Python (cuánto cuesta una llamada, un `append`, un `%`), de la memoria caché y de la carga del sistema. El libro midió en otra máquina; con un intérprete más rápido para los bucles de la escolar, $\alpha$ baja y el umbral sube, y al revés. CPython, con dígitos de 30 bits en C, usa 70 dígitos internos (§5), que no tiene nada que ver con nuestras listas de dígitos decimales en Python.

**4. El cruce es una medición discreta y ruidosa.** La §5 solo mide potencias de 2 ($8, 16, \dots, 512$), así que el cruce solo puede valer una de ellas: el "verdadero" puede estar en cualquier punto entre la última potencia donde pierde y la primera donde gana. Además, cerca del cruce las dos curvas casi se tocan (en la corrida 1, con 128 dígitos, difieren un 12%), y una pausa del sistema operativo de unos milisegundos basta para mover el cruce una o dos potencias. Eso es lo que pasó en las cinco corridas: 256, 256, 32, 128 y 256. La función `cruce` además exige que el rápido gane **en todos** los tamaños siguientes, así que un solo tamaño ruidoso lo corre.

**Conclusión.** En esta máquina el mejor umbral para el `karatsuba` del capítulo es 48 (con un mínimo plano entre 24 y 64), casi igual para todos los $n$ de 128 a 1024, y coincide con el tamaño desde el que una sola división le gana a la escolar. No coincide con el cruce 128 de la figura 35, ni tendría por qué: el cruce mide cuándo le gana a la escolar un híbrido con umbral fijo 16, que parte números en los que partir no conviene. Además, en multiplicaciones el mejor umbral es 1 y en segundos es 48, porque el reloj cobra las constantes que el conteo esconde; esas constantes dependen de la máquina, y el cruce, medido solo en potencias de 2, cambia de una corrida a otra (256, 256, 32, 128 y 256 aquí).

## Código

`extra 07/generate.py` copia de la §2 y la §3 las funciones de dígitos, `escolar`, `partir` y `karatsuba`, y de la §5 `medir`, `cruce` y el experimento de la figura 35 con su semilla. Mide la tabla de umbrales con mediciones intercaladas, repite cinco veces el experimento de la §5, cuenta las multiplicaciones de un dígito por umbral y compara una sola división con la escolar. Guarda todo lo que imprime en `salida.txt`, de donde salen los números de esta solución. Como son tiempos, **otra corrida da números algo distintos**; lo que se repite es la forma de las curvas y el rango del mejor umbral.

**`fig1_tiempo_por_umbral.png` (Mide para varios umbrales).** El tiempo de cada umbral dividido por el del mejor, para cada $n$, con el umbral en escala logarítmica. La estrella marca el mejor umbral de cada $n$, y la línea punteada, el 10% por encima del mínimo. Todas las curvas tienen el fondo entre 24 y 64; el umbral 16 de la figura 35 (naranja) queda un poco a la izquierda.

**`fig2_figura35_rehecha.png` (¿Coincide con el cruce de la figura 35?).** La figura 35 rehecha con el mismo código y la misma semilla (corrida 1 de 5): la escolar, Karatsuba puro y Karatsuba con umbral 16. Marca el cruce de esta corrida (256) y el del libro (128), y el título da los cruces de las cinco corridas.

**`fig3_multiplicaciones_contra_segundos.png` (razón 2).** Para $n = 1024$, las multiplicaciones de un dígito (rojo, eje izquierdo) y los milisegundos (azul, eje derecho) de cada umbral. Las multiplicaciones son mínimas con umbral 1 y los segundos con umbral 48: el costo que cuenta la §4 y el que mide la §5 tienen el óptimo en lugares distintos.

**`fig4_una_division.png` (Un modelo que lo explica).** El tiempo de una sola división (tres hijos con la escolar) dividido por el de la escolar, según $n$. La curva se parece a $3/4 + (\beta/\alpha)/n$ y cruza el 1 entre 32 y 48: ese es el tamaño desde el que conviene partir, y es donde está el mejor umbral.

**`fig5_arbol_por_umbral.gif` (animación).** Para los mismos dos números de 256 dígitos, las llamadas de cada nivel de la recursión con umbral 1, 4, 16, 64 y 256, un umbral por fotograma. Con umbral 1 hay $19\,048$ llamadas y $12\,699$ multiplicaciones; con umbral 64, 25 llamadas y $33\,288$ multiplicaciones; con 256 (la escolar), una llamada y $65\,536$. Subir el umbral cambia muchas llamadas baratas en multiplicaciones por pocas llamadas caras.
