# Pregunta 1: 

Multiplica 1234 · 5678 a mano con el Karatsuba de la §3, que rellena con ceros el factor más corto antes de partir. Dibuja el árbol de llamadas con sus tamaños y cuenta las multiplicaciones de un dígito. ¿Aparece alguna llamada más grande que la mitad de su padre? ¿Por qué?

---

## Convenciones

Seguimos al pie de la letra el código de la §3 (con `umbral = 1`), porque la pregunta es sobre **ese** algoritmo y no sobre una versión idealizada.

- Un número es una lista de dígitos. El **tamaño** de una llamada `karatsuba(x, y)` es $n = \max(|x|, |y|)$, donde $|x|$ es el **largo de la lista**, no el número de dígitos significativos. Una lista como `04` tiene largo 2 aunque valga 4.
- Si $n \le 1$, la llamada es una **hoja**: llama a `escolar` con dos listas de un dígito y hace exactamente **una** multiplicación de un dígito.
- Si $n \ge 2$, `partir` rellena con ceros a la izquierda el factor más corto hasta $n$ dígitos, toma $m = \lfloor n/2 \rfloor$ y escribe
  $$x = a \cdot 10^m + b, \qquad y = c \cdot 10^m + d,$$
  donde $b, d$ son los $m$ dígitos de abajo y $a, c$ los $n - m = \lceil n/2 \rceil$ de arriba, **con los ceros de relleno incluidos**.
- Hace tres llamadas en este orden: $ac$, $bd$ y $(a+b)(c+d)$. Después calcula $\text{medio} = (a+b)(c+d) - ac - bd = ad + bc$ y combina
  $$xy = ac \cdot 10^{2m} + \text{medio} \cdot 10^m + bd.$$
- `sumar` **no** quita ceros a la izquierda y devuelve una lista de largo $\max(|u|, |v|)$, o uno más si hay acarreo final. `restar` sí recorta.

---

## La multiplicación a mano

Hay 8 llamadas internas, que se recorren en profundidad, como el código. La columna "relleno" muestra los dos factores después de que `partir` los lleva a $n$ dígitos.

| # | Llamada | $n$ | $m$ | relleno | $a,\ b \ \mid\ c,\ d$ | $a+b$ | $c+d$ | $ac$ | $bd$ | $(a+b)(c+d)$ | medio | resultado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | $1234 \times 5678$ | 4 | 2 | 1234, 5678 | 12, 34 ∣ 56, 78 | 46 | **134** | 672 | 2652 | 6164 | 2840 | **7006652** |
| 2 | $12 \times 56$ | 2 | 1 | 12, 56 | 1, 2 ∣ 5, 6 | 3 | **11** | 5 | 12 | 33 | 16 | 672 |
| 3 | $3 \times 11$ | 2 | 1 | **0**3, 11 | 0, 3 ∣ 1, 1 | 3 | 2 | 0 | 3 | 6 | 3 | 33 |
| 4 | $34 \times 78$ | 2 | 1 | 34, 78 | 3, 4 ∣ 7, 8 | 7 | **15** | 21 | 32 | 105 | 52 | 2652 |
| 5 | $7 \times 15$ | 2 | 1 | **0**7, 15 | 0, 7 ∣ 1, 5 | 7 | 6 | 0 | 35 | 42 | 7 | 105 |
| 6 | $46 \times 134$ | 3 | 1 | **0**46, 134 | 04, 6 ∣ 13, 4 | 10 | 17 | 52 | 24 | 170 | 94 | 6164 |
| 7 | $04 \times 13$ | 2 | 1 | 04, 13 | 0, 4 ∣ 1, 3 | 4 | 4 | 0 | 12 | 16 | 4 | 52 |
| 8 | $10 \times 17$ | 2 | 1 | 10, 17 | 1, 0 ∣ 1, 7 | 1 | 8 | 1 | 0 | 8 | 7 | 170 |

En negrita están los acarreos que alargan una suma y los ceros que agrega el relleno.

Cada fila se comprueba con la fórmula de combinar. Por ejemplo, la fila 6 da $52 \cdot 10^2 + 94 \cdot 10 + 24 = 5200 + 940 + 24 = 6164 = 46 \cdot 134$. La raíz da
$$1234 \cdot 5678 = 672 \cdot 10^4 + 2840 \cdot 10^2 + 2652 = 6\,720\,000 + 284\,000 + 2\,652 = 7\,006\,652.$$

