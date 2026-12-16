# Ejercicio 6 — Buscar en una matriz con filas y columnas ordenadas

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★ · usa las conferencias 3 y 5*

## Enunciado

> Una matriz $n \times n$ tiene filas y columnas ordenadas de forma creciente. Diseña un algoritmo que decida si contiene un valor $x$ en $O(n)$ comparaciones, demuestra su correctitud con un invariante, y demuestra con un adversario que no se puede en $o(n)$. (C3, C5)

*(Transcrito de la imagen de la página 4 del PDF, no del texto extraído, para no perder ningún símbolo.)*

## Respuesta

| Pregunta del ciclo (conferencia 2) | Respuesta | Sección |
|---|---|---|
| ¿Qué algoritmo? | **Búsqueda en escalera**: empezar en la esquina superior derecha; si $x < A[i][j]$ se descarta la columna $j$, si $x > A[i][j]$ se descarta la fila $i$ | 2 |
| ¿Es correcto? | Invariante: *si $x$ está en la matriz, está en el rectángulo de filas $i..n-1$ y columnas $0..j$*. Terminación por el potencial $\Phi = (n-i)+(j+1)$ | 3 |
| ¿Cuánto cuesta? | **a lo sumo $2n-1$ comparaciones**, memoria $O(1)$, y se alcanzan | 4 |
| ¿Se puede mejor? | **No: todo algoritmo hace al menos $2n-1$ comparaciones en el peor caso.** Esto es más fuerte que el $o(n)$ que pide el enunciado: la cota es *exacta*, no solo asintótica | 5 |

El adversario de la cota usa dos diagonales de la matriz, $i+j = n-2$ y $i+j = n-1$, que juntas tienen $(n-1)+n = 2n-1$ celdas. Una figura lo resume:

![El adversario: la instancia N0, una instancia M_c y las dos diagonales críticas](ej06_fig1_adversario.png)

*Figura 1. (a) La instancia $N_0$ para $n=6$ y $x=5$, que no contiene a $x$; en rojo, el orden en que la escalera consulta las celdas: recorre en zigzag las 11 celdas de las dos diagonales. (b) La instancia $M_c$: igual que $N_0$ salvo que la celda $c$ vale ahora $x$. Un algoritmo que no consulte $c$ no distingue (a) de (b). (c) Por qué sirven exactamente esas celdas.*

Además de la prueba, comprobé la cota **de forma independiente** calculando por fuerza bruta (minimax sobre todas las matrices posibles) el mejor algoritmo que existe para $n = 1, 2, 3, 4, 5$: necesita exactamente $1, 3, 5, 7, 9 = 2n-1$ comparaciones (sección 6).

---

## 0. Cómo leer el enunciado

Tres decisiones, que conviene dejar por escrito porque cambian lo que hay que demostrar.

**"Creciente": ¿estricto o no?** El algoritmo y su prueba valen para matrices **no decrecientes** ($A[i][j] \le A[i][j+1]$ y $A[i][j] \le A[i+1][j]$), que incluye a las estrictamente crecientes. La cota inferior la demuestro con instancias **estrictamente** crecientes. Como las estrictas son un caso particular de las no decrecientes, un algoritmo que sea correcto para las no decrecientes también lo es para las estrictas, y la cota para las estrictas vale para las dos lecturas del enunciado. Así no hay que elegir.

Una consecuencia que sorprende al principio: aun siendo estricta en filas y columnas, la matriz **puede contener a $x$ varias veces** (en celdas que no son comparables entre sí, por ejemplo en una anti-diagonal). La figura 2 muestra un caso con $x=20$ repetido tres veces. El algoritmo solo tiene que decidir *si* está, no dónde.

**¿Qué es una "comparación"?** El modelo de la conferencia 5 (sección 1), el mismo que se usó para la búsqueda binaria: el algoritmo no ve los valores de la matriz; solo puede preguntar *cómo se compara $x$ con $A[i][j]$*, con tres respuestas posibles ($<$, $=$, $>$), y el costo es el número de preguntas. En el código es la clase `Matriz`, un oráculo cuyo único método disponible para el algoritmo es `comparar(i, j)` y que cuenta y registra cada consulta. Esto es parte del enunciado de la cota: una cota mínima viene con su modelo pegado (conferencia 2, sección 10).

