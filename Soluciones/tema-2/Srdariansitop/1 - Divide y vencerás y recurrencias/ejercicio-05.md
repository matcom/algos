# Pregunta 5: 

Una versión de la selección reparte los elementos en menores que x y mayores que x, sin cubeta de iguales. Si k es el número de menores devuelve x; si es menor, sigue en los menores; si no, sigue en los mayores con k menos los menores menos 1. Pasa miles de pruebas con elementos distintos. Construye la entrada más corta en la que falla, y explica qué hace la cubeta de iguales de la §9 que esta versión no hace.

---

## Convenciones

Como en la §9, `seleccionar(A, k)` devuelve el $k$-ésimo menor de la lista $A$, contando desde $k = 0$ (el mínimo), es decir, $\text{sorted}(A)[k]$. $A$ es una lista y **puede tener repetidos**. Tomamos el código de la §9 y cambiamos **solo el reparto**. El caso base (ordenar si $|A| \le 5$) y el pivote (la mediana de las medianas, calculada con la misma función) quedan iguales:

```
def sin_iguales(A, k):
    si |A| ≤ 5: devolver ordenar(A)[k]                 (igual que la §9)
    x ← mediana de las medianas de A                   (igual que la §9, con sin_iguales)
    menores ← [a ∈ A : a < x];   mayores ← [a ∈ A : a > x]
    L ← |menores|
    si k = L:  devolver x
    si k < L:  devolver sin_iguales(menores, k)
    si k > L:  devolver sin_iguales(mayores, k − L − 1)
```

Si llamamos $E$ al número de copias de $x$ en $A$, la versión de la §9 tiene además la cubeta `iguales`, con $E$ elementos, y sus tres casos son $k < L$, $L \le k < L + E$ y $k \ge L + E$, este último con $k - L - E$.

**Lema 0 (el pivote es un elemento de $A$).** Si cualquiera de las dos funciones termina sin error, devuelve un elemento de su lista de entrada. En particular, el pivote $x$ es un elemento de $A$, así que $E \ge 1$.

*Prueba.* Por inducción fuerte en $|A|$. El caso base devuelve un elemento de `ordenar(A)`. En el paso, $x$ es un elemento de la lista de medianas, que es una sublista de $A$, y se devuelve $x$ o el resultado de una llamada sobre `menores` o `mayores`, que también son sublistas de $A$. $\square$

---

## Por qué pasa las pruebas con elementos distintos

**Teorema 1.** Si los elementos de $A$ son distintos, `sin_iguales(A, k)` y `seleccionar(A, k)` hacen exactamente los mismos pasos y devuelven lo mismo, $\text{sorted}(A)[k]$.

**Demostración** (inducción fuerte en $n = |A|$).
1. *$n \le 5$:* las dos versiones ejecutan el mismo caso base.
2. *$n \ge 6$:* la lista de medianas está formada por elementos distintos de $A$, así que, por hipótesis de inducción, las dos versiones calculan el mismo pivote $x$. Por el lema 0, $x \in A$, y como los elementos son distintos, hay exactamente una copia: $E = 1$. Con $E = 1$, los casos de la §9 se convierten en los de la variante: $L \le k < L + 1$ equivale a $k = L$, y $k - L - E = k - L - 1$. Las cubetas `menores` y `mayores` son las mismas en las dos versiones, son sublistas de una lista sin repetidos (así que tampoco tienen repetidos) y son más cortas que $A$. Por hipótesis de inducción, las dos llamadas recursivas coinciden. $\blacksquare$

Esto explica por qué "pasa miles de pruebas con elementos distintos": en ese dominio es **la misma función** que la de la §9. El script lo comprueba con 3000 instancias al azar sin repetidos, de largo hasta 150. Para encontrar un fallo hace falta una entrada **con repetidos**.

---

## La entrada más corta en la que falla

**Proposición 2 (con 5 elementos o menos nunca falla).** Si $|A| \le 5$, `sin_iguales(A, k)` $= \text{sorted}(A)[k]$ para todo $0 \le k < |A|$, con o sin repetidos.

*Prueba.* Con $|A| \le 5$ se ejecuta directamente el caso base, que ordena $A$ (inserción, que es correcta con repetidos) y toma la posición $k$. La parte modificada, el reparto, no se ejecuta. $\square$

Por lo tanto, la entrada más corta que falla tiene al menos 6 elementos y, por el teorema 1, algún valor repetido. Hay una de 6 elementos con **un solo valor repetido**:
$$A = [0, 1, 1, 2, 3, 4], \qquad k = 2, \qquad \text{sorted}(A)[2] = 1 .$$

**Traza de la variante.**
1. $|A| = 6 > 5$. Los grupos de 5 son $[0, 1, 1, 2, 3]$ y $[4]$, con medianas $1$ y $4$. El pivote es la mediana de $[1, 4]$, que es la posición $(2-1)/\!/2 = 0$ de la lista ordenada, en el caso base: $x = 1$.
2. Reparto: $\text{menores} = [0]$ ($L = 1$) y $\text{mayores} = [2, 3, 4]$. La **segunda copia de 1 no va a ninguna parte**.
3. $k = 2 \ne L = 1$ y $k > L$, así que sigue en `mayores` con $k - L - 1 = 0$.
4. `sin_iguales([2, 3, 4], 0)` está en el caso base y devuelve $2$.

