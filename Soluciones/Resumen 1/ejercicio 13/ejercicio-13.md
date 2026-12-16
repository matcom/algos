# Ejercicio 13 — Acceso secuencial en un splay tree

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★ · usa la conferencia 4*

## Enunciado

(Leído de la imagen de la página 5 del PDF; el texto extraído había perdido $n$ y $1,\dots,n$.)

> En un splay tree que empieza como un camino de $n$ nodos se accede a las claves $1,\dots,n$ en orden. Acota el costo total con el lema de acceso y la cuenta de la sección 5 de la conferencia 4, y compáralo con lo que mide la sección 6. ¿Es ajustada la cota? (C4)

**Convenciones** (las de la conferencia 4): el costo de un acceso es el número de rotaciones del splay, que es la profundidad del nodo (mínimo 1); el camino inicial tiene a $n$ en la raíz y cada clave es hija izquierda de la siguiente, o sea que la clave $1$ es la hoja, a profundidad $n-1$; todos los logaritmos son en base 2.

## Respuesta

1. **La cota que sale del lema y de la cuenta de la sección 5.** Con $m=n$ accesos y $\Phi_0=\log n!$ (el potencial del camino),
$$\sum_{i=1}^n c_i \;\le\; n\,(3\log n+1) + \log n! \;\le\; 4\,n\log n + n \;=\; O(n\log n).$$
   Para $n=100$ da $2618$ rotaciones.
2. **Lo que mide la sección 6.** Entre $4{,}2$ y $4{,}4$ rotaciones *por acceso* para $n=100,\dots,800$, sin crecer con $n$: un costo **total $\Theta(n)$**. Midiendo hasta $n=2^{17}$ el costo por acceso sube despacio y se estabiliza en $\approx 4{,}414$. Para $n=100$ el costo real es $416$ rotaciones, **6,3 veces menos** que la cota; para $n=2^{17}$, **15 veces menos**.
3. **¿Es ajustada?** **No, para esta secuencia.** La cota pierde un factor $\Theta(\log n)$, y ese factor crece sin límite con $n$. Pero el lema **sí es ajustado en general**: en accesos aleatorios cualquier árbol paga $\Omega(\log n)$ por acceso, así que la cota $O(\log n)$ por acceso no se puede mejorar para todas las secuencias a la vez.

Lo que se **demuestra aquí**: el árbol vuelve a ser el camino después de $n$ accesos (lo que hace que el potencial se cancele y que las tres rondas de la conferencia cuesten lo mismo), una recurrencia exacta para los costos, que los accesos impares son a hojas (y por qué eso obliga a toda cuenta basada en el lema a dar $\Omega(n\log n)$), que el potencial se vacía y se vuelve a llenar, y la cota inferior para accesos aleatorios. Lo que **se cita sin demostrar**: que el costo real es $O(n)$ (teorema de acceso secuencial, Tarjan 1985). Lo que **solo se mide**: las constantes ($\approx 4{,}41\,n$).

---

## 0. Qué dicen el lema y la cuenta (leídos de la imagen del PDF)

**Potencial.** $s(x)$ es el número de nodos del subárbol de $x$, $r(x)=\log s(x)$ su rango y $\Phi=\sum_x r(x)$.

**Lema de acceso** (Sleator y Tarjan). El costo amortizado de hacer splay de $x$ en un árbol con raíz $t$ es a lo sumo
$$3\,(r(t)-r(x)) + 1 \;=\; O(\log n),$$
con $r(x)$ el rango de $x$ *antes* del splay.

**Consecuencia / cuenta de la sección 5.** Como $r(t)=\log n$ y $r(x)\ge 0$, cada acceso cuesta $O(\log n)$ amortizado, y para $m$ accesos
$$\sum c_i \;=\; \sum \hat c_i - (\Phi_m-\Phi_0) \;\le\; m\,(3\log n+1) + \Phi_0,$$
*"porque $\Phi_m\ge0$. El potencial inicial es a lo sumo $\log n!\le n\log n$, el de un camino. En total, $O((m+n)\log n)$. Aquí la condición $\Phi_m\ge\Phi_0$ no se cumple, y la demostración lo resuelve pagando $\Phi_0$ aparte, una sola vez."*

