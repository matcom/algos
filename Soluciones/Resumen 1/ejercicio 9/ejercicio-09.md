# Ejercicio 9 — Una mezcla «optimizada»

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★ · usa la conferencia 5*

## Enunciado

Texto leído directamente de la imagen de la página 4 de `resumen.pdf`:

> Una mezcla "optimizada" de dos listas ordenadas de largo $n$ deja de comparar cuando a la primera lista le queda un solo elemento, y lo pone al final. Cuenta cuántas comparaciones hace en el peor caso. Sin probarla, usa la sección 6 de la conferencia 5 para decidir si es correcta, y construye con el adversario la entrada en la que falla. (C5)

Son tres preguntas, y el ejercicio las pone en este orden a propósito: contar, decidir *sin correr nada* y, solo entonces, construir la entrada que lo demuestra.

## Respuesta

| Pregunta | Respuesta |
|---|---|
| ¿Cuántas comparaciones hace en el peor caso? | $\mathbf{2n-2}$ (una menos que la mezcla estándar, que hace $2n-1$) |
| ¿Es correcta? | **No.** Hace menos de $2n-1$ comparaciones, y la sección 6 de la conferencia 5 demuestra que *toda* mezcla correcta necesita $2n-1$ en el peor caso |
| ¿Dónde falla? | En la entrada intercalada $a_1<b_1<a_2<b_2<\dots<a_n<b_n$, donde nunca compara los dos últimos pares de vecinos, $(b_{n-1},a_n)$ y $(a_n,b_n)$. Ejemplo mínimo: $A=[1,3]$, $B=[2,4]$ da $[1,2,\mathbf{4},\mathbf{3}]$ |

Además, el análisis permite decir con exactitud *cuándo* falla (sección 4): **la mezcla es correcta si y solo si el máximo está en $A$**, es decir, falla en exactamente la mitad de las entradas posibles. Y eso explica por qué una batería de pruebas puede darla por buena (sección 5).

Todo el código, las figuras y las pruebas están en esta carpeta; al final hay una tabla con los archivos.

---

## 0. Qué hace exactamente el algoritmo

La mezcla estándar compara las cabezas de las dos listas mientras ninguna se agote; cada comparación saca un elemento a la salida. La «optimizada» corta antes. Mi lectura del enunciado, que es la única que da un algoritmo con sentido:

```python
def mezcla_optimizada(A, B, menor):
    i = j = 0
    R = []
    while len(A) - i >= 2 and j < len(B):   # ← deja de comparar cuando a A le queda UN elemento
        if menor(A[i], B[j]):
            R.append(A[i]); i += 1
        else:
            R.append(B[j]); j += 1
    return R + B[j:] + A[i:]                # ese elemento va AL FINAL, detrás de lo que quede de B
```

- «**La primera lista**» es $A$. El ciclo corre mientras a $A$ le quedan **al menos dos** elementos y a $B$ le queda alguno (en la estándar la condición sería «le queda alguno»).
- «**Lo pone al final**» es al final de la salida, sin compararlo con nada: después de $R$ y de todo lo que quede de $B$.
- Si $B$ se agota antes de que a $A$ le quede uno solo, no hay nada que optimizar y queda $A[i:]$ (varios elementos), exactamente como en la estándar.
- Con $n=1$ el ciclo no corre ni una vez: a $A$ ya le queda un solo elemento.

Hasta el último paso, el ciclo mantiene el mismo invariante que la estándar: *$R$ contiene los $i+j$ menores elementos, ordenados*. La «optimización» se apoya en una suposición que nadie comprueba: que el elemento solitario de $A$ es mayor que todo lo que queda en $B$. De eso trata todo el ejercicio.

**Modelo.** Como en la conferencia 5, el algoritmo solo toca los valores preguntando «¿$x<y$?». En el código, los elementos son objetos que solo se pueden comparar a través de un `Oraculo` que cuenta y registra cada pregunta (`ej09_mezcla.py`). Así el conteo de comparaciones no depende de cómo esté escrito nada más. Trabajo con elementos distintos; los empates se discuten en la sección 5.

---

## 1. Cuántas comparaciones hace en el peor caso

**Afirmación.** El peor caso es exactamente $2n-2$.

