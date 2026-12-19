# Ejercicio-05: Dinic sobre la red bipartita, parado después de $p$ fases

 Enunciado :Sea $M$ el emparejamiento que tiene Dinic
   sobre la red bipartita del capítulo 13, §12, después de algunas fases, y $M^*$ uno
   máximo. (a) Demuestra que después de la primera fase $M$ es maximal: ninguna arista
   del grafo tiene sus dos extremos libres. ¿Qué fracción de $|M^*|$ garantiza eso? Compáralo con
   lo que garantiza el goloso del capítulo 10, §10, y su ejercicio 10. (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto.
   Demuestra que $|M| \ge \frac{j}{j+1} |M^*|$, con los Lemas 5 y 6 y la descomposición
   en caminos de la §12. (c) Usa el Lema 3 del capítulo 13 y la paridad de las
   distancias en la red bipartita para decir qué fracción de $|M^*|$ garantiza Dinic
   si se detiene después de $p$ fases.

El código está en ejercicio-05.py.

**Notación.** El grafo bipartito tiene lados $X$ e $Y$. La red es la del capítulo 13, §12:
una fuente $s$ con una arista de capacidad 1 a cada $x \in X$, las aristas del grafo
orientadas de $X$ a $Y$, y una arista de cada $y \in Y$ al sumidero $t$. El flujo $f$
de un emparejamiento $M$ manda 1 por $s \to x \to y \to t$ para cada $(x, y) \in M$, y
vale $|f| = |M|$. Un vértice es **libre** si ningún elemento de $M$ lo toca. Un **camino
de aumento** es un camino alternante que va de un $x$ libre a un $y$ libre, con aristas
fuera de $M$ y de $M$ alternadas, empezando y terminando fuera de $M$.

## 1. Idea

Dinic suma un flujo bloqueante por fase, y el capítulo 13 solo usó esto para contar
fases: $O(E\sqrt V)$ en total. Este ejercicio mira lo que hay **en el medio**: si el
algoritmo se detiene a la mitad, ¿qué tan bueno es el emparejamiento que tiene? La
respuesta sale de juntar tres hechos.

1. **Qué dice la distancia.** En la red bipartita, la distancia de $s$ a $t$ en la residual
   no es un número cualquiera: es $2j + 3$, donde $j$ es el número de aristas de $M$ del
   camino de aumento más corto. Un camino de aumento largo es un camino con muchas
   aristas de $M$.
2. **Cuántos caminos de aumento caben.** Lo que falta para llegar al óptimo es
   $|M^*| - |M|$ (Lema 6) caminos de aumento sin vértices en común (Lema 5 y la
   descomposición en caminos). Si todos son largos, cada uno gasta muchas aristas de $M$, y
   $M$ no puede ser chico.
3. **Cuánto crece la distancia.** Por el Lema 3 sube al menos 1 por fase, y como es siempre
   impar, sube al menos 2.

Juntando 1 y 2 sale la cota en función de $j$ (parte b), y con 3 la cota en función del
número de fases (parte c). La parte (a) es el caso más chico, y se puede demostrar a mano.

## 2. Los caminos de la residual
Hace falta saber cómo son los caminos de $s$ a $t$ en la residual $G_f$ de un
emparejamiento $M$. Las aristas residuales son pocas, y se leen directo:

| arista residual | existe cuando |
|-----------------|---------------|
| $s \to x$       | $x$ libre (si no, la arista está saturada) |
| $x \to s$       | $x$ emparejado |
| $x \to y$       | $(x, y) \notin M$ |
| $y \to x$       | $(x, y) \in M$ (la inversa de una arista con flujo 1) |
| $y \to t$       | $y$ libre |
| $t \to y$       | $y$ emparejado |

**Lema A (la forma de los caminos).** Todo camino simple de $s$ a $t$ en $G_f$ es
$$s,\ x_0,\ y_0,\ x_1,\ y_1,\ \dots,\ x_k,\ y_k,\ t,$$
con $x_0$ libre, $y_k$ libre, $(x_i, y_i) \notin M$ y $(x_i, y_{i-1}) \in M$ para $i \ge 1$.
Tiene $2k + 3$ aristas y usa exactamente $k$ aristas de $M$ (invertidas). Es un camino de
aumento con $k$ aristas de $M$, y todo camino de aumento con $k$ aristas de $M$ da uno
así.

*Demostración.* Un camino simple que sale de $s$ no vuelve a $s$ y, al llegar a $t$,
termina. Desde $s$ solo se puede ir a un $x_0$ libre. Desde un $x$ no se puede volver a
$s$, así que solo queda $x \to y$ por una arista fuera de $M$. Desde un $y$ hay dos
opciones: si es libre, $y \to t$; si está emparejado con $x'$, su arista a $t$ está
saturada y la única salida es $y \to x'$. Por lo tanto el camino alterna $x, y, x, y, \dots$,
termina en un $y_k$ libre y sus vértices internos son $2k + 2$, así que tiene $2k + 3$
aristas. El recíproco es leer el camino de aumento al revés. $\square$

**Consecuencia.** La distancia de $s$ a $t$ en $G_f$ es **impar**, y si $j$ es el número de
aristas de $M$ de un camino de aumento más corto, esa distancia es $d = 2j + 3$. El programa
lo comprueba (`prueba_b`) calculando $j$ con una BFS alternante sobre el grafo, sin tocar
la red de flujos, y comparándolo con la distancia de la BFS de niveles: 1 779
emparejamientos intermedios, y siempre $d = 2j + 3$.

## 3. (a) La primera fase da un emparejamiento maximal 

**Teorema.** Después de la primera fase de Dinic, $M$ es maximal y $|M| \ge \tfrac12 |M^*|$.

Demostración. La primera fase empieza con flujo 0, y $d = 3$: los caminos más cortos
son $s \to x \to y \to t$. El grafo de niveles tiene a todos los $x$ en el nivel 1 y a
todos los $y$ con algún vecino en el nivel 2, con todas las aristas de $X$ a $Y$ entre
ellos. La fase termina con un flujo bloqueante: todo camino de $s$ a $t$ del grafo de
niveles tiene una arista saturada.

Supongamos que quedó una arista $(x, y)$ del grafo con $x$ e $y$ libres. Entonces
$s \to x$ no está saturada (porque $x$ no está emparejado) y $y \to t$ tampoco. La arista
$x \to y$ tampoco: si tuviera flujo 1, por conservación $x$ estaría emparejado. Entonces
$s \to x \to y \to t$ es un camino del grafo de niveles sin aristas saturadas, y eso
contradice que el flujo sea bloqueante. Por lo tanto no hay ninguna arista con los dos
extremos libres, que es la definición de maximal.

*La fracción.* Cada arista de $M^*$ tiene algún extremo cubierto por $M$, porque si no sus
dos extremos estarían libres. Cada vértice cubierto por $M$ toca una sola arista de
$M^*$, porque $M^*$ es un emparejamiento. $M$ cubre $2|M|$ vértices, así que
$|M^*| \le 2|M|$.

**Otra forma de verlo.** Por el Lema 3, después de la fase 1 la distancia es al menos 4,
y como es impar (Lema A), al menos 5. Entonces $j \ge 1$: no hay un camino de aumento con
cero aristas de $M$, que es una arista con los dos extremos libres. La parte (c) generaliza
esto.

**La cota es exacta.** El camino $x_0 - y_0$, $x_1 - y_0$, $x_1 - y_1$ (con $x_1$ primero en
la lista de $s$ y $y_0$ primero en la de $x_1$) deja a la fase 1 con una sola arista, $x_1 y_0$,
y el óptimo tiene 2. El programa lo muestra: fase 1 da 1 y el óptimo es 2. En 1 800 grafos
aleatorios, la peor razón vista fue exactamente 0,500.

### Comparación con el goloso del capítulo 10 

El capítulo 10, ve el emparejamiento bipartito como la intersección de dos
matroides de partición y dice que el goloso no es óptimo pero obtiene al menos la mitad;
el ejercicio 10 pide demostrar eso para todo peso $w \ge 0$ y cualquier intersección de
dos matroides. Con pesos iguales, lo que devuelve el goloso es un emparejamiento
**maximal**: no se pudo agregar ninguna arista, y ese es el argumento de arriba.

Comparando:

- **La garantía es la misma**, $1/2$, y por la misma razón. El factor 2 es que una arista
  de $M$ tiene **dos** extremos y cada uno puede bloquear una arista de $M^*$. Con dos
  matroides (una restricción por cada lado) el 2 viene de lo mismo: cada elemento que
  toma el goloso bloquea a lo sumo uno de $M^*$ por cada matroide, y Korte y Hausmann lo
  generalizan a $1/k$ con $k$ matroides.
- **La primera fase de Dinic es un goloso.** La DFS recorre los $x$ en el orden de la lista de
  $s$ y le da a cada uno su primer $y$ libre, que es el goloso por filas. El programa lo
  comprueba: en 476 grafos, la fase 1 devolvió el mismo tamaño que `goloso_maximal` con las
  aristas en ese orden, 476 de 476.
- **La diferencia está en lo que sigue.** El goloso se detiene aquí. Dinic sigue y las
  fases 2, 3, ... suben la garantía (parte c). A cambio, Dinic maximiza el **número** de
  aristas, y no sabe de pesos, mientras que el goloso del capítulo 10 sí los usa y
  garantiza la mitad del **peso** óptimo.

## 4. (b) La cota en función de $j$ 

**Teorema.** Sea $M$ un emparejamiento que Dinic tiene en algún momento, $M^*$ uno máximo,
y $j$ el número de aristas de $M$ de un camino de aumento más corto. Entonces
$$|M| \ge \frac{j}{j+1}\,|M^*|.$$

*Demostración.* Sea $f$ el flujo de $M$, que es entero y vale $|M|$.

*Paso 1: cuánto falta.* La red es unitaria (capítulo 13, §12), y por el Lema 5 también lo
es $G_f$. Sea $f^*$ el flujo del emparejamiento máximo, $|f^*| = |M^*|$. Por el Lema 6, el flujo
máximo de $G_f$ vale $r = |M^*| - |M|$. Por integralidad hay uno entero, y se descompone en
$r$ caminos de $s$ a $t$ en $G_f$ **sin vértices internos en común** (capítulo 13, §12:
en una red unitaria pasa a lo sumo una unidad por cada vértice interno).

*Paso 2: cada camino es largo.* Todo camino de $s$ a $t$ en $G_f$ tiene al menos $d = 2j + 3$
aristas, porque $d$ es la distancia. Por el Lema A, un camino con $2k + 3$ aristas usa $k$
aristas de $M$, así que cada camino de la descomposición usa al menos $j$ aristas de $M$.

*Paso 3: las aristas de $M$ no se repiten.* Cuando un camino usa una arista $(x', y) \in M$
(invertida, de $y$ a $x'$), los dos vértices $x'$ e $y$ son internos de ese camino. Como
los caminos no comparten vértices internos, **dos caminos distintos no usan la misma
arista de $M$**. Entonces los $r$ caminos usan $r \cdot j$ aristas distintas de $M$, y
$$j\,r \le |M| \quad\Longrightarrow\quad j\,(|M^*| - |M|) \le |M| \quad\Longrightarrow\quad (j+1)\,|M| \ge j\,|M^*|.\qquad\square$$

Lo que no se puede saltar es el paso 3. Sin la condición de grado de la red unitaria, los
caminos de la descomposición podrían compartir vértices, y entonces dos de ellos podrían
pasar por la misma arista de $M$: la cuenta $j\,r \le |M|$ se cae. Es la misma condición
que hace funcionar la cota $O(\sqrt V)$ del capítulo 13.

El programa comprueba la cota en los 1 779 emparejamientos intermedios de la prueba (b),
con $|M^*|$ calculado con el algoritmo de Kuhn, que no usa flujos: siempre se cumple
$(j+1)|M| \ge j|M^*|$.

## 5. (c) La cota en función de las fases

Sea $d_i$ la distancia de $s$ a $t$ al **empezar** la fase $i$.

**Teorema.** Se tiene $d_i \ge 2i + 1$ para toda fase $i$ que se ejecuta. En consecuencia,
si Dinic se detiene después de $p$ fases, el emparejamiento $M_p$ cumple
$$|M_p| \ge \frac{p}{p+1}\,|M^*|.$$

*Demostración.* Primero $d_1 = 3$: sin flujo los caminos más cortos son $s \to x \to y \to t$
(si el grafo no tiene aristas no hay nada que demostrar). Supongamos $d_i \ge 2i + 1$. Por el
Lema 3, al terminar la fase $i$ todo camino de $s$ a $t$ tiene al menos $d_i + 1$ aristas.
Pero por el Lema A, las distancias en esta red son **impares**, y el siguiente impar
después de $d_i + 1$ (que es par porque $d_i$ es impar) es $d_i + 2$. Entonces
$d_{i+1} \ge d_i + 2 \ge 2(i+1) + 1$.

Ahora sea $M_p$ el emparejamiento después de $p$ fases. Si $t$ ya no es alcanzable, no hay
camino de aumento y $M_p$ es máximo, así que la cota vale. Si no, la próxima fase tendría
distancia $d_{p+1} = 2j + 3$ con $j$ como en (b), y por lo anterior $2j + 3 \ge 2p + 3$, o
sea $j \ge p$. Como $j \mapsto j/(j+1)$ es creciente, por (b)
$$|M_p| \ge \frac{j}{j+1}|M^*| \ge \frac{p}{p+1}|M^*|.\qquad\$$

**Lo que aporta la paridad.** Sin ella, el Lema 3 solo dice que $d_{i+1} \ge d_i + 1$, o
sea $d_{p+1} \ge p + 3$, $j \ge p/2$ y una fracción $\frac{p}{p+2}$. La paridad dobla lo que
la distancia sube por fase, y mejora $\frac{p}{p+2}$ a $\frac{p}{p+1}$. Con $p = 1$ el
resultado es $\tfrac12$, que es la parte (a): el caso $j \ge 1$ de arriba.

**¿Se alcanza la cota?** Con escaleras sí, aunque en el límite. De la §12 del capítulo 13,
la escalera de tamaño $m$ queda tras la fase 1 con un único camino de aumento, que
completa la fase $m$. Tomamos las escaleras de tamaños $2, \dots, p$ y $c$ copias de la
escalera de tamaño $p + 1$. Después de $p$ fases las primeras están completas y cada copia
de la última tiene $|M| = p$ contra $|M^*| = p + 1$. La razón es
$$\frac{\sum_{m=2}^{p} m + c\,p}{\sum_{m=2}^{p} m + c\,(p+1)} \xrightarrow{c \to \infty} \frac{p}{p+1}.$$
El programa mide, con $c = 100$:

| $p$ | $\lvert M_p\rvert$ | $\lvert M^*\rvert$ | razón medida | $p/(p+1)$ |
|----:|-------:|-------:|-------:|-------:|
| 1   | 100    | 200    | 0,500  | 0,500  |
| 2   | 202    | 302    | 0,669  | 0,667  |
| 3   | 305    | 405    | 0,753  | 0,750  |
| 4   | 409    | 509    | 0,804  | 0,800  |

Con una sola copia ($c = 1$) las razones son mejores (por ejemplo 0,800 para $p = 2$),
porque las escaleras completas pesan. La fracción $p/(p+1)$ no se puede mejorar como
función de $p$ sola. En grafos aleatorios es mucho más generosa: en 2 925 grafos, la
peor razón vista fue 0,800 para $p = 2$ y 0,917 para $p = 3$.

**Una consecuencia.** Para una aproximación de $1 - \varepsilon$ bastan
$p = \lceil 1/\varepsilon \rceil - 1$ fases, porque $\frac{p}{p+1} = 1 - \frac1{p+1} \ge 1 - \varepsilon$.
Y esto no depende de $V$.

## 6. Complejidad temporal y espacial

Sea $E$ el número de aristas de la red, $E = |\text{aristas del grafo}| + |X| + |Y|$, y
$V = |X| + |Y| + 2$.

**Tiempo.** Una fase cuesta $O(E)$ en una red unitaria (capítulo 13, §12): la BFS de
niveles es $O(E)$, y en la DFS con puntero de arista actual cada aumento satura todas las
aristas de su camino, así que cada arista entra en a lo sumo un camino que llega a $t$ y los
pasos que no llegan avanzan un puntero. Entonces:

| lo que se corre | costo | garantía sobre $\lvert M^*\rvert$ |
|-----------------|-------|-----------|
| fase 1 (o el goloso del capítulo 10) | $O(E)$ | $1/2$ |
| $p$ fases | $O(pE)$ | $p/(p+1)$ |
| $\lceil 1/\varepsilon\rceil - 1$ fases | $O(E/\varepsilon)$ | $1 - \varepsilon$ |
| todas las fases (Hopcroft-Karp) | $O(E\sqrt V)$ | $1$ (óptimo) |

Para $\varepsilon$ fijo es tiempo lineal en el tamaño del grafo. Parar antes es un trato
razonable: el óptimo cuesta un factor $\sqrt V$ más, y casi todo el emparejamiento se
consigue en las primeras fases.

Lo medimos en un grafo aleatorio con $|X| = |Y| = 30\,000$, 119 994 aristas y
$|M^*| = 29\,388$:

| fases | segundos | $\lvert M\rvert / \lvert M^*\rvert$ | cota $p/(p+1)$ |
|------:|---------:|--------------:|--------------:|
| 1     | 0,19     | 0,876         | 0,500         |
| 2     | 0,37     | 0,958         | 0,667         |
| 3     | 0,41     | 0,983         | 0,750         |
| 5     | 0,69     | 0,998         | 0,833         |
| 9 (todas) | 1,17 | 1,000         | 1,000         |

El tiempo crece más o menos lineal en el número de fases, como dice $O(pE)$, y la razón real
está muy por encima de la cota, que es pesimista porque vale para el peor grafo.

**Espacio.** $O(V + E)$: los arreglos de arcos `dest` y `cap` tienen $2E$ entradas, la
lista de adyacencia otras $2E$, y la BFS y la DFS usan los arreglos `nivel` e `it` de
tamaño $V$ y la pila del camino actual, de a lo sumo $V$ arcos. La DFS es iterativa, así
que no hay recursión que se pase del límite de Python. Parar antes no ahorra espacio, solo
tiempo.


## Resumen

- En la red bipartita, todo camino de $s$ a $t$ en la residual tiene $2k + 3$ aristas y es
  un camino de aumento con $k$ aristas de $M$. La distancia es siempre **impar** y es
  $2j + 3$.
- (a) Después de la fase 1 el flujo es bloqueante y $M$ es **maximal**: una arista con
  los extremos libres sería un camino $s \to x \to y \to t$ sin saturar. Garantiza
  $|M| \ge \frac12|M^*|$, lo mismo que el goloso del capítulo 10 (ejercicio 10), y la fase 1 es
  de hecho un goloso.
- (b) Por los Lemas 5 y 6, quedan $|M^*| - |M|$ caminos de aumento sin vértices
  internos en común, cada uno con al menos $j$ aristas de $M$ distintas. Entonces
  $j(|M^*| - |M|) \le |M|$, o sea $|M| \ge \frac{j}{j+1}|M^*|$.
- (c) Por el Lema 3 y la paridad, $d_i \ge 2i + 1$, así que después de $p$ fases $j \ge p$
  y $|M_p| \ge \frac{p}{p+1}|M^*|$. Sin la paridad solo saldría $\frac{p}{p+2}$. La fracción
  se alcanza en el límite con escaleras.
- Costo: $O(pE)$ en tiempo y $O(V + E)$ en espacio. Con $\lceil 1/\varepsilon \rceil - 1$
  fases se tiene $1 - \varepsilon$ en $O(E/\varepsilon)$, frente a $O(E\sqrt V)$ para el óptimo.

