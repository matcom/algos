# Pregunta 6: 

**[demostración]** Demuestra que, si $n$ es una potencia de 2, Hirschberg calcula a lo sumo $2nm$ celdas. Construye entradas con $n = 5$ y con $n = 9$ que obliguen a más de $2nm$ celdas con el código de la §10, y demuestra que con $n = 3$ o $n = 7$ ninguna entrada lo logra.

---

## Convenciones

Contamos las celdas como el código de la §10: `fila_adelante` y `fila_atras` suman $j_1 - j_0$ por cada fila de $X$ que procesan, y el caso de una letra suma $j_1 - j_0$ por recorrer el pedazo de $Y$. Llamamos $C(X, Y)$ al total de celdas de `hirschberg(X, Y)` y escribimos $n = |X|$, $m = |Y|$.

**Lo que hace cada llamada.** Del código salen tres hechos que usan todas las demostraciones:

1. Si $n = 0$ o $m = 0$, la llamada no calcula nada: $C = 0$.
2. Si $n = 1$ y $m \ge 1$, recorre $Y$ una vez: $C = m$.
3. Si $n \ge 2$ y $m \ge 1$, con $h = \lfloor n/2 \rfloor$ calcula $h \cdot m$ celdas hacia adelante y $(n - h)\, m$ hacia atrás, exactamente $nm$, y después recurre sobre $\lfloor n/2 \rfloor$ letras de $X$ con $k$ letras de $Y$ (la mitad de arriba) y sobre $\lceil n/2 \rceil$ letras de $X$ con $m - k$ letras de $Y$ (la de abajo), para algún $0 \le k \le m$ que depende de la entrada:
$$C(X, Y) = nm + C(X_{<h}, Y_{<k}) + C(X_{\ge h}, Y_{\ge k}).$$

$G$ es la función del Lema 4: $G(1) = 1$ y $G(n) = n + G(\lceil n/2 \rceil)$. Sus primeros valores son $G(1..9) = 1, 3, 6, 7, 11, 12, 14, 15, 20$.

## Si $n$ es potencia de 2, a lo sumo $2nm$ celdas

**Teorema.** Si $n = 2^p$, entonces $C(X, Y) \le (2n - 1)\, m \le 2nm$ para todo $Y$ de largo $m$.

**Demostración.** Por inducción en $p$, para todo $m \ge 0$ a la vez.

1. *Base, $p = 0$ ($n = 1$).* Por los hechos 1 y 2, $C \le m = (2 \cdot 1 - 1)\, m$.
2. *Paso, $p \ge 1$.* Si $m = 0$, $C = 0$. Si $m \ge 1$, por el hecho 3, como $n$ es par las dos mitades de $X$ tienen $n/2 = 2^{p-1}$ letras, y por hipótesis de inducción (que vale para cualquier largo de $Y$, también 0)
$$C(X, Y) \le nm + \Bigl(2\tfrac{n}{2} - 1\Bigr) k + \Bigl(2\tfrac{n}{2} - 1\Bigr)(m - k) = nm + (n-1)\, m = (2n - 1)\, m.$$
3. Como $m \ge 0$, $(2n - 1)\, m \le 2nm$. $\blacksquare$

La cota $(2n - 1)\, m$ se alcanza (ver abajo, con $X$ e $Y$ sin letras comunes), y es la razón $15/8 = 1{,}875$ de la §10 para $n = 8$. Coincide con $G(2^p) = 2^{p+1} - 1$: la recurrencia de $G$ con $n$ par no tiene techos que redondear.

## Entradas con $n = 5$ y $n = 9$ que pasan de $2nm$

**Construcción.** $X = \text{A}^n$ e $Y = \text{B}^m$ con $m \ge 1$, o cualquier par de cadenas sin letras en común.

**Lema.** Si $X$ e $Y$ no tienen letras en común, $C(X, Y) = G(n)\, m$ para todo $m \ge 1$.

*Demostración.* Por inducción en $n$. Si $n = 1$, el hecho 2 da $m = G(1)\, m$. Si $n \ge 2$, toda subsecuencia común es vacía, así que $F_t = B_t = 0$ para todo $t$, todas las sumas valen 0 y `max` devuelve el primer índice, $t = 0$: $k = j_0$. La mitad de arriba recibe un pedazo vacío de $Y$ y no calcula nada (hecho 1). La de abajo recibe $\lceil n/2 \rceil$ letras de $X$ con **todo** $Y$, y sigue sin letras comunes. Por el hecho 3 y la hipótesis de inducción,
$$C(X, Y) = nm + 0 + G(\lceil n/2 \rceil)\, m = G(n)\, m. \qquad \square$$

**Cuentas.**

- $n = 5$: $G(5) = 5 + G(3) = 5 + 3 + G(2) = 5 + 3 + 2 + G(1) = 11$. La entrada hace $11m > 10m = 2nm$ celdas. Por ejemplo, con $m = 6$ son 66 celdas contra $2nm = 60$ (figura 2): el primer nivel calcula $5 \cdot 6 = 30$, el de abajo con 3 letras $18$, el de 2 letras $12$ y la última letra $6$.
- $n = 9$: $G(9) = 9 + G(5) = 20$. La entrada hace $20m > 18m = 2nm$; es la razón $20/9 = 2{,}222$ de la §10.

El script lo comprueba con $m = 1, 2, 5, 10$ (11, 22, 55 y 110 celdas para $n = 5$; 20, 40, 100 y 200 para $n = 9$). También con palabras: PERRO contra GATO hace 44 celdas ($> 40$) y MANZANITA contra BOLSO hace 100 ($> 90$). PERRO y GATO comparten la O, pero no la necesitan para caer en el peor caso.

