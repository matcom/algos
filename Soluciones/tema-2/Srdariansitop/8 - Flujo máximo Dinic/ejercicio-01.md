# Pregunta 1: 

**[traza]** Ejecuta Dinic a mano sobre la red $s{\to}a$ 4, $s{\to}b$ 8, $b{\to}a$ 1, $a{\to}c$ 4, $a{\to}d$ 2, $b{\to}c$ 7, $c{\to}t$ 9, $d{\to}t$ 9, $d{\to}b$ 2, recorriendo las aristas de cada vértice en el orden de la lista. Da los niveles, el grafo de niveles y el flujo bloqueante de cada fase. Lee de la residual final el corte mínimo y comprueba que su capacidad es el valor del flujo.

---

## Convenciones

Seguimos la §8: cada fase calcula los niveles $\ell$ con una BFS sobre la residual $G_f$, se queda con el grafo de niveles $L_f$ (las aristas residuales con $\ell(v) = \ell(u) + 1$) y suma un flujo bloqueante con `empujar`, que lleva un puntero `it[u]` por vértice. El puntero avanza solo cuando la arista no sirve más en la fase, y se queda si por ella pasó flujo.

"En el orden de la lista" quiere decir que la red se construye con `red` de la §2, agregando las aristas en el orden del enunciado. Cada arista $(u, v)$ entra en la lista de $u$, y su gemela $(v, u)$, con capacidad residual 0, en la lista de $v$. Marcamos las gemelas con $^*$:

| vértice | lista de aristas, en orden |
|---|---|
| $s$ | $sa$, $sb$ |
| $a$ | $as^*$, $ab^*$, $ac$, $ad$ |
| $b$ | $bs^*$, $ba$, $bc$, $bd^*$ |
| $c$ | $ca^*$, $cb^*$, $ct$ |
| $d$ | $da^*$, $dt$, $db$ |
| $t$ | $tc^*$, $td^*$ |

En las figuras y en las tablas, una arista de nivel se escribe "empujado / residual al empezar la fase".

## Fase 1

**Niveles.** La BFS desde $s$ encuentra $a$ y $b$ por $sa$ y $sb$. Desde $a$ encuentra $c$ y $d$ por $ac$ y $ad$ ($as^*$ y $ab^*$ tienen residual 0). Desde $b$ no encuentra nada nuevo, y desde $c$ encuentra $t$ por $ct$:

$$\ell(s) = 0,\quad \ell(a) = \ell(b) = 1,\quad \ell(c) = \ell(d) = 2,\quad \ell(t) = 3.$$

**Grafo de niveles.** $sa$ 4, $sb$ 8, $ac$ 4, $ad$ 2, $bc$ 7, $ct$ 9, $dt$ 9. Quedan fuera $ba$ (de nivel 1 a nivel 1) y $db$ (de nivel 2 a nivel 1).

**Flujo bloqueante.**

| búsqueda | recorrido | camino | manda | saturadas |
|---|---|---|---|---|
| 1 | $s \to a$ (salta $as^*$, $ab^*$) $\to c$ (salta $ca^*$, $cb^*$) $\to t$ | $s\,a\,c\,t$ | $\min(4, 4, 9) = 4$ | $sa$, $ac$ |
| 2 | en $s$, $sa$ está llena y el puntero avanza; $s \to b$ (salta $bs^*$, y $ba$ no es de nivel) $\to c \to t$ | $s\,b\,c\,t$ | $\min(8, 7, 5) = 5$ | $ct$ |
| 3 | $s \to b \to c$; en $c$, $ct$ está llena: vuelve con 0; en $b$, $bd^*$ tiene residual 0: vuelve con 0; en $s$ se acaba la lista | — | 0 | — |

La fase manda $4 + 5 = 9$: $sa$ 4/4, $ac$ 4/4, $sb$ 5/8, $bc$ 5/7, $ct$ 9/9, y $ad$ y $dt$ quedan con 0. Es bloqueante: los caminos de $s$ a $t$ en $L_f$ son $s\,a\,c\,t$ y $s\,a\,d\,t$, que pasan por $sa$ (saturada), y $s\,b\,c\,t$, que pasa por $ct$ (saturada).

## Fase 2

