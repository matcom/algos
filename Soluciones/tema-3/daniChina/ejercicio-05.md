# Ejercicio-05

## Enunciado
Para cada uno de los resultados hipotéticos siguientes, di
si refutaría \(P \ne NP\), la ETH, la SETH, o ninguna de las tres, y
demuéstralo citando la cadena que usas. (a) Vertex cover en
\(O(1{,}1^k(n+m))\). (b) Conjunto independiente en \(O(2^{\sqrt N})\) en
grafos de \(N\) vértices. (c) 3-SAT en \(O(1{,}3^n)\). (d) Para todo \(k\),
\(k\)-SAT en \(O(1{,}99^n)\). (e) Un FPTAS para el makespan con \(m\) parte
de la entrada. (f) Una \(1{,}9\)-aproximación polinomial para k-center
métrico. (g) Un algoritmo polinomial para suma de subconjuntos cuando
\(T \le n^5\). (h) Una aproximación polinomial de razón \(n\) para el TSP con
distancias arbitrarias. (i) Una \(1{,}5\)-aproximación polinomial para
vertex cover. (j) Una \(1{,}4\)-aproximación polinomial para vertex cover.

El código está en `ejercicio-05.py`. Las figuras salen en `figuras/`.

## Idea del ejercicio

Tres hipótesis, tres prohibiciones distintas. No son la misma cota con otro
nombre.

- \(P \ne NP\): no hay algoritmo **polinomial** para un problema NP-duro.
  Una exponencial más chica no la toca. Una aproximación con razón prohibida
  sí, porque distinguiría sí de no.
- ETH: \(s_3 > 0\), donde
  \(s_k = \inf\{\delta : k\text{-SAT se resuelve en } O(2^{\delta n})\}\).
  Equivale a: 3-SAT no está en \(2^{o(n)}\). Una base \(1{,}3^n\) sigue
  siendo \(2^{\Theta(n)}\).
- SETH: \(s_k \to 1\). Para todo \(\varepsilon > 0\) hay un \(k\) tal que
  \(k\)-SAT no está en \(O(2^{(1-\varepsilon)n})\). Es la afirmación de que,
  para cláusulas largas, la fuerza bruta es esencialmente lo mejor.

![P ≠ NP, ETH y SETH prohíben curvas distintas](figuras/ejercicio-05-tiempos.png)

La regla: mirar **qué cantidad** baja el hipotético (el exponente de \(n\),
el de \(k\), una razón, un \(\varepsilon\)) y compararla con la cota que
está demostrada. Bajar la base de \(2^k\) a \(1{,}1^k\) no es \(2^{o(k)}\).
Poner \(T \le n^5\) no es resolver suma en general. Una razón \(1{,}5\) para
vertex cover vive **entre** \(\sqrt 2\) y \(2\), donde no hay imposibilidad.

![La tabla](figuras/ejercicio-05-tabla.png)

## El mapa: NP-completo, con cotas distintas

Todos los problemas de decisión que aparecen son NP-completos (3-SAT,
vertex cover, conjunto independiente, k-center como decisión de radio,
ciclo hamiltoniano, makespan con \(m\) libre, suma de subconjuntos). Los
algoritmos exactos que sí hay no son polinomiales, salvo uno: la tabla
de suma cuando \(T\) es polinomial.

| problema | en NP | dificultad | cota que usa el ejercicio |
|---|---|---|---|
| 3-SAT | sí | NP-completo | ETH: no \(2^{o(n)}\); SETH no habla de \(k=3\) solo |
| \(k\)-SAT | sí | NP-completo | SETH: \(s_\infty = 1\) |
| vertex cover | sí | NP-completo; FPT \(O(2^k(n+m))\) | ETH: no \(2^{o(k)}n^{O(1)}\); aprox.: \(\sqrt 2-\varepsilon\) NP-duro, razón 2 sí |
| independiente | sí | NP-completo | ETH: no \(2^{o(N)}\) |
| k-center métrico | sí | NP-duro aprox. | no \(2-\varepsilon\) |
| makespan, \(m\) libre | sí | fuertemente NP-duro | no FPTAS |
| suma de subconjuntos | sí | NP-completo | tabla \(O(nT)\); difícil por \(T\) enorme |
| TSP general | sí | NP-completo ya con 1 y 2 | ninguna razón \(\alpha(n)\) calculable |

