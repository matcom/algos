# Ejercicio-09

## Enunciado

Compón la reducción de 3-SAT a conjunto
independiente con `independiente_max`, y úsalo para decidir fórmulas
al azar con \(n\) de 3 a 6 variables y \(m = 2n\) y \(m = 4n\)
cláusulas. Cuenta las llamadas a `rec` y compáralas con los \(2^n\)
casos de la fuerza bruta sobre la fórmula y con la cota
\(2\alpha^{3m}\). Explica lo que ves con el tamaño de la instancia que
produce la reducción. ¿Por qué se puede usar esta misma reducción para
pasar la ETH, si como algoritmo es tan mala?

El código está en `ejercicio-09.py`. Las figuras salen en `figuras/`.

## Idea del ejercicio

Hay dos relojes distintos, y se miden en unidades distintas.

La fuerza bruta de 3-SAT recorre \(2^n\) asignaciones. \(n\) es el
número de variables.

`independiente_max` ramifica en un vértice de grado \(\ge 3\): o no lo
toma (queda \(N-1\)) o lo toma y borra el cerrado (queda \(\le N-4\)).
Las llamadas cumplen \(C(N) < 2\alpha^N\), con \(\alpha\) la raíz de
\(x^4 = x^3 + 1\). \(N\) es el número de vértices.

La reducción pone un vértice por aparición, no por literal: un
triángulo por cláusula, aristas entre \(x\) y \(\lnot x\). Salen
\(N = 3m\) vértices, y se pide un independiente de tamaño \(k = m\).
La fórmula es satisfacible si y solo si \(\alpha(G) \ge m\).

Componerlos decide 3-SAT. El tiempo queda acotado por
\(O(\alpha^{3m}(3m))\). Si \(m\) es lineal en \(n\), eso es
\(O(\alpha^{O(n)})\), una exponencial en \(n\) con base distinta de 2.
Si \(m\) es \(n^3\), es exponencial en \(n^3\): peor que \(2^n\) por un
abismo. Como algoritmo, el tamaño de la imagen manda. Como
reducción para cotas inferiores, manda que la imagen sea lineal
en \(n\). Eso no lo da esta construcción sola: lo da el lema de
esparcimiento, que parte la fórmula en \(2^{\varepsilon n}\) pedazos
con \(m = O(n)\) cada uno.

![reducción: un vértice por aparición](figuras/ejercicio-09-reduccion.png)

## El problema: NP-completo; la composición: exacta, no polinomial

**3-SAT.** Fórmula con cláusulas de tres literales. ¿Hay una
asignación que la cumple?

*Pertenencia a NP.* El certificado es la asignación, \(n\) bits. Se
evalúa cada cláusula: \(O(m)\).

*NP-completo.* SAT se reduce partiendo cláusulas largas con variables
nuevas. 3-SAT es el punto de partida de las reducciones a grafos.

**CONJUNTO-INDEPENDIENTE.** Grafo \(G\) y entero \(k\). ¿Hay
\(S \subseteq V\) independiente con \(|S| \ge k\)?

*Pertenencia a NP.* El certificado es \(S\). Se mira que ningún par de
\(S\) sea arista.

*NP-completo.* 3-SAT \(\le_p\) independiente por la reducción de
abajo. El grafo tiene \(3m\) vértices: polinomial en la fórmula.

Encontrar \(\alpha(G)\) es NP-duro. `independiente_max` lo calcula
exacto en \(O(\alpha^N (N + M))\), no polinomial. La composición es un
algoritmo exacto para 3-SAT que **no está en P**, si \(P \ne NP\).

**Cota mínima.** Si \(P \ne NP\), no hay algoritmo polinomial para
ninguno de los dos. Si vale la ETH, 3-SAT no está en \(2^{o(n)}\) y
conjunto independiente no está en \(2^{o(N)}\). `independiente_max` no
tumba eso: \(\alpha > 1\), \(\alpha^N = 2^{\Theta(N)}\). La fuerza
bruta \(2^n\) tampoco: es \(2^{\Theta(n)}\).

| | tiempo | qué mide | ¿en P? |
|---|---|---|---|
| fuerza bruta 3-SAT | \(O(m\,2^n)\) | variables | no |
| `independiente_max` | \(O(\alpha^N(N+M))\), \(< 2\alpha^N\) llamadas | vértices | no |
| composición | \(O(\alpha^{3m} m)\) | cláusulas | no |
| 3-SAT, si ETH | no \(2^{o(n)}\) | variables | no |
| independiente, si ETH | no \(2^{o(N)}\) | vértices | no |

## La reducción

**Construcción.** Cláusula \(C_j = (\ell_{j0} \lor \ell_{j1} \lor
\ell_{j2})\): tres vértices \((j,0), (j,1), (j,2)\) unidos en
triángulo. Entre cláusulas distintas, arista si los literales son
opuestos. \(k = m\). Tiempo \(O(m^2)\). \(N = 3m\).

