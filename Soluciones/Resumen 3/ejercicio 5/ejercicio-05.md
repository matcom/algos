# Ejercicio 5 — Diez resultados hipotéticos: ¿qué refutarían?

> **Enunciado** (Resumen de la Parte III, ejercicios, #5, *demostración*; capítulos 16, 20, 21, 22, 23).
> Para cada uno de los resultados hipotéticos siguientes, di si refutaría P ≠ NP, la ETH, la SETH, o ninguna de las tres, y demuéstralo citando la cadena de teoremas que usas.
> **(a)** Vertex cover en $O(1{,}1^k(n+m))$. **(b)** Conjunto independiente en $O(2^{\sqrt N})$ en grafos de $N$ vértices. **(c)** 3-SAT en $O(1{,}3^n)$. **(d)** Para todo $k$, $k$-SAT en $O(1{,}99^n)$. **(e)** Un FPTAS para el makespan con $m$ parte de la entrada. **(f)** Una $1{,}9$-aproximación polinomial para k-center métrico. **(g)** Un algoritmo polinomial para suma de subconjuntos cuando $T\le n^5$. **(h)** Una aproximación polinomial de razón $n$ para el TSP con distancias arbitrarias. **(i)** Una $1{,}5$-aproximación polinomial para vertex cover. **(j)** Una $1{,}4$-aproximación polinomial para vertex cover.

---

## 0. Veredicto

| | Resultado hipotético | ¿Refuta P ≠ NP? | ¿Refuta la ETH? | ¿Refuta la SETH? | Cadena (herramientas de la §1) |
|:-:|---|:-:|:-:|:-:|---|
| (a) | vertex cover en $1{,}1^k(n+m)$ | no | no | no | exponente $\Theta(k)$, no $o(k)$ — H1, ej. 9 del cap. 20 |
| (b) | independiente en $2^{\sqrt N}$ | no | **sí** | **sí** | H1, H2, H3 + lema B |
| (c) | 3-SAT en $1{,}3^n$ | no | no | no | $s_3\le\log_2 1{,}3>0$ — H1 |
| (d) | $\forall k$, $k$-SAT en $1{,}99^n$ | no | no | **sí** | $s_\infty\le\log_2 1{,}99<1$ — H1 |
| (e) | FPTAS makespan, $m$ libre | **sí** | **sí** | **sí** | H6 (teoremas 4, 3, 5, cor. 6) + lemas A y B |
| (f) | 1,9-aprox. k-center métrico | **sí** | **sí** | **sí** | H4 (teorema 7, $\varepsilon=0{,}1$) + A, B |
| (g) | suma de subconjuntos si $T\le n^5$ | no | no | no | ya es un teorema: tabla $O(nT)$ — H8 |
| (h) | aprox. razón $n$ del TSP general | **sí** | **sí** | **sí** | H5 (teorema 1 con $\alpha(n)=n$) + A, B |
| (i) | 1,5-aprox. vertex cover | no | no | no | zona abierta $[\sqrt2,2)$ — H7 |
| (j) | 1,4-aprox. vertex cover | **sí** | **sí** | **sí** | H7 (Khot–Minzer–Safra, $\sqrt2-\varepsilon$) + A, B |

Cada fila marca **todo** lo que refuta, no solo lo más fuerte, porque las tres hipótesis forman una escalera (§1): refutar P ≠ NP refuta la ETH y la SETH; refutar la ETH refuta la SETH. Por eso hay solo cuatro patrones posibles —nada; solo la SETH; ETH y SETH; las tres— y los diez casos caen así:

* **Las tres** (P = NP): **(e), (f), (h), (j)**.
* **ETH y SETH, pero no P ≠ NP:** **(b)**.
* **Solo la SETH:** **(d)**.
* **Ninguna de las tres:** **(a), (c), (g), (i)**.

![Los diez casos sobre la escalera](fig-e5-1-escalera.png)

*Figura 1. Los diez resultados sobre la escalera $P=NP\Rightarrow\neg\mathrm{ETH}\Rightarrow\neg\mathrm{SETH}$. La zona dice qué se puede demostrar con los teoremas del libro, no qué es verdad.*

**Archivos de esta carpeta (ejercicio 5).**

| Archivo | Contenido |
|---|---|
| `ejercicio_05.py` | las reducciones y comprobaciones exactas que respaldan los pasos de las demostraciones, y la tabla de veredictos |
| `test_ejercicio_05.py` | 37 casos de prueba (§7) |
| `salida_tests_05.txt` | salida de la última corrida: `37 pruebas, todas pasan` |
| `figuras_05.py` | genera las cinco figuras (`python3 figuras_05.py`) |
| `fig-e5-1 … fig-e5-5 *.png` | las figuras |

Para reproducir: `python3 test_ejercicio_05.py && python3 figuras_05.py`. Solo biblioteca estándar (más `matplotlib` para las figuras); toda comparación contra un umbral usa enteros o `Fraction`.

---

## 1. Reglas del juego

### 1.1 Qué quiere decir «refuta»

Un resultado hipotético $R$ **refuta** una hipótesis $H$ cuando $R$ y $H$ no pueden valer a la vez, y eso se demuestra con los teoremas del libro, es decir, cuando se prueba $H\Rightarrow\neg R$ (equivalentemente, $R\Rightarrow\neg H$). Las tres hipótesis, tal como las define el cap. 20, §12:

* **P ≠ NP:** ningún problema NP-completo tiene algoritmo polinomial.
* **ETH:** $s_3>0$, donde $s_k=\inf\{\delta : k\text{-SAT se resuelve en }O(2^{\delta n})\}$, con $n$ el número de variables.
* **SETH:** $s_\infty=\lim_k s_k=1$; es decir, para todo $\varepsilon>0$ hay un $k$ tal que $k$-SAT no se resuelve en $O(2^{(1-\varepsilon)n})$.

Lo que **no** se puede hacer es probar que algo *no* refuta una hipótesis en el sentido fuerte de «es consistente con ella en el mundo real»: nadie sabe cuáles de estas hipótesis son verdaderas. Lo que se puede hacer, y es lo que hace cada veredicto «ninguna» de abajo, es dos cosas: (1) mostrar que los números del resultado hipotético son **compatibles** con lo que la hipótesis afirma (por ejemplo, $s_3\le0{,}3785$ y $s_3>0$ pueden valer juntos), y (2) señalar **qué faltaría** para que hubiera refutación y que ningún teorema del libro da.

### 1.2 La escalera: P = NP ⇒ ¬ETH ⇒ ¬SETH

Hace falta demostrarla, porque de ella sale que los veredictos «P ≠ NP» arrastran los otros dos.

**Lema A.** Si P = NP, entonces $s_3=0$ (la ETH es falsa).

*Demostración.* Una fórmula de 3-SAT sin cláusulas repetidas, con $n$ variables, tiene a lo sumo $8\binom n3\le8n^3$ cláusulas, así que mide $\mathrm{poly}(n)$ (quitar repetidas es polinomial). Si P = NP, 3-SAT se resuelve en $O(n^c)$ para alguna constante $c$, y $n^c=O(2^{\delta n})$ para todo $\delta>0$. Luego $s_3=0$. $\square$

*Respaldo en código:* `test_escalera_formula_3sat_tiene_tamano_polinomial_en_n`.

**Lema B.** Si $s_3=0$, entonces $s_k=0$ para todo $k\ge3$; en particular $s_\infty=0\ne1$ y la SETH es falsa.

*Demostración.* Fija $k\ge3$ y $\varepsilon>0$, y sea $c=c(k,\varepsilon)$ la constante del **lema de esparcimiento** (cap. 20, §12). Dada una fórmula $F$ de $k$-SAT con $n$ variables, el lema la parte en $F=F_1\lor\dots\lor F_t$, con $t\le2^{\varepsilon n}$, cada $F_i$ de $k$-SAT con a lo sumo $cn$ cláusulas (cada cláusula contiene alguna variable y cada variable está en a lo sumo $c$), calculadas en $\mathrm{poly}(n)\,2^{\varepsilon n}$.

Cada $F_i$ se pasa a 3-SAT: una cláusula de $j>3$ literales se parte en $j-2$ cláusulas de tres literales con $j-3$ variables nuevas ($(\ell_1\lor\ell_2\lor y_1)\wedge(\lnot y_1\lor\ell_3\lor y_2)\wedge\dots\wedge(\lnot y_{j-3}\lor\ell_{j-1}\lor\ell_j)$), y una de menos de tres se completa repitiendo un literal. Es equisatisfacible y la fórmula resultante $G_i$ tiene $n'\le n+(k-3)cn=Cn$ variables, con $C=1+(k-3)c$ una constante.

Como $s_3=0$, para $\delta=\varepsilon/C$ hay un algoritmo de 3-SAT en $O(2^{\delta n'})=O(2^{\varepsilon n})$ sobre cada $G_i$. $F$ es satisfacible si y solo si alguna $G_i$ lo es. El total es
$$\mathrm{poly}(n)\,2^{\varepsilon n}+t\cdot O(2^{\varepsilon n})=O(2^{3\varepsilon n}).$$
Esto vale para todo $\varepsilon>0$, así que $s_k=0$. Como vale para todo $k$, $s_\infty=0$. $\square$

*Respaldo en código:* `test_escalera_division_de_clausulas_es_equisatisfacible` (200 fórmulas al azar de 4 o 5 literales por cláusula: la división conserva la satisfacibilidad y cumple $n'\le n+(k-3)m$).

Juntos: $\ P=NP\ \Longrightarrow\ \neg\mathrm{ETH}\ \Longrightarrow\ \neg\mathrm{SETH}$, o, en positivo, $\mathrm{SETH}\Rightarrow\mathrm{ETH}\Rightarrow\mathrm{P}\ne\mathrm{NP}$. El libro afirma lo primero sin demostrarlo («es más fuerte que la ETH»); aquí queda demostrado con sus propios teoremas.

**Lo que no hay:** ninguna implicación en sentido contrario (¬ETH ⇒ P = NP, ni ¬SETH ⇒ ¬ETH) es un teorema conocido. Por eso (b) no refuta P ≠ NP y (d) no refuta la ETH.

### 1.3 Tres preguntas que ordenan casi todos los casos

1. **¿El tiempo o la razón es polinomial?** P ≠ NP solo se refuta con un algoritmo *polinomial* para algo NP-duro (exacto, o aproximado mejor que un umbral de NP-dureza). Una exponencial más chica no la toca: el resumen del cap. 20 lo dice expresamente («lo prohibido es el tiempo polinomial, no una exponencial menor»).
2. **¿El exponente es $o(n)$ o $\Theta(n)$?** La ETH es $s_3>0$, es decir, «existe *algún* $\delta>0$ al que 3-SAT no llega». Un algoritmo con una **base fija** $b$, por buena que sea, da $s_3\le\log_2b$, que sigue siendo positivo; solo una familia de exponentes que **baja a 0** ($2^{o(n)}$) refuta la ETH.
3. **¿La base es uniforme en $k$?** La SETH mira el límite de $s_k$. Para refutarla hace falta un techo $<1$ **que valga para todo $k$ a la vez**; una base $b_k<2$ que depende de $k$ y tiende a 2 es compatible con ella.

### 1.4 Caja de herramientas

| | Herramienta | Dónde | Qué dice |
|:-:|---|---|---|
| H1 | definiciones de $s_k$, ETH, SETH | cap. 20, §12 | arriba |
| H2 | lema de esparcimiento | cap. 20, §12 | toda $k$-CNF es una disyunción de $\le2^{\varepsilon n}$ $k$-CNF con $\le cn$ cláusulas |
| H3 | teorema 8 | cap. 20, §12 | ETH ⇒ independiente no se resuelve en $2^{o(N)}$ |
| H4 | teorema 7 | cap. 21, §9 | si P ≠ NP, no hay $(2-\varepsilon)$-aproximación de k-center métrico |
| H5 | teorema 1 + extensión a $\alpha(n)$ | cap. 22, §2; cap. 23, §12 | si P ≠ NP, no hay $\alpha$-aproximación del TSP general (con $\alpha(n)$ calculable en tiempo polinomial) |
| H6 | teoremas 3, 4, 5 y corolario 6 | cap. 23, §7–§9 | fuertemente NP-duro + pseudopolinomial ⇒ P = NP; makespan con $m$ libre es fuertemente NP-duro; un FPTAS da un exacto pseudopolinomial |
| H7 | Dinur–Safra y Khot–Minzer–Safra | cap. 23, §12 | vertex cover es NP-duro de aproximar con razón $<1{,}3606$ y con razón $\sqrt2-\varepsilon$; entre $\sqrt2$ y 2 no se sabe |
| H8 | tabla de suma de subconjuntos | cap. 16, ej. 10; cap. 1, §8; cap. 19, §8 y §11; cap. 23, §8 | resuelve en $O(nT)$; la meta de la reducción de 3-SAT vale $\approx10^{n+k}$ |

---

## 2. Los cuatro que dan P = NP: (e), (f), (h), (j)

En los cuatro casos la cadena termina en **P = NP**, y los lemas A y B completan la escalera: la ETH y la SETH también caen.

### (e) Un FPTAS para el makespan con $m$ libre ⇒ P = NP

**Cadena:** teorema 4 (cap. 23, §8) → teorema 5 (§9) → teorema 3 (§7) ⇒ corolario 6 ⇒ P = NP.

1. **El makespan con $m$ parte de la entrada es fuertemente NP-duro** (teorema 4). La demostración copia una instancia de 3-PARTICIÓN ($3q$ números $a_i$ y meta $B$, con $B/4<a_i<B/2$ y $\sum a_i=qB$) como $3q$ tareas de duraciones $a_i$ en $m=q$ máquinas y pregunta si el makespan puede ser a lo sumo $B$. Como las cargas suman $qB$ en $q$ máquinas, makespan $B$ equivale a que cada máquina cargue exactamente $B$, es decir, a una 3-partición. La construcción **no agranda los números**: el mayor es $\max(\max_ia_i,q)\le B$. Como 3-PARTICIÓN es NP-completo aunque los números estén en unario (Garey y Johnson, 1979, que el libro usa sin demostrar), el makespan es NP-duro con números polinomiales.
2. **Un FPTAS da un algoritmo exacto pseudopolinomial** (teorema 5). El objetivo es entero, y $\mathrm{OPT}\le\sum_it_i\le n\cdot\mathrm{Max}(I)=:r$, que es polinomial en $|I|$ y $\mathrm{Max}(I)$. Llama al FPTAS con $\varepsilon=1/(r+1)$: devuelve $c\le(1+\varepsilon)\mathrm{OPT}=\mathrm{OPT}+\mathrm{OPT}/(r+1)<\mathrm{OPT}+1$; como $c$ y $\mathrm{OPT}$ son enteros y $c\ge\mathrm{OPT}$, queda $c=\mathrm{OPT}$. El tiempo es polinomial en $|I|$ y en $1/\varepsilon=r+1$, o sea, polinomial en $|I|$ y $\mathrm{Max}(I)$.
3. **Fuertemente NP-duro + pseudopolinomial ⇒ P = NP** (teorema 3). Sobre las entradas con $\mathrm{Max}(I)\le p(|I|)$, el algoritmo del paso 2 corre en tiempo polinomial, y el makespan restringido a ellas ya es NP-duro por el paso 1. Luego P = NP. $\square$

**Una segunda demostración, directa, que muestra dónde está la brecha.** Si 3-PARTICIÓN tiene solución, $\mathrm{OPT}=B$; si no, $\mathrm{OPT}\ge B+1$ (enteros). Un $(1+\varepsilon)$-aproximador con $\varepsilon=1/(B+1)<1/B$ cumple $(1+\varepsilon)B<B+1$, así que devuelve $\le B$ en las afirmativas y $\ge B+1$ en las negativas: decide 3-PARTICIÓN. Su tiempo es polinomial en $n$ y en $1/\varepsilon=B+1$; como 3-PARTICIÓN es NP-completa **con $B$ polinomial en el tamaño** (unario), es polinomial: P = NP.

**Qué sí hay (y por qué no choca):** el mapa del cap. 23, §12 anota para el makespan un **PTAS** con $m$ libre (Hochbaum y Shmoys) y un FPTAS con $m$ **fijo** (cap. 21, §5 y ej. 6). El libro advierte que el corolario 6 no dice nada sobre PTAS: excluye solo la versión «totalmente» polinomial. El resultado (e) pide justo la combinación prohibida: FPTAS *y* $m$ libre.

*Respaldo en código:* `test_e_tres_particion_es_makespan_B` (instancias de 3-PARTICIÓN con y sin solución, $q=2,3,4$: hay 3-partición ⇔ makespan óptimo $=B$, y si no, $\ge B+1$); `test_e_la_reduccion_no_agranda_los_numeros`; `test_e_brecha_decide_con_epsilon_menor_que_1_sobre_B`; `test_e_aritmetica_del_teorema_5` (con $\varepsilon=1/(r+1)$ todo entero $c$ entre $\mathrm{OPT}$ y $(1+\varepsilon)\mathrm{OPT}$ es $\mathrm{OPT}$, para $r\in\{1,2,3,10,57,200\}$); `test_e_sin_integridad_la_aritmetica_falla` (con $\varepsilon=\tfrac12$ no).

### (f) Una 1,9-aproximación de k-center métrico ⇒ P = NP

**Cadena:** teorema 7 (cap. 21, §9) con $\varepsilon=0{,}1$.

Es exactamente el teorema 7 con $2-\varepsilon=1{,}9$. La demostración, que el libro da completa y aquí conviene reconstruir por si hay que adaptarla: dado $(G,k)$ de CONJUNTO DOMINANTE (NP-completo, cap. 18), los puntos son los vértices, con $d(u,v)=1$ si son vecinos, $2$ si no, $0$ si $u=v$. Es una métrica (con tres puntos distintos, $d(x,z)\le2\le d(x,y)+d(y,z)$ porque cada sumando vale al menos 1). Si hay un dominante de tamaño $\le k$, completarlo a $k$ centros da $\mathrm{OPT}\le1$; si no, algún vértice queda a distancia 2 de todos los centros y $\mathrm{OPT}=2$. Un algoritmo de razón $1{,}9$ devuelve radio $\le1{,}9<2$ cuando $\mathrm{OPT}=1$, y como los radios solo valen $0,1,2$, devuelve radio $\le1$; cuando $\mathrm{OPT}=2$ todo radio es 2. Mirando si devolvió radio 2 se decide CONJUNTO DOMINANTE en tiempo polinomial: P = NP. $\square$

**Contexto:** el algoritmo del más lejano del libro (teorema 6) da razón 2, así que 1,9 sería mejor que 2; el teorema 7 dice que, salvo P = NP, 2 es lo mejor posible.

*Respaldo en código:* `test_f_distancias_son_metrica_en_todos_los_grafos_n_hasta_5` (todos los grafos de 2 a 5 vértices); `test_f_optimo_1_si_y_solo_si_hay_dominante_de_tamano_k` (en las 4 304 parejas (grafo, $k$) con $n\le5$ y $k<n$, $\mathrm{OPT}\in\{1,2\}$ y $\mathrm{OPT}=1\iff\gamma(G)\le k$); `test_f_un_algoritmo_mejor_que_2_decide_dominante` (para razón $1{,}9$ y $1{,}999$, todo conjunto de $k$ centros con radio $\le$ razón$\cdot\mathrm{OPT}$ tiene radio $\le1$ exactamente cuando $\mathrm{OPT}\le1$).

### (h) Una aproximación polinomial de razón $n$ para el TSP general ⇒ P = NP

**Cadena:** teorema 1 (cap. 22, §2) **más** su extensión a $\alpha(n)$ (cap. 23, §12) ⇒ P = NP.

**El obstáculo, y por qué no es un obstáculo.** El teorema 1 está escrito «para ninguna constante $\alpha\ge1$», y $n$ no es una constante. Un lector apurado concluiría «el teorema no aplica, luego (h) no refuta nada». Es un error: el propio libro advierte (cap. 23, §12, fila «TSP general») que la demostración funciona igual con una razón $\alpha(n)$ calculable en tiempo polinomial, con $c=\lceil(\alpha(n)-1)n\rceil+2$, que se escribe con pocos bits y cumple $(n-1)+c>\alpha(n)\,n$, «lo único que usa la demostración». Hay que **volver a pasar la demostración** con $\alpha(n)=n$:

*Demostración.* Sea $A$ un algoritmo polinomial de razón $\alpha(n)=n$. Dado $G=(V,E)$ con $n$ vértices, construye en $O(n^2)$ la entrada con una ciudad por vértice, $d(u,v)=1$ si $\{u,v\}\in E$ y $d(u,v)=c=\lceil(n-1)n\rceil+2=n^2-n+2$ si no. El número $c$ se escribe con $O(\log n)$ bits, así que la construcción es polinomial.

* Si $G$ tiene un ciclo hamiltoniano, ese ciclo es un recorrido de costo $n$: $\mathrm{OPT}=n$ y $A$ devuelve costo $\le n\cdot n=n^2$.
* Si no lo tiene, todo recorrido usa al menos una no-arista y sus otros $n-1$ tramos cuestan al menos 1: costo $\ge(n-1)+c=n^2+1>n^2$.

Entonces $G$ tiene ciclo hamiltoniano si y solo si $A$ devuelve costo $\le n^2$. Como CICLO HAMILTONIANO es NP-completo (cap. 19, §6), P = NP. $\square$

**Lo que se aprende de más:**

* **Por qué $c$ tiene que crecer con $\alpha$.** Con el $c=n+2$ que sirve para $\alpha=2$, un algoritmo de razón $n$ puede devolver en un grafo hamiltoniano un costo de hasta $n^2$, mayor que el óptimo $2n+1$ de uno que no lo es: los rangos se solapan y la respuesta no separa los dos casos (figura 3, izquierda).
* **Ni siquiera razón exponencial.** Con $\alpha(n)=2^n$, $c=(2^n-1)n+2$ tiene $n+O(\log n)$ bits, polinomial en $n$: la reducción sigue siendo polinomial y tampoco hay aproximación de razón $2^n$ (ni $2^{p(n)}$ para un polinomio $p$). La razón $n$ no es un caso especialmente cómodo.
* **Qué sí hay:** con desigualdad triangular, el doble árbol da 2 y Christofides $3/2$ (cap. 22, teoremas 3 y 5). El resultado (h) habla de distancias *arbitrarias*.

![Brecha de la reducción del TSP y tamaño de c](fig-e5-3-tsp.png)

*Figura 3. Izquierda: $n=5$, razón $n$; con el $c$ de $\alpha=2$ los rangos «hay ciclo» y «no hay ciclo» se solapan, con el de $\alpha(n)=n$ quedan separados ($\le25$ contra $\ge26$). Derecha: bits de $c$ para $\alpha(n)=2,n,n^2,2^n$.*

*Respaldo en código:* `test_h_costo_para_alfa_n` ($c=n^2-n+2$ y $(n-1)+c=n^2+1$, $n=3..39$); `test_h_costo_general_cumple_la_desigualdad_clave` (la desigualdad $(n-1)+c>\alpha(n)n$ para $\alpha\in\{\tfrac32,2,10,n,n^2,2^n\}$); `test_h_c_cabe_en_pocos_bits`; **`test_h_brecha_exhaustiva_todos_los_grafos_n_hasta_5`** (los $8+64+1024=1096$ grafos etiquetados de 3, 4 y 5 vértices, con cada una de las seis $\alpha$: si hay ciclo hamiltoniano, $\mathrm{OPT}=n$; si no, $\mathrm{OPT}\ge\alpha n+1$; es decir, 6 576 verificaciones, con el óptimo calculado por fuerza bruta y la hamiltonicidad por una programación dinámica independiente); `test_h_brecha_en_muestras_n6_n7`; `test_h_casi_hamiltonianos` (un ciclo al que le falta una arista, el caso más fino, se separa por un solo tramo caro); `test_h_cualquier_salida_permitida_del_algoritmo_decide` (todo costo $v$ con $\mathrm{OPT}\le v\le\alpha\,\mathrm{OPT}$ cae del lado correcto de $\alpha n$); `test_h_con_costo_fijo_no_alcanza`.

### (j) Una 1,4-aproximación de vertex cover ⇒ P = NP

**Cadena:** Khot–Minzer–Safra (2023), según el cap. 23, §12 ⇒ P = NP.

El libro afirma (cap. 23, §12) que aproximar vertex cover con razón $\sqrt2-\varepsilon$ **es NP-duro**, para todo $\varepsilon>0$ (Subhash Khot, Dor Minzer y Muli Safra, *Annals of Mathematics* 198(1), 2023, que demostraron lo que antes dependía de la hipótesis sobre los grafos de Grassmann). Ahora basta ver que $1{,}4$ cae en esa zona: $1{,}4^2=1{,}96<2$, luego $1{,}4<\sqrt2\approx1{,}4142$, y con $\varepsilon=0{,}01$ se tiene $1{,}4\le1{,}41-0{,}01$, y $1{,}41<\sqrt2$ porque $1{,}41^2=1{,}9881<2$; es decir, $1{,}4\le\sqrt2-\varepsilon$ para $\varepsilon=\sqrt2-1{,}4\approx0{,}0142$. Una 1,4-aproximación polinomial sería entonces una $(\sqrt2-\varepsilon)$-aproximación polinomial, y P = NP. $\square$

**La trampa:** citar solo **Dinur–Safra**. Su resultado es que aproximar con razón menor que $1{,}3606$ es NP-duro, y $1{,}4>1{,}3606$: con esa cota sola no se concluye nada sobre $1{,}4$. Hay que usar la cota más reciente, que el mismo párrafo del libro enuncia justo después («la imposibilidad ya no está en 1,3606»). Con una razón de $1{,}36$ sí bastaría Dinur–Safra.

![Zona de aproximabilidad de vertex cover](fig-e5-2-vertex-cover.png)

*Figura 2. La recta de las razones $\alpha$ para vertex cover. A la izquierda de $\sqrt2$ aproximar es NP-duro (rojo): (j) cae ahí. Entre $\sqrt2$ y 2 no se sabe (gris): (i) cae ahí. En 2 está el algoritmo del emparejamiento (cap. 21, §3).*

*Respaldo en código:* `test_vc_umbrales_exactos` (con `Fraction`: $1{,}4<\sqrt2<1{,}5$, y $2>\sqrt2$); `test_vc_j_tiene_epsilon`; `test_vc_dinur_safra_no_alcanza_para_1_4` (el umbral exacto $10\sqrt5-21$ de Dinur–Safra queda por encima de $1{,}3606$, $1{,}4$ por encima de él, y $1{,}36$ por debajo).

---

## 3. Los que refutan algo pero no P ≠ NP: (b) y (d)

### (b) Conjunto independiente en $O(2^{\sqrt N})$ ⇒ refuta la ETH (y la SETH), no P ≠ NP

**Cadena:** teorema 8 (cap. 20, §12; que usa el lema de esparcimiento y la reducción del cap. 18, §2) en contrarrecíproca ⇒ $s_3=0$ ⇒ ¬ETH ⇒ (lema B) ¬SETH.

*Demostración.* El teorema 8 dice: **si se cumple la ETH, conjunto independiente no se resuelve en tiempo $2^{o(N)}$**, entendiendo por $2^{o(N)}$ un tiempo $2^{g(N)}$ con $g(N)/N\to0$. El algoritmo de (b) corre en $2^{g(N)}$ con $g(N)=\sqrt N$ y $g(N)/N=1/\sqrt N\to0$. Es entonces un algoritmo $2^{o(N)}$, y por contrarrecíproca la ETH es falsa. Concretamente, la demostración del teorema 8 convierte (b) en un algoritmo de 3-SAT: dado $\varepsilon>0$ y $c=c(3,\varepsilon)$, el lema de esparcimiento parte $F$ en $t\le2^{\varepsilon n}$ fórmulas con a lo sumo $cn$ cláusulas; cada una se lleva a un grafo de $N_i\le3cn$ vértices; el algoritmo de (b) la decide en $2^{\sqrt{3cn}}\le2^{\varepsilon n}$ para $n$ grande, y el total es $O(2^{3\varepsilon n})$ para todo $\varepsilon>0$: $s_3=0$. Por el lema B, $s_\infty=0$ y la SETH cae también. $\square$

![Mapa de techos sobre s_k](fig-e5-5-exponentes.png)

*Figura 5 (esquema, no datos medidos). Qué techo sobre $s_k$ pone cada hipótesis: (b) lo baja a 0 (flecha verde); (c) solo da un punto $s_3\le0{,}3785$; (d) da un techo $0{,}9928<1$ válido para todo $k$.*

**Por qué no refuta P ≠ NP.** Porque el tiempo $2^{\sqrt N}$ es superpolinomial: ningún paso de la cadena produce un algoritmo polinomial para algo NP-completo, y el resumen del cap. 20 dice que una exponencial menor no contradice P ≠ NP. Un dato **ajeno al libro**, para ver que no es solo una cuestión de forma: conjunto independiente restringido a grafos *planares* es NP-duro y, sin embargo, se resuelve en $2^{O(\sqrt N)}$ (separadores planares, Lipton–Tarjan); en grafos generales ese mismo tiempo sería mucho más fuerte, y por el teorema 8 contradiría la ETH.

*Respaldo en código:* `test_b_raiz_de_N_es_2_a_la_o_de_N` (para $\varepsilon\in\{\tfrac12,\tfrac1{10},\tfrac1{100},\tfrac1{1000}\}$, $\sqrt N\le\varepsilon N$ exactamente desde $N_0=\lceil1/\varepsilon^2\rceil$, y no antes).

### (d) Para todo $k$, $k$-SAT en $O(1{,}99^n)$ ⇒ refuta la SETH, y solo ella

**Cadena:** definición de $s_k$ y de la SETH (cap. 20, §12).

*Demostración.* $1{,}99^n=2^{\delta n}$ con $\delta=\log_2 1{,}99\approx0{,}99277$. El resultado dice que, para **todo** $k\ge3$, $k$-SAT se resuelve en $O(2^{\delta n})$, es decir, $s_k\le\log_2 1{,}99$ para todo $k$. Entonces
$$s_\infty=\lim_ks_k\le\log_21{,}99\approx0{,}99277<1,$$
y la SETH, que pide $s_\infty=1$, es falsa. Equivalentemente: con $\varepsilon=1-\log_21{,}99\approx0{,}0072$, ningún $k$ cumple «$k$-SAT no se resuelve en $O(2^{(1-\varepsilon)n})$». $\square$

**Por qué no refuta la ETH ni P ≠ NP.** El resultado no pone ningún techo cerca de 0: es compatible con $s_3>0$ (por ejemplo, con $s_k=\tfrac12$ para todo $k$ se cumplen a la vez la ETH y (d), y falla la SETH). Y el tiempo sigue siendo exponencial: no hay nada polinomial en la cadena. Se refuta exactamente un peldaño, el de arriba.

**El detalle que lo decide: la uniformidad.** «Para todo $k$, $O(1{,}99^n)$» tiene la **misma base** para todo $k$. Los algoritmos conocidos tienen, para cada $k$, una base $b_k<2$ (cada $k$ ahorra algo respecto a $2^n$), pero $b_k\to2$ cuando $k$ crece, lo cual es compatible con la SETH. Si el enunciado fuera «para cada $k$, $k$-SAT en $O(b_k^n)$ con $b_k<2$», no refutaría nada. Lo que refuta es el techo común. La figura 5 lo muestra: la SETH necesita que $s_k$ suba hasta 1, y (d) deja esa franja vacía.

*Respaldo en código:* `test_d_exponente_de_1_99` ($0{,}0072<1-\log_21{,}99<0{,}0073$); `test_d_contraste_bases_que_dependen_de_k_no_refutan_la_seth` (la familia de exponentes $1-1/k$ es $<1$ para cada $k$ pero supera cualquier techo uniforme $<1$ para $k$ grande).

---

## 4. Los que no refutan nada: (a), (c), (g), (i)

### (a) Vertex cover en $O(1{,}1^k(n+m))$: ninguna de las tres

**Qué dice el resultado.** El libro tiene $O(2^k(n+m))$ (cap. 20, §8, teorema 4); (a) cambia la base de 2 a $1{,}1$, de modo que $1{,}1^k=2^{\delta k}$ con $\delta=\log_21{,}1\approx0{,}1375$. Es un algoritmo **FPT** de la misma forma, **exponencial en $k$**.

* **P ≠ NP:** no se toca. El tiempo es exponencial en $k$ y $k$ puede valer $\Theta(n)$.
* **ETH:** el resultado de **cota inferior** que el libro da sobre este problema es el ejercicio 9 del cap. 20: *si* la ETH vale, vertex cover no se resuelve en $2^{o(k)}n^{O(1)}$. La cadena es la del teorema 8: un algoritmo $2^{o(k)}$ daría para cada $F_i$ (con $N_i\le3cn$ vértices, cubrimiento de tamaño $k=N_i-m_i\le3cn$) un tiempo $2^{o(n)}$, y de ahí $s_3=0$. Pero (a) no es $2^{o(k)}$: su exponente es $0{,}1375\,k=\Theta(k)$, y $g(k)/k=0{,}1375\not\to0$. **Falta la hipótesis del teorema.**
* **Por qué una base fija nunca basta:** aun intentando pasar (a) por la cadena del teorema 8, el exponente que sale para 3-SAT es del orden $0{,}1375\cdot3c(3,\varepsilon)\,n$, y la constante $c(3,\varepsilon)$ del lema de esparcimiento **crece cuando $\varepsilon\to0$**. No se logra el $2^{\varepsilon n}$ para todo $\varepsilon$ que exige $s_3=0$. Ninguna base fija refuta la ETH (pregunta 2 de la §1.3).
* **SETH:** habla de $k$-SAT con $k\to\infty$; (a) es sobre otro problema, y no hay reducción en el libro que lo conecte.

**Un cálculo que muestra que sería un avance enorme sin refutar nada:** como $k\le n$ y se puede probar cada $k=0,\dots,n$, (a) daría vertex cover, y por el lema 5 del cap. 16 conjunto independiente, en $O(1{,}1^N\,\mathrm{poly}(N))$, mejor que el $1{,}1996^N$ de Xiao y Nagamochi que el cap. 20 cita. Y es aun una exponencial, $2^{0{,}1375N}$, compatible con el teorema 8, que según el propio libro no da ninguna base concreta: solo dice que, si la ETH vale, alguna base mayor que 1 es inevitable. (Dato ajeno al libro: antes de este ejercicio la mejor base conocida para vertex cover parametrizado era $\approx1{,}27^k$, de Chen, Kanj y Xia.)

*Respaldo en código:* `test_a_el_exponente_es_lineal_en_k_no_o_de_k`.

### (c) 3-SAT en $O(1{,}3^n)$: ninguna de las tres

$1{,}3^n=2^{\delta n}$ con $\delta=\log_21{,}3\approx0{,}3785$, así que el resultado dice $s_3\le0{,}3785$.

* **ETH** es $s_3>0$: $0<s_3\le0{,}3785$ es perfectamente posible. Un solo exponente positivo, por pequeño que sea, no refuta «$s_3>0$»: hace falta $s_3=0$, un algoritmo para todo $\delta>0$ (pregunta 2).
* **SETH** habla del límite de $s_k$. Como $s_k\le s_{k+1}$, un techo sobre $s_3$ **no** acota $s_4,s_5,\dots$ (la desigualdad va en el otro sentido: $s_k\ge s_3$). El punto $(3,0{,}3785)$ de la figura 5 no dice nada sobre $k\ge4$.
* **P ≠ NP:** exponencial.

(Dato ajeno al libro: antes de octubre de 2026 las mejores cotas para 3-SAT estaban alrededor de $1{,}308^n$ —Hertli, aleatorizado—; $1{,}3^n$ las mejoraría, y aun así no toca ninguna hipótesis.)

*Respaldo en código:* `test_c_exponente_de_1_3`.

### (g) Suma de subconjuntos polinomial si $T\le n^5$: ninguna de las tres

**Es un teorema, no una hipótesis.** La tabla de booleanos del cap. 16, ej. 10 (y cap. 1, §8; cap. 23, §8) resuelve suma de subconjuntos en $O(nT)$: marca qué sumas entre 0 y $T$ se pueden formar. Con $T\le n^5$ son $O(n\cdot n^5)=O(n^6)$ celdas, polinomial en $n$ y por tanto en el tamaño de la entrada (que mide al menos $n$). Los números mayores que $T$ no se pueden usar y se descartan, tengan los bits que tengan. Así, lo que (g) llama «hipotético» **ya está demostrado** con los teoremas del libro, y un teorema no puede refutar una hipótesis que no lo contradiga.

**Por qué no hay contradicción con NP-completitud (cap. 16, ej. 10).** La NP-completitud de suma de subconjuntos (cap. 19, §8) se demuestra con una reducción cuya meta tiene $n+k$ dígitos decimales, es decir, vale del orden de $10^{n+k}$: **exponencial en el tamaño de la fórmula**, aunque se escriba con pocos dígitos. Con $N=2n+2k$ números, $T\approx1{,}1\cdot10^{n+k-1}$ supera a $N^5$ desde $n=k=4$ (con $n=k=3$ aún se tiene $T=111\,444<12^5=248\,832$) y la brecha crece sin límite. La tabla es polinomial solo en una zona (la verde de la figura 4) que **no contiene** las instancias difíciles. El cap. 23, §7 lo dice así: «esos números enormes son imprescindibles». En términos del teorema 3: suma de subconjuntos tiene un algoritmo pseudopolinomial y no es fuertemente NP-dura, salvo que P = NP.

![T de la reducción contra N^5](fig-e5-4-suma-subconjuntos.png)

*Figura 4. La meta $T$ de la reducción de 3-SAT (rojo) contra $N^5$ (azul), con $k=n$ cláusulas y $N=4n$ números. A la izquierda del cruce ($n\le3$) la tabla es polinomial; después, $N\cdot T$ (naranja) es exponencial.*

**«¿Y si relleno la instancia con números inútiles hasta que $T\le n'^5$?»** Hacen falta $n'\ge T^{1/5}\approx10^{(n+k-1)/5}$ números: exponencialmente muchos. El relleno no es una reducción polinomial.

*Respaldo en código:* `test_g_tabla_correcta_contra_fuerza_bruta` (300 instancias al azar); `test_g_tiempo_polinomial_cuando_T_es_n_a_la_5` (celdas $\le n\cdot T=n^6$); `test_g_numeros_enormes_se_descartan_sin_costo` (números de 100 000 bits no cambian la tabla ni su costo); `test_g_la_reduccion_de_3sat_es_correcta` ($n=3,4$, $k=1..3$: satisfacible ⇔ existe subconjunto de suma $T$); `test_g_la_meta_coincide_con_la_del_libro` (con la fórmula del cap. 19, §8 salen los diez números y la meta $11\,144$ que el libro imprime); `test_g_la_meta_de_la_reduccion_es_exponencial` ($T\le N^5$ para $n\le3$ y $T>N^5$ para todo $4\le n\le80$, con cociente creciente); `test_g_inflar_n_con_relleno_no_es_polinomial`.

### (i) Una 1,5-aproximación de vertex cover: ninguna de las tres

Es el contraste exacto con (j). $1{,}5>\sqrt2$ ($1{,}5^2=2{,}25>2$), así que la cota de Khot–Minzer–Safra, que cubre las razones $<\sqrt2$, **no** la alcanza; y Dinur–Safra, que cubre $<1{,}3606$, tampoco. El libro es explícito: «Entre $\sqrt2$ y 2 no se sabe» (cap. 23, §12). Con los teoremas del libro no hay cadena hacia P = NP, y por la escalera tampoco hacia la ETH ni la SETH. Sería mejor que la razón 2 de 1974 (cap. 21, teorema 2), y aun así hoy no se conoce que contradiga nada.

(Dato ajeno al libro: bajo la conjetura de los juegos únicos —Khot y Regev— aproximar con razón $2-\varepsilon$ sería NP-duro, y entonces una 1,5-aproximación refutaría **esa conjetura**; que no es una de las tres hipótesis del ejercicio.)

*Respaldo en código:* `test_vc_i_esta_en_la_zona_abierta`.

---

## 5. Una nota sobre la fecha (la ETH en octubre de 2026)

El cap. 20, §12 termina con una advertencia: el 25 de octubre de 2026 apareció un manuscrito, «The Exponential Time Hypothesis is False», que afirma un algoritmo para $k$-SAT con $k$ fijo en tiempo $2^{o(n)}$, con demostración formalizada en Lean; «el teorema 8 sigue siendo un teorema, porque es una implicación, pero su hipótesis ya no se puede dar por buena». Hice una comprobación rápida (a 17 de diciembre de 2026) de cómo está el asunto, y esto es lo que encontré, con la cautela de que **no he verificado ninguna de las demostraciones por mi cuenta**:

* **Hay dos manuscritos independientes.** OpenAI anunció el suyo el 26 de octubre (el preprint lleva fecha del 25), y Anthropic publicó otro, «A $2^{o(n)}$ Time Algorithm for 3-SAT», el 26–27 de octubre. Ambos dan, para cada $k$ fijo, un tiempo del orden de $2^{O(n\log\log n/\sqrt{\log n})}$ y vienen con formalizaciones en Lean; terceros señalan que la formalización de OpenAI verifica una cota algo más débil que la del titular, aunque todavía subexponencial.
* **La reacción de la comunidad es de cautela favorable.** Lance Fortnow escribió (28 de octubre) que no la había verificado, pero que «es seguro suponer que la ETH está liquidada»; y ya hay artículos de diciembre de 2026 que usan «las refutaciones recientes de la ETH» como punto de partida. Esos mismos textos insisten en lo que **no** se sigue: el resultado vale para $k$-SAT, y los tiempos subexponenciales no se transfieren por reducciones que agrandan la instancia más que linealmente; P ≠ NP sigue abierta.

Lo que cambia y lo que no, para este ejercicio:

* **Los veredictos no cambian.** La pregunta es sobre *implicaciones* («si ocurriera $R$, ¿contradiría $H$?»), y las cadenas de teoremas de arriba valen con independencia de qué hipótesis sea verdadera. «Refuta» sigue siendo «contradice como hipótesis». Que la ETH esté, con alta probabilidad, ya refutada en el mundo real no vuelve «vacío» al resto de la tabla: sigue siendo cierto que (d) no se sigue de ¬ETH por ningún teorema conocido, y que (a) y (c) no la tocan.
* **Si esos manuscritos resisten el examen, (c) y (d) dejan de ser hipotéticos.** Un algoritmo $2^{o(n)}$ para $k$-SAT, para cada $k$ fijo, queda por debajo de $O(1{,}3^n)$ y de $O(1{,}99^n)$ para $n$ grande: daría (c) y (d). Es coherente con la tabla: (d) refuta la SETH, y por el lema B la SETH cae si cae la ETH.
* **(b) no se sigue de ellos.** Pide un exponente $\sqrt N$ para *conjunto independiente*, muchísimo más fuerte que un $o(N)$ genérico ($\sqrt N$ contra $N\log\log N/\sqrt{\log N}$), y las reducciones desde SAT pueden agrandar el número de variables.
* **P ≠ NP queda intacta:** un tiempo $2^{o(n)}$ sigue siendo superpolinomial. (e), (f), (h) y (j) siguen siendo resultados que, de ocurrir, darían P = NP.

*Fuentes consultadas:* blog *Computational Complexity* (L. Fortnow, 28 oct. 2026); TechCrunch (27 oct. 2026); DataCamp y NUS Horizons (resúmenes de ambos manuscritos); arXiv 2612.05927 (Koana, Kumabe y Nederlof, dic. 2026).

---

## 6. Resumen de las demostraciones, en una página

1. **P = NP ⇒ ¬ETH ⇒ ¬SETH** (lemas A y B, con el lema de esparcimiento).
2. **(e)** makespan con $m$ libre es fuertemente NP-duro (3-PARTICIÓN) y un FPTAS da un exacto pseudopolinomial (entero + $\varepsilon=1/(r+1)$) ⇒ P = NP.
3. **(f)** teorema 7 con $\varepsilon=0{,}1$: radios 1 o 2, el aproximador separa los dos casos ⇒ P = NP.
4. **(h)** teorema 1 con $\alpha(n)=n$ y $c=n^2-n+2$: $\le n^2$ si hay ciclo, $\ge n^2+1$ si no ⇒ P = NP.
5. **(j)** $1{,}4<\sqrt2$: Khot–Minzer–Safra ⇒ P = NP (Dinur–Safra solo no alcanza).
6. **(b)** $2^{\sqrt N}=2^{o(N)}$: contrarrecíproca del teorema 8 ⇒ ¬ETH ⇒ ¬SETH.
7. **(d)** techo uniforme $\log_21{,}99<1$ ⇒ $s_\infty<1$ ⇒ ¬SETH, y nada más.
8. **(a), (c)**: una base fija es $\Theta(\cdot)$, no $o(\cdot)$ ⇒ ninguna de las tres.
9. **(g)** ya es un teorema (tabla $O(nT)$ con $T\le n^5$); la dureza vive en $T\approx10^{n+k}$.
10. **(i)** zona abierta $[\sqrt2,2)$ ⇒ ninguna.

---

## 7. Casos de prueba

`python3 test_ejercicio_05.py` corre 37 pruebas, con aritmética exacta, y cada una respalda una afirmación de este documento:

| Prueba | Qué respalda |
|---|---|
| `test_escalera_coherente`, `test_escalera_detecta_incoherencias`, `test_tabla_de_veredictos_fijada` | §0 y §1: la tabla de veredictos es monótona (P ≠ NP ⇒ ETH ⇒ SETH), una tabla incoherente se detecta, y los diez veredictos están fijados |
| `test_escalera_formula_3sat_tiene_tamano_polinomial_en_n` | lema A: $\le8n^3$ cláusulas distintas |
| `test_escalera_division_de_clausulas_es_equisatisfacible` | lema B: la división de cláusulas conserva la satisfacibilidad y $n'\le n+(k-3)m$ |
| `test_h_costo_para_alfa_n`, `test_h_costo_general_cumple_la_desigualdad_clave`, `test_h_c_cabe_en_pocos_bits` | (h): el $c$ elegido, la desigualdad clave y que cabe en pocos bits |
| `test_h_brecha_exhaustiva_todos_los_grafos_n_hasta_5`, `test_h_brecha_en_muestras_n6_n7`, `test_h_casi_hamiltonianos`, `test_h_cualquier_salida_permitida_del_algoritmo_decide` | (h): la reducción separa hamiltonianos de no hamiltonianos, en los 1 096 grafos de $n\le5$ y en muestras de $n=6,7$ |
| `test_h_con_costo_fijo_no_alcanza` | (h): por qué $c$ debe crecer con $\alpha$ |
| `test_f_distancias_son_metrica_en_todos_los_grafos_n_hasta_5`, `test_f_optimo_1_si_y_solo_si_hay_dominante_de_tamano_k`, `test_f_un_algoritmo_mejor_que_2_decide_dominante` | (f): métrica, $\mathrm{OPT}\in\{1,2\}$ y el separador de razón $<2$ |
| `test_e_tres_particion_es_makespan_B`, `test_e_la_reduccion_no_agranda_los_numeros`, `test_e_brecha_decide_con_epsilon_menor_que_1_sobre_B`, `test_e_aritmetica_del_teorema_5`, `test_e_sin_integridad_la_aritmetica_falla` | (e): la reducción, la brecha entera y la aritmética del teorema 5 |
| `test_g_tabla_correcta_contra_fuerza_bruta`, `test_g_tiempo_polinomial_cuando_T_es_n_a_la_5`, `test_g_numeros_enormes_se_descartan_sin_costo` | (g): la tabla es correcta y polinomial con $T\le n^5$ |
| `test_g_la_reduccion_de_3sat_es_correcta`, `test_g_la_meta_coincide_con_la_del_libro`, `test_g_la_meta_de_la_reduccion_es_exponencial`, `test_g_inflar_n_con_relleno_no_es_polinomial` | (g): la meta de la reducción es exponencial; el relleno no ayuda |
| `test_vc_umbrales_exactos`, `test_vc_j_tiene_epsilon`, `test_vc_dinur_safra_no_alcanza_para_1_4`, `test_vc_i_esta_en_la_zona_abierta` | (i), (j): las comparaciones contra $\sqrt2$ y $1{,}3606$, exactas |
| `test_a_el_exponente_es_lineal_en_k_no_o_de_k`, `test_b_raiz_de_N_es_2_a_la_o_de_N`, `test_c_exponente_de_1_3`, `test_d_exponente_de_1_99`, `test_d_contraste_bases_que_dependen_de_k_no_refutan_la_seth` | (a)–(d): exponentes, $o(\cdot)$ contra $\Theta(\cdot)$ y uniformidad en $k$ |

---

## 8. Errores que este ejercicio invita a cometer

1. **Citar el teorema 1 del cap. 22 «tal cual» en (h)** y concluir que, como $n$ no es constante, no aplica. El libro mismo extiende la demostración a $\alpha(n)$ (cap. 23, §12); hay que repasarla con $c=n^2-n+2$.
2. **Usar solo Dinur–Safra en (j).** $1{,}4>1{,}3606$: no alcanza. Hace falta $\sqrt2-\varepsilon$.
3. **Decir que (i) «también» da P = NP porque se parece a (j).** $1{,}5>\sqrt2$ cae en la zona que el libro llama abierta.
4. **Creer que una mejora de la base refuta la ETH** ((a), (c)). La ETH dice «existe un $\delta>0$»; solo una familia con exponente $\to0$ la refuta.
5. **Creer que (b) refuta P ≠ NP** porque «es una mejora enorme». Es $2^{\sqrt N}$, superpolinomial.
6. **Leer «para todo $k$» en (d) con una base que depende de $k$.** Lo que refuta la SETH es la base **común** 1,99.
7. **Responder con un solo nombre** («(e) refuta P ≠ NP») **y olvidar que arrastra la ETH y la SETH.** La escalera de la §1.2 es parte de la respuesta.
8. **Confundir (e) con un PTAS o con $m$ fijo.** Para el makespan con $m$ libre hay PTAS, y con $m$ fijo hay FPTAS; lo prohibido es FPTAS con $m$ libre.
9. **Tomar (g) por un resultado sobre un problema NP-completo.** Con $T\le n^5$ ya no es la suma de subconjuntos difícil: es una restricción en la que la tabla funciona.
10. **Afirmar que (c) y (d) son «imposibles» por la ETH.** Son implicaciones, y a la fecha la ETH está bajo examen (§5).