## Cota mínima

**Exacto polinomial.** Si \(P \ne NP\), ninguno de esos problemas (salvo
suma con \(T\) polinomial) está en P.

**Exacto exponencial.** La ETH da una cota \(2^{\Omega(n)}\) para 3-SAT, y
con el lema de esparcimiento y la reducción a independiente (un triángulo
por cláusula, \(N \le 3m\)) la pasa a \(2^{\Omega(N)}\) en grafos. Vertex
cover es el mismo grafo. Con el parámetro, \(k = 2m = O(n)\) en esa cadena,
y no hay \(2^{o(k)}n^{O(1)}\). La SETH da, para \(k\) grande,
\(2^{n-o(n)}\).

**Aproximación.** k-center: 2 es justo. Vertex cover: \(\sqrt 2-\varepsilon\)
es NP-duro, 2 se alcanza con el emparejamiento; entre medias no se sabe.
TSP general: ni una razón que crezca con \(n\). Makespan con \(m\) libre:
no FPTAS; sí hay PTAS.

## Las tres definiciones, con la cadena que se reusa

\(s_k = \inf\{\delta : k\text{-SAT en } O(2^{\delta n})\}\). La fuerza bruta
da \(s_k \le 1\), y \(s_k \le s_{k+1}\). ETH: \(s_3 > 0\). SETH:
\(s_\infty = 1\).

**Lema de esparcimiento.** Para todo \(k\) y todo \(\varepsilon > 0\) hay
una constante \(c\) tal que toda fórmula de \(k\)-SAT se escribe como
disyunción de a lo sumo \(2^{\varepsilon n}\) fórmulas, cada una con cada
variable en a lo sumo \(c\) cláusulas, en tiempo \(\mathrm{poly}(n)\,2^{\varepsilon n}\).
Cada pieza tiene \(m \le cn\) cláusulas.

**Independiente no está en \(2^{o(N)}\), si vale la ETH.** Un algoritmo
\(A\) en \(2^{g(N)}\) con \(g(N)/N \to 0\), más el lema con
\(\varepsilon > 0\), más la reducción (grafo de \(N_i \le 3cn\) vértices),
decide 3-SAT en \(O(2^{3\varepsilon n})\). Vale para todo \(\varepsilon\),
luego \(s_3 = 0\). El grafo de vertex cover es el mismo, así que vertex
cover tampoco está en \(2^{o(N)}\). En la instancia, el parámetro del
cubrimiento es \(k = N - m \le 2cn = O(n)\): tampoco \(2^{o(k)}n^{O(1)}\).

Eso es todo el material. Abajo, cada inciso.

## (a) Vertex cover en \(O(1{,}1^k(n+m))\): ninguna

Ya hay un algoritmo en \(O(2^k(n+m))\): ramificar en una arista, un extremo
o el otro. \(1{,}1^k = 2^{k\log_2 1{,}1}\) y \(\log_2 1{,}1 > 0\), así que
el exponente es \(\Theta(k)\), no \(o(k)\). La ETH prohíbe
\(2^{o(k)}n^{O(1)}\), no una base concreta mayor que 1. \(P \ne NP\)
prohíbe polinomio en \(n\), y \(1{,}1^k\) no lo es. La SETH habla de
\(k\)-SAT, no de esta base.

Bajar 2 a 1,1 sería una mejora FPT; no cae ninguna de las tres.

## (b) Independiente en \(O(2^{\sqrt N})\): ETH

\(\sqrt N / N \to 0\), luego \(2^{\sqrt N}\) **es** \(2^{o(N)}\). La cadena
de arriba da \(s_3 = 0\), contra la ETH.

No es polinomial: no toca \(P \ne NP\).

La SETH pide \(s_\infty = 1\). \(s_3 = 0\) no obliga a eso (\(s_k\) podría
crecer hacia 1). El hipotético no resuelve \(k\)-SAT para \(k\) grande en
\(2^{\delta n}\) con \(\delta < 1\): la reducción de \(k\)-SAT a 3-SAT
agrega variables por cláusula, y \(m\) no tiene por qué ser lineal. Solo
ETH.

## (c) 3-SAT en \(O(1{,}3^n)\): ninguna