Dos pasos de esa cuenta son **relajaciones**, y voy a ir mirándolos de uno en uno: (i) $r(x)\ge0$, que tira la parte $-3r(x)$ de la cota; y (ii) $\Phi_m\ge0$, que tira $\Phi_m$ y obliga a pagar $\Phi_0$ entero.

---

## 1. La cota para esta secuencia, con constantes

Aquí $m=n$ y el árbol inicial es el camino, cuyos subárboles tienen tamaños $1,2,\dots,n$:
$$\Phi_0=\sum_{k=1}^n\log k=\log n!\;\;(\le n\log n).$$
Aplicando la cuenta tal cual:
$$\boxed{\;\sum_{i=1}^n c_i\;\le\;n\,(3\log n+1)+\log n!\;}\qquad (B_5)$$
Como $\log n!\le n\log n$, queda $\le 4\,n\log n+n=O(n\log n)$. Es la respuesta a "acota el costo total".

**Primer refinamiento: quitar la relajación (ii).** En el apartado 3 demuestro que después de los $n$ accesos el árbol *vuelve a ser el camino*, así que $\Phi_n=\Phi_0$ y el término $-(\Phi_n-\Phi_0)$ es exactamente $0$. Hace falta ni siquiera pagar $\Phi_0$ aparte: la condición $\Phi_m\ge\Phi_0$ que la conferencia dice que "no se cumple" aquí se cumple con igualdad. Queda
$$\sum c_i\le n\,(3\log n+1)\qquad (B_{per})$$
y, mejor aún, $\sum c_i=\sum\hat c_i$ *exactamente*.

**Segundo refinamiento: quitar la relajación (i).** Se puede usar el rango verdadero de cada nodo accedido, $r(x_i)=\log s_i$ con $s_i$ el tamaño de su subárbol justo antes del splay:
$$\sum c_i\le\sum_{i=1}^n\big(3\log(n/s_i)+1\big)\qquad (B_{real})$$

Los tres números, calculados corriendo el recorrido (`ej13_splay.py`, `ej13_experimentos.py`):

| $n$ | costo real $T$ | $B_{real}$ | $B_{per}=n(3\log n+1)$ | $B_5$ (la cuenta del PDF) |
|---|---|---|---|---|
| 8 | 22 | 65 | 80 | 95 |
| 16 | 54 | 159 | 208 | 252 |
| 64 | 256 | 850 | 1 216 | 1 512 |
| 256 | 1 096 | 4 314 | 6 400 | 8 084 |
| 1 024 | 4 478 | 21 048 | 31 744 | 40 513 |

Las tres cotas se cumplen y están ordenadas, $T\le B_{real}\le B_{per}\le B_5$ (una prueba lo verifica para $n\le256$). Pero ninguna se acerca al costo real.

---

## 2. Lo que mide la sección 6, y algo más

La sección 6 de la conferencia mide el costo por acceso de `splay` sobre exactamente esta secuencia, con **tres rondas** completas, y obtiene $4{,}2;\ 4{,}2;\ 4{,}3;\ 4{,}4$ para $n=100,200,400,800$, mientras que subir a la raíz da $50{,}5;\ 100{,}5;\ 200{,}5;\ 400{,}5$. Reproduje esa función (`costo_por_acceso_como_en_la_conferencia`) y da, con una cifra decimal, exactamente la tabla del PDF (las dos filas; una prueba lo comprueba).

**Costo exacto de una ronda, medido hasta $n=2^{17}$** (rotaciones totales $T(n)$ y por acceso):

| $n$ | $T(n)$ | $T(n)/n$ | | $n$ | $T(n)$ | $T(n)/n$ |
|---|---|---|---|---|---|---|
| 4 | 8 | 2,000 | | 2 048 | 9 006 | 4,3975 |
| 8 | 22 | 2,750 | | 8 192 | 36 122 | 4,4094 |
| 16 | 54 | 3,375 | | 32 768 | 144 604 | 4,4130 |
| 64 | 256 | 4,000 | | 131 072 | 578 574 | 4,4142 |
| 256 | 1 096 | 4,281 | | | | |
| 1 024 | 4 478 | 4,373 | | | | |

(Para los $n$ de la conferencia: $T(100)=416,\ T(200)=840,\ T(400)=1\,732,\ T(800)=3\,490$.)

