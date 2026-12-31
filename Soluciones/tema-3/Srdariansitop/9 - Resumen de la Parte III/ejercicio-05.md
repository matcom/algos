# Pregunta 5: 

[demostración] Para cada uno de los resultados hipotéticos siguientes, di si refutaría P ≠ NP, la ETH, la SETH, o ninguna de las tres, y demuéstralo citando la cadena de teoremas que usas. (a) Vertex cover en $O(1{,}1^k (n + m))$. (b) Conjunto independiente en $O(2^{\sqrt N})$ en grafos de $N$ vértices. (c) 3-SAT en $O(1{,}3^n)$. (d) Para todo $k$, $k$-SAT en $O(1{,}99^n)$. (e) Un FPTAS para el makespan con $m$ parte de la entrada. (f) Una $1{,}9$-aproximación polinomial para k-center métrico. (g) Un algoritmo polinomial para suma de subconjuntos cuando $T \le n^5$. (h) Una aproximación polinomial de razón $n$ para el TSP con distancias arbitrarias. (i) Una $1{,}5$-aproximación polinomial para vertex cover. (j) Una $1{,}4$-aproximación polinomial para vertex cover. (16, 20, 21, 22, 23)

---

## Las tres hipótesis y cómo se encadenan

Con $s_k = \inf\{\delta : k\text{-SAT se resuelve en } O(2^{\delta n})\}$ (capítulo 20, §12):

- **P ≠ NP:** ningún problema NP-completo está en P (capítulo 16, teorema 2).
- **ETH:** $s_3 > 0$. En particular, 3-SAT no se resuelve en $2^{o(n)}$.
- **SETH:** $s_\infty = \lim_k s_k = 1$.

Hay dos implicaciones que usaremos en todos los apartados:

1. **SETH ⇒ ETH.** Es la afirmación del capítulo 20, §12, de que la SETH es más fuerte. Así que refutar la ETH refuta también la SETH.
2. **ETH ⇒ P ≠ NP.** Si P = NP, 3-SAT tiene un algoritmo polinomial, que es $2^{o(n)}$, y entonces $s_3 = 0$. Así que refutar P ≠ NP refuta también la ETH y la SETH.

Por eso cada apartado se clasifica por la hipótesis **más débil** que refuta, y las más fuertes caen con ella. "Ninguna" quiere decir que ninguna cadena de teoremas del libro lleva del resultado a contradecir alguna de las tres. Sería una mejora, pero no una refutación.

Una aclaración de fecha: el capítulo 20, §12, cuenta que en octubre de 2026 apareció un manuscrito que afirma que la ETH es falsa, todavía sin verificar. Lo que sigue son implicaciones, y valen sea cual sea el veredicto sobre ese manuscrito.

## Los diez casos

**(a) Vertex cover en $O(1.1^k(n + m))$: ninguna.** $1.1^k = 2^{0.1375\,k}$ es exponencial en $k$ con una base mayor que 1, igual que el $O(2^k(n+m))$ de `cover_k` (teorema 4 del capítulo 20), solo que con base menor. La cadena que relaciona vertex cover con la ETH (teorema 8 del capítulo 20 y lema 5 del capítulo 16) excluye solo los tiempos $2^{o(N)}$, y como $k \le N$, este algoritmo da $2^{0.1375\,N}\mathrm{poly}$, que no es $2^{o(N)}$. Tampoco es polinomial, así que no toca P ≠ NP, y la SETH habla de $k$-SAT con $k \to \infty$, sin cadena en el libro hacia vertex cover.

**(b) Conjunto independiente en $O(2^{\sqrt N})$: refuta la ETH, y con ella la SETH.** $\sqrt N / N \to 0$, así que $2^{\sqrt N}$ es $2^{o(N)}$: por ejemplo, $\sqrt N \le 0.01\,N$ para $N \ge 10\,000$. El teorema 8 del capítulo 20 dice que la ETH implica que conjunto independiente no se resuelve en $2^{o(N)}$. El contrarrecíproco refuta la ETH, y por la implicación 1 también la SETH. No refuta P ≠ NP, porque $2^{\sqrt N}$ no es polinomial.

**(c) 3-SAT en $O(1.3^n)$: ninguna.** $1.3^n = 2^{0.3785\,n}$ da $s_3 \le 0.3785$, que sigue siendo compatible con $s_3 > 0$ (ETH) y con $s_\infty = 1$ (SETH), porque esta habla del límite cuando $k \to \infty$ y no de $k = 3$. No es polinomial.

**(d) Para todo $k$, $k$-SAT en $O(1.99^n)$: refuta la SETH.** Para cada $k$, $s_k \le \log_2 1.99 \approx 0.9928$. Como el límite de una sucesión acotada por $0.9928$ también lo está, $s_\infty \le 0.9928 < 1$, contra la SETH. No refuta la ETH, porque $s_3 \le 0.9928$ es compatible con $s_3 > 0$, ni P ≠ NP. La constante del $O$ puede depender de $k$, y no importa, porque $s_k$ se define para cada $k$ por separado.

