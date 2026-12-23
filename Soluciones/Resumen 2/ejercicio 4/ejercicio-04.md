# Ejercicio 4 · Intervalos: independencia, golosos y programación dinámica

**[demostración]** · capítulos 9 (ejercicio 6), 10 (§3, §5, §6) y 11 (§4, §11) · Resumen de la Parte II

> Hay $n$ intervalos $[s_i, f_i)$, y llamamos independiente a un conjunto de intervalos que no se solapan dos a dos.
> (a) Demuestra que es un sistema de independencia y que no es un matroide.
> (b) El ejercicio 6 del capítulo 9 demuestra que tomar el que termina primero da la mayor cantidad de intervalos. ¿Por qué eso no contradice el Teorema 2 del capítulo 10?
> (c) Ahora cada intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso falla y otra donde falla el que termina primero.
> (d) Resuelve el caso con pesos con una programación dinámica: di el estado, la recurrencia, demuestra el principio de optimalidad para ese estado como en el capítulo 11, §4, y da el costo.

Todo lo que se afirma abajo está ejecutado: la lógica está en [`ejercicio_04.py`](ejercicio_04.py), las figuras las dibuja [`ejercicio_04_figuras.py`](ejercicio_04_figuras.py) y los 30 casos de prueba están en [`test_ejercicio_04.py`](test_ejercicio_04.py).

## Respuestas

| parte | respuesta |
|---|---|
| (a) | $\emptyset$ es independiente y todo subconjunto de un independiente lo es, porque la condición es sobre pares. **No es un matroide**: con $x = [2,8)$, $y = [0,4)$, $z = [5,10)$, el conjunto $A = \{x\}$ y $B = \{y, z\}$ rompen (I3). Tres intervalos son el mínimo, y la familia es un matroide **exactamente** cuando ningún intervalo solapa a dos que son disjuntos entre sí. |
| (b) | El Teorema 2 dice que **existe** un peso donde el goloso por peso falla, y esos pesos ($a+2$, $a+1$, $0$) no son constantes. Además, el que termina primero no ordena por el peso que maximiza: ordena por el fin y maximiza la cantidad. Con $w \equiv 1$ el goloso del capítulo 10 depende del desempate (en la instancia anterior, 2 de los 6 órdenes fallan) y el orden por fin es uno de los buenos. |
| (c) | **Por peso falla:** $x = [2,8)$ de peso 3, $y = [0,4)$ y $z = [5,10)$ de peso 2: da 3 y el óptimo es 4. **Termina primero falla:** $[0,4)$ de peso 1 y $[2,6)$ de peso 5: da 1 y el óptimo es 5. Con tres intervalos las dos no pueden fallar a la vez; con cuatro sí. Ninguna tiene cota: pierden un factor $2/k$ y $1/M$. |
| (d) | Estado: $\mathrm{opt}(j)$, el mejor peso con los primeros $j$ intervalos **en orden de fin**. Recurrencia: $\mathrm{opt}(j) = \max\bigl(\mathrm{opt}(j-1),\ w_j + \mathrm{opt}(p(j))\bigr)$, con $p(j)$ la cantidad de intervalos que terminan en $s_j$ o antes. Costo: $O(n \log n)$ de tiempo y $O(n)$ de espacio, medido en $\approx 2\,n \log_2 n$ operaciones. |

---

## 0. Convenciones

Un intervalo es $[s_i, f_i)$ con $s_i < f_i$. Dos elementos **distintos** $i \ne j$ se solapan si los intervalos tienen algún punto en común. Como $[s, f) \cap [s', f') = [\max(s, s'),\ \min(f, f'))$, eso ocurre si y solo si $\max(s_i, s_j) < \min(f_i, f_j)$, es decir,

$$\text{$i$ y $j$ se solapan} \iff s_i < f_j \ \text{ y } \ s_j < f_i,$$

porque las otras dos desigualdades, $s_i < f_i$ y $s_j < f_j$, ya valen. En particular $[0, 2)$ y $[2, 4)$ **no** se solapan: el extremo derecho no pertenece al intervalo. Si se permitiera $s_i = f_i$ (un intervalo vacío) la fórmula dejaría de ser la intersección de conjuntos; por eso se supone $s_i < f_i$. Dos intervalos iguales como conjuntos son dos elementos distintos y, como no son vacíos, se solapan.

Una instancia con $n$ intervalos tiene por elementos los índices $1, \dots, n$. Un conjunto de elementos es **independiente** si no contiene dos que se solapen. El oráculo `es_independiente` revisa los pares: es el oráculo *exacto* que pide el capítulo 10, §12, y `test_solape_semiabierto_es_interseccion_de_conjuntos` y `test_oraculo_exacto` lo comparan con la definición por conjuntos de puntos.

## 1. (a) Sistema de independencia, y no matroide

### 1.1 Es un sistema de independencia

Sea $\mathcal I$ la familia de los conjuntos independientes. Hay que ver (I1) y (I2) del capítulo 10, §3.

- **(I1)** $\emptyset \in \mathcal I$: no tiene pares, así que ningún par se solapa.
- **(I2) Herencia.** Si $B \in \mathcal I$ y $A \subseteq B$, todo par de elementos de $A$ es un par de elementos de $B$, y ninguno se solapa. Entonces $A \in \mathcal I$. $\blacksquare$

La condición "ningún par se solapa" habla de pares y no de cuántos elementos hay, y eso es lo que hace trivial la herencia (`test_a_es_sistema_de_independencia`, 500 instancias al azar de hasta 10 intervalos, contra la familia construida desde cero).

### 1.2 No es un matroide

Sea la instancia de tres intervalos

$$x = [2, 8), \qquad y = [0, 4), \qquad z = [5, 10).$$

