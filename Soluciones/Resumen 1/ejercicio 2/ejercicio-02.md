# Ejercicio 2 — Invariante, potencial y cota de información de la búsqueda binaria

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★ · usa las conferencias 3 y 5*

## Enunciado

> Da el invariante y el potencial de la búsqueda binaria, y la cota de información que la hace óptima. (C3, C5)

(Transcrito de la página 4 de `resumen.pdf`, leída como imagen.)

## Respuesta

| Qué se pide | Respuesta |
|---|---|
| **Invariante** | $I$: $\;0 \le lo \le hi \le n \;\wedge\; A[i] < x\ \ \forall\, i < lo \;\wedge\; A[i] > x\ \ \forall\, i \ge hi$ |
| **Potencial** | $\Phi = hi - lo$, entero $\ge 0$, con $\Phi' \le \lfloor \Phi/2 \rfloor$ en cada vuelta |
| **Cota de información** | todo algoritmo correcto hace al menos $\lceil \log_2 (n+1) \rceil$ comparaciones en el peor caso |
| **Por qué es óptima** | el potencial acota las vueltas por $\lfloor \log_2 n \rfloor + 1$, y $\;\lfloor \log_2 n \rfloor + 1 = \lceil \log_2 (n+1) \rceil\;$ para todo $n \ge 1$: las dos cotas son **la misma función**, no solo del mismo orden |

Tres cosas que este documento añade a la respuesta mínima:

1. El invariante que doy es **más fuerte** que el que aparece en la conferencia 3 ("si $x$ está en el arreglo, está entre $lo$ y $hi$"). Lo implica, y además entrega la posición del hueco, que es lo que luego usa la cota.
2. La cota no es solo "$\Theta(\log n)$": es **exacta para todo $n$**, y el peor caso lo alcanza cualquier $x$ menor que todos los elementos (sección 2.4).
3. Cada pieza tiene su **error asociado** que se ejecuta: sin el potencial, `lo = m` no termina; sin la cota, "una vuelta menos" parece correcto. Y los dos errores son espejos uno del otro: uno solo falla con $x$ **ausente** y el otro solo con $x$ **presente** (sección 5).

Todo el código, las figuras y las pruebas están en esta carpeta.

---

## 0. El algoritmo, su contrato y el modelo

El algoritmo es el de la sección 3 de la conferencia 5, que devuelve la posición o el hueco:

```python
def buscar(A, x):
    lo, hi = 0, len(A)               # invariante: ver sección 1
    while lo < hi:
        m = (lo + hi) // 2
        if x == A[m]:
            return ("está", m)
        if x < A[m]:
            hi = m
        else:
            lo = m + 1
    return ("hueco", lo)
```

**Contrato** (conferencia 3, sección 1):

- *Precondición:* $A[0..n)$ está ordenado de forma no decreciente.
- *Postcondición:* devuelve `("está", m)` con $A[m] = x$, o `("hueco", j)` con $x \notin A$ y $j = \#\{i : A[i] < x\}$ (el lugar donde $x$ se insertaría).

**Correctitud total = correctitud parcial + terminación**, y se demuestran por separado. Las herramientas del curso son: *invariante* para la parcial (sección 1), *potencial* para la terminación (sección 2). La cota de información (sección 3) responde a la pregunta del ciclo de la conferencia 2: "¿se puede hacer mejor?".

**Modelo de la cota** (conferencia 5, sección 1): el arreglo $A$ es fijo y *conocido*, con elementos distintos $a_1 < a_2 < \dots < a_n$; la entrada es $x$; un algoritmo solo puede obtener información sobre $x$ comparándolo con elementos de $A$ (cada comparación responde $<$, $=$ o $>$), y su costo es el número de comparaciones. Todo el cómputo restante es gratis. (Un algoritmo que es correcto para todos los arreglos ordenados también lo es para los de elementos distintos, así que la cota que se demuestra para estos últimos le aplica igual.)

---

## 1. El invariante

### 1.1 Enunciado

