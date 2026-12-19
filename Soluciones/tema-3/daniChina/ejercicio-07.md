# Ejercicio-07

## Enunciado
Supón que todos los números de la entrada se
escriben en unario, de modo que el número \(a\) ocupa \(a\) símbolos.
(a) Decide cuáles de estos problemas quedan en P: suma de subconjuntos,
partición, mochila, 3-PARTICIÓN, el makespan con \(m\) parte de la
entrada, y el TSP con distancias 1 y 2. Justifica cada uno con un
algoritmo o con un teorema. (b) ¿Sigue siendo polinomial la reducción
de 3-SAT a suma de subconjuntos, si su salida se escribe en unario? ¿Y
la de 3-PARTICIÓN al makespan? (c) ¿Qué pasa con el FPTAS de la mochila
en este modelo?

El código está en `ejercicio-07.py`. Las figuras salen en `figuras/`.

## Idea del ejercicio

P se mide en el tamaño de la entrada en símbolos. Un número no pesa
lo mismo en binario que en unario. En binario, \(W\) se escribe con
\(\log_2 W\) bits, y la tabla \(O(nW)\) de la mochila es exponencial en
esos bits:pseudopolinomial. En unario, el mismo \(W\) ocupa \(W\)
símbolos, la entrada mide por lo menos \(W\), y \(O(nW)\) es
polinomial. Cambiar la hipótesis no cambia el algoritmo; cambia qué
cuenta como polinomio.

Eso parte los problemas en dos.

Los que son difíciles solo porque los números son enormes (suma,
partición, mochila) tienen tabla en \(O(nT)\) o \(O(nW)\). En unario
esa tabla los pone en P.

Los que siguen siendo difíciles aunque todos los números sean
chicos se llaman fuertemente NP-duros. 3-PARTICIÓN lo es: NP-completo
ya escrito en unario. El makespan con \(m\) libre se reduce desde ahí
sin agrandar números. El TSP con distancias 1 y 2 también: 1 y 2
ya son chicos, y el problema es el ciclo hamiltoniano.

![la tabla es exponencial en los bits, polinomial en el unario](figuras/ejercicio-07-tamanos.png)

La curva azul es el tamaño en bits. La verde, el unario. La roja, el
tiempo de la tabla. La roja crece pegada a la verde y se aleja de la
azul: eso es exactamente "pseudopolinomial = polinomial en unario".

## El mapa: tres en P, tres NP-completos

![en unario: tres caen en P, tres siguen difíciles](figuras/ejercicio-07-mapa.png)

**SUMA-DE-SUBCONJUNTOS.** Dados enteros \(a_1, \dots, a_n\) y una meta
\(T\), ¿hay \(S \subseteq \{1, \dots, n\}\) con \(\sum_{i \in S} a_i =
T\)?

*Pertenencia a NP (cualquier codificación).* El certificado es el
subconjunto. Se suma y se compara con \(T\).

*NP-completo en binario.* 3-SAT se reduce con una columna por variable
y una por cláusula, números de \(n + k\) dígitos, meta del orden de
\(10^{n+k}\).

*En unario: está en P.* La tabla `alcanza[s]` marca si alguna suma de
un subconjunto de los objetos vistos vale \(s\), para \(s = 0, \dots,
T\). Cada número recorre la tabla de derecha a izquierda:
\(O(nT)\) tiempo, \(O(T)\) memoria. En unario \(|I| \ge T\) (la meta
sola ya ocupa \(T\) símbolos) y \(|I| \ge n\), luego \(O(nT) =
O(|I|^2)\). Polinomial.

**PARTICIÓN.** ¿Se puede partir \(\{a_1, \dots, a_n\}\) en dos grupos
de la misma suma?

Es suma de subconjuntos con meta \(T = (\sum a_i)/2\), si la suma es
par. La misma tabla. En unario, \(T \le |I|\). **En P.**

**MOCHILA (decisión u optimización).** Objeto \(i\) pesa \(p_i\) y vale
\(v_i\), capacidad \(W\). ¿Hay un subconjunto de peso \(\le W\) y valor
\(\ge V\)? (O: maximizar el valor.)