$x$ se solapa con $y$ (comparten $[2, 4)$) y con $z$ (comparten $[5, 8)$), pero $y$ y $z$ son disjuntos: hay un hueco en $[4, 5)$ y $x$ lo cubre. Los independientes son

$$\emptyset,\quad \{x\},\quad \{y\},\quad \{z\},\quad \{y, z\}.$$

Tomamos $A = \{x\}$ y $B = \{y, z\}$, los dos independientes, con $|A| = 1 < 2 = |B|$. Los elementos de $B \setminus A$ son $y$ y $z$, y $A \cup \{y\}$ y $A \cup \{z\}$ no son independientes porque $x$ se solapa con cada uno. Entonces (I3) falla y **no es un matroide**. $\blacksquare$

![La instancia mínima](ejercicio-04-fig-no-matroide.png)

*Figura 1. A la izquierda, los tres intervalos; en rojo, donde $x$ se solapa con $y$ y con $z$. A la derecha, los cinco conjuntos independientes: $\{x\}$ no se puede agrandar y es una base de tamaño 1, $\{y, z\}$ es una base de tamaño 2.*

Otra forma de verlo: el capítulo 10, ejercicio 3, demuestra que en un matroide todas las bases miden lo mismo, y aquí hay una base de tamaño 1 y otra de tamaño 2.

**Es el mínimo.** Con uno o dos intervalos el sistema siempre es un matroide: para $|E| \le 2$ y $|A| < |B|$, o $A = \emptyset$ y cualquier $e \in B$ sirve (es independiente por herencia), o $|A| = 1$ y $|B| = 2$ y $B \setminus A$ es un solo elemento $e$ con $A \cup \{e\} = B \in \mathcal I$. Se comprueba además con las $15 + 120$ instancias de uno y dos intervalos con extremos en $0..5$ (`test_a_con_uno_o_dos_intervalos_siempre_es_matroide`).

**Y no hace falta que sean desiguales.** Con tres intervalos de la misma longitud, $[2,6)$, $[0,4)$ y $[5,9)$, pasa lo mismo (`test_a_el_puente_existe_aun_con_longitudes_iguales`): el contraejemplo no depende de que uno sea largo.

### 1.3 Cuándo sí es un matroide

"No es un matroide" es una afirmación sobre la familia de todas las instancias: algunas lo son (si los $n$ intervalos son disjuntos, todos los subconjuntos son independientes). La respuesta exacta es:

**Proposición.** Para una instancia, $\mathcal I$ es un matroide si y solo si **no hay un puente**: tres elementos $x, y, z$ con $x$ solapado con $y$ y con $z$, y $y$, $z$ disjuntos.

*Demostración.* ($\Rightarrow$) Un puente da el contraejemplo $A = \{x\}$, $B = \{y, z\}$ de la §1.2. ($\Leftarrow$) Sin puentes, "solaparse" es transitiva: si $u$ se solapa con $v$ y $v$ con $w$ (con $u \ne w$), entonces $v$ solapa con $u$ y con $w$, y como no hay puente, $u$ y $w$ se solapan. Entonces "ser el mismo elemento o solaparse" es una relación de equivalencia, que reparte los elementos en clases. Un conjunto es independiente si y solo si toma a lo sumo un elemento de cada clase, que es el matroide de partición con cupos 1 del capítulo 10, §4. $\blacksquare$

Se comprobó en **todos** los multiconjuntos de $n \le 5$ intervalos con extremos en $0..5$, calculando con fuerza bruta si (I3) vale (`test_a_caracterizacion_por_puentes`):

| $n$ | instancias | matroides | no matroides | proporción que no lo es |
|---:|---:|---:|---:|---:|
| 1 | 15 | 15 | 0 | 0 % |
| 2 | 120 | 120 | 0 | 0 % |
| 3 | 680 | 533 | 147 | 21,6 % |
| 4 | 3 060 | 1 705 | 1 355 | 44,3 % |
| 5 | 11 628 | 4 444 | 7 184 | 61,8 % |

En las dos direcciones coincide el comprobador del capítulo 10 con la ausencia de puentes. Con la caracterización, el Teorema 1 y el 2 se pueden ver funcionando sobre intervalos (`test_teoremas_1_y_2_sobre_intervalos`): en las 2 238 instancias que son matroide con $n = 3, 4$, el goloso por peso acierta con pesos y desempates al azar (8 por instancia), y en las 1 502 que no lo son, los pesos $a+2$, $a+1$, $0$ de la demostración del Teorema 2 lo hacen fallar en **todas**.

## 2. (b) El que termina primero y el Teorema 2

El ejercicio 6 del capítulo 9 demuestra que, tomando siempre el intervalo que termina primero, se obtiene la mayor *cantidad* de intervalos independientes. En los términos del capítulo 10 eso es el objetivo $w \equiv 1$. Y la instancia de la §1.2 no es un matroide. Parece un choque con el Teorema 2, que dice

> si $(E, \mathcal I)$ es un sistema de independencia que no es matroide, **hay** una función de peso $w \ge 0$ para la que el goloso no devuelve un independiente de peso máximo.

No hay choque, y hay tres razones distintas.

**Primera: el cuantificador.** El Teorema 2 es un "existe $w$", no un "para todo $w$". Los pesos que construye su demostración son $a + 2$ en $A$, $a + 1$ en $B \setminus A$ y $0$ en el resto: en la instancia puente son $(3, 2, 2)$, y no son constantes. El ejercicio 6 prueba algo sobre un solo peso, $w \equiv 1$, que no tiene por qué ser uno de los que rompen. El propio experimento del capítulo 10, §6, lo muestra: con el mismo peso en $A$ y en $B$ el goloso no falla en 69 de los 99 sistemas de cuatro elementos que no son matroide, y por eso la construcción separa $a + 2$ de $a + 1$.