**Por qué pasa.** El techo $\lceil n/2 \rceil$ deja a la mitad de abajo con una letra más que la de arriba cuando $n$ es impar, y la entrada sin letras comunes le da siempre a esa mitad todo $Y$. Con $n = 5$ las mitades son $2 + 3$, luego $1 + 2$; las celdas por columna suman $5 + 3 + 2 + 1 = 11$, mientras que $2n = 10$.

## Con $n = 3$ o $n = 7$ ninguna entrada lo logra

**Teorema.** Si $n = 3$ o $n = 7$, $C(X, Y) \le 2nm$ para toda entrada.

**Demostración para $n = 3$.** Si $m = 0$ no hay celdas. Si no, $h = 1$ y por el hecho 3
$$C = 3m + C(X_{<1}, Y_{<k}) + C(X_{\ge 1}, Y_{\ge k}).$$
La mitad de arriba tiene 1 letra: por los hechos 1 y 2, $C(X_{<1}, Y_{<k}) \le k$. La de abajo tiene 2 letras, una potencia de 2: por el teorema de arriba, $C(X_{\ge 1}, Y_{\ge k}) \le 3(m - k)$. Entonces
$$C \le 3m + k + 3(m - k) = 6m - 2k \le 6m = 2 \cdot 3 \cdot m.$$

**Demostración para $n = 7$.** Si $m = 0$ no hay celdas. Si no, $h = 3$:
$$C = 7m + C(X_{<3}, Y_{<k}) + C(X_{\ge 3}, Y_{\ge k}).$$
La mitad de arriba tiene 3 letras, y por el caso anterior $C(X_{<3}, Y_{<k}) \le 6k$. La de abajo tiene 4, potencia de 2, y $C(X_{\ge 3}, Y_{\ge k}) \le 7(m - k)$. Entonces
$$C \le 7m + 6k + 7(m - k) = 14m - k \le 14m = 2 \cdot 7 \cdot m. \qquad \blacksquare$$

Es el Lema 4 con números: $G(3) = 3 + G(2) = 6 = 2 \cdot 3$ y $G(7) = 7 + G(4) = 14 = 2 \cdot 7$, y el Lema 4 dice $C \le G(n)\, m$. La cota se alcanza con igualdad (sin letras comunes, $6m$ y $14m$), pero no se supera: el exceso que la mitad grande trae en $n = 3$ y $n = 7$ lo compensa que la mitad grande es una potencia de 2, que tiene una celda de holgura por columna ($G(2^p) = 2 \cdot 2^p - 1$).

**Comprobación exhaustiva.** El script recorre todas las cadenas sobre $\{\text{A}, \text{B}\}$ con $n = 1, \dots, 9$ y $m$ hasta 8, 7, 6 o 4 según $n$ (más de 45 000 pares), y en todas $C \le G(n)\, m$. El máximo de $C/m$ es exactamente $G(n)$: $6$ para $n = 3$ y $14$ para $n = 7$ (iguales a $2n$), $11$ para $n = 5$ y $20$ para $n = 9$ (mayores que $2n$), y $7$ y $15$ para $n = 4$ y $n = 8$ (menores que $2n$). Esto respalda las demostraciones, pero no las sustituye.

**Una observación.** Entre $n = 1$ y $64$, los $n$ con $G(n) \le 2n$, es decir, aquellos en los que ninguna entrada pasa de $2nm$, son 1, 2, 3, 4, 6, 7, 8, 12, 14, 15, 16, 24, 28, 30, 31, 32, 48, 56, 60, 62, 63 y 64 (figura 1): en binario, un bloque de unos seguido de ceros. Lo calculamos para $n \le 64$, y no lo demostramos en general.

**Conclusión.** Con $n$ potencia de 2 Hirschberg calcula a lo sumo $(2n - 1)m \le 2nm$ celdas, porque las mitades son exactas. Con $n = 5$ y $n = 9$, dos cadenas sin letras comunes obligan a $G(n)\, m = 11m$ y $20m$ celdas, más que $2nm$. Con $n = 3$ y $n = 7$ la mitad grande es una potencia de 2, y el total queda en $6m$ y $14m$, exactamente $2nm$ en el peor caso, nunca más.

## Código

`extra 06/generate.py` usa el `hirschberg` de la §10 con el contador `CELDAS`, calcula $G$, prueba la familia sin letras comunes y recorre todas las entradas pequeñas sobre $\{\text{A}, \text{B}\}$. La salida está en `salida.txt`.

**`fig1_exceso_G.png` (cuándo se pasa de $2nm$).** $G(n) - 2n$ para $n = 1, \dots, 40$: en verde los $n$ con $G(n) \le 2n$ (barras en $-1$ para las potencias de 2, puntos en 0 para $n = 3, 6, 7, \dots$), en rojo los que superan $2n$, como 5 y 9.

**`fig2_recursion_sin_comunes.png` (la construcción).** La recursión de Hirschberg con $X = \text{A}^n$ e $Y = \text{B}^6$, para $n = 4$ y $n = 5$. En cada nivel la mitad de arriba recibe un $Y$ vacío y la de abajo se queda con todo; los números en azul son las celdas de cada nivel y el naranja la última letra. Con $n = 4$ suman $7m = 42 \le 48$, y con $n = 5$ suman $11m = 66 > 60$.

**`fig3_maximo_exhaustivo.png` (comprobación experimental).** El máximo de celdas$/m$ sobre todas las entradas con alfabeto $\{\text{A}, \text{B}\}$, para $n = 1, \dots, 9$, junto a $G(n)$ y a $2n$. El máximo coincide con $G(n)$ en todos los casos.
