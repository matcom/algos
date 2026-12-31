# Pregunta 8: 

Una facultad tiene que poner los exámenes finales en 3 franjas horarias, y dos asignaturas con un estudiante en común no pueden ir en la misma franja. Modela el problema como coloración de un grafo. Un colega dice que, como 3-COLORACIÓN es NP-completo, decidir si los exámenes caben en 3 franjas es difícil. ¿Qué reducción hace falta para afirmarlo, en qué dirección, y existe?

---

## El modelo

EXÁMENES es el problema: dadas las asignaturas, la matrícula (qué asignaturas cursa cada estudiante) y 3 franjas, ¿se pueden poner los exámenes sin que un estudiante tenga dos en la misma franja?

- Un **vértice** por asignatura.
- Una **arista** entre dos asignaturas si algún estudiante cursa las dos. Es el **grafo de conflictos**.
- Las **franjas** son los colores.

Un horario válido es exactamente un 3-coloreo del grafo de conflictos. Las asignaturas en la misma franja no pueden compartir un estudiante, es decir, no pueden ser adyacentes. Construir el grafo toma tiempo $O(\sum_e |A_e|^2)$, donde $A_e$ son las asignaturas del estudiante $e$.

**Ejemplo.** Hay 6 asignaturas y 7 estudiantes, uno de ellos con tres asignaturas (Análisis, Física y Lógica). El grafo tiene 9 conflictos y se colorea con 3 franjas: Física y Datos en la 1, Álgebra y Lógica en la 2, y Análisis y Programación en la 3. Si se agrega un estudiante que cursa Álgebra, Análisis, Física y Lógica, esas cuatro forman un clique de 4 vértices, y 3 franjas ya no alcanzan.

## Qué reducción hace falta, y en qué dirección

El modelo es una reducción **EXÁMENES $\le_p$ 3-COLORACIÓN**: lleva cada instancia de exámenes a una de coloración con la misma respuesta. Esa dirección dice que EXÁMENES **no es más difícil** que 3-COLORACIÓN, porque un algoritmo para colorear resuelve los exámenes. No dice nada de que sea difícil. También 2-COLORACIÓN, que está en P, se reduce a 3-COLORACIÓN.

El argumento del colega usa la dirección equivocada. Para que EXÁMENES herede la dificultad hace falta

$$\text{3-COLORACIÓN} \ \le_p\ \text{EXÁMENES}:$$

transformar **cualquier** grafo en una matrícula cuya respuesta sea la misma. Así, un algoritmo rápido para los exámenes daría uno rápido para 3-COLORACIÓN, y entonces P = NP.

## La reducción existe

Dado un grafo $G = (V, E)$:

- se crea una asignatura por vértice;
- se crea un estudiante por arista $uv$, matriculado exactamente en $u$ y en $v$.

La matrícula tiene $n$ asignaturas, $m$ estudiantes y $2m$ inscripciones, y se escribe en tiempo lineal.

**Teorema.** El grafo de conflictos de esta matrícula es $G$. Por lo tanto, los exámenes caben en 3 franjas si y solo si $G$ es 3-coloreable, y 3-COLORACIÓN $\le_p$ EXÁMENES.

*Demostración.* Dos asignaturas $u$ y $v$ comparten un estudiante si y solo si hay un estudiante matriculado en las dos. Cada estudiante cursa exactamente los dos extremos de su arista, así que eso pasa si y solo si $uv \in E$. El grafo de conflictos tiene entonces las mismas aristas que $G$, y los horarios en 3 franjas son exactamente los 3-coloreos de $G$, en las dos direcciones. $\blacksquare$

EXÁMENES está en NP, porque el horario es el certificado. Con la reducción, es NP-completo. **El colega tiene razón en la conclusión, pero no por su argumento:** la razón es que todo grafo es el grafo de conflictos de alguna matrícula, con estudiantes de dos asignaturas.

**Una advertencia.** "NP-completo" habla del peor caso sobre todas las matrículas posibles. La matrícula de una facultad concreta puede ser pequeña, o tener una estructura que la haga fácil. Por ejemplo, si su grafo de conflictos es bipartito, alcanzan 2 franjas. La reducción solo dice que no se espera un algoritmo polinomial que sirva para **todas** las matrículas.

**Comprobación.** Se tomaron 300 grafos al azar, de los cuales 237 son 3-coloreables. Para cada uno se construyó la matrícula y su grafo de conflictos.

- El grafo de conflictos es exactamente $G$ en los 300.
- Las respuestas con 3 franjas coinciden en los 300.

**Conclusión.** Los exámenes se modelan como 3-coloración del grafo de conflictos. Eso es EXÁMENES $\le_p$ 3-COLORACIÓN, y solo dice que no son más difíciles. Para afirmar que son difíciles hace falta 3-COLORACIÓN $\le_p$ EXÁMENES. Esa reducción existe: un estudiante por arista, matriculado en sus dos extremos, da una matrícula cuyo grafo de conflictos es el grafo de partida. EXÁMENES con 3 franjas es NP-completo en general, aunque la instancia de una facultad concreta pueda ser fácil.

## Código

`extra 08/generate.py` construye el grafo de conflictos de una matrícula y la matrícula de un grafo, comprueba que la ida y vuelta devuelve el mismo grafo y que las respuestas coinciden. También colorea el ejemplo. La salida está en `salida.txt`. La comprobación respalda el razonamiento, pero no lo sustituye.

**`fig1_modelo.png` (el modelo).** La matrícula del ejemplo, con los estudiantes a la izquierda y las asignaturas a la derecha, y su grafo de conflictos coloreado con 3 franjas.

**`fig2_direccion.png` (qué reducción hace falta).** Las dos direcciones. En verde, 3-COLORACIÓN $\to$ EXÁMENES, la que pasa la dificultad y existe. En rojo, el modelo del colega, que solo acota por arriba.
