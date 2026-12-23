# Ejercicio 4 — El dominante mínimo como set cover, y el paso que falla con k-center

> **Enunciado** (Resumen de la Parte III, ejercicios, #4, *demostración*; capítulos 18 y 21).
> Un **conjunto dominante** de $G$ es un $D\subseteq V$ tal que todo vértice está en $D$ o tiene un vecino en $D$. **(a)** Escribe el problema del dominante mínimo como un caso de set cover que conserva el costo de cada solución, y deduce un algoritmo polinomial de razón $H_n$. **(b)** El capítulo 21, §9 reduce el dominante a k-center con distancias 1 y 2, y k-center tiene una 2-aproximación. Un compañero concluye que el dominante mínimo tiene una aproximación de razón constante. Encuentra el paso que falla en su argumento: di qué mide la razón en cada problema y qué hace la reducción con cada medida.

---

## 0. Resumen de resultados

Notación: $G=(V,E)$ simple, $V=\{0,\dots,n-1\}$, $m=\lvert E\rvert$; $N[v]=\{v\}\cup\{\text{vecinos de }v\}$ es la vecindad **cerrada**; $\gamma(G)$ es el tamaño de un dominante mínimo y $\Delta$ el grado máximo.

| Apartado | Resultado |
|---|---|
| **(a)** | La instancia de set cover es $U=V$, un conjunto $S_v=N[v]$ **de costo 1 por vértice**. Para **todo** $D\subseteq V$: $D$ domina $\iff\{S_v:v\in D\}$ cubre $U$, y el costo de la familia es $\lvert D\rvert$. Luego $\mathrm{OPT}_{\text{set cover}}=\gamma(G)$ y las soluciones se corresponden una a una con el mismo costo. El goloso del cap. 21 §10 sobre esta entrada es: «mientras quede algún vértice sin dominar, elige el vértice que domina más vértices todavía sin dominar». Es polinomial, $O(n(n+m))$, y tiene razón $H_n$ (en realidad $H_{\Delta+1}$): en $P_5$ devuelve 3 y el óptimo es 2, razón $3/2$. |
| **(b)** | Los pasos «el dominante se reduce a k-center» y «k-center tiene una 2-aproximación» son ciertos; el que falla es la **inferencia final**. En el dominante la razón mide **cuántos** centros se usan, $\lvert D\rvert/\gamma$; en k-center el número de centros $k$ es un **dato** y la razón mide el **radio**, $r/r^*$. La reducción manda $\gamma(G)\le k$ al hecho $r^*=1$: conserva **una sola respuesta sí/no**, y el costo de k-center solo toma los valores $1$ y $2$. Con valores en $\{1,2\}$ la garantía $r\le2\,r^*$ **no dice nada**: en estas instancias *cualquier* elección de $k$ vértices es una 2-aproximación. Y no hay mapa de vuelta que conserve el costo, así que las reducciones así llevan la **dureza** hacia k-center (teorema 7), nunca un **algoritmo** de k-center hacia el dominante. Un intento de rescate («probar $k=1,2,\dots$») da razón $n-1$ en la estrella. |
| **Extra** | La conclusión del compañero no solo está mal argumentada: es **falsa** si P ≠ NP. Set cover se reduce al dominante conservando el costo, así que una razón constante para el dominante daría una para set cover, y eso contradice el resultado de Dinur y Steurer que cita el capítulo 21, §10. |

**Una idea explica (a) y (b).** Una reducción $A\le B$ transporta una *aproximación* de $B$ hacia $A$ solo si conserva el **costo**: hace falta una función $f$ de instancias y otra $g$ de soluciones de vuelta con $\mathrm{cost}_A(g(y))\le\mathrm{cost}_B(y)$ y $\mathrm{OPT}_B(f(x))\le\mathrm{OPT}_A(x)$. En (a) las dos son la identidad sobre los vértices. En (b) no existe $g$, y $\mathrm{OPT}_B$ no es una función del número $\gamma$ sino de un bit.

**Archivos** (en esta misma carpeta): `ejercicio_04.py` (la reducción, el goloso, el más lejano sobre una matriz de distancias y la reducción recíproca; las funciones del libro van sin cambiar su lógica), `test_ejercicio_04.py` (19 pruebas, §6), `salida_tests_04.txt` (`19 pruebas, todas pasan`), `figuras_04.py` y `fig-e4-1 … fig-e4-7`. Para reproducir: `python3 test_ejercicio_04.py && python3 figuras_04.py`. Solo hace falta la biblioteca estándar (y `matplotlib` para las figuras); los costos y las razones usan `Fraction`.

---

## 1. Lo que se usa del libro

* **Set cover goloso** (cap. 21, §10): elige el conjunto que minimiza $c_j/\lvert S_j\cap R\rvert$, con $R$ lo que falta; el cociente es el **precio** de cada elemento que cubre por primera vez. Coste del goloso $=\sum_e\mathrm{precio}(e)$ (§11).
* **Lema 8 y teorema 9** (cap. 21, §11): $\sum_{e\in S}\mathrm{precio}(e)\le c_S\,H_{\lvert S\rvert}$, y el goloso paga a lo sumo $H_n\cdot\mathrm{OPT}$.
* **Teorema 6** (cap. 21, §8): el más lejano da $r(C)\le2\,\mathrm{OPT}$ en k-center métrico.
* **Teorema 7** (cap. 21, §9): si P ≠ NP no hay $(2-\varepsilon)$-aproximación de k-center; la reducción pone $d=1$ en las aristas, $d=2$ en las no aristas y $d=0$ en la diagonal.
* **Teorema 3** (cap. 18, §5): vertex cover ≤ set cover (cada vértice es «el conjunto de aristas que toca»), la reducción modelo de lo que se pide en (a).
* El ejercicio 10 del capítulo 21 plantea las dos versiones del mismo problema de ambulancias: (a) el menor número de bases con todo a $\le10$ minutos (dominante/set cover) y (b) 6 bases y el menor peor tiempo (k-center). Este ejercicio es la razón técnica de que no sean intercambiables.

---

## 2. (a) El dominante como set cover

### 2.1 La reducción

Dado $G$, la instancia $I(G)$ de set cover tiene

$$U=V,\qquad S_v=N[v]\ \ (v\in V),\qquad c_v=1 .$$

Los conjuntos están **indexados por vértices**: si dos vértices tienen la misma vecindad cerrada, son dos conjuntos distintos con el mismo contenido. Se construye en $O(n+m)$.

![El grafo P5 y su instancia de set cover](fig-e4-1-reduccion.png)

*Figura 1. $P_5$ (el camino 4–1–0–2–3) y su instancia: cada fila es un conjunto $S_v=N[v]$. Las filas verdes, $S_1$ y $S_2$, cubren $U$ con costo 2: es el dominante mínimo $D=\{1,2\}$.*

**Lema A (correspondencia).** Para todo $D\subseteq V$:
$$D\text{ es dominante}\iff\bigcup_{v\in D}S_v=U,\qquad\text{y}\qquad\sum_{v\in D}c_v=\lvert D\rvert .$$

*Demostración.* Un vértice $e$ queda dominado por $D$ si y solo si algún $v\in D$ cumple $e\in N[v]=S_v$, es decir, si y solo si $e\in\bigcup_{v\in D}S_v$. Con todos los $c_v=1$ el costo de la familia $\{S_v\}_{v\in D}$ es $\lvert D\rvert$. $\square$

Como toda subfamilia de conjuntos es de la forma $\{S_v\}_{v\in D}$ para un único $D\subseteq V$ (los índices son los vértices), $D\mapsto\{S_v\}_{v\in D}$ es una **biyección entre dominantes y cubrimientos que conserva el costo de cada solución**. En particular $\mathrm{OPT}_{\text{set cover}}(I(G))=\gamma(G)$. Es lo que pide el enunciado: no solo los óptimos coinciden, sino **todas** las soluciones, con el mismo costo.

**Por qué la vecindad es cerrada.** Con $N(v)$ (sin el propio $v$) se resuelve otro problema: el dominante *total*. En una sola arista $\gamma=1$, pero con vecindades abiertas $\{1\},\{0\}$ hacen falta 2 conjuntos, y un vértice aislado no está en ningún conjunto abierto, así que la instancia ni siquiera es factible (`test_a_hay_que_usar_la_vecindad_cerrada`).

**Con pesos.** Si cada vértice tiene un costo $w_v>0$, basta poner $c_v=w_v$: el Lema A sigue valiendo con $\sum_{v\in D}w_v$, y todo lo que sigue vale para el dominante con pesos (`test_a_con_pesos_tambien_vale`).

**Verificación.** `test_a_reduccion_conserva_soluciones_y_costo` comprueba el Lema A sobre **todos** los subconjuntos $D$ de **todos** los grafos (etiquetados) de hasta 5 vértices, y `test_a_los_optimos_coinciden` comprueba $\gamma(G)=\mathrm{OPT}_{\text{set cover}}$ en todos ellos más 150 grafos al azar de 6 a 9 vértices, con el oráculo `set_cover_optimo` del libro.

### 2.2 El algoritmo

Aplicar el goloso del capítulo 21 a $I(G)$ es, escrito en el grafo:

```
R ← V ;  D ← ∅
mientras R ≠ ∅:
    v ← el vértice que maximiza |N[v] ∩ R|     (empate: el de menor índice)
    D ← D ∪ {v} ;  R ← R − N[v]
devolver D
```

*Por qué es el mismo algoritmo.* El goloso del libro minimiza $c_j/\lvert S_j\cap R\rvert=1/\lvert N[v]\cap R\rvert$, y eso es maximizar $\lvert N[v]\cap R\rvert$; el `min` del libro se queda con el primer índice en un empate, igual que aquí. `test_a_el_goloso_del_libro_y_el_del_grafo_son_el_mismo` lo verifica: misma lista de vértices elegidos, en el mismo orden, y los mismos precios, en todos los grafos de hasta 5 vértices y 300 al azar de hasta 14.

* **Correcto.** Termina cuando $R=\varnothing$, es decir, cuando todo vértice está dominado.
* **Polinomial.** Mientras $R\ne\varnothing$ cualquier $u\in R$ cumple $u\in N[u]\cap R$, así que el máximo es $\ge1$ y cada vuelta saca al menos un vértice de $R$: a lo sumo $n$ vueltas. Cada vuelta calcula $\lvert N[v]\cap R\rvert$ para todo $v$ en $O(\sum_v\lvert N[v]\rvert)=O(n+m)$. Total: $O(n(n+m))$.

### 2.3 La razón $H_n$

**Por el teorema 9 del libro.** La instancia $I(G)$ tiene $\lvert U\rvert=n$ elementos y costos positivos, así que el goloso paga a lo sumo $H_n\cdot\mathrm{OPT}_{\text{set cover}}(I(G))$. Por el Lema A, lo que paga es $\lvert D\rvert$ y el óptimo es $\gamma(G)$:
$$\boxed{\ \lvert D\rvert\ \le\ H_n\cdot\gamma(G)\ \le\ (1+\ln n)\,\gamma(G).\ }$$

**La misma demostración, en el lenguaje del grafo** (y con una constante mejor). Cuando el algoritmo elige $v$ y domina $k=\lvert N[v]\cap R\rvert$ vértices nuevos, cada uno de ellos paga $1/k$: es su **precio**. Cada vuelta reparte exactamente 1, así que $\lvert D\rvert=\sum_{u\in V}\mathrm{precio}(u)$.

*Lema B.* Para todo vértice $x$: $\displaystyle\sum_{u\in N[x]}\mathrm{precio}(u)\le H_{\lvert N[x]\rvert}=H_{\deg(x)+1}$.

*Demostración.* Sea $d=\lvert N[x]\rvert$ y ordena $N[x]=\{u_1,\dots,u_d\}$ por la vuelta en que quedaron dominados (los empates, como sea). Justo antes de la vuelta que domina a $u_i$, ninguno de $u_i,\dots,u_d$ está dominado, así que $x$ ofrecía al menos $d-i+1$ vértices nuevos. El algoritmo elige un vértice con ganancia máxima $g\ge d-i+1$, y $u_i$ paga $1/g\le1/(d-i+1)$. Sumando para $i=1,\dots,d$: $\le1/d+\dots+1/1=H_d$. $\square$

*Teorema.* $\lvert D\rvert\le H_{\Delta+1}\cdot\gamma(G)$.

*Demostración.* Sea $D^*$ un dominante mínimo. Todo $u\in V$ pertenece a algún $N[x]$ con $x\in D^*$, y los precios son positivos, así que
$$\lvert D\rvert=\sum_{u\in V}\mathrm{precio}(u)\le\sum_{x\in D^*}\ \sum_{u\in N[x]}\mathrm{precio}(u)\le\sum_{x\in D^*}H_{\deg(x)+1}\le\gamma(G)\,H_{\Delta+1}.\ \square$$

Como $\Delta+1\le n$, esto implica $H_n$. Para grafos de grado acotado da una constante: con $\Delta=2$ (caminos y ciclos), $H_3=11/6\approx1{,}83$.

### 2.4 Un ejemplo completo: $P_5$

Con las aristas $(0,1),(0,2),(1,4),(2,3)$, es decir, el camino $4-1-0-2-3$:

| Vuelta | Ganancias $\lvert N[v]\cap R\rvert$ | Elige | Domina (nuevos) | Precio de cada uno |
|:-:|---|:-:|---|:-:|
| 1 | $v=0,1,2$: 3 cada uno; $v=3,4$: 2 | $0$ (empate, menor índice) | $\{0,1,2\}$ | $1/3$ |
| 2 | $R=\{3,4\}$: $v=1,2,3,4$ ganan 1 cada uno (el 0 gana 0) | $1$ (menor índice) | $\{4\}$ | $1$ |
| 3 | $R=\{3\}$: $v=2$ y $v=3$ ganan 1 | $2$ (menor índice) | $\{3\}$ | $1$ |

![El goloso sobre P5](fig-e4-2-goloso.png)

*Figura 2. Las tres vueltas con su reparto de costos, y el óptimo $\{1,2\}$ con la verificación del Lema B.*

El goloso devuelve $D=\{0,1,2\}$, de tamaño $3=1/3+1/3+1/3+1+1$. El óptimo es $\gamma(P_5)=2$ (hay tres dominantes mínimos: $\{1,2\},\{1,3\},\{2,4\}$; ninguno contiene al 0). **Razón $3/2$.** La cadena de la demostración, con números:
$$3=\sum_u\mathrm{precio}(u)\ \le\ \underbrace{\tfrac53}_{N[1]}+\underbrace{\tfrac53}_{N[2]}=\tfrac{10}3\ \le\ 2\,H_3=\tfrac{11}3 .$$
La primera desigualdad pierde exactamente $\mathrm{precio}(0)=1/3$, porque el vértice 0 está en $N[1]$ **y** en $N[2]$ y se cuenta dos veces.

**Contra el oráculo.** En **los 33 867 grafos etiquetados de hasta 6 vértices** (exhaustivo), el goloso cumple $\lvert D\rvert\le H_{\Delta+1}\,\gamma$, y el peor caso es exactamente $3/2$, alcanzado por $P_5$ (`test_a_teorema_9_razon_Hn_y_mejor_aun_H_delta_mas_1`). En 2500 grafos al azar de 7 a 12 vértices la peor razón medida es 1,50:

![El goloso contra la cota H(Δ+1)](fig-e4-3-estadistica.png)

*Figura 3. Razón medida contra $\Delta+1$ y la cota demostrada. $H_{\Delta+1}$ es un techo: en set cover hay familias (ejercicio 3 del capítulo 21) donde el goloso paga $\Theta(\log n)$ veces el óptimo, y en grafos al azar de este tamaño no aparecen.*

---

## 3. (b) El paso que falla

### 3.1 El argumento del compañero

1. *El dominante se reduce a k-center con distancias 1 y 2* (cap. 21, §9). **Cierto.**
2. *k-center tiene una 2-aproximación* (el más lejano, teorema 6). **Cierto.**
3. *Luego el dominante mínimo tiene una aproximación de razón constante.* **Aquí falla.**

Las premisas son teoremas del libro; el error es creer que «A se reduce a B» y «B tiene una $\rho$-aproximación» dan «A tiene una $\rho$-aproximación». Eso solo ocurre si la reducción conserva el costo en el sentido de la idea del §0, y esta no lo hace.

### 3.2 Qué mide la razón en cada problema

| | Dominante mínimo | k-center métrico |
|---|---|---|
| Entrada | $G$ | $(P,d,k)$ |
| Solución | $D\subseteq V$ que domina | $C\subseteq P$ con $\lvert C\rvert=k$ |
| **Lo que se minimiza** (el costo) | **el número de centros** $\lvert D\rvert$ | **el radio** $r(C)=\max_p\min_{c\in C}d(p,c)$ |
| **Lo que queda fijo** | el radio: «dominar» es estar a distancia $\le1$ | el número de centros $k$ |
| Razón | $\lvert D\rvert/\gamma(G)$, con valores posibles $1,\dots,n$ | $r(C)/r^*$ |

Son problemas **duales**: uno fija el radio (a 1) y minimiza cuántos centros hacen falta; el otro fija cuántos centros hay y minimiza el radio. Las dos versiones del problema de las ambulancias del ejercicio 10 del capítulo 21 son exactamente estas.

### 3.3 Qué hace la reducción con cada medida

La reducción es $f(G,k)=(V,d_G,k)$ con $d_G=1$ en las aristas, $2$ en las no aristas y $0$ en la diagonal.

![Qué mide cada razón y qué hace la reducción](fig-e4-4-que-mide.png)

*Figura 4. La reducción toma el número que se minimiza en el dominante y lo convierte en un dato ($k$) del otro problema; lo que se minimiza en k-center solo vale 1 o 2.*

* **Es una métrica** (el libro lo demuestra): con tres puntos distintos $d(x,z)\le2\le d(x,y)+d(y,z)$, porque cada sumando vale al menos 1; con dos que coinciden, la desigualdad es inmediata. `test_b_la_reduccion_da_una_metrica_con_distancias_0_1_2` lo comprueba con todas las ternas.
* **Todas las distancias son 0, 1 o 2.** Entonces el radio de cualquier elección de centros es $\le2$.

**Lema C.** Para $k<n$: $\ r^*(f(G,k))=1$ si $\gamma(G)\le k$, y $r^*=2$ si $\gamma(G)>k$.

*Demostración.* Con $k<n$ queda al menos un vértice que no es centro, a distancia $\ge1$ de todo centro, así que $r^*\ge1$. ($\Leftarrow$) Si $D$ domina con $\lvert D\rvert\le k$, completa $D$ con vértices cualesquiera hasta tener $k$ centros: todo vértice está en $D$ o junto a uno, a distancia $\le1$. ($\Rightarrow$) Si hay $k$ centros con radio 1, cada vértice es centro o vecino de un centro: esos $k$ centros dominan y $\gamma\le k$. Si $\gamma>k$, todo conjunto de $k$ centros deja un vértice a distancia 2, y $r^*=2$. $\square$

(Con $k=n$ el radio óptimo es 0 y la razón $r/r^*$ no está definida; por eso el libro pide $k\le\lvert V\rvert$ y aquí se usa $k<n$.)

**Qué se conserva y qué se pierde.**

* Se conserva **la respuesta**: $\gamma(G)\le k\iff r^*=1$. Es una reducción de Karp entre problemas de decisión (cap. 16) y sirve para lo que el libro la usa: transportar **dureza** (teorema 7).
* **El número $\gamma(G)$ no aparece en ningún lado** de la imagen: solo se compara con el dato $k$. Dos grafos con $\gamma=1$ y $\gamma=4$ y el mismo $k=4$ dan el *mismo* k-center, con $r^*=1$ y la misma entrada para el algoritmo de aproximación (`test_b_la_reduccion_borra_el_valor_de_gamma`: la estrella y las cuatro aristas disjuntas con $n=8$).
* **No hay mapa de vuelta con control de costo.** Un conjunto de $k$ centros de radio 2 es un conjunto de $k$ vértices que **no domina**; no se convierte en un dominante de un tamaño controlado.

### 3.4 Qué pasa con el factor 2 en esas entradas

**(1) La garantía 2 es vacía en la imagen de la reducción.**

*Proposición.* En $f(G,k)$ con $k<n$, **todo** conjunto de $k$ vértices es una 2-aproximación.

*Demostración.* Su radio es $\le2$ y $r^*\ge1$ (Lema C), luego $r\le2\le2r^*$. $\square$

El teorema 6 sigue siendo cierto, pero en estas instancias lo cumple hasta una elección *al azar*. Por eso no puede decidir el bit: si $r^*=1$ ($\gamma\le k$), un algoritmo de razón 2 puede devolver radio $2=2\cdot1$ y no se ve que existía un dominante. La demostración del teorema 7 necesita la desigualdad **estricta**: con razón $2-\varepsilon$, el radio sale $\le(2-\varepsilon)\cdot1<2$, y como solo hay 0, 1 y 2, sale $\le1$. El factor 2 del más lejano está exactamente en el umbral donde la brecha entre 1 y 2 se cierra.

*Medido:* para cada grafo de una muestra de 1199 grafos al azar de 7 a 11 vértices se corrió el más lejano con $k=\gamma(G)$ centros (existe un dominante de ese tamaño, $r^*=1$). **En 852 (71 %) devolvió radio 2**, cumpliendo su garantía y sin dominar:

![Falsos negativos del más lejano](fig-e4-5-falsos-negativos.png)

*Figura 5. Izquierda: el más lejano con $k=\gamma(G)$. Derecha: razón $k_{\min}/\gamma$ del rescate «probar $k=1,2,\dots$» (§3.4, punto 3).*

**(2) La garantía está en la coordenada equivocada.** Una 2-aproximación de k-center **relaja el radio** (hasta el doble) y **respeta el número de centros** ($k$). El dominante pide lo contrario: fija el radio en 1 y mide cuántos centros se usan. Lo que le serviría al dominante es una garantía del tipo «con $\rho k$ centros se domina», una relajación del *número*. Eso es lo que da el goloso de set cover de (a): $H_n\cdot\gamma$ centros a radio 1.

**(3) El «rescate» tampoco funciona.** El compañero podría decir: *«Ejecuto el más lejano para $k=1,2,3,\dots$ y me quedo con el primer $k$ cuyo radio es 1; eso es un dominante»*. Es cierto que es un dominante (radio 1 significa que todo vértice es centro o vecino de uno). Pero no hay garantía:

*Contraejemplo: la estrella $K_{1,n-1}$.* Las hojas son $0,\dots,n-2$ y el centro es el vértice $n-1$ (el libro empieza en el punto 0, aquí una hoja); $\gamma=1$. Si los centros elegidos son $j\le n-2$ hojas, queda una hoja $\ell$ a distancia 2 de todas ellas (las hojas no son vecinas entre sí), mientras que el centro de la estrella está a distancia 1 de cualquier hoja. El más lejano toma entonces siempre una hoja nueva, hasta tener las $n-1$ hojas. Con $k\le n-2$ el radio es 2 (queda una hoja sin elegir); recién con $k=n-1$ el radio es 1. **El rescate devuelve $n-1$ vértices cuando uno basta: razón $n-1$**, sin cota por ninguna constante.

![La estrella: el más lejano cumple su garantía y no domina hasta k = n − 1](fig-e4-6-estrella.png)

*Figura 6. Estrella con $n=8$. Arriba: los centros elegidos para $k=1,3,5,7$. Abajo: radio del más lejano $(2,2,2,2,2,2,1)$ contra el óptimo $(1,\dots,1)$ y la garantía $2r^*$, que se cumple para todo $k$.*

La tabla completa para $n=8$ sale de `test_b_estrella_tabla_completa` (radio 2 para $k=1,\dots,6$, radio 1 para $k=7$), y `test_b_la_heuristica_por_k_no_tiene_razon_acotada` verifica que el primer $k$ con radio 1 es $n-1$ para **todo** $n$ entre 3 y 40. Con otro primer centro (el vértice central) saldría $k=1$: el algoritmo del libro permite empezar en «cualquier punto» y su garantía 2 no distingue entre las dos opciones. En grafos al azar, el rescate llegó a razón 3,50 en la muestra de la figura 5.

### 3.5 La respuesta, en una frase

> **El paso que falla es el último.** La razón del dominante cuenta **centros** ($\lvert D\rvert/\gamma$), la de k-center mide **radio** ($r/r^*$, con $k$ fijo), y la reducción manda $\gamma$ al umbral $k$ y deja en el radio solo un bit ($r^*\in\{1,2\}$): conserva la respuesta, no el costo. Así que lleva **dureza** hacia k-center, pero no puede traer de vuelta una aproximación; y el factor 2 vale justo lo que separa los dos valores posibles del radio, de modo que en esas entradas *cualquier* elección de $k$ centros ya es una 2-aproximación.

---

## 4. (a) y (b), lado a lado

| | (a) dominante → set cover | (b) dominante → k-center |
|---|---|---|
| ¿conserva la respuesta? | sí | sí ($\gamma\le k\iff r^*=1$) |
| soluciones | biyección $D\leftrightarrow\{S_v\}_{v\in D}$ | no hay mapa de vuelta |
| **costo de cada solución** | **idéntico: $\lvert D\rvert$** | el costo pasa de $\lvert D\rvert$ a $r\in\{1,2\}$ |
| óptimo | $\mathrm{OPT}_{SC}=\gamma(G)$ | $r^*\in\{1,2\}$: solo dice si $\gamma\le k$ |
| transporta aproximaciones | **sí**: la razón $H_n$ | **no**: el factor 2 es vacío |
| transporta dureza | sí | sí (teorema 7: $2-\varepsilon$) |

Es la misma enseñanza que el ejercicio 3(d): la reducción $(G,k)\mapsto(G,n-k)$ entre vertex cover e independiente conserva la respuesta, las soluciones y el óptimo exacto, pero no la razón. Que una reducción sea **correcta** (respuestas iguales) no basta para transportar aproximaciones; hace falta que conserve la **medida**.

---

## 5. Más allá: la conclusión del compañero es falsa (si P ≠ NP)

El error del §3 no es solo de presentación: la conclusión misma no se sostiene. La reducción en el otro sentido **sí** conserva el costo.

**Construcción.** Dado un set cover sin pesos (universo $\{0,\dots,m-1\}$, conjuntos $S_0,\dots,S_{t-1}$, todos no vacíos, cuya unión es el universo), el grafo $G_I$ tiene un vértice por elemento y un vértice por conjunto; los vértices-conjunto forman un **clique** y el vértice-elemento $e$ se une a los conjuntos que lo contienen.

![Set cover a dominante](fig-e4-7-set-cover-a-dominante.png)

*Figura 7. $S_0=\{0,1\},S_1=\{1,2\},S_2=\{2,3\},S_3=\{0,3\}$. Dominante mínimo (verde): $\{S_0,S_2\}$; el óptimo de set cover es 2.*

**Lema D.** (i) Si $F$ cubre, $D=\{\text{vértices-conjunto de }F\}$ domina y $\lvert D\rvert=\lvert F\rvert$. (ii) Si $D$ domina, existe un cubrimiento $F$ con $\lvert F\rvert\le\lvert D\rvert$, que se calcula en tiempo lineal. Luego $\gamma(G_I)=\mathrm{OPT}_{SC}(I)$.

*Demostración.* (i) $F\ne\varnothing$, y los vértices-conjunto forman un clique: cada uno está en $D$ o es vecino de uno de $D$. Un elemento $e$ está en algún $S_j$ con $j\in F$, y es vecino de ese vértice-conjunto. (ii) Para cada $v\in D$: si es un vértice-conjunto $j$, pon $j$ en $F$; si es un elemento $e$, pon en $F$ algún conjunto que lo contenga. Todo elemento $e$ queda cubierto: si $e\in D$, por el conjunto elegido para él; si no, está dominado por un vecino de $D$, que es un vértice-conjunto $j$ con $e\in S_j$, y $j\in F$. $\square$

**Teorema.** Si P ≠ NP, el dominante mínimo no tiene aproximación polinomial de razón constante.

*Demostración.* Sea $A$ un algoritmo polinomial de razón $\rho$ (constante). Para set cover sin pesos con $n$ elementos: construye $G_I$ (tamaño polinomial), corre $A$ y convierte el resultado con el Lema D(ii): se obtiene un cubrimiento de tamaño $\le\lvert D\rvert\le\rho\,\gamma(G_I)=\rho\,\mathrm{OPT}$. Eso es una $\rho$-aproximación polinomial de set cover. Fija $\varepsilon=\tfrac12$: para $n\ge e^{2\rho}$ se tiene $\rho\le(1-\varepsilon)\ln n$, y para $n<e^{2\rho}$ la instancia tiene un número constante de elementos y se resuelve exacta por programación dinámica sobre subconjuntos del universo, en tiempo polinomial. Resultaría un algoritmo polinomial de razón $(1-\varepsilon)\ln n$ para set cover, lo que (Dinur y Steurer, citado en el cap. 21, §10, que vale ya con costos 1) es NP-duro: P = NP. $\square$

Esto cierra el círculo: en (a) la reducción conserva el costo y **transporta** el algoritmo goloso hacia el dominante; la recíproca lo conserva y **transporta la dureza** de set cover hacia el dominante. El orden $\ln n$ de $H_n$ es la verdad para este problema en el sentido de que ninguna constante es posible. (`test_r_set_cover_a_dominante_conserva_el_optimo` y `test_r_las_dos_direcciones_no_aumentan_el_tamano` verifican el Lema D: el primero, $\gamma(G_I)=\mathrm{OPT}$ en instancias al azar; el segundo, (i) y (ii) para **todos** los subconjuntos.)

---

## 6. Casos de prueba

`python3 test_ejercicio_04.py` corre 19 pruebas, todas pasan (`salida_tests_04.txt`). Cada una respalda una frase de este documento:

| Prueba | Qué respalda |
|---|---|
| `test_a_ejemplo_p5` | §2.1 y §2.4: los conjuntos $N[v]$ de $P_5$, el goloso $[0,1,2]$, los precios $\tfrac13,\tfrac13,\tfrac13,1,1$, $\gamma=2$ y los tres dominantes mínimos |
| `test_a_reduccion_conserva_soluciones_y_costo` | Lema A, exhaustivo: todos los $D\subseteq V$ de todos los grafos de $\le5$ vértices |
| `test_a_los_optimos_coinciden` | §2.1: $\gamma(G)=\mathrm{OPT}_{SC}$, exhaustivo hasta 5 vértices y al azar hasta 9 |
| `test_a_el_goloso_del_libro_y_el_del_grafo_son_el_mismo` | §2.2: mismo orden de elección y mismos precios |
| `test_a_devuelve_dominante_y_el_costo_es_la_suma_de_precios` | §2.2–2.3: $D$ domina, $\lvert D\rvert=\sum\mathrm{precio}$, a lo sumo $n$ vueltas |
| `test_a_lema_8_en_el_grafo` | Lema B: $\sum_{u\in N[x]}\mathrm{precio}(u)\le H_{\lvert N[x]\rvert}$ |
| `test_a_teorema_9_razon_Hn_y_mejor_aun_H_delta_mas_1` | §2.3: razón $\le H_n$ y $\le H_{\Delta+1}$; peor caso $3/2$ en los 33 867 grafos de $\le6$ vértices |
| `test_a_con_pesos_tambien_vale` | §2.1: el dominante con pesos, razón $H_n$ |
| `test_a_hay_que_usar_la_vecindad_cerrada` | §2.1: con $N(v)$ el problema cambia (dominante total, y puede ser infactible) |
| `test_b_la_reduccion_da_una_metrica_con_distancias_0_1_2` | §3.3: la imagen es métrica y vale 0, 1 o 2 |
| `test_b_la_reduccion_conserva_solo_la_respuesta` | Lema C: $r^*=1$ si $\gamma\le k$, y $2$ si no, para todo $k<n$ |
| `test_b_la_reduccion_borra_el_valor_de_gamma` | §3.3: $\gamma=1$ y $\gamma=4$ con $k=4$ dan el mismo k-center |
| `test_b_en_estas_instancias_cualquier_eleccion_de_k_centros_es_2_aproximacion` | §3.4(1): todo $k$-subconjunto cumple $r\le2\le2r^*$ |
| `test_b_el_mas_lejano_cumple_su_garantia_y_aun_asi_no_domina` | §3.4(1): garantía siempre cierta; la mayoría de las veces no ve el dominante de tamaño $\gamma$ |
| `test_b_estrella_tabla_completa` | §3.4(3): radios $(2,2,2,2,2,2,1)$ y centros $=$ las 7 hojas |
| `test_b_la_heuristica_por_k_no_tiene_razon_acotada` | §3.4(3): para todo $3\le n\le40$ el primer $k$ con radio 1 es $n-1$ y $\gamma=1$ |
| `test_b_la_heuristica_por_k_siempre_da_un_dominante_pero_sin_garantia` | §3.4(3): siempre un dominante válido, con razón $>2$ al azar |
| `test_r_set_cover_a_dominante_conserva_el_optimo` | Lema D: $\gamma(G_I)=\mathrm{OPT}_{SC}$ |
| `test_r_las_dos_direcciones_no_aumentan_el_tamano` | Lema D (i) y (ii) sobre todos los cubrimientos y todos los dominantes |

---

## 7. Errores que este ejercicio invita a cometer

1. **Usar $N(v)$ en vez de $N[v]$.** Se resuelve otro problema (dominante total) y los vértices aislados dejan la instancia infactible (§2.1).
2. **Dar la razón $H_n$ como «razón del dominante» sin pasar por la correspondencia de soluciones.** Lo que hay que demostrar es que el costo del goloso *es* $\lvert D\rvert$ y que el óptimo *es* $\gamma$; eso es el Lema A, no un hecho obvio.
3. **Concluir «k-center se aproxima con 2, y el dominante se reduce a k-center, luego el dominante se aproxima con 2».** Reducción correcta no es reducción que conserva la medida (§3.5).
4. **Mezclar las dos medidas.** En el dominante la razón cuenta vértices; en k-center mide distancia. Confundir «el radio es a lo sumo el doble» con «a lo sumo el doble de centros» es el error del compañero.
5. **Olvidar el sentido de la reducción.** $A\le B$ lleva la dureza de $A$ a $B$ y un algoritmo de $B$ a $A$, y para aproximaciones el segundo transporte exige conservar el costo, que $A\to B$ aquí no hace.
6. **Rescatar el argumento probando $k=1,2,\dots$ y quedándose con el primero que domina.** Sale un dominante válido y de razón $n-1$ en la estrella (§3.4), mientras la garantía 2 se cumple en cada $k$.
7. **Tomar $k=n$ en la reducción.** El radio óptimo es 0 y la razón no está definida; el Lema C y la Proposición piden $k<n$.