**El contrato** (conferencia 3, sección 1):

- *Precondición:* $A$ es $n \times n$ y tiene filas y columnas crecientes.
- *Postcondición:* devuelve `True` si y solo si existe $(i,j)$ con $A[i][j] = x$.

La correctitud total son dos demostraciones separadas: correctitud parcial (invariante) y terminación (potencial). Aquí se hacen las dos.

---

## 1. Cómo se le ocurre

**Fuerza bruta.** Mirar las $n^2$ celdas. Es correcta sin demostración y sirve de oráculo para probar los demás (conferencia 2, sección 4).

**Una búsqueda binaria por fila.** Cada fila está ordenada, así que $n$ búsquedas binarias cuestan $\Theta(n\log n)$. Es correcta y bastante mejor, pero tira a la basura la información de las columnas. Midiendo sobre una instancia concreta (la $N_0$ de la sección 5): $386$ comparaciones para $n=64$, $2050$ para $n=256$, frente a $127$ y $511$ del algoritmo que sigue.

**La idea.** Para bajar de $n\log n$ a $O(n)$ hace falta que *cada comparación descarte mucho*, una fila o una columna entera y no una celda. Mira la esquina superior derecha, $A[0][n-1]$:

- es el **máximo de su fila** (la fila crece hacia la derecha) y el **mínimo de su columna** (la columna crece hacia abajo);
- si $x < A[0][n-1]$, entonces $x$ es menor que *toda la columna* $n-1$, que no puede contenerlo: se descarta la columna;
- si $x > A[0][n-1]$, entonces $x$ es mayor que *toda la fila* $0$: se descarta la fila.

Después de descartar queda una matriz más chica *con la misma forma*: su esquina superior derecha tiene la misma propiedad, y se repite. La esquina inferior izquierda funciona igual por simetría. En cambio las otras dos esquinas no sirven: $A[0][0]$ es el *mínimo* de su fila y de su columna, así que si $x > A[0][0]$ no se puede descartar nada más que esa celda. (La variante que empieza ahí está en el código como error plantado, sección 8.)

---

## 2. El algoritmo

```python
def escalera(M):
    n = M.n
    i, j = 0, n - 1                    # esquina superior derecha
    while i < n and j >= 0:
        r = M.comparar(i, j)           # -1: x < A[i][j]   0: x = A[i][j]   +1: x > A[i][j]
        if r == 0:
            return True
        if r < 0:                      # x < A[i][j]: toda la columna j, de la fila i para abajo, es > x
            j -= 1
        else:                          # x > A[i][j]: toda la fila i, de la columna j a la izquierda, es < x
            i += 1
    return False
```

(Está en `ej06_busqueda.py`, junto con la versión simétrica `escalera_inferior_izquierda`.) El nombre viene de la forma del recorrido: una escalera que baja hacia la izquierda.

Una ejecución, con $x = 20$ en una matriz $7\times 7$. El azul es el rectángulo donde $x$ todavía puede estar:

![La escalera sobre una matriz 7x7: el rectángulo vivo se achica](ej06_fig2_rectangulo.png)

*Figura 2. Cuatro vueltas hasta encontrar $x = 20$. En cada una el rectángulo azul pierde una fila (si $x$ es mayor) o una columna (si $x$ es menor), y el potencial $\Phi$ baja de $14$ a $13$, $12$, $11$. Notar que el $20$ aparece también en las celdas $(3,2)$ y $(4,1)$: la matriz es estricta y aun así hay tres.*

---

## 3. Correctitud

### 3.1 Invariante

Sea $R(i,j) = \{(r,c) : r \ge i,\ c \le j\}$ el **rectángulo vivo**: filas $i..n-1$ y columnas $0..j$.

> **Invariante $I(i,j)$.** Si $x$ está en la matriz, está en alguna celda de $R(i,j)$.

Se demuestra en los tres pasos de la conferencia 3.

**Inicialización.** Antes de la primera vuelta, $i=0$ y $j=n-1$, y $R(0,n-1)$ es toda la matriz. $\checkmark$

**Mantenimiento.** Supongamos $I(i,j)$ y $i<n$, $j\ge 0$ (se entra al ciclo). Sea $a = A[i][j]$. Tres casos, uno por rama:

