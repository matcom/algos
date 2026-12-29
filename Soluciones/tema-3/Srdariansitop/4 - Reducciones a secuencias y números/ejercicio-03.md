# Pregunta 3: 

Escribe la tabla de la §8 para $(x_1 \lor \lnot x_2 \lor \lnot x_3) \land (x_2 \lor x_3 \lor \lnot x_4) \land (\lnot x_1 \lor x_3 \lor x_4)$ y su meta $T$. Encuentra una asignación que cumpla la fórmula y el subconjunto que le corresponde, con las holguras de cada cláusula.

---

**Notación.** $\varphi = C_1 \land C_2 \land C_3$ con $C_1 = (x_1 \lor \lnot x_2 \lor \lnot x_3)$, $C_2 = (x_2 \lor x_3 \lor \lnot x_4)$ y $C_3 = (\lnot x_1 \lor x_3 \lor x_4)$. Hay $n = 4$ variables y $k = 3$ cláusulas. Como en la §8, cada número se escribe en base 10 con una columna por variable y una por cláusula, en el orden $x_1\,x_2\,x_3\,x_4\,C_1\,C_2\,C_3$.

- $y_i$ (el literal $x_i$) y $z_i$ (el literal $\lnot x_i$) tienen un 1 en la columna de $x_i$ y un 1 en la columna de cada cláusula que contiene ese literal.
- $g_j$ y $h_j$, las holguras de la cláusula $j$, tienen un 1 y un 2 en la columna de $C_j$.
- La meta $T$ tiene un 1 en cada columna de variable y un 4 en cada columna de cláusula.

## La tabla

| número | $x_1$ | $x_2$ | $x_3$ | $x_4$ | $C_1$ | $C_2$ | $C_3$ | valor |
|---|---|---|---|---|---|---|---|---|
| $y_1$ | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 1 000 100 |
| $z_1$ | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 000 001 |
| $y_2$ | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 100 010 |
| $z_2$ | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 100 100 |
| $y_3$ | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 10 011 |
| $z_3$ | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 10 100 |
| $y_4$ | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 1 001 |
| $z_4$ | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 1 010 |
| $g_1$ | | | | | 1 | | | 100 |
| $h_1$ | | | | | 2 | | | 200 |
| $g_2$ | | | | | | 1 | | 10 |
| $h_2$ | | | | | | 2 | | 20 |
| $g_3$ | | | | | | | 1 | 1 |
| $h_3$ | | | | | | | 2 | 2 |
| $T$ | 1 | 1 | 1 | 1 | 4 | 4 | 4 | 1 111 444 |

Por ejemplo, $x_3$ aparece positivo en $C_2$ y en $C_3$, así que $y_3 = 0010\,011$. $\lnot x_3$ aparece en $C_1$, así que $z_3 = 0010\,100$.

## Una asignación y su subconjunto

Se toma $x_1 = x_2 = x_3 = x_4 = 1$. Por cada variable se elige el número del literal verdadero: $y_1, y_2, y_3, y_4$. Después, por cada cláusula, se cuentan los literales verdaderos y se completan hasta 4 con las holguras:

| cláusula | literales verdaderos | cuántos | falta | holguras |
|---|---|---|---|---|
| $C_1$ | $x_1$ | 1 | 3 | $g_1 + h_1$ |
| $C_2$ | $x_2$, $x_3$ | 2 | 2 | $h_2$ |
| $C_3$ | $x_3$, $x_4$ | 2 | 2 | $h_3$ |

El subconjunto es $\{y_1, y_2, y_3, y_4, g_1, h_1, h_2, h_3\}$. Columna por columna:

- cada columna de variable recibe un solo 1, del $y_i$ elegido;
- $C_1$ recibe $1$ (de $y_1$) $+ 1 + 2 = 4$;
- $C_2$ recibe $1 + 1$ (de $y_2$ y $y_3$) $+ 2 = 4$;
- $C_3$ recibe $1 + 1$ (de $y_3$ y $y_4$) $+ 2 = 4$.

Ninguna columna pasa de 9, así que no hay acarreos, y la suma es

$$1\,000\,100 + 100\,010 + 10\,011 + 1\,001 + 100 + 200 + 20 + 2 = 1\,111\,444 = T.$$

Las holguras de cada cláusula quedan determinadas por cuántos literales verdaderos tiene: falta $4 - t \in \{1, 2, 3\}$, y cada uno de esos valores se escribe de una sola manera con $\{1, 2\}$.

**Comprobación.** $\varphi$ tiene 10 asignaciones que la cumplen de 16, y de los $2^{14}$ subconjuntos de los 14 números, exactamente 10 suman $T$. Hay uno por asignación, como dice el ejercicio 5.

**Conclusión.** La tabla tiene 14 números de 7 cifras, y la meta es $T = 1\,111\,444$. Con $x_1 = x_2 = x_3 = x_4 = 1$, el subconjunto $\{y_1, y_2, y_3, y_4\}$ deja 1, 2 y 2 en las columnas de $C_1$, $C_2$ y $C_3$, y las holguras $g_1 + h_1$, $h_2$ y $h_3$ completan cada una hasta 4.

## Código

`extra 03/generate.py` construye la tabla como en la §8, arma el subconjunto de la asignación elegida, comprueba la suma, y cuenta las asignaciones que cumplen $\varphi$ y los subconjuntos que suman $T$. La salida está en `salida.txt`. La comprobación respalda el razonamiento, pero no lo sustituye.

**`fig1_tabla.png` (la tabla).** Los 14 números en sus columnas, con el subconjunto elegido en verde y la meta abajo.

**`fig2_columnas.png` (una asignación y su subconjunto).** Las tres columnas de cláusula, con los literales verdaderos en azul y las holguras en naranja, que llegan juntos a la meta 4.