$$I(lo, hi):\quad 0 \le lo \le hi \le n \;\;\wedge\;\; \forall i < lo:\ A[i] < x \;\;\wedge\;\; \forall i \ge hi:\ A[i] > x .$$

En palabras: lo que está a la izquierda de $lo$ ya es menor que $x$, lo que está desde $hi$ ya es mayor, y lo único que queda por decidir es el intervalo $[lo, hi)$.

**Relación con el de la conferencia.** $I$ implica "si $x$ está en $A$, está en $A[lo..hi)$": si $A[i] = x$, entonces $i \not< lo$ (porque ahí $A[i] < x$) e $i \not\ge hi$ (porque ahí $A[i] > x$), o sea $lo \le i < hi$. Pero $I$ dice más, y por eso lo elijo: al salir, el valor de $lo$ *es* el hueco.

### 1.2 Demostración (los tres pasos de la conferencia 3)

**Inicialización.** Antes de la primera vuelta, $lo = 0$ y $hi = n$. Los conjuntos $\{i < 0\}$ e $\{i \ge n\}$ son vacíos, así que las dos condiciones sobre los elementos valen por vacuidad, y $0 \le 0 \le n \le n$.

**Mantenimiento.** Supongamos $I(lo, hi)$ y $lo < hi$ (el ciclo entra). Sea $m = \lfloor (lo + hi)/2 \rfloor$.

*(a) $m$ es un índice válido, $lo \le m < hi$.* Como $lo \le hi$ y $lo + hi \ge 2\,lo$, resulta $m \ge lo$. Como $lo \le hi - 1$, $lo + hi \le 2\,hi - 1$, y entonces $m \le (2hi - 1)/2 < hi$. Esto garantiza que `A[m]` no se sale del arreglo (es parte de la demostración, no un detalle).

Hay tres casos, uno por rama del `if`:

- **$x = A[m]$.** Devuelve `("está", m)`, y la postcondición vale trivialmente.
- **$x < A[m]$,** se hace $hi' = m$. El rango $0 \le lo \le m = hi' \le n$ se cumple por (a). Falta $A[i] > x$ para todo $i \ge m$: para $i = m$ es el caso; para $i > m$, por la **precondición** (orden), $A[i] \ge A[m] > x$.
- **$x > A[m]$,** se hace $lo' = m + 1$. El rango $0 \le m+1 = lo' \le hi \le n$ se cumple por (a). Falta $A[i] < x$ para todo $i \le m$: para $i = m$ es el caso; para $i < m$, por la **precondición**, $A[i] \le A[m] < x$.

**Conclusión.** El ciclo sale con $lo \ge hi$; junto con $lo \le hi$ del invariante, $lo = hi$. Entonces $I$ dice: todo $A[i]$ con $i < lo$ es menor que $x$, y todo $A[i]$ con $i \ge lo$ es mayor que $x$. Ningún elemento vale $x$ (luego $x \notin A$), y $lo = \#\{i : A[i] < x\}$. Es exactamente la postcondición de `("hueco", lo)`. $\blacksquare$

**Dónde se usa la precondición.** En los dos únicos puntos donde se pasa de "$A[m]$ es mayor/menor que $x$" a "todo lo de un lado también": los dos subcasos marcados con **precondición** en el mantenimiento. Sobre un arreglo desordenado el invariante se rompe: con $A = [3, 1, 2]$ y $x = 2$, la primera vuelta hace $lo = 2$ y entonces $A[0] = 3 < x$ es falso. Eso es lo que quiere decir que el contrato "no dice nada" sobre arreglos desordenados (hay una prueba para esto).

### 1.3 Una traza a mano

Con $A = [2, 4, 6, 8, 10, 12, 14]$ y $x = 9$ (salida de `python3 ej02_busqueda.py`, intervalos $[lo, hi)$):