- *$x = a$.* El algoritmo devuelve `True`, y es correcto porque $x$ está en la matriz. El ciclo no continúa.
- *$x < a$.* Para toda fila $r \ge i$, como la columna $j$ es creciente hacia abajo, $A[r][j] \ge A[i][j] = a > x$. Entonces $x$ no está en ninguna celda $(r,j)$ con $r\ge i$. Por $I(i,j)$, si $x$ está, está en $R(i,j)$ y no en la columna $j$, o sea en $R(i,j-1)$. El algoritmo hace $j \leftarrow j-1$, y vale $I(i,j-1)$.
- *$x > a$.* Para toda columna $c \le j$, como la fila $i$ es creciente hacia la derecha, $A[i][c] \le A[i][j] = a < x$. Entonces $x$ no está en ninguna celda $(i,c)$ con $c \le j$. Por $I(i,j)$, si $x$ está, está en $R(i+1,j)$. El algoritmo hace $i \leftarrow i+1$, y vale $I(i+1,j)$.

**Conclusión.** El ciclo termina de dos maneras. Si devolvió `True`, vio una celda igual a $x$: correcto. Si el ciclo terminó porque $i = n$ o $j<0$, el rectángulo $R(i,j)$ está **vacío**; por el invariante, si $x$ estuviera estaría en una celda de un conjunto vacío, así que no está, y `False` es correcto. $\square$

**Dónde se usa el orden, exactamente.** El caso $x<a$ usa solo "la columna $j$ es creciente hacia abajo" y el caso $x>a$ solo "la fila $i$ es creciente hacia la derecha". No se usa nada sobre cómo se comparan celdas de filas y columnas distintas. Por eso la prueba no distingue entre estricta y no estricta: solo usa $\ge$ y $\le$ junto con la desigualdad *estricta* entre $x$ y $a$, que viene de la comparación.

### 3.2 Terminación

Sea $\Phi(i,j) = (n-i) + (j+1)$, el **semiperímetro del rectángulo vivo**: filas que quedan más columnas que quedan.

- Es entero y, dentro del ciclo, $\Phi \ge 2$ (porque $i\le n-1$ y $j \ge 0$).
- Cada vuelta, o aumenta $i$ en 1 o baja $j$ en 1, y por tanto $\Phi$ **baja exactamente 1**.
- Empieza en $\Phi(0,n-1) = 2n$. Una vuelta solo se ejecuta si $\Phi\ge 2$. Después de $v$ vueltas $\Phi = 2n - v$, así que se pueden hacer a lo sumo $2n-1$ vueltas (con $\Phi = 1$ ya no entra).

Eso da la terminación y, de paso, el costo de la sección 4. Es el mismo tipo de potencial que el de Gale-Shapley en la conferencia 3 (una cantidad entera que solo baja), usado para las dos cosas a la vez.

### 3.3 Correctitud total

Parcial (invariante) más terminación (potencial). Cada vuelta hace exactamente una comparación, así que el número de comparaciones es el número de vueltas.

### 3.4 El invariante, ejecutado

Como en las conferencias anteriores, la demostración también se puede correr. `escalera_vigilada` comprueba **en cada vuelta**, contra la matriz real, tres cosas: que si $x$ está entonces está en el rectángulo vivo (invariante), que $\Phi \ge 2$ y baja exactamente 1 (potencial), y que no se pasa de $2n-1$ vueltas. No se dispara ninguna aserción en ninguna de las 1 440 instancias aleatorias de la prueba (estrictas y no estrictas, $n$ de 1 a 30).

Y la misma vigilancia **detecta el error plantado más burdo**: si se intercambian las ramas (descartar la fila cuando $x<a$ y la columna cuando $x>a$), el invariante se rompe. En la prueba correspondiente se rompe en más de 10 de 200 instancias de $8\times8$.

---

## 4. Costo

- **Tiempo:** a lo sumo $2n-1$ comparaciones, por el potencial. Es $O(n)$, que es lo que pedía el enunciado.
- **Memoria:** $O(1)$: dos índices.
- **Se alcanza.** Sobre la instancia $N_0$ de la sección 5 la escalera hace *exactamente* $2n-1$ comparaciones (un test lo comprueba para $n = 1..60$, y que las celdas que consulta son exactamente las $2n-1$ celdas críticas, sin repetir ninguna).

Medido, comparando con los otros algoritmos sobre esa instancia (`python3 ej06_experimentos.py`):

