# Ejercicio 7. Qué cambia cuando los números se escriben en unario

> **[cambio de hipótesis]** (capítulos 16, 19, 20 y 23) Supón que todos
> los números de la entrada se escriben en unario, de modo que el
> número $a$ ocupa $a$ símbolos.
> (a) Decide cuáles de estos problemas quedan en P: suma de subconjuntos,
> partición, mochila, 3-PARTICIÓN, el makespan con $m$ parte de la
> entrada, y el TSP con distancias 1 y 2. Justifica cada uno con un
> algoritmo o con un teorema del libro.
> (b) ¿Sigue siendo polinomial la reducción de 3-SAT a suma de
> subconjuntos del capítulo 19, §8, si su salida se escribe en
> unario? ¿Y la de 3-PARTICIÓN al makespan del capítulo 23, §8?
> (c) ¿Qué pasa con el FPTAS de la mochila del capítulo 23 en este modelo?

## Resumen

En unario, suma de subconjuntos, partición y mochila tienen algoritmos
exactos polinomiales. Las versiones de decisión de 3-PARTICIÓN, makespan
con $m$ libre y TSP con distancias 1 y 2 siguen siendo NP-completas.
La reducción desde 3-SAT deja de ser polinomial al escribir su salida
en unario y la de 3-PARTICIÓN a makespan sigue siendo polinomial.
El FPTAS de mochila sigue dando su garantía y la tabla exacta ofrece
una solución polinomial en el mismo modelo.

[Capítulo 16. Tamaño de la entrada (§3 y ejercicio 10)](../../../Lectures/2026/16-p-np/notas.md) ·
[Capítulo 19. Reducciones a números (§§7–9)](../../../Lectures/2026/19-reducciones-numeros/notas.md) ·
[Capítulo 20. Tabla de mochila (§2)](../../../Lectures/2026/20-exactos/notas.md) ·
[Capítulo 23. Esquemas y NP-dureza fuerte (§§2–5 y 7–9)](../../../Lectures/2026/23-esquemas/notas.md)

## 1. Los problemas que pasan a tiempo polinomial

Sea $L$ la longitud de la entrada unaria, incluidos los separadores.
Cada número de la entrada y la suma de los valores de cualquier lista
explícita de números están acotados por $L$. El número de objetos
también está acotado por $L$.

| Problema | Algoritmo | Costo de la tabla |
|---|---|---|
| Suma de subconjuntos | Marca qué sumas de 0 a la meta $T$ son alcanzables con los elementos vistos. | $O(n(T+1))$ para $n$ números. Como $T\le L$, es polinomial. |
| Partición | Suma los números para obtener $S$. Si $S$ es impar, rechaza. Si es par, decide suma de subconjuntos con meta $S/2$. | $O(n(S+1))$, con $S\le L$. |
| Mochila 0-1 | Guarda el mejor valor alcanzable para cada capacidad de 0 a $W$, como en `mochila_dp` del capítulo 20, §2. | $O(n(W+1))$ operaciones, con $W\le L$. |

Las tablas de suma de subconjuntos y de mochila procesan cada elemento
una vez. Se pueden actualizar las columnas de mayor a menor, de modo
que una transición que toma el elemento actual lea una columna que
todavía representa a los elementos anteriores. En mochila, los
valores almacenados están acotados por $\sum_i v_i\le L$, así que
el costo en bits de las sumas y comparaciones también es polinomial.
Para la versión de decisión basta comparar el óptimo con el valor
pedido.

## 2. Los problemas que siguen siendo NP-completos

**3-PARTICIÓN.** El capítulo 23, §8, cita la NP-completitud fuerte
del problema. Sigue siendo NP-completo aun con sus números escritos
en unario.

**Makespan con $m$ parte de la entrada.** El teorema 4 del capítulo
23 reduce 3-PARTICIÓN al problema de decidir si el makespan es a lo
sumo $B$, conservando la dureza con números pequeños. La reducción
también es polinomial directamente sobre las instancias unarias,
como se ve en la sección siguiente. Una asignación de cada tarea a
una máquina es un certificado verificable en tiempo polinomial.

**TSP con distancias 1 y 2.** La reducción desde ciclo hamiltoniano
del teorema 4 del capítulo 19, §7, construye una ciudad por vértice,
asigna distancia 1 a las aristas y 2 a los pares sin arista, y
pregunta si el costo es a lo sumo el número $n$ de ciudades. Las
distancias ocupan un número constante de símbolos por par y el
presupuesto ocupa $n$ símbolos. La reducción sigue siendo
polinomial. Una gira se puede verificar sumando sus $n$ costos,
así que la versión de decisión sigue siendo NP-completa.

Estos tres problemas de decisión estarían en P si y solo si
$P=NP$. Por tanto, no quedan en P salvo que $P=NP$. Para makespan y TSP, calcular el óptimo también permitiría
resolver la pregunta de decisión.