| vuelta | $lo$ | $hi$ | $m$ | $A[m]$ | respuesta | $I$ después de la vuelta |
|---|---|---|---|---|---|---|
| 1 | 0 | 7 | 3 | 8 | $9 > 8$ | $A[0..3] = \{2,4,6,8\} < 9$ ✓, $lo' = 4$ |
| 2 | 4 | 7 | 5 | 12 | $9 < 12$ | $A[5..6] = \{12, 14\} > 9$ ✓, $hi' = 5$ |
| 3 | 4 | 5 | 4 | 10 | $9 < 10$ | $A[4..6] = \{10,12,14\} > 9$ ✓, $hi' = 4$ |
| salida | 4 | 4 | | | $lo = hi$ | `("hueco", 4)`: hay 4 elementos menores que 9 ✓ |

### 1.4 El invariante, ejecutado

Como en la sección 4 de la conferencia 3, el invariante se puede *ejecutar* antes de confiar en la demostración. `buscar(A, x, vigilar=True)` comprueba $I$ al empezar y después de cada vuelta (con `assert` sobre los tres componentes), y que $hi - lo$ baje. Las pruebas lo corren en:

- **Todos los arreglos canónicos $[2, 4, \dots, 2n]$ con $n \le 40$ y todos sus $2n+1$ valores de $x$** (1681 consultas). Para elementos distintos, un algoritmo que solo compara ve únicamente el orden relativo, así que este arreglo agota los comportamientos posibles.
- **Todos los arreglos no decrecientes de largo $\le 6$ con valores $0..3$, con $x \in \{-1, \dots, 4\}$** (1260 casos): los repetidos también cumplen el invariante, como predice la demostración (no usa que los elementos sean distintos).
- 2000 arreglos aleatorios contra `bisect`.
- La conclusión de 1.2 sobre cada salida: el último paso deja el intervalo vacío y el invariante da el hueco.

---

## 2. El potencial

### 2.1 Definición y por qué sirve

$$\Phi = hi - lo .$$

Por el invariante, $lo \le hi$, así que $\Phi$ es un **entero $\ge 0$**. Mientras el ciclo corre, $\Phi \ge 1$. Si en cada vuelta baja, no puede hacerlo para siempre, y el ciclo termina. Falta ver *cuánto* baja.

### 2.2 Baja a la mitad

**Lema 2.** En cada vuelta, $\Phi' \le \lfloor \Phi / 2 \rfloor$. En particular $\Phi' < \Phi$.

*Demostración.* Sea $\Phi = hi - lo \ge 1$ y $m = \lfloor (lo+hi)/2 \rfloor$, o sea $m - lo = \lfloor \Phi/2 \rfloor$.

- Si $x < A[m]$: $\Phi' = m - lo = \lfloor \Phi/2 \rfloor$.
- Si $x > A[m]$: $\Phi' = hi - (m+1) = \Phi - 1 - \lfloor \Phi/2 \rfloor = \lceil \Phi/2 \rceil - 1 \le \lfloor \Phi/2 \rfloor$.
- Si $x = A[m]$ el ciclo termina.

Como $\Phi \ge 1$, $\lfloor \Phi/2 \rfloor < \Phi$. $\blacksquare$

**Terminación.** $\Phi$ es una secuencia de enteros no negativos estrictamente decreciente, y esas secuencias son finitas. El ciclo termina para toda entrada que cumpla la precondición. Junto con la sección 1, esto da la correctitud total.

### 2.3 Cuántas vueltas

Lo bueno de este potencial es que además de la terminación da el costo. Sea $\Phi_k$ el valor al empezar la vuelta número $k$ (contando desde $k = 0$).

**Lema 3.** $\Phi_k \le \lfloor n / 2^k \rfloor$.

*Demostración.* Por inducción sobre $k$. Para $k = 0$, $\Phi_0 = n$. Si $\Phi_k \le \lfloor n/2^k \rfloor$, por el lema 2 y la monotonía de $\lfloor \cdot / 2 \rfloor$, $\Phi_{k+1} \le \lfloor \Phi_k/2 \rfloor \le \lfloor \lfloor n/2^k \rfloor / 2 \rfloor = \lfloor n / 2^{k+1} \rfloor$. $\blacksquare$

