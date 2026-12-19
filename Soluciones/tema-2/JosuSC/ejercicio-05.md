# Ejercicio 5: Cuánto emparejamiento tiene Dinic después de $p$ fases

> **Enunciado.** **[demostración]** (capítulos 10 y 13) Sea $M$ el emparejamiento que tiene Dinic sobre la red bipartita del capítulo 13, §12, después de algunas fases, y $M^*$ uno máximo. (a) Demuestra que después de la primera fase $M$ es maximal: ninguna arista del grafo tiene sus dos extremos libres. ¿Qué fracción de $|M^*|$ garantiza eso? Compáralo con lo que garantiza el goloso del capítulo 10, §10, y su ejercicio 10. (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto. Demuestra que $|M| \ge \frac{j}{j+1} |M^*|$, con los Lemas 5 y 6 y la descomposición en caminos de la §12. (c) Usa el Lema 3 del capítulo 13 y la paridad de las distancias en la red bipartita para decir qué fracción de $|M^*|$ garantiza Dinic si se detiene después de $p$ fases.

## 1. La red y el diccionario flujo–emparejamiento

El grafo bipartito tiene lados $X$ e $Y$. La red del capítulo 13, §12 agrega $s \to x$ para cada $x \in X$, orienta cada arista como $x \to y$, y agrega $y \to t$ para cada $y \in Y$, todas con capacidad 1. Dinic trabaja con flujos enteros (integralidad, capítulo 13, §4), y un flujo entero $f$ es lo mismo que el emparejamiento
$$M = \{\, (x, y) : f(x, y) = 1 \,\}, \qquad |M| = |f|.$$
A cada $x$ le entra a lo sumo una unidad y de cada $y$ sale a lo sumo una, así que nadie está en dos aristas de $M$. Un vértice es **libre** si no lo toca $M$: $x$ es libre si y solo si $f(s, x) = 0$, y $y$ si y solo si $f(y, t) = 0$.

**La red residual $G_f$**, arista por arista (no hay antiparalelas y todas las capacidades son 1):

| arista de la red | si su flujo es 0 | si su flujo es 1 |
|---|---|---|
| $s \to x$ | $s \to x$ ($x$ libre) | $x \to s$ ($x$ emparejado) |
| $x \to y$ | $x \to y$ (arista fuera de $M$) | $y \to x$ (arista de $M$, al revés) |
| $y \to t$ | $y \to t$ ($y$ libre) | $t \to y$ ($y$ emparejado) |

**Forma de los caminos de aumento.** Un camino simple de $s$ a $t$ en $G_f$ no puede volver a $s$ ni salir de $t$, así que no usa $x \to s$ ni $t \to y$. Tiene que ser
$$s \to x_0 \to y_0 \to x_1 \to y_1 \to \dots \to x_k \to y_k \to t,$$
con $x_0$ y $y_k$ libres, las $x_i \to y_i$ fuera de $M$ y las $y_i \to x_{i+1}$ aristas de $M$ recorridas al revés. Es un **camino alternante**, y su largo es
$$1 + (k + 1) + k + 1 = 2k + 3, \qquad k = \text{número de aristas de } M \text{ que usa.}\tag{★}$$
Con $d$ la distancia de $s$ a $t$ en $G_f$, el camino de aumento más corto usa $j = (d - 3)/2$ aristas de $M$.

## 2. (a) Después de la primera fase, $M$ es maximal

*Demostración.* Al empezar, el flujo es 0 y la residual es la red misma. La BFS de la primera fase pone a todo $x$ en el nivel 1 (hay una arista $s \to x$ para cada uno), a todo $y$ con algún vecino en el nivel 2, y a $t$ en el nivel 3 (si el grafo no tiene aristas, Dinic termina sin fases y $M = \emptyset$ es maximal). Toda arista de la red avanza exactamente un nivel, así que **el grafo de niveles de la primera fase es la red entera**.

La fase termina con un flujo **bloqueante** en ese grafo de niveles (capítulo 13, §7 y §8): todo camino de $s$ a $t$ del grafo de niveles tiene una arista saturada. Supongamos que al terminar la fase hay una arista $(x, y)$ con $x$ e $y$ libres. Como $x$ es libre, $f(s, x) = 0$, y por conservación no sale nada de $x$: $f(x, y) = 0$. Como $y$ es libre, $f(y, t) = 0$. El camino $s \to x \to y \to t$ está en el grafo de niveles y **ninguna** de sus tres aristas está saturada, contra que el flujo es bloqueante. $\square$

La palabra que hace el trabajo es otra vez **bloqueante**, como en el Lema 3 del capítulo 13: cualquier implementación de la fase que deje un flujo bloqueante sirve. Un detalle que sorprende: aquí hasta el puntero roto de la §10 de ese capítulo bloquea, porque con capacidades 1 cada aumento satura **todas** las aristas de su camino, y avanzar el puntero tras empujar nunca salta una arista con sobrante (la prueba lo comprobó aparte en 3 000 grafos). El error plantado de Dinic necesita capacidades mayores que 1 para notarse.

**Qué fracción garantiza.** Todo emparejamiento maximal tiene $|M| \ge |M^*|/2$. Cada arista de $M^*$ tiene algún extremo tocado por $M$, porque si no, sería una arista con los dos extremos libres. Las aristas de $M^*$ no comparten extremos, así que necesitan vértices tocados por $M$ distintos, y $M$ toca exactamente $2|M|$ vértices:
$$|M^*| \le 2|M|.$$
La cota es ajustada: la escalera de 2 del capítulo 13, §12 ($x_2$ con vecinos $y_1$ y $y_2$, en ese orden; $x_1$ con vecino $y_1$; $x_1$ último en la lista de $s$) termina la primera fase con $M = \{x_2 y_1\}$, que es maximal, contra $M^* = \{x_1 y_1, x_2 y_2\}$.

**La comparación con el goloso del capítulo 10.** El goloso del capítulo 10, §10 recorre las aristas por peso y agrega cada una que siga dejando un emparejamiento. El ejercicio 10 de ese capítulo (Korte y Hausmann para $k = 2$) garantiza al menos **la mitad del peso óptimo, para todo $w \ge 0$**, y el camino de tres aristas de peso 6 de la §10 muestra que la mitad se alcanza. Con $w \equiv 1$ el resultado del goloso es un emparejamiento maximal (cuando termina, ninguna arista se puede agregar) y garantiza lo mismo, $1/2$, con el mismo ejemplo.

De hecho **la primera fase de Dinic es ese goloso**: en el grafo de niveles de la primera fase no hay aristas hacia atrás, cada camino que llega a $t$ es $s \to x \to y \to t$ con $x$ e $y$ libres, y ninguna decisión se deshace. Las diferencias aparecen después:

| | goloso del capítulo 10 | Dinic |
|---|---|---|
| tras una pasada / la primera fase | maximal: $\ge 1/2$ | maximal: $\ge 1/2$ |
| con pesos | $\ge 1/2$ del peso óptimo, para todo $w$ | no mira pesos |
| después | se detiene: no puede deshacer | las fases siguientes deshacen por las aristas inversas: $\ge p/(p+1)$ tras $p$ fases (parte c), óptimo al final |

## 3. (b) $|M| \ge \frac{j}{j+1} |M^*|$

*Demostración.* Si no hay camino de aumento, $M$ es máximo y no hay nada que probar; supongamos que lo hay, con $d$ la distancia y $j = (d - 3)/2$ por (★). Sea $f$ el flujo de $M$ y $f^*$ el de $M^*$.

1. **Lema 6** (capítulo 13, §12): el flujo máximo de la residual $G_f$ vale $|f^*| - |f| = |M^*| - |M|$.
2. **Lema 5**: como $f$ es entero, $G_f$ es una red unitaria. Tomamos un flujo máximo **entero** $g$ de $G_f$ (integralidad).
3. **Descomposición en caminos** (capítulo 13, §12): $g$ se parte en $|M^*| - |M|$ caminos simples de $s$ a $t$ en $G_f$, y como la red es unitaria, pasa a lo sumo una unidad por cada vértice interno: **los caminos no comparten vértices internos**.
4. Cada camino $P$ es un camino de $s$ a $t$ en $G_f$, así que mide al menos $d = 2j + 3$. Por (★), si mide $2k + 3$ usa $k$ aristas de $M$, y entonces $k \ge j$: **cada camino usa al menos $j$ aristas de $M$**.
5. Una arista $(x, y)$ de $M$ usada por un camino aparece como $y \to x$, con $x$ e $y$ internos al camino. Como los caminos no comparten vértices internos, **dos caminos no usan la misma arista de $M$**.

Contando las aristas de $M$ usadas por los caminos:
$$j\,\big(|M^*| - |M|\big) \;\le\; |M|,$$
y despejando,
$$|M|\,(j + 1) \ge j\,|M^*| \quad\Longrightarrow\quad |M| \ge \frac{j}{j+1}\,|M^*|. \qquad \square$$

Con $j = 0$ la cota dice $|M| \ge 0$, y es cierta: $j = 0$ es una arista con los dos extremos libres. Con $j = 1$ da la mitad de (a). La cota es ajustada para cada $j$: la escalera de tamaño $j + 1$ termina la primera fase con $j$ aristas de $M$ y un único camino de aumento que las recorre todas, y $|M| / |M^*| = j/(j+1)$ exactamente.

## 4. (c) Después de $p$ fases

**Paridad.** Por (★), todo camino de $s$ a $t$ en la residual mide $2k + 3$: **todas las distancias de $s$ a $t$ son impares**. La de la primera fase es 3.

**Lema 3 + paridad.** El Lema 3 del capítulo 13 dice que la distancia sube en cada fase, al menos en 1. Como antes y después es impar, **sube al menos 2**. Por inducción, la fase $i$ tiene distancia al menos $2i + 1$.

**La fracción.** Si después de $p$ fases Dinic no terminó, la fase $p + 1$ empieza con distancia $d \ge 2(p + 1) + 1 = 2p + 3$, así que el camino de aumento más corto usa $j = (d - 3)/2 \ge p$ aristas de $M$, y por (b), como $j/(j+1)$ crece con $j$,
$$\boxed{\;|M| \;\ge\; \frac{p}{p + 1}\,|M^*|\;}$$
Si terminó antes, $|M| = |M^*|$ y la cota vale igual. Dicho al revés: lo que falta, $|M^*| - |M|$, es a lo sumo $|M^*|/(p + 1)$. Sin la paridad, el Lema 3 solo daría $d \ge p + 3$, $j \ge p/2$ y la fracción $p/(p + 2)$, peor.

**Para qué sirve.** Detener Dinic después de $p = \lceil 1/\varepsilon \rceil - 1$ fases da un emparejamiento con al menos $(1 - \varepsilon)|M^*|$ aristas, y cada fase cuesta $O(E)$ en una red unitaria (capítulo 13, §12): una aproximación $1 - \varepsilon$ en $O(E/\varepsilon)$.

**La cota no se puede mejorar.** Para cada $p$, tomemos una escalera de cada tamaño $1, 2, \dots, p$ más $N$ copias de la escalera de tamaño $p + 1$, con el orden del capítulo 13, §12. La escalera de tamaño $m$ termina la primera fase con $m - 1$ aristas y un camino de aumento de largo $2m + 1$, que se completa en la fase de esa distancia. Las escaleras chicas obligan a que las fases tengan distancias $3, 5, \dots, 2p + 1$; después de $p$ fases están completas, y cada copia grande tiene $p$ de sus $p + 1$ aristas. Con $S = p(p+1)/2$:
$$\frac{|M|}{|M^*|} = \frac{S + Np}{S + N(p+1)} \xrightarrow[N \to \infty]{} \frac{p}{p+1}.$$

| $p$ | $N = 1$ | $N = 10$ | $N = 100$ | $p/(p+1)$ |
|---|---|---|---|---|
| 1 | 0,6667 | 0,5238 | 0,5025 | 0,5000 |
| 2 | 0,8333 | 0,6970 | 0,6700 | 0,6667 |
| 3 | 0,9000 | 0,7826 | 0,7537 | 0,7500 |
| 4 | 0,9333 | 0,8333 | 0,8039 | 0,8000 |

Medido con el `dinic` del capítulo 13: la sucesión de distancias es exactamente $3, 5, \dots, 2p + 3$ y los tamaños coinciden con la fórmula.

**Un corolario: menos fases que en el capítulo 13.** Con $|M^*| \le (V - 2)/2$ y una unidad por fase después de la fase $p$, el total de fases es a lo sumo $p + |M^*|/(p + 1)$. Con $p + 1 = \lceil \sqrt{(V-2)/2}\,\rceil$ queda menos de $\sqrt{2(V-2)}$, mejor que el $2\sqrt V + 1$ del teorema del capítulo 13, §12, que no usaba la paridad. Las escaleras, con $k$ fases y $V = k^2 + k + 2$, quedan a un factor $\sqrt 2$ de esta cota.

![Fases de Dinic en la red bipartita](Ilustraciones/ejercicio-05-fases.png)

## 5. Comprobación con código

`pruebas/prueba_ejercicio_05.py` (biblioteca estándar, menos de un segundo) corre el `dinic` del capítulo 13 guardando el flujo al final de cada fase:

| Comprobación | Resultado |
|---|---|
| (a) maximal tras la fase 1 | en 3 000 grafos bipartitos al azar con órdenes al azar |
| (a) peor $\lvert M_1\rvert /\lvert M^*\rvert$ medido | exactamente $1/2$; la escalera de 2 lo alcanza |
| (a) goloso del capítulo 10 con pesos 1 | maximal en todos |
| (b) $\lvert M\rvert (j + 1) \ge j\,\lvert M^*\rvert$ al empezar cada fase | 705 fases comprobadas |
| (b) Lema 5, Lema 6, caminos de la descomposición | residual unitaria; $\lvert M^*\rvert  - \lvert M\rvert$ caminos sin vértices internos comunes, cada uno con $\ge d$ aristas y $(\text{largo} - 3)/2 \ge j$ aristas de $M$, todas distintas |
| (c) distancias | impares, suben de a 2 o más, la fase $i$ tiene distancia $\ge 2i + 1$ (2 000 grafos) |
| (c) $\lvert M_p\rvert (p + 1) \ge p\,\lvert M^*\rvert$ | en todas las fases de esos 2 000 grafos |
| (c) familia ajustada | la tabla de arriba |
| corolario | escaleras de $k = 2..24$: $k$ fases $< \sqrt{2(V-2)} + 1$ |

## 6. Resumen

| Pregunta | Respuesta |
|---|---|
| (a) | El grafo de niveles de la fase 1 es toda la red; un flujo bloqueante no deja ningún $s \to x \to y \to t$ sin saturar, así que no queda arista con los dos extremos libres. Maximal $\Rightarrow \lvert M\rvert  \ge \lvert M^*\rvert /2$, ajustada (escalera de 2). |
| (a) contra el capítulo 10 | Mismo $1/2$ que el goloso, que con pesos 1 también da un maximal; la fase 1 **es** un goloso. El goloso vale para todo peso, pero no deshace; Dinic deshace en las fases siguientes. |
| (b) | Lema 6: faltan $\lvert M^*\rvert  - \lvert M\rvert$ unidades. Lema 5 + descomposición: otros tantos caminos sin vértices internos comunes, cada uno con $\ge j$ aristas de $M$, distintas. $j(\lvert M^*\rvert  - \lvert M\rvert ) \le \lvert M\rvert$. |
| (c) | Distancias impares (★) + Lema 3: suben de a 2, la fase $p + 1$ tiene $d \ge 2p + 3$, $j \ge p$: $\lvert M\rvert  \ge \frac{p}{p+1}\lvert M^*\rvert$. Ajustada en el límite, con escaleras. |
