# Pregunta 10: 

★ Demuestra que VERTEX-COVER sigue siendo NP-completo en grafos de grado máximo 3. Parte del ejercicio 6 del capítulo 17 (3-SAT con cada variable a lo sumo tres veces, con cláusulas de dos o tres literales) en la forma que da su pista, adapta la §2 a cláusulas de dos literales y cuenta el grado de cada vértice del grafo. ¿Qué pasaría con el grado si la fórmula solo cumpliera "cada variable a lo sumo tres veces", sin la forma de la pista?

---

**Notación.** Una fórmula $\psi$ tiene cláusulas $C_1, \dots, C_m$ de 2 o 3 literales. Para un literal $\ell$, $\#\ell$ es el número de veces que aparece en $\psi$. VERTEX-COVER-3 es VERTEX-COVER restringido a grafos de grado máximo 3. Está en NP, porque el cover es el certificado.

## La forma de partida

El ejercicio 6 del capítulo 17 transforma una fórmula $\varphi$ de 3-SAT en $\psi$, satisfacible si y solo si $\varphi$ lo es:

- cada variable $x$ con $k \ge 2$ apariciones se cambia por copias $x^{(1)}, \dots, x^{(k)}$, una por aparición;
- se agrega el ciclo $(\lnot x^{(1)} \lor x^{(2)})(\lnot x^{(2)} \lor x^{(3)}) \cdots (\lnot x^{(k)} \lor x^{(1)})$.

En $\psi$, cada variable es de uno de dos tipos:

- **Variable con una sola aparición**: aparece una vez, en una cláusula de 3.
- **Copia** $y = x^{(i)}$: aparece exactamente tres veces. Lo hace una vez en su cláusula original, de 3 literales y con algún signo $s$; una vez positiva en $(\lnot x^{(i-1)} \lor y)$; y una vez negativa en $(\lnot y \lor x^{(i+1)})$. Así que el literal con signo $s$ aparece **dos** veces (la original y una del ciclo), y el opuesto aparece **una** vez, en una cláusula de 2.

## El grafo de la §2 para cláusulas de dos literales

Se construye $G_\psi$:

- un vértice por aparición;
- las apariciones de una misma cláusula forman un **clique**: un triángulo si la cláusula tiene 3 literales, una arista si tiene 2;
- cada aparición de $\ell$ se une a cada aparición de $\lnot \ell$.

Se pide un independiente de tamaño $m$, o, lo que es lo mismo, un vertex cover de tamaño $|V| - m$: $S$ es independiente si y solo si $V \setminus S$ es un vertex cover.

**Lema 1.** $\psi$ es satisfacible si y solo si $G_\psi$ tiene un independiente de tamaño $m$.

*Demostración.* Es la del Teorema 1 del capítulo, que solo usa que cada cláusula es un clique.

(⇒) Con una asignación que satisface $\psi$, se elige en cada cláusula una aparición de un literal verdadero. Hay una por clique, y dos literales verdaderos nunca son opuestos, así que no hay aristas entre los elegidos.

(⇐) Un independiente toma a lo sumo un vértice por clique, así que uno de tamaño $m$ toma exactamente uno por cláusula. Nunca toma $\ell$ y $\lnot \ell$, porque están unidos. Haciendo verdadero cada literal elegido, y dando un valor cualquiera a las variables sin elegir, cada cláusula tiene un literal verdadero. $\square$

## El grado

Una aparición de $\ell$ en una cláusula de $c$ literales tiene $c - 1$ vecinos en su clique y $\#\lnot\ell$ vecinos de conflicto:

$$\deg = (c - 1) + \#\lnot \ell.$$

**Lema 2.** En la forma de la pista, $G_\psi$ tiene grado máximo 3.

*Demostración.* Se revisan todas las apariciones.

| aparición | $c$ | $\#\lnot\ell$ | grado |
|---|---|---|---|
| variable de una sola aparición | 3 | 0 | 2 |
| copia, en su cláusula original (signo $s$) | 3 | 1 | 3 |
| copia, en el ciclo con el signo $s$ | 2 | 1 | 2 |
| copia, en el ciclo con el signo opuesto | 2 | 2 | 3 |

En la segunda fila, el opuesto del literal original aparece una sola vez, en el ciclo. En la cuarta, el opuesto es el literal de signo $s$, que aparece dos veces. $\square$