**Si \(\varphi\) es satisfacible.** Una asignación que cumple, un
literal verdadero por cláusula: \(m\) vértices, uno por triángulo
(ninguna arista de triángulo dentro) y sin un \(x\) junto a un
\(\lnot x\) (ninguna arista de conflicto). Independiente de tamaño
\(m\).

**Si hay un independiente \(S\) con \(|S| \ge m\).** Cada triángulo
aporta a lo sumo uno. Hay \(m\) triángulos, luego **exactamente uno
por triángulo**. Si una aparición de \(x\) está en \(S\), \(x\) es
verdadera; si una de \(\lnot x\), falsa. Está bien definida porque
\(S\) no contiene las dos. Cada cláusula tiene su testigo verdadero.

El primer intento (un vértice por literal) falla: un literal testigo
de dos cláusulas se cuenta una sola vez.

## `independiente_max` y la cota \(2\alpha^N\)

Se ramifica en un vértice \(v\) de grado máximo. Si el grado es
\(\le 2\), el grafo es caminos y ciclos: se resuelve en una pasada
(ciclo de \(c\) vértices da \(\lfloor c/2\rfloor\); camino,
\(\lceil c/2\rceil\)). Si el grado es \(\ge 3\),

\[
\alpha(G) = \max\bigl(\alpha(G - v),\; 1 + \alpha(G - N[v])\bigr).
\]

Tomar \(v\) borra al menos 4 vértices (\(v\) y tres vecinos). Las
llamadas \(L(G)\) cumplen \(L(G) \le C(N)\),

\[
C(N) = 1 + C(N-1) + C(N-4)\ (N \ge 4),\qquad C(N) = 1\ (N \le 3).
\]

Sea \(\alpha > 1\) la raíz de \(x^4 = x^3 + 1\) (\(\alpha \approx
1{,}380278\)). Con \(D = C + 1\), \(D(N) = D(N-1) + D(N-4)\) y
\(D(N) \le 2\alpha^N\), luego \(C(N) < 2\alpha^N\).

Ojo: \(O(1{,}38^N)\) no está demostrado, porque
\((1{,}380278/1{,}38)^N\) se va a infinito. Lo correcto es
\(O(1{,}3803^N)\).

Sobre el grafo de la reducción, \(N = 3m\), así que hay \(< 2\alpha^{3m}\)
llamadas. Esa es la cota del enunciado.

## Lo que se mide

Fórmulas al azar, \(n = 3,4,5,6\), \(m = 2n\) y \(m = 4n\). Para cada
una: \(2^n\), las llamadas a `rec`, y \(2\alpha^{3m}\).

![llamadas contra \(2^n\) y contra \(2\alpha^{3m}\)](figuras/ejercicio-09-llamadas.png)

Tres curvas, tres pendientes.

- **\(2^n\)** (verde). El reloj de la fórmula. En \(n = 6\) son 64
  casos.
- **Llamadas a `rec`** (azul \(m=2n\), rojo \(m=4n\)). El reloj del
  grafo, medido. Quedan por debajo de \(2\alpha^{3m}\) siempre: el
  teorema es una cota de peor caso sobre todos los grafos, y estos
  grafos son triángulos más conflictos, no el peor caso. Aun así, las
  llamadas ya superan a \(2^n\) en las dos densidades: con
  \(n=6\) y \(m=2n\) salen cientos de llamadas contra 64 asignaciones;
  con \(m=4n\), decenas de miles. El algoritmo compuesto tarda más
  que enumerar las asignaciones.
- **\(2\alpha^{3m}\)** (punteada). El reloj que **garantiza** el
  teorema. Crece con \(m\). Con \(m = 2n\), el exponente es \(6n\); con
  \(m = 4n\), \(12n\). \(\alpha^{12} \approx 56\), así que
  \(\alpha^{12n} \approx 56^n\), contra \(2^n\). La cota es una
  barbaridad más grande que la fuerza bruta.

![ \(N = 3m\) crece con las cláusulas, no con las variables](figuras/ejercicio-09-tamano.png)

Eso se lee en el tamaño. La reducción es lineal en \(m\), no en \(n\).
Una fórmula densa tiene \(m \sim n^3\) cláusulas distintas, \(N \sim
3n^3\) vértices, y \(2\alpha^{3n^3}\) no se compara con \(2^n\). En las
entradas de la medición \(m\) es lineal a propósito (\(2n\) y \(4n\)),
y **igual** la cota ya pierde contra \(2^n\). Como algoritmo para
decidir 3-SAT, la composición es peor que no reducir.

¿Por qué las llamadas medidas no explotan tanto? Cada vértice nace con
grado 2 (el triángulo). El grado sube solo con conflictos \(x\) /
\(\lnot x\). Si hay pocos, muchos vértices tienen grado \(\le 2\) y
`rec` cae en caminos y ciclos: una llamada. Si \(m = 4n\), hay más
conflictos, más vértices de grado \(\ge 3\), más ramas. Por eso la
curva roja está por encima de la azul. La cota no mira esa estructura:
trata el grafo como cualquiera de \(3m\) vértices.

## Por qué la ETH sí puede usar esta reducción

Un algoritmo es una receta para **resolver**. Una reducción para una
**cota inferior** es una receta para **traducir tiempos**. No tienen
que ser la misma receta eficiente.