**Cota superior.** En cada vuelta del ciclo se hace **una** comparación y sale **un** elemento. Así que las comparaciones son iguales a los elementos sacados *dentro del ciclo*. El ciclo termina en una de dos situaciones, y no puede ocurrir ninguna otra:

- **(i) A $A$ le queda un solo elemento.** Se sacaron $n-1$ elementos de $A$ y $k$ de $B$, con $k\le n-1$: el caso $k=n$ no puede darse, porque la comparación anterior habría salido del estado $(|A_\text{resto}|,|B_\text{resto}|)=(2,1)$ y saca un elemento de $A$ (queda $(1,1)$, es decir $k=n-1$) o el de $B$ (queda $(2,0)$, que es el caso (ii)), pero nunca los dos. Comparaciones: $(n-1)+k\le 2n-2$.
- **(ii) A $B$ se le agota con $|A_\text{resto}|\ge 2$.** Se sacaron los $n$ elementos de $B$ y $i\le n-2$ de $A$. Comparaciones: $n+i\le 2n-2$.

En ambos casos, a lo sumo $2n-2$. $\square$

**Se alcanza.** Para $n\ge 2$ hace falta una entrada de tipo (ii) con $i=n-2$, o de tipo (i) con $k=n-1$. Un ejemplo del primer tipo, donde $B$ se agota con dos elementos de $A$ todavía sin sacar:

$$a_1<b_1<a_2<b_2<\dots<a_{n-2}<b_{n-2}<b_{n-1}<b_n<a_{n-1}<a_n .$$

Se hacen $n$ comparaciones para sacar los $n$ elementos de $B$, más $n-2$ para sacar $a_1,\dots,a_{n-2}$ por el camino: $2n-2$. (Para $n=1$ el peor caso es $0=2n-2$, porque no hay ninguna comparación.)

**Comprobación por fuerza bruta.** Como solo importa el orden relativo, las entradas con elementos distintos son los $\binom{2n}{n}$ repartos de los valores $0,\dots,2n-1$ entre $A$ y $B$. Las recorrí **todas** para $n\le 9$ (`test_peor_caso_exacto_por_fuerza_bruta_n_hasta_9`; salida de `python3 ej09_mezcla.py` hasta $n=8$):

```
  n  entradas  estándar  optimizada  binaria  2n-1  2n-2
  1         2         1           0        1     1     0
  2         6         3           2        3     3     2
  3        20         5           4        5     5     4
  4        70         7           6        7     7     6
  5       252         9           8        9     9     8
  6       924        11          10       11    11    10
  7      3432        13          12       13    13    12
  8     12870        15          14       15    15    14
```

La columna `optimizada` es $2n-2$ en todas las filas, y la `estándar` es $2n-1$. (La columna `binaria` es una variante correcta que se explica en la sección 6.)

![Peor caso medido y distribución de comparaciones](ej09_fig2_conteo.png)

*Figura 2. Izquierda: el peor caso medido sobre todas las entradas. La «optimizada» queda por debajo de la cota $2n-1$, en la zona sombreada. Derecha: cuántas de las 924 entradas con $n=6$ cuestan cada número de comparaciones. En promedio la «optimizada» ahorra poco más de una comparación: $8{,}93$ contra $10{,}29$.*

---

## 2. ¿Es correcta? La respuesta sin correr nada

Aquí está el centro del ejercicio. Hay que decidirlo **sin probar el algoritmo**: con solo mirar la cuenta de la sección 1 y recordar un teorema.

**Teorema (conferencia 5, §6).** Mezclar dos listas ordenadas de largo $n$ requiere $2n-1$ comparaciones en el peor caso.

*Recuerdo de la demostración.* El adversario contesta como si la entrada fuera la intercalada perfecta

$$a_1<b_1<a_2<b_2<\dots<a_n<b_n .$$

Esa cadena tiene $2n-1$ pares de vecinos, y cada par tiene un elemento de cada lista. Supongamos que un algoritmo termina sin haber comparado un par de vecinos, digamos $(x,y)$. Intercambiemos los valores de $x$ e $y$. Las dos listas siguen ordenadas, porque son vecinos en la cadena y nada queda entre ellos. Todas las comparaciones que el algoritmo hizo dan la misma respuesta, porque ninguna involucraba a los dos a la vez y el orden de cada uno con el resto no cambió. Pero la salida correcta cambió: ahora $y$ va antes que $x$. El algoritmo da la misma salida para las dos entradas, así que se equivoca en una. Por tanto compara los $2n-1$ pares. $\square$

