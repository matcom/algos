# Pregunta 6: 

**[demostración]** Menger, versión de vértices: en un grafo dirigido, si $(u, w)$ no es arista, el máximo de caminos de $u$ a $w$ sin vértices internos comunes es igual al mínimo de vértices (distintos de $u$ y $w$) cuya eliminación deja a $w$ inalcanzable. Demuéstralo con flujo máximo, desdoblando cada vértice $v$ en $v_{\text{in}} \to v_{\text{out}}$ con capacidad 1. ¿Qué capacidad llevan las demás aristas, y por qué el corte mínimo no las usa?

---

## Convenciones

$G = (V, E)$ es un grafo dirigido, $u \ne w$ son dos vértices y $(u, w) \notin E$. Dos caminos de $u$ a $w$ son **internamente disjuntos** si no comparten ningún vértice salvo $u$ y $w$. Un **separador** es un conjunto $X \subseteq V \setminus \{u, w\}$ tal que en $G - X$ no hay camino de $u$ a $w$. Llamamos $\kappa$ al máximo número de caminos internamente disjuntos y $\sigma$ al tamaño mínimo de un separador. Hay que demostrar $\kappa = \sigma$.

Si $(u, w)$ fuera arista, ningún conjunto de vértices internos la cortaría y $\sigma$ no existiría; por eso el enunciado la excluye.

## La red desdoblada

Construimos una red $G'$:

- $u$ y $w$ quedan como un solo vértice cada uno: $u$ es la fuente y $w$ el sumidero.
- Cada $v \in V \setminus \{u, w\}$ se desdobla en $v_{\text{in}}$ y $v_{\text{out}}$, con una arista $v_{\text{in}} \to v_{\text{out}}$ de **capacidad 1**.
- Cada arista $(x, y) \in E$ se convierte en una arista $\text{out}(x) \to \text{in}(y)$ de **capacidad $\infty$**, donde $\text{out}(u) = \text{in}(u) = u$, $\text{out}(w) = \text{in}(w) = w$, y para los demás $\text{in}(v) = v_{\text{in}}$, $\text{out}(v) = v_{\text{out}}$.

Todo lo que entra a $v$ llega a $v_{\text{in}}$, todo lo que sale de $v$ parte de $v_{\text{out}}$, y para pasar por $v$ hay que cruzar la arista de capacidad 1. Así un vértice se convierte en una arista, y "no compartir vértices" se convierte en "no pasar dos veces por una arista de capacidad 1". En el código, $\infty$ es el `INF` del capítulo, y Dinic funciona igual porque los empujes toman mínimos y siempre hay una arista finita en el camino (ver abajo).

Con el grafo de ejemplo de la figura 1 ($u \to a, b, c$; $a \to d$; $b \to d, e$; $c \to e$; $d, e \to w$), $G'$ tiene 12 vértices y 14 aristas (5 de desdoblamiento y 9 originales).

## Flujo máximo $= \kappa$

**Lema 1.** El flujo máximo de $G'$ es finito y vale $\kappa$.

*Demostración.*

