# Ejercicio 3 — Una pila con `minimo` en $O(1)$ en el peor caso

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★ · usa la conferencia 3*

## Enunciado

> Una pila con una operación `minimo` que cuesta $O(1)$ en el peor caso. Diseña la estructura, enuncia el invariante que la hace correcta y da el costo de cada operación. (C3)

(Transcrito de la página 4 de `resumen.pdf`, leída como imagen.)

## Respuesta

| Qué se pide | Respuesta |
|---|---|
| **Estructura** | lista enlazada de nodos $(v_i,\ m_i)$: el valor y **el mínimo de todo lo que hay de ese nodo hacia abajo** |
| **Invariante** | $m_i = \min(v_0, \dots, v_i)$ para **todo** $i$ (no solo para el tope) |
| **Costo** | `push` $\le 7$ primitivas (1 comparación), `pop` $= 4$, `top` $= 2$, `minimo` $= 2$, `vacia` $= 1$. Todo en el **peor caso**, no amortizado |
| **Memoria** | un campo extra por elemento: $n$ nodos de tres campos |

Qué añade este documento a la respuesta mínima:

1. **El invariante tiene que ser fuerte.** "`minimo` devuelve el mínimo de la pila" es verdad pero **no es inductivo**: no se puede demostrar que `pop` lo conserva si la estructura solo guarda el mínimo global. Hay que reforzarlo a *todos los niveles*, que es la lección de la sección 4 de la conferencia 3 (Boyer-Moore). Es además lo que hace trivial el mantenimiento de `pop`.
2. **"Peor caso" no es "amortizado".** Con un arreglo dinámico `push` es $O(1)$ amortizado, y hay `push` que cuestan $O(n)$ (conferencia 4). La lista enlazada da $O(1)$ de verdad (sección 3).
3. **Hay tres diseños**, cada uno con su invariante y su modelo: pares $(v, m)$, pila auxiliar de mínimos, y una sola variable con valores codificados $2x - m$ (que usa aritmética y **sale del modelo de comparaciones**, como el ordenamiento por conteo de la conferencia 5).
4. **Dos errores plausibles**, cada uno con su punto ciego: el de usar `<` en vez de `<=` solo se ve con valores repetidos; el de no restaurar el mínimo solo se ve si alguien hace `pop` del mínimo (sección 6).

Todo el código, las figuras y las pruebas están en esta carpeta.

---

## 0. Especificación y modelo

**Estado abstracto.** Una lista $S = [s_0, \dots, s_{k-1}]$ (el tope es $s_{k-1}$). Los valores pueden repetirse; `minimo` es el mínimo del multiconjunto.

| operación | precondición | postcondición |
|---|---|---|
| `push(x)` | — | $S' = S \cdot [x]$ |
| `pop()` | $S \ne \emptyset$ | devuelve $s_{k-1}$; $S' = S[0..k-1)$ |
| `top()` | $S \ne \emptyset$ | devuelve $s_{k-1}$; $S' = S$ |
| `minimo()` | $S \ne \emptyset$ | devuelve $\min(S)$; $S' = S$ |

**Modelo.** Los elementos solo se comparan entre sí (diseños A y B); el diseño C usa aritmética. El costo cuenta **operaciones primitivas** (lecturas y escrituras de campos y comparaciones entre elementos, cada una cuesta $1$), como en el modelo RAM de la conferencia 1.

**Qué herramientas del curso hacen falta.** Ninguna operación tiene ciclos, así que la **terminación es trivial** y no hace falta un potencial para demostrarla. Tampoco hace falta uno para el costo, porque cada operación cuesta $O(1)$ en el peor caso (el potencial de la conferencia 4 sería necesario para un arreglo dinámico, no para esta lista). Queda el **invariante** de la correctitud parcial, y es donde está todo el trabajo.

---

## 1. Cómo se le ocurre uno

La primera idea es guardar una variable `minimo` y actualizarla en cada `push`: si $x <$ `minimo`, entonces `minimo` $\leftarrow x$. Cada `push` y cada `minimo` cuestan $O(1)$.

**Falla en `pop`.** Con `push 2`, `push 1`, `pop`, la variable vale $1$ y el mínimo de lo que queda, $[2]$, es $2$. Para responder tras un `pop` hay que saber *el mínimo de lo que queda*, y la variable ya perdió esa información. Eso dice qué falta: **cada nivel de la pila tiene que recordar el mínimo de lo que tiene debajo**.

