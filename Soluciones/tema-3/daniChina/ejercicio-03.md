# Ejercicio-03

## Enunciado

El algoritmo siguiente busca un conjunto independiente
grande: calcula un vertex cover \(C\) con `cubrimiento_emparejamiento` y
devuelve \(V - C\). (a) Demuestra que devuelve un conjunto independiente.
(b) Da una familia de grafos, uno para cada \(n\) par, donde devuelve el
conjunto vacío y el máximo tiene \(n/2\) vértices; concluye que no tiene
razón constante. (c) Demuestra que si el cubrimiento mínimo de \(G\) tiene
a lo sumo \(n/3\) vértices, el conjunto que devuelve tiene al menos la
mitad de los vértices de uno máximo. (d) La reducción
\((G, k) \mapsto (G, n - k)\) usa la misma relación entre los dos problemas.
Explica qué conserva esa reducción y qué no, y por qué eso no contradice
que la reducción sea correcta.

El código está en `ejercicio-03.py`. Las figuras salen en `figuras/`. Hay
una web en `web/` que recorre el algoritmo arista por arista.

## Idea del ejercicio

Un vertex cover y un independiente son complementarios: \(S\) es
independiente si y solo si \(V - S\) cubre todas las aristas. Entonces
cualquier cubrimiento \(C\) da un independiente \(V - C\), y el máximo
independiente es exactamente \(n\) menos el cubrimiento mínimo.

`cubrimiento_emparejamiento` es una \(2\)-aproximación polinomial del
cubrimiento: mete los dos extremos de cada arista descubierta. El algoritmo
del enunciado toma ese \(C\) y se queda con el resto. Es correcto como
independiente, barato, y **no** hereda la razón \(2\): cuando el cubrimiento
se lleva todo \(V\), el independiente sale vacío aunque \(\alpha = n/2\).

La reducción de decisión \((G, k) \mapsto (G, n - k)\) sí conserva el sí y
el no, porque \(\alpha \ge k\) si y solo si \(\tau \le n - k\). Conservar la
respuesta no es conservar la razón.

## El problema: NP-completo; el algoritmo: polinomial

**CONJUNTO-INDEPENDIENTE.** Dado \(G = (V, E)\) y un entero \(k\), ¿hay
\(S \subseteq V\) sin aristas internas y \(|S| \ge k\)?

*Pertenencia a NP.* El certificado es la lista de \(k\) vértices. El
verificador comprueba que ningún par es arista: \(O(n + m)\).

*NP-completo.* 3-SAT se reduce a independiente (un triángulo por cláusula,
aristas entre opuestos). El complemento lo pasa a vertex cover:
\((G, k) \mapsto (G, n - k)\). Los dos problemas de decisión son
NP-completos, y las versiones de optimización son NP-duras.

El algoritmo de este ejercicio no decide el óptimo. Corre en
\(O(n + m)\) y devuelve un independiente, a veces pésimo. Polinomial como
procedimiento; el problema que pretende aproximar sigue siendo NP-duro.

## Cota mínima

Si \(P \ne NP\), no hay algoritmo polinomial que calcule \(\alpha(G)\). Esa
es la cota del problema.

Para aproximar, una razón constante \(\rho > 0\) diría
\(|A(G)| \ge \rho\,\alpha(G)\) en toda entrada. El inciso (b) prueba que
esta \(A\) no tiene ninguna: en la familia, \(|A| = 0\) y \(\alpha = n/2\),
así que el cociente es \(0\).

Hay una cota que sí se puede calcular y que el algoritmo usa: si \(M\) es
un emparejamiento, \(\tau \ge |M|\) y \(\alpha = n - \tau \le n - |M|\).
`cubrimiento_emparejamiento` construye un \(M\) maximal y un cubrimiento
\(C\) con \(|C| = 2|M|\), luego
\[
|V - C| = n - 2|M| \le n - 2\tau + \tau = n - \tau = \alpha
\]
siempre, y la razón \((n - 2|M|)/\alpha\) puede ser \(0\).

## (a) Devuelve un independiente

**Lema.** \(S \subseteq V\) es independiente si y solo si \(V - S\) es un
vertex cover.

Si \(S\) es independiente, toda arista tiene un extremo fuera de \(S\), o
sea en \(V - S\). Si \(V - S\) cubre y \(u, v \in S\), \(\{u, v\}\) no
puede ser arista: no tendría extremo en \(V - S\).

`cubrimiento_emparejamiento` recorre las aristas; si los dos extremos están
fuera de \(C\), los mete. Cuando termina, toda arista tiene un extremo en
\(C\): es un cubrimiento. Por el lema, \(V - C\) es independiente.

El paso que se salta: no hace falta que \(C\) sea mínimo. Cualquier
cubrimiento, incluso uno pésimo, deja un independiente al otro lado.

## (b) La familia: \(n/2\) aristas disjuntas

Para cada \(n\) par, sea \(G_n\) el grafo de \(n\) vértices y aristas
\(\{0,1\}, \{2,3\}, \dots, \{n-2, n-1\}\), y ninguna más.