**Segunda: el orden y el objetivo no son lo mismo.** El "goloso" del capítulo 10 recorre los elementos **de mayor a menor peso** y maximiza **ese mismo peso**. Cuando todos los pesos son iguales, el orden es una lotería de desempates, y el Teorema 1 dice que para un matroide cualquier desempate funciona. En la instancia puente con $w \equiv 1$, de los 6 órdenes posibles:

| orden de examen | lo que toma | tamaño |
|---|---|---:|
| $x, y, z$ | $\{x\}$ | **1** |
| $x, z, y$ | $\{x\}$ | **1** |
| $y, x, z$ | $\{y, z\}$ | 2 |
| $y, z, x$ | $\{y, z\}$ | 2 |
| $z, x, y$ | $\{y, z\}$ | 2 |
| $z, y, x$ | $\{y, z\}$ | 2 |

El goloso por peso con pesos iguales falla si examina primero a $x$. El orden por fin, $y$ (fin 4), $x$ (fin 8), $z$ (fin 10), es uno de los buenos (`test_b_con_pesos_iguales_el_goloso_depende_del_desempate`). Entonces el que termina primero **es** un goloso del capítulo 10, el de los pesos $w'_i = M - f_i$ con $M$ mayor que todos los fines (`test_b_termina_primero_es_el_goloso_de_pesos_M_menos_f`), pero que maximiza otra función: la cantidad. El Teorema 2 habla de los dos coincidiendo, y aquí no coinciden.

**Tercera: el intercambio del capítulo 9 no es (I3).** El ejercicio 6 se demuestra por un intercambio propio de este problema (reemplazar el primer intervalo de un óptimo por el que termina primero), no con la propiedad de que *todo* independiente chico se agranda con *algún* elemento de uno más grande. Pedir (I3) para todos los pares $A$, $B$ es mucho más que lo que usa esa demostración, y por eso se puede tener un goloso correcto para un objetivo sin que el sistema sea un matroide. Lo comprobamos en 600 instancias al azar, con empates en el fin y con *cualquier* desempate: el que termina primero siempre da el máximo de intervalos, y más de 100 de esas instancias tienen un puente (`test_b_termina_primero_es_optimo_con_w_1_aunque_no_sea_matroide`).

**Lo que sí habría contradicho al Teorema 2** es un sistema que no es matroide y donde el goloso *por el peso que maximiza* acierta con **todos** los pesos. La parte (c) hace lo contrario: pone los pesos que lo rompen.

## 3. (c) Con pesos, ninguno de los dos golosos acierta

![Las dos reglas golosas](ejercicio-04-fig-golosos.png)

*Figura 2. Cada columna es una instancia. En cada fila, lo que elige una regla (rojo si queda por debajo del óptimo, verde si acierta). La regla por peso falla en la instancia A, la que termina primero falla en la B, y la programación dinámica acierta las dos.*

### 3.1 Falla el goloso por peso

Se usa la construcción del Teorema 2 sobre la instancia puente, con $A = \{x\}$ y $B = \{y, z\}$: $a = |A| = 1$, $b = |B| = 2$, $c = |A \cap B| = 0$, así que

$$w_x = a + 2 = 3, \qquad w_y = w_z = a + 1 = 2.$$

El goloso por peso examina $x$ (peso 3) primero y lo toma. Después $y$ y $z$ (peso 2, el empate entre ellos no importa): los dos se solapan con $x$ y se rechazan. Total $a(a+2) = \mathbf{3}$. El óptimo es $\{y, z\}$ con $c(a+2) + (b-c)(a+1) = 0 + 2 \cdot 2 = \mathbf{4}$. Es la diferencia $\ge c + 1 = 1$ que prometía la demostración. El que termina primero toma $y$, rechaza a $x$, toma $z$: 4, el óptimo (`test_c_instancia_a_falla_el_goloso_por_peso`).

**Tres intervalos es el mínimo para esta regla.** Con uno o dos el sistema es un matroide (§1.2), y el Teorema 1 dice que el goloso por peso acierta con todos los pesos y todos los desempates; se comprueba con todas las instancias de $n \le 2$ de la rejilla y pesos de 0 a 3 (`test_c_goloso_por_peso_necesita_tres_intervalos`).

### 3.2 Falla el que termina primero

$x = [0, 4)$ con peso 1 e $y = [2, 6)$ con peso 5. Se solapan. El que termina primero toma $x$ (fin 4 contra fin 6) y rechaza a $y$: peso **1**. El óptimo es $y$: peso **5**. El goloso por peso acierta (`test_c_instancia_b_falla_el_que_termina_primero`). Dos intervalos bastan, porque esta regla **ignora los pesos**.

### 3.3 Cada una acierta donde la otra falla, y no por poco

**Se complementan.** En la instancia A acierta la que termina primero y en la B acierta la de peso (Figura 2). Es la misma situación que en el ejercicio 2 con sus dos reglas: cada una acierta donde la otra falla.

**Con tres intervalos no pueden fallar a la vez.** Si el goloso por peso falla con tres intervalos, el sistema no es matroide (Teorema 1), así que hay un puente: $x$ solapa a $y$ y a $z$, que son disjuntos, con $y$ a la izquierda de $z$ sin pérdida de generalidad. Los únicos independientes maximales son $\{x\}$ y $\{y, z\}$, y el goloso solo falla si examina a $x$ antes que a $y$ y a $z$ (si examina antes a $y$ o a $z$, su peso es al menos $w_x$ y termina en $\{y, z\}$, que es óptimo) y $w_x < w_y + w_z$. Pero $f_y \le s_z < f_x$ (porque $x$ solapa a $z$) y $f_y \le s_z < f_z$: $y$ termina estrictamente antes que los otros dos. El que termina primero toma $y$, rechaza a $x$ y toma $z$, obteniendo $w_y + w_z$, que es el óptimo. $\blacksquare$ Se comprobó además con los 680 multiconjuntos de la rejilla y todos los pesos de 0 a 3 (`test_c_con_tres_intervalos_no_fallan_las_dos_a_la_vez`).