La vuelta $k$ solo se ejecuta si $\Phi_k \ge 1$, o sea $\lfloor n/2^k \rfloor \ge 1$, o sea $2^k \le n$, o sea $k \le \lfloor \log_2 n \rfloor$. Las vueltas son $k = 0, 1, \dots$, así que hay **a lo sumo $\lfloor \log_2 n \rfloor + 1$ vueltas**, cada una con una comparación.

La figura 2 (panel izquierdo) dibuja $\Phi_k$ para las $2001$ consultas posibles con $n = 1000$: todas quedan por debajo de $n/2^k$.

![Potencial](ej02_fig2_potencial.png)

*Figura 2. Izquierda: el potencial de la búsqueda correcta, en las 2001 consultas posibles con $n=1000$. Derecha: el error de cambiar `lo = m + 1` por `lo = m`.*

### 2.4 La cota es exacta: el peor caso lo alcanza cualquier $x$ menor que todos

No hace falta buscar un $x$ patológico. Si $x < a_1$, toda comparación responde $<$ y se hace siempre $hi \leftarrow m$. Entonces el lema 2 vale con igualdad en la rama $<$: $\Phi_k = \lfloor n/2^k \rfloor$ **exactamente**, y el ciclo corre mientras eso sea $\ge 1$, es decir, exactamente $\lfloor \log_2 n \rfloor + 1$ vueltas.

Comprobación midiendo el peor caso sobre todas las consultas (`maximo_de_comparaciones`):

| $n$ | 1 | 2 | 3 | 7 | 8 | 100 | 255 | 256 |
|---|---|---|---|---|---|---|---|---|
| peor caso medido | 1 | 2 | 2 | 3 | 4 | 7 | 8 | 9 |
| $\lfloor \log_2 n \rfloor + 1$ | 1 | 2 | 2 | 3 | 4 | 7 | 8 | 9 |

Las pruebas lo verifican para todo $1 \le n \le 300$, y que con $x = 1$ la secuencia de potenciales sea exactamente $n, \lfloor n/2 \rfloor, \lfloor n/4 \rfloor, \dots, 1$.

### 2.5 Qué pasa sin el potencial: `lo = m`

El ejercicio 7 de la conferencia 3 propone cambiar `lo = m + 1` por `lo = m`. El lema 2 deja de valer exactamente en el caso $\Phi = 1$: entonces $m = lo$ y $lo \leftarrow m$ no cambia nada, así que $\Phi' = \Phi = 1$ para siempre.

Con $n = 7$, ese programa se cuelga para $x \in \{3, 5, 7, 9, 11, 13, 15\}$ (los siete huecos que no son el primero) y **termina bien para todos los $x$ presentes y para el hueco $h_0$** (corrida de `buscar_lo_igual_m`). La figura 2, panel derecho, muestra el potencial clavado en 1 con $n = 1000$, $x = 2001$. Una batería de pruebas que solo busque elementos presentes pasa en verde sobre un programa que no termina.

*Nota sobre $lo + hi$.* En un entero de ancho fijo (el word RAM de la conferencia 1), $lo + hi$ puede desbordar, y se escribe `lo + (hi - lo) // 2`, que da el mismo $m$. En Python los enteros no tienen límite, así que no es un problema aquí; pero la demostración del mantenimiento supone que $m$ se calcula bien.

---

## 3. La cota de información

Pregunta (conferencia 2): ¿se puede hacer mejor que $\lfloor \log_2 n \rfloor + 1$ comparaciones? La respuesta es que no, para ningún algoritmo del modelo.

### 3.1 El árbol de decisión

Fijado $n$ y el algoritmo, todas sus ejecuciones forman un **árbol de decisión** (conferencia 5, sección 2): cada nodo interno es una comparación de $x$ con algún $A[i]$, con una rama por respuesta ($<$, $=$, $>$); cada hoja es una salida. El costo en el peor caso es la altura. La figura 1 es el árbol de la búsqueda binaria con $n = 7$ (se dibuja con la misma recurrencia de intervalos que usa el algoritmo; las secuencias de respuestas de la sección 3.6 salen de *correrlo*). Cada nodo es un intervalo $[lo, hi)$ del invariante, con su $\Phi$:

