# Pregunta 9: 

**[entrada que rompe]** Con tres claves, da una función $w(i, j)$ que no dependa de la raíz, con $w(i, i) = 0$ y valores que pueden ser negativos, que cumpla la desigualdad del cuadrilátero (también con $b = c$) y para la que la mayor raíz óptima no cumpla $K(i, j-1) \le K(i, j) \le K(i+1, j)$. ¿En qué caso de la demostración del Lema 1 se rompe el argumento?

---

## Convenciones

Seguimos las §2, §5 y §6, con una $w$ cualquiera en lugar de las sumas de frecuencias: $c(i, i) = 0$,

$$c(i, j) = w(i, j) + \min_{i < k \le j} \bigl( c(i, k-1) + c(k, j) \bigr),$$

y $K(i, j)$ es la mayor raíz que realiza el mínimo. Con tres claves las fronteras son $0, 1, 2, 3$. La desigualdad del cuadrilátero, para $a \le b \le c \le d$, es $w(a, c) + w(b, d) \le w(a, d) + w(b, c)$, y con $b = c$ (usando $w(b, b) = 0$) dice $w(a, b) + w(b, d) \le w(a, d)$. La monotonía por inclusión pide $w(b, c) \le w(a, d)$ si $[b, c] \subseteq [a, d]$.

## La entrada que rompe

$$w(0,1) = -1,\quad w(0,2) = 0,\quad w(0,3) = 0,\quad w(1,2) = 0,\quad w(1,3) = -2,\quad w(2,3) = -2,$$

y $w(i, i) = 0$. No depende de la raíz: es un número por intervalo.

**Cumple la desigualdad del cuadrilátero, también con $b = c$.** Las cuaternas con $a = b$ o $c = d$ dan los mismos términos a los dos lados. Quedan:

| $(a, b, c, d)$ | lado izquierdo | lado derecho | |
|---|---|---|---|
| $(0, 1, 1, 2)$ | $w(0,1) + w(1,2) = -1$ | $w(0,2) = 0$ | ✓ |
| $(0, 1, 1, 3)$ | $w(0,1) + w(1,3) = -3$ | $w(0,3) = 0$ | ✓ |
| $(0, 2, 2, 3)$ | $w(0,2) + w(2,3) = -2$ | $w(0,3) = 0$ | ✓ |
| $(1, 2, 2, 3)$ | $w(1,2) + w(2,3) = -2$ | $w(1,3) = -2$ | ✓ |
| $(0, 1, 2, 3)$ | $w(0,2) + w(1,3) = -2$ | $w(0,3) + w(1,2) = 0$ | ✓ |

Las cuatro primeras son las de $b = c$; la última es la única con $a < b < c < d$. El script recorre todas las cuaternas $a \le b \le c \le d$ y no encuentra ninguna violación.

**No es monótona por inclusión**: $[1, 2] \subseteq [1, 3]$ pero $w(1, 2) = 0 > w(1, 3) = -2$. Es la única violación.

**Las tablas.**

| celda | $w$ | candidatos $c(i, k-1) + c(k, j)$ | $c$ | $K$ |
|---|---|---|---|---|
| $[0,1]$ | $-1$ | $k{=}1$: $0$ | $-1$ | 1 |
| $[1,2]$ | $0$ | $k{=}2$: $0$ | $0$ | 2 |
| $[2,3]$ | $-2$ | $k{=}3$: $0$ | $-2$ | 3 |
| $[0,2]$ | $0$ | $k{=}1$: $0 + c(1,2) = 0$; $k{=}2$: $c(0,1) + 0 = -1$ | $-1$ | **2** |
| $[1,3]$ | $-2$ | $k{=}2$: $0 + c(2,3) = -2$; $k{=}3$: $c(1,2) + 0 = 0$ | $-4$ | 2 |
| $[0,3]$ | $0$ | $k{=}1$: $0 + c(1,3) = -4$; $k{=}2$: $c(0,1) + c(2,3) = -3$; $k{=}3$: $c(0,2) + 0 = -1$ | $-4$ | **1** |

Todos los mínimos son únicos, así que la mayor raíz óptima es la única y el ejemplo no depende de cómo se rompen los empates.

**Falla la monotonía de la raíz**: $K(0, 2) = 2 > K(0, 3) = 1$, es decir, $K(i, j-1) \le K(i, j)$ falla en $(i, j) = (0, 3)$. Al agregar la clave 3 por la derecha, la raíz óptima salta a la izquierda (figura 2).

**Y Knuth da un resultado equivocado.** La franja de $[0, 3]$ es $[K(0,2),\, K(1,3)] = [2, 2]$, así que el algoritmo de la §4 prueba solo $k = 2$ y devuelve $c(0, 3) = 0 + (-3) = -3$, cuando el verdadero es $-4$, con $k = 1$.

**Cómo se encontró.** Con una búsqueda exhaustiva sobre los valores enteros de $-3$ a $3$ para los seis $w(i, j)$, quedándose con las $w$ que cumplen el cuadrilátero, tienen todos los mínimos únicos y violan la monotonía de $K$. Esta es una de las de menor $\sum |w(i, j)|$.

## ¿En qué caso de la demostración del Lema 1 se rompe el argumento?