**Con cuatro, sí.** Con $a = [0,1)$ de peso 1, $b = [0,2)$ de peso 2, $c = [0,3)$ de peso 4 y $d = [2,4)$ de peso 3:

| regla | qué toma | peso |
|---|---|---:|
| por peso | $c$ (peso 4); $d$, $b$ y $a$ se solapan con $c$ | 4 |
| termina primero | $a$ (fin 1); $b$ y $c$ se solapan con $a$; $d$ cabe | 1 + 3 = 4 |
| **óptimo** | $b$ y $d$, que se tocan en 2 | **2 + 3 = 5** |

Los pesos son todos distintos y los fines también (1, 2, 3, 4): ningún desempate interviene (`test_c_cuatro_intervalos_que_rompen_las_dos_sin_depender_de_desempates`, con los 24 órdenes de desempate). Como con tres no puede pasar, cuatro es el mínimo.

**No pierden por poco.** Dos familias, que responden al estilo del ejercicio 6 del capítulo 10 ("menos de $\varepsilon$ veces el óptimo"):

- *Por peso:* un intervalo largo $[0, 2k)$ de peso 2 y $k$ intervalos unitarios $[2i, 2i+1)$ de peso 1, disjuntos. El goloso toma el largo y obtiene $2$; el óptimo toma los $k$ unitarios y vale $k$. El cociente es $2/k \to 0$. El que termina primero toma los $k$ unitarios y acierta.
- *Termina primero:* $[0, 4)$ de peso 1 y $[2, 6)$ de peso $M$. Obtiene 1 contra $M$. Cociente $1/M \to 0$. El goloso por peso acierta.

| $k$ | por peso | óptimo | cociente |   | $M$ | termina primero | óptimo | cociente |
|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 3 | 2 | 3 | 0,67 |   | 2 | 1 | 2 | 0,5 |
| 5 | 2 | 5 | 0,40 |   | 10 | 1 | 10 | 0,1 |
| 8 | 2 | 8 | 0,25 |   | 1 000 | 1 | 1 000 | 0,001 |
| 12 | 2 | 12 | 0,17 |   | | | | |

(`test_c_familias_sin_cota`, con el óptimo comprobado por fuerza bruta hasta $k = 8$.)

### 3.4 ¿Con qué frecuencia?

Sobre instancias al azar (extremos enteros en $0..2n$, pesos de 1 a 9, 4 000 instancias por $n$, semilla 7), cuántas veces cada regla queda por debajo del óptimo:

| $n$ | por peso falla | termina primero falla | las dos a la vez | la DP falla |
|---:|---:|---:|---:|---:|
| 3 | 162 (4,1 %) | 1 546 (38,7 %) | 0 | 0 |
| 4 | 377 (9,4 %) | 1 780 (44,5 %) | 84 (2,1 %) | 0 |
| 5 | 588 (14,7 %) | 2 067 (51,7 %) | 200 (5,0 %) | 0 |
| 6 | 786 (19,7 %) | 2 227 (55,7 %) | 344 (8,6 %) | 0 |
| 7 | 1 029 (25,7 %) | 2 373 (59,3 %) | 484 (12,1 %) | 0 |
| 8 | 1 211 (30,3 %) | 2 476 (61,9 %) | 621 (15,5 %) | 0 |

(`test_c_tasas_de_fallo_medidas`.) El 0 de la fila $n = 3$ es el resultado de la §3.3 y no una casualidad de la muestra. Estas cifras describen este generador y no más: no son una afirmación sobre todas las instancias.

## 4. (d) La programación dinámica

### 4.1 El estado

El capítulo 11 dice que el principio de optimalidad es una propiedad **del estado elegido, no del problema**, y que el estado es lo que una parte de la solución le tiene que contar al resto. Para los intervalos con pesos hay tres estados naturales:

| | Intervalos con pesos |
|---|---|
| **Estado con menos** | el mejor peso con los primeros $j$ intervalos **por inicio**, un solo valor. *Recurrencia falsa.* |
| **Estado justo** | $\mathrm{opt}(j)$: el mejor peso con los primeros $j$ intervalos **por fin**, $j = 0, \dots, n$. $O(n)$ estados. |
| **Estado con más** | el último intervalo elegido: $n$ estados, pero cada uno mira hasta $n$ anteriores, $O(n^2)$ de tiempo; o el conjunto elegido, $2^n$ estados. *Correcto, pero más caro.* |

**Por qué el de por inicio cuenta menos.** Sean $a = [0, 6)$ de peso 5, $b = [1, 3)$ de peso 1 y $c = [4, 8)$ de peso 5. Los dos primeros por inicio son $a$ y $b$, y el mejor peso con ellos es 5, que se logra con $\{a\}$ y no con $\{b\}$. Pero para $c$ importa **cuál**: $c$ se solapa con $a$ y no con $b$. Con un solo valor "5" la recurrencia suma $c$ al mejor del prefijo, da $5 + 5 = 10$, y el verdadero óptimo es 6 ($b$ y $c$): dos soluciones del prefijo con el mismo estado que el resto no puede tratar igual (`test_d_estado_con_menos_da_una_recurrencia_falsa`).