| $n$ | fuerza bruta | binaria por filas | **escalera** | $2n-1$ |
|---|---|---|---|---|
| 2 | 4 | 4 | **3** | 3 |
| 8 | 64 | 26 | **15** | 15 |
| 32 | 1024 | 162 | **63** | 63 |
| 128 | 16 384 | 898 | **255** | 255 |
| 256 | 65 536 | 2050 | **511** | 511 |

![Costos medidos](ej06_fig3_costos.png)

*Figura 3. Comparaciones contra $n$, en ejes logarítmicos. La escalera (rojo) cae exactamente sobre la cota inferior $2n-1$ (línea punteada); la binaria por filas es $\Theta(n\log n)$ y la fuerza bruta $n^2$. La línea verde es el promedio de la escalera sobre pruebas al azar, que queda por debajo del peor caso.*

**El caso típico no es la garantía** (la lección de las conferencias 2 a 4, otra vez): sobre pruebas al azar la escalera hace en promedio bastante menos que $2n-1$ (por ejemplo $31{,}7$ comparaciones para $n=40$, frente a una cota de $79$), pero el máximo observado sí llega a $2n-1$ (3000 pruebas por tamaño):

| $n$ | promedio | máximo observado | $2n-1$ |
|---|---|---|---|
| 5 | 5,40 | 9 | 9 |
| 10 | 9,96 | 19 | 19 |
| 20 | 17,44 | 39 | 39 |
| 40 | 31,66 | 79 | 79 |

---

## 5. Cota mínima: el adversario

### 5.1 Qué se va a demostrar

> **Teorema.** Todo algoritmo del modelo de comparaciones (la única forma de mirar la matriz es preguntar cómo se compara $x$ con $A[i][j]$) que decide correctamente si $x$ está en toda matriz $n\times n$ con filas y columnas estrictamente crecientes hace al menos $\mathbf{2n-1}$ comparaciones en el peor caso.

**Corolario.** Ningún algoritmo lo hace en $o(n)$, porque $2n-1 = \Theta(n)$. Y la escalera, que hace $2n-1$, es **exactamente óptima**.

### 5.2 Por qué hace falta un adversario

El argumento de información (conferencia 5, sección 3) no alcanza aquí. Si el algoritmo solo tiene que contestar sí o no, hay dos salidas y la cota es trivial. Si además tuviera que decir *dónde* está $x$ habría $n^2+1$ salidas y la cota de información sería $\lceil\log_3(n^2+1)\rceil = \Theta(\log n)$, lejísimos de $n$. Es lo mismo que pasaba con el máximo en la sección 4 de la conferencia 5: la información cuenta salidas, no el *trabajo* de descartar todo lo demás. Hace falta un adversario.

### 5.3 Las dos instancias

Para cada celda $(i,j)$ sea $d = i+j$ su diagonal. Defino, con $x = n-1$:

$$N_0[i][j] = \begin{cases} d & \text{si } d \le n-2 \\ d+1 & \text{si } d \ge n-1 \end{cases}$$

Por ejemplo, para $n=4$ ($x=3$):

```
0 1 2 4          celdas con d <= 2:  valor d      (menores que x = 3)
1 2 4 5          celdas con d >= 3:  valor d + 1  (mayores que x = 3)
2 4 5 6
4 5 6 7
```

**Lema 1.** $N_0$ tiene filas y columnas **estrictamente** crecientes y **no contiene** a $x = n-1$. (La respuesta correcta sobre $N_0$ es "no".)

*Demostración.* El valor de una celda es una función $a(d)$ de su diagonal, con $a(d)=d$ para $d\le n-2$ y $a(d)=d+1$ para $d \ge n-1$. Esa función es estrictamente creciente. Moverse una celda a la derecha o hacia abajo aumenta $d$ en 1, así que el valor aumenta estrictamente. Los valores que toma $a$ son $\{0,\dots,n-2\}\cup\{n, n+1,\dots\}$, que no incluyen a $n-1$. $\square$

Sea $\mathcal{C}$ el conjunto de las **celdas críticas**: las de las diagonales $d=n-2$ (son $n-1$) y $d=n-1$ (son $n$). Hay $|\mathcal{C}| = 2n-1$. Para $c\in\mathcal{C}$, sea $M_c$ la matriz $N_0$ con el valor de la celda $c$ reemplazado por $x = n-1$.