El cociente $T/n$ crece despacio y se aplana: **el costo es $\Theta(n)$**. La cota inferior es trivial y rigurosa: $T(n)\ge2n-2$, porque el primer acceso cuesta $n-1$ y los otros $n-1$ cuestan al menos $1$ (una prueba la verifica hasta $n=300$). Que $T(n)/n$ se acerca a $\approx4{,}4142$ es una observación numérica (la diferencia con $3+\sqrt2=4{,}41421\dots$ es de $4\cdot10^{-5}$ en $n=2^{17}$); no tengo una demostración de ese límite y no la afirmo.

**Un hecho que la conferencia no menciona: las tres rondas cuestan exactamente lo mismo.** Por eso "el costo por acceso de las tres rondas" es el de la primera ronda, sin mezcla. La razón es el lema 1 de la sección 3: después de una ronda el árbol es otra vez el camino.

---

## 3. La estructura exacta del recorrido

Esto es lo que *no* sale del lema de acceso y es lo que explica los números de arriba. Notación: $P_j$ es el camino izquierdo $j,\,j-1,\dots,1$ (el nodo $j$ en la cima, cada clave hija izquierda de la siguiente, sin hijos derechos), con $P_0=\emptyset$.

![Los árboles de n = 8 tras cada acceso](ej13_fig1_arboles.png)

*Figura 1. $n=8$, árbol tras cada acceso y su costo. Rojo: la raíz recién accedida. Azul: el camino izquierdo $P_{k-1}$ que cuelga de ella (el invariante). Naranja: $R_k$, lo que falta por recorrer.*

### Lema 1 (invariante)

**Después del acceso a la clave $k$ ($1\le k\le n$) el árbol es $k\,(P_{k-1},\,R_k)$**: la raíz es $k$, su hijo izquierdo es el camino $P_{k-1}$, y $R_k$ es un árbol de búsqueda sobre las claves $k+1,\dots,n$.

*Demostración.* Por inducción sobre $k$. Describo la **espina izquierda** del subárbol $R$ que contiene a la clave que se va a acceder: $a_1>a_2>\dots>a_\sigma$ con $a_{i+1}$ hijo izquierdo de $a_i$, donde $a_\sigma=x$ es la clave mínima, que no tiene hijo izquierdo. Sea $B_i$ el subárbol derecho de $a_i$. La profundidad de $x$ es $\sigma$ si la raíz es un nodo aparte (caso $k\ge1$, la raíz es $k$ y $a_1$ es su hijo derecho), y el splay cuesta $\sigma$ rotaciones.

*Pasos zig-zig.* Mientras $x$ está a profundidad $\ge3$, su padre y su abuelo son nodos de la espina, y un zig-zig con $A=\text{izq}(x)$, $B=\text{der}(x)$, $C=\text{der}(y)$, $D=\text{der}(z)$ da
$$x\big(A,\;y(B,\;z(C,D))\big).$$
Como $x$ es la clave mínima, $A=\emptyset$ siempre, y $x$ queda con el hijo derecho $y$. Tras $J$ pasos, $x$ tiene hijo izquierdo vacío y su subárbol derecho tiene como espina izquierda $y_J,y_{J-1},\dots,y_1$ seguida de la espina izquierda de $B_\sigma$ (porque $y_1$ tiene a $B_\sigma$ como hijo izquierdo).

*Último paso.* Cuando $x$ llega a profundidad $\le2$:

- profundidad 1 ($\sigma$ impar): $x$ es hijo derecho de la raíz $k$; el zig deja a $x$ en la raíz con hijo izquierdo $k$, que tiene izquierdo $P_{k-1}$ y derecho $\text{izq}(x)=\emptyset$. Es decir, el hijo izquierdo es $P_k$.
- profundidad 2 ($\sigma$ par): $x$ es hijo izquierdo de $a_1$, que es hijo derecho de la raíz $k$; el zig-zag da $x\big(k(P_{k-1},\text{izq}(x)=\emptyset),\;a_1(\dots)\big)$. Otra vez el hijo izquierdo de $x$ es $P_k$.

El subárbol derecho de la nueva raíz contiene las claves $k+2,\dots$ y... exactamente las claves mayores que $x=k+1$, así que es $R_{k+1}$. Esto prueba el paso $k\to k+1$.