La ETH dice \(s_3 > 0\): 3-SAT no está en \(2^{o(n)}\), con \(n\) las
**variables**.

Si conjunto independiente se resolviera en \(2^{o(N)}\), la reducción
daría un algoritmo para 3-SAT en \(2^{o(m)}\), porque \(N \le 3m\).
Eso **no** contradice la ETH: una fórmula puede tener \(m = \Theta(n^3)\)
cláusulas, y \(2^{o(n^3)}\) no es \(2^{o(n)}\).

Hace falta \(m = O(n)\). El lema de esparcimiento lo da: para todo
\(\varepsilon > 0\), la fórmula se escribe como \(t \le 2^{\varepsilon n}\)
subfórmulas, cada una con \(O(n)\) cláusulas, en tiempo
\(\mathrm{poly}(n)\,2^{\varepsilon n}\). Cada una se manda a un grafo
con \(N = O(n)\) vértices. Un algoritmo \(2^{o(N)}\) para independiente
decide cada pedazo en \(2^{o(n)}\). El total es
\(2^{\varepsilon n} \cdot 2^{o(n)}\). Como \(\varepsilon\) es
arbitrario, queda \(2^{o(n)}\) para 3-SAT, contra la ETH.

![la misma flecha, dos tamaños](figuras/ejercicio-09-eth.png)

Arriba, sin esparcir: \(N = 3m\) puede ser cúbico, \(2^{o(N)}\) no
toca \(2^{o(n)}\). Abajo, con \(m = O(n)\): \(N = O(n)\), y
\(2^{o(N)}\) tumba la ETH. La reducción es la misma. Lo que cambia
es la hipótesis sobre \(m\).

Como algoritmo no esparcimos: una fórmula se manda a un solo grafo de
\(3m\) vértices y se paga \(\alpha^{3m}\). Como cota inferior, el
esparcimiento produce muchos grafos chicos, y lo que importa es que
cada uno sea lineal en \(n\). El tiempo de `independiente_max`
sobre esos grafos es \(\alpha^{O(n)}\), que sigue siendo
\(2^{\Theta(n)}\): no tumba la ETH, y no hace falta que la tumbe. El
teorema de la ETH es una implicación sobre cualquier algoritmo en
\(2^{o(N)}\), no sobre este.

En una frase: **lineal en \(m\) basta para NP-completitud;
lineal en \(n\) hace falta para la ETH.** Esta reducción da lo
primero siempre, y lo segundo después de esparcir. Que \(\alpha^{3m}\)
pierda contra \(2^n\) en la medición es exactamente ver esa
distinción con números.

## Demostración de correctitud

**Composición.** \(\varphi\) satisfacible \(\Leftrightarrow\) el grafo
tiene independiente de tamaño \(m\) \(\Leftrightarrow\)
`independiente_max` \(\ge m\). Las dos piezas son exactas; la
composición también.

**Llamadas.** Por inducción, \(L(G) \le C(N) < 2\alpha^N =
2\alpha^{3m}\). Se cumple en toda la medición.

**Conservación.** Las pruebas generan fórmulas al azar y comparan con
las \(2^n\) asignaciones. Las dos respuestas coinciden.

## Complejidad temporal y espacial

Reducción: \(O(m^2)\) tiempo (pares de apariciones), \(O(m^2)\)
memoria para la lista de aristas, \(O(m)\) para los vértices.

`independiente_max`: máscaras de \(N\) bits, \(O(N)\) por llamada para
grados. A lo sumo \(C(N) < 2\alpha^N\) llamadas. Tiempo
\(O(\alpha^N N^2)\) con máscaras (el teorema cita \(O(\alpha^N(N+M))\)
con listas). Memoria \(O(N)\) más la profundidad \(O(N)\) de la pila.

Fuerza bruta 3-SAT: \(O(m 2^n)\) tiempo, \(O(n)\) memoria.

Composición: \(O(m^2 + \alpha^{3m} m^2)\). Con \(m = 2n\),
\(O(\alpha^{6n} n^2)\). Con \(m = 4n\), \(O(\alpha^{12n} n^2)\). En
ambos, peor que \(O(n\,2^n)\) salvo constantes irrelevantes para \(n\)
chico medido a mano.

| | tiempo | memoria | exacto |
|---|---|---|---|
| `a_independiente` | \(O(m^2)\) | \(O(m^2)\) | conserva SAT |
| `independiente_max` | \(O(\alpha^N N^2)\) | \(O(N)\) | \(\alpha(G)\) |
| composición | \(O(\alpha^{3m} m^2)\) | \(O(m^2)\) | 3-SAT |
| fuerza bruta 3-SAT | \(O(m 2^n)\) | \(O(n)\) | 3-SAT |
| 3-SAT / independiente | NP-completo | — | decisión |

`ejercicio-09.py` comprueba `independiente_max` contra fuerza bruta en
grafos de hasta 10 vértices, que las llamadas no pasan \(C(N)\), y que
la reducción coincide con \(2^n\) en 60 fórmulas.