Tabla por capacidad: \(\mathrm{dp}[i][c]\) = mejor valor con los
primeros \(i\) objetos y capacidad \(c\). Tiempo \(O(nW)\). Tabla por
valores: menor peso para cada valor exacto \(x \le \sum v_i\), tiempo
\(O(n \sum v_i) = O(n^2 v_{\max})\). En unario, \(W\), cada \(p_i\) y
cada \(v_i\) ocupan su valor en símbolos, así que \(W \le |I|\) y
\(v_{\max} \le |I|\). Las dos tablas son \(O(|I|^2)\) o \(O(n^2 |I|)\).
**En P.**

**3-PARTICIÓN.** Dados \(3q\) enteros \(a_1, \dots, a_{3q}\) y una meta
\(B\), con \(B/4 < a_i < B/2\) y \(\sum a_i = qB\), ¿se pueden
repartir en \(q\) grupos que sumen \(B\) cada uno? Las cotas fuerzan
grupos de exactamente tres.

Es NP-completo **aunque los números se escriban en unario**:
fuertemente NP-completo. No hay tabla \(O(\mathrm{poly}(q, B))\) que
lo resuelva, salvo que \(P = NP\). **No está en P.**

**MAKEPAN, \(m\) parte de la entrada.** \(n\) tareas de duraciones
\(t_i\), \(m\) máquinas iguales, minimizar la carga de la más cargada
(decisión: ¿hace \(\le L\)?).

Fuertemente NP-duro. La reducción desde 3-PARTICIÓN copia
\(t_i = a_i\), pone \(m = q\) y pregunta si el makespan es \(\le B\).
No agranda números. Como 3-PARTICIÓN ya es NP-completo en unario, el
makespan también. Con \(m\) fijo sí hay tabla \(O(T^{m-1})\),
pseudopolinomial en \(m\); con \(m\) libre esa tabla es exponencial en
la entrada. **No está en P.**

**TSP con distancias 1 y 2.** ¿Hay un ciclo hamiltoniano de costo
\(\le B\)? (O el de costo mínimo.)

NP-completo: desde ciclo hamiltoniano, \(d = 1\) en las aristas y
\(d = 2\) fuera. El grafo tiene ciclo hamiltoniano si y solo si
\(\mathrm{OPT} = n\). Las distancias son 1 y 2, ya chicas. Pasarlas a
unario cambia cada una de \(O(1)\) bits a 1 o 2 palitos: el tamaño de
la entrada sigue siendo \(\Theta(n^2)\). Held–Karp es \(O(n^2 2^n)\),
exponencial en el número de ciudades, no en el valor de las
distancias. **Sigue NP-completo; no está en P.**

Un problema sin números (3-SAT, vertex cover) es fuertemente NP-duro
sin más: sus únicos números son índices, que no pasan de \(|I|\). El
TSP con 1 y 2 cae en el mismo saco. La mochila no: su NP-completitud
necesita metas de \(n + k\) dígitos.

| problema | binario | unario | por qué |
|---|---|---|---|
| suma de subconjuntos | NP-completo | **P** | tabla \(O(nT)\), \(T \le \|I\|\) |
| partición | NP-completo | **P** | lo mismo, \(T = \mathrm{suma}/2\) |
| mochila | NP-completo / NP-duro | **P** | \(O(nW)\) o \(O(n^2 v_{\max})\) |
| 3-PARTICIÓN | NP-completo | **NP-completo** | fuerte: números chicos no salvan |
| makespan, \(m\) libre | NP-duro | **NP-duro** | copia 3-PARTICIÓN |
| TSP distancias 1 y 2 | NP-completo | **NP-completo** | el grafo, no los pesos |

## Cota mínima

**Exacto en unario.** Suma, partición y mochila tienen algoritmo
polinomial: la cota de abajo que importaba en binario (exponencial en
los bits) se cae. No se puede invocar NP-dureza para decir que no hay
algoritmo polinomial, porque el algoritmo está escrito.

3-PARTICIÓN, makespan con \(m\) libre y TSP 1-2 siguen NP-duros. Si
\(P \ne NP\), no hay algoritmo polinomial. Esa es la cota: ningún
exponente de \(|I|\) basta.

Hay un teorema que junta las dos cosas. Un algoritmo es
**pseudopolinomial** si corre en tiempo polinomial en \(|I|\) y en
\(\mathrm{Max}(I)\), el mayor número de la entrada. Escribir en unario
hace \(|I|_{\mathrm{una}} \ge \mathrm{Max}(I)\) y \(\le |I| \cdot
\mathrm{Max}(I)\), así que pseudopolinomial = polinomial en unario. Un
problema es **fuertemente NP-duro** si existe un polinomio \(p\) tal
que restringido a \(\mathrm{Max}(I) \le p(|I|)\) ya es NP-duro. Si un
problema fuertemente NP-duro tuviera algoritmo pseudopolinomial, el
restringido se resolvería en \(\mathrm{poly}(|I|, p(|I|))\), y
\(P = NP\). Por eso 3-PARTICIÓN, makespan con \(m\) libre y TSP 1-2
**no** tienen tabla estilo \(O(nT)\) que los resuelva.

