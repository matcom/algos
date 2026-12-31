# Pregunta 10: 

[entrada que rompe] Construye una familia de instancias de mochila, una para cada $n$, en la que `mochila_bb` visite al menos $2^n / \mathrm{poly}(n)$ nodos. Demuestra la cota y compruébala midiendo.

---

## La familia

**Idea.** La cota de `mochila_bb` es la mochila fraccionaria, que puede llenar la capacidad con un trozo de objeto. Si todos los objetos pesan 2 y la capacidad es impar, una solución 0-1 deja siempre una unidad vacía, pero la fraccionaria la llena con medio objeto. La cota queda 1 por encima del óptimo en casi todo el árbol, y como la poda pide $c \le \text{mejor}$, casi nunca se poda.

**Definición.** Para cada $n \ge 1$, sea $t = \lfloor (n-1)/2 \rfloor$ y

$$p_i = v_i = 2 \quad (i = 1, \dots, n), \qquad W = 2t + 1.$$

Es una mochila con valores iguales a los pesos, la de la batería "iguales" de la §5: en el fondo, una suma de subconjuntos.

## Lo que hace `mochila_bb` en la familia

Todas las densidades valen 1, así que el orden de la §2 da lo mismo. Un nodo del árbol queda determinado por su profundidad $i$, el número $j$ de objetos tomados y el número $s = i - j$ de descartados. Lleva ganado $g = 2j$, le queda la capacidad $\text{cap} = W - 2j = 2(t - j) + 1$ y le faltan $r = n - i$ objetos.

**Lema A.** El óptimo es $2t$.

**Demostración.** $t + 1$ objetos pesan $2t + 2 > W$, así que caben a lo sumo $t$, con valor $\le 2t$. Como $t \le (n-1)/2 < n$, hay al menos $t$ objetos, y $t$ de ellos pesan $2t \le W$ y valen $2t$. $\square$

**Lema B.** En un nodo interno ($i < n$), la cota vale $c = \min\bigl(W,\ 2j + 2r\bigr)$.

**Demostración.** El goloso de la §3 mete objetos enteros mientras quepan. La capacidad $\text{cap} = 2(t - j) + 1$ es impar.

1. Si $r \ge t - j + 1$, mete $t - j$ objetos enteros, que pesan $2(t - j)$, y queda capacidad 1. El siguiente objeto no cabe, y toma la fracción $1/2$, que vale 1. La cota es $c = 2j + 2(t - j) + 1 = W$.
2. Si $r \le t - j$, caben todos los que faltan, porque $2r \le 2(t-j) < \text{cap}$, y $c = 2j + 2r$.

En los dos casos, $c = \min(W, 2j + 2r)$, porque $2j + 2r \ge 2t + 2 > W$ en el primero y $2j + 2r \le 2t < W$ en el segundo. $\square$

**Lema C.** Si $j \le t$ y $s \le n - t - 1$, la cota del nodo es $W$, y el nodo no se poda.

**Demostración.** $r = n - j - s$, así que $j + r = n - s \ge t + 1$, es decir, $2j + 2r \ge 2t + 2 > W$, y por el lema B, $c = W$. Cada valor de `mejor` es el de una solución factible, y por el lema A, $\text{mejor} \le 2t < W = c$. La prueba $c \le \text{mejor}$ falla. $\square$

## La cota inferior

**Teorema D.** En la familia, `mochila_bb` visita al menos $\binom{n-1}{t} \ge \dfrac{2^{n-1}}{n}$ nodos.

**Demostración.** Llamemos **buenos** a los nodos internos con $j \le t$ y $s \le n - t - 1$.

1. *Todo nodo bueno se visita y se abre.* Por inducción en la profundidad. La raíz ($j = s = 0$) es buena y se visita. Por el lema C no se poda: se abre. Sea $x$ un nodo bueno a profundidad $i \ge 1$. Su padre tiene un objeto menos tomado o un objeto menos descartado, así que también cumple $j \le t$ y $s \le n - t - 1$, y está a profundidad $i - 1 < n$: es bueno. Por inducción, el padre se visita y se abre. Falta ver que el padre crea a $x$.
   - Si $x$ es su hijo "no tomar", el padre siempre lo crea.
   - Si $x$ es su hijo "tomar", $x$ tiene $j \ge 1$ tomados y el padre $j - 1 \le t - 1$. La capacidad del padre es $2(t - (j - 1)) + 1 \ge 3 \ge 2$, así que el objeto cabe y el hijo se crea.

   Luego $x$ se visita y, por el lema C, se abre.