Las 17 hojas, también en orden de visita, son los productos de un dígito
$$1\cdot5,\ 2\cdot6,\ 0\cdot1,\ 3\cdot1,\ 3\cdot2,\ 3\cdot7,\ 4\cdot8,\ 0\cdot1,\ 7\cdot5,\ 7\cdot6,\ 0\cdot1,\ 4\cdot3,\ 4\cdot4,\ 6\cdot4,\ 1\cdot1,\ 0\cdot7,\ 1\cdot8.$$

---

## El árbol de llamadas

Cada nodo muestra la llamada y su tamaño $n$. Las ramas se etiquetan, de izquierda a derecha, $ac$, $bd$ y $(a+b)(c+d)$, y las marcadas con ⚠ son las llamadas más grandes que la mitad de su padre.

```
nivel 0                                    1234×5678 (4)
                     ┌───────────────────────────┼──────────────────────────────┐
nivel 1          12×56 (2)                    34×78 (2)                      ⚠ 46×134 (3)
               ┌─────┼──────┐             ┌─────┼──────┐              ┌──────────┼───────────┐
nivel 2     1×5(1) 2×6(1) ⚠ 3×11(2)    3×7(1) 4×8(1) ⚠ 7×15(2)    ⚠ 04×13(2)   6×4(1)  ⚠ 10×17(2)
                          ┌───┼───┐                  ┌───┼───┐      ┌───┼───┐            ┌───┼───┐
nivel 3                 0×1  3×1  3×2              0×1  7×5  7×6   0×1  4×3  4×4         1×1  0×7  1×8
```

| Nivel | Llamadas | Tamaños | Hojas |
|---|---|---|---|
| 0 | 1 | 4 | 0 |
| 1 | 3 | 2, 2, 3 | 0 |
| 2 | 9 | 1, 1, 2, 1, 1, 2, 2, 1, 2 | 5 |
| 3 | 12 | todas de tamaño 1 | 12 |
| **Total** | **25** | | **17** |

Si las mitades fueran exactas, el árbol bajaría de 4 a 2 y de 2 a 1, y terminaría en el nivel 2 con $3^{\log_2 4} = 9$ hojas. El árbol real tiene un nivel más, porque cuatro llamadas del nivel 2 tienen todavía tamaño 2.

---

## Cuenta de las multiplicaciones de un dígito

Cada hoja hace exactamente una multiplicación de un dígito y las llamadas internas no hacen ninguna (solo suman, restan y desplazan). Por lo tanto,

$$\#\{\text{multiplicaciones de un dígito}\} = \#\{\text{hojas}\} = 17.$$

**Lema (hojas de un árbol ternario).** En un árbol finito en el que cada nodo interno tiene exactamente 3 hijos, si $I$ es el número de nodos internos y $H$ el de hojas, entonces $H = 2I + 1$.

*Prueba.* Contamos las aristas de dos maneras. Cada nodo distinto de la raíz tiene exactamente una arista hacia su padre, así que hay $I + H - 1$ aristas. Cada nodo interno tiene exactamente tres aristas hacia sus hijos, así que hay $3I$. Igualando, $3I = I + H - 1$, es decir, $H = 2I + 1$. $\square$

Aquí $I = 8$ (las filas de la tabla), así que $H = 2 \cdot 8 + 1 = 17$, que coincide con el conteo directo. El lema dice además que el número de multiplicaciones de un dígito de este Karatsuba **siempre es impar**.

**Comparación.**

| Método | Multiplicaciones de un dígito |
|---|---|
| Karatsuba con mitades exactas, $3^{\log_2 4}$ | 9 |
| Escolar, $n^2$ | 16 |
| **Karatsuba de la §3 sobre $1234 \times 5678$** | **17** |

Para $n = 4$, el Karatsuba real hace **una multiplicación más que la escolar**. Coincide con la fila $n = 4$ de la tabla de la §4 del capítulo (17 al azar y 19 con nueves, contra $n^2 = 16$), y la tabla misma dice que Karatsuba solo queda por debajo de $n^2$ desde $n = 8$.

---

## ¿Aparece alguna llamada más grande que la mitad de su padre?

**Sí, aparecen cinco.**