**Aproximación.** El FPTAS de la mochila sigue existiendo. El makespan
con \(m\) libre no tiene FPTAS si \(P \ne NP\) (el óptimo es entero y
\(\le n\,\mathrm{Max}(I)\); un FPTAS con \(\varepsilon\) bastante
chico resolvería exacto en pseudopolinomio). El TSP métrico, ya con
distancias 1 y 2, tampoco tiene FPTAS. Nada de eso cambia al pasar a
unario: la NP-dureza fuerte no depende de cómo se pinten los palitos,
porque los números ya eran chicos.

## (a) Quién queda en P

**Suma, partición, mochila: sí.** Correctitud de la tabla de suma: se
invariante que, tras procesar \(a_1, \dots, a_i\), `alcanza[s]` vale
si y solo si algún subconjunto de esos \(i\) números suma \(s\). Al
procesar \(a_{i+1}\), las sumas nuevas son las viejas más \(a_{i+1}\),
y se recorre \(s\) de \(T\) hacia abajo para no usar el número dos
veces. Al final, `alcanza[T]` decide. Partición llama a eso con
\(T = \mathrm{suma}/2\). Mochila: \(\mathrm{dp}[i][c] =
\max(\mathrm{dp}[i-1][c],\, \mathrm{dp}[i-1][c-p_i] + v_i)\) si
\(p_i \le c\). El óptimo es \(\mathrm{dp}[n][W]\). Recorrer las filas
hacia atrás reconstruye el conjunto.

**3-PARTICIÓN: no.** Fuertemente NP-completo. La entrada unaria de
números polinomiales en \(q\) ya decide un problema NP-completo. Una
tabla \(O(qB)\) lo pondría en P y tumbaría \(P \ne NP\).

**Makespan con \(m\) libre: no.** Teorema: es fuertemente NP-duro. La
demostración es la reducción del inciso (b), abajo. Con \(m = 2\) el
problema es partición, que **sí** cae en P en unario; el \(m\) tiene
que viajar en la entrada.

**TSP 1 y 2: no.** Ciclo hamiltoniano \(\le_p\) TSP con esas
distancias, y el tamaño no se mueve al escribir 1 y 2 con palitos.

![TSP con distancias 1 y 2: unario no achica el grafo](figuras/ejercicio-07-tsp.png)

Cinco ciudades, las aristas sólidas pesan 1 y las punteadas 2. El
óptimo es el ciclo de 1s, costo 5. Held–Karp sigue mirando
\(2^5\) subconjuntos, no el valor 1 o 2. El unario no borra
combinatoria.

## (b) Las dos reducciones, la salida en unario

Una reducción polinomial tiene que escribir la instancia de llegada en
tiempo polinomial en el tamaño de la de salida. Si la salida se pide
en unario, ese tiempo es por lo menos el número de palitos que se
escriben.

**3-SAT \(\to\) suma: deja de ser polinomial.**

Construcción. \(n\) variables, \(k\) cláusulas. Por cada variable,
dos números \(y_i, z_i\) (el literal y su negación). Por cada
cláusula, dos holguras \(g_j\) (un 1) y \(h_j\) (un 2). Cada número
tiene \(n + k\) dígitos en base 10: columnas de variables con meta 1,
columnas de cláusulas con meta 4. En cualquier subconjunto, ninguna
columna suma más de \(6 < 10\): no hay acarreos, y la suma vale \(T\)
si y solo si cada columna suma su dígito.

En decimal se escriben \(O((n + k)^2)\) dígitos: polinomial en el
tamaño de la fórmula. La meta vale del orden de \(10^{n+k}\). En
**unario**, hay que escribir \(T\) palitos, y otros \(O(10^{n+k})\)
para el resto de los números. Eso es exponencial en \(n + k\). La
reducción **no** es polinomial.

![3-SAT → suma: polinomial en decimal, no en unario](figuras/ejercicio-07-reduccion.png)