![Árbol de decisión n = 7](ej02_fig1_arbol.png)

*Figura 1. El árbol de decisión para $n=7$. Las ocho hojas verdes son los huecos $h_0, \dots, h_7$. Altura 3.*

### 3.2 El conteo ingenuo se queda corto

Hay $2n + 1$ salidas posibles ($n$ posiciones más $n+1$ huecos). Como cada nodo tiene tres ramas, el lema 1 adaptado daría solo $3^h \ge 2n+1$, es decir $h \ge \lceil \log_3 (2n+1) \rceil$: para $n = 1000$, $7$ en vez de los $10$ que hacen falta (figura 3, línea roja). La observación que arregla esto es mirar **solo los huecos**.

### 3.3 Lema 1: un árbol binario bajo tiene pocas hojas

**Lema 1.** Un árbol binario de altura $h$ tiene a lo sumo $2^h$ hojas.

*Demostración.* Por inducción sobre $h$. Si $h = 0$ es una sola hoja, $1 = 2^0$. Si $h > 0$, la raíz tiene a lo sumo dos subárboles, cada uno de altura $\le h - 1$ y con a lo sumo $2^{h-1}$ hojas por hipótesis: en total, a lo sumo $2^h$. $\blacksquare$

Usado al revés: si hay $L$ hojas, la altura es al menos $\lceil \log_2 L \rceil$.

### 3.4 Lema 4: huecos distintos llegan a hojas distintas

Los $n + 1$ **huecos** son los intervalos entre elementos: $h_0 = (-\infty, a_1)$, $h_j = (a_j, a_{j+1})$, $h_n = (a_n, \infty)$. Un $x$ que cae en un hueco no es igual a ningún $a_i$: **ninguna comparación puede responder $=$**, y el camino que sigue en el árbol usa solo las ramas $<$ y $>$.

**Lema 4.** Si $x_1$ y $x_2$ caen en huecos distintos, un algoritmo correcto los lleva a hojas distintas.

*Demostración.* Supongamos $x_1 < x_2$ y que llegan a la misma hoja $\lambda$. Como están en huecos distintos, existe un elemento $a_i$ con $x_1 < a_i < x_2$. Tomemos cualquier comparación del camino hacia $\lambda$, con algún $a_j$:

- $a_j \ne a_i$. Si no, $x_1$ recibiría $<$ y $x_2$ recibiría $>$, y se separarían antes de $\lambda$.
- $a_j$ **no está entre $x_1$ y $x_2$**, por la misma razón. Entonces o $a_j < x_1$ (ambos reciben $>$), o $a_j > x_2$ (ambos reciben $<$).

En el primer caso, $a_j < x_1 < a_i$: el valor $a_i$ también recibiría $>$. En el segundo, $a_i < x_2 < a_j$: también recibiría $<$. **El elemento $a_i$ recibe las mismas respuestas que $x_1$ y $x_2$ en todo el camino**, así que llega a $\lambda$ y el algoritmo da la misma salida que da para $x_1$: "no está". Pero $a_i$ sí está. El algoritmo se equivoca. $\blacksquare$

(La figura 6 de la conferencia 5 dibuja esta demostración. Aquí la *ejecuto*: en la sección 5 se construye el $a_i$ que hace fallar a un algoritmo concreto.)

### 3.5 El teorema

**Teorema.** Todo algoritmo de comparaciones que busca $x$ en un arreglo ordenado de $n$ elementos distintos hace, en el peor caso, al menos $\lceil \log_2 (n+1) \rceil$ comparaciones.