$c$ deja de cumplir la desigualdad del cuadrilátero, y solo en cuaternas con $b = c$: el script encuentra exactamente $(0, 2, 2, 3)$, con $c(0,2) + c(2,3) = -3 > c(0,3) = -4$, y $(1, 2, 2, 3)$, con $c(1,2) + c(2,3) = -2 > c(1,3) = -4$. El Lema 2 necesita justamente la segunda: su demostración de $K(i, j-1) \le K(i, j)$ con $i = 0$, $j = 3$, $k = 1$, $k' = 2$ usa la desigualdad sobre $k \le k' \le j-1 \le j$, que es $(1, 2, 2, 3)$.

Repitamos el Lema 1 en $(a, b, d) = (1, 2, 3)$. Es el **caso $b = c$** (el intervalo de dentro es vacío), y hay que probar $c(1, 2) + c(2, 3) \le c(1, 3)$:

1. $z = K(1, 3) = 2 \le b = 2$, así que se propone $z$ como raíz de $[a, b] = [1, 2]$: $c(1, 2) + c(2, 3) \le w(1, 2) + c(1, 1) + c(2, 2) + c(2, 3) = 0 + 0 + 0 - 2 = -2$. ✓
2. La inducción sobre $(z, b, b, d) = (2, 2, 2, 3)$ es trivial ($a = b$): $c(2, 2) + c(2, 3) \le c(2, 3)$. ✓
3. Falta pasar de $w(a, b) + c(a, z-1) + c(z, d)$ a $w(a, d) + c(a, z-1) + c(z, d) = c_z(a, d) = c(a, d)$, y para eso la demostración usa **la monotonía** $w(a, b) \le w(a, d)$, es decir, $w(1, 2) \le w(1, 3)$. Pero $w(1, 2) = 0 > -2 = w(1, 3)$. ✗

El argumento se rompe ahí: la cota que da la raíz propuesta es $-2$, y $c(1, 3) = -4$ es menor. Es lo que anuncia la §5: "la monotonía de $w$ solo se usó en el caso $b = c$, donde el intervalo de dentro es vacío y no tiene raíz que proponer". En el caso $b < c$ cada intervalo tiene una raíz que proponer y basta con la desigualdad del cuadrilátero de $w$. En el caso $b = c$, en cambio, el intervalo de dentro es vacío: no hay un $w(b, c)$ del lado derecho que absorba el $w(a, b)$ que aparece al proponer la raíz, y hay que acotarlo contra $w(a, d)$ con la monotonía.

**Por qué no alcanza el cuadrilátero con $b = c$.** Esa desigualdad, $w(a, b) + w(b, d) \le w(a, d)$, compara los dos pedazos juntos con el total, mientras que la demostración necesita acotar **un solo** pedazo, $w(a, b)$, por el total. Con valores no negativos lo primero implica lo segundo, porque $w(a, b) \le w(a, b) + w(b, d)$; con valores negativos no. En el ejemplo, $w(1,2) + w(2,3) = -2 \le w(1,3) = -2$ se cumple con igualdad gracias al $w(2, 3) = -2$, pero el pedazo $w(1, 2) = 0$ solo es mayor que el total.

**Comprobación experimental.** Entre 4000 funciones $w$ al azar (de 3 a 5 claves, valores de $-4$ a $4$) que cumplen el cuadrilátero, también con $b = c$, las 730 monótonas por inclusión dan siempre una $K$ monótona, como dicen los Lemas 1 y 2, y de las 3270 no monótonas, 661 dan una $K$ que no lo es. La monotonía no es un adorno de la demostración. Esto respalda el análisis, pero no lo sustituye.

**Conclusión.** Con $w(0,1) = -1$, $w(1,3) = w(2,3) = -2$ y $w = 0$ en los demás intervalos, $w$ cumple la desigualdad del cuadrilátero, también con $b = c$, pero $K(0, 2) = 2 > K(0, 3) = 1$, y Knuth devuelve $-3$ en lugar de $-4$. El Lema 1 se rompe en el caso $b = c$, en el paso que usa la monotonía $w(a, b) \le w(a, d)$, que aquí falla porque $w(1, 2) = 0 > w(1, 3) = -2$.

## Código

`extra 09/generate.py` verifica la $w$ del ejemplo (el cuadrilátero, la monotonía, las tablas, la violación de $K$ y el resultado del algoritmo de Knuth), lista las cuaternas donde falla el cuadrilátero de $c$ y hace el experimento. La salida está en `salida.txt`.

**`fig1_tablas.png` (la entrada).** Las tablas $w$, $c$ y $K$. En rojo: el par $w(1,2) > w(1,3)$ que viola la monotonía, las tres celdas de la desigualdad $c(1,2) + c(2,3) \le c(1,3)$ que falla, y las dos raíces $K(0,2) = 2 > K(0,3) = 1$.

**`fig2_arboles.png` (la raíz salta a la izquierda).** Los árboles óptimos de las claves $\{1, 2\}$, con raíz 2 y costo $-1$, y de $\{1, 2, 3\}$, con raíz 1 y costo $-4$.

**`fig3_paso_que_falla.png` (el caso del Lema 1).** La cadena del caso $b = c$ con $(a, b, d) = (1, 2, 3)$: en verde los pasos que valen, en rojo el que usa la monotonía y falla.

**`fig4_experimento.png` (comprobación experimental).** Fracción de funciones $w$ al azar que cumplen el cuadrilátero y dan una $K$ no monótona: 0 de 730 entre las monótonas por inclusión, 661 de 3270 entre las que no lo son.