**Por qué el de por fin es la frontera.** Ordenados por fin, el prefijo $\{1, \dots, p(j)\}$ tiene una propiedad fuerte: **todos** sus intervalos son compatibles con $j$, sea cual sea el subconjunto que se haya elegido ahí, y **ninguno** de los restantes anteriores a $j$ lo es. Entonces la parte resuelta no tiene que contar *qué* eligió, solo cuánto vale: su frontera con $j$ es un número, $p(j)$.

### 4.2 Hechos sobre el orden por fin, y la demostración

Ordenamos los intervalos por $(f_i, s_i, \text{índice})$, de modo que $f_1 \le f_2 \le \dots \le f_n$, y llamamos $p(j) = \#\{\, i : f_i \le s_j \,\}$.

**(F1)** Si $i < j$, entonces $i$ y $j$ son disjuntos **si y solo si** $f_i \le s_j$.
*Demostración.* ($\Leftarrow$) Si $f_i \le s_j$, todo punto de $[s_i, f_i)$ es menor que $s_j$. ($\Rightarrow$) Si $f_i > s_j$, como $s_i < f_i \le f_j$ se cumplen $s_i < f_j$ y $s_j < f_i$, y se solapan por la §0. $\square$

**(F2)** $\{\, i : f_i \le s_j \,\} = \{1, \dots, p(j)\}$ y $p(j) < j$.
*Demostración.* Si $f_i \le s_j$ e $i' < i$, entonces $f_{i'} \le f_i \le s_j$: el conjunto es un prefijo. Todo $i$ en él cumple $f_i \le s_j < f_j$, así que $f_i < f_j$ y, como los $f$ no decrecen, $i < j$. $\square$

De las dos: **para $i < j$, $i$ es compatible con $j$ si y solo si $i \le p(j)$.**

**Lema (la frontera).** Sea $j \ge 1$.
(a) Si $S \subseteq \{1, \dots, j\}$ es independiente y $j \in S$, entonces $S \setminus \{j\} \subseteq \{1, \dots, p(j)\}$ y es independiente.
(b) Si $S' \subseteq \{1, \dots, p(j)\}$ es independiente, $S' \cup \{j\}$ es independiente.
(c) Todo independiente de $\{1, \dots, j-1\}$ es independiente de $\{1, \dots, j\}$.

*Demostración.* (a) Cada $i \in S \setminus \{j\}$ cumple $i < j$ y es disjunto de $j$, así que $i \le p(j)$ por (F1)–(F2); y un subconjunto de un independiente es independiente. (b) Cada $i \in S'$ cumple $i \le p(j) < j$ y es compatible con $j$ por (F1)–(F2); los pares dentro de $S'$ ya eran disjuntos. (c) es trivial. $\square$

Sea $V(j)$ el peso máximo de un independiente contenido en $\{1, \dots, j\}$, con $V(0) = 0$.

**Teorema (principio de optimalidad para el estado "prefijo $j$").** Para $j \ge 1$,

$$V(j) \;=\; \max\bigl(\, V(j-1),\ \ w_j + V(p(j)) \,\bigr).$$

*Demostración.* Por inducción sobre $j$; como $p(j) < j$ (F2), vale la hipótesis para $j - 1$ y para $p(j)$.

*Cota superior.* Sea $S$ un independiente de $\{1, \dots, j\}$ con peso $V(j)$. Si $j \notin S$, entonces $S \subseteq \{1, \dots, j-1\}$ y $w(S) \le V(j-1)$. Si $j \in S$, por el Lema (a) $S \setminus \{j\}$ es un independiente de $\{1, \dots, p(j)\}$, así que $w(S) = w_j + w(S \setminus \{j\}) \le w_j + V(p(j))$. En los dos casos $V(j)$ es a lo sumo el máximo.

*Alcanzabilidad.* Un independiente óptimo $S_1$ de $\{1, \dots, j-1\}$ lo es de $\{1, \dots, j\}$ (Lema (c)) y pesa $V(j-1)$. Un independiente óptimo $S_2$ de $\{1, \dots, p(j)\}$ no contiene a $j$ (porque $p(j) < j$) y $S_2 \cup \{j\}$ es independiente (Lema (b)) con peso $w_j + V(p(j))$. Entonces $V(j)$ es al menos el máximo. $\blacksquare$

**El paso que se salta casi todo el mundo** está en la cota superior cuando $j \in S$: que *el resto de* $S$ cabe entero en el prefijo $\{1, \dots, p(j)\}$. Es lo que (F1) y (F2) garantizan **por haber ordenado por fin**; con el orden por inicio es falso (§4.1) y la recurrencia se vuelve falsa.

Dos observaciones. La demostración **no usa $w_i \ge 0$**: con pesos negativos el $\max$ simplemente descarta el intervalo (`test_d_dp_contra_fuerza_bruta` incluye pesos negativos y ceros). Y con $w \equiv 1$ la DP da la cantidad máxima, la misma que el goloso del capítulo 9 (`test_d_con_pesos_1_la_dp_cuenta_lo_mismo_que_termina_primero`).

### 4.3 El algoritmo y una traza

```python
def tabla_dp(ints):
    orden = ordenar_por_fin(ints)                     # por (fin, inicio, índice)
    s, f, w = columnas(ints, orden)
    p, opt = [0] * (n + 1), [0] * (n + 1)
    for j in range(1, n + 1):
        p[j] = bisect_derecha(f, s[j - 1])            # cuántos terminan en s_j o antes
        opt[j] = max(opt[j - 1], w[j - 1] + opt[p[j]])
    return orden, p, opt

def reconstruir(orden, p, opt):                       # de j = n hacia abajo
    j, elegidos = n, []
    while j > 0:
        if opt[j] == opt[j - 1]: j -= 1               # j no hace falta
        else: elegidos.append(orden[j - 1]); j = p[j] # se toma j y se salta a p(j)
```

