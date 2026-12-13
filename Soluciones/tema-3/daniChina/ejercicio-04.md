# Ejercicio-04

El dominante mínimo es NP-completo. Se escribe como set cover con las
vecindades cerradas, el costo de cada solución se conserva, y el goloso
da razón \(H_n\). Eso es polinomial. La razón 2 de k-center **no** pasa:
mide el radio, no \(|D|\).

## Enunciado

**[demostración]** Un **conjunto dominante** de \(G\) es un \(D \subseteq V\)
tal que todo vértice está en \(D\) o tiene un vecino en \(D\). (a) Escribe
el problema del dominante mínimo como un caso de set cover que conserva el
costo de cada solución, y deduce un algoritmo polinomial de razón \(H_n\).
(b) Se reduce el dominante a k-center con distancias 1 y 2, y k-center
tiene una 2-aproximación. Un compañero concluye que el dominante mínimo
tiene una aproximación de razón constante. Encuentra el paso que falla en
su argumento: di qué mide la razón en cada problema y qué hace la
reducción con cada medida.

El código está en `ejercicio-04.py`. Las figuras salen en `figuras/`.

## Idea del ejercicio

Vertex cover cubre **aristas**. El dominante cubre **vértices**: cada uno
está en \(D\) o a distancia 1 de \(D\). Son problemas distintos. El
dominante se parece más a set cover: cada vértice \(v\) ofrece el conjunto
\(S_v = N[v] = \{v\} \cup N(v)\), y elegir \(v\) cuesta 1. Una familia de
conjuntos cubre \(V\) si y solo si los vértices elegidos dominan, y el
costo es exactamente \(|D|\). Ahí el goloso de set cover, que reparte lo
que paga entre los elementos nuevos, da razón \(H_n\).

La trampa de (b) es la misma del complemento: una reducción que conserva
el sí y el no **no** tiene por qué conservar la razón. Aquí ni siquiera
conserva la medida. k-center minimiza el radio de \(k\) centros, con \(k\)
fijo. El dominante minimiza cuántos vértices hace falta. La reducción
copia los vértices, pone distancias 1 y 2, y traduce "\(\gamma \le k\)"
en "el radio óptimo vale 1 o vale 2". El 2 de k-center compara radios.
Si uno se lo lleva a \(|D|\), el paso ya está roto; además el conjunto
que devuelve el más lejano a veces ni es dominante.

## El problema: NP-completo; el algoritmo: polinomial

**DOMINANTE.** Dado \(G = (V, E)\) y un entero \(k\), ¿hay \(D \subseteq V\)
con \(|D| \le k\) tal que todo vértice está en \(D\) o tiene un vecino en
\(D\)?

*Pertenencia a NP.* El certificado es la lista de a lo sumo \(k\)
vértices. El verificador, para cada \(v\), comprueba \(v \in D\) o que
alguna arista toca a \(v\) y a \(D\): \(O(n + m)\).