**Aplicación.** Una mezcla correcta tiene que hacer $2n-1$ comparaciones en el peor caso. La «optimizada» hace $2n-2$ como mucho (sección 1). Como $2n-2<2n-1$:

$$\boxed{\text{la mezcla «optimizada» no puede ser correcta.}}$$

No hizo falta ejecutar nada ni mirar un caso concreto: la cuenta contradice una cota mínima demostrada. Es la lección de la sección 8 de la conferencia 5 («la cota mínima como detector de errores»), con la misma forma que el torneo que se salta un rival: *un algoritmo que dice hacer menos trabajo que una cota demostrada está mal, aunque pase todas las pruebas.* Los dos atajos ahorran **una** comparación.

---

## 3. La entrada en la que falla, construida con el adversario

La demostración del teorema no solo dice que el algoritmo falla; es una *receta* para construir la entrada. La receta, en tres pasos:

1. Correr el algoritmo contra el adversario, es decir, sobre la intercalada $a_1<b_1<\dots<a_n<b_n$, y anotar qué pares de vecinos compara.
2. Si queda algún par $(x,y)$ sin comparar, construir la entrada **gemela** intercambiando $x$ e $y$.
3. Las dos entradas son indistinguibles para el algoritmo, así que su salida es incorrecta en al menos una.

![La cadena del adversario](ej09_fig1_cadena.png)

*Figura 1. Los 9 pares de vecinos para $n=5$. La mezcla estándar (arriba) compara los 9. La «optimizada» (abajo) compara 7 y deja sin comparar $(b_4,a_5)$ y $(a_5,b_5)$. Esta figura se dibuja corriendo los algoritmos, no a mano.*

**Paso 1.** Sobre la intercalada, la «optimizada» saca $a_1,b_1,a_2,\dots,b_{n-2},a_{n-1}$ comparando; en el momento en que sale $a_{n-1}$ a $A$ le queda solo $a_n$ y el algoritmo corta. Hizo $2n-3$ comparaciones (para $n\ge2$) y **no comparó** $(b_{n-1},a_n)$ ni $(a_n,b_n)$. Con valores $0,\dots,2n-1$:

| $n$ | entrada $(A;\,B)$ | comparaciones | pares sin comparar | salida de la «optimizada» |
|---|---|---|---|---|
| 1 | $[0];\ [1]$ | 0 | $(0,1)$ | $[\mathbf{1},\mathbf{0}]$ |
| 2 | $[0,2];\ [1,3]$ | 1 | $(1,2),\ (2,3)$ | $[0,1,\mathbf{3},\mathbf{2}]$ |
| 3 | $[0,2,4];\ [1,3,5]$ | 3 | $(3,4),\ (4,5)$ | $[0,1,2,3,\mathbf{5},\mathbf{4}]$ |
| 4 | $[0,2,4,6];\ [1,3,5,7]$ | 5 | $(5,6),\ (6,7)$ | $[0,\dots,5,\mathbf{7},\mathbf{6}]$ |

La salida es incorrecta en cada fila: termina con $b_n$ delante de $a_n$, cuando $a_n<b_n$. (Es lo que dice el código: al cortar, quedan $b_{n-1},b_n$ en $B$ y $a_n$ en $A$; la salida añade $B$ entero y después $a_n$.)

**Paso 2 y 3. Las gemelas.** Para cada par sin comparar $(k,k+1)$ se construye la entrada con esos dos valores intercambiados, y se corre el mismo algoritmo. Para $n=3$:

| par sin comparar | entrada gemela $(A;\,B)$ | ¿mismas preguntas y respuestas? | ¿mismas posiciones en la salida? | salida original | salida gemela |
|---|---|---|---|---|---|
| $(3,4)$ | $[0,2,3];\ [1,4,5]$ | sí | sí | $[0,1,2,3,5,4]$ ✗ | $[0,1,2,4,5,3]$ ✗ |
| $(4,5)$ | $[0,2,5];\ [1,3,4]$ | sí | sí | $[0,1,2,3,5,4]$ ✗ | $[0,1,2,3,4,5]$ ✓ |