Si $\mathrm{opt}(j) \ne \mathrm{opt}(j-1)$ entonces $\mathrm{opt}(j) = w_j + \mathrm{opt}(p(j))$, así que seguir desde $p(j)$ es seguir una solución óptima.

**La traza.** Una instancia de 8 intervalos con empates en el fin ($f = 8$ tres veces y $f = 10$ dos veces), intervalos que se tocan ($[7, 8)$ y $[8, 10)$) y óptimo único. Se encontró con una búsqueda al azar pidiendo exactamente eso:

$$\{\,[8,10)^{5},\ [4,10)^{6},\ [2,6)^{5},\ [1,8)^{1},\ [2,5)^{1},\ [5,8)^{3},\ [7,8)^{3},\ [7,9)^{4}\,\}$$

(el exponente es el peso). En orden de fin:

| $j$ | $[s_j, f_j)$ | $w_j$ | $p(j)$ | $w_j + \mathrm{opt}(p(j))$ | $\mathrm{opt}(j-1)$ | $\mathrm{opt}(j)$ |
|---:|---|---:|---:|---:|---:|---:|
| 1 | $[2, 5)$ | 1 | 0 | 1 | 0 | **1** |
| 2 | $[2, 6)$ | 5 | 0 | 5 | 1 | **5** |
| 3 | $[1, 8)$ | 1 | 0 | 1 | 5 | 5 |
| 4 | $[5, 8)$ | 3 | 1 | 4 | 5 | 5 |
| 5 | $[7, 8)$ | 3 | 2 | 8 | 5 | **8** |
| 6 | $[7, 9)$ | 4 | 2 | 9 | 8 | **9** |
| 7 | $[4, 10)$ | 6 | 0 | 6 | 9 | 9 |
| 8 | $[8, 10)$ | 5 | 5 | 13 | 9 | **13** |

![La DP sobre el ejemplo](ejercicio-04-fig-dp.png)

*Figura 3. Los intervalos en orden de fin, con $p(j)$ y $\mathrm{opt}(j)$ a la derecha. La franja verde es la frontera de $j = 8$: los 5 intervalos que terminan en $s_8 = 8$ o antes, que son los únicos compatibles con él. En verde, lo que reconstruye la DP.*

Un detalle de la tabla: $p(8) = 5$ porque cinco intervalos terminan en 8 o antes, y el $[7, 8)$ (el $j = 5$) entra aunque **toque** el inicio de $[8, 10)$: es la semiapertura. La reconstrucción baja $8 \to p(8) = 5 \to p(5) = 2 \to p(2) = 0$ y toma las posiciones $8, 5, 2$: $[8, 10)$, $[7, 8)$ y $[2, 6)$, con peso $5 + 3 + 5 = \mathbf{13}$. Es el único óptimo, comprobado por fuerza bruta entre los 256 subconjuntos. Las reglas golosas, en cambio, dan **6** (por peso: toma el de peso 6 y todo lo demás se le solapa) y **9** (termina primero), con *cualquier* desempate (`test_d_traza_a_mano`, `test_d_el_ejemplo_del_texto_no_depende_del_desempate`).

La DP concuerda con la fuerza bruta en 1 500 instancias de hasta 11 intervalos, con empates, ceros y pesos negativos, y con un segundo estado, el del último intervalo elegido ($O(n^2)$), hasta 300 intervalos (`test_d_dp_contra_fuerza_bruta`, `test_d_dp_contra_otro_estado`). Reordenar la entrada no cambia el valor (`test_d_dp_no_depende_del_orden_de_entrada_ni_del_desempate`), y el lema de la frontera se verificó par por par (`test_d_lema_de_la_frontera`). En las instancias que son matroide la DP y el goloso por peso dan lo mismo, como debe ser (`test_d_si_es_matroide_el_goloso_y_la_dp_coinciden`).

### 4.4 El costo

- **Ordenar** por $(f, s, \text{índice})$: $O(n \log n)$.
- **Calcular $p(j)$**, una búsqueda binaria en la lista ordenada de fines: a lo sumo $\lceil \log_2(n+1) \rceil$ sondeos por intervalo, $O(n \log n)$ en total.
- **Llenar la tabla:** $n$ pasos de costo constante.
- **Reconstruir:** a lo sumo $n$ pasos.

El total es **$O(n \log n)$ de tiempo y $O(n)$ de espacio**, y lo domina el ordenamiento. El estado con más (el del último elegido) hace lo mismo en $O(n^2)$.

Como en el resto de la Parte II, se miden **operaciones y no segundos**: comparaciones del ordenamiento, sondeos de las búsquedas y pasos de la tabla, con extremos al azar todos distintos (semilla 4):

| $n$ | comparaciones | sondeos | pasos | total / $(n \log_2 n)$ |
|---:|---:|---:|---:|---:|
| 256 | 1 723 | 2 089 | 256 | 1,986 |
| 2 048 | 19 899 | 22 612 | 2 048 | 1,978 |
| 16 384 | 207 919 | 229 824 | 16 384 | 1,980 |
| 131 072 | 2 057 363 | 2 229 445 | 131 072 | 1,983 |

Los pasos de la tabla valen exactamente $n$, los sondeos quedan bajo $n \lceil \log_2(n+1) \rceil$ (cota demostrada) y el total se queda en $\approx 2\, n \log_2 n$ desde $n = 256$ hasta $n = 131\,072$ (`test_d_cuenta_de_operaciones`). La constante es de estas entradas al azar: el número de comparaciones del ordenamiento depende de los datos.

![Operaciones medidas y variantes con error](ejercicio-04-fig-costo.png)

