# Pregunta 11: 

Cambia en el código las ventanas de $2 \times 3$ por ventanas de $2 \times 2$ (`ventanas_legales(largo=2)`). Muestra que para la máquina del ejemplo no cambia nada en la fila de la §4, y explica por qué. Después diseña una máquina de dos estados con una movida a la izquierda, y encuentra una fila de arriba y una de abajo que pasan todas las ventanas de $2 \times 2$ sin que la de abajo sea una sucesora. ¿Qué paso del lema 2 falla?

---

**Notación.** Como en el capítulo, una fila es `#`, la cinta con el estado escrito justo delante de la celda que lee, y `#`. Una ventana de $2 \times \ell$ es un par (trozo de $\ell$ columnas de arriba, mismo trozo de abajo), y es **legal** si aparece en algún paso real de la máquina: una configuración y una de sus sucesoras, o la misma si no tiene movidas. Las movidas que saldrían de la cinta no se hacen. Una fila de abajo **pasa** si todas sus ventanas son legales. El Lema 2 del capítulo dice que, con $\ell = 3$, las filas que pasan son exactamente las sucesoras.

## Con la máquina del ejemplo no cambia nada

Con `ventanas_legales(largo=2)`, la máquina del ejemplo tiene 47 ventanas legales en lugar de 182, y el número no cambia con configuraciones de 5, 6 o 7 celdas. Desde la fila de la §4, `# 0 q0 1 0 #`, se recorren todas las filas de abajo sobre los seis símbolos, y pasan las mismas dos que con $2 \times 3$:

`# 0 1 q0 0 #` y `# 0 1 qa 0 #`, que son exactamente sus sucesoras.

No es una casualidad de esa fila. En las 2 430 filas de arriba con 5 celdas de cinta, ninguna deja pasar con $2 \times 2$ una fila que no sea sucesora.

**Por qué.** En un paso de una máquina que solo se mueve a la derecha cambian **dos** columnas: la del estado y la de la celda que lee, `q a` → `b q'`. Una ventana de dos columnas las ve juntas.

**Lema 1.** Si la máquina solo tiene movidas a la derecha, la fila de arriba es una configuración y todas las ventanas de $2 \times 2$ son legales, entonces la fila de abajo es una sucesora (o la misma, si no hay movidas).

*Demostración.* Sea $j$ la columna del estado $q$ arriba, y $a$ el símbolo de la columna $j+1$. En un paso real con el estado en la columna $p$ solo cambian las columnas $p$ y $p+1$, y el `#` nunca cambia.

1. *Las columnas $j$ y $j+1$.* La ventana de columnas $j, j+1$ tiene arriba `q a`, y es legal, así que sale de un paso real en el que `q` lee `a` en esas dos columnas. Abajo tiene el resultado de una transición de $(q, a)$: `b q'`, o `q a` si no hay movidas. Ese resultado depende solo de $q$ y $a$.
2. *Las demás columnas.* Sea $k \ge 1$ una columna distinta de $j$ y $j+1$. La ventana de columnas $k-1, k$ no tiene ningún estado arriba. En un paso real, la segunda columna de una ventana así no cambia, porque cambiar exige que el estado esté en la columna $k$ o en la $k-1$. Así que la fila de abajo tiene en la columna $k$ el mismo símbolo que arriba. La columna 0 es `#` y no cambia.
3. *El borde.* Si la movida dejara el estado sobre el `#` de la derecha, la ventana de columnas $j+1, j+2$ sería `a #` arriba y `q' #` abajo, que no aparece en ningún paso real, porque esas movidas no se hacen.

Así que la fila de abajo es la de arriba con una transición de $(q, a)$ aplicada. $\square$

## Una máquina con una movida a la izquierda

Sea la máquina con estados $q_0$ y $q_1$ y

$$\delta(q_0, 0) = \{(q_0, 0, +1)\}, \qquad \delta(q_0, 1) = \{(q_1, 1, -1)\},$$

con $q_1$ sin movidas. Tiene 53 ventanas legales de $2 \times 2$ y 195 de $2 \times 3$, también estables con 5, 6 y 7 celdas.

Una movida a la izquierda cambia **tres** columnas: `x q a` → `q' x b`. Por eso hay filas falsas que pasan. Desde la fila de arriba

`# 0 0 q0 1 0 #`