![La familia: el algoritmo se lleva todos los vértices](figuras/ejercicio-03-familia.png)

El recorrido encuentra cada arista descubierta (no comparten extremos) y
mete los dos extremos. Al final \(C = V\), \(M\) tiene \(n/2\) aristas y
\(V - C = \emptyset\).

El máximo independiente toma un vértice de cada arista: \(\alpha = n/2\).
La razón es \(0 / (n/2) = 0\).

Si hubiera una constante \(\rho > 0\) con \(|A(G)| \ge \rho\,\alpha(G)\)
en todo \(G\), en \(G_n\) tendríamos \(0 \ge \rho\cdot n/2 > 0\). No hay
tal \(\rho\). El algoritmo **no tiene razón constante**.

Tiempo \(O(n)\). El óptimo se ve a ojo; por fuerza bruta,
\(\binom{n}{n/2}\) es exponencial, como tiene que ser.

## (c) Si \(\tau \le n/3\), entonces \(|V - C| \ge \alpha/2\)

Sea \(\tau\) el cubrimiento mínimo. Entonces \(\alpha = n - \tau\), otra
vez el lema.

El algoritmo paga \(|C| = 2|M| \le 2\tau\), porque \(|M| \le \tau\). Luego
\[
|V - C| = n - |C| \ge n - 2\tau.
\]
Queremos \(n - 2\tau \ge \alpha/2 = (n - \tau)/2\). Multiplicando por \(2\):
\[
2n - 4\tau \ge n - \tau \iff n \ge 3\tau \iff \tau \le n/3.
\]
Esa equivalencia es la figura: las dos rectas se cruzan en \(\tau = n/3\).
A la izquierda, \(V - C\) garantiza la mitad; a la derecha, no.

![La desigualdad vale exactamente cuando \(\tau \le n/3\)](figuras/ejercicio-03-desigualdad.png)

En una estrella, \(\tau = 1 \le n/3\) (si \(n \ge 3\)). El algoritmo toma
el centro y una hoja, deja \(n - 2\) hojas, y \(\alpha = n - 1\), así que
\((n-2)/(n-1) \ge 1/2\).

![Estrella: \(\tau = 1\), el independiente es casi óptimo](figuras/ejercicio-03-estrella.png)

En \(C_5\), \(\tau = 3 > 5/3\): la hipótesis falla, el algoritmo deja un
vértice y \(\alpha = 2\), razón \(1/2\) por casualidad, no por el lema.

![ \(C_5\): la hipótesis \(\tau \le n/3\) no vale](figuras/ejercicio-03-c5.png)

## (d) Qué conserva \((G, k) \mapsto (G, n - k)\)

La reducción copia el grafo y cambia el umbral. Tiempo lineal.

*Conserva la respuesta.* \(\alpha(G) \ge k\) si y solo si \(\tau(G) \le n - k\),
porque \(\alpha + \tau = n\). Las dos direcciones son el lema leído al
derecho y al revés. Por eso independiente \(\le_p\) vertex cover, y al
revés con el mismo mapa.

*Conserva el óptimo exacto.* Un cubrimiento mínimo \(T\) da el independiente
máximo \(V - T\), y al revés.

*No conserva la razón de aproximación.* Una \(2\)-aproximación de
cubrimiento produce \(C\) con \(\tau \le |C| \le 2\tau\). El complemento
tiene tamaño \(n - |C|\), y
\[
\frac{n - |C|}{\alpha} = \frac{n - |C|}{n - \tau}
\]
puede ser \(0\) (inciso (b): \(|C| = n = 2\tau\)). La razón \(2\) del
cubrimiento no pasa al independiente.

*No conserva el parámetro.* Un algoritmo en \(O(2^k(n + m))\) para
“¿hay cubrimiento de tamaño \(\le k\)?” no da uno en \(O(2^k \mathrm{poly})\)
para “¿hay independiente de tamaño \(\ge k\)?”, porque la reducción manda
el parámetro a \(n - k\), y \(2^{n-k}\) es exponencial en \(n\).

Eso **no contradice** que la reducción sea correcta. Una reducción
polinomial solo pide: se construye en tiempo polinomial, y las respuestas
sí/no coinciden. No promete razones, no promete parámetros, no promete
que un algoritmo aproximado de un lado se traduzca al otro. El inciso (b)
es exactamente el dibujo de lo que la reducción no transporta.

## Complejidad del algoritmo

Recorre las \(m\) aristas; cada una consulta dos marcas y, a lo sumo, las
escribe. Tiempo \(O(n + m)\), memoria \(O(n)\) para las marcas de \(C\) y
la lista de \(M\).

Es polinomial. No es una aproximación de razón constante. El problema de
encontrar el independiente máximo sigue siendo NP-duro.

| | tiempo | memoria | garantía |
|---|---|---|---|
| `cubrimiento_emparejamiento` | \(O(n+m)\) | \(O(n)\) | \(|C| \le 2\tau\) |
| \(V - C\) | \(O(n)\) más | \(O(n)\) | independiente; razón no constante |
| independiente óptimo | NP-duro | — | exacto, \(\alpha = n - \tau\) |