Lo que se ve es exactamente el argumento del teorema: el algoritmo hace **las mismas preguntas y recibe las mismas respuestas** en la entrada y en su gemela, así que coloca los elementos en **las mismas posiciones** (los mismos «primero el de $A_1$, después el de $B_1$, …»), y esas posiciones no pueden ser correctas para las dos. En la segunda fila la gemela sale bien (ahí el intercambio pone el máximo en $A$), pero la original, que es la intercalada, sale mal. En la primera fila fallan las dos.

Esto se verifica con el adversario programado de forma general (`adversario(mezcla, n)` en `ej09_mezcla.py`), para $n\le 9$, tanto para la «optimizada» como para las dos mezclas correctas: contra estas últimas **no queda ningún par sin comparar**, que es lo que se espera de un algoritmo correcto.

**La entrada que falla, en una línea.** La intercalada $a_1<b_1<\dots<a_n<b_n$. El contraejemplo más pequeño que se puede escribir a mano:

$$A=[1,3],\quad B=[2,4]\ \Longrightarrow\ \text{salida } [1,2,4,3]\ \text{(correcta: } [1,2,3,4]).$$

Traza: compara $1<2$ y saca $1$; a $A$ le queda solo $3$, así que corta; añade lo que queda de $B$, que es $[2,4]$, y por último $3$.

---

## 4. Cuándo exactamente falla

La entrada intercalada es *una* entrada que falla, pero no es la única. El análisis completo es más fuerte y más simple.

**Teorema.** Con elementos distintos, la mezcla «optimizada» es correcta **si y solo si $a_n>b_n$**, es decir, si el máximo de las dos listas está en $A$.

*Demostración.*

- **Si $a_n>b_n$.** El ciclo termina en (ii) —y entonces el resto es $A[i:]$, que es lo que haría la estándar— o en (i), con $A_\text{resto}=\{a_n\}$ y $B_\text{resto}\neq\emptyset$. En ese caso todo elemento de $B_\text{resto}$ es $\le b_n<a_n$, así que el orden correcto de lo que queda es $B_\text{resto}$ y luego $a_n$. Es lo que produce el algoritmo.
- **Si $a_n<b_n$.** Entonces $b_n$ es el máximo global. Nunca puede salir dentro del ciclo: para salir tendría que ser menor que la cabeza actual de $A$, y toda cabeza de $A$ es $\le a_n<b_n$. Así que el ciclo no termina por agotar $B$; termina por (i), con $b_n\in B_\text{resto}$. La salida acaba en $\dots,b_n,\dots,a_n$ con $b_n$ delante de $a_n$, pero $a_n<b_n$. Incorrecta. $\square$

**Corolario (cuántas entradas rompen el algoritmo).** Falla en las entradas con el máximo en $B$. Se elige qué $n$ de los otros $2n-1$ valores van a $A$, así que son $\binom{2n-1}{n}=\tfrac12\binom{2n}{n}$ de las $\binom{2n}{n}$ entradas: **exactamente la mitad**. Medido por fuerza bruta:

| $n$ | entradas | donde falla | $\binom{2n-1}{n}$ |
|---|---|---|---|
| 1 | 2 | 1 | 1 |
| 2 | 6 | 3 | 3 |
| 3 | 20 | 10 | 10 |
| 4 | 70 | 35 | 35 |
| 5 | 252 | 126 | 126 |
| 6 | 924 | 462 | 462 |
| 7 | 3432 | 1716 | 1716 |
| 8 | 12870 | 6435 | 6435 |

Y cuando falla, el daño es siempre el mismo: **$a_n$ queda al final de toda la salida**, y todo lo demás está bien ordenado (`test_cuando_falla_el_unico_dano_es_que_a_n_queda_al_final_de_todo`).

*Una conjetura mía que resultó falsa, y los tests lo dijeron.* Al escribir los tests supuse que, cuando falla, «solo se invierten los dos últimos elementos». Es falso: eso ocurre en la intercalada, pero en general $a_n$ queda detrás de *todos* los elementos restantes de $B$, que pueden ser muchos. El test falló con $[0,1,2,3,4,6,7,8,9,10]$ en lugar de $[0,\dots,9]$ y obligó a enunciar el daño correctamente.

---

## 5. Por qué las pruebas podrían darla por buena

