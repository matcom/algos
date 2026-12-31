# Pregunta 3: 

**[entrada que rompe]** La red tiene $s{\to}a$, $s{\to}b$, $a{\to}t$ y $b{\to}t$ con capacidad $C$, y $a{\to}b$ con capacidad 1. Da una sucesión de caminos de aumento con la que Ford-Fulkerson hace $2C$ aumentos. ¿Cuántos hace Edmonds-Karp? ¿Qué dice esto de la cota de la §4?

---

## Convenciones

$C \ge 1$ es entero. Escribimos el flujo como el vector $(f(s,a), f(s,b), f(a,t), f(b,t), f(a,b))$. Ford-Fulkerson (§4) aumenta por **cualquier** camino de $s$ a $t$ en la residual $G_f$ y manda el mínimo de sus capacidades residuales. Edmonds-Karp (§7) es el caso en que el camino tiene el menor número de aristas, que es lo que hace el `ford_fulkerson` del capítulo con su BFS.

El flujo máximo vale $2C$. El flujo $(C, C, C, C, 0)$ tiene valor $2C$, y el corte $(\{s\}, \{a, b, t\})$ tiene capacidad $c(s,a) + c(s,b) = 2C$; por el Lema 2, ninguno de los dos se puede mejorar.

## Una sucesión de caminos con $2C$ aumentos

Alternamos dos caminos:

- en los aumentos impares, $P_1 = s\,a\,b\,t$, que usa la arista $a \to b$ hacia adelante;
- en los pares, $P_2 = s\,b\,a\,t$, que usa la **inversa** $b \to a$ de la residual, es decir, devuelve la unidad que $P_1$ puso en $a \to b$.

**Lema.** Para $k = 0, 1, \dots, C - 1$: si después de $2k$ aumentos el flujo es $(k, k, k, k, 0)$, entonces $P_1$ es un camino de aumento con sobrante 1, el flujo pasa a $(k+1, k, k, k+1, 1)$, después $P_2$ es un camino de aumento con sobrante 1, y el flujo pasa a $(k+1, k+1, k+1, k+1, 0)$.

**Demostración.**

1. *Aumento $2k + 1$, por $P_1$.* Con el flujo $(k, k, k, k, 0)$, las capacidades residuales de $s \to a$, $a \to b$ y $b \to t$ son $C - k$, $1 - 0 = 1$ y $C - k$. Como $k \le C - 1$, las tres son positivas: $P_1$ está en $G_f$, y su sobrante es $\min(C - k, 1, C - k) = 1$. Mandar 1 suma 1 en $f(s,a)$, $f(a,b)$ y $f(b,t)$: el flujo queda $(k+1, k, k, k+1, 1)$.
2. *Aumento $2k + 2$, por $P_2$.* Ahora las residuales de $s \to b$, de la inversa $b \to a$ (que vale $f(a, b) = 1$) y de $a \to t$ son $C - k$, 1 y $C - k$, todas positivas. El sobrante es otra vez $\min(C - k, 1, C - k) = 1$. Mandar 1 suma 1 en $f(s,b)$ y $f(a,t)$, y **resta** 1 en $f(a,b)$, porque se usa su inversa: el flujo queda $(k+1, k+1, k+1, k+1, 0)$. $\square$

Partiendo del flujo nulo ($k = 0$) y aplicando el lema $C$ veces, se llega a $(C, C, C, C, 0)$ después de exactamente $2C$ aumentos, cada uno de valor 1. Ese flujo vale $2C$, que es el máximo, así que no queda ningún camino de aumento (teorema de la §6: si lo hubiera, el flujo no sería máximo) y Ford-Fulkerson se detiene. Hace **$2C$ aumentos**.

Con $C = 3$ (el script comprueba en cada paso que el camino está en la residual, que el sobrante es 1 y que se cumple el invariante):

| aumento | camino | flujo $(sa, sb, at, bt, ab)$ | valor |
|---|---|---|---|
| 1 | $s\,a\,b\,t$ | $(1, 0, 0, 1, 1)$ | 1 |
| 2 | $s\,b\,a\,t$ | $(1, 1, 1, 1, 0)$ | 2 |
| 3 | $s\,a\,b\,t$ | $(2, 1, 1, 2, 1)$ | 3 |
| 4 | $s\,b\,a\,t$ | $(2, 2, 2, 2, 0)$ | 4 |
| 5 | $s\,a\,b\,t$ | $(3, 2, 2, 3, 1)$ | 5 |
| 6 | $s\,b\,a\,t$ | $(3, 3, 3, 3, 0)$ | 6 |

La arista $a \to b$, de capacidad 1, es el cuello de botella de todos los caminos, y cada par de aumentos la llena y la vacía sin que eso sirva de nada al final: en el flujo máximo $f(a, b) = 0$.

## ¿Cuántos aumentos hace Edmonds-Karp?

**Dos, cualquiera sea $C$, y con cualquier forma de desempatar.**