*Base ($k=1$).* El árbol inicial es el camino con $a_i=n-i+1$ y $x=1=a_n$; no hay raíz aparte, y las mismas cuentas (zig-zig repetidos, con un zig final contra $a_1=n$ si $n$ es par) dejan a $1$ en la raíz con hijo izquierdo vacío, que es $P_0$. $\square$

**Corolario (periodicidad).** Para $k=n$ no queda nada a la derecha: $R_n=\emptyset$ y el árbol es $n\,(P_{n-1},\emptyset)=P_n$, **el camino inicial**. Por lo tanto: (a) $\Phi_n=\Phi_0$; (b) las rondas siguientes repiten exactamente la primera, con los mismos costos acceso por acceso. Hay pruebas para ambas cosas ($n\le300$ el árbol final coincide con el inicial; cuatro rondas cuestan igual; $\Phi_n=\Phi_0$ hasta $10^{-6}$).

### Lema 2 (recurrencia exacta de los costos)

Sea $c_j$ el costo (profundidad) del acceso a $j$, $\lambda_j$ el número de nodos de la espina izquierda del subárbol derecho de $j$ *antes* de acceder a $j$ ($0$ si no tiene hijo derecho). Entonces
$$c_1=n-1,\qquad c_2=\lfloor n/2\rfloor,\qquad c_{j+1}=\Big\lfloor\frac{c_j}{2}\Big\rfloor+\lambda_j\quad(2\le j\le n-1).$$

*Demostración.* Con la notación del lema 1, $c_j=\sigma$ es el número de nodos de la espina de $R_{j-1}$. Por el análisis de los pasos, la espina izquierda del nuevo subárbol derecho $R_j$ tiene
$$J+\lambda=\tfrac{\sigma-1}{2}+\lambda\ \ (\sigma\text{ impar}),\qquad 1+J+\lambda=\tfrac{\sigma}{2}+\lambda\ \ (\sigma\text{ par}),$$
es decir $\lfloor\sigma/2\rfloor+\lambda$ nodos ($\lambda=\lambda(B_\sigma)$): en el caso impar son $y_J,\dots,y_1$ y la espina de $B_\sigma$; en el par se agrega $a_1$ arriba. Y la profundidad de la clave $j+1$ (el mínimo de $R_j$) es el largo de esa espina, o sea $c_{j+1}$. Para el primer acceso, el camino tiene $a_i=n-i+1$, todos los $B_i$ vacíos y $x$ a profundidad $n-1$; el mismo conteo da $c_2=\lfloor n/2\rfloor$. $\square$

La recurrencia se verifica para **todo $j$ y todo $n\le300$** (`TestRecurrenciaDeCostos`): coincide con el simulador acceso por acceso. Hay una consecuencia que se ve en los datos del $n=64$: los costos son $63,32,17,8,7,3,3,1,3,1,2,1,\dots$; después de cada acceso impar el costo se divide a la mitad (el lema 3 explica por qué: $\lambda_j=0$ para $j$ impar).

### Lema 3 (los accesos impares son a hojas)

**Cada clave impar $j$ es una hoja en el momento en que se accede a ella.** (Incluida $j=1$.)

*Demostración.* Invariante $I(k)$, para $k\ge1$: *en $R_k$ toda clave impar es una hoja.*

- *Base $I(1)$.* En el primer acceso, los zig-zig dan $y_t=2t$ y $z_t=2t+1$ (de la espina $a_i=n-i+1$). Los $z_t$ son hojas porque sus hijos son $B_{\cdot}=\emptyset$ (el camino no tiene hijos derechos), y $y_t$ son pares. Las claves impares de $R_1$ son exactamente los $z_t$ (y $a_1=n$ si $n$ es impar, que es el último $z_J$): hojas.
- *Paso $I(k)\Rightarrow I(k+1)$.* Los nodos de $R_k$ salvo $x$ forman $R_{k+1}$ y el splay solo cambia los hijos de nodos de la espina (los $y_t$, $z_t$, $a_1$) y de $x$ y la raíz. Los nodos de la espina distintos del fondo tienen hijo izquierdo, así que *no* son hojas, y por $I(k)$ son pares. Luego ninguna clave impar de $R_{k+1}$ pertenece a la espina, nadie le cambia los hijos, y siguen siendo hojas.

