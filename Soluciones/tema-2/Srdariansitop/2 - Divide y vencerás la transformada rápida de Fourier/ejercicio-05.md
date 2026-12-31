# Pregunta 5: 

Multiplica enteros de un millón de dígitos con la FFT de punto flotante (puedes usar numpy.fft), agrupando los dígitos en base 10^(k). Mide, para k = 1, 2, ..., el error máximo antes de redondear y el primer k con el que el producto sale equivocado. (Desde Python 3.11, pasar de str a int con más de 4300 dígitos pide sys.set_int_max_str_digits(0).)


---

## Modelo

Un entero $x$ de $D$ dígitos decimales se escribe en base $B = 10^k$ partiendo el string desde la derecha en bloques de $k$ dígitos: $x = \sum_i a_i B^i$ con $0 \le a_i < B$, unidades primero (como en la §12). Con $y = \sum_j b_j B^j$, el producto es $xy = \sum_l c_l B^l$ con $c = a * b$ (convolución), y los $c_l$ pueden pasar de $B$: al final se **propagan los acarreos** ($c_l + \text{acarreo} = q B + r$, se escribe $r$ y se arrastra $q$).

La convolución se hace como `multiplicar` de la §6, pero con `numpy.fft`: `rfft` de tamaño $N$ (la menor potencia de dos $\ge m = n_A + n_B - 1$) de cada factor, producto punto a punto, `irfft` de tamaño $N$ y `round`. `rfft` e `irfft` son la FFT para entradas reales (calculan la mitad de los valores, porque los otros son conjugados), con la misma aritmética de `float` de 53 bits de mantisa que `con_floats` de la §10.

El experimento usa $x, y$ de $D = 10^6$ dígitos al azar (semilla fija), y para cada $k$ mide:
- el **error máximo antes de redondear**, $\max_l |\tilde c_l - c_l|$, donde $\tilde c_l$ es el float que sale de `irfft` y $c_l$ el coeficiente exacto;
- cuántos coeficientes redondean a un entero equivocado, y si el producto final (con acarreos) coincide con el `*` de Python.

**Los coeficientes exactos.** No se pueden sacar de la misma FFT. El script parte cada coeficiente en trozos de 3 dígitos, $a_i = \sum_s a_i^{(s)} 10^{3s}$, y hace las convoluciones de los trozos, donde todo vale a lo sumo $\sim 10^{12}$ y el error queda debajo de $5 \cdot 10^{-5}$, lejos de $1/2$. Los combina con enteros de Python. El resultado se certifica dos veces: evaluando en dos puntos al azar módulo $998244353$ ($C(r) = A(r)B(r)$, como en la §12) y comprobando que, con acarreos, da exactamente el producto de Python (2 000 000 de dígitos).

---

## Mide el error máximo antes de redondear para k = 1, 2, ...

Salida del script (los errores no dependen del momento de la corrida: con la misma semilla y la misma versión de numpy, 1.26.4, salen los mismos números; solo cambian los tiempos):

| $k$ | coeficientes por factor | $N$ | error máximo | mal redondeados | producto | mayor $c_l$ | $C(1)$ |
|---|---|---|---|---|---|---|---|
| 1 | 1 000 000 | $2^{21}$ | $1{,}5 \cdot 10^{-8}$ | 0 | correcto | $2{,}03 \cdot 10^{7}$ | $2{,}03 \cdot 10^{13}$ |
| 2 | 500 000 | $2^{20}$ | $4{,}8 \cdot 10^{-7}$ | 0 | correcto | $1{,}23 \cdot 10^{9}$ | $6{,}12 \cdot 10^{14}$ |
| 3 | 333 334 | $2^{20}$ | $4{,}6 \cdot 10^{-5}$ | 0 | correcto | $8{,}33 \cdot 10^{10}$ | $2{,}77 \cdot 10^{16}$ |
| 4 | 250 000 | $2^{19}$ | $3{,}9 \cdot 10^{-3}$ | 0 | correcto | $6{,}25 \cdot 10^{12}$ | $1{,}56 \cdot 10^{18}$ |
| 5 | 200 000 | $2^{19}$ | $0{,}25$ | 0 | correcto | $5{,}01 \cdot 10^{14}$ | $1{,}00 \cdot 10^{20}$ |
| 6 | 166 667 | $2^{19}$ | $30$ | 316 423 | **equivocado** | $4{,}17 \cdot 10^{16}$ | $6{,}94 \cdot 10^{21}$ |
| 7 | 142 858 | $2^{19}$ | $2550$ | 285 414 | **equivocado** | $3{,}59 \cdot 10^{18}$ | $5{,}11 \cdot 10^{23}$ |