**Demostración.** No hay arista $s \to t$, así que todo camino de $s$ a $t$ tiene al menos 2 aristas. Al principio los caminos de 2 aristas son $s\,a\,t$ y $s\,b\,t$. Edmonds-Karp toma uno de ellos, digamos $s\,a\,t$ (el otro caso es simétrico, cambiando $a$ por $b$). Su sobrante es $\min(C, C) = C$, y después de mandarlo, $s \to a$ y $a \to t$ quedan llenas. Las aristas de $s$, $b$ y $t$ no cambiaron, así que $s\,b\,t$ sigue en la residual con sobrante $C$, y como tiene 2 aristas, que es el mínimo posible, es el segundo camino elegido. Después del segundo aumento el flujo es $(C, C, C, C, 0)$, de valor $2C$, máximo, y el algoritmo se detiene. En ningún momento usa la arista $a \to b$: los caminos que la usan, $s\,a\,b\,t$ y $s\,b\,a\,t$, tienen 3 aristas, y mientras hay uno de 2 no se eligen. $\square$

El script lo confirma para $C = 1, 2, 3, 10, 100, \dots, 10^5$ con el `ford_fulkerson` del capítulo, en los dos órdenes posibles de las aristas de $s$: siempre 2 aumentos, $s\,a\,t$ y $s\,b\,t$ (o al revés), cada uno de valor $C$. Dinic hace **una sola fase**: los niveles son $\ell(s) = 0$, $\ell(a) = \ell(b) = 1$, $\ell(t) = 2$, la arista $a \to b$ une dos vértices del mismo nivel y queda fuera, y el flujo bloqueante satura las cuatro aristas restantes.

## ¿Qué dice esto de la cota de la §4?

La §4 demuestra que Ford-Fulkerson hace a lo sumo $C_s$ aumentos, donde $C_s$ es la suma de las capacidades que salen de $s$. Aquí $C_s = 2C$, y la sucesión de arriba hace exactamente $2C$ aumentos. Entonces:

1. **La cota es ajustada.** No se puede mejorar como función de $C_s$: hay redes, y con solo cuatro vértices, en las que una mala elección de caminos la alcanza exactamente.
2. **La cota no es polinomial en el tamaño de la entrada.** La red se describe con 5 capacidades de unos $\log_2 C$ bits cada una, pero el número de aumentos es $2C$, exponencial en esa cantidad de bits. Con $C = 2^{30}$, cada capacidad ocupa 31 bits y la entrada unos 155, y la sucesión hace $2^{31} = 2\,147\,483\,648$ aumentos, cuando Edmonds-Karp hace 2. Ford-Fulkerson con caminos arbitrarios es **pseudopolinomial**: polinomial en el valor de los números, no en su longitud.
3. **La elección del camino importa, y la §4 no la controla.** La cota de la §4 vale para cualquier elección, y por eso no puede ser mejor que la peor. Para tener una cota que no dependa de las capacidades hay que elegir bien: caminos más cortos (Edmonds-Karp, $O(VE)$ aumentos, §11) o fases con flujo bloqueante (Dinic, a lo sumo $V - 1$ fases, corolario del Lema 3). En esta red, $VE = 4 \cdot 5 = 20$, y Edmonds-Karp hace 2.

**Conclusión.** Alternando $s\,a\,b\,t$ y $s\,b\,a\,t$, cada aumento manda 1 por la arista de capacidad 1 y Ford-Fulkerson hace $2C$ aumentos. Edmonds-Karp hace 2 para cualquier $C$, y Dinic una fase. La cota $C_s$ de la §4 se alcanza exactamente, así que es la mejor posible para caminos arbitrarios, pero es exponencial en el tamaño de la entrada: solo sirve para demostrar que el algoritmo termina, no que sea eficiente.

## Código

`extra 03/generate.py` implementa Ford-Fulkerson con la sucesión alternada y comprueba con `assert`, en cada aumento, que el camino está en la residual, que su sobrante es 1 y que el flujo es el del lema. Además corre el `ford_fulkerson` del capítulo (Edmonds-Karp), con los dos órdenes de las aristas de $s$, y el `dinic` del capítulo, para $C$ de 1 a $10^5$. La salida está en `salida.txt`.

**`fig1_red_y_caminos.png` (la red y los caminos).** La red, con la arista $a \to b$ de capacidad 1 en rojo, y los dos caminos que se alternan. En el segundo, la arista curva es la inversa $b \to a$ de la residual.

**`fig2_aumentos.gif` (la sucesión, animación).** Los 6 aumentos con $C = 3$, con "flujo/capacidad" en cada arista y el camino del paso en verde. Cuando el camino recorre $a \to b$ al revés, esa arista también se pinta de verde, y su flujo vuelve a 0.

**`fig3_aumentos_vs_C.png` (aumentos según $C$).** En escala logarítmica, los aumentos de la sucesión alternada siguen exactamente la cota $C_s = 2C$, mientras que Edmonds-Karp se queda en 2 y Dinic en una fase. Respalda la demostración, pero no la sustituye.