**Lema 2.** Para toda $c \in \mathcal{C}$, $M_c$ tiene filas y columnas estrictamente crecientes y **contiene** a $x$ (en $c$). (La respuesta correcta sobre $M_c$ es "sí".)

*Demostración.* Solo cambió la celda $c$, así que hay que revisar sus cuatro vecinos.

- Si $c$ tiene $d = n-2$: su valor pasa de $n-2$ a $n-1$. Sus vecinos de la izquierda y de arriba tienen $d=n-3$ y valen $n-3 < n-1$. Sus vecinos de la derecha y de abajo tienen $d = n-1$ y valen $n > n-1$. (Existen: como $0\le j\le n-2$ y $0\le i \le n-2$.)
- Si $c$ tiene $d=n-1$: su valor pasa de $n$ a $n-1$. Sus vecinos de la izquierda y de arriba tienen $d = n-2$ y valen $n-2 < n-1$. Los de la derecha y abajo tienen $d=n$ y valen $n+1 > n-1$.

En ambos casos el orden estricto se conserva. $\square$

**Observación (por qué solo estas celdas).** Si se pone $x$ en una celda *fuera* de las dos diagonales, algún vecino queda en el orden equivocado, y la matriz deja de ser válida. Un test lo comprueba para todas las celdas no críticas, con $n$ de 2 a 11. Las dos diagonales son *exactamente* el borde de la zona "menor que $x$" y de la zona "mayor que $x$": las esquinas de cada una.

### 5.4 La demostración

*Demostración del teorema.* Sea $\mathcal{A}$ un algoritmo correcto y determinista. El adversario contesta las comparaciones como las contestaría $N_0$: "$x > A[i][j]$" si $d \le n-2$ y "$x < A[i][j]$" si $d \ge n-1$. Es consistente: hay una matriz válida, $N_0$, que da todas esas respuestas. Sea $Q$ el conjunto de celdas que $\mathcal{A}$ consulta cuando corre contra este adversario (o sea, sobre $N_0$).

Supongamos que alguna celda crítica $c \in \mathcal{C}$ **no** está en $Q$. Corramos $\mathcal{A}$ sobre $M_c$. Las matrices $N_0$ y $M_c$ difieren solo en la celda $c$, y $\mathcal{A}$ solo ve cómo se compara $x$ con las celdas que consulta. Como $\mathcal{A}$ es determinista y ninguna consulta toca a $c$, las respuestas sobre $M_c$ son **idénticas** a las de $N_0$ a lo largo de toda la ejecución. Por tanto $\mathcal{A}$ hace las mismas consultas y da la **misma respuesta** sobre las dos: "no", porque eso respondió sobre $N_0$. Pero sobre $M_c$ la respuesta correcta es "sí" (Lema 2). Contradicción con que $\mathcal{A}$ es correcto.

Por tanto $\mathcal{C}\subseteq Q$ y $\mathcal{A}$ hizo al menos $|\mathcal{C}| = 2n-1$ comparaciones (sobre $N_0$, y por tanto en el peor caso). $\square$

La forma es la de la conferencia 5, sección 5: "si el algoritmo pregunta poco, existe una entrada donde se equivoca, y el adversario es la receta para construirla". Aquí la receta es explícita: es la matriz $M_c$ para la celda $c$ que el algoritmo no miró.

### 5.5 Observaciones

**La versión corta, que ya basta para el enunciado.** Con solo la diagonal $d=n-1$ (las $n$ celdas que son los *mínimos* de la zona "mayor que $x$") el mismo argumento da $\ge n$ comparaciones, o sea $\Omega(n)$, que es lo que pide el ejercicio ("no se puede en $o(n)$"). La diagonal $d = n-1$ es una **anticadena**: sus $n$ celdas no son comparables entre sí, así que cualquiera de ellas puede ser la que vale $x$ sin romper el orden. Agregar la diagonal $d=n-2$ (las $n-1$ celdas que son los *máximos* de la zona "menor que $x$") sube la cota de $n$ a $2n-1$, y ahí coincide con el algoritmo.