*Demostración.* Sea $T$ el árbol de decisión y $T'$ el subárbol formado por los nodos alcanzables desde la raíz usando solo ramas $<$ y $>$. Es un árbol **binario** y su altura es a lo sumo la de $T$. Los $n + 1$ huecos terminan en hojas de $T$ por caminos de $T'$, así que son hojas de $T'$ y, por el lema 4, **son $n+1$ hojas distintas**. Por el lema 1, $n + 1 \le 2^{\text{altura}(T')}$, es decir, $\text{altura}(T) \ge \text{altura}(T') \ge \lceil \log_2 (n+1) \rceil$. $\blacksquare$

### 3.6 La búsqueda binaria es óptima

**Lema 5.** Para todo $n \ge 1$, $\lceil \log_2 (n+1) \rceil = \lfloor \log_2 n \rfloor + 1$.

*Demostración.* Sea $k$ tal que $2^{k-1} \le n \le 2^k - 1$. Entonces $\lfloor \log_2 n \rfloor = k - 1$, y $n + 1 \in [2^{k-1} + 1,\ 2^k]$ da $\lceil \log_2(n+1) \rceil = k$. $\blacksquare$

La sección 2.3 acota las vueltas por $\lfloor \log_2 n \rfloor + 1$ y el teorema exige al menos $\lceil \log_2(n+1) \rceil$. Por el lema 5 **son iguales**: la búsqueda binaria hace exactamente el mínimo posible en el peor caso, para todo $n$ (no solo asintóticamente, no solo salvo constantes).

Con $n = 7 = 2^3 - 1$ la cota se ve sin desperdicio. Las ocho secuencias de respuestas de los ocho huecos son las ocho cadenas binarias de largo 3, todas distintas:

| hueco | $h_0$ | $h_1$ | $h_2$ | $h_3$ | $h_4$ | $h_5$ | $h_6$ | $h_7$ |
|---|---|---|---|---|---|---|---|---|
| respuestas | $<<<$ | $<<>$ | $<><$ | $<>>$ | $><<$ | $><>$ | $>><$ | $>>>$ |

Es un árbol binario completo de altura 3 con $2^3 = 8$ hojas: justo el caso de igualdad del lema 1.

![Cota contra medición](ej02_fig3_cota.png)

*Figura 3. El peor caso medido (puntos azules) cae sobre la cota de información (verde) para todo $n \le 256$. La cota ingenua con tres ramas (roja) queda por debajo.*

---

## 4. Verificación de la cota

Las pruebas no demuestran el teorema (lo hace la sección 3), pero ejecutan cada ingrediente:

- **Lema 4 sobre el árbol real:** para $0 \le n \le 100$ los $n+1$ huecos producen $n+1$ secuencias de respuestas distintas, y ninguna contiene $=$.
- **Lema 1 sobre el árbol real:** $n + 1 \le 2^{h}$, con $h$ la mayor longitud de esas secuencias; y $h = \lceil \log_2 (n+1) \rceil$ exactamente.
- **Lema 5:** la igualdad $\lceil \log_2 (n+1) \rceil = \lfloor \log_2 n \rfloor + 1$ para $1 \le n \le 20000$, calculando cada lado por divisiones sucesivas (sin usar `bit_length`, que es lo que da la misma cuenta de golpe).
- **El conteo ingenuo es más débil:** $\lceil \log_3 (2n+1) \rceil \le \lceil \log_2 (n+1) \rceil$ para todo $n < 2000$, con $7$ contra $10$ en $n = 1000$.

---

## 5. La cota como detector de errores (y qué ven las pruebas)

La conferencia 5, sección 8, lo dice: *una cota mínima es también una especificación*, y un algoritmo que hace menos trabajo que una cota demostrada está mal aunque pase todas las pruebas. Aquí tengo un ejemplo clásico.

**La variante.** Alguien implementa la búsqueda binaria con un `for` en vez de un `while`, y lo acota con $\lfloor \log_2 n \rfloor$ iteraciones (se olvidó el "$+1$"). Si se agota con el intervalo no vacío, afirma "no está". (`buscar_con_limite`.)

**La cota la rechaza sin correr nada.** Hace menos de $\lceil \log_2 (n+1) \rceil$ comparaciones, así que por el teorema es incorrecta. Y la demostración del lema 4 dice *dónde* falla:

> **Ejemplo ($n = 7$, límite $= 2$).** Hay $8$ huecos y solo $2^2 = 4$ hojas posibles. Los huecos $h_0$ y $h_1$ siguen el mismo camino ($<<$). El elemento entre ellos es $a_1 = 2$. Ejecutado: `buscar_con_limite([2,4,...,14], 2)` devuelve `("hueco", 0)`: **dice que 2 no está, y está**.

Una prueba (`test_lema_4_constructivo`) hace exactamente esto para todo $1 \le n \le 64$: usa el palomar para encontrar dos huecos con la misma secuencia, construye el $a_i$ intermedio, comprueba que recorre el mismo camino y que el algoritmo se equivoca. Otra comprueba que, para $n \le 100$, *todo* límite menor que la cota falla en alguna entrada, y que el límite exacto $\lceil \log_2(n+1) \rceil$ nunca falla.

**¿Y las pruebas?** El error solo se manifiesta con $x$ **presente**; con $x$ ausente la variante nunca se equivoca (afirma "no está" y tiene razón). Con $x$ presente, el porcentaje de elementos mal clasificados depende mucho de $n$:

| $n$ | elementos que fallan | fracción |
|---|---|---|
| 7 | 4 de 7 | 57,1 % |
| 15 | 8 de 15 | 53,3 % |
| 63 | 32 de 63 | 50,8 % |
| 100 | 37 de 100 | 37,0 % |
| 1000 | 489 de 1000 | 48,9 % |
| 1023 ($2^{10}-1$) | 512 de 1023 | 50,0 % |
| **1024** ($2^{10}$) | **1 de 1024** | **0,1 %** |

![Detector](ej02_fig4_detector.png)

*Figura 4. Porcentaje de entradas en que la variante se equivoca, para cada $n \le 300$. La batería con $x$ ausente (azul) no ve nunca nada. La batería con $x$ presente ve del orden de la mitad si $n = 2^k - 1$ (puntos rojos), pero con $n = 2^k$ solo falla **un** elemento (cuadrados naranjas).*

Es el mismo patrón que en las conferencias 2 a 5 (el atajo del contador de Boyer-Moore pasaba con mayoría plantada o con alfabeto binario; el torneo que se salta un rival fallaba con probabilidad $1/(n-1)$): **una batería que no prueba la entrada que la demostración nombra pasa en verde sobre un algoritmo incorrecto.** Aquí la cota nombra los elementos del último nivel del árbol, y para $n$ potencia de 2 hay uno solo.

**Los dos errores son espejos.** `lo = m` (sección 2.5) falla solo con $x$ **ausente** (se cuelga en 7 de los 8 huecos y nunca con $x$ presente); la variante con "una vuelta menos" falla solo con $x$ **presente**. Para atrapar a los dos, hace falta probar las dos clases de entrada, y las pruebas de este ejercicio lo hacen: invariante y potencial sobre los $2n + 1$ valores, y la cota sobre los $n$ presentes y los $n + 1$ huecos.

---

## 6. Casos de prueba

`ej02_test.py` tiene **27 pruebas** (`python3 -m unittest ej02_test -v`, menos de un segundo, solo librería estándar). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestInvariante` | 7 | exhaustivo con $[2,4,..,2n]$, $n \le 40$, invariante vigilado en cada vuelta; el hueco devuelto es el correcto; con repetidos (1260 casos); contra `bisect` en 2000 arreglos aleatorios; $lo \le m < hi$ siempre; **el invariante se rompe sin la precondición**; la conclusión de la salida ($lo' = hi'$ y $x \notin A$) |
| `TestPotencial` | 8 | $\Phi' \le \lfloor \Phi/2 \rfloor$ vigilado ($n \le 60$); lema 3 $\Phi_k \le n \gg k$ ($n \le 300$); vueltas $\le \lfloor \log_2 n \rfloor + 1$; el peor caso se alcanza ($n \le 300$); **$x$ menor que todos da exactamente $\Phi_k = \lfloor n/2^k \rfloor$**; `bit_length` coincide con la fórmula; `lo = m` se cuelga con $\Phi$ clavado en 1; y solo se cuelga con $x$ ausente |
| `TestCotaInformacion` | 8 | lema 4 (huecos $\to$ hojas distintas), solo ramas $<$ y $>$, lema 1 sobre el árbol real, altura de los huecos $= \lceil \log_2(n+1) \rceil$; lema 5 hasta $n = 20000$; la cota ingenua con $\log_3$ es más débil; **lema 4 constructivo** ($n \le 64$); ningún límite menor que la cota funciona y el de la cota sí |
| `TestDetectorDeErrores` | 4 | con $x$ ausente la variante nunca falla ($n \le 300$); con $x$ presente falla en al menos un elemento ($n \le 300$); si $n = 2^k - 1$ fallan $2^{k-1}$ de $n$; si $n = 2^k$ falla exactamente uno |

Dos de las pruebas fallaron al escribirlas, por errores de las *pruebas* y no del código: un contador de casos que había calculado mal (1260, no más de 2000) y un contraejemplo de arreglo desordenado que en realidad no se equivocaba (`[3,1,2]` con $x=2$ encuentra el 2 por casualidad; hay que usar `[2,3,1]` con $x=1$). Es la lección de siempre: lo que importa es qué entrada se elige.

---

## 7. Qué se lleva de este ejercicio

1. **Un invariante inductivo y fuerte** ($A[:lo] < x$ y $A[hi:] > x$) da a la vez la correctitud parcial y el hueco de salida, y la precondición de orden se usa exactamente en dos líneas del mantenimiento.
2. **El potencial hace dos trabajos.** Da la terminación (entero $\ge 0$ que baja) *y* da el costo: como baja a la mitad, hay a lo sumo $\lfloor \log_2 n \rfloor + 1$ vueltas, y esa cota se alcanza.
3. **La cota de información necesita una observación**, no solo contar: mirar solo los huecos convierte las tres ramas en dos (lema 4), y el lema 1 hace el resto. Sin esa observación, contar $2n+1$ salidas da una cota débil.
4. **Cota inferior y cota superior son la misma función** ($\lceil \log_2(n+1) \rceil = \lfloor \log_2 n \rfloor + 1$), así que la búsqueda binaria es *exactamente* óptima en el peor caso. A diferencia de ordenar, donde mergesort queda a un término lineal de la cota (conferencia 5), aquí no hay brecha.
5. **Cada herramienta atrapa su error** (la tabla "qué atrapa cada herramienta" de la conferencia 3): el invariante sobre un arreglo desordenado, el potencial sobre `lo = m`, la cota sobre "una vuelta menos". Y los errores son espejos: hacen falta pruebas con $x$ presente *y* con $x$ ausente.

---

## Archivos de esta carpeta

| archivo | contenido |
|---|---|
| `ejercicio-02.md` | este documento |
| `ej02_busqueda.py` | `buscar` con invariante y potencial vigilados; las variantes `buscar_lo_igual_m` y `buscar_con_limite`; ayudas para el árbol de decisión. `python3 ej02_busqueda.py` imprime las trazas y la tabla de la sección 2.4 |
| `ej02_test.py` | las 27 pruebas. `python3 -m unittest ej02_test -v` |
| `ej02_figuras.py` | genera las cuatro figuras (`python3 ej02_figuras.py`; necesita `matplotlib`) |
| `ej02_fig1_arbol.png` | figura 1: árbol de decisión con $n = 7$ |
| `ej02_fig2_potencial.png` | figura 2: el potencial, y el error `lo = m` |
| `ej02_fig3_cota.png` | figura 3: cota contra peor caso medido |
| `ej02_fig4_detector.png` | figura 4: qué ven las pruebas |