*Figura 4. Izquierda: operaciones divididas por $n \log_2 n$ para $n$ de $2^8$ a $2^{17}$; el total es plano. Derecha: cuántas de 300 instancias detecta cada variante con error (§4.5), con dos tipos de batería.*

### 4.5 Variantes con error, y qué batería las atrapa

El capítulo 11, §5, planta un error razonable y muestra que las estrellas no lo atrapan. Aquí hay tres variantes plausibles de la DP:

- **borde:** calcula $p(j)$ con $f_i < s_j$ en vez de $f_i \le s_j$, es decir, trata los intervalos que se tocan como solapados. Es el error de olvidar que los intervalos son semiabiertos.
- **inicio:** ordena por inicio y usa el último anterior que termina antes de $s_j$ (el estado con menos de la §4.1).
- **sin_descartar:** olvida el $\max$ con $\mathrm{opt}(j-1)$ y siempre toma $j$.

Cada una se prueba contra 300 instancias de hasta 8 intervalos, con dos generadores: uno con los $2n$ extremos **todos distintos**, y otro con extremos enteros en $0..8$ (muchos empates y bordes):

| variante | extremos distintos | rejilla $0..8$ | la DP correcta |
|---|---:|---:|---:|
| borde | **0** | 147 | 0 |
| inicio | 57 | 34 | 0 |
| sin_descartar | 57 | 71 | 0 |

(`baterias_de_error`, `test_d_variantes_con_error`.) La variante **borde nunca falla con extremos distintos**, porque si todos los extremos son distintos no hay ningún $f_i = s_j$ y $<$ y $\le$ dan lo mismo. Una batería hecha con intervalos "al azar" de extremos reales la declara correcta. Los intervalos que se tocan son legítimos en la semiapertura del enunciado, y hay que fabricarlos a propósito. Es la misma lección que las estrellas del capítulo 11: una batería ve los casos que alguien pensó, y la demostración (aquí, (F1): "disjuntos **si y solo si** $f_i \le s_j$") obliga a enumerar los que existen.

## 5. Casos de prueba y cómo correrlos

```
python ejercicio_04.py            # el informe con todas las cuentas de arriba
python ejercicio_04_figuras.py    # regenera las cuatro figuras
python test_ejercicio_04.py       # 30 pruebas, sin dependencias
pytest test_ejercicio_04.py       # las mismas, con pytest
```

| sección | pruebas | qué respaldan |
|---|---|---|
| §0 | `test_solape_semiabierto_es_interseccion_de_conjuntos`, `test_oraculo_exacto` | la fórmula del solape contra conjuntos de puntos; el oráculo exacto |
| §1 | `test_a_es_sistema_de_independencia`, `test_a_instancia_minima_no_es_matroide`, `test_a_con_uno_o_dos_intervalos_siempre_es_matroide`, `test_a_el_puente_existe_aun_con_longitudes_iguales`, `test_a_caracterizacion_por_puentes`, `test_a_matroide_implica_particion`, `test_teoremas_1_y_2_sobre_intervalos` | (I1) y (I2); los cinco independientes y el par que rompe (I3); $n \le 2$; la caracterización en 15 503 instancias; la partición en clases; los Teoremas 1 y 2 sobre intervalos |
| §2 | `test_b_con_pesos_iguales_el_goloso_depende_del_desempate`, `test_b_termina_primero_es_optimo_con_w_1_aunque_no_sea_matroide`, `test_b_termina_primero_es_el_goloso_de_pesos_M_menos_f` | los 6 órdenes; la regla del capítulo 9 con cualquier desempate; el orden por fin como orden por peso $M - f$ |
| §3 | `test_c_instancia_a_falla_el_goloso_por_peso`, `test_c_instancia_b_falla_el_que_termina_primero`, `test_c_goloso_por_peso_necesita_tres_intervalos`, `test_c_con_tres_intervalos_no_fallan_las_dos_a_la_vez`, `test_c_cuatro_intervalos_que_rompen_las_dos_sin_depender_de_desempates`, `test_c_familias_sin_cota`, `test_c_tasas_de_fallo_medidas` | las dos instancias; los mínimos (3 y 4); las dos familias; la tabla de tasas |
| §4 | `test_d_lema_de_la_frontera`, `test_d_dp_contra_fuerza_bruta`, `test_d_dp_no_depende_del_orden_de_entrada_ni_del_desempate`, `test_d_dp_contra_otro_estado`, `test_d_estado_con_menos_da_una_recurrencia_falsa`, `test_d_con_pesos_1_la_dp_cuenta_lo_mismo_que_termina_primero`, `test_d_el_ejemplo_del_texto_no_depende_del_desempate`, `test_d_si_es_matroide_el_goloso_y_la_dp_coinciden`, `test_d_traza_a_mano`, `test_d_variantes_con_error`, `test_d_cuenta_de_operaciones` | (F1)–(F2); la DP contra fuerza bruta y contra otro estado; el estado con menos; la traza; las variantes con error; el costo |

**¿Las pruebas de verdad detectan errores?** Se plantaron diez errores, uno por vez, en una copia del código, y se contó cuántas de las 30 pruebas fallan:

| error plantado | pruebas que fallan |
|---|---:|
| el solape usa $\le$ (los que se tocan se solapan) | 13 |
| el goloso no consulta el oráculo | 14 |
| el goloso por peso ordena de menor a mayor | 10 |
| $p(j)$ con $<$ estricto | 9 |
| la DP siempre toma $j$ (sin el $\max$) | 9 |
| el que termina primero ordena por inicio | 5 |
| `es_matroide` ignora (I3) | 4 |
| `puente` exige que $y$ y $z$ se solapen | 4 |
| los pesos del Teorema 2 con $A$ y $B$ intercambiados | 2 |
| la reconstrucción salta a $j-1$ en vez de $p(j)$ | 2 |