\(1{,}3^n = 2^{n\log_2 1{,}3}\) y \(\log_2 1{,}3 \approx 0{,}378 > 0\).
Sigue siendo \(2^{\Theta(n)}\), no \(2^{o(n)}\). La ETH sobrevive con
\(s_3 \le 0{,}378\), que es positivo. La SETH no se juega en \(k=3\).
Tampoco es polinomial.

![s_k hacia 1; 1,3^n no baja el límite](figuras/ejercicio-05-seth.png)

## (d) Todo \(k\)-SAT en \(O(1{,}99^n)\): SETH

\(\log_2 1{,}99 \approx 0{,}993 < 1\). El hipotético pone
\(s_k \le \log_2 1{,}99 < 1\) para **todo** \(k\), luego \(s_\infty < 1\).
La SETH dice \(s_\infty = 1\).

No es \(2^{o(n)}\): \(s_3\) puede seguir siendo positivo, la ETH no cae.
No es polinomial.

## (e) FPTAS para makespan con \(m\) en la entrada: \(P \ne NP\)

3-PARTICIÓN es fuertemente NP-completa: sigue siendo NP-completa con
números polinomiales. Copiar los \(3q\) números como duraciones y poner
\(m = q\) reduce a makespan: hay 3-partición sii el makespan vale a lo
sumo \(B\). Los números no se agrandan. Makespan con \(m\) libre es
fuertemente NP-duro.

Un FPTAS, con \(\varepsilon = 1/(r+1)\) y \(\mathrm{OPT} \le r(|I|,\mathrm{Max}(I))\)
entero, acierta el óptimo y corre en tiempo polinomial en \(|I|\) y
\(\mathrm{Max}(I)\): es un algoritmo **pseudopolinomial** exacto. Un
problema fuertemente NP-duro no puede tenerlo, si \(P \ne NP\). Aquí
\(\mathrm{OPT} \le \sum t_i \le n\,\mathrm{Max}(I)\). El FPTAS refuta
\(P \ne NP\).

ETH y SETH hablan de SAT exacto; no hacen falta.

## (f) \(1{,}9\)-aproximación de k-center métrico: \(P \ne NP\)

k-center métrico tiene 2-aproximación (el más lejano). Y no tiene
\((2-\varepsilon)\)-aproximación polinomial, si \(P \ne NP\).

La cadena: dominante es NP-completo. Distancias 1 en las aristas y 2 en el
resto; es métrica. Si \(\gamma \le k\), entonces \(r^* \le 1\); si no,
\(r^* = 2\). Una \((2-\varepsilon)\)-aproximación, en el primer caso,
devuelve radio \(< 2\), luego 1; en el segundo, 2. Decide el dominante.

\(1{,}9 = 2 - 0{,}1\). El hipotético es una \((2-\varepsilon)\)-aproximación.
Refuta \(P \ne NP\).

![El hueco 1 contra 2 en \(P_3\)](figuras/ejercicio-05-kcenter.png)

## (g) Suma de subconjuntos con \(T \le n^5\): ninguna

La tabla marca las sumas alcanzables hasta \(T\): tiempo \(O(nT)\). Con
\(T \le n^5\) eso es \(O(n^6)\), polinomial en \(n\). Los números de la
entrada se escriben con \(O(\log T) = O(\log n)\) bits, así que también es
polinomial en el tamaño. **Ese algoritmo ya existe.** El hipotético es
verdadero, y no contradice nada.

La NP-completitud de suma usa metas del orden de \(10^{n+k}\). Ahí
\(O(nT)\) es exponencial en los bits. Restringir \(T\) es cambiar el
problema, no resolver el original en polinomio.

![ \(n\cdot n^5\) es polinomial; \(n\cdot 2^n\) no](figuras/ejercicio-05-suma.png)

## (h) TSP con razón \(n\): \(P \ne NP\)

Ciclo hamiltoniano es NP-completo. Dado \(G\) de \(n\) vértices, se pone
\(d = 1\) en las aristas y \(c = (\alpha-1)n + 2\) en el resto. Si hay
ciclo, \(\mathrm{OPT} = n\) y una \(\alpha\)-aproximación devuelve a lo
sumo \(\alpha n\). Si no, todo recorrido usa una no-arista y cuesta al
menos \((n-1)+c = \alpha n + 1\). Mirar si la salida es \(\le \alpha n\)
decide hamiltoniano.

