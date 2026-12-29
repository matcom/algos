# Pregunta 11: 

Escribe los números de la §8 en base 2 en lugar de base 10, con las mismas holguras y la misma meta. Encuentra una fórmula insatisfacible cuya instancia tenga un subconjunto que suma $T$, y muestra el subconjunto. Busca primero entre las fórmulas de la §10.

---

**Notación.** Se usan los mismos números de la §8, escritos dígito a dígito: $y_i, z_i$ y las holguras $g_j$ (dígito 1) y $h_j$ (dígito 2), con la meta $T = 1\cdots1\,4\cdots4$. Pero las cadenas de dígitos se leen en **base 2**: el valor de un número es $\sum_j \text{dígito}_j \cdot 2^j$. Las columnas son $x_1, x_2, x_3, C_1, \dots, C_8$ de izquierda a derecha, así que $x_1$ vale $2^{10}$ y $C_8$ vale $2^0$. Para un subconjunto, $s_j$ es la suma de la columna $j$, $t_j$ el dígito de $T$ y $d_j = s_j - t_j$.

## La fórmula

Siguiendo la pista, se toma la fórmula de la §10 sin cláusulas extra: las 8 cláusulas con todos los signos sobre $x_1, x_2, x_3$.

$$\varphi = (x_1 \lor x_2 \lor x_3)(x_1 \lor x_2 \lor \lnot x_3)(x_1 \lor \lnot x_2 \lor x_3)(x_1 \lor \lnot x_2 \lor \lnot x_3)(\lnot x_1 \lor x_2 \lor x_3)(\lnot x_1 \lor x_2 \lor \lnot x_3)(\lnot x_1 \lor \lnot x_2 \lor x_3)(\lnot x_1 \lor \lnot x_2 \lor \lnot x_3).$$

**Es insatisfacible.** Cada asignación $\alpha$ hace falsa exactamente una cláusula: la que tiene los tres literales opuestos a $\alpha$. Su instancia tiene 22 números.

- En base 2, $T = 2812$ (en binario, $101011111100$), y **1536 subconjuntos** suman $T$.
- En base 10, como debe ser, ninguno.

## El subconjunto

El subconjunto con menos números tiene 6:

| número | dígitos ($x_1 x_2 x_3\,C_1 \cdots C_8$) | valor en base 2 |
|---|---|---|
| $y_1$ | 1 0 0 1 1 1 1 0 0 0 0 | 1264 |
| $z_1$ | 1 0 0 0 0 0 0 1 1 1 1 | 1039 |
| $z_3$ | 0 0 1 0 1 0 1 0 1 0 1 | 341 |
| $g_1$ | 0 0 0 1 0 0 0 0 0 0 0 | 128 |
| $g_3$ | 0 0 0 0 0 1 0 0 0 0 0 | 32 |
| $g_5$ | 0 0 0 0 0 0 0 1 0 0 0 | 8 |
| **suma** | | **2812** $= T$ |

No es una asignación: toma $y_1$ **y** $z_1$, y no toma ni $y_2$ ni $z_2$.

**Por qué suma $T$.** Las sumas por columna son $(2, 0, 1, 2, 2, 2, 2, 2, 2, 1, 2)$, contra los dígitos $(1, 1, 1, 4, 4, 4, 4, 4, 4, 4, 4)$ de $T$. Las diferencias son

$$d = (1, -1, 0, -2, -2, -2, -2, -2, -2, -3, -2),$$

y pesadas por las potencias de 2:

$$2^{10} - 2^9 - 2\,(2^7 + 2^6 + \cdots + 2^2) - 3 \cdot 2 - 2 = 2^{10} - 2^9 - (2^9 - 2^3) - 2^3 = 0.$$

El sobrante de la columna $x_1$, una unidad de $2^{10}$, vale lo mismo que dos unidades de $2^9$. Eso cubre el faltante de $x_2$ y deja $2^9$, que se reparte en los faltantes de 2 unidades de cada cláusula: $2 \cdot 2^j = 2^{j+1}$, en una cadena de acarreos hacia la derecha. El ejercicio 4 lo explica en general: en base $b$ una diferencia $|d_j|$ puede ser múltiplo de $b$. Aquí $|d_j| = 2$, que es la base, y la cadena de "préstamos" se cierra en la última columna.

**Conclusión.** En base 2, la reducción de la §8 acepta la fórmula insatisfacible de la §10 con las 8 cláusulas sobre tres variables. El subconjunto $\{y_1, z_1, z_3, g_1, g_3, g_5\}$ suma $1264 + 1039 + 341 + 128 + 32 + 8 = 2812 = T$, aunque no corresponde a ninguna asignación y deja todas las cláusulas por debajo de 4. Los acarreos de base 2 dejan que una columna con sobrante pague por las demás, y por eso la reducción necesita una base en la que eso no pase: la 5 o más, según el ejercicio 4.

## Código

`extra 11/generate.py` construye los números de la §8 para esta fórmula y los lee en base 2 y en base 10. Cuenta, partiendo los números en dos mitades, los subconjuntos que suman $T$, y muestra el más chico con sus sumas por columna y sus diferencias. La salida está en `salida.txt`. La comprobación respalda la respuesta, pero no la sustituye.

**`fig1_tabla.png` (el subconjunto).** La tabla de los 22 números con las 6 filas elegidas en azul, y debajo las sumas por columna contra $T$.

**`fig2_columnas.png` (por qué suma $T$).** Suma de cada columna en el subconjunto contra el dígito de $T$. Son distintas en casi todas las columnas, y aun así el total en base 2 coincide.