**Residual al empezar.** $sb$ 3, $ba$ 1, $ad$ 2, $bc$ 2, $dt$ 9, $db$ 2, y las inversas $as$ 4, $bs$ 5, $ca$ 4, $cb$ 5, $tc$ 9 ($sa$, $ac$ y $ct$ están llenas).

**Niveles.** Desde $s$ solo sale $sb$; desde $b$ salen $ba$ y $bc$; desde $a$, $ad$, y desde $d$, $dt$:

$$\ell(s) = 0,\quad \ell(b) = 1,\quad \ell(a) = \ell(c) = 2,\quad \ell(d) = 3,\quad \ell(t) = 4.$$

La distancia pasó de 3 a 4.

**Grafo de niveles.** $sb$ 3, $ba$ 1, $bc$ 2, $ad$ 2, $dt$ 9. Quedan fuera las cinco inversas y $db$: $ca$ une dos vértices del nivel 2, y las demás bajan de nivel.

**Flujo bloqueante.**

| búsqueda | recorrido | camino | manda | saturadas |
|---|---|---|---|---|
| 1 | $s \to b$ (salta $sa$, llena) $\to a$ (salta $as^*$, $ab^*$, $ac$) $\to d$ (salta $da^*$) $\to t$ | $s\,b\,a\,d\,t$ | $\min(3, 1, 2, 9) = 1$ | $ba$ |
| 2 | $s \to b$; $ba$ está llena y el puntero avanza; $b \to c$, pero en $c$ ni $ca^*$ (no sube de nivel), ni $cb^*$, ni $ct$ (llena) sirven: vuelve con 0; en $b$, $bd^*$ tampoco: vuelve con 0 | — | 0 | — |

La fase manda 1. Es bloqueante: desde $c$ no sale ninguna arista de nivel, así que el único camino de $s$ a $t$ en $L_f$ es $s\,b\,a\,d\,t$, que pasa por $ba$, saturada.

Flujo acumulado: $sa$ 4, $sb$ 6, $ba$ 1, $ac$ 4, $ad$ 1, $bc$ 5, $ct$ 9, $dt$ 1, $db$ 0. Valor 10.

## Fase 3

**Residual al empezar.** $sb$ 2, $ad$ 1, $bc$ 2, $dt$ 8, $db$ 2, y las inversas $as$ 4, $bs$ 6, $ab$ 1, $ca$ 4, $da$ 1, $cb$ 5, $tc$ 9, $td$ 1.

**Niveles.** Ahora $a$ ya no se alcanza desde $b$ (porque $ba$ está llena), sino a través de $c$, por la inversa $ca$:

$$\ell(s) = 0,\quad \ell(b) = 1,\quad \ell(c) = 2,\quad \ell(a) = 3,\quad \ell(d) = 4,\quad \ell(t) = 5.$$

La distancia pasó de 4 a 5.

**Grafo de niveles.** $sb$ 2, $bc$ 2, $ca$ 4 (una inversa), $ad$ 1, $dt$ 8. Todas las demás residuales bajan de nivel.

**Flujo bloqueante.**

| búsqueda | recorrido | camino | manda | saturadas |
|---|---|---|---|---|
| 1 | $s \to b \to c$ (por $bc$) $\to a$ (por $ca^*$) $\to d$ (salta $as^*$, $ab^*$, $ac$) $\to t$ | $s\,b\,c\,a\,d\,t$ | $\min(2, 2, 4, 1, 8) = 1$ | $ad$ |
| 2 | $s \to b \to c \to a$; $ad$ está llena y en $a$ se acaba la lista: vuelve con 0; en $c$, $cb^*$ y $ct$ no sirven: vuelve con 0; en $b$, $bd^*$ tampoco: vuelve con 0 | — | 0 | — |

La fase manda 1 por un camino que **deshace** una unidad de $ac$: el flujo de $a$ a $c$ baja de 4 a 3. Lo que llegaba a $c$ desde $a$ ahora llega desde $b$, y esa unidad de $a$ sale por $ad$. Es bloqueante, porque el grafo de niveles es un solo camino y $ad$ quedó saturada.

**Flujo final** (flujo/capacidad): $sa$ 4/4, $sb$ 7/8, $ba$ 1/1, $ac$ 3/4, $ad$ 2/2, $bc$ 6/7, $ct$ 9/9, $dt$ 2/9, $db$ 0/2. Su valor es $|f| = 4 + 7 = 11$.

