# Pregunta 5: 

**[demostración] ★** Una red tiene capacidades 1 y ninguna arista antiparalela, pero no cumple la condición de grado de la §12. Demuestra que Dinic hace a lo sumo $2\sqrt E$ fases. ¿Qué cambia en la demostración de la §12, y por qué la residual sigue teniendo a lo sumo $E$ aristas?

---

## Convenciones

La red tiene capacidades 1 y no tiene aristas antiparalelas: si $(u, v) \in E$, entonces $(v, u) \notin E$. No pedimos nada sobre los grados, así que un vértice puede tener muchas aristas de entrada **y** muchas de salida, y por él puede pasar más de una unidad de flujo. $f^*$ es un flujo máximo, $f$ el flujo que lleva Dinic, y $G_f$ su residual. Por la integralidad de la §4 (las capacidades residuales empiezan enteras y cada empuje suma y resta enteros), en todo momento $f(u, v) \in \{0, 1\}$ en cada arista.

## Dinic hace a lo sumo $2\sqrt E$ fases

**Lema A (la residual tiene $E$ aristas de capacidad 1).** Si $f$ es un flujo entero, cada arista $(u, v)$ de $G$ deja en $G_f$ exactamente una arista de capacidad 1: $(u, v)$ si $f(u, v) = 0$, o $(v, u)$ si $f(u, v) = 1$. En particular, $G_f$ tiene exactamente $E$ aristas, todas de capacidad 1.

*Demostración.* Como $f(u, v) \in \{0, 1\}$ y $c(u, v) = 1$, la capacidad residual hacia adelante es $1 - f(u, v)$ y la de la inversa es $f(u, v)$: una vale 1 y la otra 0. Como no hay antiparalelas, ningún otro arco de $G$ une $u$ con $v$, así que esas son las únicas contribuciones al par $\{u, v\}$ y no se suman con nada. $\square$

**Lema B (lo que falta, en caminos sin aristas comunes).** Si la distancia de $s$ a $t$ en $G_f$ es $d$, entonces $(|f^*| - |f|) \cdot d \le E$.

*Demostración.*

1. Por el Lema 6 de la §12, el flujo máximo de $G_f$ vale $k = |f^*| - |f|$. Por la integralidad de la §4 aplicada a $G_f$, que tiene capacidades enteras, hay un flujo máximo $g$ de $G_f$ que es entero, con $g \in \{0, 1\}$ en cada arista por el Lema A.
2. Descomponemos $g$ en caminos como en la §12: desde $s$ se sigue una arista con flujo 1, por conservación siempre hay por dónde seguir, se quitan los ciclos y al llegar a $t$ se resta 1 en el camino. Salen $k$ caminos de $s$ a $t$ en $G_f$.
3. Cada arista de $G_f$ lleva a lo sumo 1 unidad de $g$, así que pertenece a lo sumo a uno de los $k$ caminos: **no comparten aristas**. (Pueden compartir vértices: eso es lo que se pierde sin la condición de grado.)
4. Cada camino va de $s$ a $t$ en $G_f$, así que tiene al menos $d$ aristas.
5. Sumando, los $k$ caminos usan al menos $k \cdot d$ aristas distintas de $G_f$, que por el Lema A tiene $E$. Entonces $k \cdot d \le E$. $\square$

**Teorema.** Dinic hace a lo sumo $\lfloor \sqrt E \rfloor + \left\lfloor \frac{E}{\lfloor \sqrt E \rfloor + 1} \right\rfloor \le 2\sqrt E$ fases, cada una en $O(E)$, y cuesta $O(E^{3/2})$.

*Demostración.*

1. Sea $p = \lfloor \sqrt E \rfloor$. Si Dinic termina en a lo sumo $p$ fases, no hay nada que probar.
2. Si no, miramos el momento en que acaban las primeras $p$ fases. La primera fase tiene distancia al menos 1, y por el Lema 3 cada fase sube la distancia en al menos 1, así que la fase $p + 1$ empieza con distancia $d \ge p + 1$.
3. Por el Lema B, lo que falta por mandar es $k \le E/d \le E/(p+1)$, y como $k$ es entero, $k \le \lfloor E/(p+1) \rfloor$.
4. Cada fase que todavía se hace encuentra un camino de aumento y manda al menos 1, así que quedan a lo sumo $k$ fases. El total es a lo sumo $p + \lfloor E/(p+1) \rfloor$.
5. Como $p = \lfloor \sqrt E \rfloor$, $E < (p + 1)^2$, luego $E/(p+1) < p + 1$ y $\lfloor E/(p+1) \rfloor \le p$. El total es a lo sumo $2p \le 2\sqrt E$.
6. *Costo.* Con capacidades 1, cada aumento de una fase satura todas las aristas de su camino, que no recuperan capacidad en la fase (su inversa baja un nivel). Así que cada arista entra en a lo sumo un camino que llega a $t$, y los pasos que no llegan avanzan un puntero, como en el Lema 4: $O(E)$ por fase (más $O(V + E)$ de la BFS, que es $O(E)$ si los vértices aislados se descartan). En total, $O(E\sqrt E)$. $\blacksquare$

Con $E = 1$, $4$, $10$, $100$ y $1000$, la cota del teorema da 1, 3, 5, 19 y 62 fases, contra $2\sqrt E = 2$, $4$, $6.32$, $20$ y $63.25$. El script comprueba la desigualdad $p + \lfloor E/(p+1) \rfloor \le 2\sqrt E$ para $E = 1, \dots, 10\,000$, aunque el paso 5 ya la demuestra.

## ¿Qué cambia en la demostración de la §12?