2. *Hay muchos nodos buenos.* A profundidad $n - 1$, los nodos con $j = t$ y $s = n - 1 - t$ son buenos: $j \le t$, $s \le n - t - 1$ e $i = n - 1 < n$. Hay uno por cada forma de elegir qué $t$ de los primeros $n - 1$ objetos se tomaron, es decir, $\binom{n-1}{t}$.
3. *El binomio central.* $t = \lfloor (n-1)/2 \rfloor$, así que $\binom{n-1}{t}$ es el mayor de los $n$ coeficientes $\binom{n-1}{0}, \dots, \binom{n-1}{n-1}$, que suman $2^{n-1}$. Luego $\binom{n-1}{t} \ge 2^{n-1}/n$.

En total, `mochila_bb` visita al menos $\binom{n-1}{t} \ge 2^{n-1}/n = 2^n / (2n)$ nodos, que es $2^n / \mathrm{poly}(n)$. $\blacksquare$

**La cuenta exacta.** El mismo argumento da todos los nodos. Se abren exactamente los nodos buenos: los demás nodos internos tienen $j + r \le t$, y por el lema B, $c = 2j + 2r \le 2t$. Además `mejor` vale $2t$ desde el primer descenso, que toma $t$ objetos. Los visitados son la raíz más los hijos de los nodos buenos:

$$\text{nodos}(n) = 1 + \sum_{\substack{i < n,\ j \le t \\ i - j \le n - t - 1}} \binom{i}{j}\, \bigl(1 + [\,j + 1 \le t\,]\bigr).$$

## Comprobación midiendo

`extra 10/generate.py` corre la `mochila_bb` del capítulo, copiada sin cambios, sobre la familia para $n = 1, \dots, 22$. En todos los casos el óptimo es $2t$, los nodos medidos coinciden **exactamente** con la fórmula de arriba, y superan a $\binom{n-1}{t}$ y a $2^{n-1}/n$. Algunos valores:

| $n$ | $W$ | óptimo | nodos medidos | $\binom{n-1}{t}$ | $2^{n-1}/n$ | $2^{n+1} - 1$ |
|---|---|---|---|---|---|---|
| 10 | 9 | 8 | 671 | 126 | 51.2 | 2047 |
| 15 | 15 | 14 | 19 304 | 3432 | 1092.3 | 65 535 |
| 20 | 19 | 18 | 520 675 | 92 378 | 26 214.4 | 2 097 151 |
| 22 | 21 | 20 | 1 998 723 | 352 716 | 95 325.1 | 8 388 607 |

Con $n = 9$, todos los nodos abiertos tienen cota $9 = W$ y todos los podados tienen cota $8 = 2t$, como dicen los lemas B y C. El cociente nodos$/2^n$ baja despacio, de 0.655 en $n = 10$ a 0.477 en $n = 22$, y nodos$\cdot\sqrt n / 2^n$ queda entre 2.07 y 2.24 en ese rango. La medición respalda la demostración, pero no la sustituye.

**Por qué falla la poda.** La relajación fraccionaria no ve la paridad: siempre puede usar medio objeto para llenar la unidad impar, y una solución 0-1 nunca puede. La diferencia entre la cota y el óptimo es exactamente 1 en todo nodo bueno, y no se cierra hasta que quedan pocos objetos. Redondear la cota hacia abajo no ayuda, porque $W$ ya es entero. La misma instancia la resuelve al instante la programación dinámica de $O(nW) = O(n^2)$, porque $W$ es chico. Es otro ejemplo de lo que dice la §6: la poda garantiza la respuesta, no el tiempo.

**Conclusión.** Con $n$ objetos de peso y valor 2 y capacidad impar $W = 2\lfloor (n-1)/2 \rfloor + 1$, la cota fraccionaria vale $W$, uno más que el óptimo, en todo nodo con a lo sumo $t$ objetos tomados y a lo sumo $n - t - 1$ descartados. Ninguno de esos nodos se poda, y solo los de profundidad $n - 1$ ya son $\binom{n-1}{t} \ge 2^{n-1}/n$.

## Código

**`fig1_estados.png` (la cota inferior).** Para $n = 11$, la rejilla de estados $(j, s)$, con los nodos visitados en cada uno. Los azules son los nodos buenos, con cota $W$, que se abren. Los rojos se visitan y se podan, y son los de $s = n - t$. Los grises son las hojas visitadas, y los claros no se visitan. La casilla verde es $(t, n - t - 1)$, con los $\binom{10}{5} = 252$ nodos de la demostración. La suma de la rejilla es 1385, el número medido.

**`fig2_nodos.png` (comprobación midiendo).** A la izquierda, en escala logarítmica, los nodos medidos frente al árbol completo $2^{n+1} - 1$, a $\binom{n-1}{t}$ y a la cota demostrada $2^{n-1}/n$. Las cuatro curvas son paralelas: todas crecen como $2^n$ salvo un factor polinomial. A la derecha, el cociente nodos$/2^n$, que baja despacio, y nodos$\cdot\sqrt n/2^n$, que se mantiene casi constante.