Esa observación es el invariante reforzado. "`minimo` devuelve $\min S$" es la *postcondición*, pero como invariante no es inductivo: para demostrar que `pop` lo conserva hay que conocer el mínimo de lo que queda, y esa hipótesis no lo entrega. Hay que afirmar algo más fuerte sobre *todos* los niveles.

```python
class PilaMinimo:
    def push(self, x):
        m = x if self.cabeza is None or x < self.cabeza.minimo else self.cabeza.minimo
        self.cabeza = Nodo(x, m, self.cabeza)

    def pop(self):
        nodo = self.cabeza
        self.cabeza = nodo.siguiente
        return nodo.valor

    def top(self):    return self.cabeza.valor
    def minimo(self): return self.cabeza.minimo
```

(El código completo, con validación de precondiciones, contadores de costo y el verificador del invariante, está en `ej03_pila.py`.)

---

## 2. El invariante

### 2.1 Enunciado

La representación es $\text{cabeza} \to N_{k-1} \to \dots \to N_1 \to N_0$, con $N_i = (v_i, m_i)$ y un contador $n$.

$$\boxed{\; I:\quad n = k \;\;\wedge\;\; \forall i \in [0, k):\ \; m_i = \min(v_0, \dots, v_i) \;}$$

**Función de abstracción:** el estado abstracto es $S = [v_0, \dots, v_{k-1}]$ (`contenido()` en el código). La especificación de la sección 0 se cumple si, bajo $I$, cada operación hace con $S$ lo que dice la tabla.

La figura 1 muestra el invariante en acción: cada nodo es $(v \mid m)$ y la columna $m$ es el mínimo acumulado desde el fondo.

![Estados de la pila de pares](ej03_fig1_estados.png)

*Figura 1. La secuencia `push 5, push 3, push 7, push 3, push 1, pop, pop, pop`. Los nodos de abajo no cambian nunca mientras no se saquen. Después de cada `pop` la columna $m$ que queda sigue siendo el mínimo acumulado de lo que queda.*

Traza de `python3 ej03_pila.py` (la misma secuencia):

| operación | tope | `minimo()` | contenido (abajo → arriba) |
|---|---|---|---|
| push 5 | 5 | 5 | [5] |
| push 3 | 3 | 3 | [5, 3] |
| push 7 | 7 | 3 | [5, 3, 7] |
| push 3 | 3 | 3 | [5, 3, 7, 3] |
| push 1 | 1 | 1 | [5, 3, 7, 3, 1] |
| pop → 1 | 3 | 3 | [5, 3, 7, 3] |
| pop → 3 | 7 | 3 | [5, 3, 7] |
| pop → 7 | 3 | 3 | [5, 3] |

### 2.2 Demostración (los tres pasos de la conferencia 3)

**Inicialización.** La pila vacía tiene $n = 0$ y $k = 0$: el cuantificador sobre $i \in [0, 0)$ es vacío y $I$ vale.

**Mantenimiento.** Supongamos $I$ antes de la operación.

- **`push(x)`.** El nodo nuevo es $N_k = (x, m_k)$, con $m_k$ calculado así:
  - si $k = 0$, $m_0 = x = \min(x)$ ✓;
  - si $k > 0$, $m_k = \min(m_{k-1}, x)$, y por $I$ en el tope, $m_{k-1} = \min(v_0, \dots, v_{k-1})$. Entonces $m_k = \min(v_0, \dots, v_{k-1}, x)$ ✓.

  Los nodos $N_0, \dots, N_{k-1}$ no cambian, y $n$ sube a $k + 1$. $I$ vale con $k+1$ niveles.
- **`pop()`.** Se quita $N_{k-1}$. **Los nodos que quedan no cambian**, y para cada uno $m_i = \min(v_0..v_i)$ solo depende de $v_0, \dots, v_i$, es decir, de nodos que siguen ahí. $I$ es una afirmación sobre *prefijos*, así que vale para cualquier prefijo de una pila que lo cumple. Aquí está la razón de fondo de que el invariante tenga que cubrir todos los niveles: es lo que vuelve trivial a `pop`.
- **`top()` y `minimo()`.** No modifican el estado.

**Conclusión (la postcondición de cada operación).**
- `top()` devuelve $v_{k-1}$ ✓.
- `minimo()` devuelve $m_{k-1} = \min(v_0, \dots, v_{k-1}) = \min(S)$ por $I$ ✓.
- `pop()` devuelve $v_{k-1}$ y deja el estado abstracto $[v_0..v_{k-2}]$ ✓.