**Fin.** En la BFS siguiente $s$ alcanza $b$ por $sb$ (residual 1); $b$ alcanza $c$ por $bc$ (residual 1); $c$ alcanza $a$ por $ca$ (residual 3). Desde $a$, $ad$ está llena, y las demás aristas van a vértices ya vistos. Entonces $d$ y $t$ quedan con nivel $\infty$, y Dinic termina.

**Resumen de las fases.**

| fase | distancia | grafo de niveles | flujo bloqueante |
|---|---|---|---|
| 1 | 3 | $sa, sb, ac, ad, bc, ct, dt$ | 9 ($s\,a\,c\,t$ 4, $s\,b\,c\,t$ 5) |
| 2 | 4 | $sb, ba, bc, ad, dt$ | 1 ($s\,b\,a\,d\,t$) |
| 3 | 5 | $sb, bc, ca, ad, dt$ | 1 ($s\,b\,c\,a\,d\,t$) |

Las distancias suben de una fase a la siguiente, como dice el Lema 3, y el valor es $9 + 1 + 1 = 11$.

## El corte mínimo de la residual final

Como en la demostración de (2) ⇒ (3) del teorema de la §6, $S$ son los vértices alcanzables desde $s$ en la residual final. La última BFS da

$$S = \{s, a, b, c\},\qquad T = \{d, t\}.$$

- **Aristas de $S$ a $T$:** $ad$, con 2/2, y $ct$, con 9/9. Las dos están llenas, como pide la demostración: si a una le sobrara capacidad, su extremo en $T$ sería alcanzable.
- **Aristas de $T$ a $S$:** solo $db$, con 0/2. Está vacía: si tuviera flujo, su inversa $bd$ estaría en la residual y $d$ sería alcanzable.

Entonces

$$c(S, T) = c(a, d) + c(c, t) = 2 + 9 = 11 = |f|,$$

y por el Lema 1 también $|f| = f(S, T) - f(T, S) = 11 - 0$. Por el Lema 2, ningún flujo pasa de 11 y ningún corte baja de 11: el flujo es máximo y el corte es mínimo.

El script lo confirma con dos fuerzas brutas independientes. Entre los $2^4 = 16$ cortes, el mínimo vale 11 y es único, $\{s, a, b, c\}$. Y entre todos los flujos enteros (todas las asignaciones $0 \le f(u, v) \le c(u, v)$ que conservan), el mayor valor es 11.

**Conclusión.** Dinic hace tres fases, de distancias 3, 4 y 5, con flujos bloqueantes de 9, 1 y 1. La tercera deshace una unidad de $ac$ por la inversa $ca$. El flujo máximo vale 11, y la residual final da el corte $S = \{s, a, b, c\}$, cuyas aristas $ad$ y $ct$ suman exactamente $2 + 9 = 11$.

## Código

`extra 01/generate.py` usa `red`, `niveles`, `empujar` y `dinic` del capítulo. `empujar` está instrumentado para anotar cada avance y cada retroceso de la búsqueda, sin cambiar su lógica. Imprime las listas de adyacencia, los niveles, el grafo de niveles y cada búsqueda de cada fase, lee el corte de la residual final y lo compara con la enumeración de los cortes y con la de todos los flujos enteros. La salida está en `salida.txt`.

**`fig1_red.png` (la red).** La red del enunciado con sus capacidades.

**`fig2_fases.gif` (las fases, animación).** Un fotograma al calcular los niveles de cada fase y otro por cada búsqueda que llega a $t$. Sobre cada vértice va su nivel. Las aristas de nivel llevan "empujado/residual", y las residuales que no son de nivel van punteadas. En verde, el camino de la búsqueda; en naranja, las saturadas; en azul, las que tienen flujo y les sobra capacidad.

**`fig3_bloqueantes.png` (resumen de las fases).** El grafo de niveles de cada fase con su flujo bloqueante completo, en los mismos colores. Se ve cómo $a$ pasa del nivel 1 al 2 y al 3, y la inversa $ca$ en la fase 3.

**`fig4_corte_minimo.png` (el corte mínimo).** El flujo final, con $S = \{s, a, b, c\}$ sombreado. En rojo, las aristas de $S$ a $T$, llenas ($ad$ 2/2 y $ct$ 9/9). En azul, la de $T$ a $S$, vacía ($db$ 0/2).