**Teorema.** VERTEX-COVER-3 es NP-completo.

*Demostración.* 3-SAT $\le_p$ VERTEX-COVER-3 se obtiene componiendo tres pasos:

1. $\varphi \mapsto \psi$, con el ejercicio 6 del capítulo 17;
2. $\psi \mapsto (G_\psi, |V| - m)$;
3. el Lema 1 y la equivalencia entre independientes y covers dan las mismas respuestas.

$G_\psi$ tiene grado máximo 3 por el Lema 2. Cada paso es polinomial: $\psi$ tiene $O(|\varphi|)$ apariciones, y $G_\psi$ tiene una arista de conflicto por par de apariciones opuestas, que con grado $\le 3$ son $O(|\varphi|)$. Por la transitividad de $\le_p$ y la pertenencia a NP, el problema es NP-completo. $\blacksquare$

Como corolario, CONJUNTO-INDEPENDIENTE también es NP-completo en grado máximo 3, que es lo que usa el ejercicio 9.

## Sin la forma de la pista

Si $\psi$ solo cumple "cada variable aparece a lo sumo tres veces", un literal puede aparecer **una** vez en una cláusula de 3 y su opuesto **dos** veces. Entonces la aparición tiene grado $2 + 2 = 4$. Por ejemplo, en

$$(x_1 \lor x_2 \lor x_3)(\lnot x_1 \lor x_4 \lor x_5)(\lnot x_1 \lor x_6 \lor x_7),$$

la aparición de $x_1$ tiene dos vecinos en su triángulo y dos de conflicto, $\lnot x_1$ en las otras cláusulas: grado 4. Ese es el máximo posible, porque $\#\lnot\ell \le 2$ cuando la variable aparece a lo sumo tres veces, y $c - 1 \le 2$. El grafo tiene grado a lo sumo 4, no 3, y la reducción solo daría VERTEX-COVER en grado máximo 4.

La forma de la pista evita esto: el literal que está en la cláusula de 3, la original, tiene su opuesto **una sola** vez. Los literales cuyo opuesto aparece dos veces están siempre en cláusulas de 2. Con la forma de la pista, la misma fórmula del ejemplo da 6 cláusulas, 15 vértices y grado máximo 3.

**Comprobación.**

- Se tomaron 200 fórmulas 3-SAT con 3 o 4 variables (185 satisfacibles y 15 no) y se pasaron a la forma de la pista. Sus grafos tienen de 3 a 72 vértices, y el grado máximo es 3 en todos.
- La respuesta de 3-SAT coincide con "hay un vertex cover de tamaño $\le |V| - m$" en las 200 fórmulas, con el independiente máximo calculado por ramificación.
- Los grados por tipo de aparición son exactamente los de la tabla del Lema 2: 90 de la primera fila y 2 610 de cada una de las otras tres.
- Con 197 fórmulas que solo cumplen "a lo sumo tres veces", con cláusulas de 3, 186 tienen algún vértice de grado 4, y ninguna pasa de 4.

**Conclusión.** En el grafo de la §2, una aparición tiene grado (largo de su cláusula $- 1$) + (apariciones del literal opuesto). La forma de la pista pone cada literal cuyo opuesto aparece dos veces en una cláusula de 2, y cada literal de una cláusula de 3 con su opuesto una sola vez. Por eso el grado es a lo sumo 3, y VERTEX-COVER sigue siendo NP-completo en grado máximo 3. Con solo "cada variable a lo sumo tres veces", un literal en una cláusula de 3 cuyo opuesto aparece dos veces llega a grado 4.

## Código

`extra 10/generate.py` aplica la transformación del ejercicio 6 del capítulo 17, construye el grafo de la §2 con cláusulas de 2 y 3, cuenta los grados por tipo de aparición y compara la satisfacibilidad con el vertex cover mínimo. También genera fórmulas que solo cumplen "a lo sumo tres veces". La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_grados.png` (el grado y sin la forma de la pista).** La distribución de grados con la forma de la pista, que nunca pasa de 3, y sin ella, donde aparece el grado 4.

**`fig2_comprobacion.png` (el teorema).** Las 200 fórmulas, satisfacibles e insatisfacibles, con 0 fallos de la reducción.
