# Ejercicio 1 — Vertex cover en el ciclo $C_5$, atacado de cuatro maneras

> **Enunciado** (Resumen de la Parte III, ejercicios, #1, *traza*; usa los capítulos 16, 20, 21, 22).
> Sea $C_5$ el ciclo de vértices $0,1,2,3,4$ con aristas $(0,1),(1,2),(2,3),(3,4),(0,4)$, en ese orden.
> **(a)** Corre `cubrimiento_emparejamiento` del cap. 21, §3. **(b)** Corre `cover_k` del cap. 20, §8 con $k=2$ y con $k=3$, y dibuja los dos árboles con su número de nodos. **(c)** Encuentra el óptimo de la relajación lineal del cap. 22, §10 y demuestra que lo es, y aplica el redondeo del teorema 7 del cap. 22. **(d)** Con el lema 5 del cap. 16, da un conjunto independiente máximo.
> Escribe en una tabla el tamaño que devuelve cada método, el óptimo y la razón. ¿Cuál de los métodos con garantía 2 queda más cerca de su garantía en esta entrada, y por qué?

---

## 0. Resumen de resultados

| | Método | Qué devuelve | Tamaño | Óptimo | Razón | Garantía |
|---|---|---|:-:|:-:|:-:|:-:|
| (a) | emparejamiento maximal (cap. 21) | $C=\{0,1,2,3\}$, $M=\{(0,1),(2,3)\}$ | **4** | 3 | **4/3** ≈ 1,33 | 2 |
| (b) | `cover_k` (cap. 20) | $k=2$: **no** (7 nodos). $k=3$: **sí**, $\{0,1,3\}$ (5 nodos) | **3** | 3 | **1** | exacto |
| (c) | redondeo del LP (cap. 22, teorema 7) | $\mathrm{LP}=5/2$ en $x=(\tfrac12,\tfrac12,\tfrac12,\tfrac12,\tfrac12)$; redondeo $=\{0,1,2,3,4\}$ | **5** | 3 | **5/3** ≈ 1,67 | 2 |
| (d) | complemento (cap. 16, lema 5) | $V-\{0,1,3\}=\{2,4\}$ independiente máximo | **2** | 2 | **1** | exacto |

**Respuesta a la pregunta final.** De los dos métodos con garantía 2, el que queda más cerca de su garantía es el **redondeo del LP** (5/3, el 83 % del camino hacia 2) y no el emparejamiento (4/3, el 67 %). Los dos pagan *exactamente el doble de su cota inferior* ($4 = 2\cdot 2$ y $5 = 2\cdot\tfrac52$); lo que los separa es que la cota del LP ($5/2$) está más cerca del óptimo ($3$) que la del emparejamiento ($2$), así que le deja menos holgura al factor 2 para esconderse. La §6 lo demuestra y la figura 6 lo muestra.

**Archivos de esta carpeta.**

| Archivo | Contenido |
|---|---|
| `ejercicio_01.py` | las funciones del libro (cap. 16, 20, 21, 22), sin cambiar su lógica, más `cover_k_traza` y utilidades marcadas «NUESTRO» |
| `test_ejercicio_01.py` | 27 casos de prueba, cada uno respalda una afirmación de este texto (§8) |
| `salida_tests_01.txt` | salida de la última corrida: `27 pruebas, todas pasan` |
| `figuras_01.py` | genera las siete figuras (`python3 figuras_01.py`) a partir del mismo código |
| `fig-01 … fig-07 *.png` | las figuras |

Para reproducir todo: `python3 test_ejercicio_01.py && python3 figuras_01.py`. Solo hace falta la biblioteca estándar (y `matplotlib` para las figuras). Todo lo numérico del LP usa `Fraction`: ningún número de este texto sale de un `float`.

---

## 1. Antes de empezar: el óptimo de $C_5$ es 3

Todas las razones de la tabla dividen por $\mathrm{OPT}$, así que hay que fijarlo con demostración, no con «la fuerza bruta dice 3».

**Afirmación.** El vertex cover mínimo de $C_5$ tiene 3 vértices.

* **Cota superior.** $\{0,1,3\}$ es un cubrimiento: $(0,1)$ y $(0,4)$ los toca el 0; $(1,2)$ lo toca el 1; $(2,3)$ y $(3,4)$ los toca el 3. Entonces $\mathrm{OPT}\le 3$.
* **Cota inferior.** Cada vértice de $C_5$ tiene grado 2, así que toca exactamente 2 aristas. Dos vértices tocan a lo sumo $2+2=4<5$ aristas, y las aristas son 5. Ningún conjunto de 2 vértices cubre, y por tanto $\mathrm{OPT}\ge 3$. $\square$

(El `cover_k` con $k=2$ de la §3 dará una segunda demostración, exhaustiva, y la relajación lineal de la §4 dará una tercera: $\mathrm{OPT}\ge\lceil 5/2\rceil=3$.)

Hay exactamente **5** cubrimientos mínimos, y se enumeran en la §5.

---

## 2. (a) `cubrimiento_emparejamiento` (cap. 21, §3)

El algoritmo recorre las aristas en el orden dado. Si una arista tiene **ningún** extremo en $C$, mete los dos y la anota en $M$; si no, la salta.

### Traza

| Paso | Arista | ¿Algún extremo ya en $C$? | Acción | $C$ después | $M$ después |
|:-:|:-:|:-:|---|:-:|:-:|
| 0 | | | | $\varnothing$ | $\varnothing$ |
| 1 | $(0,1)$ | no | descubierta: mete 0 y 1 | $\{0,1\}$ | $\{(0,1)\}$ |
| 2 | $(1,2)$ | sí (el 1) | ya cubierta: nada | $\{0,1\}$ | $\{(0,1)\}$ |
| 3 | $(2,3)$ | no | descubierta: mete 2 y 3 | $\{0,1,2,3\}$ | $\{(0,1),(2,3)\}$ |
| 4 | $(3,4)$ | sí (el 3) | ya cubierta: nada | $\{0,1,2,3\}$ | igual |
| 5 | $(0,4)$ | sí (el 0) | ya cubierta: nada | $\{0,1,2,3\}$ | igual |

![Traza del emparejamiento](fig-01-emparejamiento.png)

*Figura 1. El algoritmo arista por arista. Naranja: la arista que se examina. Azul grueso: aristas de $M$. Vértices azules: $C$. Las dos aristas del emparejamiento son $(0,1)$ y $(2,3)$; el vértice 4 queda fuera.*

**Resultado:** $C=\{0,1,2,3\}$, $|C|=4$, $M=\{(0,1),(2,3)\}$, $|M|=2$.

### Verificación (los tres hechos que usa el teorema 2)

1. **$C$ es un cubrimiento.** $(3,4)$ lo cubre el 3 y $(0,4)$ lo cubre el 0; las demás se cubrieron al entrar. El vértice 4, el único fuera, solo tiene aristas hacia el 3 y el 0, que están dentro.
2. **$M$ es un emparejamiento.** $(0,1)$ y $(2,3)$ no comparten extremos.
3. **$M$ es maximal.** Las tres aristas que no están en $M$ tocan algún extremo de $M$: $(1,2)$ toca 1 y 2, $(3,4)$ toca 3, $(0,4)$ toca 0. Ninguna arista se puede agregar.

La cadena del teorema 2, con números:
$$|C| \;=\; 2|M| \;=\; 4 \;\le\; 2\,\mathrm{OPT} \;=\; 6,\qquad |M|=2\le \mathrm{OPT}=3 \text{ (lema 1)}.$$
**Razón: $4/3$.**

### Un hecho extra: en $C_5$ el resultado no depende del orden de las aristas

El enunciado fija un orden, pero conviene saber si el $4/3$ es casualidad de ese orden.

**Afirmación.** Todo emparejamiento maximal de $C_5$ tiene exactamente 2 aristas. Por tanto `cubrimiento_emparejamiento` devuelve 4 vértices con **cualquier** orden de las aristas.

*Demostración.* (≤) Tres aristas disjuntas usarían 6 vértices y $C_5$ tiene 5. (≥) Si $M=\{(i,i+1)\}$ tuviera una sola arista (índices módulo 5), los otros tres vértices $i+2,i+3,i+4$ inducen el camino con aristas $(i+2,i+3)$ y $(i+3,i+4)$, que ningún extremo de $M$ toca; se podría agregar una, y $M$ no sería maximal. Como el algoritmo siempre produce un emparejamiento maximal, $|M|=2$ y $|C|=2|M|=4$. $\square$

*Prueba computacional.* `test_a_en_c5_todo_orden_da_4` corre el algoritmo con las $5!=120$ permutaciones de las aristas: en las 120 sale $(|C|,|M|)=(4,2)$. (Lo que cambia con el orden es *qué* cubrimiento de 4 vértices sale, no su tamaño.)

---

## 3. (b) `cover_k` con $k=2$ y con $k=3$ (cap. 20, §8)

`cover_k(E, k)` mira la **primera** arista $\{u,v\}$ de la lista; cualquier cubrimiento contiene a $u$ o a $v$, así que ramifica en esas dos opciones, quita de la lista todas las aristas que toca el vértice elegido y baja $k$ en 1. Responde **sí** si llega a una lista vacía; responde **no** en las hojas con $k=0$ y aristas pendientes. Explora en profundidad, primero la rama de $u$, y **se detiene en el primer sí**. Cota del teorema 4: a lo sumo $2^{k+1}-1$ nodos.

### $k=2$: respuesta **NO**, 7 nodos

![Árbol de cover_k con k=2](fig-02-arbol-k2.png)

*Figura 2. Árbol completo de `cover_k(C5, 2)`. Cada nodo muestra $k$, cuántas aristas le quedan y en cuál ramifica; cada arista del árbol dice qué vértice se mete.*

Recorrido (el orden de visita es el de los números):

| # | Camino (vértices metidos) | $k$ | Aristas que quedan | Ramifica en | Resultado |
|:-:|:-:|:-:|---|:-:|---|
| 1 | $\varnothing$ | 2 | $(0,1),(1,2),(2,3),(3,4),(0,4)$ | $(0,1)$ | |
| 2 | $0$ | 1 | $(1,2),(2,3),(3,4)$ | $(1,2)$ | |
| 3 | $0,1$ | 0 | $(2,3),(3,4)$ | | no |
| 4 | $0,2$ | 0 | $(3,4)$ | | no |
| 5 | $1$ | 1 | $(2,3),(3,4),(0,4)$ | $(2,3)$ | |
| 6 | $1,2$ | 0 | $(3,4),(0,4)$ | | no |
| 7 | $1,3$ | 0 | $(0,4)$ | | no |

**7 nodos $=2^3-1$**: el árbol sale completo, que es lo que pasa siempre que la respuesta es no (no hay dónde parar antes). Las cuatro hojas llegan a $k=0$ con al menos una arista sin cubrir.

Esta respuesta es una **segunda demostración** de $\mathrm{OPT}\ge3$: por el teorema 4 (correctitud por inducción), `cover_k` dice no si y solo si no hay cubrimiento de tamaño $\le2$, y lo dijo explorando *todas* las formas de elegir un extremo de la primera arista en cada nivel.

### $k=3$: respuesta **SÍ**, 5 nodos

![Árbol de cover_k con k=3](fig-03-arbol-k3.png)

*Figura 3. `cover_k(C5, 3)`: solo se dibujan los nodos que la búsqueda en profundidad visita.*

| # | Camino | $k$ | Aristas que quedan | Ramifica en | Resultado |
|:-:|:-:|:-:|---|:-:|---|
| 1 | $\varnothing$ | 3 | las 5 | $(0,1)$ | |
| 2 | $0$ | 2 | $(1,2),(2,3),(3,4)$ | $(1,2)$ | |
| 3 | $0,1$ | 1 | $(2,3),(3,4)$ | $(2,3)$ | |
| 4 | $0,1,2$ | 0 | $(3,4)$ | | no |
| 5 | $0,1,3$ | 0 | ninguna | | **sí** |

La rama $0\to1\to3$ mete $\{0,1,3\}$: exactamente el cubrimiento de tamaño 3 de la §1. **5 nodos**, de los 15 que podría tener el árbol: se visitaron 5 y se **dejaron sin visitar 10**, porque la búsqueda paró al encontrar el sí. Esto ilustra un matiz de la cota $2^{k+1}-1$: es un techo, y se alcanza cuando la respuesta es no (aquí, 7 de 7) pero no cuando hay suerte con el orden.

### Cómo se usa para hallar el óptimo
`cover_k` solo responde «¿hay uno de tamaño $\le k$?». Probando $k=0,1,2,3$ el primer sí aparece en $k=3$, así que $\mathrm{OPT}=3$, y el cubrimiento es el que dejó la hoja: $\{0,1,3\}$. El costo total fue $1+3+7+5=16$ nodos (los de $k=0,1,2$ son todos árboles completos de $1$, $3$ y $7$ nodos). Estos números los fijan las aserciones de `test_b_*`, y `test_b_coincide_con_fuerza_bruta_todo_k` comprueba que para $k=0,\dots,6$ `cover_k` responde igual que la fuerza bruta (no para $k\le2$, sí para $k\ge3$).

> **Nota sobre la herramienta.** Para dibujar los árboles usamos `cover_k_traza`, que guarda en cada nodo las aristas que quedan. No es otro algoritmo: `test_b_traza_propia_igual_a_la_del_libro` comprueba que da la misma respuesta y **el mismo número de nodos** que `cover_k` del libro en $C_5$ para $k=0,\dots,4$ y en 600 grafos al azar.

---

## 4. (c) La relajación lineal de $C_5$ y el redondeo (cap. 22, §10–§12)

### El programa

Una variable $x_v$ por vértice, pesos $w_v=1$:
$$\min\ x_0+x_1+x_2+x_3+x_4\quad\text{s.a.}\quad x_u+x_v\ge1\ \ \text{para } \{u,v\}\in E,\qquad 0\le x_v\le1 .$$

### Afirmación: $\mathrm{LP}=\dfrac52$, y se alcanza **únicamente** en $x=(\tfrac12,\tfrac12,\tfrac12,\tfrac12,\tfrac12)$

![La relajación lineal de C5](fig-04-relajacion.png)

*Figura 4. Izquierda: el punto $x=(\frac12,\dots,\frac12)$; cada restricción de arista queda con igualdad. Centro: el certificado dual $y_e=\frac12$. Derecha: la suma de las cinco restricciones.*

**Demostración — tres partes.**

**(i) $x=(\tfrac12,\dots,\tfrac12)$ es factible y vale $5/2$.** Cada arista cumple $\tfrac12+\tfrac12=1\ge1$, y $0\le\tfrac12\le1$. Valor: $5\cdot\tfrac12=\tfrac52$. Luego $\mathrm{LP}\le\tfrac52$.

**(ii) Ningún punto factible vale menos de $5/2$.** Suma las cinco restricciones de arista:
$$(x_0+x_1)+(x_1+x_2)+(x_2+x_3)+(x_3+x_4)+(x_0+x_4)\;\ge\;5.$$
Cada $x_v$ aparece en exactamente dos aristas (grado 2), así que el lado izquierdo es $2(x_0+x_1+x_2+x_3+x_4)$. Entonces $\sum x_v\ge\tfrac52$ para **todo** punto factible. Luego $\mathrm{LP}\ge\tfrac52$.

(Esto es un certificado de dualidad: los multiplicadores $y_e=\tfrac12$ en cada arista cumplen, en cada vértice, $\sum_{e\ni v}y_e=\tfrac12+\tfrac12=1\le w_v=1$, y su valor es $\sum_e y_e=\tfrac52$. Es el mismo argumento que usa el lema 1 con un «emparejamiento fraccionario»: la fracción $\tfrac12$ en cada arista del ciclo sí es dual-factible aunque el ciclo no tenga emparejamiento perfecto.)

De (i) y (ii): $\mathrm{LP}=\tfrac52$. $\square$

**(iii) Unicidad.** Si un punto factible vale exactamente $\tfrac52$, la suma de (ii) se cumple con igualdad, y como cada una de las cinco desigualdades es $\ge$, **cada una** debe ser igualdad: $x_i+x_{i+1}=1$ para todo $i$ (índices módulo 5). Entonces
$$x_2=1-x_1=x_0,\qquad x_3=1-x_2=1-x_0,\qquad x_4=1-x_3=x_0,\qquad x_0+x_4=1\Rightarrow 2x_0=1.$$
Así $x_0=\tfrac12$ y todas las demás también. $\square$

Importa la unicidad por una razón concreta: el teorema 7 redondea «un óptimo $x$», y si hubiera varios el redondeo podría depender de cuál devuelve el simplex. En $C_5$ no hay nada que elegir.

### Tres comprobaciones independientes de la demostración

1. **El simplex del libro** (`relajacion`, con `Fraction`) devuelve $\mathrm{LP}=5/2$ y $x=[1/2,1/2,1/2,1/2,1/2]$ (`test_c_valor_y_punto`).
2. **Enumeración de vértices** (`vertices`, la del cap. 22, §10): el poliedro de $C_5$ tiene **12 vértices**: 11 enteros —que son los 11 cubrimientos de $C_5$: $5$ de tamaño 3, $5$ de tamaño 4 y $1$ de tamaño 5— y **uno fraccionario**, $(\tfrac12,\dots,\tfrac12)$. El mínimo del objetivo sobre los vértices es $5/2$, y solo ese vértice lo alcanza (`test_c_enumeracion_de_vertices_del_poliedro`). Es la versión de 5 vértices de la figura del triángulo del libro: allí 4 enteros y 1 fraccionario.
3. **Muestreo:** de 100 000 puntos de la malla $\{0,\frac1{20},\dots,1\}^5$, los que cumplen las restricciones (más de mil) nunca bajan de $5/2$, y los únicos que valen exactamente $5/2$ son $(\tfrac12,\dots,\tfrac12)$ (`test_c_unicidad_del_optimo_por_muestreo`).

### El hueco de integralidad
$\mathrm{LP}=\tfrac52<3=\mathrm{OPT}$: relajar tiene un precio. La razón $\mathrm{OPT}/\mathrm{LP}=\tfrac65$. Pero el LP ya contiene toda la información que hace falta para probar $\mathrm{OPT}\ge3$: como $\mathrm{OPT}$ es un entero y $\mathrm{OPT}\ge\mathrm{LP}=\tfrac52$, entonces $\mathrm{OPT}\ge\lceil\tfrac52\rceil=3$.

### Redondeo del teorema 7

Regla: $C=\{v: x_v\ge\tfrac12\}$. Aquí todos los $x_v=\tfrac12\ge\tfrac12$, así que
$$C=\{0,1,2,3,4\},\qquad |C|=5.$$
Es un cubrimiento (todo $V$ lo es). **Razón: $5/3$.**

Con los números de $C_5$, la cadena de la demostración del teorema 7 queda
$$w(C)=5\;\le\;\sum_{v\in C}2x_v=5\;\le\;2\sum_v x_v=5\;=\;2\,\mathrm{LP}=5\;\le\;2\,\mathrm{OPT}=6 .$$
**Todos los pasos son igualdades salvo el último**: $1=2x_v$ para cada $v\in C$ (porque $x_v=\frac12$ justo), no hay términos de $v\notin C$ que agregar (no hay ninguno), y $\mathrm{LP}$ es *exactamente* $5/2$. Lo único que le sobra a la garantía es el último paso, $\mathrm{LP}<\mathrm{OPT}$.

**Por qué «$\ge\tfrac12$» y no «$>\tfrac12$».** Es el paso que el capítulo avisa que se salta. Con desigualdad estricta, aquí no entra ningún vértice y se devuelve $\varnothing$, que no cubre nada (`test_c_si_se_redondeara_con_estricto_se_rompe`).

---

## 5. (d) Un conjunto independiente máximo con el lema 5 (cap. 16)

**Lema 5.** $S$ es independiente $\iff V-S$ es un vertex cover.

Tomamos el cubrimiento **mínimo** que dio `cover_k` con $k=3$, $T=\{0,1,3\}$, y su complemento:
$$S=V-T=\{2,4\}.$$
$S$ es independiente: las únicas aristas que tocan 2 son $(1,2),(2,3)$ y las que tocan 4 son $(3,4),(0,4)$; ninguna es $(2,4)$.

### $S$ es *máximo*: $\alpha(C_5)=2$

Dos demostraciones:

* **Por el lema 5.** El lema da una biyección de tamaños $|S|=5-|V-S|$, así que un independiente es máximo si y solo si su complemento es un cubrimiento mínimo. Como $\mathrm{OPT}=3$ (§1), $\alpha=5-3=2$ y $\{2,4\}$ es máximo.
* **Directamente (sin cubrimientos).** Sea $S$ independiente. La función $s\mapsto s+1\pmod 5$ manda cada $s\in S$ a un vértice **fuera** de $S$ (porque $(s,s+1)$ es arista y $S$ no tiene aristas), y es inyectiva. Luego $|S|\le|V-S|=5-|S|$, es decir $|S|\le\tfrac52$, y como es entero, $|S|\le2$. $\square$

### Los 5 independientes máximos y los 5 cubrimientos mínimos

![Los 5 independientes máximos](fig-05-independientes.png)

*Figura 5. Los cinco pares de vértices no adyacentes, y el cubrimiento mínimo complementario de cada uno. El de la derecha es el que sale de `cover_k`.*

El lema 5 empareja los dos conjuntos de cinco: $\{0,2\}\leftrightarrow\{1,3,4\}$, $\{0,3\}\leftrightarrow\{1,2,4\}$, $\{1,3\}\leftrightarrow\{0,2,4\}$, $\{1,4\}\leftrightarrow\{0,2,3\}$, $\{2,4\}\leftrightarrow\{0,1,3\}$. `test_d_lema5_en_las_dos_direcciones_c5` verifica el lema en **los 32 subconjuntos** de $V(C_5)$, y `test_d_biyeccion_cubrimientos_minimos_independientes_maximos` la biyección.

**Trampa a evitar.** El lema vale para *cualquier* cubrimiento, pero solo da un independiente *máximo* si se parte de uno *mínimo*. Con el cubrimiento del emparejamiento (§2), $V-\{0,1,2,3\}=\{4\}$ es independiente pero de tamaño 1, la mitad del óptimo. (Es justo la idea del ejercicio 3 del Resumen, que desarrolla cuándo esa estrategia funciona.)

**Razón** para un problema de maximización: $\alpha/|S|=2/2=1$.

---

## 6. La tabla y la pregunta final

| Método | Tamaño devuelto | Óptimo | Razón | ¿Cota inferior que usa? | Garantía |
|---|:-:|:-:|:-:|---|:-:|
| (a) emparejamiento maximal | 4 | 3 | $4/3\approx1{,}333$ | $\lvert M\rvert=2$ | 2 |
| (b) `cover_k`, $k=3$ | 3 | 3 | $1$ | (exacto, pero $O(2^k(n+m))$) | 1 |
| (c) redondeo del LP | 5 | 3 | $5/3\approx1{,}667$ | $\mathrm{LP}=5/2$ | 2 |
| (d) independiente, lema 5 | 2 | 2 | $1$ | (exacto, hereda el de `cover_k`) | 1 |

Las filas (b) y (d) son exactas, así que «cercanía a la garantía» solo tiene sentido entre (a) y (c).

### ¿Cuál queda más cerca de su garantía, y por qué?

**El redondeo del LP**: $5/3$ está a $1/3$ de la garantía $2$; el emparejamiento, con $4/3$, está a $2/3$.

**La explicación está en que los dos métodos hacen lo mismo y solo difieren en su cota.** Los dos son «paga el doble de una cota inferior $L$ del óptimo»:
$$\text{razón}\;=\;\frac{|\text{solución}|}{\mathrm{OPT}}\;=\;\frac{2L}{\mathrm{OPT}}\;=\;2\cdot\frac{L}{\mathrm{OPT}} .$$
El primer factor es el 2 de la garantía y es idéntico en los dos; el segundo, $L/\mathrm{OPT}\le1$, mide qué tan floja es la cota **en esta entrada**:

| | cota $L$ | $\lvert\text{sol}\rvert=2L$ | $L/\mathrm{OPT}$ | razón $=2L/\mathrm{OPT}$ |
|---|:-:|:-:|:-:|:-:|
| emparejamiento | $\lvert M\rvert=2$ | 4 | $2/3$ | $4/3$ |
| redondeo LP | $\mathrm{LP}=5/2$ | 5 | $5/6$ | $5/3$ |

![Escalera de cotas](fig-06-escalera.png)

*Figura 6. Las dos cotas (azul), el óptimo, lo que cada método paga (el doble de su cota) y la garantía $2\,\mathrm{OPT}=6$. El redondeo, con la cota más alta, termina más arriba.*

**Por qué la cota del LP es mejor en $C_5$.** Dos motivos que se complementan:

1. *Siempre es al menos tan buena.* Para cualquier emparejamiento $M$, $\mathrm{LP}\ge|M|$ (ejercicio 8(a) del Resumen): si $x$ es factible, las aristas de $M$ son disjuntas, así que $\sum_v x_v\ge\sum_{\{u,v\}\in M}(x_u+x_v)\ge|M|$. Aquí $5/2\ge2$.
2. *Aquí la mejora es estricta porque $C_5$ es impar.* Un emparejamiento no puede tocar los 5 vértices (necesitaría $5/2$ aristas), así que $|M|\le2$ mientras que el LP *sí* puede usar el «emparejamiento fraccionario» de ½ en cada arista y llegar a $\tfrac52$.

**La paradoja aparente.** El algoritmo con la cota *peor* devolvió una solución *mejor* en términos absolutos (4 contra 5 vértices). No hay contradicción: la razón de aproximación mide cuánto de la garantía *se usó*, no qué algoritmo es mejor. Con una cota débil, la garantía $2$ del teorema «sobra mucho» en esta entrada; con la cota fuerte, casi no sobra: el único margen que queda es $\mathrm{LP}<\mathrm{OPT}$. Y como los dos son deterministas en $C_5$ (§2 y §4(iii): ni el orden de las aristas ni la elección del simplex cambian nada), estos números no dependen de la suerte.

---

## 7. Extensión: $C_5$ es el primer caso interesante de una familia

El mismo cálculo en los ciclos impares $C_n$ (con las aristas en orden cíclico $(0,1),(1,2),\dots,(n-2,n-1),(0,n-1)$, como en el enunciado). Todo lo siguiente está comprobado con el código en `test_extension_ciclos_impares` para $n=3,5,\dots,13$:

| $n$ | OPT | LP | emparejamiento | razón | redondeo LP | razón |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 3 | 2 | 3/2 | 2 | 1 | 3 | 3/2 |
| **5** | **3** | **5/2** | **4** | **4/3** | **5** | **5/3** |
| 7 | 4 | 7/2 | 6 | 3/2 | 7 | 7/4 |
| 9 | 5 | 9/2 | 8 | 8/5 | 9 | 9/5 |
| 11 | 6 | 11/2 | 10 | 5/3 | 11 | 11/6 |
| 13 | 7 | 13/2 | 12 | 12/7 | 13 | 13/7 |

Fórmulas: $\mathrm{OPT}=\frac{n+1}2$, $\mathrm{LP}=\frac n2$, el emparejamiento devuelve $n-1$ vértices y el redondeo devuelve $n$. Los dos cocientes tienden a $2$ cuando $n\to\infty$:
$$\frac{2(n-1)}{n+1}\;\longrightarrow\;2,\qquad \frac{2n}{n+1}\;\longrightarrow\;2 .$$

![Razones en ciclos impares](fig-07-ciclos-impares.png)

*Figura 7. En todo ciclo impar el redondeo paga exactamente un vértice más que el emparejamiento; $C_5$ (círculo) es el caso del ejercicio.*

Es decir: **la garantía 2 de los dos teoremas no se puede mejorar con estas dos demostraciones**: los ciclos impares largos las llevan tan cerca de 2 como se quiera. (Dos cuidados: la fórmula del emparejamiento es para el orden cíclico —con otros órdenes puede salir un emparejamiento maximal más chico en $C_n$ con $n\ge 9$ —en $C_9$ salen cubrimientos de 6 y de 8 vértices según el orden—, aunque no en $C_5$ ni en $C_7$, §2—, y el redondeo del LP no depende del orden porque el óptimo del LP de un ciclo impar también es el único punto $(\tfrac12,\dots,\tfrac12)$, por el mismo argumento de la §4(iii).)

---

## 8. Casos de prueba

`python3 test_ejercicio_01.py` corre 27 pruebas, todas con aserciones exactas (fracciones, no flotantes). Cada una respalda una frase de este documento:

| Prueba | Qué respalda |
|---|---|
| `test_entrada_es_c5`, `test_optimo_es_3` | la entrada y §1: $\mathrm{OPT}=3$; ningún par de vértices cubre (conteo $2\cdot2<5$) |
| `test_a_resultado_exacto`, `test_a_paso_a_paso` | §2: $C=\{0,1,2,3\}$, $M=[(0,1),(2,3)]$ y la tabla paso a paso |
| `test_a_emparejamiento_es_maximal` | §2: $M$ es emparejamiento y es maximal |
| `test_a_en_c5_todo_orden_da_4` | §2: las 120 permutaciones de aristas dan $(|C|,|M|)=(4,2)$ |
| `test_a_garantia_teorema_2` | §2: $|M|\le\mathrm{OPT}$ y $|C|\le2\,\mathrm{OPT}$ |
| `test_b_k2_no_con_7_nodos`, `test_b_k3_si_con_5_nodos` | §3: nodos y respuestas de los dos árboles |
| `test_b_arbol_k2_forma`, `test_b_arbol_k3_encuentra_013` | §3: las tablas de las trazas (caminos, aristas restantes, cover $\{0,1,3\}$) |
| `test_b_coincide_con_fuerza_bruta_todo_k` | §3: `cover_k` = fuerza bruta para $k=0..6$ |
| `test_b_traza_propia_igual_a_la_del_libro` | §3: `cover_k_traza` ≡ `cover_k` (600 grafos al azar + $C_5$) |
| `test_c_valor_y_punto` | §4: simplex del libro da $5/2$ en $(\frac12,\dots,\frac12)$ |
| `test_c_certificado_dual_por_inspeccion` | §4(ii): cada vértice en 2 aristas; $y_e=\frac12$ dual-factible, valor $5/2$ |
| `test_c_enumeracion_de_vertices_del_poliedro` | §4: 12 vértices, 11 enteros y 1 fraccionario, único óptimo |
| `test_c_unicidad_del_optimo_por_muestreo` | §4(iii): 100 000 puntos, ninguno por debajo, solo uno en $5/2$ |
| `test_c_redondeo`, `test_c_redondeo_independiente_del_orden` | §4: redondeo $=V$, $|C|=2\,\mathrm{LP}$, sin dependencia del orden |
| `test_c_si_se_redondeara_con_estricto_se_rompe` | §4: con «$>\frac12$» el resultado es $\varnothing$ |
| `test_c_lp_menor_igual_opt_y_cota_del_emparejamiento` | §4 y §6: $2\le\frac52\le3$ y $\lceil\frac52\rceil=3$ |
| `test_d_independiente_maximo` | §5: $\alpha=2$, los 5 máximos, y $V-\{0,1,3\}=\{2,4\}$ |
| `test_d_lema5_en_las_dos_direcciones_c5` | §5: lema 5 sobre los 32 subconjuntos |
| `test_d_biyeccion_cubrimientos_minimos_independientes_maximos` | §5: 5 mínimos ↔ 5 máximos, $\tau+\alpha=5$ |
| `test_d_tres_vertices_siempre_tienen_arista` | §5: $\alpha\le2$ (los 10 tríos tienen arista) |
| `test_tabla_de_razones` | §6: las cuatro razones y las igualdades $2|M|/\mathrm{OPT}$, $2\,\mathrm{LP}/\mathrm{OPT}$ |
| `test_extension_ciclos_impares` | §7: la tabla para $n=3..13$ |

---

## 9. Errores que este ejercicio invita a cometer

1. **Decir que `cover_k` con $k=3$ visita 15 nodos.** $2^{k+1}-1$ es un *techo*; con $k=3$ y respuesta sí se visitan 5 (§3).
2. **Dibujar el árbol de $k=2$ con menos de 7 nodos** «porque ya se ve que no». El algoritmo no lo sabe: explora las cuatro hojas.
3. **Redondear el LP con $>\tfrac12$** y quedarse con el conjunto vacío (§4).
4. **Dar $\mathrm{LP}=3$** (el óptimo entero) por no reconocer el vértice fraccionario del poliedro. El LP de un ciclo impar es estrictamente menor que su óptimo entero.
5. **Tomar el complemento del cubrimiento del emparejamiento** y llamarlo «independiente máximo»: sale $\{4\}$ y no es máximo (§5).
6. **Decir que el emparejamiento «es peor» que el redondeo** porque «queda más lejos del óptimo»: es al revés en este grafo (4 contra 5). Lo que está más cerca de la garantía es el redondeo (§6).