1. *Es finito.* Toda arista que sale de $u$ en $G'$ llega a algún $v_{\text{in}}$, porque $(u, w) \notin E$. El corte $S = \{u\} \cup \{v_{\text{in}} : (u, v) \in E\}$ deja cruzando solo las aristas $v_{\text{in}} \to v_{\text{out}}$ de esos $v$ (las aristas que salen de $v_{\text{in}}$ son solo esa), así que su capacidad es a lo sumo $V - 2$. Por el Lema 2 del capítulo, el flujo máximo es a lo sumo $V - 2$.
2. *Flujo $\ge \kappa$.* Sean $P_1, \dots, P_\kappa$ caminos internamente disjuntos de $u$ a $w$ en $G$, sin repetir vértices. Cada $P_i = u\, v_1 \dots v_r\, w$ se convierte en el camino $u \to v_{1,\text{in}} \to v_{1,\text{out}} \to \dots \to v_{r,\text{out}} \to w$ de $G'$. Mandamos 1 por cada uno. Las aristas de capacidad 1 que usan son las de sus vértices internos, que son distintos de un camino a otro, así que cada una lleva a lo sumo 1; las de capacidad $\infty$ no tienen problema. Se cumple la conservación porque es una suma de caminos. Es un flujo de valor $\kappa$.
3. *Flujo $\le \kappa$.* Por la integralidad de la §4 (las capacidades finitas son enteras y el flujo máximo es finito; en el código, `INF` menos un entero sigue siendo `INF` y no rompe nada), hay un flujo máximo entero $g$ de valor $k$. Lo descomponemos en $k$ caminos de $u$ a $w$ en $G'$ (§12), sin ciclos. Cada camino alterna: llega a $v_{\text{in}}$ por una arista original, cruza $v_{\text{in}} \to v_{\text{out}}$ (es la única salida de $v_{\text{in}}$) y sale por una arista original. Contrayendo cada par $v_{\text{in}} v_{\text{out}}$ a $v$, sale un camino de $u$ a $w$ en $G$. Dos de esos caminos no comparten un vértice interno $v$, porque los dos cruzarían $v_{\text{in}} \to v_{\text{out}}$, que lleva a lo sumo 1 unidad. Hay $k$ caminos internamente disjuntos, así que $k \le \kappa$. $\square$

## Corte mínimo $= \sigma$, y por qué no usa las aristas originales

**Lema 2.** Todo corte de capacidad finita de $G'$ cruza solo aristas de desdoblamiento, y $\{v : v_{\text{in}} \in S,\ v_{\text{out}} \in T\}$ es un separador de tamaño igual a la capacidad del corte.

*Demostración.*

1. Si el corte $(S, T)$ cruzara una arista original, su capacidad sería $\infty$. Como es finita, solo cruza aristas $v_{\text{in}} \to v_{\text{out}}$, cada una de capacidad 1. Sea $X$ el conjunto de esos $v$: $|X| = c(S, T)$.
2. $X$ es un separador. Sea $u = x_0, x_1, \dots, x_m = w$ un camino de $G$ que no toca $X$. Veamos por inducción que $\text{out}(x_i) \in S$. Para $i = 0$, $\text{out}(u) = u \in S$. Si $\text{out}(x_{i-1}) \in S$, la arista original $\text{out}(x_{i-1}) \to \text{in}(x_i)$ no cruza el corte, así que $\text{in}(x_i) \in S$. Si $x_i = w$, eso dice $w \in S$, contradicción con $w \in T$. Si no, como $x_i \notin X$, la arista $x_{i,\text{in}} \to x_{i,\text{out}}$ tampoco cruza, y $\text{out}(x_i) \in S$. Así que todo camino de $u$ a $w$ toca $X$. $\square$

**Lema 3.** Para todo separador $X$ hay un corte de $G'$ de capacidad a lo sumo $|X|$.

*Demostración.* Sea $S$ el conjunto de vértices de $G'$ alcanzables desde $u$ sin usar las aristas $v_{\text{in}} \to v_{\text{out}}$ con $v \in X$. Si $w \in S$, el camino de $G'$ que lo alcanza, contraído, sería un camino de $u$ a $w$ en $G - X$: no puede ser. Así que $(S, T)$ es un corte. Una arista que sale de $S$ y llega a $T$ tiene que ser una de las prohibidas, porque cualquier otra arista que sale de un vértice alcanzable lleva a otro alcanzable. Su capacidad es a lo sumo $|X|$. $\square$

**Teorema (Menger, vértices).** $\kappa = \sigma$.

*Demostración.* Por el Lema 2, el corte mínimo de $G'$, que es finito por el paso 1 del Lema 1, da un separador de su mismo tamaño: $\sigma \le \min c(S, T)$. Por el Lema 3, $\min c(S, T) \le \sigma$. Entonces el corte mínimo vale $\sigma$. Por el teorema de Max-Flow Min-Cut (§6), el flujo máximo también, y por el Lema 1 ese flujo vale $\kappa$. $\blacksquare$