<details>
<summary>Salida de <code>python ejercicio_04.py</code></summary>

```
== (a) La instancia mínima que no es matroide ==
x = [2,8), y = [0,4), z = [5,10)  (elementos 0, 1, 2)
independientes: [[], [0], [1], [2], [1, 2]]
sistema de independencia: True  matroide: False
par que rompe (I3): [[0], [1, 2]]  terna puente: (0, 1, 2)

== (b) Cardinalidad (w = 1) en esa instancia: los 6 órdenes de desempate ==
orden (0, 1, 2) -> [0] (tamaño 1)
orden (0, 2, 1) -> [0] (tamaño 1)
orden (1, 0, 2) -> [1, 2] (tamaño 2)
orden (1, 2, 0) -> [1, 2] (tamaño 2)
orden (2, 0, 1) -> [1, 2] (tamaño 2)
orden (2, 1, 0) -> [1, 2] (tamaño 2)
termina primero: [1, 2]  óptimo: (2, [1, 2])

== (c) Las dos instancias ==
pesos del Teorema 2: [3, 2, 2]  por peso: 3  termina primero: 4  óptimo: 4  dp: 4
instancia B [(0, 4, 1), (2, 6, 5)]  por peso: 5  termina primero: 1  óptimo: 5  dp: 5

== (d) Traza de la DP en una instancia con empates y bordes ==
 j   s   f   w   p(j)  opt(j)
 1   2   5   1     0       1
 2   2   6   5     0       5
 3   1   8   1     0       5
 4   5   8   3     1       5
 5   7   8   3     2       8
 6   7   9   4     2       9
 7   4  10   6     0       9
 8   8  10   5     5      13
opt = 13  elegidos (posiciones originales): [0, 2, 6]
por peso: 6  termina primero: 9  óptimo: 13

== (c) Tasas de fallo sobre instancias al azar (rejilla 0..2n, pesos 1..9, semilla 7) ==
  n instancias  por peso  termina 1º  ambas   DP
  3       4000       162        1546      0    0
  4       4000       377        1780     84    0
  5       4000       588        2067    200    0
  6       4000       786        2227    344    0
  7       4000      1029        2373    484    0
  8       4000      1211        2476    621    0

== (d) Baterías contra las variantes con error (300 instancias, semilla 11) ==
extremos distintos: {'borde': 0, 'inicio': 57, 'sin_descartar': 57, 'correcta': 0}
      rejilla 0..8: {'borde': 147, 'inicio': 34, 'sin_descartar': 71, 'correcta': 0}

== (d) Cuentas de operaciones (semilla 4) ==
       n  comparaciones    sondeos    pasos  total/(n log2 n)
     256           1723       2089      256             1.986
    2048          19899      22612     2048             1.978
   16384         207919     229824    16384             1.980
  131072        2057363    2229445   131072             1.983
```

</details>

<details>
<summary>Salida de <code>python test_ejercicio_04.py</code></summary>

```
ok    test_a_caracterizacion_por_puentes
ok    test_a_con_uno_o_dos_intervalos_siempre_es_matroide
ok    test_a_el_puente_existe_aun_con_longitudes_iguales
ok    test_a_es_sistema_de_independencia
ok    test_a_instancia_minima_no_es_matroide
ok    test_a_matroide_implica_particion
ok    test_b_con_pesos_iguales_el_goloso_depende_del_desempate
ok    test_b_termina_primero_es_el_goloso_de_pesos_M_menos_f
ok    test_b_termina_primero_es_optimo_con_w_1_aunque_no_sea_matroide
ok    test_c_con_tres_intervalos_no_fallan_las_dos_a_la_vez
ok    test_c_cuatro_intervalos_que_rompen_las_dos_sin_depender_de_desempates
ok    test_c_familias_sin_cota
ok    test_c_goloso_por_peso_necesita_tres_intervalos
ok    test_c_instancia_a_falla_el_goloso_por_peso
ok    test_c_instancia_b_falla_el_que_termina_primero
ok    test_c_tasas_de_fallo_medidas
ok    test_d_con_pesos_1_la_dp_cuenta_lo_mismo_que_termina_primero
ok    test_d_cuenta_de_operaciones
ok    test_d_dp_contra_fuerza_bruta
ok    test_d_dp_contra_otro_estado
ok    test_d_dp_no_depende_del_orden_de_entrada_ni_del_desempate
ok    test_d_el_ejemplo_del_texto_no_depende_del_desempate
ok    test_d_estado_con_menos_da_una_recurrencia_falsa
ok    test_d_lema_de_la_frontera
ok    test_d_si_es_matroide_el_goloso_y_la_dp_coinciden
ok    test_d_traza_a_mano
ok    test_d_variantes_con_error
ok    test_oraculo_exacto
ok    test_solape_semiabierto_es_interseccion_de_conjuntos
ok    test_teoremas_1_y_2_sobre_intervalos

30 de 30 pruebas pasan
```

</details>

## 6. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-04.md` | este documento |
| `ejercicio_04.py` | el solape semiabierto, el sistema de independencia y su comprobador, los golosos, la DP con su reconstrucción, el segundo estado, las variantes con error, las mediciones, el informe |
| `test_ejercicio_04.py` | los 30 casos de prueba |
| `ejercicio_04_figuras.py` | genera las figuras |
| `ejercicio-04-fig-no-matroide.png` | Figura 1 |
| `ejercicio-04-fig-golosos.png` | Figura 2 |
| `ejercicio-04-fig-dp.png` | Figura 3 |
| `ejercicio-04-fig-costo.png` | Figura 4 |