**Por qué importa que esté pegada al modelo.** La prueba usa que el algoritmo solo ve comparaciones con $x$ (conferencia 2, sección 10: una cota mínima viene con su modelo). Sobre $N_0$ y $M_c$ las comparaciones con $x$ son idénticas salvo en $c$; si se permitieran también comparaciones entre entradas, $c$ se compararía distinto con sus vecinos de diagonal, y habría que rehacer el argumento. El enunciado habla de buscar un valor $x$, y el modelo es el natural (el mismo de la búsqueda binaria de la conferencia 5), pero conviene saber dónde está la frontera.

**Un solo adversario sirve para todos.** $N_0$ no depende del algoritmo. Lo que depende del algoritmo es qué celda crítica se le escapa, y ahí es donde aparece $M_c$.

---

## 6. Comprobación independiente: el mejor algoritmo posible, calculado

La prueba del teorema es la prueba. Pero hay una comprobación que no depende de ella: calcular el **mínimo exacto** que puede lograr *cualquier* algoritmo para $n$ pequeño, por fuerza bruta.

**Planteamiento.** Una matriz estricta $n\times n$ solo importa, para el algoritmo, por cómo se compara $x$ con cada una de sus celdas: "$<$", "$=$", ">". Esa *forma* (una etiqueta por celda) es realizable por alguna matriz estricta si y solo si las etiquetas son no decrecientes hacia abajo y hacia la derecha, y dos celdas vecinas nunca valen "$=$" a la vez. (Un test comprueba, para $n\le3$, que cada forma enumerada es realizable con una matriz concreta, para no contar matrices que no existen.) El juego es un minimax: el algoritmo elige una celda, el adversario elige la etiqueta, y el juego termina cuando todas las formas que quedan dan la misma respuesta. El resultado es el número de preguntas que el mejor algoritmo necesita en el peor caso (`valor_del_juego` en `ej06_busqueda.py`).

| $n$ | formas consistentes | mejor algoritmo posible (peor caso) | $2n-1$ |
|---|---|---|---|
| 1 | 3 | **1** | 1 |
| 2 | 13 | **3** | 3 |
| 3 | 63 | **5** | 5 |
| 4 | 321 | **7** | 7 |
| 5 | 1683 | **9** | 9 |

($n\le4$ está en los tests, menos de un segundo; $n=5$ lo corrí aparte y tarda unos 50 s.)

Es una confirmación fuerte: el óptimo exacto coincide con $2n-1$ en los cinco casos. No es una demostración para todo $n$ (eso es el teorema), pero un error en la prueba o en el algoritmo difícilmente daría cinco coincidencias.

**Curiosidad que salió de la enumeración.** Los números de formas, $3, 13, 63, 321, 1683$, son los **números de Delannoy centrales**. Lo observé para $n\le5$ y no lo demuestro: no hace falta para el ejercicio.

---

## 7. La prueba como programa

El adversario se puede escribir como una función que recibe *cualquier* algoritmo (`adversario(algoritmo, n)`): lo corre contra $N_0$, mira qué celdas consultó y devuelve o bien `"ok"` (consultó las $2n-1$ celdas críticas) o bien un **contraejemplo** explícito: la matriz $M_c$, donde se verifica que el algoritmo ve exactamente lo mismo y responde mal.

Resultados (`ej06_test.py`, clase `TestAdversario`):

| algoritmo | resultado del adversario |
|---|---|
| escalera (esquina sup. derecha), escalera (esquina inf. izquierda), binaria por filas, fuerza bruta | `ok` para $n=1..16$: **los cuatro, siendo correctos, consultan las $2n-1$ celdas críticas**, como dice el teorema (incluso la binaria por filas, que hace más trabajo) |
| escalera con presupuesto $k<2n-1$ | contraejemplo para *todo* $n\le15$ y *todo* $k$ de $0$ a $2n-2$ |
| escalera con presupuesto $2n-1$ | `ok` |
| escalera con presupuesto $2n-2$ | el contraejemplo es siempre la celda $(n-1,0)$: la última que la escalera iba a mirar |
| descartar mal (intercambiar las ramas) y empezar en la esquina superior izquierda | contraejemplo |

Es la cota inferior como detector de errores, la idea de la sección 8 de la conferencia 5.

---

## 8. Errores plantados: lo que ven las pruebas y lo que ve la cota

