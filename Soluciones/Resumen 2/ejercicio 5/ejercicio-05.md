# Ejercicio 5 · Dinic como emparejamiento: qué garantiza antes de terminar

**[demostración]** · capítulos 10 (§10, ejercicio 10) y 13 (§3, §6, §7, §9, §12) · Resumen de la Parte II

> Sea $M$ el emparejamiento que tiene Dinic sobre la red bipartita del capítulo 13, §12, después de algunas fases, y $M^*$ uno máximo.
> (a) Demuestra que después de la primera fase $M$ es maximal: ninguna arista del grafo tiene sus dos extremos libres. ¿Qué fracción de $|M^*|$ garantiza eso? Compáralo con lo que garantiza el goloso del capítulo 10, §10, y su ejercicio 10.
> (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto. Demuestra que $|M| \ge \frac{j}{j+1}|M^*|$, con los Lemas 5 y 6 y la descomposición en caminos de la §12.
> (c) Usa el Lema 3 del capítulo 13 y la paridad de las distancias en la red bipartita para decir qué fracción de $|M^*|$ garantiza Dinic si se detiene después de $p$ fases.

Todo lo que se afirma abajo está ejecutado. El código está en [`ejercicio_05.py`](ejercicio_05.py) (incluye el `dinic` del capítulo 13 copiado sin cambios), las figuras las dibuja [`ejercicio_05_figuras.py`](ejercicio_05_figuras.py) y los 25 casos de prueba están en [`test_ejercicio_05.py`](test_ejercicio_05.py). La §6 dice de qué ejecución sale cada cifra.

## Respuestas

| parte | respuesta |
|---|---|
| (a) | Tras la fase 1 el flujo es **bloqueante** en un grafo de niveles que contiene todos los caminos $s\,x\,y\,t$. Cada uno tiene una arista saturada, o sea que cada arista del grafo toca un vértice emparejado: $M$ es maximal. Eso garantiza $|M| \ge \tfrac12 |M^*|$, y la mitad **es ajustada** (el camino de 3 aristas). Es **lo mismo** que garantiza el goloso del capítulo 10, y de hecho la fase 1 *es* un goloso; la diferencia es que Dinic **sigue**. |
| (b) | La residual de $M$ es unitaria (Lema 5) y su flujo máximo vale $|M^*| - |M|$ (Lema 6), que se descompone en $|M^*| - |M|$ caminos sin vértices internos comunes. Cada uno recorre al menos $j$ aristas de $M$, y como no comparten vértices, aristas distintas. Entonces $|M| \ge j\,(|M^*| - |M|)$, que es $|M| \ge \frac{j}{j+1}|M^*|$. Vale para **cualquier** emparejamiento, y es ajustada. |
| (c) | La red es bipartita entre $\{s\} \cup Y$ y $X \cup \{t\}$, así que toda distancia es **impar**: el $+1$ del Lema 3 se vuelve $+2$ y $d_q \ge 2q + 1$. Tras $p$ fases la distancia es al menos $2p + 3 = 2j + 3$, o sea $j \ge p$, y Dinic garantiza $\boxed{|M| \ge \tfrac{p}{p+1}\,|M^*|}$: $\tfrac12, \tfrac23, \tfrac34, \dots$ Es asintóticamente ajustada. |

---

## 0. El modelo y lo que se usa del libro

El grafo bipartito tiene lados $X$ e $Y$. La red tiene una fuente $s$ con una arista a cada $x \in X$, una arista de cada $y \in Y$ al sumidero $t$, y las aristas del grafo orientadas de $X$ a $Y$, todas con capacidad 1 (capítulo 13, §12). Con $V = |X| + |Y| + 2$ vértices, un flujo entero es un emparejamiento: las aristas $x \to y$ con flujo 1. A un emparejamiento $M$ le corresponde el flujo $f_M$ de valor $|M|$, y escribimos $G_M$ para su red residual.

Del libro se usa solo lo siguiente, todo con su demostración allá:

- **Camino de aumento** (§3): un camino de $s$ a $t$ en la residual.
- **Grafo de niveles y flujo bloqueante** (§7): $L_f$ tiene las aristas $(u, v)$ de la residual con $\ell(v) = \ell(u) + 1$; un flujo en $L_f$ es bloqueante si todo camino de $s$ a $t$ en $L_f$ tiene una arista saturada. Una **fase** suma un flujo bloqueante.
- **Lema 3** (§9): al terminar una fase que empezó a distancia $d$, todo camino de $s$ a $t$ en la residual tiene al menos $d + 1$ aristas.
- **Lema 5** (§12): la residual de un flujo entero en una red unitaria es unitaria. **Lema 6**: si $f^*$ es máximo, el flujo máximo de $G_f$ vale $|f^*| - |f|$.
- **Descomposición en caminos** (§12) y **integralidad** (§4): un flujo entero de valor $k$ se descompone en $k$ caminos, y en una red unitaria no comparten vértices internos.

## 1. La residual de un emparejamiento: dos hechos que usan los tres apartados

**Lema A (forma de los caminos).** Sea $M$ un emparejamiento. Todo camino simple de $s$ a $t$ en $G_M$ es de la forma

$$s \to x_0 \to y_1 \to x_1 \to y_2 \to \cdots \to x_k \to y_{k+1} \to t,$$

con $x_0$ libre, $y_{k+1}$ libre, $y_i$ emparejado con $x_i$ para $i = 1, \dots, k$, y las aristas $x_i \to y_{i+1}$ del grafo y fuera de $M$. Tiene $2k + 3$ aristas, de las cuales $k$ son inversas de aristas de $M$.

*Demostración.* Se mira qué aristas salen de cada vértice en la residual. De $s$ sale $s \to x$ solo si $x$ está libre (si no, está saturada). De un $x$ salen: $x \to y$ por cada arista del grafo que no está en $M$ (la de $M$, si la hay, está saturada), y $x \to s$ si $x$ está emparejado (la inversa de $s \to x$). De un $y$ salen: $y \to t$ solo si $y$ está libre, y $y \to x'$ si $y$ está emparejado con $x'$ (la inversa de la arista de $M$). Un camino simple no vuelve a $s$, así que desde $x_0$ baja por una arista fuera de $M$ a un $y_1$. Si $y_1$ está libre, sigue a $t$. Si no, la única salida es hacia su pareja $x_1$, y desde ahí otra vez fuera de $M$. Cada vuelta suma 2 aristas y una arista de $M$ recorrida al revés; más $s \to x_0$ y $y_{k+1} \to t$ dan $2k + 3$. $\square$

Es el camino alternante de la teoría de emparejamientos, y nos deja decir sin ambigüedad qué es $j$: **el menor $k$** que aparece, y la distancia de $s$ a $t$ en $G_M$ es entonces $2j + 3$.

**Lema B (paridad).** Sea $A = \{s\} \cup Y$ y $B = X \cup \{t\}$. Toda arista de la red une un vértice de $A$ con uno de $B$ ($s \to x$, $x \to y$, $y \to t$), y su inversa también. Por lo tanto, **para cualquier flujo $f$, toda arista de $G_f$ une $A$ con $B$**, y un camino de $s \in A$ a $t \in B$ alterna de lado en cada paso y tiene longitud **impar**. En particular toda distancia de $s$ a $t$ en una residual es impar. $\square$

Este lema no usa que el flujo sea entero ni que sea de un emparejamiento. Es la hipótesis que falta para (c), y la que un grafo dirigido cualquiera no tiene (un ciclo de longitud 3 ya la rompe).

## 2. (a) Tras la fase 1, $M$ es maximal

### 2.1 El grafo de niveles de la fase 1

Al empezar, el flujo es 0 y la residual es la red misma. La BFS da $\ell(s) = 0$, $\ell(x) = 1$ para todo $x \in X$ (todos tienen la arista $s \to x$), $\ell(y) = 2$ para todo $y$ con algún vecino, y $\ell(t) = 3$ si el grafo tiene alguna arista. (Sin aristas, $t$ es inalcanzable y $M = \emptyset$ ya es maximal.) El grafo de niveles $L$ contiene entonces **todas** las aristas $s \to x$, todas las aristas $x \to y$ del grafo (porque $\ell(y) = \ell(x) + 1$) y todas las $y \to t$ de vértices no aislados. En particular:

> por cada arista $\{x, y\}$ del grafo, el camino $s \to x \to y \to t$ está en $L$.

### 2.2 Demostración

Sea $\{x, y\}$ una arista del grafo. El camino $s \to x \to y \to t$ está en $L$, y el flujo de la fase es bloqueante, así que una de sus tres aristas está saturada, es decir, tiene flujo 1 (la fase 1 parte de flujo 0):

- si $s \to x$ está saturada, por conservación sale exactamente 1 de $x$, por alguna arista $x \to y'$ con flujo 1: $x$ está emparejado;
- si $y \to t$ está saturada, por conservación entra exactamente 1 en $y$: $y$ está emparejado;
- si $x \to y$ está saturada, $\{x, y\} \in M$: los dos lo están.

En los tres casos **al menos un extremo de $\{x, y\}$ está emparejado**. Como $f$ es entero, sus aristas $x \to y$ con flujo 1 forman un emparejamiento (§12), y no hay arista con los dos extremos libres: $M$ es maximal. $\square$

### 2.3 Qué fracción de $|M^*|$ garantiza

**Teorema.** Si $M$ es un emparejamiento maximal, $|M| \ge \tfrac12 |M^*|$.

*Demostración.* Cada arista de $M^*$ tiene un extremo cubierto por $M$, porque si no, sus dos extremos estarían libres y $M$ no sería maximal. A cada arista de $M^*$ se le asigna una arista de $M$ que toca uno de sus extremos. Una arista $\{x', y'\}$ de $M$ recibe a lo sumo **dos** aristas de $M^*$: una por $x'$ y otra por $y'$, porque $M^*$ es un emparejamiento y a cada vértice llega a lo sumo una de sus aristas. Entonces $|M^*| \le 2|M|$. $\square$

El 2 sale de que una arista tiene **un extremo en cada lado**. (Es el caso $j \ge 1$ de (b), porque una arista entre dos vértices libres sería un camino de aumento con 0 aristas de $M$.)

**La mitad es ajustada, incluso para Dinic.** En el camino de 3 aristas $x_1 - y_1 - x_2 - y_2$ con $s$ listando primero a $x_2$, la fase 1 empareja $x_2$ con $y_1$ (su primer vecino libre), y $x_1$ y $y_2$ se quedan sin pareja: $|M| = 1$, $|M^*| = 2$. La salida del código:

```
distancia 3  |M| = 1  M = [(1, 0)]
distancia 5  |M| = 2  M = [(0, 0), (1, 1)]
|M*| = 2
```

Con $t$ copias disjuntas se tiene $|M| = t$ y $|M^*| = 2t$ para todo $t$ (`test_a_la_mitad_es_ajustada_con_dinic`, $t = 1, \dots, 20$): ninguna constante mejor que $\tfrac12$ es verdad para la fase 1.

### 2.4 Un ejemplo trazado

Un grafo al azar con 13 aristas ($|X| = |Y| = 6$, semilla 131), con la lista de $s$ en el orden $x_2, x_5, x_0, x_1, x_3, x_4$:

```
aristas: (0,2) (0,3) (1,2) (1,3) (2,3) (2,4) (2,5) (3,0) (4,1) (4,5) (5,0) (5,1) (5,2)
```

Fase 1, a mano: $x_2$ toma su primer vecino, $y_3$. $x_5$ toma $y_0$. $x_0$ toma $y_2$. $x_1$ tiene vecinos $y_2, y_3$, ya tomados. $x_3$ tiene a $y_0$, tomado. $x_4$ toma $y_1$. Queda $M = \{x_0y_2, x_2y_3, x_4y_1, x_5y_0\}$, con libres $x_1, x_3$ e $y_4, y_5$. Ninguna arista une un libre con otro libre (las aristas de $x_1$ y $x_3$ van a $y_2, y_3, y_0$; las de $y_4$ e $y_5$ vienen de $x_2, x_4$), así que $M$ es maximal. El óptimo vale 6 y se tiene $4 \ge 6/2$.

![El emparejamiento tras la fase 1](ejercicio-05-fig-maximal.png)

*Figura 1. Izquierda: el grafo de la semilla 131 tras la fase 1 (naranja: $M$; azul punteado: las aristas de $M^*$ que no están en $M$). Los vértices blancos están libres y ninguna arista los une. Derecha: el caso ajustado.*

### 2.5 Comparación con el goloso del capítulo 10

El capítulo 10, §10, recorre las aristas por peso decreciente y agrega cada una si sigue siendo un emparejamiento, y el ejercicio 10 pide demostrar que para todo peso $w \ge 0$ obtiene al menos la mitad del peso óptimo, porque un emparejamiento es la intersección de dos matroides. Sin pesos (todos los $w = 1$), el goloso termina cuando ninguna arista cabe: es un emparejamiento **maximal**, y la demostración de la §2.3 vale tal cual. Entonces:

- **La garantía es la misma: $\tfrac12$.** Y los dos casos ajustados son el mismo: el camino de tres aristas, que el capítulo 10 dibuja con tres aristas de peso 6 donde el goloso toma la del medio y se queda con 6 de 12 (`test_a_el_ejemplo_del_cap10_es_el_mismo_camino`).
- **La fase 1 de Dinic es un goloso.** Procesa los $x$ en el orden de la lista de $s$ y cada uno toma su primer vecino libre. El código lo comprueba contra esa descripción en 3 000 grafos (`test_a_fase1_es_el_goloso_de_vertices`).
- **El 2 viene del mismo sitio.** Cada lado del grafo es una de las dos restricciones de partición del capítulo 10: una arista de $M$ bloquea a lo sumo una arista de $M^*$ por restricción, de ahí el 2; con $k$ restricciones sería $1/k$ (Korte y Hausmann, citados en la §10).
- **Lo que cambia es lo que viene después.** El goloso se detiene ahí, y $\tfrac12$ es todo lo que sabe. Dinic hace una fase más y la garantía sube a $\tfrac23$ (§4); y sigue hasta el óptimo. En cambio el goloso resuelve pesos y Dinic solo cardinalidad.

Los números: el goloso sin pesos, con las aristas en orden al azar, no bajó de $0{,}50$ en 4 000 grafos, y con pesos tampoco bajó de la mitad en 600 grafos chicos contra la enumeración (`test_a_goloso_del_cap10_tambien_garantiza_la_mitad`). Eso es una comprobación, no una demostración del ejercicio 10.

## 3. (b) $|M| \ge \frac{j}{j+1}|M^*|$

Sea $M$ un emparejamiento cualquiera, no solo uno que haya producido Dinic, y sea $j$ el menor $k$ del Lema A. (Si no hay camino de aumento, $M$ ya es máximo y no hay nada que demostrar.)

### 3.1 Demostración

Sea $m = |M^*| - |M|$.

1. **$G_M$ es unitaria** (Lema 5), porque la red bipartita lo es: capacidades 1, sin antiparalelas, y cada $x$ tiene una sola arista de entrada y cada $y$ una sola de salida.
2. **Su flujo máximo vale $m$** (Lema 6, con $f^* = f_{M^*}$): $|f^*| - |f_M| = |M^*| - |M|$.
3. Por la integralidad (§4) hay un flujo máximo **entero** $g$ en $G_M$, y se **descompone en $m$ caminos** de $s$ a $t$. Como $G_M$ es unitaria, por cada vértice interno pasa a lo sumo una unidad, así que los caminos **no comparten vértices internos**.
4. Cada camino $P_i$ es un camino de aumento, y por el Lema A recorre $k_i$ aristas de $M$ con $2k_i + 3$ aristas en total. Como $j$ es el mínimo, $k_i \ge j$.
5. Una arista de $M$ se recorre pasando por sus dos extremos, que son vértices internos. Caminos sin vértices internos comunes no pueden recorrer la misma arista de $M$, así que usan aristas de $M$ **distintas**.

Contando las aristas de $M$ que usan:

$$|M| \;\ge\; \sum_{i=1}^{m} k_i \;\ge\; j\,m \;=\; j\,(|M^*| - |M|).$$

Pasando $j|M|$ al otro lado, $(j + 1)|M| \ge j|M^*|$, es decir

$$\boxed{|M| \;\ge\; \frac{j}{j+1}\,|M^*|.} \qquad\square$$

Con $j = 1$ es la mitad de (a). La demostración usa cada hipótesis: el paso 1 es lo que da los vértices disjuntos (sin él, dos caminos podrían compartir una arista de $M$ y la suma del paso 5 sobrecontaría); el 2 da el número de caminos; el 4 es la definición de $j$.

### 3.2 La cota es ajustada

Un camino con $2j + 1$ aristas, $x_0 y_0 x_1 y_1 \cdots x_j y_j$, con $M$ las $j$ aristas $x_i y_{i-1}$ y $M^*$ las $j + 1$ aristas $x_i y_i$, tiene $|M| = j$, $|M^*| = j + 1$ y un solo camino de aumento, con $k = j$. Con $t$ copias disjuntas se da la **igualdad** $|M| = \frac{j}{j+1}|M^*|$ (`test_b_la_cota_es_ajustada`, $j = 1, \dots, 8$, $t = 1, \dots, 4$). Y no es un ejemplo ajeno a Dinic: las escaleras del capítulo 13, §12, dejan tras la fase 1 exactamente un camino así, con $j = m - 1$.

### 3.3 Un ejemplo resuelto

Dos caminos disjuntos, uno con $j = 2$ (5 aristas) y otro con $j = 3$ (7 aristas), más una arista suelta de $M$:

- $|M| = 2 + 3 + 1 = 6$, $|M^*| = 3 + 4 + 1 = 8$, y el menor $k$ es $j = 2$.
- Lema 5: la residual es unitaria (el código verifica la definición, incluido que no hay antiparalelas).
- Lema 6: su flujo máximo vale $2 = 8 - 6$.
- Descomposición: dos caminos, uno de $2 \cdot 2 + 3 = 7$ aristas con 2 de $M$, y otro de $2 \cdot 3 + 3 = 9$ aristas con 3 de $M$. Sin vértices internos comunes. La salida del código:

```
camino con 7 aristas, 2 de M: 0 -> 1 -> 9 -> 2 -> 10 -> 3 -> 11 -> 17
camino con 9 aristas, 3 de M: 0 -> 4 -> 12 -> 5 -> 13 -> 6 -> 14 -> 7 -> 15 -> 17
```

- Cuenta: $|M| = 6 \ge 2 + 3 = 5 \ge j\,m = 2 \cdot 2 = 4$, y $6 \ge \frac23 \cdot 8 = 5{,}33$. La arista suelta no entra en ningún camino y por eso hay holgura.

![Los caminos de la residual del ejemplo](ejercicio-05-fig-caminos.png)

*Figura 2. La descomposición del flujo máximo de $G_M$. Las flechas son aristas de la residual; las naranjas, aristas de $M$ recorridas de $y$ a $x$.*

## 4. (c) Si Dinic se detiene tras $p$ fases

### 4.1 Las distancias: $d_q \ge 2q + 1$

Sea $d_q$ la distancia de $s$ a $t$ al empezar la fase $q$. La primera es $d_1 = 3$. El Lema 3 dice que al terminar la fase $q$ todo camino tiene al menos $d_q + 1$ aristas, o sea $d_{q+1} \ge d_q + 1$. Pero por el Lema B toda distancia es impar, y el siguiente impar después de $d_q$ es $d_q + 2$. Entonces

$$d_{q+1} \;\ge\; d_q + 2 \qquad\text{y por inducción}\qquad d_q \;\ge\; 2q + 1.$$

(El caso base es $d_1 = 3 = 2 \cdot 1 + 1$.) El Lema 3 por sí solo daría $d_q \ge q + 2$.

![La distancia por fase](ejercicio-05-fig-distancias.png)

*Figura 3. Gris: lo que da el Lema 3 solo. Naranja: con la paridad. Los puntos azules son 1 500 grafos ralos al azar, todos sobre la recta naranja o por encima; los rojos son la familia adversaria de la §4.4, que la toca exactamente.*

### 4.2 La garantía

Sea $M$ el emparejamiento al terminar la fase $p$. Si $t$ ya es inalcanzable, $M$ es máximo. Si no, la fase $p+1$ empieza a distancia $d_{p+1} \ge 2p + 3$. Por el Lema A esa distancia vale $2j + 3$, así que $j \ge p$. Aplicando (b):

$$\boxed{|M| \;\ge\; \frac{p}{p+1}\,|M^*| \quad\text{después de } p \text{ fases.}} \qquad\square$$

Es decir, Dinic deja sin emparejar a lo sumo $|M^*|/(p+1)$ aristas del óptimo:

| fases $p$ | 1 | 2 | 3 | 4 | 9 | 99 |
|---|---|---|---|---|---|---|
| garantía $p/(p+1)$ | 50 % | 66,7 % | 75 % | 80 % | 90 % | 99 % |

Con $p = 1$ se recupera la mitad de (a). Obsérvese qué compra cada fase: el goloso se queda en el 50 % para siempre, y Dinic sube un escalón por fase, cada vez más chico.

### 4.3 El ejemplo de la semilla 131

| fase $q$ | distancia $d_q$ | $\lvert M\rvert$ | $\lvert M\rvert / \lvert M^*\rvert$ | cota $q/(q+1)$ | $j$ |
|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 4 | 0,667 | 0,500 | 1 |
| 2 | 5 | 5 | 0,833 | 0,667 | 2 |
| 3 | 7 | 6 | 1,000 | 0,750 | (máximo) |

$d_q = 2q + 1$ en las tres, y $j = q$ después de cada fase: aquí el $j \ge p$ se cumple con igualdad. La cota $p/(p+1)$ deja holgura porque este grafo tiene muchas aristas fuera de los caminos de aumento.

### 4.4 La garantía es asintóticamente ajustada

Para que $p/(p+1)$ no se pueda mejorar hace falta un grafo donde, tras $p$ fases, queden $|M^*|/(p+1)$ caminos de aumento disjuntos con exactamente $j = p$. La familia: escaleras de tamaños $2, 3, \dots, p$ (una de cada, para **forzar** $p$ fases, porque la de tamaño $m$ se completa en la fase $m$) y $t$ escaleras de tamaño $p + 1$ (que se completan en la fase $p + 1$). Con los $x_1$ al final de la lista de $s$, como en el capítulo 13, cada escalera de tamaño $m$ deja tras la fase 1 un único camino de $2m + 1$ aristas. Tras $p$ fases faltan exactamente $t$ aristas, y

$$\frac{|M|}{|M^*|} \;=\; 1 - \frac{t}{t\,(p+1) + c_p}, \qquad c_p = \tfrac{p(p+1)}{2} - 1, \qquad\text{que tiende a } \frac{p}{p+1} \text{ cuando } t \to \infty.$$

Con $t = 2000$:

| $p$ | $V$ | $\lvert M^*\rvert$ | $\lvert M\rvert$ tras $p$ fases | faltan | razón | $p/(p+1)$ | fases totales |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 002 | 4 000 | 2 000 | 2 000 | 0,50000 | 0,50000 | 2 |
| 2 | 12 006 | 6 002 | 4 002 | 2 000 | 0,66678 | 0,66667 | 3 |
| 3 | 16 012 | 8 005 | 6 005 | 2 000 | 0,75016 | 0,75000 | 4 |
| 4 | 20 020 | 10 009 | 8 009 | 2 000 | 0,80018 | 0,80000 | 5 |
| 5 | 24 030 | 12 014 | 10 014 | 2 000 | 0,83353 | 0,83333 | 6 |
| 6 | 28 042 | 14 020 | 12 020 | 2 000 | 0,85735 | 0,85714 | 7 |

(`test_c_la_garantia_es_asintoticamente_ajustada`: $p = 1, \dots, 6$, y las distancias de las fases son exactamente $3, 5, \dots, 2p + 3$.) Ninguna constante mejor que $\frac{p}{p+1}$ sirve para todos los grafos.

![Fracción de M* tras p fases](ejercicio-05-fig-garantia.png)

*Figura 4. La garantía $p/(p+1)$ (naranja), la familia adversaria (rombos rojos: la tocan), el peor caso medido en 4 000 grafos ralos al azar (cuadrados azules, mucho más arriba: los grafos al azar terminan en 2 a 5 fases) y el goloso del capítulo 10 (verde, fijo en la mitad).*

## 5. Observaciones

### 5.1 La paridad también mejora la cuenta de fases

La garantía de (c) implica una cota de fases mejor que la del capítulo. Tras $p$ fases faltan $m_p = |M^*| - |M| \le |M^*|/(p+1)$ aristas, y como $|M^*| \le (V-2)/2$ (hay a lo sumo $V - 2$ vértices que emparejar, de a dos), $m_p \le \lfloor (V-2)/(2p+2) \rfloor$. Cada fase siguiente suma al menos 1, así que **para todo $p \ge 0$**

$$\text{fases} \;\le\; p + \left\lfloor \frac{V - 2}{2p + 2} \right\rfloor.$$

El mínimo sobre $p$ es unos $\sqrt{2(V-2)} - 1$, contra los $2\sqrt V + 1$ de la §12 (que solo usa el $+1$ del Lema 3):

| $V$ | cota del libro $2\sqrt V + 1$ | con paridad (mejor $p$) |
|---:|---:|---:|
| 100 | 21,0 | 13 ($p = 4$) |
| 1 000 | 64,2 | 43 ($p = 19$) |
| 10 000 | 201,0 | 140 ($p = 64$) |
| 1 000 000 | 2 001,0 | 1 413 ($p = 683$) |

Una mejora de constante, $\sqrt2/2 \approx 0{,}71$. La cota se verifica para todo $p$ entre 0 y 39 en 2 000 grafos y en las escaleras (`test_c_fases_con_paridad`).

### 5.2 El error plantado del capítulo 13 no hace daño aquí

El error de la §10 (avanzar el puntero aunque a la arista le sobre capacidad) rompe Dinic sobre capacidades grandes. En la red bipartita **no cambia nada**: todas las capacidades valen 1, así que mandar flujo por una arista la satura, y el puntero tendría que avanzar de todos modos. El código lo comprueba fase por fase, distancia y emparejamiento, en 2 000 grafos (`test_a_el_error_plantado_es_inofensivo_en_la_red_bipartita`). Es un caso donde la hipótesis rota (capacidad mayor que lo mandado) simplemente no tiene entradas que la violen.

### 5.3 Qué hipótesis usa cada parte

| hipótesis | dónde se usa | qué pasa sin ella | prueba |
|---|---|---|---|
| el flujo de la fase es **bloqueante** | (a): cada camino $s\,x\,y\,t$ tiene una arista saturada | con un solo camino por fase la fase 1 no es maximal | mutación M1 (§6) |
| red **unitaria** (Lema 5) | (b): caminos sin vértices comunes, y de ahí aristas de $M$ distintas | sin la condición de grado los caminos pueden compartir vértices y la suma de (b) sobrecuenta (capítulo 13, ejercicio 5) | `test_lema5_residual_unitaria`, `test_control_de_es_unitaria` |
| red **bipartita** (Lema B) | (c): $+2$ por fase en vez de $+1$ | en un grafo dirigido general solo vale el Lema 3: $d_q \ge q + 2$ | `test_residual_une_siempre_A_con_B` |
| $M$ **cualquiera** | (b) | no se usa nada de cómo se construyó $M$ | `test_b_cota_para_todo_emparejamiento` |

## 6. Casos de prueba y cómo correrlos

```
python ejercicio_05.py            # el informe con los ejemplos de arriba
python ejercicio_05_figuras.py    # regenera las cuatro figuras (semillas fijas)
python test_ejercicio_05.py       # 25 pruebas, sin dependencias
pytest test_ejercicio_05.py       # las mismas, con pytest
```

| parte | pruebas | qué respaldan |
|---|---|---|
| oráculos | `test_kuhn_contra_fuerza_bruta`, `test_dinic_final_es_maximo` | el oráculo de Kuhn contra todos los subconjuntos (600 grafos), y que Dinic termina en un emparejamiento máximo (2 000 grafos) |
| §1 | `test_residual_une_siempre_A_con_B`, `test_toda_distancia_en_la_residual_es_impar` | los Lemas A y B: bipartición de la residual (3 000 emparejamientos) y distancia $= 2j + 3$ (4 000) |
| (a) | `test_a_fase1_es_maximal`, `test_a_distancia_inicial_es_3`, `test_a_fase1_es_el_goloso_de_vertices`, `test_a_garantia_de_la_mitad`, `test_a_cada_arista_de_Mstar_toca_a_M_y_cada_M_cubre_a_lo_sumo_dos`, `test_a_la_mitad_es_ajustada_con_dinic` | maximalidad (4 000 grafos), la fase 1 como goloso, el argumento de conteo, el caso ajustado |
| (a) vs cap. 10 | `test_a_goloso_del_cap10_tambien_garantiza_la_mitad`, `test_a_el_ejemplo_del_cap10_es_el_mismo_camino` | la comparación |
| (a) error plantado | `test_a_el_error_plantado_es_inofensivo_en_la_red_bipartita` | §5.2 |
| (b) | `test_lema5_residual_unitaria`, `test_control_de_es_unitaria`, `test_lema6_flujo_maximo_de_la_residual`, `test_descomposicion_en_caminos_disjuntos`, `test_b_cota_para_todo_emparejamiento`, `test_b_la_cota_es_ajustada`, `test_b_ejemplo_resuelto` | cada paso de la demostración con emparejamientos cualesquiera (3 000 a 6 000 casos), y el ejemplo |
| (c) | `test_c_distancias_impares_y_suben_de_dos_en_dos`, `test_c_distancias_y_garantia_tras_p_fases`, `test_c_la_garantia_es_asintoticamente_ajustada`, `test_c_fases_con_paridad`, `test_c_escaleras_del_libro_hacen_k_fases` | $d_q \ge 2q + 1$, $j \ge p$ y $|M_p| \ge \frac{p}{p+1}|M^*|$ en 4 000 grafos; la familia adversaria; la cota de fases |

**¿Las pruebas de verdad detectan errores?** Como en el ejercicio 1, se plantaron errores en una copia del código y se contó cuántas de las 25 pruebas fallan:

| error plantado | pruebas que fallan |
|---|---|
| la fase manda un solo camino (flujo **no** bloqueante) | 9 |
| $j$ calculado con un $+1$ de más | 5 |
| la residual olvida las aristas inversas | 4 |
| la BFS ve inversas sin capacidad (la distancia deja de subir y Dinic no termina) | 13 |
| el emparejamiento se lee de la arista equivocada del flujo | 7 |

Al primer intento una de las mutaciones parecía no fallar ninguna prueba. No era que la batería no la viera: Dinic dejaba de terminar y el proceso moría sin imprimir ningún "FALLA". Por eso `fases` vigila ahora el corolario del Lema 3 (a lo sumo $V - 1$ fases) y el ejecutor de pruebas captura cualquier excepción. Se probó además una sexta mutación, cambiar `nivel[v] == nivel[u] + 1` por `>=` en `empujar`, que no falla nada y **es correcta que no falle**: la BFS ya garantiza $\ell(v) \le \ell(u) + 1$ en toda arista residual (es el invariante del Lema 3), así que las dos condiciones son equivalentes.

<details>
<summary>Salida de <code>python ejercicio_05.py</code></summary>

```
== (a) Fase 1 sobre el camino de 3 aristas x1-y1-x2-y2 (el caso ajustado) ==
distancia 3  |M| = 1  M = [(1, 0)]
distancia 5  |M| = 2  M = [(0, 0), (1, 1)]
|M*| = 2

== (b) El ejemplo resuelto: caminos con j = 2 y j = 3 y una arista suelta ==
|M| = 6, |M*| = 8, j = 2, cota j/(j+1)|M*| = 5.333
flujo máximo de G_f = 2 (Lema 6: |M*| - |M| = 2); G_f unitaria: True
  camino con 7 aristas, 2 de M: 0 -> 1 -> 9 -> 2 -> 10 -> 3 -> 11 -> 17
  camino con 9 aristas, 3 de M: 0 -> 4 -> 12 -> 5 -> 13 -> 6 -> 14 -> 7 -> 15 -> 17

== (c) Distancias y garantía por fase: familia adversaria p=4, 30 copias ==
V = 320, |M*| = 159
fase 1: distancia 3  |M| = 126  |M|/|M*| = 0.7925  cota q/(q+1) = 0.5000
fase 2: distancia 5  |M| = 127  |M|/|M*| = 0.7987  cota q/(q+1) = 0.6667
fase 3: distancia 7  |M| = 128  |M|/|M*| = 0.8050  cota q/(q+1) = 0.7500
fase 4: distancia 9  |M| = 129  |M|/|M*| = 0.8113  cota q/(q+1) = 0.8000
fase 5: distancia 11  |M| = 159  |M|/|M*| = 1.0000  cota q/(q+1) = 0.8333
```

</details>

<details>
<summary>Salida de <code>python ejercicio_05_figuras.py</code> (las cifras de la Figura 4)</summary>

```
figuras escritas en /mnt/user-data/outputs
peor razón medida (grafos ralos): {1: 0.5, 2: 0.8, 3: 0.9167, 4: 0.9667, 5: 1.0, 6: 1.0, 7: 1.0, 8: 1.0}
familia adversaria:               {1: 0.5, 2: 0.6668, 3: 0.7502, 4: 0.8002, 5: 0.8335, 6: 0.8573, 7: 0.8752, 8: 0.8891}
cota p/(p+1):                     {1: 0.5, 2: 0.6667, 3: 0.75, 4: 0.8, 5: 0.8333, 6: 0.8571, 7: 0.875, 8: 0.8889}
goloso, peor razón medida: 0.5
```

</details>

<details>
<summary>Salida de <code>python test_ejercicio_05.py</code></summary>

```
ok    test_a_cada_arista_de_Mstar_toca_a_M_y_cada_M_cubre_a_lo_sumo_dos
ok    test_a_distancia_inicial_es_3
ok    test_a_el_ejemplo_del_cap10_es_el_mismo_camino
ok    test_a_el_error_plantado_es_inofensivo_en_la_red_bipartita
ok    test_a_fase1_es_el_goloso_de_vertices
ok    test_a_fase1_es_maximal
ok    test_a_garantia_de_la_mitad
ok    test_a_goloso_del_cap10_tambien_garantiza_la_mitad
ok    test_a_la_mitad_es_ajustada_con_dinic
ok    test_b_cota_para_todo_emparejamiento
ok    test_b_ejemplo_resuelto
ok    test_b_la_cota_es_ajustada
ok    test_c_distancias_impares_y_suben_de_dos_en_dos
ok    test_c_distancias_y_garantia_tras_p_fases
ok    test_c_escaleras_del_libro_hacen_k_fases
ok    test_c_fases_con_paridad
ok    test_c_la_garantia_es_asintoticamente_ajustada
ok    test_control_de_es_unitaria
ok    test_descomposicion_en_caminos_disjuntos
ok    test_dinic_final_es_maximo
ok    test_kuhn_contra_fuerza_bruta
ok    test_lema5_residual_unitaria
ok    test_lema6_flujo_maximo_de_la_residual
ok    test_residual_une_siempre_A_con_B
ok    test_toda_distancia_en_la_residual_es_impar

25 de 25 pruebas pasan
```

</details>

## 7. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-05.md` | este documento |
| `ejercicio_05.py` | el `dinic` del capítulo 13, la red bipartita, la residual de un emparejamiento, $j$, los oráculos, las familias de grafos, el informe |
| `test_ejercicio_05.py` | los 25 casos de prueba |
| `ejercicio_05_figuras.py` | genera las figuras (semillas fijas) |
| `ejercicio-05-fig-maximal.png` | Figura 1 |
| `ejercicio-05-fig-caminos.png` | Figura 2 |
| `ejercicio-05-fig-distancias.png` | Figura 3 |
| `ejercicio-05-fig-garantia.png` | Figura 4 |