Eso está escrito para \(\alpha\) constante, y \(c\) cabe en \(O(\log n)\)
bits. La misma cuenta vale para una razón \(\alpha(n)\) que se calcule en
polinomio, con
\(c = \lceil(\alpha(n)-1)n\rceil + 2\): lo único que se usa es
\((n-1)+c > \alpha(n)\, n\). Con \(\alpha(n) = n\),
\(c = n^2-n+2\), que se escribe con \(O(\log n)\) bits. En las sí, el
algoritmo paga \(\le n\cdot n = n^2\); en las no, \(\ge n^2+1\). Distingue.
Refuta \(P \ne NP\).

![El hueco \(n^2\) contra \(n^2+1\)](figuras/ejercicio-05-tsp.png)

## (i) \(1{,}5\)-aproximación de vertex cover: ninguna

Hay 2-aproximación (los dos extremos de cada arista descubierta). Aproximar
con razón \(\sqrt 2-\varepsilon\) es NP-duro. \(\sqrt 2 \approx 1{,}414\).
\(1{,}5\) está **estrictamente entre** \(\sqrt 2\) y 2. Ahí no hay
imposibilidad demostrada. El hipotético no contradice \(P \ne NP\), ni ETH,
ni SETH.

## (j) \(1{,}4\)-aproximación de vertex cover: \(P \ne NP\)

\(1{,}4 < \sqrt 2\). Es una razón \(\sqrt 2-\varepsilon\) con
\(\varepsilon = \sqrt 2-1{,}4 > 0\). NP-duro. Un algoritmo polinomial así
refuta \(P \ne NP\).

![1,4 cae; 1,5 no](figuras/ejercicio-05-vc.png)

## Correctitud de las cadenas (lo que el `.py` ejecuta)

`cover_k`: si no hay aristas, sí; si \(k=0\) y hay aristas, no; si no, un
extremo de la primera arista tiene que entrar, y se llama con \(k-1\). A lo
sumo \(2^{k+1}-1\) nodos, tiempo \(O(2^k(n+m))\).

`independiente_max`: un vértice \(v\) de grado al menos 3 está o no está;
si está, se borra \(N[v]\). Con grado \(\le 2\), caminos y ciclos se
resuelven a ojo. Las llamadas son \(O(\alpha^n)\) con \(\alpha^4=\alpha^3+1\),
no \(2^{o(n)}\).

`suma_subconjuntos`: cada número se usa a lo sumo una vez, recorriendo \(T\)
hacia atrás. Correcto, \(O(nT)\).

`entrada_tsp` y `tsp_cota_no`: el cubo de 8 vértices tiene ciclo, óptimo 8;
la cota de las no con \(\alpha=2\) es 17, con \(\alpha=n\) es \(n^2+1\).

El más lejano en \(P_3\) con distancias 1 y 2: centro 1, radio 1; centro 0,
radio 2. El hueco de (f) se ve.

## Complejidad temporal y espacial

No hay un solo algoritmo que “resuelva el ejercicio”. Los que sostienen las
cotas:

| algoritmo | tiempo | memoria | qué garantiza |
|---|---|---|---|
| `cover_k` | \(O(2^k(n+m))\) | \(O(k+m)\) en la pila | exacto FPT; (a) no mejora la clase |
| `independiente_max` | \(O(1{,}3803^n)\) | \(O(n)\) | exacto; (b) sería \(2^{o(N)}\) |
| `suma_subconjuntos` | \(O(nT)\) | \(O(T)\) | exacto; polinomial si \(T\le n^5\) |
| `cubrimiento_emparejamiento` | \(O(n+m)\) | \(O(n)\) | razón 2 de vertex cover |
| `mas_lejano` | \(O(nk)\) | \(O(n)\) | razón 2 de k-center |
| hueco TSP | \(O(n^2)\) | \(O(n^2)\) | reduce hamiltoniano a distinguir \(\alpha n\) |

Polinomiales: el emparejamiento, el más lejano, la tabla con \(T\)
polinomial, construir el hueco. NP-completos de decidir: todos los
problemas de la tabla de arriba, con \(T\) arbitrario.