La variante devuelve $\mathbf{2}$, pero la respuesta es $\mathbf{1}$. $\blacksquare$

**Con la cubeta de la §9** el reparto es $\text{menores} = [0]$, $\text{iguales} = [1, 1]$ y $\text{mayores} = [2, 3, 4]$. Como $L = 1 \le k = 2 < L + E = 3$, devuelve $x = 1$, que es correcto.

**Todos los $k$ de la misma entrada** (salida del script):

| $k$ | correcto | variante |
|---|---|---|
| 0 | 0 | 0 ✓ |
| 1 | 1 | 1 ✓ |
| 2 | 1 | 2 ✗ |
| 3 | 2 | 3 ✗ |
| 4 | 3 | 4 ✗ |
| 5 | 4 | `IndexError`: se cae ✗ |

Con $k = 5$ sigue en `mayores` con $5 - 1 - 1 = 3$, pero `mayores` tiene 3 elementos y la posición 3 no existe. Una entrada todavía más simple que hace caer al programa es $[0, 0, 0, 0, 0, 0]$ con $k = 1$: el pivote es 0, $L = 0$, `mayores` queda vacía y se busca su posición 0.

**Comprobación exhaustiva.** El script prueba todas las listas de largo $n \le 6$ con valores en $\{0, \dots, n-1\}$ (con repetidos) y todos los $k$:

| $n$ | pares $(A, k)$ | devuelve mal | se cae |
|---|---|---|---|
| 1 a 5 | $1 + 8 + 81 + 1024 + 15625$ | 0 | 0 |
| 6 | 279 936 | 61 175 | 42 750 |

Esto confirma que la entrada más corta tiene 6 elementos. Además, sobre las **mismas** 3000 pruebas aleatorias del capítulo, que sí tienen repetidos, la variante falla en 2235.

---

## Qué hace la cubeta de iguales que esta versión no hace

### 1. Reparte $A$ sin perder elementos y traduce bien el rango

**Lema 3 (la partición de la §9).** Con las tres cubetas,
$$\text{sorted}(A) \;=\; \text{sorted}(\text{menores}) \;+\!\!+\; [\,x\,]^{E} \;+\!\!+\; \text{sorted}(\text{mayores}),$$
porque las tres cubetas forman una partición del multiconjunto $A$ (cada elemento es $<$, $=$ o $>$ que $x$, y solo una de las tres cosas), y todo menor va antes que toda copia de $x$, que va antes que todo mayor. Leyendo la posición $k$ en esa concatenación se obtienen exactamente los tres casos de la §9:
$$\text{sorted}(A)[k] = \begin{cases} \text{sorted}(\text{menores})[k] & k < L,\\ x & L \le k < L + E,\\ \text{sorted}(\text{mayores})[k - L - E] & k \ge L + E. \end{cases} \qquad \square$$

La variante, en cambio, trabaja como si fuera
$$\text{sorted}(\text{menores}) \;+\!\!+\; [\,x\,] \;+\!\!+\; \text{sorted}(\text{mayores}),$$
que tiene $n - (E - 1)$ elementos: **pierde las otras $E - 1$ copias de $x$**. Sus tres casos traducen mal el rango.
- Si $L < k < L + E$, la respuesta es $x$, pero la variante no lo reconoce (solo mira $k = L$) y se va a `mayores`.
- Si $k > L$ y la recursión en `mayores` terminara bien, la variante devolvería $\text{sorted}(\text{mayores})[k - L - 1] = \text{sorted}(A)[k + E - 1]$, es decir, **corrida $E - 1$ lugares** hacia los mayores. Si $k + E - 1 \ge n$, esa posición no existe y el programa se cae.

En el ejemplo, $E = 2$: para $k = 2, 3, 4$ devuelve $\text{sorted}(A)[3], [4], [5] = 2, 3, 4$, y para $k = 5$ busca $\text{sorted}(A)[6]$ y se cae. Es exactamente la tabla de arriba.

En resumen, la cubeta de iguales hace dos cosas que la variante no hace: **reconoce las $E$ posiciones** que ocupa $x$ en el orden ($L \le k < L + E$), y al pasar a los mayores **descuenta todas las copias** ($k - L - E$, no $k - L - 1$). Con elementos distintos, $E = 1$ y las dos cosas coinciden con lo que hace la variante. Por eso el error es invisible para esas pruebas.

### 2. Saca a todos los iguales del problema de una vez

La variante saca a los iguales del problema, pero sin contarlos, y por eso falla. ¿Se podría arreglar sin cubeta, mandando las copias de $x$, menos una, con los mayores? Así la cuenta $k - L - 1$ vuelve a ser correcta, porque $\text{menores} + [x] + \text{resto}$ es una partición de $A$. Pero se pierde la otra mitad del trabajo de la cubeta: **la garantía de costo**.