la única sucesora es `# 0 q1 0 1 0 #`, pero con ventanas de $2 \times 2$ pasa también

`# 0 0 0 1 0 #`, una fila **sin estado**, que no es sucesora de nadie.

Sus seis ventanas son legales. Las de columnas 0-1, 1-2, 4-5 y 5-6 no tienen estado y no cambian. Las dos que tocan el estado salen de pasos reales **distintos**:

- La ventana de columnas 2-3, `0 q0 / 0 0`, sale del paso `# 0 q0 0 0 0 0 #` → `# 0 0 q0 0 0 0 #`. Ahí $q_0$ lee un 0 y se va a la **derecha**, fuera de la ventana.
- La ventana de columnas 3-4, `q0 1 / 0 1`, sale del paso `# 0 0 0 0 q0 1 #` → `# 0 0 0 q1 0 1 #`. Ahí $q_0$ lee el 1 y se va a la **izquierda**, fuera de la ventana.

Cada ventana explica la desaparición del estado con una movida distinta, que lo saca hacia el otro lado, y las dos son coherentes en la columna que comparten. Con $2 \times 3$, la ventana de columnas 2-4, `0 q0 1 / 0 0 1`, es ilegal: el estado lee un 1, así que tiene que ir a la izquierda, y abajo debería estar `q1 0 1`.

El caso no es aislado. En las 2 430 filas de arriba con 5 celdas de cinta, con $2 \times 2$ hay 486 en las que pasa alguna fila falsa, y con $2 \times 3$ ninguna.

## Qué paso del Lema 2 falla

Falla el **caso 3**, el de la ventana centrada en el estado. Con $2 \times 3$, la ventana de columnas $j-1, j, j+1$ contiene a la vez la columna a la que puede ir el estado por la izquierda, la del estado y la celda que lee. Como es legal, sale de **un solo** paso real, y lo que hay abajo en esas tres columnas es el resultado de una sola transición de $(q, a)$.

Con ventanas de dos columnas no existe ninguna ventana que contenga las tres. Las columnas que cambia una movida a la izquierda quedan repartidas entre la ventana $j-1, j$, que no ve el símbolo leído, y la ventana $j, j+1$, que no ve la columna $j-1$, adonde va el estado. Cada una puede venir de un paso real distinto, y en la columna $j$ que comparten coinciden los símbolos, pero no la transición que se aplicó. Así, en el ejemplo, una aplica "lee 0, a la derecha" y la otra "lee 1, a la izquierda", y entre las dos el estado desaparece. El argumento "lo de abajo depende solo de la ventana de arriba" deja de valer, porque ya no hay una ventana que contenga todo lo que el paso cambia.

Con movidas solo a la derecha, lo que cambia el paso cabe en dos columnas, y por eso el Lema 1 sí vale con ventanas de $2 \times 2$.

**Conclusión.** El ancho de la ventana tiene que cubrir todas las columnas que puede cambiar un paso. Una movida a la derecha cambia dos, `q a` → `b q'`, y para la máquina del ejemplo, que solo se mueve a la derecha, basta con $2 \times 2$: la fila de la §4 deja pasar solo sus dos sucesoras. Una movida a la izquierda cambia tres, `x q a` → `q' x b`, y con ventanas de dos columnas dos ventanas vecinas pueden explicar el paso con transiciones distintas: `# 0 0 q0 1 0 #` deja pasar `# 0 0 0 1 0 #`, sin estado. Es el caso 3 del Lema 2 el que necesita ventanas de tres columnas.

## Código

`extra 11/generate.py` reconstruye las ventanas legales con cualquier ancho y busca, columna por columna, todas las filas de abajo que pasan. Lo hace para la máquina del ejemplo y para la máquina con la movida a la izquierda, con ventanas de $2 \times 2$ y de $2 \times 3$. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_fila_falsa.png` (una máquina con una movida a la izquierda).** La fila de arriba `# 0 0 q0 1 0 #` con su sucesora real y con la fila falsa. Cada barra es una ventana, verde si es legal y roja si no. La fila falsa pasa todas las de $2 \times 2$ y falla una de $2 \times 3$.

**`fig2_conteos.png` (qué paso del Lema 2 falla).** Cuántas filas de arriba de 5 celdas dejan pasar alguna fila falsa: 0 para la máquina del ejemplo con los dos anchos, 0 para la máquina nueva con $2 \times 3$ y 486 con $2 \times 2$.