La demostración de la §12 y esta tienen el mismo esqueleto: $p$ fases suben la distancia por encima de $p$ (Lema 3), lo que falta se descompone en caminos largos dentro de $G_f$ (Lema 6), los caminos no se pisan y se cuentan contra un recurso finito, y cada fase posterior manda al menos 1. Cambia el recurso que se cuenta:

| | §12 (red unitaria) | este ejercicio |
|---|---|---|
| hipótesis sobre los vértices | una sola entrada o una sola salida | ninguna |
| los caminos de la descomposición | no comparten vértices internos | solo no comparten **aristas** |
| cada camino gasta | al menos $p$ vértices internos | al menos $p + 1$ aristas |
| recurso total | $V - 2$ vértices internos | $E$ aristas de $G_f$ |
| lo que falta | $k \le (V-2)/p < \sqrt V$ | $k \le E/(p+1)$ |
| fases | menos de $2\sqrt V + 1$ | a lo sumo $2\sqrt E$ |

1. **Se cae la segunda mitad del Lema 5**, la de los grados: sin la condición de grado, por un vértice interno pueden pasar varias unidades, y los caminos de la descomposición se cruzan en él. En la red de la figura 3, el vértice $m$ tiene tres entradas y tres salidas; el flujo máximo vale 3 y sus tres caminos pasan por $m$. Contar vértices ya no sirve.
2. **Se conserva la primera mitad del Lema 5**, que es el Lema A: cada arista deja una sola arista residual de capacidad 1. Con eso, una unidad de flujo por arista residual, los caminos no comparten aristas y se pueden contar aristas.
3. **Se usa $p + 1$ en lugar de $p$**: un camino con al menos $p + 1$ aristas tiene al menos $p$ vértices internos, pero aquí contamos las aristas directamente.

Como $E \ge V - 1$ en una red donde todo vértice está en algún camino de $s$ a $t$, la cota de la §12 es más fina, pero solo vale con la condición de grado. Even y Tarjan (citados en la §12) demostraron además $O(V^{2/3} E)$ para este caso, es decir, $O(V^{2/3})$ fases de $O(E)$, que es mejor que $2\sqrt E$ cuando el grafo es denso.

## ¿Por qué la residual sigue teniendo a lo sumo $E$ aristas?

Por el Lema A: con capacidades 1 y un flujo entero, cada arista está o vacía o llena. Si está vacía, aporta $(u, v)$ con capacidad 1 y su inversa no está; si está llena, aporta solo la inversa $(v, u)$, con capacidad 1. Nunca aporta las dos, así que $G_f$ tiene **exactamente** $E$ aristas, no $2E$. En el código del capítulo se ve en que `cap[e] + cap[e ^ 1] = 1` para cada par de posiciones gemelas: exactamente una de las dos es positiva.

La ausencia de antiparalelas hace que esas $E$ aristas sean pares distintos, de modo que $G_f$ vuelve a ser una red con capacidades 1 y sin antiparalelas, y el argumento se puede repetir en cada fase. Si hubiera antiparalelas $(u, v)$ y $(v, u)$, con la primera llena y la segunda vacía, las dos aportarían una arista $v \to u$, que en una representación por pares se fusionan en una arista de capacidad 2. Contadas con multiplicidad siguen siendo $E$, y el conteo del Lema B se puede rehacer en el multigrafo, pero $G_f$ ya no sería una red de capacidades 1 como pide el enunciado.

**Comprobación.** El script genera 1 483 redes al azar con capacidades 1 y sin antiparalelas, de 4 a 40 vértices; 1 205 de ellas no cumplen la condición de grado. Al empezar cada fase comprueba con `assert` que la residual tiene exactamente $E$ aristas y que $k \cdot d \le E$, y al final, que las fases no pasan de la cota. Todo pasa. El mayor valor de $k \cdot d / E$ es exactamente 1, que se alcanza en la red de una sola arista $s \to t$, y el mayor cociente fases$/(2\sqrt E)$ es 0.567. Sobre las escaleras de la §12 (que además son unitarias), con $k = 32$ escaleras hay $E = 2\,080$ aristas y 32 fases, y el cociente fases$/\sqrt E$ se estabiliza cerca de 0.70: la cota $O(\sqrt E)$ tiene el orden correcto y se pierde solo una constante.

**Conclusión.** Sin la condición de grado los caminos que faltan pueden compartir vértices, pero nunca aristas, porque cada arista residual tiene capacidad 1. Contar aristas de $G_f$, que son exactamente $E$, en lugar de vértices internos, da $k(p + 1) \le E$, y con $p = \lfloor \sqrt E \rfloor$ Dinic hace a lo sumo $2\sqrt E$ fases de $O(E)$: $O(E^{3/2})$ en total.

## Código

`extra 05/generate.py` usa el `dinic` del capítulo con una traza por fase (distancia, flujo acumulado y aristas residuales positivas). La salida está en `salida.txt`.

**`fig1_fases_vs_2raizE.png` (la cota de fases).** En escala logarítmica, las fases de Dinic en las redes al azar (azul) y en las escaleras de la §12 (rojo), contra $2\sqrt E$ (naranja). Las escaleras crecen con la misma pendiente que la cota, a un factor constante.

**`fig2_conteo_de_aristas.png` (el Lema B).** A la izquierda, para cada fase de cada red, lo que falta por mandar dividido por $E$ contra la distancia $d$: ningún punto pasa de la curva $1/d$. A la derecha, el histograma de $k \cdot d / E$, siempre a lo sumo 1. Respalda la demostración, pero no la sustituye.

**`fig3_caminos_comparten_vertices.png` (qué cambia respecto de la §12).** Una red con capacidades 1 que no cumple la condición de grado: $m$ tiene tres entradas y tres salidas. A la derecha, la descomposición de su flujo máximo en tres caminos de colores distintos, que no comparten aristas pero pasan los tres por $m$.