| Llamada | $n$ | Padre | $n$ del padre | Mitad del padre | Causa |
|---|---|---|---|---|---|
| $46 \times 134$ | 3 | $1234 \times 5678$ | 4 | 2 | acarreo: $c + d = 56 + 78 = 134$ |
| $3 \times 11$ | 2 | $12 \times 56$ | 2 | 1 | acarreo: $c + d = 5 + 6 = 11$ |
| $7 \times 15$ | 2 | $34 \times 78$ | 2 | 1 | acarreo: $c + d = 7 + 8 = 15$ |
| $04 \times 13$ | 2 | $46 \times 134$ | 3 | 1,5 | $n$ impar: la parte de arriba tiene $\lceil 3/2 \rceil = 2$ dígitos |
| $10 \times 17$ | 2 | $46 \times 134$ | 3 | 1,5 | $n$ impar (las sumas no se alargan: $04 + 6 = 10$ y $13 + 4 = 17$ caben en 2 dígitos) |

Dos de ellas, $3 \times 11$ y $7 \times 15$, ni siquiera son más chicas que su padre: tienen **el mismo tamaño** $n = 2$.

## ¿Por qué?

La respuesta exacta sale de contar los largos de las listas que recibe cada hijo.

**Lema (tamaños de los hijos).** Sea una llamada interna de tamaño $n \ge 2$, con $m = \lfloor n/2 \rfloor$. Entonces sus tres hijos tienen tamaños
$$n_{ac} = \lceil n/2 \rceil, \qquad n_{bd} = \lfloor n/2 \rfloor, \qquad n_{(a+b)(c+d)} \in \{\lceil n/2 \rceil,\ \lceil n/2 \rceil + 1\},$$
y el tercero vale $\lceil n/2 \rceil + 1$ si y solo si alguna de las sumas $a + b$ o $c + d$ tiene acarreo final.

*Prueba.*
1. Después del relleno, $x$ e $y$ tienen exactamente $n$ dígitos. Por lo tanto $a = x[m:]$ y $c = y[m:]$ tienen largo $n - m = \lceil n/2 \rceil$, y $b = x[:m]$, $d = y[:m]$ tienen largo $m = \lfloor n/2 \rfloor$. Esto vale **aunque los dígitos de arriba sean ceros de relleno**, porque `partir` no recorta. Esto da $n_{ac}$ y $n_{bd}$.
2. `sumar(a, b)` recorre $\max(|a|, |b|) = \lceil n/2 \rceil$ posiciones y agrega un dígito solo si al final queda acarreo. Por lo tanto $|a + b| \in \{\lceil n/2 \rceil, \lceil n/2 \rceil + 1\}$, y lo mismo $|c + d|$.
3. El tamaño de la tercera llamada es $\max(|a+b|, |c+d|)$, que vale $\lceil n/2 \rceil + 1$ si y solo si alguna de las dos sumas tuvo acarreo final. $\square$

**Corolario.** Un hijo es más grande que la mitad de su padre exactamente en estos casos:
- **(i) $n$ impar.** Entonces $\lceil n/2 \rceil > n/2$, así que el hijo $ac$ y el tercer hijo siempre superan la mitad. Es el caso de $04 \times 13$ y $10 \times 17$, hijos de $46 \times 134$. Fíjate en que $46$ tiene 2 dígitos, pero se rellena a $046$ y la parte de arriba es $04$: el relleno hace que el hijo $ac$ tenga tamaño 2 aunque su primer factor valga 4.
- **(ii) Acarreo en $a + b$ o en $c + d$.** Entonces el tercer hijo tiene $\lceil n/2 \rceil + 1 > n/2$ dígitos, sea $n$ par o impar. Es el caso de $46 \times 134$, $3 \times 11$ y $7 \times 15$.
- Si $n$ es par y no hay acarreo, los tres hijos tienen exactamente $n/2$ y ninguno la supera. Es lo que pasa con los hijos $ac$ y $bd$ de las llamadas de tamaño par.

*Prueba.* Es el lema, comparando cada tamaño con $n/2$: $\lfloor n/2 \rfloor \le n/2$ siempre, $\lceil n/2 \rceil > n/2$ si y solo si $n$ es impar, y $\lceil n/2 \rceil + 1 > n/2$ siempre. $\square$