$\blacksquare$

### 2.3 El invariante, ejecutado

Como en la sección 4 de la conferencia 3, el invariante se puede correr. `verificar_invariante()` recorre la lista y comprueba, nodo por nodo, $m_i = \min(v_0..v_i)$ y $n = k$ (en $O(n)$: es solo para pruebas). Las pruebas lo ejecutan:

- después de **cada** operación de **todas las 44 388 secuencias válidas de 8 operaciones** con `push` de $\{0, 1, 2\}$ y `pop` (tres valores alcanzan para todos los patrones de orden y repetición), comparando además `pop`/`top`/`minimo`/`vacia` contra un modelo de referencia;
- después de cada operación de 180 secuencias aleatorias de 300 operaciones (con 2, 5 y 50 valores distintos);
- que el verificador **atrapa** un nodo corrupto (con $m = 7$ donde debía ser $3$), para no confiar en un verificador que nunca falla;
- que `pop` **no toca** los nodos que quedan (se comparan identidad, valor y mínimo antes y después, hasta vaciar una pila de 200 elementos): es la propiedad de prefijo en acción.

---

## 3. El costo de cada operación

Cada operación es código sin ciclos. Contando primitivas del modelo (lecturas y escrituras de campos y comparaciones):

| operación | primitivas | de ellas, comparaciones entre elementos | cómo sale |
|---|---|---|---|
| `push(x)` | $7$ ($5$ sobre pila vacía) | $1$ ($0$ sobre pila vacía) | leer cabeza, leer `cabeza.minimo`, comparar, escribir 3 campos del nodo nuevo, escribir cabeza |
| `pop()` | $4$ | $0$ | leer cabeza, leer `siguiente`, escribir cabeza, leer `valor` |
| `top()` | $2$ | $0$ | leer cabeza, leer `valor` |
| `minimo()` | $2$ | $0$ | leer cabeza, leer `minimo` |
| `vacia()` | $1$ | $0$ | leer cabeza |

Todas son **constantes que no dependen de $n$**: en el **peor caso**, no solo en promedio ni amortizado. Las pruebas lo miden en 100 000 operaciones con una pila que llega a más de 20 000 elementos (máximos exactos: $7, 4, 2, 2$) y comprueban que el costo de `push`, `pop` y `minimo` es *exactamente* el mismo con 1, 10, 1000 y 100 000 elementos en la pila.

**Contra la solución ingenua.** `minimo() = min(S)` cuesta $n$ lecturas y $n-1$ comparaciones, o sea $2n - 1$ primitivas (se verifica para $n$ hasta 5000). Figura 2, izquierda.

**Por qué lista enlazada y no arreglo.** Una pila sobre un arreglo dinámico que duplica su capacidad (conferencia 4, sección 1) hace el mismo trabajo en cada `push` y *además* copia todo cuando se llena: hay `push` que cuestan $O(n)$. El promedio es constante, pero la **garantía por operación** no. En una pila de 4096 elementos el peor `push` del arreglo copia $2048$ elementos, contra $7$ de la lista (figura 2, derecha; la prueba lo comprueba). La conferencia 4 lo dice en el cierre: el costo amortizado no sirve si cada operación tiene que ser rápida. El enunciado pide el peor caso.

![Costos](ej03_fig2_costos.png)

*Figura 2. Izquierda: costo de una llamada a `minimo()`. Derecha: costo de 4096 `push` consecutivos con el mismo trabajo base (7 primitivas): la lista es plana; el arreglo tiene picos en los puntos de duplicación (el promedio es 8,0).*

**Memoria.** $n$ nodos de tres campos. Respecto de una pila común hay **un campo extra por elemento** ($m_i$). (No demuestro una cota inferior sobre la memoria necesaria: la sección 5 muestra que, con aritmética sobre los valores, bastan $O(1)$ palabras extra.)

---

## 4. Variante B: pila auxiliar de mínimos

Dos pilas: $S$ (datos) y $M$ (mínimos). `push(x)`: se apila $x$ en $S$ y, si $M$ está vacía o $x \le \text{tope}(M)$, también en $M$. `pop()`: se saca $y$ de $S$ y, si $y = \text{tope}(M)$, también se saca de $M$. `minimo()` devuelve $\text{tope}(M)$.

