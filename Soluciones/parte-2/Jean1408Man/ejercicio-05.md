# Ejercicio 5: el emparejamiento de Dinic después de p fases

## Enunciado

**[demostración]** (capítulos 10 y 13) Sea $M$ el emparejamiento que tiene Dinic
sobre la red bipartita del capítulo 13, §12, después de algunas fases, y $M^*$ uno
máximo. (a) Demuestra que después de la primera fase $M$ es maximal: ninguna arista
del grafo tiene sus dos extremos libres. ¿Qué fracción de $|M^*|$ garantiza eso? Compáralo con
lo que garantiza el goloso del capítulo 10, §10, y su ejercicio 10. (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto.
Demuestra que $|M| \ge \frac{j}{j+1} |M^*|$, con los Lemas 5 y 6 y la descomposición
en caminos de la §12. (c) Usa el Lema 3 del capítulo 13 y la paridad de las
distancias en la red bipartita para decir qué fracción de $|M^*|$ garantiza Dinic
si se detiene después de $p$ fases.

## Respuesta corta

- **(a)** La primera fase manda un flujo **bloqueante** por el grafo de niveles, y ese grafo
  contiene todos los caminos $s \to x \to y \to t$. Si una arista $xy$ tuviera los dos extremos
  libres, el camino $s\,x\,y\,t$ no tendría ninguna arista saturada. Un emparejamiento maximal
  tiene al menos $\frac12 |M^*|$ aristas, y $\frac12$ se alcanza. Es lo mismo que garantiza el
  goloso de la intersección de dos matroides con todos los pesos iguales. La diferencia es que
  Dinic sigue mejorando en las fases siguientes.
- **(b)** Por el Lema 6, en la residual falta un flujo de valor $k = |M^*| - |M|$. Por el
  Lema 5 se descompone en $k$ caminos sin vértices internos comunes. Cada uno es un camino de
  aumento con al menos $j$ aristas de $M$, y no comparten ninguna. Entonces $kj \le |M|$, que
  es lo mismo que $|M| \ge \frac{j}{j+1}|M^*|$. Las escaleras alcanzan la cota para todo $j$.
- **(c)** En la red bipartita toda distancia de $s$ a $t$ es **impar**, y un camino de aumento
  con $j$ aristas de $M$ mide $2j + 3$. La distancia empieza en 3 y, por el Lema 3, sube en cada
  fase; como sigue siendo impar, sube **de a 2**. Después de $p$ fases es al menos $2p + 3$, así
  que $j \ge p$ y
  $$|M| \ge \frac{p}{p+1}\,|M^*|.$$
  Sin la paridad solo se obtendría $j \ge \lceil p/2 \rceil$. La cota se alcanza para
  $p = 1$ y $p = 2$ (hay una instancia que la alcanza en las dos fases).

## Modelo

Un grafo bipartito con lados $X$ e $Y$ y aristas $E \subseteq X \times Y$. La red tiene una fuente
$s$, un sumidero $t$, las aristas $s \to x$, $x \to y$ para cada $xy \in E$, e $y \to t$, todas
de capacidad 1. Dinic hace **fases**: una BFS calcula los niveles desde $s$ y una búsqueda en
profundidad suma un flujo bloqueante del grafo de niveles. Con capacidades 1, cada fase manda
un flujo entero, así que después de cualquier número de fases el flujo $f$ es entero y sus
aristas $x \to y$ con flujo 1 forman un emparejamiento $M$ con $|M| = |f|$.

Para la residual $G_f$ basta saber qué aristas tiene:

| Arista de la red | En $G_f$ si … |
|:---|:---|
| $s \to x$ | $x$ está libre |
| $x \to s$ | $x$ está emparejado |
| $x \to y$ | $xy \in E$ y $xy \notin M$ |
| $y \to x$ | $xy \in M$ |
| $y \to t$ | $y$ está libre |
| $t \to y$ | $y$ está emparejado |

Un **camino de aumento** de $M$ es un camino del grafo que empieza en un $x$ libre, termina en un
$y$ libre y alterna aristas fuera de $M$ y en $M$. Si tiene $j$ aristas de $M$, tiene $j + 1$ fuera
de $M$.

> **Observación 1 (caminos residuales y caminos de aumento).** Todo camino simple de $s$ a $t$ en $G_f$ es de la forma $s\,x_0\,y_0\,x_1\,y_1 \dots x_j\,y_j\,t$, donde $x_0\,y_0 \dots y_j$ es un camino de aumento de $M$ con $j$ aristas de $M$. Su largo es $2j + 3$. Y al revés, cada camino de aumento da un camino residual de ese largo.

*Demostración.* Los vértices internos son de $X \cup Y$, porque el camino es simple y $s$, $t$
son sus extremos. La tabla dice que desde un $x$ interno solo se puede seguir a un $y$ por una
arista fuera de $M$ (la otra salida, $x \to s$, vuelve a $s$), y desde un $y$ interno solo a un
$x$ por una arista de $M$ (la otra, $y \to t$, termina el camino). La primera arista $s \to x_0$
exige $x_0$ libre y la última $y_j \to t$ exige $y_j$ libre. Contando: $1 + (2j + 1) + 1 = 2j + 3$
aristas. La vuelta es leer la tabla al revés. $\square$

Con eso, "la distancia de $s$ a $t$ en $G_f$" y "el $j$ de un camino de aumento más corto" son la
misma cosa: $d = 2j + 3$.

El código está en [`codigo/ej05_dinic_fases.py`](codigo/ej05_dinic_fases.py). Copia el Dinic con
puntero de arista actual y le agrega un parámetro $p$ para detenerlo después de $p$ fases. Para
comprobar, usa dos oráculos que no pasan por la red de flujo: el emparejamiento máximo por
caminos de aumento uno a uno, y una BFS alternante que calcula $j$.

## (a) Después de la primera fase, $M$ es maximal

> **Proposición 1.** Después de la primera fase, ninguna arista $xy \in E$ tiene sus dos extremos libres.

*Demostración.* Al empezar la fase el flujo es 0 y la residual es la red. La BFS pone a $s$ en
el nivel 0, a cada $x$ con arista desde $s$ en el nivel 1, a cada $y$ con algún vecino en el
nivel 2, y a $t$ en el nivel 3 (si $E$ es vacío no hay fase y no hay nada que demostrar). Toda
arista de $E$ va del nivel 1 al 2, así que para cada $xy \in E$ el camino $s\,x\,y\,t$ está
entero en el grafo de niveles. El flujo de la fase es bloqueante: todo camino del grafo de
niveles tiene una arista saturada.

- Si está saturada $s \to x$, entra una unidad a $x$, y $x$ queda emparejado.
- Si está saturada $x \to y$, entonces $xy \in M$.
- Si está saturada $y \to t$, sale una unidad de $y$, y $y$ queda emparejado.

En los tres casos $x$ o $y$ está emparejado. Las fases siguientes aumentan por caminos de
aumento, que nunca desemparejan a nadie, así que $M$ sigue siendo maximal. $\square$

> **Proposición 2.** Si $M$ es maximal, $|M| \ge \frac12 |M^*|$, y el $\frac12$ no se puede mejorar.

*Demostración.* Por maximalidad, cada arista de $M^*$ tiene un extremo emparejado en $M$.
Las aristas de $M^*$ no comparten extremos, así que los $2|M|$ vértices emparejados en $M$
tocan a lo sumo $2|M|$ aristas de $M^*$. Entonces $|M^*| \le 2|M|$.

Para ver que es ajustada: con las aristas $x_0y_0$, $x_0y_1$, $x_1y_0$, si $x_0$ va primero en
la lista de $s$ y $y_0$ primero en la de $x_0$, la primera fase toma $x_0y_0$. Bloquea el
único otro camino, $s\,x_1\,y_0\,t$, porque satura $y_0 \to t$. Queda $|M| = 1$ y $|M^*| = 2$. $\square$

Lo mismo dice la Observación 1: después de la fase 1, la distancia es al menos 5, así que
$j \ge 1$, y (b) da $\frac{1}{2}$.

**Comparación con el goloso.** El goloso de la intersección de dos matroides ordena las aristas
por peso y toma cada una si no choca con las ya tomadas. Su garantía, la del ejercicio 10, es
la mitad del **peso** óptimo para todo $w \ge 0$. Con todos los pesos iguales, el goloso
devuelve un emparejamiento maximal cualquiera, y la garantía es la misma: $\frac12 |M^*|$. El
script corre el goloso sobre el ejemplo de arriba, con el mismo orden, y obtiene $\{x_0y_0\}$,
el mismo emparejamiento que la primera fase.

| | Goloso de dos matroides | Dinic, primera fase | Dinic, $p$ fases |
|:---|:---|:---|:---|
| Pesos | sí, cualquiera $\ge 0$ | no | no |
| Garantía | $\frac12$ del peso óptimo | $\frac12 \lvert M^* \rvert$ | $\frac{p}{p+1} \lvert M^* \rvert$ |
| Costo | $O(E \log E)$ | $O(E)$ | $O(pE)$ |
| ¿Se alcanza? | sí | sí | sí para $p = 1, 2$ |

Sin pesos, la primera fase de Dinic es un goloso más rápido, porque no ordena. Las dos
garantías salen del mismo argumento de maximalidad. Lo que el goloso no tiene son las fases
siguientes: después de tomar una arista no la suelta nunca, y Dinic sí cambia aristas de $M$
cuando aumenta.

## (b) $|M| \ge \frac{j}{j+1}|M^*|$

> **Teorema 1.** Sea $M$ un emparejamiento que tiene camino de aumento, y $j$ el mínimo número de aristas de $M$ en un camino de aumento. Entonces $|M| \ge \frac{j}{j+1} |M^*|$.

*Demostración.* Sea $f$ el flujo de $M$ y $k = |M^*| - |M|$.

1. **Cuánto falta.** El flujo máximo de la red vale $|M^*|$. Por el Lema 6, el flujo máximo de
   $G_f$ vale $|M^*| - |f| = k$. Por la integralidad, hay uno entero, $g$.
2. **Unitaria.** La red bipartita es unitaria: capacidades 1, sin antiparalelas, cada $x$ con una
   sola arista de entrada y cada $y$ con una sola de salida. Por el Lema 5, $G_f$ también lo es.
3. **Descomposición.** El flujo entero $g$, de valor $k$, se descompone en $k$ caminos de $s$ a $t$
   en $G_f$. Como $G_f$ es unitaria, pasa a lo sumo una unidad por cada vértice interno, y los
   caminos **no comparten vértices internos**. Cada camino es simple, porque la descomposición
   quita los ciclos.
4. **Cada camino usa al menos $j$ aristas de $M$.** Por la Observación 1, cada camino es
   $s\,x_0\,y_0 \dots y_i\,t$, con $i$ aristas de $M$ (los saltos $y \to x$). Es un camino de
   aumento, así que $i \ge j$.
5. **No comparten aristas de $M$.** Una arista $xy \in M$ que aparece en un camino tiene sus dos
   extremos como vértices internos de ese camino. Dos caminos distintos no comparten vértices
   internos, así que tampoco aristas de $M$.

De 4 y 5, los $k$ caminos usan al menos $kj$ aristas distintas de $M$, y $kj \le |M|$. Entonces
$$|M^*| = |M| + k \le |M| + \frac{|M|}{j} = \frac{j+1}{j}\,|M|. \qquad \square$$

Si $M$ no tiene camino de aumento, por la Observación 1 tampoco hay camino residual de $s$ a
$t$, y $M$ es máximo. Si $j = 0$, la desigualdad no dice nada, y tampoco hace falta.

**La cota se alcanza para todo $j$: las escaleras.** La escalera de tamaño $m$ tiene las
aristas $x_iy_i$ y, para $i \ge 1$, $x_iy_{i-1}$, que va primera en la lista de $x_i$. Además,
$x_0$ va último en la lista de $s$. La primera fase empareja cada $x_i$ con $y_{i-1}$ y deja
libres a $x_0$ y a $y_{m-1}$. El único camino de aumento recorre la escalera entera y tiene
$j = m - 1$ aristas de $M$. Queda $|M| = m - 1 = j$ y $|M^*| = m = j + 1$: igualdad.

![Escalera con m = 5 después de la primera fase: las aristas azules gruesas son M, de x1 a y0, de x2 a y1, y así; x0 e y4 están libres, y el camino de aumento punteado en naranja alterna las aristas verticales con las de M.](codigo/figuras/ej05_escalera.svg)

## (c) La fracción que garantizan $p$ fases

> **Lema 7 (paridad).** En la red bipartita, todo camino de $s$ a $t$ en cualquier residual tiene largo impar.

*Demostración.* Pinta $s$ y los vértices de $Y$ de un color, y los de $X$ y $t$ de otro. Toda
arista de la red, y por lo tanto toda arista residual, que es una arista de la red o su
inversa, une vértices de colores distintos. Un camino que empieza en $s$ y termina en $t$
cambia de color en cada paso y termina en el otro color: hace una cantidad impar de pasos.
$\square$

La Observación 1 da lo mismo de otra forma: $d = 2j + 3$.

> **Teorema 2.** Si Dinic se detiene después de $p \ge 1$ fases con emparejamiento $M$, entonces $|M| \ge \frac{p}{p+1} |M^*|$. Si terminó antes, $M$ es máximo.

*Demostración.* Sea $d_i$ la distancia de $s$ a $t$ al empezar la fase $i$. La primera fase tiene
$d_1 = 3$. Por el Lema 3, al terminar una fase todo camino de $s$ a $t$ tiene al menos
$d_i + 1$ aristas, así que $d_{i+1} \ge d_i + 1$. Por el Lema 7, $d_i$ y $d_{i+1}$ son impares,
y entre dos impares distintos hay al menos 2: $d_{i+1} \ge d_i + 2$. Por inducción, si después de
$p$ fases todavía hay camino de $s$ a $t$, su distancia $d$ cumple
$$d \ge 3 + 2p.$$
Por la Observación 1, $d = 2j + 3$, así que $j \ge p$. Por el Teorema 1, y como $\frac{j}{j+1}$
crece con $j$,
$$|M| \ge \frac{j}{j+1}|M^*| \ge \frac{p}{p+1}|M^*|.$$
Si no hay camino de $s$ a $t$, Dinic terminó y $M$ es máximo. $\square$

**Lo que aporta la paridad.** Sin el Lema 7, el Lema 3 solo da $d \ge 3 + p$, o sea
$2j + 3 \ge 3 + p$ y $j \ge \lceil p/2 \rceil$. La garantía sería
$\frac{\lceil p/2 \rceil}{\lceil p/2 \rceil + 1}$: hacen falta el doble de fases para la misma
fracción. Para obtener $|M| \ge (1 - \varepsilon)|M^*|$ alcanzan
$p = \lceil 1/\varepsilon \rceil - 1$ fases, cada una de costo $O(E)$: un emparejamiento casi máximo
en $O(E/\varepsilon)$, sin depender de $V$.

**De aquí sale Hopcroft-Karp otra vez.** Después de $p$ fases faltan
$|M^*| - |M| \le \frac{|M^*|}{p+1} < \frac{|X|}{p}$ aumentos. Con $p = \lceil \sqrt{|X|} \rceil$, faltan
menos de $\sqrt{|X|}$, y cada fase suma al menos uno. En total, $O(\sqrt{|X|})$ fases.

**¿Se alcanza?** Para $p = 1$, sí: el ejemplo de (a). Para $p = 2$, una búsqueda al azar encontró
una instancia con $|X| = |Y| = 6$ y 11 aristas, y después le quité las aristas que no hacían falta.
Ahí la cota se alcanza **en las dos fases**: $|M| = 3 = \frac12 \cdot 6$ tras la primera y
$|M| = 4 = \frac23 \cdot 6$ tras la segunda. Lo que pasa en la segunda fase es instructivo: hay
cuatro caminos de aumento con $j = 1$, pero se tocan, y el flujo bloqueante se conforma con uno
solo, $x_5\,y_1\,x_1\,y_4$, que bloquea a los otros tres. Bloqueante no quiere decir máximo. Para
$p = 3$, 100 000 grafos al azar chicos no dieron ninguna instancia ajustada. No sé si la cota es
ajustada para $p \ge 3$; el Teorema 2 es una garantía, y no afirmo más.

![La instancia ajustada para p = 1 y p = 2. A la izquierda, después de la fase 1, M tiene 3 aristas y hay cuatro caminos de aumento cortos que se cruzan. A la derecha, después de la fase 2, M tiene 4 aristas y quedan dos caminos de aumento disjuntos, cada uno con 2 aristas de M, que cubren todo M.](codigo/figuras/ej05_ajustada.svg)

En grafos al azar, Dinic queda muy por encima de la cota. Con $|X| = |Y| = 2000$ y unas 6000
aristas, la primera fase ya tiene el 84 % del máximo, contra el 50 % garantizado. La cota es de
peor caso, y en un grafo al azar los caminos de aumento cortos casi no chocan entre sí.

![Fracción del máximo después de p fases, de 1 a 19, en un grafo al azar con 2000 vértices por lado (azul), contra la cota p/(p+1) (rojo) y la que se obtendría sin la paridad (gris punteado). La curva medida empieza en 0,84 y llega a 1 en la fase 19.](codigo/figuras/ej05_fases.svg)

## Casos de prueba

[`codigo/ej05_dinic_fases.py`](codigo/ej05_dinic_fases.py) comprueba con `assert`, en 4000
grafos bipartitos al azar (hasta 9 vértices por lado, densidades 0,15 a 0,5, órdenes de listas
al azar) y para **cada** $p$ hasta que Dinic termina:

1. $M$ es un emparejamiento del grafo.
2. **(a)** Tras la fase 1, $M$ es maximal y $2|M| \ge |M^*|$.
3. **(b)** $|M|(j + 1) \ge j\,|M^*|$, con $j$ calculado por una BFS alternante sobre el grafo, no
   sobre la red. Si no hay camino de aumento, $|M| = |M^*|$.
4. **(c)** Las distancias de las fases son impares y suben de a 2, $j \ge p$, y
   $|M|(p + 1) \ge p\,|M^*|$.
5. Al terminar, $|M| = |M^*|$, contra el oráculo de caminos de aumento uno a uno.

Además, las escaleras dan igualdad en (b), y la instancia de $6 \times 6$ da igualdad en (c) para
$p = 1$ y $p = 2$. Salida del script:

```
pruebas: 4000 grafos al azar, todas pasan (maximal tras la fase 1, j/(j+1), p/(p+1), distancias impares de 2 en 2)

Menor |M|/|M*| visto tras p fases (cuando Dinic aún no terminó):
  p  menor visto  cota p/(p+1)
  1          1/2           1/2
  2          4/5           2/3

(a) El caso que alcanza 1/2: aristas x0y0, x0y1, x1y0, x0 primero en todo
  tras la fase 1: M = [(0, 0)], |M| = 1, |M*| = 2, maximal: True
  goloso con pesos iguales, mismo orden: [(0, 0)], |M| = 1

(b) Escaleras: tras la fase 1, j = m - 1 y |M| = j/(j+1) |M*| exactamente
   m   |M|  |M*|   j  j/(j+1)  fases en total
   2     1     2   1      1/2               2
   3     2     3   2      2/3               2
   4     3     4   3      3/4               2
   6     5     6   5      5/6               2
  10     9    10   9     9/10               2
  50    49    50  49    49/50               2

(c) Instancia donde la cota se alcanza tras la fase 1 y tras la fase 2:
  |X| = 6, |Y| = 6, aristas en orden: [(1, 1), (2, 2), (5, 1), (1, 4), (2, 5), (3, 0), (1, 3), (5, 2), (0, 1), (4, 0), (3, 4)], orden de s: [3, 1, 2, 5, 0, 4]
  tras 1 fase(s): M = [(1, 1), (2, 2), (3, 0)], |M| = 3, |M*| = 6, j = 1, cota 1/2
  tras 2 fase(s): M = [(1, 4), (2, 2), (3, 0), (5, 1)], |M| = 4, |M*| = 6, j = 2, cota 2/3
  p = 3: ninguna en 100000 grafos al azar chicos

Grafos grandes al azar (|X| = |Y| = 2000, 6000 sorteos de arista): |M|/|M*| tras p fases
  p  |M|/|M*|  cota p/(p+1)  distancia
  1    0.8398        0.5000          3
  2    0.9196        0.6667          5
  3    0.9486        0.7500          7
  4    0.9652        0.8000          9
  5    0.9732        0.8333         11
  6    0.9796        0.8571         13
  7    0.9866        0.8750         15
  8    0.9893        0.8889         17
  9    0.9925        0.9000         19
 10    0.9941        0.9091         21
 11    0.9952        0.9167         23
 12    0.9962        0.9231         25
 13    0.9968        0.9286         27
 14    0.9973        0.9333         29
 15    0.9979        0.9375         31
 16    0.9984        0.9412         33
 17    0.9989        0.9444         41
 18    0.9995        0.9474         43
 19    1.0000        0.9500         51
```

En la última tabla, las distancias son todas impares y casi siempre suben exactamente 2, como
dice la demostración. Al final saltan de 33 a 41 y de 43 a 51: cuando quedan pocos caminos de
aumento, el más corto que sobrevive puede ser mucho más largo.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej05_dinic_fases.py
python3 codigo/ej05_figuras.py
```

## Conclusión

| Parte | Resultado | Herramienta |
|:---|:---|:---|
| (a) | tras la fase 1, $M$ es maximal y $\lvert M \rvert \ge \frac12 \lvert M^* \rvert$ | flujo bloqueante sobre los caminos $s\,x\,y\,t$ |
| (a) | igual que el goloso con pesos iguales, sin ordenar | maximalidad |
| (b) | $\lvert M \rvert \ge \frac{j}{j+1} \lvert M^* \rvert$, ajustada (escaleras) | Lemas 5 y 6, descomposición en caminos |
| (c) | tras $p$ fases, $\lvert M \rvert \ge \frac{p}{p+1} \lvert M^* \rvert$ | Lema 3 más paridad: $d$ sube de a 2 |

La paridad es lo que duplica la garantía: cada fase alarga en 2 el camino de aumento más corto,
y no en 1, así que cada fase sube en 1 el número $j$ de aristas de $M$ que tiene que usar. Detener
Dinic temprano da un emparejamiento con una garantía explícita, en $O(E)$ por fase.