*NP-completo.* VERTEX-COVER es NP-completo. Se reduce así. Dado
\((G, k)\), se construye \(G'\): los mismos vértices, y por cada arista
\(e = \{u, v\}\) un vértice nuevo \(x_e\) unido a \(u\) y a \(v\). Los
aislados de \(G\) no cubren aristas y tienen que entrar en todo
dominante; se pide \(k' = k + \iota\), con \(\iota\) el número de
aislados. Tiempo lineal.

*Si \(G\) tiene un cubrimiento \(C\) de tamaño \(\le k\).* Sea
\(D = C \cup \{\text{aislados}\}\). Cada \(x_e\) es adyacente a un
extremo de \(e\), y ese extremo está en \(C\). Cada vértice de grado al
menos 1 que no está en \(C\) tiene un vecino en \(C\): si no, esa arista
no estaría cubierta. Los aislados están en \(D\). Entonces \(D\) domina
\(G'\) y \(|D| \le k'\).

*Si \(G'\) tiene un dominante \(D\) de tamaño \(\le k'\).* Si algún
\(x_e\) está en \(D\), se reemplaza por un extremo de \(e\): el tamaño no
sube y \(x_e\) sigue dominado. Después, \(D \cap V\) cubre todas las
aristas de \(G\), porque cada \(x_e\) queda adyacente a un extremo en
\(D\). Los aislados están en \(D\). Queda un cubrimiento de \(G\) de
tamaño a lo sumo \(k\).

El problema de decisión es NP-completo. Encontrar \(\gamma(G)\), el
tamaño de un dominante mínimo, es NP-duro. El goloso de (a) **no**
calcula \(\gamma\): corre en polinomio y devuelve un dominante, con
razón \(H_n\), que crece.

## Cota mínima

Si \(P \ne NP\), no hay algoritmo polinomial que calcule \(\gamma(G)\).
Esa es la cota del problema exacto.

Para **aproximar**, una razón constante \(\rho\) diría
\(|A(G)| \le \rho\,\gamma(G)\) en toda entrada. El inciso (a) da una
razón que **no** es constante: \(H_n = 1 + \tfrac12 + \cdots + \tfrac1n\),
y \(H_n \le 1 + \ln n\), que se va a infinito. El inciso (b) muestra que
el 2 de k-center no se puede leer como un \(\rho\) para \(|D|\): esa
cadena no prueba ni que haya razón constante ni que no la haya. Lo que
sí hay, y se puede calcular, es el goloso.

La cota que usa el goloso es menos visible que un emparejamiento: es la
suma de precios partida por \(H_n\). Cada elemento paga el costo del
conjunto que lo cubrió por primera vez, partido por cuántos cubrió ese
paso. La suma de precios es exactamente lo que pagó el goloso, y ningún
conjunto del óptimo carga con más de \(H_{|S|}\) veces su costo.

## (a) Dominante como set cover, razón \(H_n\)

**Construcción.** Universo \(U = V\). Por cada vértice \(v\), el conjunto
\(S_v = N[v] = \{v\} \cup \{u : \{u, v\} \in E\}\), de costo \(c_v = 1\).
Hay \(n\) conjuntos. Se calcula en \(O(n + m)\).

**Conserva el costo de cada solución.** Sea \(D \subseteq V\). La familia
\(\{S_v : v \in D\}\) cubre \(U\) si y solo si para todo \(u \in V\)
existe \(v \in D\) con \(u \in N[v]\), es decir, \(u = v\) o \(u\) es
vecino de \(v\): eso es exactamente que \(D\) es dominante. El costo de
la familia es \(\sum_{v \in D} 1 = |D|\). No se añade holgura, no se
cambia el objetivo. Un óptimo de un lado es un óptimo del otro, del
mismo valor. Por eso \(\gamma(G)\) es el óptimo de esta instancia de
set cover.

![Tenedor: el óptimo toma 1 y 2; el goloso toma 0, 1 y 2](figuras/ejercicio-04-tenedor.png)

En el tenedor, \(S_0 = \{0,1,2\}\) cubre tres vértices de un golpe, y el
goloso lo elige primero. Quedan 3 y 4, que no se tocan: hace falta un
conjunto por cada uno. Paga 3. El óptimo \(\{1,2\}\) cubre los dos
brazos y el centro, \(\gamma = 2\). El costo se lee igual en los dos
lados: tres conjuntos contra dos.

![Las vecindades cerradas son los conjuntos](figuras/ejercicio-04-vecindades.png)

**Algoritmo.** Goloso de set cover: mientras falte cubrir un elemento,
tomar el conjunto de menor costo por elemento nuevo,
\(c_j / |S_j \cap R|\). Aquí todos los costos son 1, así que se toma el
\(S_v\) que cubre más vértices todavía descubiertos. Cada vez que se
elige \(S_v\), los elementos nuevos pagan precio \(1 / |S_v \cap R|\).

**Factibilidad.** Cada vértice de \(U\) queda cubierto, porque el goloso
no para hasta que \(R = \emptyset\), y siempre hay algún \(S_v\) que
toca a \(R\) (en el peor caso, el propio vértice que falta). La familia
elegida cubre \(U\), luego \(D\) es dominante.

**Lema (reparto).** Para todo conjunto \(S\) de costo \(c\),
\(\sum_{e \in S} \mathrm{precio}(e) \le c \cdot H_{|S|}\).

Ordena los elementos de \(S\) por el momento en que el goloso los cubrió:
\(e_1, \dots, e_d\). Justo antes de cubrir a \(e_i\), ninguno de
\(e_i, \dots, e_d\) está cubierto, así que \(S\) ofrece al menos
\(d - i + 1\) elementos nuevos a precio por elemento a lo sumo
\(c / (d - i + 1)\). El goloso elige el menor precio por elemento, luego
\(\mathrm{precio}(e_i) \le c / (d - i + 1)\). Sumando:
\(c(1/d + \cdots + 1) = c\, H_d\).

![El cobro a un conjunto: \(1/d + \cdots + 1 = H_d\)](figuras/ejercicio-04-cobro.png)

**Razón \(H_n\).** El costo del goloso es \(\sum_{e \in U} \mathrm{precio}(e)\),
porque cada paso reparte \(c_j\) entre los elementos nuevos. Sea
\(\mathcal{O}\) una familia óptima. Cada elemento está en al menos un
conjunto de \(\mathcal{O}\), y los precios son positivos, así que
\[
\sum_{e \in U} \mathrm{precio}(e)
\le \sum_{S \in \mathcal{O}} \sum_{e \in S} \mathrm{precio}(e)
\le \sum_{S \in \mathcal{O}} c_S H_{|S|}
\le H_n \cdot \mathrm{OPT}.
\]
En esta instancia \(\mathrm{OPT} = \gamma(G)\) y \(n = |V|\). El goloso
devuelve un dominante de tamaño a lo sumo \(H_n \gamma\).

En el tenedor, los precios son \(1/3, 1/3, 1/3, 1, 1\), suman 3, y
\(H_5 = 137/60 \approx 2{,}28\), con \(3 \le (137/60)\cdot 2\).

![ \(H_n\) crece como \(\ln n\); no es constante](figuras/ejercicio-04-armonico.png)

**Tiempo.** A lo sumo \(n\) pasos. En cada uno se mira cada conjunto y
se cuenta cuántos elementos le quedan por cubrir: \(O(n + m)\) con las
listas de adyacencia, o \(O(n^2)\) si se guardan las vecindades. En
total \(O(n(n + m))\). Memoria \(O(n + m)\).

## (b) El paso que falla: la razón 2 mide otra cosa

El compañero encadena tres frases: el dominante se reduce a k-center;
k-center tiene 2-aproximación; luego el dominante tiene razón constante.
La primera y la segunda son ciertas. La tercera no se sigue.

**Qué mide cada razón.**

En el dominante se minimiza \(|D|\). Una \(\rho\)-aproximación devuelve
un dominante \(A\) con \(|A| \le \rho\,\gamma\). El \(k\) de la entrada
es un presupuesto: "¿alcanza con \(k\) vértices?".

En k-center se eligen **exactamente** \(k\) centros y se minimiza
\[
r(C) = \max_{p \in V} \min_{c \in C} d(p, c).
\]
Una 2-aproximación devuelve \(k\) centros con \(r(A) \le 2\, r^*\). El
\(k\) es el número de centros, no lo que se compara. Lo que se compara
son distancias.

![La reducción copia el grafo y cambia la medida](figuras/ejercicio-04-medidas.png)

**Qué hace la reducción con cada medida.** Los puntos son los vértices.
\(d(u, v) = 1\) si son adyacentes, \(d(u, v) = 2\) si no, \(d(u, u) = 0\).
Es una métrica: en tres puntos distintos cada lado vale al menos 1, y
\(d(x, z) \le 2 \le d(x, y) + d(y, z)\). El \(k\) se copia.

Si \(G\) tiene un dominante de tamaño \(\le k\), esos \(k\) vértices
(completos con cualquiera si sobran) son centros de radio a lo sumo 1:
todo vértice está a distancia 0 o 1. Entonces \(r^* \le 1\). Si no lo
tiene, cualquier elección de \(k\) centros deja un vértice que no es
centro ni vecino de un centro, a distancia 2, y \(r^* = 2\).

La reducción **conserva el sí y el no**: \(\gamma \le k\) si y solo si
\(r^* \le 1\). Conserva un **hueco en el radio**: 1 contra 2. Por eso una
\((2 - \varepsilon)\)-aproximación de k-center decidiría el dominante y
P = NP. Eso habla de k-center, no del tamaño de \(D\).

**El paso que falla.** Tratar la 2-aproximación del radio como una
2-aproximación de \(|D|\). El más lejano siempre devuelve \(k\) puntos.
Cuando \(\gamma \le k\), \(r^* = 1\) y una 2-aproximación puede devolver
radio 2. Radio 2 quiere decir que hay un vértice a distancia 2 de todos
los centros: **ese conjunto no es dominante**. No es una solución
factible del problema original, y no se puede medir \(|A|/\gamma\).

El camino \(P_3\) lo dibuja. \(\gamma = 1\): el vértice del medio. Con
\(k = 1\), k-center óptimo pone el centro en 1 y el radio vale 1. El más
lejano, si arranca en 0, se queda con \(\{0\}\) y el radio vale 2, porque
\(d(0, 2) = 2\). Razón de k-center: \(2/1 = 2\), justa. \(\{0\}\) no
domina al 2. La razón del dominante ni se puede escribir: la salida no
es factible.

![En \(P_3\) el 2 compara radios; \(\{0\}\) no es dominante](figuras/ejercicio-04-kcenter.png)

Eso **no contradice** que la reducción sea correcta. Una reducción
polinomial pide tiempo polinomial y las mismas respuestas sí/no. Esta
además abre un hueco en el radio, que es lo que k-center minimiza. No
promete que un algoritmo aproximado de un lado se traduzca al otro, y no
promete que la medida se conserve. El 2 se queda en k-center.

## Complejidad del algoritmo

El goloso de (a) recorre a lo sumo \(n\) veces las \(n\) vecindades.
Tiempo \(O(n(n + m))\), memoria \(O(n + m)\) para las listas, el conjunto
de los que faltan y los precios.

Es polinomial. La razón es \(H_n\), no una constante. El problema de
encontrar un dominante mínimo sigue siendo NP-duro.

| | tiempo | memoria | garantía |
|---|---|---|---|
| `a_set_cover` | \(O(n + m)\) | \(O(n + m)\) | conserva \(\lvert D\rvert\) |
| goloso sobre \(S_v = N[v]\) | \(O(n(n + m))\) | \(O(n + m)\) | \(\lvert D\rvert \le H_n\,\gamma\) |
| más lejano en distancias 1, 2 | \(O(nk)\) | \(O(n^2)\) | radio \(\le 2 r^*\); no da dominante |
| dominante óptimo | NP-duro | — | exacto |

## Referencias

- ejercicio-04
