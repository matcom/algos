# Pregunta 7: 

Intenta reducir 3-SAT a 2-SAT con la idea de la §10, partiendo $(a \lor b \lor c)$ en cláusulas de dos literales con variables nuevas. Muestra dónde se rompe la demostración del teorema 4 y explica por qué no deberías esperar arreglarlo.

---

**El intento.** La §10 reemplaza cada cláusula larga por una cadena de cláusulas de 3 literales con variables nuevas. La demostración del Teorema 4 descansa en una propiedad **local**: para cada asignación de las variables originales, la cláusula es verdadera si y solo si la asignación se extiende a las variables nuevas de modo que toda la cadena sea verdadera. La idea sería hacer lo mismo con cláusulas de 2 literales, y así reducir 3-SAT a 2-SAT.

## Dónde se rompe la demostración del Teorema 4

La cadena de la §10 para $(c_1 \lor \cdots \lor c_m)$ es $(c_1 \lor c_2 \lor y_1)\,(\lnot y_1 \lor c_3 \lor y_2) \cdots (\lnot y_{m-3} \lor c_{m-1} \lor c_m)$. Cada cláusula intermedia tiene que contener tres cosas a la vez:

1. $\lnot y_{j-1}$, que la conecta con la anterior: es lo que, en la dirección "si la cláusula es falsa, no hay extensión", propaga $y_1 = 1 \Rightarrow y_2 = 1 \Rightarrow \cdots$ hasta la contradicción final;
2. un literal original $c_j$, que es el que la hace verdadera cuando $c_j$ es el literal verdadero, en la dirección "si la cláusula es verdadera, se extiende";
3. $y_j$, que la conecta con la siguiente.

Con dos literales hay que sacrificar uno.

- *Sin el literal original*, la dirección (⇒) falla: si $c_j$ es el único literal verdadero, nada lo usa y no hay extensión.
- *Sin un eslabón*, la cadena se corta y la dirección (⇐) falla: con todos los literales originales falsos, la propagación no llega al final, y aparece una extensión falsa.

Los intentos naturales fallan exactamente así. Las asignaciones de $abc$ en que "hay extensión" difiere de "$(a \lor b \lor c)$ es verdadera" son:

| intento (con $y$, $z$ nuevas) | difiere en $abc =$ |
|---|---|
| $(a \lor y)(\lnot y \lor b)(\lnot y \lor c)$ | 010, 001 |
| $(a \lor y)(\lnot y \lor b)(b \lor c)$ | 100, 001 |
| $(a \lor y)(\lnot y \lor z)(\lnot z \lor b)(\lnot z \lor c)$ | 010, 001 |
| $(a \lor b)(b \lor c)(a \lor c)$ | 100, 010, 001 |
| $(a \lor y)(b \lor \lnot y)(c \lor y)$ | 100, 001 |

Todos fallan en asignaciones con **un solo** literal verdadero, y no por mala suerte: ninguna construcción local con cláusulas de dos literales puede funcionar.

## Ningún arreglo local funciona

**Lema 1 (mayoría).** Sea $\operatorname{maj}(u, v, w)$ la asignación que da a cada variable el valor que tiene en al menos dos de $u, v, w$. Si $u$, $v$ y $w$ satisfacen una 2-FNC $\psi$, entonces $\operatorname{maj}(u, v, w)$ también la satisface.

*Demostración.* Basta para una cláusula $(\ell_1 \lor \ell_2)$, porque una conjunción de condiciones cerradas bajo $\operatorname{maj}$ es cerrada bajo $\operatorname{maj}$. Cada una de las tres asignaciones hace verdadero $\ell_1$ o $\ell_2$, así que, por palomar, uno de los dos literales, digamos $\ell_1$, es verdadero en al menos dos de ellas. Entonces la mayoría de los valores de la variable de $\ell_1$ es el que hace verdadero $\ell_1$, y $\operatorname{maj}(u, v, w)$ satisface la cláusula. Una cláusula de un literal es el caso $\ell_1 = \ell_2$. $\square$

