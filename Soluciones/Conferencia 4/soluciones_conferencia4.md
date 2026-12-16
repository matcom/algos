# Conferencia 4: análisis amortizado — Soluciones de los ejercicios

Diseño y Análisis de Algoritmos · Ciencia de la Computación · MatCom · 2026

> **Cómo está hecho.** Leí las 15 páginas de la conferencia como imagen (fórmulas, figuras, código y salidas incluidos). Las soluciones usan los métodos de la propia conferencia (agregado, contabilidad y potencial) y sus lemas. Todo lo que se puede comprobar con código está comprobado con `verificacion_c4.py` (también en el apéndice B, con su salida en el A). Las figuras están en `img/`; para verlas, deja esa carpeta junto al `.md`.
>
> **Convenciones.** El costo amortizado de la operación $i$ con potencial $\Phi$ es $\hat c_i=c_i+\Phi_i-\Phi_{i-1}$, y $\sum c_i\le\sum\hat c_i$ siempre que $\Phi_m\ge\Phi_0$. En cada ejercicio digo qué se cuenta como costo real.

**Resumen de resultados**

| # | Resultado |
|---|---|
| 1 | $\Phi=2n-C$ si $2n\ge C$ y $\Phi=C/2-n$ si no: costo amortizado $\le3$. Reducir a la mitad cuando queda a la mitad cuesta $\Theta(n)$ por operación con la secuencia append, pop, append, pop… desde un arreglo lleno. |
| 2 | Desde $10\dots0$, alternar decrementar e incrementar cuesta exactamente $k$ por operación. Solo con incrementos, $\Phi=\#\text{unos}$ da costo amortizado 2. |
| 3 | La mudanza de **todo** cuesta $\Theta(n)$ por extracción alternando extremos. Mudando solo **la mitad** y con $\Phi=3\lvert\ell-r\rvert$, el costo amortizado es $\le4$. |
| 4 | Subir a la raíz sobre el camino, accediendo $1,\dots,n$: exactamente $\frac{(n-1)(n+2)}2=\Theta(n^2)$ rotaciones, y el árbol vuelve a ser el camino. |
| 5 | Sin incrementar en los empates los rangos son siempre 0: profundidad hasta $n-1$. Con compresión deja de valer la **propiedad 1**, y con ella la cuenta por grupos. |
| 6 | Unión por tamaño: $\text{profundidad}(x)\le\log_2\text{tamaño}(\text{árbol de }x)$. Cada vez que $x$ baja un nivel, su árbol al menos se duplica. |
| 7 | $A_2(j)=2^{j+1}(j+1)-1$. Para $n=2^{16}$: $\log^*=4$, $\alpha=4$. Para $n=2^{65536}$: $\log^*=5$, pero $\alpha=4$. |
| 8 | Un *vector* en un ciclo de tiempo real: el amortizado acota la suma, no la operación. Repartiendo la mudanza, el máximo por *append* baja de 131 073 a 3 escrituras. |

---

## Ejercicio 1

**Enunciado.** Un arreglo dinámico que duplica su capacidad al llenarse y la reduce a la mitad cuando queda a un cuarto. Encuentra un potencial y demuestra $O(1)$ amortizado. Luego explica por qué reducir a la mitad cuando queda a la mitad no funciona: da una secuencia que cueste $\Theta(n)$ por operación.

### Modelo

El arreglo tiene $n$ elementos y capacidad $C$ (empieza en $C=n=0$). Costo real = escrituras de elemento: cada copia cuesta 1 y añadir o quitar un elemento cuesta 1.

- **append.** Si $n=C$, se pide capacidad $\max(1,2C)$ y se copian los $n$ elementos. Después se escribe el nuevo.
- **pop.** Se quita el último ($n\to n-1$). Si ahora $4n=C$ (con $C\ge4$), la capacidad pasa a $C/2$ y se copian los $n$ elementos que quedan.

### Potencial

$$\Phi=\begin{cases}2n-C & \text{si } 2n\ge C\ \ (\text{zona alta})\\[2pt] C/2-n & \text{si } 2n<C\ \ (\text{zona baja})\end{cases}$$

Mide lo lejos que está el arreglo de la mitad de capacidad: lo que falta para que la próxima mudanza se pague. Es $\ge0$ y $\Phi_0=\Phi(0,0)=0$.

### Análisis por casos