## 3. El tamaño de las dos reducciones en unario

**De 3-SAT a suma de subconjuntos.** Con $p$ variables y $q$
cláusulas, el capítulo 19, §8, escribe la meta con $p+q$ dígitos
decimales. Los $p$ primeros son unos y los $q$ restantes, cuatros.
Para $p\ge1$, la meta vale al menos $10^{p+q-1}$. Solo escribir
esa meta en unario ya cuesta al menos esa cantidad de símbolos.
Por ejemplo, con $q$ cláusulas sobre ternas disjuntas de variables,
$p=3q$ y la fórmula cabe en $O(q\log(q+1))$ símbolos con índices
binarios. Su meta unaria ocupa al menos $10^{4q-1}$ símbolos.
Por tanto, la construcción original deja de ser una reducción
polinomial con salida unaria.

Tampoco la puede reemplazar otra, salvo que $P=NP$. En unario, suma de
subconjuntos está en P por la tabla de la §1. Una reducción polinomial
de 3-SAT con salida unaria, seguida de esa tabla, decidiría 3-SAT en
tiempo polinomial. Los números exponenciales son imprescindibles en
esta reducción si $P\ne NP$.

**De 3-PARTICIÓN a makespan.** Una instancia tiene $3q$ números
$a_i$ cuya suma es $qB$. La reducción copia cada $a_i$ como tiempo
de tarea, pone $m=q$ y usa presupuesto $B$. En unario, copiar
tiempos y presupuesto cuesta $\sum_i a_i+B$ símbolos numéricos,
y escribir $m$ añade $q$. Como la entrada contiene $3q$ enteros
positivos, ya mide al menos $3q$ símbolos, y todo ello es lineal en
su longitud. Si se especifica explícitamente el número
de tareas, escribir $3q$ añade también solo un término lineal.

La equivalencia del teorema 4 sigue intacta. Una 3-partición
asigna un grupo de suma $B$ a cada máquina. Si todas las cargas
son a lo sumo $B$, como suman $qB$, todas valen exactamente $B$.
Las desigualdades $B/4<a_i<B/2$ obligan a que cada grupo que
suma $B$ tenga exactamente tres elementos.

## 4. El FPTAS de mochila en el nuevo modelo

El redondeo del capítulo 23 sigue dando una solución de valor al
menos $(1-\varepsilon)\mathrm{OPT}$ en tiempo polinomial en la
longitud de entrada y en $1/\varepsilon$. Se puede convertir
primero de unario a binario en tiempo polinomial y aplicar el
mismo algoritmo. La garantía depende de los valores y los pesos,
que se conservan al cambiar la representación.

En unario se puede obtener el óptimo directamente en tiempo
polinomial, ya sea con la tabla por capacidad de costo $O(nW)$
o con la tabla por valores de costo $O(n\sum_i v_i)$. Incluso
se puede pedir un resultado exacto al FPTAS. Con $V=\sum_i v_i$
y $\varepsilon=1/(V+1)$, la pérdida es a lo sumo
$\varepsilon\mathrm{OPT}<1$. Como los valores son enteros, el
valor devuelto es óptimo, y $1/\varepsilon=V+1$ es polinomial
en la longitud unaria. Las tablas exactas evitan tener que
elegir esa precisión.

El cambio de representación no da un FPTAS a los problemas de la §2.
Si el makespan con $m$ libre tuviera uno, la misma idea, con
$\varepsilon=1/(\sum_i t_i+1)$, daría el óptimo en tiempo polinomial
sobre entradas unarias, y $P=NP$. Es el corolario 6 del capítulo 23, §9.

## 5. Verificación numérica

El cuaderno [ejercicio-07.ipynb](ejercicio-07.ipynb) ejecuta
las tablas de suma de subconjuntos y partición en ejemplos pequeños,
y contrasta las tablas de mochila con el FPTAS y un oráculo de
fuerza bruta. También calcula las longitudes de las salidas de las
dos reducciones, sin materializar las cadenas unarias. Ejecuta sus
celdas con Python 3 y `matplotlib` para reproducir los resultados.

![Figura 1. Longitud numérica de las dos reducciones](ejercicio-07.png)

*Figura 1. A la izquierda, la misma salida de 3-SAT a suma de
subconjuntos se mide en bits y en símbolos unarios. A la derecha,
la reducción a makespan copia los datos numéricos de 3-PARTICIÓN
y añade $q$ símbolos para el número de máquinas. Se omiten los
separadores y los campos redundantes de conteo.*

## 6. Conclusiones

El unario hace polinomiales las tablas cuyo tamaño depende del
valor de los números. Para los problemas fuertemente NP-duros,
la dureza persiste sobre entradas cuyos números ya son pequeños.