**Lema 2 (proyección).** Si $\psi(a, b, c, \vec y)$ es una 2-FNC, el conjunto $P = \{(a, b, c) : \exists \vec y\ \psi\}$ es cerrado bajo $\operatorname{maj}$.

*Demostración.* Si $u, v, w \in P$, con extensiones $u', v', w'$ que satisfacen $\psi$, por el Lema 1, $\operatorname{maj}(u', v', w')$ satisface $\psi$. Sus primeras tres coordenadas son $\operatorname{maj}(u, v, w)$, que por lo tanto está en $P$. $\square$

**Teorema.** No existe ninguna 2-FNC $\psi(a, b, c, \vec y)$, con cualquier cantidad de variables nuevas $\vec y$, tal que $(a \lor b \lor c)$ sea verdadera si y solo si $\exists \vec y\ \psi$.

*Demostración.* Los modelos $100$, $010$ y $001$ de $(a \lor b \lor c)$ tienen mayoría $000$, que no es modelo. Así que el conjunto de modelos no es cerrado bajo $\operatorname{maj}$, y por el Lema 2 no es la proyección de ninguna 2-FNC. $\blacksquare$

Esto es justo lo que necesitaría una versión de 2 literales del Teorema 4: la propiedad local para cada cláusula. Así que la idea de la §10 no se puede adaptar.

## Por qué no deberías esperar arreglarlo de ninguna forma

El Teorema descarta los gadgets **locales**. Una reducción cualquiera, global, de 3-SAT a 2-SAT tampoco es esperable: 2-SAT se resuelve en tiempo lineal (ejercicio 7 de la clase 1, con el grafo de implicaciones y componentes fuertemente conexas). Si 3-SAT $\le_p$ 2-SAT, por el Lema 1 del capítulo 16 tendríamos 3-SAT $\in$ P, y como 3-SAT es NP-completo, P = NP. El paso de 3 a 2 literales por cláusula es exactamente la frontera entre un problema NP-completo y uno en P.

**Comprobación.**

- El script calcula **todas** las relaciones sobre $(a, b, c)$ que son proyección de una 2-FNC con 0, 1 o 2 variables nuevas, cerrando por intersección los conjuntos de modelos de todas las cláusulas de 1 o 2 literales. En los tres casos son las mismas 166 relaciones, todas cerradas bajo la mayoría, y $(a \lor b \lor c)$ no está entre ellas.
- De las 256 relaciones sobre 3 variables, exactamente 166 son cerradas bajo la mayoría, así que las proyecciones son todas las cerradas.
- En 300 2-FNC al azar con 3 a 7 variables, los modelos son cerrados bajo la mayoría.

**Conclusión.** La demostración del Teorema 4 necesita que cada cláusula intermedia lleve un literal original y dos eslabones de la cadena, es decir, tres literales. Con dos, o se pierde el literal (y una asignación que cumple la cláusula no se extiende), o se corta la cadena (y una que no la cumple sí se extiende). Ningún arreglo local puede funcionar, porque las proyecciones de 2-FNC son cerradas bajo la mayoría y $(a \lor b \lor c)$ no lo es. Una reducción global tampoco es esperable: 2-SAT está en P, y 3-SAT $\le_p$ 2-SAT daría P = NP.

## Código

`extra 07/generate.py` prueba los intentos naturales, calcula por clausura todas las proyecciones de 2-FNC con hasta 2 variables nuevas y comprueba la propiedad de la mayoría. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_mayoria.png` (ningún arreglo local funciona).** Los tres modelos $100$, $010$ y $001$ de $(a \lor b \lor c)$ y su mayoría $000$, que no es modelo.

**`fig2_alcanzables.png` (comprobación).** De las 256 relaciones sobre $(a, b, c)$, las 166 cerradas bajo la mayoría, y las relaciones que se obtienen como proyección de 2-FNC con 0, 1 y 2 variables nuevas: siempre las mismas 166.