Para \((x_1 \lor x_2 \lor \lnot x_3) \land (\lnot x_1 \lor x_2 \lor
x_3)\) sale \(T = 11144\): cinco dígitos, once mil palitos. Con más
variables, \(10^{n+k}\) palitos contra una fórmula de \(O(nk)\)
símbolos.

Eso no es un accidente. Si hubiera una reducción polinomial de 3-SAT a
suma con meta \(T \le p(|\varphi|)\) para un polinomio \(p\), la tabla
\(O(mT)\) decidiría 3-SAT en tiempo polinomial (en binario ya, y en
unario más todavía) y \(P = NP\). Toda reducción de 3-SAT a suma, si
\(P \ne NP\), **tiene** que producir una meta exponencial. Pedirla en
unario obliga a escribir esa exponencial.

**3-PARTICIÓN \(\to\) makespan: sigue polinomial.**

Construcción. Instancia \(a_1, \dots, a_{3q}\), \(B\). Tareas
\(t_i = a_i\), \(m = q\) máquinas, umbral \(L = B\). Se copian los
números; el mayor de la salida es \(\max(\max_i a_i, q)\).

*Si hay 3-partición.* Cada grupo de tres que suma \(B\) va a una
máquina. Makespan \(B\).

*Si el makespan es \(\le B\).* Las \(q\) máquinas cargan en total
\(qB\), y ninguna más de \(B\): cada una carga exactamente \(B\). Las
cotas \(B/4 < a_i < B/2\) fuerzan tres tareas por máquina. Es una
3-partición.

En unario, el tamaño de la salida es \(\sum t_i + m + B = qB + q + B\),
lineal en el tamaño unario de la entrada (\(\sum a_i + B = qB + B\)).
Escribirla cuesta tiempo lineal. **Sigue siendo polinomial.**

![3-PARTICIÓN → makespan: copia, no agranda](figuras/ejercicio-07-makespan.png)

Los seis números \(6, 6, 7, 7, 7, 7\) con \(B = 20\) se copian como
seis tareas y dos máquinas. Cada máquina carga \(6+7+7 = 20\). Los
palitos de la salida son los mismos palitos de la entrada, más \(m\).

La diferencia de las dos reducciones es esa: una **inventa** números
exponenciales (tiene que hacerlo, si \(P \ne NP\)); la otra **copia**
números que ya eran chicos.

## (c) El FPTAS de la mochila en unario

El FPTAS redondea \(v'_i = \lfloor n v_i / (\varepsilon v_{\max})
\rfloor\) (después de tirar los objetos con \(p_i > W\)) y resuelve
exacto la tabla por valores redondeados. Devuelve un conjunto
factible: los pesos no se tocaron.