Como en las conferencias 2 a 5, planté variantes con errores y medí cuántas pruebas al azar los atrapan. El generador es el que casi todo el mundo escribe: matriz aleatoria y un $x$ que con probabilidad $1/2$ es una entrada elegida al azar y con probabilidad $1/2$ no está (`caso_aleatorio`). Porcentaje de 3000 pruebas en que cada variante se equivoca, y si el adversario la atrapa (`python3 ej06_experimentos.py`):

| $n$ | presupuesto $2n-2$ | presupuesto $n$ | descarta mal | esquina sup. izq. | ¿lo atrapa el adversario? |
|---|---|---|---|---|---|
| 5 | 0,63 % | 11,40 % | 46,07 % | 36,70 % | sí, las cuatro |
| 10 | **0,03 %** | 8,50 % | 47,97 % | 40,00 % | sí, las cuatro |
| 20 | **0,00 %** | 3,93 % | 49,90 % | 43,63 % | sí, las cuatro |
| 40 | **0,00 %** | 1,10 % | 48,30 % | 41,77 % | sí, las cuatro |

- **"Descarta mal"** (error de intercambio) y **esquina superior izquierda** fallan en casi la mitad de las pruebas: cualquier batería los ve enseguida. Son errores *gruesos*.
- **Presupuesto $2n-2$** es la "optimización" inocente de ahorrarse la última comparación: parece que da lo mismo. Falla solo cuando $x$ está justo en la última celda que la escalera iba a mirar. Con pruebas al azar: **0 fallos en 3000 pruebas para $n\ge20$**. Una batería típica *aprueba un algoritmo incorrecto*. La cota lo ve sin correr nada: hace $2n-2 < 2n-1$ comparaciones, y el adversario devuelve la matriz exacta que lo rompe, siempre con $x$ en $(n-1,0)$.
- **Presupuesto $n$** se nota más a $n$ chico y menos a $n$ grande: sobre matrices aleatorias la escalera suele terminar mucho antes de $2n-1$ (promedio entre $\approx 0{,}8n$ y $n$ según el tamaño), así que una escalera que se rinde a las $n$ comparaciones parece funcionar. Otra vez: el caso típico no es la garantía.

![Lo que ven las pruebas al azar y lo que ve el adversario](ej06_fig4_deteccion.png)

*Figura 4. Para $n=30$, escalera que se rinde tras $k$ comparaciones. Rojo: el adversario encuentra un contraejemplo para todo $k<59$. Azul: el porcentaje de 3000 pruebas al azar que se equivocan; cae a casi cero mucho antes de $k=2n-1$, y a $k=2n-2$ es $0{,}00\,\%$.*

La moraleja es la de la conferencia 5: **una cota mínima también es una especificación**. Un algoritmo que dice hacer menos trabajo que una cota demostrada está mal, aunque pase todas las pruebas. Y la demostración dice *dónde* mirar: aquí, las dos diagonales.

---

## 9. Casos de prueba