(Con $k = 7$ el último bloque tiene menos de 7 dígitos, y por eso hay $\lceil 10^6/7 \rceil = 142\,858$ coeficientes.) El error crece unas 100 veces por cada dígito más en el bloque, porque los $c_l$ crecen como $B^2 = 10^{2k}$, mientras que $N$ apenas cambia (de $2^{21}$ a $2^{19}$).

**El error es relativo al tamaño de los coeficientes.** El cociente entre el error máximo y el mayor coeficiente fue, para $k = 1, \dots, 7$: $7{,}4$; $3{,}9$; $5{,}5$; $6{,}3$; $5{,}0$; $7{,}2$ y $7{,}1 \cdot 10^{-16}$. Siempre unas pocas veces el épsilon de la máquina, $2^{-52} \approx 2{,}2 \cdot 10^{-16}$. Es lo que se espera si cada coeficiente sale con unos pocos bits finales equivocados en una escala del orden del mayor de ellos. Como en la §10, es una explicación del orden de magnitud, no una cota: lo que se afirma es lo medido.

---

## El primer k con el que el producto sale equivocado

**Con un millón de dígitos, el primer $k$ que falla es $k = 6$.** Hasta $k = 5$, el error máximo queda por debajo de $1/2$ ($0{,}25$ con $k = 5$, la mitad del margen) y todos los coeficientes redondean bien. Con $k = 6$ el error es 30 y 316 423 coeficientes, casi todos, redondean a un entero equivocado.

**Por qué $k = 6$ no podía salir bien.** La explicación anterior es solo empírica, pero para $k = 6$ hay un argumento que no depende de cómo se acumula el error.

**Lema.** Si un coeficiente exacto $c_l$ no es representable como float de doble precisión (por ejemplo, un entero impar mayor que $2^{53}$), ningún float $\tilde c_l$ cumple `round(`$\tilde c_l$`)` $= c_l$.

*Prueba.* 1. Un float $\tilde c$ con $|\tilde c| \ge 2^{52}$ es entero: con 53 bits de mantisa, el espacio entre floats consecutivos en $[2^{e}, 2^{e+1})$ es $2^{e-52} \ge 1$. 2. Entonces `round(`$\tilde c$`)` es el entero $\tilde c$ mismo, que es representable. 3. Si $|\tilde c| < 2^{52}$, `round` da un entero de módulo $\le 2^{52} < c_l$. En los dos casos el resultado es distinto de $c_l$. (Entre $2^{53}$ y $2^{54}$ los floats son los pares; los impares no se pueden representar.) $\square$

Con $k = 6$, el mayor coeficiente es $4{,}17 \cdot 10^{16} \approx 4{,}6 \cdot 2^{53}$: el **resultado** ya no cabe exacto en un float, a diferencia de la figura de la §10, donde $2{,}07 \cdot 10^{15}$ era una cuarta parte de $2^{53}$ y lo que no cabía eran los valores intermedios. El script cuenta 261 141 coeficientes exactos mayores que $2^{53}$, y de ellos 183 574 no son representables: por el lema, esos salen mal con **cualquier** FFT de doble precisión, por buena que sea. Con $k = 7$ son 281 912 de 284 994. Cuando un coeficiente $c_l$ es una suma de $n$ productos de bloques, el mayor es del orden de $n B^2/4$ (en promedio, cada bloque vale $B/2$). Con $n \approx 1{,}7 \cdot 10^5$ y $B = 10^6$ son $\approx 4 \cdot 10^{16}$, como se midió. Para que el resultado quepa hace falta $n B^2 / 4 \lesssim 2^{53}$, y eso, con $n = D/k$, ya falla en $k = 6$ con un millón de dígitos.