La mitad de las entradas la rompen, así que parece fácil de atrapar. Y lo es con un generador de pruebas razonable. Pero la tasa de detección depende de *cómo* se generan las entradas, y la sección 4 dice exactamente cuáles son los puntos ciegos: las entradas con el máximo en $A$.

Cinco generadores, $n$ al azar entre 1 y 12, 4000 pruebas cada uno, comparando con `sorted`:

| generador | estándar | «optimizada» | con inserción binaria |
|---|---|---|---|
| dos conjuntos al azar | 0 % | **49,2 %** | 0 % |
| todo $A$ mayor que todo $B$ | 0 % | **0 %** | 0 % |
| todo $B$ mayor que todo $A$ | 0 % | **100 %** | 0 % |
| máximo plantado en $A$ | 0 % | **0 %** | 0 % |
| con repetidos (valores $\{0,1,2\}$) | 0 % | **11,5 %** | 0 % |

![Detección según el generador](ej09_fig3_generadores.png)

*Figura 3. La misma mezcla incorrecta, cinco generadores de pruebas. Las otras dos mezclas pasan todo.*

- **Al azar** la atrapa la mitad de las veces, que es lo que predice el corolario. Aquí las pruebas funcionan.
- **«$A$ mayor que $B$»** es la prueba que muchos escribirían primero, porque es el caso más fácil de imaginar (dos listas «una detrás de la otra»), y es **un punto ciego completo**: $a_n>b_n$ siempre, y el algoritmo sale bien siempre. Una batería con solo estos casos da el algoritmo por correcto.
- **«Máximo plantado en $A$»** es el análogo de la «mayoría plantada» de la conferencia 3, §5: un generador que construye solo entradas donde el atajo acierta.
- **Con repetidos** la detección cae a 11,5 %: si $a_n=b_n$, poner $a_n$ detrás de $b_n$ da una salida *ordenada por valor* aunque no sea la que daría una mezcla estable. Un verificador que solo compare con `sorted` no lo ve. Para empates hay que comprobar también la estabilidad.

La lección es la misma de todo el tema, ahora con números exactos: *probar verifica que implementaste lo que pensaste, no que pensaste bien*, y la cota mínima encuentra el error **sin** depender de qué casos se le ocurra probar a uno.

---

## 6. ¿Se puede ahorrar algo de verdad?

Una pregunta natural después de ver que el atajo falla: ¿hay alguna forma *correcta* de aprovechar que a $A$ le queda un solo elemento? Sí, con una restricción que el teorema ya anticipa.

**Variante correcta.** Cuando a $A$ le queda un elemento $s$ y a $B$ le queda $B_\text{resto}$, en vez de ponerlo al final se lo **inserta por búsqueda binaria** en $B_\text{resto}$ (`mezcla_con_insercion_binaria`). Hace a lo sumo $\lceil\log_2(m+1)\rceil$ comparaciones para ubicarlo entre $m$ elementos, en vez de las que haga la estándar.

- **Es correcta**: para todas las entradas con $n\le 8$ (`test_es_correcta_en_todas_las_entradas`) y con 0 % de fallos en los cinco generadores.
- **Su peor caso sigue siendo $2n-1$**, como dice el teorema que no se puede mejorar: sobre la intercalada, se llega a $a_{n-1}$ con $2n-3$ comparaciones, y ubicar $a_n$ entre los dos elementos restantes de $B$ cuesta $\lceil\log_2 3\rceil=2$ más: $2n-1$ (columna `binaria` de la tabla de la sección 1).
- **No domina a la estándar.** Si el elemento solitario es chico, la estándar lo ubica con 1 comparación y la binaria gasta $\lceil\log_2(m+1)\rceil$. Con $n=6$, sobre las 924 entradas: la binaria ahorra en 209, gasta más en 147 y empata en 568. Es otro caso donde pensar que una optimización «nunca puede ser peor» es falso (`test_no_domina_a_la_estandar_a_veces_ahorra_y_a_veces_gasta_mas`); la primera versión de ese test afirmaba lo contrario y falló.

**Moraleja.** El teorema de la sección 6 no prohíbe las optimizaciones: prohíbe que bajen el **peor caso**. Una mezcla correcta puede hacer menos de $2n-1$ comparaciones en muchas entradas (la estándar ya lo hace cuando una lista se agota pronto), pero siempre existe una entrada, la intercalada, que la obliga a hacer todas.