**Invariante.** $M$ contiene, de abajo hacia arriba, exactamente los $s_i$ con $s_i = \min(s_0, \dots, s_i)$ (los *récords no estrictos*).

**Mantenimiento de `push`.** $x$ es un récord no estricto si y solo si $x \le \min(S)$ y, por el invariante, $\min(S) = \text{tope}(M)$; así `push` agrega $x$ a $M$ exactamente cuando corresponde. **Mantenimiento de `pop`.** Por el invariante, $\text{tope}(M) = \min(S)$. El tope $y$ de $S$ es un récord no estricto si y solo si $y = \min(S)$, es decir, si y solo si $y = \text{tope}(M)$: es exactamente la prueba que hace `pop`. Si es récord, se saca también de $M$, y los demás siguen siendo récords (el prefijo no cambia). $\blacksquare$

**Es el `<=` lo que importa.** Si se usa `<`, al empujar un valor igual al mínimo no se apila en $M$; pero entonces, al sacarlo, se saca de $M$ el que *sí* estaba (el otro igual), y $M$ queda sin ese mínimo aunque aún está en $S$. Es el error de la sección 6.

Esta variante guarda a lo sumo $n$ elementos en $M$, y a menudo muchos menos (si los valores van en orden creciente, $M$ solo tiene uno). En el peor caso (valores decrecientes) $M$ tiene tantos elementos como $S$: un campo extra por elemento, como en la variante A. La prueba `test_invariante_de_la_pila_auxiliar` comprueba que $M$ coincide con la lista de récords no estrictos calculada de forma independiente tras cada operación.

---

## 5. Variante C: una sola variable extra (y por qué sale del modelo)

Se puede ahorrar la memoria extra por elemento guardando en la pila **valores codificados**, más una variable $m$ con el mínimo actual. La idea: cuando llega un $x < m$, no se guarda $x$ sino $2x - m$, que es menor que $x$, y desde él se puede recuperar el $m$ anterior.

```python
def push(self, x):
    if not self.E:               self.E.append(x); self.m = x
    elif x >= self.m:            self.E.append(x)
    else:                        self.E.append(2 * x - self.m); self.m = x

def pop(self):
    y = self.E.pop()
    if y >= self.m:              valor = y
    else:                        valor = self.m; self.m = 2 * self.m - y
    if not self.E:               self.m = None
    return valor
```

**Invariante.** Con $\mu_i = \min(s_0..s_i)$: $\;m = \mu_{k-1}$, $E[0] = s_0$ y para $i \ge 1$
$$E[i] = \begin{cases} s_i & \text{si } s_i \ge \mu_{i-1} \quad(\text{entrada normal})\\ 2 s_i - \mu_{i-1} & \text{si } s_i < \mu_{i-1} \quad(\text{entrada codificada}).\end{cases}$$

**Lema.** La entrada del tope ($i = k-1$) está codificada si y solo si $E[i] < m$.
*Demostración.* Si es normal ($i \ge 1$): $s_i \ge \mu_{i-1} \ge \mu_i = m$, así que $E[i] \ge m$; y si $i = 0$, $E[0] = s_0 = m$. Si está codificada: $s_i < \mu_{i-1}$, luego $\mu_i = s_i = m$ y $E[i] = 2 s_i - \mu_{i-1} < s_i = m$. $\blacksquare$

**Mantenimiento.**
- `push(x)` con $x \ge m$: se guarda $x$ (normal, pues $x \ge \mu_{k-1}$); $\mu_k = \min(\mu_{k-1}, x) = \mu_{k-1}$ y $m$ no cambia ✓. Con $x < m$: se guarda $2x - m$ (codificada), $\mu_k = x$, $m \leftarrow x$ ✓.
- `pop`: por el lema, $y \ge m$ identifica una entrada normal: el valor es $y$ y $\mu_{k-2} = \mu_{k-1}$, así que $m$ no cambia ✓. Si $y < m$ la entrada estaba codificada: el valor real era $s_{k-1} = m$, y $\mu_{k-2} = 2 s_{k-1} - E[k-1] = 2m - y$ ✓.
- `top`: igual decisión ($y$ o $m$). $\blacksquare$

Ejemplo: `push 5, push 3, push 7, push 3, push 1` deja