**Y por qué $k = 5$ salió bien, pero por poco.** Su mayor coeficiente ($5{,}0 \cdot 10^{14}$) es el $5{,}6\,\%$ de $2^{53}$, así que cabe, y el error ($0{,}25$) queda en la mitad del margen de $1/2$. Ese margen no es una garantía: con más dígitos (más $n$, más $N$) el error crece, y $k = 5$ terminaría fallando también. El valor intermedio más grande, $C(1) = A(1)B(1)$ (§10), ya pasa de $2^{53}$ desde $k = 3$ ($2{,}77 \cdot 10^{16}$) sin que eso rompa nada: lo que importa es el error final de cada coeficiente, no el mayor número que se toca.

**Costo.** Las tres FFT de numpy tardaron entre $0{,}05$ y $0{,}3$ s (más con $k = 1$, que usa $N = 2^{21}$, y lo mismo, $N = 2^{19}$, de $k = 4$ a $k = 7$). Agrupar en $k = 5$ en lugar de $k = 1$ usa 5 veces menos coeficientes, y $N$ baja de $2^{21}$ a $2^{19}$.

**Conclusión.** Con enteros de un millón de dígitos y `numpy.fft` en doble precisión, el error antes de redondear fue $1{,}5 \cdot 10^{-8}$, $4{,}8 \cdot 10^{-7}$, $4{,}6 \cdot 10^{-5}$, $3{,}9 \cdot 10^{-3}$ y $0{,}25$ para $k = 1$ a $5$, siempre unas pocas veces $2^{-52}$ por el mayor coeficiente. El primer $k$ con el producto equivocado es $k = 6$ (error 30, y 316 423 coeficientes mal redondeados). Ahí ni siquiera el resultado cabe en un float: hay coeficientes mayores que $2^{53}$ que no son representables, y por el lema ningún redondeo puede darlos. La base más grande que sirve a este tamaño es $10^5$, y con margen justo.

## Código

`extra 05/generate.py` genera los dos enteros de $10^6$ dígitos (semilla 5), agrupa, hace la convolución con `numpy.fft.rfft` e `irfft`, calcula los coeficientes exactos por trozos de 3 dígitos y los certifica (evaluación módulo $998244353$ y comparación con el `*` de Python). Mide el error con aritmética exacta (`fractions.Fraction` para los coeficientes mayores que $2^{53}$, donde convertir el exacto a float ya redondea), cuenta los mal redondeados y los no representables, y guarda la salida en `salida.txt`. Tarda unos 25 s.

**`fig1_error_por_k.png` (Mide el error máximo...).** El error máximo antes de redondear según $k$, en escala logarítmica, con la línea de $1/2$: los puntos azules (producto correcto) quedan debajo y los rojos ($k = 6, 7$), encima. La recta muestra los dos órdenes de magnitud por dígito.

**`fig2_tamanos_y_tiempo.png` (El primer k...).** A la izquierda, el mayor coeficiente del producto y $C(1)$, contra $2^{53}$: el mayor coeficiente cruza la línea entre $k = 5$ y $k = 6$, justo donde empieza a fallar. A la derecha, el tiempo de las tres FFT con su $N$.

**`fig3_histograma_de_errores.gif` (animación).** Para cada $k$, el histograma de $|\tilde c_l - c_l|$ de todos los coeficientes: la nube se corre hacia la derecha unos dos órdenes de magnitud por fotograma y cruza la línea de $1/2$ en $k = 6$. Respalda la medición, pero la explicación de $k = 6$ es el lema.