---

## 7. Casos de prueba

`ej09_test.py` tiene **31 pruebas** (`python3 -m unittest ej09_test -v`, unos 3 segundos, sin dependencias). Todas pasan. Cada clase prueba una afirmación de este documento:

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestMezclaEstandar` | 3 | la referencia ordena **todas** las entradas con $n\le 8$; peor caso exacto $2n-1$; sobre la intercalada compara exactamente los $2n-1$ pares de vecinos |
| `TestOptimizadaConteo` | 5 | casos a mano; **peor caso exacto $2n-2$** por fuerza bruta sobre todas las entradas hasta $n=9$; nunca más que la estándar y a veces menos; una entrada explícita que alcanza $2n-2$ ($n$ de 2 a 11); cota superior de la demostración |
| `TestOptimizadaIncorrecta` | 6 | contradice la cota ($\text{peor}<2n-1$ para $n\le 9$); contraejemplo mínimo $[1,3],[2,4]\to[1,2,4,3]$; caso $n=1$; **correcta $\iff a_n>b_n$** en todas las entradas hasta $n=8$; falla en exactamente $\binom{2n-1}{n}$ entradas; el único daño es $a_n$ al final |
| `TestAdversario` | 7 | sobre la intercalada deja exactamente dos pares sin comparar y hace $2n-3$ comparaciones; el caso $n=1$; la salida sobre la intercalada es incorrecta y termina con los dos últimos invertidos; **las gemelas dan las mismas preguntas, respuestas y posiciones**; en cada par de gemelas al menos una salida es incorrecta; contra las mezclas correctas no queda ningún par sin comparar; la cadena tiene $2n-1$ pares |
| `TestVarianteCorrecta` | 4 | correcta en todas las entradas; peor caso $2n-1$; nunca pasa de $2n-1$; no domina a la estándar |
| `TestGeneradoresDePruebas` | 6 | $\approx 50\,\%$, $0\,\%$, $100\,\%$, $0\,\%$ según el generador; las mezclas correctas pasan todos; con repetidos baja la detección |

**Dos de mis propias conjeturas eran falsas y las pruebas las refutaron** mientras escribía este documento. La primera es la de la sección 4 («solo se invierten los dos últimos»). La segunda, la de la sección 6: yo había escrito que la inserción binaria «nunca hace más comparaciones que la estándar», y falló con $3>2$. En los dos casos el error estaba en mi afirmación, no en el código, y corregir la afirmación hizo más preciso el análisis. Es una ilustración pequeña, y real, de por qué el tema insiste en no fiarse de lo que parece obvio.

---

## 8. Qué se lleva de este ejercicio

1. **Una cota mínima es un detector de errores.** No hizo falta correr el algoritmo ni tener un contraejemplo: $2n-2<2n-1$ basta para saber que está mal.
2. **La receta del adversario construye la entrada que falla.** Se corre el algoritmo contra la cadena $a_1<b_1<\dots<b_n$, se buscan los pares de vecinos sin comparar y se intercambian. Funciona para *cualquier* algoritmo de mezcla, y lo comprobé con tres.
3. **El error es más fino que «a veces falla».** Con una caracterización exacta ($a_n>b_n$) se sabe qué pruebas lo ven y cuáles no: la batería «dos listas una detrás de la otra» lo deja pasar siempre.
4. **No se gana nada en el peor caso.** Las optimizaciones correctas existen, pero el teorema garantiza que no bajan de $2n-1$.

---

## Archivos de esta carpeta (ejercicio 9)

| archivo | contenido |
|---|---|
| `ejercicio-09.md` | este documento |
| `ej09_mezcla.py` | oráculo de comparaciones; las tres mezclas; entradas intercaladas y enumeración de todas las entradas; el adversario general; los generadores de pruebas. `python3 ej09_mezcla.py` imprime la tabla de la sección 1 |
| `ej09_test.py` | las 31 pruebas. `python3 -m unittest ej09_test -v` |
| `ej09_figuras.py` | genera las tres figuras (necesita `matplotlib`) |
| `ej09_fig1_cadena.png` | figura 1 |
| `ej09_fig2_conteo.png` | figura 2 |
| `ej09_fig3_generadores.png` | figura 3 |