**La consecuencia: la recurrencia verdadera no es $T(n) = 3T(n/2) + cn$.** El lema da justamente la recurrencia de la §4,
$$T(n) \le 3\,T\!\left(\lceil n/2 \rceil + 1\right) + cn.$$
Para $n = 4$ el término $\lceil 4/2 \rceil + 1 = 3$ es la llamada $46 \times 134$. Para $n = 2$ da $\lceil 2/2 \rceil + 1 = 2 = n$: la recurrencia **no achica** en $n = 2$. Es el problema de los casos base de la §4 ("con $T(2) = S(0)$ pasa lo mismo"), y aquí se ve en $3 \times 11$ y $7 \times 15$, que tienen el mismo tamaño que su padre. Que la recursión termine igual no se sigue de los tamaños, sino de los **valores**. En $3 \times 11$, por ejemplo, el relleno da $03$ y $11$, las sumas son $0 + 3 = 3$ y $1 + 1 = 2$, y el tercer producto, $3 \times 2$, ya es de un dígito. La §4 demuestra que desde 3 dígitos se llega a uno en a lo sumo tres niveles, así que el árbol es finito. Aquí esas llamadas que no achican son las que agregan el nivel 3: el árbol tiene 4 niveles (del 0 al 3) en lugar de los $\log_2 4 + 1 = 3$ de la versión ideal.

**Conclusión.** $1234 \cdot 5678 = 7\,006\,652$, calculado con un árbol de 25 llamadas en 4 niveles y **17 multiplicaciones de un dígito**, una más que la escolar. Sí aparecen llamadas más grandes que la mitad de su padre, cinco. Las causan dos mecanismos que la versión ideal ignora: el **acarreo** de $a + b$ o $c + d$, que agrega un dígito al tercer producto, y la **partición impar**, en la que la parte de arriba se queda con $\lceil n/2 \rceil$ dígitos, contados con los ceros de relleno. Por eso la recurrencia real es $T(n) \le 3T(\lceil n/2 \rceil + 1) + cn$ y, para $n$ chico, Karatsuba hace más multiplicaciones que la escolar. Su ventaja es asintótica, $\Theta(n^{\log_2 3})$, y no se ve en $n = 4$.

## Código

Todo sale de `extra 01/generate.py`, que copia el código del capítulo (`partir`, `sumar`, `restar`, `escolar` y `karatsuba`) sin cambiar su comportamiento. Solo le agrega un registro de cada llamada para dibujar el árbol. El script comprueba que el resultado es igual a `1234 * 5678` de Python e imprime la tabla de las 8 llamadas internas, los tamaños por nivel y la lista de llamadas más grandes que la mitad de su padre, que son los números de esta solución.

**`fig1_arbol_de_llamadas.png` (El árbol de llamadas).** El árbol completo de las 25 llamadas, con el tamaño $n$ de cada una y las ramas etiquetadas $ac$, $bd$ y $(a+b)(c+d)$. En azul están las llamadas internas, en verde las 17 hojas (una multiplicación de un dígito cada una) y en naranja, con su rama resaltada, las 5 llamadas más grandes que la mitad de su padre. A la izquierda se ven, por nivel, el número de llamadas y la suma de tamaños.

**`fig2_partir_y_combinar.png` (La multiplicación a mano y el porqué).** Dos llamadas paso a paso: la raíz $1234 \times 5678$ y su tercer hijo $46 \times 134$. Muestra el relleno ($46 \to 046$), el corte en $a, b, c, d$, las sumas (con el acarreo de $56 + 78 = 134$), los tres productos, el término del medio, la combinación y los tamaños de los hijos comparados con la mitad del padre.

**`fig3_traza_karatsuba.gif` (animación paso a paso).** Recorre las llamadas en el orden en que las hace el código, una por fotograma. La llamada actual va con borde rojo, y el título indica si es más grande que la mitad de su padre y cuántas multiplicaciones de un dígito van hasta ese momento. El último fotograma muestra el resultado, 7006652, con 17 multiplicaciones.

**`fig4_conteo_por_nivel.png` (Cuenta de las multiplicaciones).** A la izquierda, las llamadas y las hojas por nivel comparadas con $3^i$, el árbol ideal de mitades exactas, que se acaba en el nivel 2. A la derecha, las multiplicaciones de un dígito: 9 en el Karatsuba ideal, 16 en la escolar y 17 en este árbol.

**`fig5_pares_al_azar.png` (comprobación experimental).** Corre el mismo Karatsuba sobre 20000 pares al azar de 4 dígitos (semilla 0). El número de multiplicaciones va de 9 a 21 y siempre es impar, como dice el lema de las hojas. 17 es el valor más frecuente, y en el 99,1% de los pares aparece alguna llamada más grande que la mitad de su padre: $1234 \times 5678$ es un caso típico, no uno raro. Esta comprobación respalda el análisis, pero no reemplaza la demostración del lema de los tamaños.