`ej06_test.py` tiene **33 pruebas** (`python3 -m unittest ej06_test -v`, unos 6 segundos, sin dependencias). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestGeneradoresYPrecondicion` | 6 | las matrices generadas cumplen la precondición (estricta y no estricta); el verificador `esta_ordenada` rechaza lo desordenado; $N_0$ es estricta y no contiene a $x$ (Lema 1, $n<40$); cada $M_c$ es estricta con exactamente un $x$ (Lema 2, $n<25$ y todas las celdas críticas); hay exactamente $2n-1$ celdas críticas; **poner $x$ en una celda no crítica rompe el orden** |
| `TestCorrectitud` | 6 | **exhaustivo**: las 5350 matrices de tamaños 1, 2 y 3 (estrictas y no estrictas) con todos los $x$ posibles, incluidos los que quedan fuera del rango (40 628 pares matriz–$x$), con las dos escaleras; 150 pruebas al azar por tamaño $\in\{1,2,3,7,16,40\}$ y por tipo (estricta o no) contra la fuerza bruta con los cuatro algoritmos correctos; casos borde ($n=1$, $x$ menor que todo y mayor que todo, esquinas, centro); matriz con todos los valores iguales (1 comparación); $x$ en las cuatro esquinas de una $50\times50$; todos los $x$ posibles de una matriz $8\times 8$ |
| `TestInvarianteYPotencial` | 2 | la versión vigilada no dispara ninguna aserción (invariante, potencial que baja exactamente 1, $\le 2n-1$ vueltas); la vigilancia **sí** detecta el error de intercambio |
| `TestCosto` | 5 | nunca más de $2n-1$ comparaciones (ambas escaleras, estricta y no estricta); **exactamente** $2n-1$ sobre $N_0$ para $n=1..60$; sobre $N_0$ consulta *exactamente* las celdas críticas y sin repetir; el recorrido es el zigzag $(0,n-1),(0,n-2),(1,n-2),(1,n-3),\dots,(n-1,0)$; la binaria por filas cuesta más que $2n-1$ y la fuerza bruta cuesta $n^2$ |
| `TestAdversario` | 6 | los cuatro algoritmos correctos consultan las $2n-1$ celdas críticas; todo presupuesto $k<2n-1$ tiene contraejemplo (con la matriz verificada como estricta, con $x$ y mal respondida); $k=2n-1$ ya no; el de $2n-2$ falla justo en $(n-1,0)$; los algoritmos incorrectos son atrapados; $N_0$ y $M_c$ dan las mismas respuestas en todas las celdas salvo $c$ |
| `TestMinimaxExacto` | 4 | el valor del juego es $2n-1$ para $n=1..4$; la cantidad de formas es $3,13,63,321$; cada forma es realizable por una matriz estricta; la escalera alcanza el valor del juego |
| `TestErroresPlantados` | 4 | la escalera correcta no falla nunca (2000 pruebas); el error de intercambio lo ven $>30\,\%$ de las pruebas; la optimización $2n-2$ falla en $<1\,\%$ de las pruebas para $n=10,20,40$; el presupuesto $n$ falla entre $0{,}5\,\%$ y $25\,\%$ |

---

## 10. Lo que se lleva de este ejercicio

1. **Una comparación puede descartar una fila o una columna entera** si se empieza en la esquina correcta. Eso baja de $n\log n$ a $2n-1$, y de $n^2$ de la fuerza bruta.
2. **El invariante es "el rectángulo vivo"; el potencial es su semiperímetro.** Los dos salen de una sola figura, y los dos pasos de la prueba (mantenimiento y terminación) son una frase cada uno.
3. **La cota inferior es exacta: $2n-1$.** Dos diagonales de la matriz, las esquinas de la zona "menor que $x$" y de la zona "mayor que $x$", y un adversario que no pone $x$ en ninguna: el algoritmo que se salte una de esas $2n-1$ celdas no distingue $N_0$ de $M_c$. El enunciado pedía solo $o(n)$, que sale como corolario.
4. **Dos pruebas independientes de la misma cota**: la demostración, y el cálculo exacto del mejor algoritmo posible para $n\le5$.
5. **La cota detecta lo que las pruebas no ven**: la optimización de ahorrarse la última comparación pasa 3000 pruebas al azar sin un solo fallo, y la cota lo descarta sin correr nada.
6. **Una extensión inmediata** (la prueba de correctitud y el potencial no cambian): en una matriz de $m$ filas y $n$ columnas la misma escalera hace a lo sumo $m+n-1$ comparaciones, porque el potencial arranca en $m+n$. La cota inferior para matrices no cuadradas es otra historia y no la trato aquí.

---

## Archivos de esta carpeta (ejercicio 6)

| archivo | contenido |
|---|---|
| `ejercicio-06.md` | este documento |
| `ej06_busqueda.py` | el oráculo `Matriz`; la escalera, su versión vigilada y la simétrica; fuerza bruta y binaria por filas; los errores plantados; los generadores; el adversario (`matriz_adversaria`, `con_x_en`, `celdas_criticas`, `adversario`); y el minimax exacto (`valor_del_juego`). `python3 ej06_busqueda.py` corre un ejemplo y el minimax hasta $n=4$ |
| `ej06_test.py` | las 33 pruebas. `python3 -m unittest ej06_test -v` |
| `ej06_experimentos.py` | imprime las tablas de las secciones 4 y 8 |
| `ej06_figuras.py` | genera las cuatro figuras (necesita `matplotlib`) |
| `ej06_fig1_adversario.png` | figura 1 |
| `ej06_fig2_rectangulo.png` | figura 2 |
| `ej06_fig3_costos.png` | figura 3 |
| `ej06_fig4_deteccion.png` | figura 4 |