Entonces la clave impar $j\ge3$, que está en $R_{j-1}$, es una hoja por $I(j-1)$; y la clave $1$ es una hoja del camino inicial. $\square$

(Se verifica para $n\le300$ que los accesos impares tienen $s=1$ y que $I(k)$ vale en cada $k$ para $n\le120$.) **Consecuencia: al menos $\lceil n/2\rceil$ de los $n$ accesos son a una hoja**, con rango $r(x)=0$. Para $n$ par el último acceso, a $n$, también es una hoja (por eso se miden $\lceil n/2\rceil+1$ hojas en $n$ par).

---

## 4. ¿Es ajustada la cota?

### 4.1 Para esta secuencia, no

![Las cotas contra el costo real](ej13_fig3_cotas.png)

*Figura 3. Rotaciones por acceso. La cota de la sección 5 y las dos refinadas crecen con $\log n$; el costo real se estabiliza en $\approx4{,}4$.*

El cociente cota/real crece sin límite:

| $n$ | $T(n)$ | $B_5$ | $B_5/T$ | $B_{per}/T$ |
|---|---|---|---|---|
| 16 | 54 | 252 | 4,7 | 3,9 |
| 100 | 416 | 2 618 | 6,3 | 5,0 |
| 1 000 | 4 374 | 39 427 | 9,0 | 7,1 |
| 16 384 | 72 282 | 910 259 | 12,6 | 9,8 |
| 131 072 | 578 574 | 8 854 881 | 15,3 | 11,8 |

Como $B_5/n\approx 4\log n$ y $T/n$ es constante, el factor perdido es $\Theta(\log n)$.

### 4.2 Dónde se pierde el factor $\log n$

La cuenta tiene dos relajaciones (sección 0). La pregunta natural es si quitando ambas la cota se arregla. **No se arregla**, y hay dos razones distintas.

**(a) Quitar $r(x)\ge0$ no basta (lema 3).** Con los rangos verdaderos, los $\lceil n/2\rceil$ accesos a hojas ya aportan, cada uno, $3\log n+1$:
$$B_{real}\;\ge\;\Big\lceil\frac n2\Big\rceil\,(3\log n+1)\;=\;\Omega(n\log n).$$
Es una demostración, no una medición: la cuenta del lema, aplicada acceso por acceso, **no puede** dar nada mejor que $n\log n$ para esta secuencia, por muy fina que sea. Medido, $B_{real}/n$ pasa de $8{,}1$ ($n=8$) a $20{,}6$ ($n=1\,024$), siempre por encima de $1{,}5\log n$ (una prueba lo comprueba hasta $n=512$).

**(b) El potencial se vacía y se vuelve a llenar.** Como el árbol vuelve al camino, $\sum c_i=\sum\hat c_i$ exactamente, y el lema acota cada $\hat c_i$ por arriba. Pero el comportamiento de $\Phi$ es esto:

![El potencial a lo largo del recorrido](ej13_fig5_potencial.png)

*Figura 5. $\Phi/n$ en función de la fracción recorrida. Cae de $\log n!/n\approx\log n-1{,}44$ a $\approx1{,}37$ en los primeros $\approx\log n$ accesos, y sube casi linealmente de vuelta hasta $\log n!/n$.*

| $n$ | $\Phi_0=\log n!$ | $\min_k\Phi_k$ | (en $k=$) | $\hat c_1$ | media de $\hat c_k$, $k\ge2$ | media de la cota del lema, $k\ge2$ |
|---|---|---|---|---|---|---|
| 64 | 296,0 | 87,2 | 4 | $-77{,}4$ | 5,29 | 13,19 |
| 256 | 1 684,0 | 351,7 | 6 | $-576{,}8$ | 6,56 | 16,82 |
| 1 024 | 8 769,0 | 1 403,7 | 8 | $-3\,348{,}8$ | 7,65 | 20,54 |