- El conteo de la §9 dice que al menos $3n/10 - 6$ elementos son **mayores o iguales** que $x$ y por eso no están en `menores`, y por simetría, al menos $3n/10 - 6$ son **menores o iguales** y no están en `mayores`. Las dos cotas usan que **los iguales no entran en la cubeta donde se sigue**. El propio capítulo lo advierte: "el conteo funciona porque los iguales tienen su propia cubeta".
- Si los iguales van con los mayores, esa cubeta puede tener casi todo $A$. Con todos los elementos iguales y $k = \lfloor n/2 \rfloor$, cada nivel quita **un solo** elemento, así que se recorren al menos $n/2$ niveles de tamaño al menos $n/2$, y el reparto solo ya cuesta $\ge n^2/4$ comparaciones: $\Theta(n^2)$.

El script lo mide con el mismo pivote que el capítulo:

| $n$ | todos iguales: con cubeta | todos iguales: sin cubeta | valores en $\{0,1,2\}$: con cubeta | valores en $\{0,1,2\}$: sin cubeta |
|---|---|---|---|---|
| 100 | 339 | 9 169 | 361 | 1 521 |
| 400 | 1 391 | 149 695 | 1 462 | 17 563 |
| 1600 | 5 593 | 2 400 547 | 5 939 | 355 471 |

Con la cubeta, el costo es lineal (unas $3{,}5\,n$ comparaciones). Sin ella, crece como $n^2$: con $n = 1600$ son $2\,400\,547 \approx 0{,}94\,n^2$. Es lo que dice la §9: "con muchos repetidos, todos los iguales al pivote salen del problema de una vez".

**Conclusión.** La variante es correcta con elementos distintos (teorema 1), y por eso pasa esas pruebas. Con 5 elementos o menos tampoco puede fallar, porque el caso base ordena. La entrada más corta en la que falla tiene 6 elementos, por ejemplo $A = [0, 1, 1, 2, 3, 4]$ con $k = 2$: devuelve 2 en lugar de 1, y con $k = 5$ se cae. La cubeta de iguales de la §9 hace dos cosas. **Contabiliza** las $E$ copias del pivote: reconoce que la respuesta es $x$ cuando $L \le k < L + E$ y descuenta las $E$ copias al pasar a los mayores, lo que mantiene la correspondencia exacta de rangos del lema 3. Y las **saca todas de una vez** de la cubeta donde se sigue, que es lo que hace valer la cota $7n/10 + 6$ y el costo lineal aun con muchos repetidos. La variante saca las copias, pero no las cuenta; arreglarla mandándolas con los mayores las cuenta, pero no las saca.

## Código

`extra 05/generate.py` contiene la `seleccionar` del capítulo (copiada de la §9), la variante `sin_iguales` del enunciado y `resto_sin_pivote` (sin cubeta, con los iguales con los mayores, correcta pero lenta). Comprueba el teorema 1 con 3000 instancias sin repetidos, cuenta cuántas de las 3000 pruebas del capítulo con repetidos hacen fallar a la variante (2235), hace la búsqueda exhaustiva para $n \le 6$ y mide las comparaciones con muchos repetidos. Todas las tablas de la solución salen de su salida.

**`fig1_reparto_con_y_sin_cubeta.png` (la entrada más corta).** Para $A = [0, 1, 1, 2, 3, 4]$ y $k = 2$, muestra arriba $A$ ordenado, con la respuesta correcta en verde. Debajo, los dos repartos alrededor del pivote $x = 1$. Con la cubeta, menores, iguales y mayores son una partición y se devuelve $x$. Sin ella, la segunda copia de 1 (violeta) no está en ninguna cubeta, se sigue en los mayores con $k = 0$ y se devuelve 2.

**`fig2_traza_variante.gif` (traza de la variante).** Ejecuta la variante sobre la entrada mínima para cada $k = 0, \dots, 5$, un paso por fotograma: la llamada, el reparto (con la copia perdida en violeta), el caso base y el resultado. Se ve cómo $k = 0, 1$ salen bien, $k = 2, 3, 4$ devuelven el elemento corrido un lugar y $k = 5$ termina en `IndexError`.

**`fig3_fallos_por_n.png` (comprobación exhaustiva).** La fracción de pares $(A, k)$ en los que la variante falla, para todas las listas de largo $n \le 6$ con valores en $\{0, \dots, n-1\}$. Hasta $n = 5$ es 0, como dice la proposición 2. Con $n = 6$ falla en el 37,1% de los pares: 61 175 veces devuelve un valor equivocado y 42 750 se cae. Esto confirma que 6 es el largo mínimo.

**`fig4_costo_con_repetidos.png` (la cubeta saca a los iguales de una vez).** Comparaciones divididas por $n$, con todos los elementos iguales (izquierda) y con valores en $\{0, 1, 2\}$ (derecha), para la versión del capítulo y para la versión sin cubeta que manda los iguales con los mayores. La primera se queda plana, porque es lineal. La segunda crece con $n$, porque es cuadrática. Ilustra la sección 2, pero la cota $\Omega(n^2)$ está demostrada en el texto.