| operación | caso | costo real | $\Delta\Phi$ | amortizado |
|---|---|---|---|---|
| append | sin duplicar, zona alta | 1 | $+2$ | 3 |
| append | sin duplicar, zona baja y sigue baja | 1 | $-1$ | 0 |
| append | sin duplicar, zona baja y pasa a alta ($C\in\{2n+1,2n+2\}$) | 1 | $+\tfrac12$ o $-1$ | $\le\tfrac32$ |
| append | duplica ($n=C\ge1$) | $n+1$ | $2-n$ | 3 |
| append | primer append ($C=0$) | 1 | $+1$ | 2 |
| pop | sin reducir, alta→alta | 1 | $-2$ | $-1$ |
| pop | sin reducir, alta→baja ($C\in\{2n-1,2n\}$) | 1 | $+1$ o $-\tfrac12$ | $\le2$ |
| pop | sin reducir, zona baja | 1 | $+1$ | 2 |
| pop | reduce, $C\ge8$ (queda $n'=C/4$) | $n'+1$ | $1-n'$ | 2 |
| pop | reduce, $C=4$ | 2 | 0 | 2 |

Detalle de las dos filas que cuestan $\Theta(n)$:

- **Duplicar.** Antes, $n=C$: $\Phi=2n-C=n$. Después, $C'=2C$ y $n+1$ elementos, $2(n+1)\ge C'$: $\Phi'=2(n+1)-2n=2$. Costo amortizado: $(n+1)+(2-n)=3$.
- **Reducir ($C\ge8$).** Antes, $n=n'+1=C/4+1$, zona baja: $\Phi=C/2-n=n'-1$. Después, $C'=C/2=2n'$, zona alta: $\Phi'=2n'-C'=0$. Costo amortizado: $(n'+1)+(0-(n'-1))=2$.

Todos son $\le3$. Como $\Phi\ge0=\Phi_0$,
$$\sum_{i=1}^m c_i\ \le\ \sum_{i=1}^m\hat c_i\ \le\ 3m. \qquad ∎$$

**Por qué funciona.** Justo después de una mudanza el potencial vale 0 o 2: el arreglo queda a la mitad de capacidad, y hacen falta del orden de $C/2$ operaciones para llenarlo o vaciarlo hasta el umbral. El hueco entre "duplicar al 100 %" y "reducir al 25 %" es la **histéresis** que paga la mudanza.

### Reducir "cuando queda a la mitad" no funciona

Política: tras un pop, si $2n=C$, se reduce a $C/2$ copiando $n$ elementos.

**Secuencia.** Se hacen $n=2^k$ appends (el arreglo queda lleno, $C=n$). Luego se repite $n$ veces: append, pop.

- append: el arreglo está lleno, se duplica ($C=2n$) y cuesta $n+1$.
- pop: queda $n$ elementos en capacidad $2n$, o sea $2n_{\text{nuevo}}=C$: se reduce a $C=n$ y cuesta $1+n$. El arreglo vuelve a estar **lleno**.

Cada una de las $2n$ operaciones cuesta $\ge n$, así que el total es $\ge2n^2$ en $3n$ operaciones: $\Theta(n)$ por operación. Con la política del cuarto, la misma secuencia cuesta $\approx1.67$ por operación.

| $n$ | costo/op (mitad) | costo/op (cuarto) |
|---|---|---|
| 16 | 12.0 | 1.65 |
| 256 | 172.0 | 1.67 |
| 4 096 | 2 732.0 | 1.67 |
| 16 384 | 10 924.0 | 1.67 |

(Por la cuenta anterior, $\approx\tfrac23n$ para la política de la mitad.)

![Costo por operación en el adversario](img/c4_ej1_arreglo.png)

**Comprobación.** Con la política del cuarto, 11 secuencias (aleatorias con $p=0.45,\dots,0.7$, subidas y bajadas hasta $s/8$, oscilaciones alrededor de los umbrales) y 111 014 operaciones: el costo amortizado quedó siempre en $[-1,3]$, $\Phi\ge0$ y costo total $\le3m$.

---

## Ejercicio 2

**Enunciado.** Un contador binario de $k$ bits con incrementar y decrementar. Muestra una secuencia que cuesta $\Theta(k)$ por operación. ¿Qué cambia si solo se incrementa?

**Costo real:** bits que cambian. Incrementar con $t$ unos al final cuesta $t+1$ (los $t$ unos pasan a 0 y el siguiente 0 pasa a 1). Decrementar con $z$ ceros al final cuesta $z+1$ (los $z$ ceros pasan a 1 y el siguiente 1 pasa a 0).

### Una secuencia que cuesta $k$ por operación

Partimos del valor $10\dots0$ ($=2^{k-1}$) y alternamos **decrementar, incrementar, decrementar, …**

- decrementar $10\dots0\to01\dots1$: $k-1$ ceros pasan a 1 y el 1 pasa a 0: **$k$ cambios**;
- incrementar $01\dots1\to10\dots0$: $k-1$ unos pasan a 0 y el 0 pasa a 1: **$k$ cambios**.

Cada operación cuesta exactamente $k$ (nunca hay desbordamiento ni valor negativo).

Llegar a $10\dots0$ desde 0 cuesta $<2^k$ con $2^{k-1}$ incrementos (por el análisis siguiente, a lo sumo 2 por incremento). Con $m=2^{k-1}$ pares de operaciones alternadas, el total es $\approx(k+1)2^k$ sobre $\tfrac32\cdot2^{k}$ operaciones, es decir, $\tfrac23(k+1)=\Theta(k)$ por operación:

| $k$ | operaciones | costo medio total | costo en el tramo alternado |
|---|---|---|---|
| 8 | 384 | 6.00 | 8.0 |
| 12 | 6 144 | 8.67 | 12.0 |
| 16 | 98 304 | 11.33 | 16.0 |
| 20 | 1 572 864 | 14.00 | 20.0 |

![Costo medio acumulado](img/c4_ej2_contador.png)

### Solo incrementos

Con $\Phi=$ número de bits en 1: un incremento con $t$ unos al final cuesta $t+1$ y cambia $\Phi$ en $1-t$ ($t$ unos se apagan y uno se enciende). Costo amortizado:
$$\hat c=(t+1)+(1-t)=2.$$
$\Phi\ge0=\Phi_0$, así que $m$ incrementos cuestan $\le2m$. (Si el contador se desborda, todos los bits pasan a 0: cuesta $k$ y $\Delta\Phi=-k$, amortizado 0.) Lo comprobé en $2^{k+1}$ incrementos para $k=8$ y $16$: amortizado $\le2$, costo medio $1.992$ y $2.000$.

**Qué se rompe con los decrementos.** El potencial "número de unos" no sirve: decrementar $10000000\to01111111$ cuesta 8 y sube $\Phi$ de 1 a 7 ($\Delta\Phi=k-2$), amortizado $2k-2$. Y ningún otro potencial puede servir: con $\Phi\ge0$ y $\Phi_0=0$ la desigualdad $\sum c_i\le\sum\hat c_i$ contradiría la secuencia anterior, que cuesta $\Theta(k)$ por operación.

---

## Ejercicio 3

**Enunciado.** Implementa una cola doble (con inserción y extracción por los dos extremos) usando dos pilas, y analízala. ¿Qué hay que cambiar en la mudanza para que siga siendo $O(1)$ amortizado?

### Diseño

Dos pilas: $L$ (frente; su tope es el elemento del frente) y $R$ (fondo; su tope es el último). La cola doble $d_1,\dots,d_n$ se lee recorriendo $L$ de tope a base y luego $R$ de base a tope.

- `push_front` y `push_back`: un push en $L$ o en $R$. Costo 1.
- `pop_front`: si $L$ está vacía hay que **mudar**; luego un pop de $L$. `pop_back` es simétrica.
- Costo real: número de push y pop sobre pilas.

### Por qué la mudanza de la cola no sirve

La mudanza de la conferencia pasa *todos* los elementos de una pila a la otra ($2k$ operaciones). Con una cola doble hay un adversario: se meten $n$ elementos por el fondo y se extrae alternando frente y fondo. Cada extracción encuentra la pila que necesita vacía y muda casi todo:

| $n$ | total (mudar todo) | por extracción | total (mudar la mitad) | por extracción |
|---|---|---|---|---|
| 100 | 10 200 | 102.0 | 400 | 4.00 |
| 400 | 160 800 | 402.0 | 1 600 | 4.00 |
| 1 600 | 2 563 200 | 1 602.0 | 6 400 | 4.00 |
| 3 200 | 10 246 400 | 3 202.0 | 12 800 | 4.00 |

$\Theta(n^2)$ en total para vaciar la cola, es decir, $\Theta(n)$ por operación.

### El cambio: mudar solo la mitad

Cuando $L$ está vacía y $R$ tiene $k\ge1$ elementos (sea $h=\lceil k/2\rceil$):

1. pasar los $k-h$ de arriba de $R$ a una pila **temporal** $T$;
2. pasar los $h$ de abajo de $R$ a $L$ (se invierten: el del frente queda arriba, como corresponde);
3. devolver $T$ a $R$ (se invierte otra vez: queda en su orden original).

Resultado: $\lvert L\rvert=\lceil k/2\rceil$, $\lvert R\rvert=\lfloor k/2\rfloor$. Costo $2(k-h)+2h+2(k-h)=2k+2\lfloor k/2\rfloor\le3k$. La mudanza de $L$ a $R$ es simétrica.

La pila temporal $T$ guarda a lo sumo $\lfloor k/2\rfloor$ elementos y está vacía entre operaciones. No encontré una mudanza por la mitad con solo $L$, $R$ y $O(1)$ celdas extra, y hay una razón: para sacar la mitad de abajo de $R$ hay que apartar la de arriba en algún sitio, y el único otro sitio ($L$) tiene que recibir la de abajo. Con la pila temporal las dos pilas siguen siendo las únicas que guardan elementos de forma permanente.

### Análisis por potencial

$$\Phi=3\,\lvert\ell-r\rvert,\qquad \ell=\lvert L\rvert,\ r=\lvert R\rvert.$$
Es $\ge0$ y $\Phi_0=0$. Mide el desequilibrio: lo que hay que pagar para volver a equilibrar.

- **push** (cualquier lado): costo 1, $\Delta\Phi\le3$: amortizado $\le4$.
- **pop sin mudanza:** costo 1, $\Delta\Phi\le3$: amortizado $\le4$.
- **pop con mudanza** ($\ell=0$, $r=k$): antes $\Phi=3k$. Costo real $\le(2k+2\lfloor k/2\rfloor)+1\le3k+1$. Después de mudar y hacer el pop, $\lvert\ell-r\rvert\le1$ (vale 1 si $k$ es par y 0 si es impar), luego $\Phi'\le3$. Amortizado:
$$\hat c\le(3k+1)+3-3k=4.$$

En todos los casos $\hat c\le4$, así que $m$ operaciones cuestan $\le4m$. ∎

![Costo por extracción y total](img/c4_ej3_deque.png)

**Comprobación.** 60 000 operaciones aleatorias en cada modo contra `collections.deque`: contenido idéntico. Costo amortizado máximo con $\Phi=3\lvert\ell-r\rvert$: **4** en el modo "mitad" y 226 en el modo "todo" (que no tiene cota).

---

## Ejercicio 4

**Enunciado.** Demuestra que, empezando desde un camino de $n$ nodos, acceder a las claves $1,\dots,n$ en orden cuesta $\Theta(n^2)$ en total con subir a la raíz.

**Costo:** rotaciones (como en la conferencia; aquí ningún acceso es a la raíz, así que no hace falta el "1").

### Notación

$P(a,b)$ es el **camino izquierdo** con claves $a..b$: raíz $b$ y cada clave hija izquierda de la siguiente ($P(a,b)=\emptyset$ si $a>b$). El árbol inicial es $P(1,n)$.

**Lema R.** Si se sube el nodo $a$ de $P(a,b)$ a la raíz con rotaciones simples, el resultado es el árbol con raíz $a$, sin hijo izquierdo, y subárbol derecho $P(a+1,b)$. Cuesta $b-a$ rotaciones (la profundidad de $a$).

*Demostración.* Tras $j$ rotaciones ($0\le j\le b-a-1$), el árbol es el camino $b,b-1,\dots,a+j+1$ cuyo último nodo tiene por hijo izquierdo al subárbol $S_j$: raíz $a$ con subárbol derecho $P(a+1,a+j)$ ($S_0$ es solo $a$). Rotar $a$ sobre su padre $p=a+j+1$ hace $p.izq\leftarrow a.der=P(a+1,a+j)$ y $a.der\leftarrow p$, es decir, $a$ queda con subárbol derecho $P(a+1,a+j+1)$: es $S_{j+1}$. Tras $b-a$ rotaciones $a$ es la raíz. ∎

### Estado antes de cada acceso

Sea $T_1=P(1,n)$ y, para $2\le k\le n$,
$$T_k=\big[\text{raíz }k-1;\ \text{izquierdo }P(1,k-2);\ \text{derecho }P(k,n)\big].$$

**Afirmación.** Si el árbol es $T_k$ antes de acceder a $k$, el acceso cuesta $n-k+1$ rotaciones ($n-1$ si $k=1$) y deja $T_{k+1}$ (y $T_1$ tras acceder a $n$).

*Demostración.*

- $k=1$: el árbol es $P(1,n)$. Por el lema R, cuesta $n-1$ y queda raíz 1 con derecho $P(2,n)$, que es $T_2$.
- $2\le k\le n$: $k$ está en el subárbol derecho $P(k,n)$ de la raíz $k-1$. Por el lema R se sube $k$ a la raíz de ese subárbol con $n-k$ rotaciones, y queda con derecho $P(k+1,n)$. Ahora $k$ es hijo derecho de $k-1$: una rotación más. $k-1$ pierde su hijo derecho (que era $k$, ahora raíz) y $k$ queda con **hijo izquierdo $k-1$**, cuyo único subárbol es $P(1,k-2)$: es decir, $P(1,k-1)$. El resultado es raíz $k$, izquierdo $P(1,k-1)$, derecho $P(k+1,n)$: $T_{k+1}$. Costo: $(n-k)+1=n-k+1$.
- $k=n$: el derecho $P(n,n)$ es el nodo $n$ solo (cero rotaciones en el lema); una rotación; resulta raíz $n$ con izquierdo $P(1,n-1)$: $P(1,n)=T_1$. ∎

### Total

$$\sum_{k=1}^{n}\text{costo}_k=(n-1)+\sum_{k=2}^{n}(n-k+1)=(n-1)+\frac{n(n-1)}2=\frac{(n-1)(n+2)}2=\Theta(n^2).$$

Como tras $n$ accesos el árbol vuelve a ser el camino, **cada ronda** cuesta lo mismo: $m$ accesos cuestan $\approx m\cdot\tfrac n2$, o sea $\Theta(n)$ por acceso: subir a la raíz no tiene cota $O(\log n)$ amortizada. ∎

La conferencia lo ve en la tabla: $n/2+\tfrac12-\tfrac1n$ rotaciones por acceso ($50.5$ para $n=100$, $400.5$ para $n=800$).

**Comprobación** con el código de la conferencia (`subir_a_la_raiz`, `camino`, `buscar`): la forma del árbol antes de cada acceso coincide con $T_k$, el costo del acceso $k$ es $n-k+1$ ($n-1$ para $k=1$) y tras $n$ accesos vuelve el camino, para $n=2,3,5,8,12,30,60$. Además:

| $n$ | total (subir a la raíz) | $(n-1)(n+2)/2$ | por acceso | total (splay) | por acceso |
|---|---|---|---|---|---|
| 10 | 54 | 54 | 5.4 | 28 | 2.80 |
| 100 | 5 049 | 5 049 | 50.5 | 416 | 4.16 |
| 400 | 80 199 | 80 199 | 200.5 | 1 732 | 4.33 |

![Rotaciones por acceso y total por ronda](img/c4_ej4_accesos.png)

El splay sobre la misma secuencia es casi constante por acceso: el caso zig-zig, rotando primero el padre, deshace el camino.

---

## Ejercicio 5

**Enunciado.** Union-find con unión por rango, pero olvidando incrementar el rango cuando los dos rangos empatan. ¿Qué profundidad pueden alcanzar los árboles? Si además hay compresión, ¿cuál de las tres propiedades del rango de la sección 8 deja de valer, y qué parte de la demostración cae con ella?

### Profundidad

Todos los rangos empiezan en 0 y solo se incrementan en un empate, que ahora no incrementa: **el rango vale 0 para siempre**. En `union`, la condición `rango[a] < rango[b]` nunca se cumple y siempre ocurre `padre[b] = a`: es la unión **sin criterio**, con el padre elegido por el orden de los argumentos.

La profundidad llega a $n-1$, el máximo posible: la secuencia `union(i+1, i)` para $i=0,\dots,n-2$ cuelga cada raíz vieja de la nueva y forma una cadena.

| $n$ | profundidad (olvida) | (rango) | (tamaño) |
|---|---|---|---|
| 16 | 15 | 1 | 1 |
| 256 | 255 | 1 | 1 |
| 4 096 | 4 095 | 1 | 1 |
| 8 192 | 8 191 | 1 | 1 |

![Profundidad tras construir la cadena](img/c4_ej5_rango_olvidado.png)

Con compresión, esa cadena existe igual hasta el primer `find`: para $n=4096$ la profundidad es 4 095, el primer `find(0)` recorre 4 095 punteros y el segundo 1. La compresión repara el camino después de pagarlo.

### Qué propiedad deja de valer

Las tres propiedades de la sección 8:

1. si $x$ no es raíz, $\text{rango}(x)<\text{rango}(\text{padre}(x))$;
2. un nodo que llega a rango $r$ es raíz de un árbol con $\ge2^r$ nodos;
3. hay a lo sumo $n/2^r$ nodos de rango $r$.

**Deja de valer la propiedad 1.** Tras la primera unión, el hijo tiene rango 0 y el padre también 0. Lo comprobé tras 12 288 operaciones aleatorias con compresión: con la unión por rango correcta, **0** nodos violan la propiedad 1; con el rango olvidado, **3 957** nodos la violan.

Las propiedades 2 y 3 siguen cumpliéndose, pero vacías: el único rango presente es 0, el árbol de un nodo tiene $\ge2^0$ nodos y hay $n\le n/2^0$ nodos de rango 0. La demostración de la propiedad 3 usa la propiedad 1 ("el rango de $v$ sería mayor que $r$"), así que esa demostración ya no vale, aunque su conclusión sea trivialmente cierta.

### Qué parte de la cota $O((m+n)\log^*n)$ cae

La propiedad 1 se usa en dos sitios de la cuenta por grupos:

- **Lo que paga la operación.** "Los rangos crecen estrictamente al subir, así que el grupo cambia a lo sumo una vez por grupo; cada `find` paga a lo sumo $\log^*n+2$ pasos". Con rangos constantes todo el camino está en el mismo grupo, y no hay cota para los pasos "de dentro del grupo".
- **Lo que pagan los nodos.** "Cada vez que se le cobra a $x_i$, el rango de su padre sube al menos 1; tras $2^k$ cobros el padre está en otro grupo". Ahora el rango del padre **nunca** sube: un nodo puede recibir cobros sin límite, y el total $n(\log^*n+1)$ no se deduce.

Además, el rango deja de ser cota de la altura, que es lo que daba sentido a los grupos. No es solo un fallo de la demostración: la compresión sin ningún criterio de unión cuesta $\Theta(\log n)$ amortizado en el peor caso (resultado de Tarjan y van Leeuwen, que cito sin demostrar), y no $O(\log^*n)$.

---

## Ejercicio 6

**Enunciado.** Demuestra que la unión por tamaño (colgar el árbol con menos nodos del que tiene más) también garantiza profundidad $O(\log n)$ sin compresión.

**Enunciado preciso.** En cualquier momento, para todo nodo $x$,
$$\text{profundidad}(x)\ \le\ \log_2\big(\text{tamaño del árbol de }x\big)\ \le\ \log_2 n.$$

**Demostración.** Por inducción sobre el número de uniones. Sin compresión, la única operación que cambia la estructura es `union`, y solo cambian los padres de las raíces.

- *Base.* Cada nodo es un árbol de un solo nodo: profundidad $0\le\log_21$.
- *Paso.* Se unen dos árboles de tamaños $s\le s'$ (si hay empate, se elige cualquiera): el de tamaño $s$ cuelga de la raíz del de tamaño $s'$. Los nodos del árbol de tamaño $s'$ conservan su profundidad, y su árbol crece, así que la cota se sigue cumpliendo. Los nodos $x$ del árbol que cuelga bajan **exactamente un nivel**:
$$\text{prof}'(x)=\text{prof}(x)+1\ \le\ \log_2 s+1=\log_2(2s)\ \le\ \log_2(s+s')=\log_2(\text{tamaño nuevo}),$$
usando $s\le s'$ para $2s\le s+s'$. ∎

Como el tamaño de un árbol nunca pasa de $n$, la profundidad es $\le\log_2n$: `find` cuesta $O(\log n)$ y $m$ operaciones $O(m\log n)$.

**Intuición.** Un nodo solo baja un nivel cuando su árbol se une a otro **al menos igual de grande**, así que cada vez que baja, el árbol en que está al menos se duplica. Empieza en 1 y no puede pasar de $n$: baja a lo sumo $\log_2n$ veces.

**Comprobación.** Para $n=2^4,\dots,2^{13}$: uniones al azar entre pares de elementos y la secuencia binomial (la peor), sin compresión. El invariante `profundidad(x) <= log2(tamaño)` se verificó para todos los nodos tras cada unión muestreada.

| $n$ | profundidad máx. (aleatorio) | profundidad máx. (binomial) | $\log_2n$ |
|---|---|---|---|
| 16 | 3 | 4 | 4 |
| 256 | 4 | 8 | 8 |
| 4 096 | 6 | 12 | 12 |
| 8 192 | 6 | 13 | 13 |

![Profundidad máxima frente a log₂ n](img/c4_ej6_tamano.png)

La secuencia binomial alcanza exactamente $\log_2n$: la cota es ajustada.

---

## Ejercicio 7

**Enunciado.** Demuestra que $A_2(j)=2^{j+1}(j+1)-1$ y calcula $\log^*n$ y $\alpha(n)$ para $n=2^{16}$ y $n=2^{65536}$.

**Definiciones** (sección 9). $A_0(j)=j+1$; $A_k(j)$ es el resultado de aplicar $A_{k-1}$ a $j$, $j+1$ veces seguidas. $\alpha(n)$ es el menor $k$ con $A_k(1)\ge n$. $\log^*n$ es el número de veces que hay que aplicar $\log_2$ hasta bajar a 1 o menos.

### $A_1$ y $A_2$

**$A_1(j)=2j+1$.** Aplicar $A_0$ (sumar 1) $j+1$ veces a $j$ da $j+(j+1)=2j+1$.

**$A_2(j)=2^{j+1}(j+1)-1$.** $A_2(j)$ es aplicar $A_1$ $j+1$ veces a $j$. Probemos por inducción en $i$ que
$$A_1^{(i)}(j)=2^i(j+1)-1.$$
Para $i=0$ es $j=2^0(j+1)-1$. Para $i\to i+1$: $A_1\big(2^i(j+1)-1\big)=2\big(2^i(j+1)-1\big)+1=2^{i+1}(j+1)-1$. Con $i=j+1$:
$$A_2(j)=2^{j+1}(j+1)-1.\qquad ∎$$

Comprobado para $j=0,\dots,8$ contra la definición recursiva de la conferencia. De ahí $A_2(1)=7$ y $A_3(1)=A_2(A_2(1))=A_2(7)=2^8\cdot8-1=2047$, que coincide con la salida $[2,3,7,2047]$.

### $\log^*$

- $n=2^{16}=65536$: $65536\to16\to4\to2\to1$: **4 aplicaciones**. $\log^*(2^{16})=4$.
- $n=2^{65536}$: $2^{65536}\to65536$ (1 aplicación) y luego 4 más: $\log^*(2^{65536})=5$.

### $\alpha$

$A_0(1)=2$, $A_1(1)=3$, $A_2(1)=7$, $A_3(1)=2047$. Para $A_4(1)=A_3(2047)$ hace falta acotar. $A_3(2047)$ es $A_2$ aplicada 2048 veces a 2047; como $A_k(x)>x$, cada aplicación extra solo aumenta:
$$A_4(1)\ \ge\ A_2\big(A_2(2047)\big).$$
Sea $x=A_2(2047)=2^{2048}\cdot2048-1\ge65536$. Entonces $A_2(x)=2^{x+1}(x+1)-1>2^x\ge2^{65536}$.

- $n=2^{16}$: $A_3(1)=2047<2^{16}$ y $A_4(1)>2^{65536}>2^{16}$. $\alpha(2^{16})=\mathbf4$.
- $n=2^{65536}$: $A_3(1)=2047<2^{65536}$ y $A_4(1)>2^{65536}$. $\alpha(2^{65536})=\mathbf4$.

| $n$ | $\log^*n$ | $\alpha(n)$ |
|---|---|---|
| $2$ | 1 | 0 |
| $4$ | 2 | 2 |
| $16$ | 3 | 3 |
| $2^{16}$ | **4** | **4** |
| $2^{2048}$ | 5 | 4 |
| $2^{65536}$ | **5** | **4** |

![log* y alfa](img/c4_ej7_log_alfa.png)

Con $n=2^{65536}$ se ve la diferencia entre las dos cotas: $\log^*$ ya vale 5 y $\alpha$ sigue en 4. Es lo que quiere decir que $\alpha$ crece "todavía más despacio" que $\log^*$.

---

## Ejercicio 8

**Enunciado.** Da una aplicación donde una estructura con $O(1)$ amortizado por operación no sirve y hace falta $O(1)$ en el peor caso por operación. Explica qué se rompe.

### Aplicación

Un **ciclo de tiempo real** que añade datos a un arreglo dinámico (`vector` o lista) en cada iteración: la captura de audio de un procesador de sonido, el ciclo de simulación de un videojuego o el lazo de control de un robot. Cada iteración tiene un plazo (5 ms para un buffer de audio, 16.6 ms por cuadro a 60 fps). Si una sola iteración lo pierde, se oye un chasquido, se pierde un cuadro o el robot se descontrola.

Con el arreglo que duplica su capacidad, un `append` normal cuesta 1 escritura, pero el que encuentra el bloque lleno copia todo. Con $2^{18}$ appends:

| | media | máximo por operación | operaciones que pasan de 8 escrituras |
|---|---|---|---|
| duplicar al llenarse | 2.00 | 131 073 | 15 |
| mudanza repartida | 2.00 | **3** | **0** |

En tiempo real medido con numpy (2 097 152 appends; depende de la máquina): el `append` típico tarda 0.08 µs, y el que duplica el bloque de $2^{20}$ elementos tarda **3 477 µs**, unas $4\cdot10^4$ veces más. Extrapolando linealmente, copiar un vector de $8\cdot10^7$ elementos son cientos de milisegundos: muchos cuadros.

![Picos de costo](img/c4_ej8_picos.png)

### Qué se rompe

El costo amortizado garantiza $\sum c_i\le\sum\hat c_i$: una cota sobre la **suma** de cualquier secuencia. No acota ningún $c_i$ suelto. De hecho el potencial funciona guardando "deuda" que una operación futura paga **entera**: aquí, un solo `append` paga la copia de $n$ elementos. La aplicación pide lo contrario: cada $c_i$ por debajo de un plazo. Es la advertencia de la sección 10: un `desencolar` o un acceso a un *splay tree* pueden costar $\Theta(n)$ aunque el amortizado sea constante. Por la misma razón, una operación larga que sostiene un cerrojo bloquea a los demás hilos.

### Cómo se arregla: desamortizar

Se reparte la mudanza. Al llegar a media capacidad se pide ya el arreglo nuevo (de tamaño $2C$) y **cada `append` siguiente copia dos elementos viejos y escribe el suyo en el nuevo**. Como hay $C/2$ elementos que copiar y se copian 2 por `append`, la mudanza termina en $C/4$ appends, mucho antes de que el viejo se llene. Cada `append` hace a lo sumo $1+2=3$ escrituras (peor caso, no amortizado). Durante la mudanza, leer el elemento $i$ mira el arreglo nuevo si $i$ ya fue copiado o es posterior a la mudanza, y el viejo si no.

Cuesta lo mismo en total (media 2.00) pero tiene precio: durante la mudanza viven dos arreglos (hasta $1.5C$ de memoria) y la lectura es más compleja. En el tiempo medido, el máximo bajó de 3 477 µs a 639 µs, no a algo constante: el resto es asignación de memoria y jitter del sistema operativo, que este esquema no controla; la mediana subió de 0.08 a 0.42 µs y el total de 218 a 635 ms por la contabilidad extra en Python. El modelo de conteo es la medida limpia.

Un caso real del mismo diseño: Redis hace la reorganización de sus tablas hash de forma **incremental**, repartida entre operaciones, justamente para no congelar el servidor durante la operación que dispara el redimensionamiento.

---

## Apéndice A: salida completa de `verificacion_c4.py`

```text
=== Ej. 1: arreglo dinámico ===
política 'cuarto': 11 secuencias, 111014 operaciones: costo amortizado en [-1, 3], potencial siempre >= 0, costo total <= 3m en todas
  k       n      ops   costo/op (mitad)   costo/op (cuarto)
  4      16       48               12.0                1.65
  5      32       96               22.7                1.66
  6      64      192               44.0                1.66
  7     128      384               86.7                1.66
  8     256      768              172.0                1.67
  9     512     1536              342.7                1.67
 10    1024     3072              684.0                1.67
 11    2048     6144             1366.7                1.67
 12    4096    12288             2732.0                1.67
 13    8192    24576             5462.7                1.67
 14   16384    49152            10924.0                1.67

=== Ej. 2: contador binario ===
k=16: desde 10...0, alternar -+ : costo por operación = [16]  (k = 16)
   llegar a 10...0 con 32768 incrementos cuesta 65535 (< 2^k = 65536); secuencia completa de 33768 operaciones cuesta 81535 = 2.41 por operación
   k= 8: 384 operaciones, costo medio total   6.00; en el tramo alternado   8.0 por operación
   k=12: 6144 operaciones, costo medio total   8.67; en el tramo alternado  12.0 por operación
   k=16: 98304 operaciones, costo medio total  11.33; en el tramo alternado  16.0 por operación
   k=20: 1572864 operaciones, costo medio total  14.00; en el tramo alternado  20.0 por operación
   solo incrementos, k=8: 512 operaciones (con desbordamiento), costo amortizado <= 2: True; costo medio 1.992
   solo incrementos, k=16: 131072 operaciones (con desbordamiento), costo amortizado <= 2: True; costo medio 2.000
   decrementar 10000000 -> 01111111: costo 8, unos: 1 -> 7 (ΔΦ = 6)

=== Ej. 3: cola doble con dos pilas ===
  modo 'mitad': 60000 operaciones aleatorias, contenido idéntico a collections.deque; costo amortizado máximo con Φ = 3|ℓ−r|: 4
  modo 'todo': 60000 operaciones aleatorias, contenido idéntico a collections.deque; costo amortizado máximo con Φ = 3|ℓ−r|: 226
       n   total (todo)   por op   total (mitad)   por op
     100          10200    102.0             400     4.00
     200          40400    202.0             800     4.00
     400         160800    402.0            1600     4.00
     800         641600    802.0            3200     4.00
    1600        2563200   1602.0            6400     4.00
    3200       10246400   3202.0           12800     4.00

=== Ej. 4: subir a la raíz, accesos 1..n en orden ===
  forma del árbol antes de cada acceso = T_k, costo del acceso k = n-k+1 (n-1 para k=1), y tras n accesos vuelve el camino: comprobado para n = 2, 3, 5, 8, 12, 30, 60
      n  total subir a la raíz  (n-1)(n+2)/2  por acceso  total splay  por acceso
     10                     54            54         5.4           28        2.80
     20                    209           209        10.4           72        3.60
     50                   1274          1274        25.5          196        3.92
    100                   5049          5049        50.5          416        4.16
    200                  20099         20099       100.5          840        4.20
    400                  80199         80199       200.5         1732        4.33
  n=100: tres rondas, costo medio por acceso 50.5  (la conferencia: 50.5)
  n=800: tres rondas, costo medio por acceso 400.5  (la conferencia: 400.5)

=== Ej. 5: union-find olvidando incrementar el rango en los empates ===
       n  prof. máx. cadena (olvida)   (rango)  (tamaño)
      16                          15         1         1
      32                          31         1         1
      64                          63         1         1
     128                         127         1         1
     256                         255         1         1
     512                         511         1         1
    1024                        1023         1         1
    2048                        2047         1         1
    4096                        4095         1         1
    8192                        8191         1         1
  con compresión, n=4096: tras construir la cadena la profundidad es 4095; el primer find(0) recorre 4095 punteros y el segundo 1
  criterio 'rango', 12288 operaciones al azar con compresión: propiedad 1 violada en 0 nodos; propiedad 3 (#rango r <= n/2^r): True; rangos presentes: [0, 1, 2, 3, 4, 5]
  criterio 'olvida', 12288 operaciones al azar con compresión: propiedad 1 violada en 3957 nodos; propiedad 3 (#rango r <= n/2^r): True; rangos presentes: [0]

=== Ej. 6: unión por tamaño, sin compresión ===
       n  prof. máx. (aleatorio)   prof. máx. (binomial)   log2 n
      16                       3                       4        4
      32                       3                       5        5
      64                       4                       6        6
     128                       4                       7        7
     256                       4                       8        8
     512                       5                       9        9
    1024                       5                      10       10
    2048                       6                      11       11
    4096                       6                      12       12
    8192                       6                      13       13
  invariante 'profundidad(x) <= log2 tamaño(árbol de x)' comprobado después de cada unión muestreada

=== Ej. 7: Ackermann ===
  A_1(j) = 2j+1 y A_2(j) = 2^(j+1)(j+1) - 1 comprobados para j = 0..8
  A_k(1), k=0..3: [2, 3, 7, 2047]
  A_2(2047) = 2^2048 * 2048 - 1 tiene 620 cifras; log2 = 2059
  A_4(1) >= A_2(A_2(2047)) > 2^(A_2(2047)) >= 2^65536 porque A_2(2047) >= 65536 (comprobado)
  n =       2: log* n = 1   alpha(n) = 0
  n =       4: log* n = 2   alpha(n) = 2
  n =      16: log* n = 3   alpha(n) = 3
  n =    2^16: log* n = 4   alpha(n) = 4
  n =  2^2048: log* n = 5   alpha(n) = 4
  n = 2^65536: log* n = 5   alpha(n) = 4
  (log* de 2^65536: se aplica un log2 a 2^65536 -> 65536 y quedan log*(65536) = 4 pasos más)

=== Ej. 8: amortizado frente a peor caso ===
  262144 appends (modelo de conteo, escrituras de elemento por operación):
    duplicar al llenarse:  media 2.00, máximo 131,073, operaciones que pasan de 8: 15
    mudanza repartida:     media 2.00, máximo 3, operaciones que pasan de 8: 0
  2097152 appends con numpy, tiempo real por append (esta máquina, en µs):
    duplicar al llenarse: mediana    0.08   p99.99    12.36   máximo    2562.31   total   189.5 ms
    mudanza repartida  : mediana    0.42   p99.99    16.14   máximo     579.07   total   611.6 ms

figuras escritas en /mnt/user-data/outputs/img
```

## Apéndice B: código completo (`verificacion_c4.py`)

```python
"""Verificación numérica y figuras de los ejercicios de la Conferencia 4 (análisis amortizado).

Uso:  python3 verificacion_c4.py        (escribe las figuras en ./img/)
"""
import math
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
os.makedirs(IMG, exist_ok=True)
AZ, NA, RJ, GR = "#1f77b4", "#d95f02", "#c0143c", "#666666"


# ======================================================================
#  Código de la conferencia: splay trees (sección 4)
# ======================================================================
class Nodo:
    def __init__(self, clave):
        self.clave, self.izq, self.der, self.padre = clave, None, None, None


def rotar(x):
    """Sube x un nivel rotando la arista con su padre. Preserva el orden."""
    p, g = x.padre, x.padre.padre
    if p.izq is x:
        p.izq, x.der = x.der, p
        if p.izq:
            p.izq.padre = p
    else:
        p.der, x.izq = x.izq, p
        if p.der:
            p.der.padre = p
    p.padre, x.padre = x, g
    if g:
        if g.izq is p:
            g.izq = x
        else:
            g.der = x


def splay(x):
    rotaciones = 0
    while x.padre:
        p, g = x.padre, x.padre.padre
        if g is None:                                  # zig
            rotar(x)
            rotaciones += 1
        elif (g.izq is p) == (p.izq is x):             # zig-zig: primero el padre
            rotar(p)
            rotar(x)
            rotaciones += 2
        else:                                          # zig-zag
            rotar(x)
            rotar(x)
            rotaciones += 2
    return rotaciones


def subir_a_la_raiz(x):
    rotaciones = 0
    while x.padre:
        rotar(x)
        rotaciones += 1
    return rotaciones


def buscar(raiz, clave):
    x = raiz
    while x.clave != clave:
        x = x.izq if clave < x.clave else x.der
    return x


def camino(n):
    """El peor árbol inicial: n en la raíz, cada clave hija izquierda de la siguiente."""
    nodos = [Nodo(k) for k in range(1, n + 1)]
    for k in range(1, n):
        nodos[k].izq, nodos[k - 1].padre = nodos[k - 1], nodos[k]
    return nodos[-1]


def forma(x):
    return None if x is None else (x.clave, forma(x.izq), forma(x.der))


# ======================================================================
#  Ejercicio 1: arreglo dinámico (duplicar al llenarse, reducir al cuarto)
# ======================================================================
class ArregloDinamico:
    """Costo = escrituras de elemento (copias + el elemento añadido o quitado)."""

    def __init__(self, politica="cuarto"):
        self.C = self.n = 0
        self.politica = politica

    def phi(self):
        return 2 * self.n - self.C if 2 * self.n >= self.C else self.C / 2 - self.n

    def append(self):
        costo = 1
        if self.n == self.C:                    # lleno: duplicar y copiar
            costo += self.n
            self.C = max(1, 2 * self.C)
        self.n += 1
        return costo

    def pop(self):
        assert self.n > 0
        costo = 1
        self.n -= 1
        if self.politica == "cuarto":           # reducir a la mitad cuando queda a un cuarto
            if self.C >= 4 and 4 * self.n == self.C:
                costo += self.n
                self.C //= 2
        else:                                   # "mitad": reducir cuando queda a la mitad
            if self.C >= 2 and 2 * self.n == self.C:
                costo += self.n
                self.C //= 2
        return costo


def secuencias_ej1(rng):
    for p in (0.45, 0.5, 0.55, 0.7):
        yield "aleatoria p=%.2f" % p, [("a" if rng.random() < p else "p") for _ in range(20000)]
    ops = []
    for s in (5, 17, 64, 301, 1000):               # sube a s y baja a s/4 y s/8, varias veces
        for _ in range(6):
            ops += ["a"] * s + ["p"] * (s - s // 8)
    yield "subidas y bajadas", ops
    for k in (4, 7, 10):                           # oscila alrededor de los umbrales
        s = 2 ** k
        ops = ["a"] * s
        for _ in range(3 * s):
            ops += ["a", "p"]
        yield f"oscilar en n=2^{k}", ops
        ops = ["a"] * (s + s // 2) + ["p"] * (s // 2)
        for _ in range(3 * s):
            ops += ["p", "a"]
        yield f"oscilar en n=1.0*2^{k} (umbral 1/4)", ops


def e1():
    print("=== Ej. 1: arreglo dinámico ===")
    rng = random.Random(1)
    maxc, minc, nseq, nops = -10, 10, 0, 0
    for nombre, ops in secuencias_ej1(rng):
        A = ArregloDinamico("cuarto")
        total = m = 0
        for o in ops:
            if o == "p" and A.n == 0:
                continue
            antes = A.phi()
            c = A.append() if o == "a" else A.pop()
            ch = c + A.phi() - antes
            assert A.phi() >= 0 and A.n <= A.C
            assert ch <= 3 + 1e-9, (nombre, ch)
            maxc, minc = max(maxc, ch), min(minc, ch)
            total += c
            m += 1
        assert total <= 3 * m
        nseq += 1
        nops += m
    print(f"política 'cuarto': {nseq} secuencias, {nops} operaciones: costo amortizado en [{minc}, {maxc}], "
          "potencial siempre >= 0, costo total <= 3m en todas")
    print(f"{'k':>3} {'n':>7} {'ops':>8} {'costo/op (mitad)':>18} {'costo/op (cuarto)':>19}")
    filas = []
    for k in range(4, 15):
        res = {}
        for pol in ("mitad", "cuarto"):
            A = ArregloDinamico(pol)
            tot, m = 0, 0
            for _ in range(2 ** k):
                tot += A.append()
                m += 1
            tramo = []
            for _ in range(2 ** k):
                tramo.append(A.append())
                tramo.append(A.pop())
                tot += tramo[-2] + tramo[-1]
                m += 2
            res[pol] = (tot / m, tramo)
        filas.append((k, 2 ** k, res["mitad"][0], res["cuarto"][0], res["mitad"][1][:40], res["cuarto"][1][:40]))
        print(f"{k:>3} {2 ** k:>7} {3 * 2 ** k:>8} {res['mitad'][0]:>18.1f} {res['cuarto'][0]:>19.2f}")
    print()
    return filas


# ======================================================================
#  Ejercicio 2: contador binario con incrementar y decrementar
# ======================================================================
def correr_contador(k, ops, inicio=0):
    bits = [(inicio >> i) & 1 for i in range(k)]
    costos = []
    for op in ops:
        c, i = 0, 0
        if op == "+":
            while i < k and bits[i] == 1:
                bits[i] = 0
                c += 1
                i += 1
            if i < k:
                bits[i] = 1
                c += 1
        else:
            while i < k and bits[i] == 0:
                bits[i] = 1
                c += 1
                i += 1
            if i < k:
                bits[i] = 0
                c += 1
        costos.append(c)
    return costos, bits


def e2():
    print("=== Ej. 2: contador binario ===")
    k = 16
    costos, _ = correr_contador(k, "-+" * 500, inicio=1 << (k - 1))
    print(f"k={k}: desde 10...0, alternar -+ : costo por operación = {sorted(set(costos))}  (k = {k})")
    prep, _ = correr_contador(k, "+" * (1 << (k - 1)))
    print(f"   llegar a 10...0 con {1 << (k - 1)} incrementos cuesta {sum(prep)} (< 2^k = {1 << k}); "
          f"secuencia completa de {len(prep) + len(costos)} operaciones cuesta {sum(prep) + sum(costos)} "
          f"= {(sum(prep) + sum(costos)) / (len(prep) + len(costos)):.2f} por operación")
    for kk in (8, 12, 16, 20):
        m = 1 << (kk - 1)
        pre, _ = correr_contador(kk, "+" * m)
        alt, _ = correr_contador(kk, "-+" * m, inicio=1 << (kk - 1))
        print(f"   k={kk:2}: {2 * m + len(pre)} operaciones, costo medio total {(sum(pre) + sum(alt)) / (len(pre) + len(alt)):6.2f}; "
              f"en el tramo alternado {sum(alt) / len(alt):5.1f} por operación")
    # solo incrementos: potencial = número de unos
    for kk in (8, 16):
        bits = [0] * kk
        ok = True
        pasos = 1 << (kk + 1)
        tot = 0
        for _ in range(pasos):
            unos_antes = sum(bits)
            c, i = 0, 0
            while i < kk and bits[i] == 1:
                bits[i] = 0
                c += 1
                i += 1
            if i < kk:
                bits[i] = 1
                c += 1
            ch = c + sum(bits) - unos_antes
            ok &= ch <= 2
            tot += c
        print(f"   solo incrementos, k={kk}: {pasos} operaciones (con desbordamiento), costo amortizado <= 2: {ok}; "
              f"costo medio {tot / pasos:.3f}")
    # con decrementos el potencial 'número de unos' no sirve
    c, b = correr_contador(8, "-", inicio=1 << 7)
    print(f"   decrementar 10000000 -> {''.join(map(str, b[::-1]))}: costo {c[0]}, unos: 1 -> {sum(b)} (ΔΦ = {sum(b) - 1})")
    print()
    cs = {"alternar - +  (desde 10…0)": correr_contador(k, "-+" * 400, inicio=1 << (k - 1))[0],
          "solo incrementar (desde 0)": correr_contador(k, "+" * 800)[0]}
    return cs


# ======================================================================
#  Ejercicio 3: cola doble con dos pilas
# ======================================================================
class DequePilas:
    """L: tope = frente.  R: tope = fondo.  `costo` cuenta operaciones de pila (push/pop)."""

    def __init__(self, modo="mitad"):
        self.L, self.R, self.modo, self.costo = [], [], modo, 0

    def _push(self, pila, x):
        pila.append(x)
        self.costo += 1

    def _pop(self, pila):
        self.costo += 1
        return pila.pop()

    def push_front(self, x):
        self._push(self.L, x)

    def push_back(self, x):
        self._push(self.R, x)

    def pop_front(self):
        if not self.L:
            self._mudar(self.R, self.L)
        return self._pop(self.L)

    def pop_back(self):
        if not self.R:
            self._mudar(self.L, self.R)
        return self._pop(self.R)

    def _mudar(self, origen, destino):
        k = len(origen)
        assert k > 0, "cola doble vacía"
        if self.modo == "todo":                        # la mudanza de la cola de la conferencia
            for _ in range(k):
                self._push(destino, self._pop(origen))
            return
        h = (k + 1) // 2                               # solo la mitad va al destino
        temporal = []
        for _ in range(k - h):                         # 1) la mitad de arriba, a un temporal
            self._push(temporal, self._pop(origen))
        for _ in range(h):                             # 2) la mitad de abajo, al destino (se invierte)
            self._push(destino, self._pop(origen))
        for _ in range(k - h):                         # 3) el temporal vuelve al origen (se invierte otra vez)
            self._push(origen, self._pop(temporal))

    def phi(self):
        return 3 * abs(len(self.L) - len(self.R))


def e3():
    print("=== Ej. 3: cola doble con dos pilas ===")
    rng = random.Random(3)
    for modo in ("mitad", "todo"):
        D, ref = DequePilas(modo), []
        maxch, nops = -1e9, 0
        from collections import deque as _dq
        ref = _dq()
        for _ in range(60000):
            op = rng.choice(["pf", "pb", "qf", "qb"]) if ref else rng.choice(["pf", "pb"])
            antes, c0 = D.phi(), D.costo
            if op == "pf":
                x = rng.random()
                D.push_front(x)
                ref.appendleft(x)
            elif op == "pb":
                x = rng.random()
                D.push_back(x)
                ref.append(x)
            elif op == "qf":
                assert D.pop_front() == ref.popleft()
            else:
                assert D.pop_back() == ref.pop()
            maxch = max(maxch, (D.costo - c0) + D.phi() - antes)
            nops += 1
        print(f"  modo '{modo}': {nops} operaciones aleatorias, contenido idéntico a collections.deque; "
              f"costo amortizado máximo con Φ = 3|ℓ−r|: {maxch}")
    # peor caso: n elementos y se extrae alternando por los dos extremos
    print(f"  {'n':>6} {'total (todo)':>14} {'por op':>8} {'total (mitad)':>15} {'por op':>8}")
    filas = []
    for n in (100, 200, 400, 800, 1600, 3200):
        tot = {}
        for modo in ("todo", "mitad"):
            D = DequePilas(modo)
            for i in range(n):
                D.push_back(i)
            base = D.costo
            ops = 0
            while len(D.L) + len(D.R) > 0:
                (D.pop_front if ops % 2 == 0 else D.pop_back)()
                ops += 1
            tot[modo] = (D.costo - base, ops)
        filas.append((n, tot["todo"][0], tot["mitad"][0]))
        print(f"  {n:>6} {tot['todo'][0]:>14} {tot['todo'][0] / n:>8.1f} {tot['mitad'][0]:>15} {tot['mitad'][0] / n:>8.2f}")
    por_op = {}
    for modo in ("todo", "mitad"):
        D = DequePilas(modo)
        for i in range(400):
            D.push_back(i)
        costos, ops = [], 0
        while len(D.L) + len(D.R) > 100:
            c0 = D.costo
            (D.pop_front if ops % 2 == 0 else D.pop_back)()
            costos.append(D.costo - c0)
            ops += 1
        por_op[modo] = costos
    print()
    return filas, por_op


# ======================================================================
#  Ejercicio 4: subir a la raíz, accesos en orden
# ======================================================================
def P(a, b):
    """Camino izquierdo con claves a..b: b en la raíz y cada clave hija izquierda de la siguiente."""
    return None if a > b else (b, P(a, b - 1), None)


def T(k, n):
    return P(1, n) if k == 1 else (k - 1, P(1, k - 2), P(k, n))


def ronda(n, reorganizar, raiz=None, comprobar=False):
    raiz = camino(n) if raiz is None else raiz
    costos = []
    for k in range(1, n + 1):
        if comprobar:
            assert forma(raiz) == T(k, n), (n, k)
        x = buscar(raiz, k)
        costos.append(max(reorganizar(x), 1))
        raiz = x
    if comprobar:
        assert forma(raiz) == T(1, n)
    return costos, raiz


def e4():
    print("=== Ej. 4: subir a la raíz, accesos 1..n en orden ===")
    for n in (2, 3, 5, 8, 12, 30, 60):
        costos, _ = ronda(n, subir_a_la_raiz, comprobar=True)
        esperado = [n - 1] + [n - k + 1 for k in range(2, n + 1)]
        assert costos == esperado
        assert sum(costos) == (n - 1) * (n + 2) // 2
    print("  forma del árbol antes de cada acceso = T_k, costo del acceso k = n-k+1 (n-1 para k=1), "
          "y tras n accesos vuelve el camino: comprobado para n = 2, 3, 5, 8, 12, 30, 60")
    print(f"  {'n':>5} {'total subir a la raíz':>22} {'(n-1)(n+2)/2':>13} {'por acceso':>11} {'total splay':>12} {'por acceso':>11}")
    filas = []
    for n in (10, 20, 50, 100, 200, 400):
        t, _ = ronda(n, subir_a_la_raiz)
        s, _ = ronda(n, splay)
        filas.append((n, sum(t), sum(s)))
        print(f"  {n:>5} {sum(t):>22} {(n - 1) * (n + 2) // 2:>13} {sum(t) / n:>11.1f} {sum(s):>12} {sum(s) / n:>11.2f}")
    # tres rondas, como la tabla de la conferencia
    for n in (100, 800):
        raiz, tot = camino(n), 0
        for _ in range(3):
            c, raiz = ronda(n, subir_a_la_raiz, raiz)
            tot += sum(c)
        print(f"  n={n}: tres rondas, costo medio por acceso {tot / (3 * n):.1f}  (la conferencia: {'50.5' if n == 100 else '400.5'})")
    c40, _ = ronda(40, subir_a_la_raiz)
    s40, _ = ronda(40, splay)
    print()
    return filas, c40, s40


# ======================================================================
#  Ejercicios 5 y 6: union-find con variantes
# ======================================================================
class UF:
    """criterio: 'rango' (la conferencia), 'olvida' (rango sin incrementar en los empates),
    'tamano' (unión por tamaño) o 'ninguno'."""

    def __init__(self, n, criterio="rango", compresion=True):
        self.padre, self.rango, self.tam = list(range(n)), [0] * n, [1] * n
        self.criterio, self.compresion, self.pasos = criterio, compresion, 0

    def find(self, x):
        raiz = x
        while self.padre[raiz] != raiz:
            raiz = self.padre[raiz]
            self.pasos += 1
        if self.compresion:
            while self.padre[x] != raiz:
                self.padre[x], x = raiz, self.padre[x]
        return raiz

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return
        if self.criterio in ("rango", "olvida"):
            if self.rango[a] < self.rango[b]:
                a, b = b, a
            self.padre[b] = a
            if self.criterio == "rango" and self.rango[a] == self.rango[b]:
                self.rango[a] += 1
        elif self.criterio == "tamano":
            if self.tam[a] < self.tam[b]:
                a, b = b, a
            self.padre[b] = a
            self.tam[a] += self.tam[b]
        else:
            self.padre[b] = a


def profundidad(uf, x):
    d = 0
    while uf.padre[x] != x:
        x, d = uf.padre[x], d + 1
    return d


def prof_max(uf):
    return max(profundidad(uf, x) for x in range(len(uf.padre)))


def violaciones_prop1(uf):
    return sum(1 for x in range(len(uf.padre)) if uf.padre[x] != x and not uf.rango[x] < uf.rango[uf.padre[x]])


def binomial(uf, n):
    tam = 1
    while tam < n:
        for i in range(0, n, 2 * tam):
            uf.union(i, i + tam)
        tam *= 2


def e5():
    print("=== Ej. 5: union-find olvidando incrementar el rango en los empates ===")
    print(f"  {'n':>6} {'prof. máx. cadena (olvida)':>27} {'(rango)':>9} {'(tamaño)':>9}")
    filas = []
    for k in range(4, 14):
        n = 1 << k
        res = {}
        for crit in ("olvida", "rango", "tamano"):
            uf = UF(n, crit, compresion=False)
            for i in range(n - 1):
                uf.union(i + 1, i)
            res[crit] = prof_max(uf)
        filas.append((n, res["olvida"], res["rango"], res["tamano"]))
        print(f"  {n:>6} {res['olvida']:>27} {res['rango']:>9} {res['tamano']:>9}")
        assert res["olvida"] == n - 1
    n = 1 << 12
    uf = UF(n, "olvida", compresion=True)
    for i in range(n - 1):
        uf.union(i + 1, i)
    d = prof_max(uf)
    uf.pasos = 0
    uf.find(0)
    primero = uf.pasos
    uf.pasos = 0
    uf.find(0)
    print(f"  con compresión, n={n}: tras construir la cadena la profundidad es {d}; el primer find(0) recorre "
          f"{primero} punteros y el segundo {uf.pasos}")
    # las tres propiedades
    for crit in ("rango", "olvida"):
        rng = random.Random(6)
        n = 1 << 12
        uf = UF(n, crit, compresion=True)
        for _ in range(3 * n):
            if rng.random() < 0.6:
                uf.union(rng.randrange(n), rng.randrange(n))
            else:
                uf.find(rng.randrange(n))
        cuenta = {}
        for r in uf.rango:
            cuenta[r] = cuenta.get(r, 0) + 1
        p3 = all(c <= n / 2 ** r for r, c in cuenta.items())
        print(f"  criterio '{crit}', {3 * n} operaciones al azar con compresión: propiedad 1 violada en "
              f"{violaciones_prop1(uf)} nodos; propiedad 3 (#rango r <= n/2^r): {p3}; rangos presentes: {sorted(cuenta)}")
    print()
    return filas


def e6():
    print("=== Ej. 6: unión por tamaño, sin compresión ===")
    rng = random.Random(9)
    print(f"  {'n':>6} {'prof. máx. (aleatorio)':>23} {'prof. máx. (binomial)':>23} {'log2 n':>8}")
    filas = []
    for k in range(4, 14):
        n = 1 << k
        mejor = 0
        for _ in range(8 if k < 12 else 3):
            uf = UF(n, "tamano", compresion=False)
            for i in range(3 * n):
                uf.union(rng.randrange(n), rng.randrange(n))        # pares al azar de todo el conjunto
                if i % 211 == 0 or i == 3 * n - 1:
                    for x in range(n):
                        d = 0
                        y = x
                        while uf.padre[y] != y:
                            y, d = uf.padre[y], d + 1
                        assert d <= math.log2(uf.tam[y]) + 1e-9
            mejor = max(mejor, prof_max(uf))
        ub = UF(n, "tamano", compresion=False)
        binomial(ub, n)
        filas.append((n, mejor, prof_max(ub), k))
        print(f"  {n:>6} {mejor:>23} {prof_max(ub):>23} {k:>8}")
        assert mejor <= k and prof_max(ub) == k
    print("  invariante 'profundidad(x) <= log2 tamaño(árbol de x)' comprobado después de cada unión muestreada\n")
    return filas


# ======================================================================
#  Ejercicio 7: Ackermann, log* y alfa
# ======================================================================
def A(k, j):
    if k == 0:
        return j + 1
    for _ in range(j + 1):
        j = A(k - 1, j)
    return j


def log_estrella(n):
    k = 0
    while n > 1:
        n, k = math.log2(n), k + 1
    return k


def e7():
    print("=== Ej. 7: Ackermann ===")
    for j in range(0, 9):
        assert A(1, j) == 2 * j + 1
        assert A(2, j) == 2 ** (j + 1) * (j + 1) - 1
    print("  A_1(j) = 2j+1 y A_2(j) = 2^(j+1)(j+1) - 1 comprobados para j = 0..8")
    print("  A_k(1), k=0..3:", [A(k, 1) for k in range(4)])
    A2 = lambda j: 2 ** (j + 1) * (j + 1) - 1
    x = A2(2047)
    print(f"  A_2(2047) = 2^2048 * 2048 - 1 tiene {len(str(x))} cifras; log2 = {x.bit_length()}")
    # A_4(1) = A_3(2047) = A_2 aplicada 2048 veces a 2047 >= A_2(A_2(2047)) > 2^(A_2(2047)).
    # Basta A_2(2047) >= 65536 para tener A_4(1) > 2^65536 (no se calcula 2^x: x tiene ~2059 bits).
    assert x >= 65536
    print("  A_4(1) >= A_2(A_2(2047)) > 2^(A_2(2047)) >= 2^65536 porque A_2(2047) >= 65536 (comprobado)")
    filas = []
    for texto, e in (("2", 1), ("4", 2), ("16", 4), ("2^16", 16), ("2^2048", 2048), ("2^65536", 65536)):
        n = 2 ** e
        ls = log_estrella(n) if e <= 16 else (log_estrella(e) + 1)
        # alpha(n) = menor k con A_k(1) >= n, y A_0(1), ..., A_3(1) = 2, 3, 7, 2047
        if n <= 2:
            al = 0
        elif n <= 3:
            al = 1
        elif n <= 7:
            al = 2
        elif n <= 2047:
            al = 3
        else:
            al = 4
        filas.append((texto, ls, al))
        print(f"  n = {texto:>7}: log* n = {ls}   alpha(n) = {al}")
    print("  (log* de 2^65536: se aplica un log2 a 2^65536 -> 65536 y quedan log*(65536) = 4 pasos más)")
    print()
    return filas


# ======================================================================
#  Ejercicio 8: de amortizado a peor caso
# ======================================================================
class ArregloDesamortizado:
    """Cada append hace a lo sumo 3 escrituras: la mudanza se reparte en los appends siguientes."""

    def __init__(self):
        self.viejo, self.cap, self.n = [None] * 2, 2, 0
        self.nuevo, self.m0, self.copiados = None, 0, 0

    def append(self, x):
        costo = 1
        if self.nuevo is None and self.n >= 1 and self.n >= self.cap // 2:   # a media capacidad: empezar a mudar
            self.nuevo, self.m0, self.copiados = [None] * (2 * self.cap), self.n, 0
        if self.nuevo is not None:
            self.nuevo[self.n] = x
            for _ in range(2):
                if self.copiados < self.m0:
                    self.nuevo[self.copiados] = self.viejo[self.copiados]
                    self.copiados += 1
                    costo += 1
            self.n += 1
            if self.copiados == self.m0:
                self.viejo, self.nuevo, self.cap = self.nuevo, None, 2 * self.cap
        else:
            self.viejo[self.n] = x
            self.n += 1
        return costo

    def get(self, i):
        if self.nuevo is not None and (i >= self.m0 or i < self.copiados):
            return self.nuevo[i]
        return self.viejo[i]


def e8():
    print("=== Ej. 8: amortizado frente a peor caso ===")
    n = 1 << 18
    # modelo de conteo: escrituras por append
    C, m, estandar = 1, 0, []
    for _ in range(n):
        c = 1
        if m == C:
            c += m
            C *= 2
        m += 1
        estandar.append(c)
    D, des = ArregloDesamortizado(), []
    for i in range(n):
        des.append(D.append(i))
        if i % 5003 == 0:
            assert all(D.get(j) == j for j in range(0, D.n, max(1, D.n // 50)))
    assert all(D.get(j) == j for j in range(D.n))
    presupuesto = 8
    print(f"  {n} appends (modelo de conteo, escrituras de elemento por operación):")
    print(f"    duplicar al llenarse:  media {sum(estandar) / n:.2f}, máximo {max(estandar):,}, "
          f"operaciones que pasan de {presupuesto}: {sum(c > presupuesto for c in estandar)}")
    print(f"    mudanza repartida:     media {sum(des) / n:.2f}, máximo {max(des)}, "
          f"operaciones que pasan de {presupuesto}: {sum(c > presupuesto for c in des)}")
    # tiempo real con numpy (depende de la máquina)
    N = 1 << 21
    arr = np.empty(1, dtype=np.int64)
    cap, cnt = 1, 0
    t_std = np.empty(N)
    pc = time.perf_counter_ns
    for i in range(N):
        t0 = pc()
        if cnt == cap:
            nuevo = np.empty(2 * cap, dtype=np.int64)
            nuevo[:cnt] = arr[:cnt]
            arr, cap = nuevo, 2 * cap
        arr[cnt] = i
        cnt += 1
        t_std[i] = pc() - t0
    viejo = np.empty(2, dtype=np.int64)
    cap, cnt, nuevo, m0, cop = 2, 0, None, 0, 0
    t_des = np.empty(N)
    for i in range(N):
        t0 = pc()
        if nuevo is None and cnt >= 1 and cnt >= cap // 2:
            nuevo, m0, cop = np.empty(2 * cap, dtype=np.int64), cnt, 0
        if nuevo is not None:
            nuevo[cnt] = i
            k = min(2, m0 - cop)
            if k:
                nuevo[cop:cop + k] = viejo[cop:cop + k]
                cop += k
            cnt += 1
            if cop == m0:
                viejo, nuevo, cap = nuevo, None, 2 * cap
        else:
            viejo[cnt] = i
            cnt += 1
        t_des[i] = pc() - t0
    print(f"  {N} appends con numpy, tiempo real por append (esta máquina, en µs):")
    for nombre, t in (("duplicar al llenarse", t_std), ("mudanza repartida  ", t_des)):
        print(f"    {nombre}: mediana {np.median(t) / 1e3:7.2f}   p99.99 {np.percentile(t, 99.99) / 1e3:8.2f}   "
              f"máximo {t.max() / 1e3:10.2f}   total {t.sum() / 1e6:7.1f} ms")
    print()
    return estandar, des, t_std, t_des


# ======================================================================
#  Figuras
# ======================================================================
def fig_e1(filas):
    k0 = 10
    fila = [f for f in filas if f[0] == k0][0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4))
    a.semilogy(range(1, 41), fila[4], "o-", color=RJ, label="reducir a la mitad cuando queda a la mitad")
    a.semilogy(range(1, 41), fila[5], "s-", color=AZ, label="reducir a la mitad cuando queda a un cuarto")
    a.set_xlabel("operación (append, pop, append, pop, ... desde n = 1024 lleno)")
    a.set_ylabel("costo real de la operación")
    a.set_title("El adversario: alternar append y pop")
    a.legend(fontsize=8)
    ns = [f[1] for f in filas]
    b.loglog(ns, [f[2] for f in filas], "o-", color=RJ, label="mitad: Θ(n) por operación")
    b.loglog(ns, [f[3] for f in filas], "s-", color=AZ, label="cuarto: ≤ 3")
    b.set_xlabel("n")
    b.set_ylabel("costo medio por operación")
    b.set_title("Costo medio de la secuencia adversaria")
    b.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej1_arreglo.png"), dpi=140)
    plt.close(fig)


def fig_e2(cs):
    fig, ax = plt.subplots(figsize=(6.8, 4))
    for (nombre, c), col in zip(cs.items(), (RJ, AZ)):
        ax.plot(range(1, len(c) + 1), np.cumsum(c) / np.arange(1, len(c) + 1), color=col, label=nombre)
    ax.set_xlabel("operaciones")
    ax.set_ylabel("costo medio acumulado (bits cambiados)")
    ax.set_title("Ej. 2: contador de 16 bits")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej2_contador.png"), dpi=140)
    plt.close(fig)


def fig_e3(filas, por_op):
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4))
    a.semilogy(range(1, len(por_op["todo"]) + 1), por_op["todo"], color=RJ, label="mudanza de todo")
    a.semilogy(range(1, len(por_op["mitad"]) + 1), por_op["mitad"], color=AZ, label="mudanza de la mitad")
    a.set_xlabel("extracción (alternando frente y fondo)")
    a.set_ylabel("costo real (operaciones de pila)")
    a.set_title("Costo de cada extracción (n = 400)")
    a.legend(fontsize=8)
    ns = [f[0] for f in filas]
    b.loglog(ns, [f[1] for f in filas], "o-", color=RJ, label="mudanza de todo: Θ(n²)")
    b.loglog(ns, [f[2] for f in filas], "s-", color=AZ, label="mudanza de la mitad: Θ(n)")
    b.set_xlabel("n (elementos y extracciones)")
    b.set_ylabel("costo total")
    b.legend(fontsize=8)
    b.set_title("Vaciar la cola doble alternando extremos")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej3_deque.png"), dpi=140)
    plt.close(fig)


def fig_e4(filas, c40, s40):
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4))
    a.plot(range(1, 41), c40, "o-", color=RJ, label="subir a la raíz: n−k+1")
    a.plot(range(1, 41), s40, "s-", color=AZ, label="splay")
    a.set_xlabel("clave k accedida (n = 40)")
    a.set_ylabel("rotaciones")
    a.set_title("Una ronda de accesos 1, 2, ..., n")
    a.legend(fontsize=8)
    ns = [f[0] for f in filas]
    b.loglog(ns, [f[1] for f in filas], "o-", color=RJ, label="subir a la raíz (medido)")
    b.loglog(ns, [(n - 1) * (n + 2) / 2 for n in ns], "k:", label="(n−1)(n+2)/2")
    b.loglog(ns, [f[2] for f in filas], "s-", color=AZ, label="splay (medido)")
    b.set_xlabel("n")
    b.set_ylabel("rotaciones en una ronda")
    b.legend(fontsize=8)
    b.set_title("Total por ronda")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej4_accesos.png"), dpi=140)
    plt.close(fig)


def fig_e5(filas):
    ns = [f[0] for f in filas]
    fig, ax = plt.subplots(figsize=(6.8, 4))
    ax.loglog(ns, [f[1] for f in filas], "o-", color=RJ, label="olvida incrementar en los empates")
    ax.loglog(ns, [max(f[2], 1) for f in filas], "s-", color=AZ, label="unión por rango (la conferencia)")
    ax.loglog(ns, [max(f[3], 1) for f in filas], "^--", color=GR, label="unión por tamaño")
    ax.set_xlabel("n")
    ax.set_ylabel("profundidad máxima tras union(i+1, i), i = 0..n−2")
    ax.set_title("Ej. 5: la cadena llega a profundidad n − 1")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej5_rango_olvidado.png"), dpi=140)
    plt.close(fig)


def fig_e6(filas):
    ns = [f[0] for f in filas]
    fig, ax = plt.subplots(figsize=(6.8, 4))
    ax.semilogx(ns, [f[1] for f in filas], "o-", color=AZ, label="uniones aleatorias")
    ax.semilogx(ns, [f[2] for f in filas], "s-", color=RJ, label="binomial (el peor caso)")
    ax.semilogx(ns, [f[3] for f in filas], "k--", label="log₂ n")
    ax.set_xlabel("n")
    ax.set_ylabel("profundidad máxima")
    ax.set_title("Ej. 6: unión por tamaño, sin compresión")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej6_tamano.png"), dpi=140)
    plt.close(fig)


def fig_e7(filas):
    fig, ax = plt.subplots(figsize=(7.2, 4))
    xs = np.arange(len(filas))
    ax.bar(xs - 0.2, [f[1] for f in filas], 0.4, color=AZ, label="log* n")
    ax.bar(xs + 0.2, [f[2] for f in filas], 0.4, color=NA, label="α(n)")
    ax.set_xticks(xs)
    ax.set_xticklabels(["n = " + f[0] for f in filas], fontsize=8)
    ax.set_ylabel("valor")
    ax.set_title("Ej. 7: log* n y α(n) para entradas astronómicas")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej7_log_alfa.png"), dpi=140)
    plt.close(fig)


def fig_e8(estandar, des, t_std, t_des):
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4))
    a.semilogy(estandar[:20000], ".", ms=2, color=RJ, label="duplicar al llenarse")
    a.semilogy(des[:20000], ".", ms=2, color=AZ, label="mudanza repartida")
    a.axhline(8, color="k", ls=":", label="presupuesto por operación = 8")
    a.set_xlabel("append")
    a.set_ylabel("escrituras de elemento")
    a.set_title("Modelo de conteo")
    a.legend(fontsize=8)
    b.semilogy(t_std[:200000] / 1e3, ".", ms=1.5, color=RJ, label="duplicar al llenarse")
    b.semilogy(t_des[:200000] / 1e3, ".", ms=1.5, color=AZ, label="mudanza repartida")
    b.set_xlabel("append")
    b.set_ylabel("tiempo real (µs)")
    b.set_title("Tiempo medido (numpy, esta máquina)")
    b.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej8_picos.png"), dpi=140)
    plt.close(fig)


# ======================================================================
if __name__ == "__main__":
    f1 = e1()
    cs2 = e2()
    f3, po3 = e3()
    f4, c40, s40 = e4()
    f5 = e5()
    f6 = e6()
    f7 = e7()
    est, des, tstd, tdes = e8()
    fig_e1(f1)
    fig_e2(cs2)
    fig_e3(f3, po3)
    fig_e4(f4, c40, s40)
    fig_e5(f5)
    fig_e6(f6)
    fig_e7(f7)
    fig_e8(est, des, tstd, tdes)
    print("figuras escritas en", IMG)
```