- **Los primeros $\approx\log n$ accesos** son los caros (costos $1023,512,257,128,67,33,18,9,7,3$ para $n=1024$, que suman $2\,057$, casi la mitad del total), y su costo amortizado es **muy negativo** ($\hat c_1=-3\,349$): liberan el crédito $\Phi_0\approx n\log n$ que el camino tenía almacenado, y el árbol queda con $\Phi\approx1{,}37\,n$ (balanceado).
- **Los $n-\log n$ accesos restantes** son baratos (costos $1$–$7$), pero su costo amortizado es grande ($\hat c_k\approx0{,}77\log n$ en promedio): cada uno recompone un poco de $\Phi$ porque el árbol se está *des*-balanceando de nuevo hasta volver al camino.

El lema acota cada $\hat c_k$ por **arriba** (con una holgura de factor $\approx2{,}7$ en la zona de relleno, tercera y cuarta columna de la derecha), pero no dice nada de lo que *debe* valer por **abajo**. Y el $\hat c_1=-3\,349$, que es el que "pone el total en $O(n)$", queda reemplazado por su cota $3\log n+1=31$. Ese cambio de $-3\,349$ por $+31$ (y los de los otros accesos del vaciado) es el lugar donde la cuenta pierde $\Theta(n\log n)$. En una frase: **el potencial $\Phi$ es perfecto para secuencias donde el árbol queda balanceado, y mide mal una secuencia que lo devuelve al estado de máximo potencial**.

![Costo real, amortizado y cota por acceso](ej13_fig2_por_acceso.png)

*Figura 2. $n=64$. Barras: costo real. Puntos azules: costo amortizado (los negativos, como $\hat c_1=-77$, no se ven en escala logarítmica). Cuadrados rojos: la cota $3\log n+1$ del lema para accesos a hojas (rellenos) o a nodos internos (huecos). El exceso entre el costo real y el amortizado es el crédito que reconstruye $\Phi$.*

### 4.3 La cota correcta es $\Theta(n)$

- **Cota inferior** (rigurosa): $T(n)\ge2n-2$ (sección 2).
- **Cota superior $O(n)$:** es el **teorema de acceso secuencial** de Tarjan (*Sequential access in splay trees takes linear time*, Combinatorica 5(4), 1985): acceder a $1,\dots,n$ en orden en un splay tree cuesta $O(n)$ rotaciones **desde cualquier árbol inicial**. No lo demuestro aquí, y vale subrayar por qué: **no sale del lema de acceso** (por (a) la cuenta del lema no puede dar menos de $n\log n$ para esta secuencia). La demostración de Tarjan usa un potencial distinto. En la literatura posterior se citan constantes explícitas del orden de $10\,n$ rotaciones; las que mido ($\approx4{,}41\,n$) están por debajo.
- **Qué sí queda demostrado aquí** sobre esta secuencia concreta: la recurrencia exacta del lema 2, que reduce el costo total a la suma de los $\lambda_j$ (largo de la espina izquierda del subárbol derecho): $c_{j+1}\le c_j/2+\lambda_j$, y para $j$ impar $c_{j+1}=\lfloor c_j/2\rfloor$. Así $T(n)=O(n)$ equivale a $\sum_j\lambda_j=O(n)$, y lo medido es $\sum\lambda_j\approx1{,}55\,n$ ($1\,582$ para $n=1\,024$; $87$ para $n=64$). Cota explícita de ese $\sum\lambda_j$ no la tengo, y por eso cito el teorema en lugar de afirmar la cota.

### 4.4 Pero el lema sí es ajustado en general

El lema dice $O(\log n)$ amortizado por acceso para **toda** secuencia. ¿Se puede mejorar? No: hay secuencias donde cualquier árbol paga $\Omega(\log n)$.

**Lema 4.** En cualquier árbol binario con $n$ nodos, más de la mitad de los nodos tienen profundidad $\ge\lfloor\log n\rfloor-1$.

*Demostración.* Hay a lo sumo $2^{d+1}-1$ nodos a profundidad $\le d$. Con $d=\lfloor\log n\rfloor-2$ son a lo sumo $2^{\lfloor\log n\rfloor-1}-1\le n/2-1<n/2$, porque $2^{\lfloor\log n\rfloor}\le n$. Luego más de $n/2$ nodos están a profundidad $>d$. $\square$