**Correctitud (razón \(1 - \varepsilon\)).** \(v_i - \mu < \mu v'_i
\le v_i\) con \(\mu = \varepsilon v_{\max}/n\). Sea \(S\) lo que
devuelve y \(S^*\) un óptimo, los dos entre los que caben. \(S\) es
óptimo para \(v'\), luego \(v'(S) \ge v'(S^*)\). Encadenando,

\[
v(S) \ge \mu v'(S) \ge \mu v'(S^*) > v(S^*) - |S^*|\mu \ge
\mathrm{OPT} - n\mu = \mathrm{OPT} - \varepsilon v_{\max}.
\]

El objeto más valioso **cabe solo** (los que no caben se tiraron), así
que \(v_{\max} \le \mathrm{OPT}\) y \(v(S) > (1-\varepsilon)\,
\mathrm{OPT}\).

**Tiempo.** Cada \(v'_i \le \lfloor n/\varepsilon \rfloor\), la suma
de redondeados es \(O(n^2/\varepsilon)\), la tabla hace \(n\) pasadas:
\(O(n^3/\varepsilon)\). No depende de \(v_{\max}\).

**Qué cambia en unario.** Nada de la demostración usa la
codificación. El FPTAS sigue siendo un FPTAS: polinomial en \(|I|\) y
en \(1/\varepsilon\). Lo que cambia es que **ya no hace falta** para
poner la mochila en P. La tabla exacta \(O(n^2 v_{\max})\) es
polinomial porque \(v_{\max} \le |I|\). El FPTAS es un algoritmo
correcto y a veces más barato (si \(v_{\max} \gg n/\varepsilon\) y
solo se pide \(1-\varepsilon\)), pero redundante como certificado de
pertenencia a P.

![en unario la tabla exacta ya es polinomial](figuras/ejercicio-07-fptas.png)

La verde es el tamaño unario. La azul, la tabla exacta, pegada a un
polinomio de esa verde. La roja, el FPTAS con \(\varepsilon = 1/2\),
plana en \(v_{\max}\): útil como aproximación, innecesaria para ser
polinomial.

Hay una lectura al revés, que también vale y no se contradice. Un
FPTAS con \(\varepsilon = 1/(n v_{\max} + 1)\) acierta el óptimo
entero (porque \(\mathrm{OPT} \le n v_{\max}\), y el error es menor
que 1). El tiempo es polinomial en \(n\) y en \(n v_{\max}\), o sea
pseudopolinomial, o sea polinomial en unario. Es otra forma de poner
la mochila en P, más lenta que la tabla directa. En binario esa misma
cuenta **no** es polinomial: \(v_{\max}\) es exponencial en los bits.

## Demostración de correctitud

**(a).** Unario \(\Rightarrow\) \(\mathrm{Max}(I) \le |I|\). Toda
tabla polinomial en \(n\) y \(\mathrm{Max}(I)\) es polinomial en
\(|I|\). Suma, partición y mochila tienen esa tabla, con el invariante
de arriba; quedan en P. 3-PARTICIÓN es NP-completo restringido a
números polinomiales; el makespan hereda esa restricción por copia; el
TSP 1-2 es NP-completo con \(\mathrm{Max}(I) = 2\). Los tres quedan
fuera de P si \(P \ne NP\).

**(b).** Reducción polinomial = escribir la llegada en
\(\mathrm{poly}(|\mathrm{origen}|)\). 3-SAT \(\to\) suma produce
\(T = \Theta(10^{n+k})\); unario pide \(\Theta(10^{n+k})\) símbolos:
no polinomial. 3-PARTICIÓN \(\to\) makespan produce una lista de la
misma suma y un \(m = q\); unario de la salida lineal en el unario de
la entrada: polinomial. Las dos direcciones de correctitud no usan la
codificación, solo la igualdad de las sumas.

**(c).** El FPTAS no menciona bits. Sigue correcto con razón
\(1-\varepsilon\) y tiempo \(O(n^3/\varepsilon)\). En unario la mochila
exacta ya está en P, así que el esquema deja de ser el único camino
polinomial.

## Complejidad temporal y espacial

Todo medido en el tamaño unario \(|I|\), salvo cuando se compara.

| | tiempo | memoria | en unario |
|---|---|---|---|
| suma, tabla `alcanza` | \(O(nT)\) | \(O(T)\) | \(O(\|I\|^2)\) tiempo, \(O(\|I\|)\) memoria |
| partición | \(O(n \sum a_i)\) | \(O(\sum a_i)\) | igual |
| mochila, capacidad | \(O(nW)\) | \(O(nW)\) | \(O(\|I\|^2)\) |
| mochila, valores | \(O(n \sum v_i)\) | \(O(n \sum v_i)\) | \(O(n^2 \|I\|)\) |
| FPTAS mochila | \(O(n^3/\varepsilon)\) | \(O(n^2/\varepsilon)\) | polinomial en \(\|I\|\) y \(1/\varepsilon\) |
| 3-SAT \(\to\) suma, decimal | \(O((n+k)^2)\) | \(O((n+k)^2)\) | — |
| 3-SAT \(\to\) suma, unario | \(\Theta(10^{n+k})\) | \(\Theta(10^{n+k})\) | **no** polinomial |
| 3-PARTICIÓN \(\to\) makespan | \(O(q)\) | \(O(q)\) | lineal en \(\|I\|\) |
| 3-PARTICIÓN exacto | NP-duro | — | sigue NP-completo |
| makespan, \(m\) libre | NP-duro | — | sigue NP-duro |
| makespan, \(m\) fijo | \(O(n T^{m-1})\) | \(O(T^{m-1})\) | polinomial para cada \(m\) |
| TSP 1-2, Held–Karp | \(O(n^2 2^n)\) | \(O(n 2^n)\) | exponencial en las ciudades |
| TSP 1-2 decisión | NP-completo | — | sigue NP-completo |

`ejercicio-07.py` comprueba las tablas contra fuerza bruta, que la
reducción de la fórmula de tres variables produce \(T = 11144\), que
\(\{6,6,7,7,7,7\}\) es una 3-partición de makespan 20, y que el TSP
de \(C_5\) con distancias 1 en el ciclo vale 5.