**¿Qué capacidad llevan las demás aristas, y por qué el corte mínimo no las usa?** Llevan capacidad infinita, y entonces cualquier corte que cruce una de ellas vale $\infty$, mientras que hay cortes finitos (paso 1 del Lema 1). Por eso el corte mínimo solo cruza aristas $v_{\text{in}} \to v_{\text{out}}$, que son exactamente vértices de $G$. Basta cualquier capacidad mayor que $V - 2$: un corte que cruce una arista así ya cuesta más que el separador trivial $V \setminus \{u, w\}$. Con capacidad 1 el **valor** del flujo sigue siendo $\kappa$ (los caminos internamente disjuntos no comparten aristas, porque compartir una arista $(x, y)$ obliga a compartir $x$ o $y$, y alguno es interno ya que $(u, w) \notin E$), pero el corte mínimo puede cruzar una arista original en lugar de un vértice, y habría que traducirlo a mano a un separador.

**El ejemplo.** En el grafo de la figura 1, Dinic manda 2 por $u\,a\,d\,w$ y $u\,b\,e\,w$. El corte de la residual final cruza $d_{\text{in}} \to d_{\text{out}}$ y $e_{\text{in}} \to e_{\text{out}}$: el separador es $\{d, e\}$, de tamaño 2, y por el teorema no hay 3 caminos internamente disjuntos (todos pasan por $d$ o por $e$). La fuerza bruta da lo mismo: 2 caminos y separador mínimo 2.

**Comprobación.** El script compara, en 600 grafos dirigidos al azar de 3 a 8 vértices sin arista $u \to w$, el máximo de caminos internamente disjuntos (enumerando caminos simples), el separador mínimo (enumerando subconjuntos) y el flujo de $G'$ con capacidad $\infty$, $V - 1$ y 1 en las aristas originales. Las cinco cantidades coinciden en los 600, los caminos de la descomposición son caminos de $G$ sin vértices internos comunes, y el separador leído del corte desconecta $w$. Con capacidad $\infty$ o $V - 1$, el corte de la residual nunca cruza una arista original; con capacidad 1 la cruza en 250 de los 600 grafos. Por ejemplo, con $u = 0$, $w = 6$ y aristas $0 \to 3$, $2 \to 4$, $3 \to 6$, $4 \to 3$, $4 \to 5$, el corte con capacidad 1 cruza la arista original $u \to 3_{\text{in}}$ en lugar de $3_{\text{in}} \to 3_{\text{out}}$ (el separador es $\{3\}$ en los dos casos, pero hay que traducirlo).

**Conclusión.** Desdoblar cada vértice en una arista de capacidad 1 convierte los caminos internamente disjuntos en un flujo entero (Lema 1) y los separadores en cortes (Lemas 2 y 3). Las aristas originales llevan capacidad infinita para que ningún corte finito las cruce, y así el corte mínimo es un conjunto de vértices. Max-Flow Min-Cut da entonces $\kappa = \sigma$.

## Código

`extra 06/generate.py` construye $G'$, corre el `dinic` del capítulo, descompone el flujo en caminos y lee el corte con los alcanzables de la residual final (§6). La salida está en `salida.txt`.

**`fig1_desdoblamiento.png` (la red desdoblada).** A la izquierda, el grafo de ejemplo; a la derecha, $G'$, con las aristas $v_{\text{in}} \to v_{\text{out}}$ de capacidad 1 en azul y las aristas originales, de capacidad $\infty$, en gris.

**`fig2_caminos_y_separador.png` (el ejemplo resuelto).** A la izquierda, los dos caminos internamente disjuntos que salen de la descomposición del flujo. A la derecha, el lado $S$ del corte de la residual final (sombreado) y las dos aristas que cruza, en rojo: son las de $d$ y $e$, el separador.

**`fig3_comprobacion.png` (comprobación experimental).** A la izquierda, cuántos de los 600 grafos tienen cada valor común de las tres cantidades. A la derecha, en cuántos el corte de la residual cruza alguna arista original, según la capacidad que se les dé: 0 con $\infty$ y con $V - 1$, 250 con 1. Respalda la demostración, pero no la sustituye.