**Corolario.** Si la clave a acceder es uniforme sobre $1..n$ e independiente del árbol (que depende solo de los accesos anteriores), el costo esperado de un acceso es mayor que $\tfrac12(\lfloor\log n\rfloor-1)$ rotaciones, **sea cual sea el árbol**. Para $m$ accesos aleatorios el total esperado es $\Omega(m\log n)$, así que la cota $m(3\log n+1)$ del lema es ajustada salvo un factor constante ($\le6$ asintóticamente).

![Dónde la cota es ajustada y dónde no](ej13_fig4_ajustada.png)

*Figura 4. Rotaciones por acceso. Roja: $3\log n+1$ (el lema). Verde discontinua: la cota inferior $\tfrac12(\lfloor\log n\rfloor-1)$ que vale para cualquier árbol con accesos aleatorios. Naranja: splay con claves aleatorias (medido: $3{,}4,\ 5{,}9,\ 8{,}5,\ 11{,}4,\ 14{,}4,\ 17{,}3$ para $n=2^4,2^6,\dots,2^{14}$), entre las dos. Azul: splay con las claves en orden: plano en $\approx4{,}4$, lejos de la cota roja.*

La conclusión es esta: **la cota $O(\log n)$ por acceso es una propiedad de toda la clase de secuencias (y ahí es exacta), no de cada secuencia.** Para accesos aleatorios, el lema es casi óptimo; para el acceso secuencial, que es una secuencia "fácil", es un factor $\log n$ pesimista. El lema no ve la estructura de la secuencia, solo el tamaño de los subárboles.

---

## 5. El contraste con subir a la raíz (sección 6 de la conferencia)

Con la misma secuencia, subir a la raíz da $50{,}5;\ 100{,}5;\ 200{,}5;\ 400{,}5$ rotaciones por acceso para $n=100,\dots,800$: exactamente $(n+1)/2$, o sea $\approx n^2/2$ en total (una prueba lo acota por $n(n-1)/2\le T\le n^2/2+n$). Para esa heurística no hay lema de acceso, y la sección 5 de la conferencia explica por qué (el $+1$ de cada rotación no se paga). El experimento reproduce esa explicación: la diferencia entre $\Theta(n)$ y $\Theta(n^2)$ para la misma secuencia es el orden de dos rotaciones en el zig-zig. Con el splay, el costo es $\Theta(n)$ y la cota del lema pierde un $\log n$; con subir a la raíz el costo es $\Theta(n^2)$ y ninguna cota $O(m\log n)$ vale.

---

## 6. Casos de prueba