| | |
|---|---|
| pila lógica $S$ | $[5, 3, 7, 3, 1]$ |
| almacenado $E$ | $[5,\ \mathbf{1},\ 7,\ 3,\ \mathbf{-1}]$ ($1 = 2\cdot3-5$ y $-1 = 2\cdot1-3$, codificadas) |
| $m$ | $1$ |

(Una prueba comprueba exactamente este estado.)

**Por qué es otro modelo.** Esta variante usa `+`, `-` y `*2` sobre los valores: solo funciona para números, no para elementos que solo se saben comparar. Es el mismo fenómeno de las conferencias 2 y 5: una herramienta fuera del modelo (la parte entera, el acceso directo, la resta) logra algo que el modelo de comparaciones no permite. Y tiene un costo concreto en el **word RAM** de la conferencia 1, sección 9: aunque los valores quepan en 64 bits, $2x - m$ puede no caber. Con $m = 2^{62}$ y $x = -2^{62}$, ambos válidos en `int64`, se guardaría $-3\cdot2^{62}$, por debajo de $-2^{63}$ (hay una prueba para esto). En palabras de 64 bits hace falta un bit más, o restringir el rango de entrada; los diseños A y B nunca guardan nada fuera del rango de los valores originales.

---

## 6. Dos errores plausibles y qué ven las pruebas

La lección de las conferencias 2 a 5: *una batería que no prueba la entrada que la demostración nombra pasa en verde sobre un algoritmo incorrecto*. Aquí hay dos ejemplos, cada uno con su punto ciego.

**Error 1: `<` en vez de `<=` (variante B).** Un contraejemplo mínimo: `push 1, push 1, pop`. Después del `pop`, $S = [1]$ pero $M$ quedó vacía, y `minimo()` falla. **Solo se ve con valores repetidos.**

**Error 2: la variable `minimo` que nunca se restaura.** Contraejemplo mínimo: `push 2, push 1, pop`, donde `minimo()` devuelve $1$ cuando debería devolver $2$. **Solo se ve si algún `pop` saca el mínimo.** Es exactamente el paso que la demostración de `pop` (sección 2.2) usa y que esta variante no puede hacer.

**Conteo exhaustivo.** Entre *todas* las secuencias válidas de $L$ operaciones con valores $\{0, 1, 2\}$ (comparando cada operación contra el modelo):

| $L$ | secuencias | falla `<` en vez de `<=` | falla "no restaura" | fallan A, B, C, ingenua |
|---|---|---|---|---|
| 6 | 2 808 | 678 (24,1 %) | 441 (15,7 %) | 0 |
| 8 | 44 388 | 15 783 (35,6 %) | 8 622 (19,4 %) | 0 |

Las pruebas verifican además que **ninguna secuencia de largo $\le 2$ falla**: $3$ es el mínimo.

**Aleatorias.** Con secuencias de 40 operaciones (35 % de `pop`), el porcentaje en que cada error se manifiesta depende del generador:

| valores distintos del generador | 1 | 2 | 3 | 5 | 10 | 30 | 100 | 1000 | $10^6$ | reales distintos |
|---|---|---|---|---|---|---|---|---|---|---|
| `<` en vez de `<=` | 100 % | 99,9 | 98,7 | 91,8 | 70,3 | 33,1 | 12,5 | 1,5 | **0** | **0** |
| no restaura | **0** | 31,1 | 41,1 | 54,8 | 66,1 | 74,6 | 77,2 | 78,0 | 78,4 | 77,5 |

![Detección](ej03_fig3_deteccion.png)

*Figura 3. Cada error tiene su punto ciego. Con reales distintos (o un rango enorme) el error de `<` no aparece nunca: la batería "sin repetidos", que es lo que más gente escribe primero, pasa en verde sobre una pila incorrecta. Con todos los valores iguales, o con una batería de solo `push`, el error de no restaurar no aparece nunca.*

Las pruebas lo verifican: 3000 secuencias de reales distintos dan $0$ fallos para `<`; 2000 baterías de solo `push` dan $0$ fallos para "no restaura", y con valores todos iguales ($k = 1$) tampoco falla nunca.

**Cómo atrapa esto el invariante.** El invariante dice $m_i = \min(v_0, \dots, v_i)$. Su demostración de `push` usa "$\min$" con $\le$ (los empates cuentan), y la de `pop` usa que $m_i$ solo depende del prefijo. Leer esas dos frases es leer la lista de casos que hay que probar: repetidos, y `pop` del mínimo (como en la conferencia 3, sección 5: *leer la hipótesis de un teorema es leer la lista de casos que hay que probar*).