**(e) Un FPTAS para el makespan con $m$ en la entrada: refuta P ≠ NP, y por tanto las tres.** Por el teorema 4 del capítulo 23, el makespan con $m$ libre es fuertemente NP-duro. Su objetivo es entero y cumple $\mathrm{OPT} \le \sum_j t_j \le n\,\mathrm{Max}(I)$. El corolario 6 del capítulo 23, que junta los teoremas 3 y 5, dice que entonces no tiene FPTAS si P ≠ NP.

**(f) Una $1.9$-aproximación de k-center métrico: refuta P ≠ NP.** El teorema 7 del capítulo 21 dice que, si P ≠ NP, no hay $(2 - \varepsilon)$-aproximación polinomial para ningún $\varepsilon > 0$, y $1.9 = 2 - 0.1$. Un algoritmo así distinguiría radio 1 de radio 2 y decidiría el conjunto dominante.

**(g) Suma de subconjuntos polinomial cuando $T \le n^5$: ninguna.** Ya se tiene. La tabla pseudopolinomial de $O(nT)$ (capítulo 16, ejercicio 10, y capítulo 23, §8, para PARTICIÓN) hace a lo sumo $n \cdot n^5 = n^6$ pasos. El script lo cuenta: con $n = 10$ y $T = 10^5$, son 951 541 pasos, frente a $n^6 = 10^6$. Suma de subconjuntos no es fuertemente NP-dura, y su dificultad necesita $T$ exponencial, como la meta $\sim 10^{n+k}$ de la reducción del capítulo 19, §9.

**(h) Una aproximación de razón $n$ para el TSP general: refuta P ≠ NP.** El capítulo 23, §12, explica que la demostración del teorema 1 del capítulo 22 funciona con una razón $\alpha(n)$ calculable en tiempo polinomial. Se usa el costo $c = \lceil(\alpha(n) - 1)n\rceil + 2$, que se escribe con pocos bits. Con $\alpha(n) = n$, un algoritmo así decidiría ciclo hamiltoniano, que es NP-completo (capítulo 19).

**(i) Una $1.5$-aproximación de vertex cover: ninguna.** Las imposibilidades conocidas que cita el capítulo 23, §12 son: razón menor que $1.3606$ es NP-dura (Dinur y Safra), y razón $\sqrt 2 - \varepsilon$ es NP-dura (Khot, Minzer y Safra). Como $1.5 > \sqrt 2 \approx 1.4142$, cae en la zona entre $\sqrt 2$ y 2, donde "no se sabe". Sería un resultado sorprendente, porque mejoraría el 2 del capítulo 21, pero no contradiría nada demostrado.

**(j) Una $1.4$-aproximación de vertex cover: refuta P ≠ NP.** $1.4 < \sqrt 2$, así que $1.4 = \sqrt 2 - \varepsilon$ con $\varepsilon \approx 0.0142 > 0$, y aproximar con esa razón es NP-duro (Khot, Minzer y Safra, 2023, citado en el capítulo 23, §12). Hay que fijarse en que la cota de Dinur y Safra **no basta**, porque $1.4 > 1.3606$: hace falta el resultado más reciente.

| | resultado hipotético | refuta | cadena |
|---|---|---|---|
| (a) | VC en $O(1.1^k(n+m))$ | ninguna | 20: teo. 8 solo excluye $2^{o(N)}$ |
| (b) | IS en $O(2^{\sqrt N})$ | ETH y SETH | 20: teo. 8 |
| (c) | 3-SAT en $O(1.3^n)$ | ninguna | $s_3 \le 0.38$ |
| (d) | $k$-SAT en $O(1.99^n)$ para todo $k$ | SETH | $s_\infty \le 0.993$ |
| (e) | FPTAS makespan, $m$ libre | P ≠ NP (y las tres) | 23: teo. 4 y cor. 6 |
| (f) | 1.9-aprox. k-center | P ≠ NP | 21: teo. 7 |
| (g) | suma de subconj. con $T \le n^5$ | ninguna | tabla $O(nT) = O(n^6)$ |
| (h) | razón $n$ para TSP | P ≠ NP | 22: teo. 1 con $\alpha(n)$, 23 §12 |
| (i) | 1.5-aprox. VC | ninguna | entre $\sqrt2$ y 2: abierto |
| (j) | 1.4-aprox. VC | P ≠ NP | $< \sqrt 2$: Khot, Minzer y Safra |

**Conclusión.** Los resultados de aproximación imposibles (e, f, h, j) refutan P ≠ NP, y con ella la ETH y la SETH. Los algoritmos exponenciales refutan una hipótesis de tiempo solo si bajan del umbral que esa hipótesis protege: $2^{o(N)}$ para la ETH, como en (b), y base menor que 2 uniforme en $k$ para la SETH, como en (d). Los que solo mejoran una base (a, c), los que caen en zonas abiertas (i) o los que ya se tienen (g) no refutan ninguna.

## Código

**`fig1_vertex_cover_razones.png` (razones de vertex cover).** La recta de razones de vertex cover, con la zona NP-dura por debajo de $\sqrt 2$, la cota de $1.3606$, la zona abierta entre $\sqrt 2$ y 2, y dónde caen $1.4$ y $1.5$.