`ej13_test.py` tiene **32 pruebas** (`python3 -m unittest ej13_test -v`, unos 7 segundos, sin dependencias). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestSplayBasico` | 5 | `rotar`/`splay` preservan el orden y los punteros al padre en árboles al azar; el splay deja al nodo en la raíz y cuesta su profundidad; el zig-zig rota primero al padre (forma explícita para $n=3$, distinta a la de subir a la raíz); el camino tiene $\Phi_0=\log n!$ y la clave 1 a profundidad $n-1$; **los 8 árboles de la figura 1** coinciden con los impresos a mano |
| `TestSeccion6` | 4 | la tabla del PDF (4,2 / 4,2 / 4,3 / 4,4 y 50,5 / 100,5 / 200,5 / 400,5); las 3 rondas cuestan exactamente lo mismo; valores exactos de $T(n)$ ($T(8)=22,\ T(64)=256,\ T(100)=416,\ T(1000)=4374$); subir a la raíz cuesta $\approx n^2/2$ |
| `TestInvarianteEstructural` | 4 | lema 1 en **cada** acceso, $n\le150$ (raíz $=k$, hijo izquierdo $=P_{k-1}$, derecho con las claves $k+1..n$); el árbol vuelve al camino, $n\le300$; $\Phi_n=\Phi_0$; el costo de acceder a $k+1$ es el largo de la espina izquierda de $R_k$ |
| `TestRecurrenciaDeCostos` | 4 | $c_1=n-1$ y $c_2=\lfloor n/2\rfloor$; $c_{j+1}=\lfloor c_j/2\rfloor+\lambda_j$ para **todo $j$**, $n\le300$; $\lambda_j=0$ en los $j$ impares; $c_{j+1}=\lfloor c_j/2\rfloor$ para $j$ impar |
| `TestHojas` | 3 | los accesos impares tienen $s=1$ ($n\le300$); el invariante $I(k)$ (impares son hojas en $R_k$) en cada $k$, $n\le120$; al menos $\lceil n/2\rceil$ hojas accedidas |
| `TestLemaDeAcceso` | 5 | el lema se cumple en **cada acceso**; $\sum\hat c=T$ exactamente; $T\le B_{real}\le B_{per}\le B_5$; los números de $n=100$ a mano ($2093{,}2+524{,}8$); $B_{real}\ge\lceil n/2\rceil(3\log n+1)$ y el cociente con $T$ crece |
| `TestLaCotaNoEsAjustada` | 4 | $T\ge2n-2$; $T/n<4{,}5$ hasta $n=4096$; $T/n$ crece y se aplana ($4{,}4053$ en $n=4096$); cota/real crece con $n$ |
| `TestAccesosAleatorios` | 3 | lema 4 en el camino, árboles de búsqueda al azar y árboles casi completos, $n$ de 2 a 1024; el costo aleatorio medido cae entre $\tfrac12(\lfloor\log n\rfloor-1)$ y $3\log n+1$; el secuencial es $>2{,}5$ veces más barato que el aleatorio en $n=4096$ |

**Un error mío que sí encontré, no de las pruebas sino de la intuición.** Mi primera versión de la figura 2 decía en el título que los accesos a hojas "cuestan 1 o 2". Al mirar el gráfico vi que la barra del acceso 3 llegaba a $17$ ($c_3=17$ para $n=64$): una hoja puede costar mucho. El título estaba mal y lo corregí. Lo que sí vale (y es lo que importa para la cota) es que los accesos a hojas tienen rango $0$, no que cuesten poco. Los accesos que dividen el costo entre dos son los que *siguen* a un acceso impar.

---

## 7. Qué se lleva de este ejercicio

1. **La cota que da el lema:** $\sum c_i\le n(3\log n+1)+\log n!=O(n\log n)$; con $\Phi_n=\Phi_0$ (el árbol vuelve al camino) la cuenta se limpia a $n(3\log n+1)$.
2. **Lo que se mide:** $\approx4{,}2$–$4{,}4$ rotaciones por acceso, $T(n)\to\approx4{,}41\,n$; el costo real es $\Theta(n)$.
3. **No es ajustada para esta secuencia**: pierde un factor $\Theta(\log n)$ que crece sin límite ($6\times$ en $n=100$, $15\times$ en $n=2^{17}$). Y **no se arregla afinando la cuenta**: con los rangos verdaderos los $\lceil n/2\rceil$ accesos a hojas ya dan $\Omega(n\log n)$ (lema 3), y el potencial $\Phi$ del lema se vacía y se vuelve a llenar a lo largo del recorrido (figura 5). Para demostrar $O(n)$ hace falta otra herramienta (el teorema de acceso secuencial de Tarjan).
4. **Sí es ajustada en general**: accesos aleatorios obligan a cualquier árbol a $\Omega(\log n)$ por acceso (lema 4).
5. **Moraleja de la conferencia 4, vista desde este ejemplo:** un costo amortizado es una garantía de peor caso sobre *secuencias*, no sobre *cada* secuencia. Que una garantía sea ajustada para la clase no la hace ajustada para una secuencia concreta, y la estructura de la secuencia (aquí, la periodicidad) es lo que el lema no mira.

---

## Archivos de esta carpeta (ejercicio 13)

| archivo | contenido |
|---|---|
| `ejercicio-13.md` | este documento |
| `ej13_splay.py` | splay y subir a la raíz de la conferencia, potencial, `analisis_secuencial` (costo, tamaño, amortizado y cota por acceso), las cotas $B_5,\,B_{per},\,B_{real}$, accesos aleatorios. `python3 ej13_splay.py` imprime una tabla |
| `ej13_experimentos.py` | las tablas de las secciones 2, 4.1, 4.2 y 4.4 (`python3 ej13_experimentos.py`, unos 2 segundos) |
| `ej13_test.py` | las 32 pruebas |
| `ej13_figuras.py` | genera las cinco figuras (necesita `matplotlib` y `numpy`) |
| `ej13_fig1_arboles.png` … `ej13_fig5_potencial.png` | figuras 1 a 5 |