---

## 7. Casos de prueba

`ej03_test.py` tiene **25 pruebas** (`python3 -m unittest ej03_test -v`, unos 5 segundos, solo librería estándar). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestEspecificacion` | 5 | exhaustivo con las 44 388 secuencias de largo 8 (A con el invariante vigilado, B, C y la ingenua contra el modelo, después de cada operación); aleatorio con 1, 2, 3, 10 y $10^6$ valores distintos; aleatorio con reales; secuencias monótonas (crecientes, decrecientes, todas iguales); precondiciones de `pop`/`top`/`minimo` sobre pila vacía |
| `TestInvariante` | 5 | $I$ tras cada operación en 180 secuencias largas; el verificador atrapa un nodo corrupto; `pop` no toca los nodos que quedan; invariante de la pila auxiliar contra los récords calculados aparte; la formulación débil no es inductiva (`push 2, push 1, pop`) |
| `TestCosto` | 4 | costos exactos $7, 4, 2, 2$ en 100 000 operaciones con una pila de más de 20 000 elementos; el costo no depende de $n$ (1 a 100 000); la ingenua cuesta $2n-1$; con 4096 `push` consecutivos el arreglo dinámico llega a copiar $2048$ elementos en uno solo, y el promedio es $< 3$ con costo base 1; la lista nunca pasa de $7$ |
| `TestErrores` | 7 | conteos exhaustivos de la sección 6 (largos 6 y 8); contraejemplos mínimos; ninguna secuencia de largo $\le 2$ falla; reales distintos nunca ven el error de `<`; la tasa de detección cae al crecer el rango de valores; baterías de solo `push` nunca ven el error de no restaurar; con todos los valores iguales tampoco |
| `TestCodificada` | 4 | el ejemplo $E = [5, 1, 7, 3, -1]$, $m = 1$; el invariante de representación completo y el lema ($E[\text{tope}] < m$ sii codificada) tras cada operación con negativos; contra el modelo con negativos y repetidos; el valor codificado sale del rango de 64 bits con valores que sí caben |

Una de las pruebas tenía, al escribirla, una aserción sin sentido (comparaba una expresión consigo misma). Es la señal de que el test no estaba diciendo nada, y se reemplazó por una comparación real contra el modelo.

---

## 8. Qué se lleva de este ejercicio

1. **El invariante tiene que reforzarse hasta ser inductivo.** "El mínimo es correcto" no se puede demostrar por inducción sobre `pop`; "$m_i = \min(v_0..v_i)$ en cada nivel" sí, porque es una afirmación sobre prefijos y `pop` solo quita un nivel.
2. **$O(1)$ en el peor caso exige cuidar la implementación.** La idea es la misma con arreglo o con lista enlazada; el costo por operación no. Un arreglo que duplica da $O(1)$ amortizado, con picos de $O(n)$ (conferencia 4, y el cierre sobre sistemas de tiempo real).
3. **Hay un compromiso entre memoria y modelo.** Un campo extra por elemento en el modelo de comparaciones (A, B); una sola variable con aritmética (C), a costa de salir del modelo y de necesitar un bit más en el word RAM.
4. **Cada error tiene un punto ciego** que la demostración nombra: repetidos (`<` frente a `<=`), y `pop` del mínimo (no restaurar). Las baterías que no los incluyen pasan en verde sobre estructuras incorrectas.

---

## Archivos de esta carpeta

| archivo | contenido |
|---|---|
| `ejercicio-03.md` | este documento |
| `ej03_pila.py` | las pilas A (pares), B (auxiliar, con `estricto=True` para el error de `<`), C (codificada), D (sin restaurar), E (ingenua); el modelo de referencia; el costo del arreglo dinámico; generadores de secuencias (exhaustivo y aleatorio) y `primer_desacuerdo`. `python3 ej03_pila.py` imprime la traza de la sección 2.1 |
| `ej03_test.py` | las 25 pruebas. `python3 -m unittest ej03_test -v` |
| `ej03_figuras.py` | genera las tres figuras (`python3 ej03_figuras.py`; necesita `matplotlib`) |
| `ej03_fig1_estados.png` | figura 1: la secuencia de estados con el invariante |
| `ej03_fig2_costos.png` | figura 2: `minimo` constante frente a lineal; lista frente a arreglo dinámico |
| `ej03_fig3_deteccion.png` | figura 3: qué ven las pruebas |
