# Ejercicio 2 — Una fórmula, tres reducciones

> **Enunciado** (Resumen de la Parte III, ejercicios, #2, *traza*; capítulos 17, 18, 19).
> Sea $\varphi=(x_1\lor x_2\lor\lnot x_3)\land(\lnot x_1\lor x_2\lor x_3)$. Construye las tres instancias: el grafo de conjunto independiente del capítulo 18, §2, el grafo de 3-coloración del capítulo 18, §8, y la tabla de suma de subconjuntos del capítulo 19, §8. Da el tamaño de cada una. Para la asignación $x_1=x_3=$ falso, $x_2=$ verdadero, escribe la solución que le corresponde en cada instancia: el independiente, el coloreo y el subconjunto con sus holguras. ¿En cuál de las tres instancias hay más de una solución para esa misma asignación?

> **Aviso sobre los ejemplos del libro.** La fórmula de este ejercicio **no es** la del ejemplo del capítulo 19, §8 (que es $(x_1\lor\lnot x_2\lor x_3)\land(\lnot x_1\lor x_2\lor x_3)$), ni la de los ejemplos del capítulo 18. Ningún número de las tablas del libro sirve aquí: todo se recalcula con el código de esta carpeta.

---

## 0. Resumen de resultados

Sea $a^*$ la asignación $x_1=\text{F},\ x_2=\text{V},\ x_3=\text{F}$. Con ella, $\varphi$ se cumple, y las dos cláusulas tienen **dos literales verdaderos** cada una (la 1: $x_2$ y $\lnot x_3$; la 2: $\lnot x_1$ y $x_2$).

| Instancia | Tamaño | Fórmula del libro |
|---|---|---|
| Conjunto independiente (cap. 18, §2) | **6 vértices, 8 aristas**, $k=2$ | $3m$ vértices; $3m$ aristas de triángulo + conflictos; $k=m$ |
| 3-coloración (cap. 18, §8) | **21 vértices, 36 aristas** | $3+2n+6m$ y $3+3n+12m$ |
| Suma de subconjuntos (cap. 19, §8) | **10 números de 5 dígitos**, meta $T=11\,144$ | $2n+2m$ números de $n+m$ dígitos |

| Instancia | Solución que corresponde a $a^*$ | ¿Cuántas hay para $a^*$? |
|---|---|:-:|
| Independiente | $S=\{(0,1),(1,0)\}$, es decir, $x_2$ en la cláusula 1 y $\lnot x_1$ en la 2 | **4** |
| 3-coloración | literales $x_1{=}\text{F},\lnot x_1{=}\text{T},x_2{=}\text{T},\lnot x_2{=}\text{F},x_3{=}\text{F},\lnot x_3{=}\text{T}$ y un coloreo de cada gadget (§3) | **8** (con la paleta nombrada; 48 si se cuentan los colores sin nombre) |
| Suma de subconjuntos | $\{z_1,\,y_2,\,z_3,\,h_1,\,h_2\}$, que suma $10001+1011+110+20+2=11144$ | **1** |

**Respuesta a la pregunta final.** Hay más de una solución para $a^*$ en **dos** de las tres instancias: el conjunto independiente (4) y la 3-coloración (8). En la suma de subconjuntos hay exactamente una. La razón es distinta en cada caso, y se demuestra en la §5: en el independiente sobra *qué literal verdadero se elige* en cada cláusula ($2\cdot2$); en la 3-coloración sobra *cómo se colorean los vértices internos de los gadgets* ($4\cdot2$); en la suma las holguras están hechas de números que son potencias de 2 y por eso no sobra nada.

**Archivos** (en esta misma carpeta): `ejercicio_02.py` (las funciones del libro sin cambiar su lógica, más las nuestras), `test_ejercicio_02.py` (24 casos de prueba, §6), `salida_tests_02.txt` (la última corrida: `24 pruebas, todas pasan`), `figuras_02.py` y las cinco figuras `fig-e2-*.png`. Para reproducir: `python3 test_ejercicio_02.py && python3 figuras_02.py`. Solo hace falta la biblioteca estándar (y `matplotlib` para las figuras).

---

## 1. La fórmula y sus ocho asignaciones

$\varphi$ tiene $n=3$ variables y $m=2$ cláusulas. Con el convenio del libro, $x_i$ es el entero $i$ y $\lnot x_i$ es $-i$: `PHI = [[1, 2, -3], [-1, 2, 3]]`.

Una cláusula de tres literales sobre tres variables **distintas** solo se falsifica con una asignación: la que hace falsos sus tres literales. La cláusula 1 se falsifica únicamente con $x_1=\text{F},x_2=\text{F},x_3=\text{V}$, y la cláusula 2 únicamente con $x_1=\text{V},x_2=\text{F},x_3=\text{F}$. De las 8 asignaciones, 6 cumplen $\varphi$. Aquí $t_j$ es el número de literales verdaderos de la cláusula $j$:

| $x_1x_2x_3$ | $t_1$ | $t_2$ | ¿$\varphi$? |
|:-:|:-:|:-:|:-:|
| FFF | 1 | 1 | sí |
| FFV | 0 | 2 | **no** |
| **FVF** ($a^*$) | **2** | **2** | **sí** |
| FVV | 1 | 3 | sí |
| VFF | 2 | 0 | **no** |
| VFV | 1 | 1 | sí |
| VVF | 3 | 1 | sí |
| VVV | 2 | 2 | sí |

Estos $t_j$ gobiernan dos de las tres instancias: el número de independientes (§2) y qué holguras entran en la suma (§4). Todo lo demás de este documento se compara contra esta tabla.

---

## 2. Conjunto independiente (cap. 18, §2)

### Construcción

Un vértice por **aparición** de literal, $(j,i)$ = la aparición $i$ de la cláusula $j$ (el código del libro numera desde 0, así que la cláusula 1 es $j=0$ y la cláusula 2 es $j=1$):

| Vértice | Literal | | Vértice | Literal |
|:-:|:-:|---|:-:|:-:|
| $(0,0)$ | $x_1$ | | $(1,0)$ | $\lnot x_1$ |
| $(0,1)$ | $x_2$ | | $(1,1)$ | $x_2$ |
| $(0,2)$ | $\lnot x_3$ | | $(1,2)$ | $x_3$ |

* **Aristas de triángulo** (una por par de vértices de la misma cláusula): $(0,0)\!-\!(0,1)$, $(0,0)\!-\!(0,2)$, $(0,1)\!-\!(0,2)$ y $(1,0)\!-\!(1,1)$, $(1,0)\!-\!(1,2)$, $(1,1)\!-\!(1,2)$. Son 6.
* **Aristas de conflicto** (entre cláusulas distintas, si los literales son opuestos): $(0,0)\!-\!(1,0)$ porque $x_1$ y $\lnot x_1$ son opuestos, y $(0,2)\!-\!(1,2)$ porque $\lnot x_3$ y $x_3$ lo son. Son 2. (Las dos apariciones de $x_2$ **no** son adyacentes: son el mismo literal, no opuestos.)
* **Tamaño pedido:** $k=m=2$.

**Tamaño de la instancia: 6 vértices ($=3m$) y 8 aristas ($=3m+2$).**

![Instancia de conjunto independiente](fig-e2-1-independiente.png)

*Figura 1. Arriba, la instancia: triángulos en negro, conflictos en rojo discontinuo. Abajo, las cuatro soluciones que corresponden a $a^*$.*

### La solución para $a^*$

Con $a^*$, los literales verdaderos son $x_2$ y $\lnot x_3$ en la cláusula 1 (vértices $(0,1)$ y $(0,2)$) y $\lnot x_1$ y $x_2$ en la cláusula 2 (vértices $(1,0)$ y $(1,1)$); $x_1$ y $x_3$ son falsos. La construcción del teorema 1 toma **un vértice de literal verdadero por cláusula**. Eligiendo el primero de cada una:

$$S=\{(0,1),\,(1,0)\}\qquad(\text{es decir, } x_2 \text{ en la cláusula 1 y }\lnot x_1\text{ en la cláusula 2}).$$

* **$|S|=2=k$.**
* **$S$ es independiente.** Sus dos vértices están en triángulos distintos, así que no hay arista de triángulo entre ellos; y las únicas aristas de conflicto son $(0,0)\!-\!(1,0)$ y $(0,2)\!-\!(1,2)$, ninguna con sus dos extremos en $S$ (un conflicto une un literal con su opuesto, y $x_2$ y $\lnot x_1$ no lo son).

### Las 4 soluciones de $a^*$

Como cada cláusula tiene dos literales verdaderos, hay $2\cdot 2=4$ maneras de elegir, y las cuatro son independientes (los conflictos unen un literal con su opuesto, y un conjunto formado solo por literales verdaderos bajo $a^*$ no contiene ninguna pareja opuesta):

| Cláusula 1 | Cláusula 2 | $S$ |
|:-:|:-:|---|
| $x_2$ | $\lnot x_1$ | $\{(0,1),(1,0)\}$ |
| $x_2$ | $x_2$ | $\{(0,1),(1,1)\}$ |
| $\lnot x_3$ | $\lnot x_1$ | $\{(0,2),(1,0)\}$ |
| $\lnot x_3$ | $x_2$ | $\{(0,2),(1,1)\}$ |

En general, para una asignación $a$ que cumple $\varphi$ hay $\prod_j t_j(a)$ soluciones de esta forma. La tabla de la §1 da $2\cdot2=4$ para $a^*$.

### Leer la asignación de vuelta

Aplicando la regla del teorema 1 a $S=\{(0,1),(1,0)\}$: $x_2$ verdadera (por $x_2\in S$) y $x_1$ falsa (por $\lnot x_1\in S$); **$x_3$ no aparece en $S$ y «vale cualquier cosa»**. Es decir, la solución $S$ no recuerda toda $a^*$ sino solo una parte, y no hace falta más: con $x_1=\text{F},x_2=\text{V}$ las dos cláusulas se cumplen con $x_3$ valiendo F **o** V (`test_is_lectura_de_vuelta` lo comprueba para todas las soluciones).

Esto marca una diferencia con las otras dos instancias. Hay en total **7** independientes de tamaño 2 ($3\cdot3=9$ pares menos los 2 conflictos), ninguno de tamaño 3 (tres vértices repetirían triángulo), y cada uno sirve a varias asignaciones a la vez:

| $S$ | literales | asignaciones a las que sirve |
|---|---|:-:|
| $\{(0,0),(1,1)\}$ | $x_1,\ x_2$ | VVF, VVV |
| $\{(0,0),(1,2)\}$ | $x_1,\ x_3$ | VFV, VVV |
| $\{(0,1),(1,0)\}$ | $x_2,\ \lnot x_1$ | FVF, FVV |
| $\{(0,1),(1,1)\}$ | $x_2,\ x_2$ | FVF, FVV, VVF, VVV |
| $\{(0,1),(1,2)\}$ | $x_2,\ x_3$ | FVV, VVV |
| $\{(0,2),(1,0)\}$ | $\lnot x_3,\ \lnot x_1$ | FFF, FVF |
| $\{(0,2),(1,1)\}$ | $\lnot x_3,\ x_2$ | FVF, VVF |

La suma de la última columna es $2+2+2+4+2+2+2=16$, igual que $\sum_a\prod_j t_j(a)=1+4+3+1+3+4=16$ sobre las 6 asignaciones que cumplen: el mismo número de parejas (asignación, solución) contado por los dos lados (`test_is_doble_conteo`). Y la unión de las asignaciones servidas son exactamente las 6 que cumplen $\varphi$: el teorema 1 en las dos direcciones, comprobado en este ejemplo.

---

## 3. 3-coloración (cap. 18, §7–§8)

### Construcción

Tres partes, con los vértices $T,F,B$ de la paleta:

1. **Paleta:** el triángulo $T,F,B$. Aristas: $T\!-\!F$, $F\!-\!B$, $T\!-\!B$. **3 aristas.**
2. **Variables:** para cada $x_i$, $i=1,2,3$ (las tres aparecen en $\varphi$), los vértices $x_i$ y $\lnot x_i$ con las aristas $x_i\!-\!\lnot x_i$, $x_i\!-\!B$, $\lnot x_i\!-\!B$. **6 vértices y $3\cdot3=9$ aristas.**
3. **Cláusulas:** un gadget por cláusula, con 6 vértices internos $p_1,q_1,r_1,p_2,q_2,r_2$ y 12 aristas. Sus entradas $(a,b,c)$ son los vértices de los tres literales de la cláusula:

| Aristas del gadget (12) | Qué son |
|---|---|
| $p_1\!-\!q_1,\ q_1\!-\!r_1,\ p_1\!-\!r_1$ | el primer triángulo, un «O» de dos entradas |
| $p_1\!-\!a,\ q_1\!-\!b$ | sus entradas |
| $p_2\!-\!q_2,\ q_2\!-\!r_2,\ p_2\!-\!r_2$ | el segundo triángulo, otro «O» |
| $p_2\!-\!r_1,\ q_2\!-\!c$ | sus entradas: la salida del primero y la tercera |
| $r_2\!-\!F,\ r_2\!-\!B$ | fuerzan $r_2=T$ |

Con las entradas de $\varphi$: en la cláusula 1, $(a,b,c)=(x_1,x_2,\lnot x_3)$; en la cláusula 2, $(a,b,c)=(\lnot x_1,x_2,x_3)$.

**Tamaño de la instancia:** vértices $=3+2n+6m=3+6+12=\mathbf{21}$ (3 de paleta, 6 literales, 12 internos); aristas $=3+3n+12m=3+9+24=\mathbf{36}$ (3 + 9 + 12 + 12). `test_col_tamano` cuenta los vértices y las aristas distintas de la instancia que construye `a_coloracion` y confirma 21 y 36.

### La solución para $a^*$

**Los colores tienen nombre.** El triángulo de la paleta pinta $T,F,B$ con tres colores distintos, y esos colores *significan* verdadero, falso y base. Un literal verdadero lleva el color de $T$ y uno falso el de $F$. Para $a^*$:

| Vértice | $x_1$ | $\lnot x_1$ | $x_2$ | $\lnot x_2$ | $x_3$ | $\lnot x_3$ |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Color | F | T | T | F | F | T |

Las aristas de la paleta y de los triángulos de variable quedan bien: en cada $x_i,\lnot x_i,B$ hay un T, un F y el color de $B$.

**Los gadgets.** Con los literales fijos, solo quedan por colorear los 6 vértices internos de cada gadget. Los coloreos posibles se deducen a mano con los lemas 4 y 5 del libro:

* **Cláusula 1, $(a,b,c)=(\text{F},\text{T},\text{T})$.** El vértice $r_2$ es vecino de $F$ y de $B$, así que $r_2=T$; entonces $\{p_2,q_2\}=\{F,B\}$. En el primer triángulo, $p_1\ne a=F$ y $q_1\ne b=T$ dejan tres ternas $(p_1,q_1,r_1)$: $(T,F,B)$, $(T,B,F)$ y $(B,F,T)$, es decir, $r_1\in\{B,F,T\}$. El segundo triángulo exige además $p_2\ne r_1$ (y $q_2\ne c=T$ ya se cumple):
  * $r_1=B$: $p_2=F$, $q_2=B$ (1 manera);
  * $r_1=F$: $p_2=B$, $q_2=F$ (1 manera);
  * $r_1=T$: $p_2$ y $q_2$ en cualquier orden (2 maneras).

  Total: **4 coloreos.**
* **Cláusula 2, $(a,b,c)=(\text{T},\text{T},\text{F})$.** Como $p_1\ne a=T$ y $q_1\ne b=T$, ninguno de $p_1,q_1$ es $T$, y entonces $r_1=T$ y $\{p_1,q_1\}=\{F,B\}$: 2 órdenes. Otra vez $r_2=T$ y $\{p_2,q_2\}=\{F,B\}$; la condición $q_2\ne c=F$ obliga $q_2=B$ y $p_2=F$ (y $p_2\ne r_1=T$ se cumple). Total: **2 coloreos.**

![Los 6 coloreos de gadget](fig-e2-3-gadgets.png)

*Figura 2. Los 4 + 2 coloreos de los gadgets. Azul: color de $T$; naranja: color de $F$; gris: color de $B$.*

La enumeración por computador de los $3^6=729$ coloreos internos de cada cláusula da exactamente 4 y 2, con las mismas ternas (`test_col_cuantos_coloreos_por_clausula`). Un coloreo completo de la instancia es una elección de uno de los 4 y uno de los 2, y no chocan entre sí: **un vértice interno solo es vecino de internos de su propio gadget, de literales y de $F$ y $B$** (el argumento del teorema 6). Por eso son **$4\cdot2=8$ coloreos**.

Tomando el primero de cada lista (es el que dibuja la figura 3):

| | $p_1$ | $q_1$ | $r_1$ | $p_2$ | $q_2$ | $r_2$ |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Gadget de la cláusula 1 | T | F | B | F | B | T |
| Gadget de la cláusula 2 | F | B | T | F | B | T |

![Instancia de 3-coloración](fig-e2-2-coloracion.png)

*Figura 3. La instancia completa, 21 vértices y 36 aristas, con ese coloreo. Gris claro: aristas de literal a $B$ y de $r_2$ a $F$ y $B$. Violeta y verde azulado: las tres entradas $a,b,c$ de cada gadget (las curvas pasan por detrás de algunos vértices solo por el dibujo).*

**Comprobación de las 36 aristas** (colores T/F/B):

* Paleta (3): $T,F,B$ distintos. ✓
* Variables (9): en cada $x_i,\lnot x_i,B$ hay un par $\{T,F\}$ y la base. ✓
* Gadget 1, con $a=x_1=F$, $b=x_2=T$, $c=\lnot x_3=T$: $p_1q_1=\mathrm{T}\!\neq\!\mathrm{F}$, $q_1r_1=\mathrm{F}\!\neq\!\mathrm{B}$, $p_1r_1=\mathrm{T}\!\neq\!\mathrm{B}$, $p_1a=\mathrm{T}\!\neq\!\mathrm{F}$, $q_1b=\mathrm{F}\!\neq\!\mathrm{T}$, $p_2q_2=\mathrm{F}\!\neq\!\mathrm{B}$, $q_2r_2=\mathrm{B}\!\neq\!\mathrm{T}$, $p_2r_2=\mathrm{F}\!\neq\!\mathrm{T}$, $p_2r_1=\mathrm{F}\!\neq\!\mathrm{B}$, $q_2c=\mathrm{B}\!\neq\!\mathrm{T}$, $r_2F=\mathrm{T}\!\neq\!\mathrm{F}$, $r_2B=\mathrm{T}\!\neq\!\mathrm{B}$. ✓
* Gadget 2, con $a=\lnot x_1=T$, $b=x_2=T$, $c=x_3=F$: $p_1q_1=\mathrm{F}\!\neq\!\mathrm{B}$, $q_1r_1=\mathrm{B}\!\neq\!\mathrm{T}$, $p_1r_1=\mathrm{F}\!\neq\!\mathrm{T}$, $p_1a=\mathrm{F}\!\neq\!\mathrm{T}$, $q_1b=\mathrm{B}\!\neq\!\mathrm{T}$, $p_2q_2=\mathrm{F}\!\neq\!\mathrm{B}$, $q_2r_2=\mathrm{B}\!\neq\!\mathrm{T}$, $p_2r_2=\mathrm{F}\!\neq\!\mathrm{T}$, $p_2r_1=\mathrm{F}\!\neq\!\mathrm{T}$, $q_2c=\mathrm{B}\!\neq\!\mathrm{F}$, $r_2F=\mathrm{T}\!\neq\!\mathrm{F}$, $r_2B=\mathrm{T}\!\neq\!\mathrm{B}$. ✓

`test_col_soluciones_de_a_star` verifica los 8 coloreos arista por arista, que cada uno usa los tres colores y que cada uno se lee como $a^*$.

### Leer la asignación de vuelta
$x_i$ es verdadera si su vértice lleva el color de $T$: $x_1=\text{F}$, $x_2=\text{V}$, $x_3=\text{F}$. A diferencia del independiente, **cada coloreo determina la asignación completa**: todos los literales son T o F.

### Cuántos coloreos admite un gadget, por patrón de entradas

Contados por enumeración sobre los 8 patrones $(a,b,c)$ de colores en $\{T,F\}$:

| $(a,b,c)$ | TTT | TTF | TFT | TFF | FTT | FTF | FFT | FFF |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| coloreos internos | 4 | 2 | 4 | 2 | 4 | 2 | 2 | **0** |

Solo $F,F,F$ no tiene coloreo, que es el lema 5. Para las asignaciones de la §1 se obtiene, como producto de las dos cláusulas: FFF: $2\cdot2=4$; FVF: $4\cdot2=8$; FVV: $2\cdot4=8$; VFV: $2\cdot2=4$; VVF: $4\cdot2=8$; VVV: $2\cdot4=8$; y 0 para FFV y VFF. **Total: 40** coloreos con la paleta nombrada, y $6\cdot40=240$ sin nombrar. Una vuelta atrás genérica, que no sabe nada de gadgets, cuenta 8 para $a^*$, 40 en total con la paleta fija y 240 sin fijar nada (`test_col_conteo_independiente_de_la_reduccion`).

---

## 4. Suma de subconjuntos (cap. 19, §8–§9)

### Construcción

Cinco columnas: $x_1,x_2,x_3,C_1,C_2$ (una por variable y una por cláusula). Los números:

* $y_i$ (para el literal $x_i$) y $z_i$ (para $\lnot x_i$): un 1 en la columna de $x_i$, y un 1 en la columna de cada cláusula donde ese literal aparece.
* Dos holguras por cláusula: $g_j$ con un 1 y $h_j$ con un 2 en la columna $C_j$.
* Meta: $1$ en cada columna de variable y $4$ en cada columna de cláusula, es decir, **$T=11144$**.

Los literales de $\varphi$: $x_1\in C_1$, $x_2\in C_1,C_2$, $\lnot x_3\in C_1$ (cláusula 1); $\lnot x_1\in C_2$, $x_3\in C_2$ (cláusula 2). Luego:

| Número | $x_1$ | $x_2$ | $x_3$ | $C_1$ | $C_2$ | Valor |
|:-:|:-:|:-:|:-:|:-:|:-:|--:|
| $y_1$ | 1 | 0 | 0 | 1 | 0 | 10010 |
| $z_1$ | 1 | 0 | 0 | 0 | 1 | 10001 |
| $y_2$ | 0 | 1 | 0 | 1 | 1 | 1011 |
| $z_2$ | 0 | 1 | 0 | 0 | 0 | 1000 |
| $y_3$ | 0 | 0 | 1 | 0 | 1 | 101 |
| $z_3$ | 0 | 0 | 1 | 1 | 0 | 110 |
| $g_1$ | 0 | 0 | 0 | 1 | 0 | 10 |
| $h_1$ | 0 | 0 | 0 | 2 | 0 | 20 |
| $g_2$ | 0 | 0 | 0 | 0 | 1 | 1 |
| $h_2$ | 0 | 0 | 0 | 0 | 2 | 2 |
| **Meta $T$** | **1** | **1** | **1** | **4** | **4** | **11144** |

**Tamaño de la instancia:** $2n+2m=10$ números de $n+m=5$ dígitos decimales, más la meta de 5 dígitos. En binario, todos caben en 14 bits (el mayor, 10010, es menor que $2^{14}$).

**No hay acarreos.** Sumando todas las filas, las columnas valen $[2,2,2,6,6]$ (la columna $C_1$: tres 1 de literales más $1+2$ de holguras $=6$). El máximo posible por columna es 6, menor que 10, así que la suma de cualquier subconjunto es columna por columna. `test_suma_sin_acarreos` lo comprueba en los 1024 subconjuntos: *suma $T$* equivale exactamente a *cada columna suma su dígito de $T$*.

![Tabla de suma de subconjuntos](fig-e2-4-tabla-suma.png)

*Figura 4. La tabla y, en verde, el subconjunto de $a^*$.*

### La solución para $a^*$

* **Variables:** $x_1=\text{F}\Rightarrow z_1$; $x_2=\text{V}\Rightarrow y_2$; $x_3=\text{F}\Rightarrow z_3$. Cada columna de variable suma 1. ✓
* **Cláusulas:** la columna $C_1$ recibe 0 de $z_1$, 1 de $y_2$ y 1 de $z_3$: $t_1=2$. La columna $C_2$ recibe 1 de $z_1$, 1 de $y_2$ y 0 de $z_3$: $t_2=2$.
* **Holguras:** hay que completar $4-t_j=2$ en cada columna de cláusula. Con $t_j=2$, $4-t_j=2$, que en binario es $10_2$: el bit 1 (el que vale 1) está apagado y el bit 2 (el que vale 2) encendido. Entra **solo $h_j$**, no $g_j$. Entran $h_1$ y $h_2$.

$$\boxed{\{z_1,\ y_2,\ z_3,\ h_1,\ h_2\}}\qquad 10001+1011+110+20+2=11144=T .$$

Por columnas: $x_1$: 1; $x_2$: 1; $x_3$: 1; $C_1$: $0+1+1+2=4$; $C_2$: $1+1+0+2=4$. ✓

### Leer la asignación de vuelta
$x_i$ es verdadera si entró $y_i$: entró $y_2$ y entraron $z_1,z_3$, así que $a^*$ completa.

### Por qué es la única solución para $a^*$

1. Cada columna de variable tiene meta 1 y solo dos números con un 1 en ella ($y_i$ y $z_i$): entra **exactamente uno**, y la asignación dice cuál.
2. En la columna de la cláusula $j$, lo que aportan los literales ya es $t_j$ (determinado por la asignación). Falta $4-t_j$, que sale de las holguras, es decir, de un subconjunto de $\{1,2\}$. Los cuatro subconjuntos de $\{1,2\}$ suman $0,1,2,3$, **todos distintos**, así que cada valor de $\{0,1,2,3\}$ se obtiene de **una sola** manera. Como $t_j\in\{1,2,3\}$, $4-t_j\in\{1,2,3\}$, y hay exactamente un subconjunto que lo logra.

Las dos partes juntas dan **un subconjunto por asignación que cumple**, y ninguno si la asignación falla (con $t_j=0$ se necesitaría 4, y las holguras suman a lo sumo 3).

Las 6 soluciones (`test_suma_exactamente_una_solucion_por_asignacion`, por fuerza bruta sobre los $2^{10}$ subconjuntos): cada asignación que cumple tiene la suya.

| Asignación | $t_1,t_2$ | Subconjunto que suma 11144 |
|:-:|:-:|---|
| FFF | 1, 1 | $z_1,z_2,z_3,\ g_1,h_1,\ g_2,h_2$ |
| **FVF** ($a^*$) | **2, 2** | $z_1,\,y_2,\,z_3,\ h_1,\ h_2$ |
| FVV | 1, 3 | $z_1,y_2,y_3,\ g_1,h_1,\ g_2$ |
| VFV | 1, 1 | $y_1,z_2,y_3,\ g_1,h_1,\ g_2,h_2$ |
| VVF | 3, 1 | $y_1,y_2,z_3,\ g_1,\ g_2,h_2$ |
| VVV | 2, 2 | $y_1,y_2,y_3,\ h_1,\ h_2$ |

Y `cuenta_subconjuntos` (el contador por mitades del libro) da 6, el mismo número que las asignaciones que cumplen.

---

## 5. ¿En cuál de las tres instancias hay más de una solución para la misma asignación?

![Multiplicidad por asignación](fig-e2-5-multiplicidad.png)

*Figura 5. Para cada una de las 8 asignaciones, cuántas soluciones tiene cada instancia.*

| Asignación | $t_1,t_2$ | independientes ($\prod t_j$) | coloreos (paleta nombrada) | subconjuntos |
|:-:|:-:|:-:|:-:|:-:|
| FFF | 1, 1 | 1 | 4 | 1 |
| FFV | 0, 2 | 0 | 0 | 0 |
| **FVF** ($a^*$) | **2, 2** | **4** | **8** | **1** |
| FVV | 1, 3 | 3 | 8 | 1 |
| VFF | 2, 0 | 0 | 0 | 0 |
| VFV | 1, 1 | 1 | 4 | 1 |
| VVF | 3, 1 | 3 | 8 | 1 |
| VVV | 2, 2 | 4 | 8 | 1 |
| **Total** | | | **40** | **6** |

`test_comparacion_todas_las_asignaciones` fija esta tabla entera con aserciones exactas.

**Lo común:** en las tres instancias hay solución para $a$ **si y solo si** $a$ cumple $\varphi$ (columnas con ceros exactamente en FFV y VFF): es la corrección de las tres reducciones, vista asignación por asignación.

**Lo que las separa:**

* **Conjunto independiente: $\prod_j t_j$ soluciones** (4 para $a^*$). Los vértices son *apariciones* de literales, y una cláusula con dos literales verdaderos tiene dos testigos distintos, cada uno igual de bueno. El independiente solo pide un testigo por cláusula, no le importa cuál.
* **3-coloración: de 4 a 8 en las asignaciones que cumplen** (8 para $a^*$). Aquí el literal sí tiene su propio vértice y la asignación fija los colores de todos los literales y de la paleta; lo que sobra es la libertad *interna* de cada gadget, donde el gadget solo está obligado a que $r_2=T$. Por ejemplo, para la entrada $(\text{F},\text{T},\text{T})$ el primer «O» puede devolver $r_1\in\{B,F,T\}$ y todos sirven. Si además no se fijan los nombres de los colores, cada coloreo tiene $3!=6$ versiones renombradas: $8\cdot6=48$ coloreos para $a^*$.
* **Suma de subconjuntos: exactamente 1** para cada asignación que cumple. Las holguras $\{1,2\}$ son potencias de 2 (una representación binaria), y la representación binaria es única. Es la única de las tres instancias cuyo gadget (las holguras) **no tiene libertad**: la reducción es *parsimoniosa*, lo que el libro comprueba contando (6 y 6 en su ejemplo) y deja como ejercicio 5. Aquí se prueba en la §4 y se verifica por fuerza bruta.

**Respuesta:** el independiente (4) y la 3-coloración (8) tienen más de una solución para $a^*$; la suma de subconjuntos tiene exactamente una.

> **Observación.** Este es un hecho sobre las *reducciones*, no sobre 3-SAT: como todas son reducciones de Karp, solo prometen «la instancia tiene solución si y solo si la fórmula es satisfacible». Que además el número de soluciones se conserve (como en la suma) es una propiedad extra, que las otras dos construcciones no tienen. Por eso, para *contar* soluciones de $\varphi$, solo la reducción a suma sirve tal cual.

---

## 6. Casos de prueba

`python3 test_ejercicio_02.py` corre 24 pruebas. Cada una respalda una afirmación de este documento y todos los conteos se hacen con métodos que **no pasan por la reducción** (fuerza bruta, enumeración de subconjuntos, vuelta atrás genérica):

| Prueba | Qué respalda |
|---|---|
| `test_formula_seis_asignaciones_la_cumplen`, `test_formula_la_asignacion_del_enunciado` | §1: 6 de 8, solo fallan FFV y VFF; $t=(2,2)$ para $a^*$ |
| `test_is_tamano` | §2: 6 vértices, 8 aristas (6 + 2 conflictos exactos), $k=2$ |
| `test_is_el_maximo_es_2_y_hay_siete` | §2: no hay independientes de tamaño 3; hay 7 de tamaño 2 |
| `test_is_soluciones_de_a_star` | §2: las 4 soluciones, todas independientes de tamaño 2 |
| `test_is_lectura_de_vuelta` | §2: $x_3$ no forzado; cualquier completado cumple $\varphi$ |
| `test_is_doble_conteo` | §2: $\sum_a\prod t_j=\sum_S\lvert\text{asignaciones servidas}\rvert=16$ |
| `test_col_tamano` | §3: 21 vértices, 36 aristas, sin repetidas |
| `test_col_literales_de_a_star` | §3: colores de los 6 literales |
| `test_col_cuantos_coloreos_por_clausula` | §3: 4 y 2; los valores de $r_1$ y $r_2$ de la deducción a mano |
| `test_col_soluciones_de_a_star` | §3: los 8 coloreos son propios, usan 3 colores y se leen como $a^*$ |
| `test_col_conteo_independiente_de_la_reduccion` | §3: 8, 40 y 240 con una vuelta atrás genérica |
| `test_col_asignaciones_sin_coloreo` | §3, §5: hay coloreo si y solo si $a$ cumple $\varphi$ |
| `test_col_el_decisor_del_libro` | §3: `tres_colorear` devuelve un coloreo propio que se lee como asignación que cumple |
| `test_suma_tamano_y_numeros` | §4: 10 números de 5 dígitos, la tabla completa y $T=11144$ |
| `test_suma_sin_acarreos` | §4: columnas $[2,2,2,6,6]$, y «suma $T$» $\Leftrightarrow$ «columnas $=$ dígitos de $T$» en los 1024 subconjuntos |
| `test_suma_solucion_de_a_star` | §4: $\{z_1,y_2,z_3,h_1,h_2\}$, columnas $[1,1,1,4,4]$, suma $11144$ |
| `test_suma_exactamente_una_solucion_por_asignacion` | §4: 6 subconjuntos, uno por asignación que cumple |
| `test_suma_las_holguras_son_unicas` | §4: las sumas de subconjuntos de $\{1,2\}$ son $0,1,2,3$, todas distintas |
| `test_comparacion_a_star`, `test_comparacion_todas_las_asignaciones` | §5: $(4,8,1)$ y la tabla de 8 filas completa |
| `test_bateria_las_tres_reducciones_son_correctas` | 180 fórmulas (120 al azar y 60 construidas para tener entre 0 y 4 asignaciones que cumplen, con insatisfacibles incluidas): las tres reducciones dicen sí si y solo si la fórmula es satisfacible, el coloreo se lee como asignación que cumple y la suma tiene tantos subconjuntos como asignaciones |
| `test_bateria_la_insatisfacible_clasica` | las 8 combinaciones de signos: 0 asignaciones, sin independiente de tamaño 8, no 3-coloreable, 0 subconjuntos |
| `test_bateria_conteo_de_coloreos_generico_vs_gadgets` | 25 fórmulas: el contador genérico coincide con el producto por cláusula |

---

## 7. Errores que este ejercicio invita a cometer

1. **Copiar la tabla del libro.** El ejemplo del capítulo 19, §8 es otra fórmula ($\lnot x_2$ en la primera cláusula). Con la de este ejercicio, $y_1=10010$, $z_1=10001$, $z_2=1000$, $z_3=110$... Los dígitos de $C_1$ cambian respecto del ejemplo.
2. **Poner dos holguras en una cláusula con dos literales verdaderos.** Con $t_j=2$ falta $4-2=2$, que es solo $h_j$; $g_j$ y $h_j$ juntas suman 3 y dejarían la columna en 5.
3. **Olvidar una variable en la 3-coloración.** Las tres variables aparecen en $\varphi$, así que hay tres triángulos de variable: $3+6+12=21$, no menos.
4. **Decir que el independiente de $a^*$ es único.** Hay 4: cada cláusula tiene dos literales verdaderos, y los 2 conflictos unen solo parejas opuestas.
5. **Pensar que el independiente «lee» toda la asignación.** $S=\{(0,1),(1,0)\}$ no menciona $x_3$: «vale cualquier cosa» (§2).
6. **Contar 8 coloreos sin avisar de que la paleta está nombrada.** Sin nombrar los colores son $8\cdot3!=48$ (§3 y §5).
7. **Creer que la 3-coloración tiene un solo coloreo por asignación porque «el gadget calcula el O».** El libro avisa que no lo calcula: con entradas $T$ y $F$ la salida puede ser $T$, $F$ o $B$. Ese margen es el origen de la multiplicidad.
