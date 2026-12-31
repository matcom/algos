# Pregunta 8: 

k-center, del capítulo 21, §8, tiene razón 2, y el makespan tiene un PTAS cuando se fija $m$. (a) Demuestra que k-center métrico, con $k$ parte de la entrada, no tiene PTAS si P ≠ NP. (b) Ahora fija $k$. Da un algoritmo **exacto** polinomial para cada $k$ fijo, y di su tiempo. (c) ¿Por qué fijar $m$ en el makespan no da un algoritmo exacto polinomial, si P ≠ NP? ¿Qué diferencia entre los dos problemas lo explica?

---

## (a) k-center métrico con $k$ en la entrada no tiene PTAS

**Teorema A.** Si P ≠ NP, k-center métrico, con $k$ parte de la entrada, no tiene PTAS.

**Demostración.** Supongamos que existe un PTAS. Llamado con el valor fijo $\varepsilon = 1/2$, corre en tiempo polinomial y devuelve centros de radio a lo sumo $(1 + 1/2)\,\mathrm{OPT} = (3/2)\,\mathrm{OPT}$. Es una $(2 - 1/2)$-aproximación polinomial de k-center métrico, que el teorema 7 del capítulo 21 excluye si P ≠ NP. $\blacksquare$

La brecha del teorema 7 es entre $\mathrm{OPT} = 1$ y $\mathrm{OPT} = 2$, como la de la coloración en el ejercicio 4 o la de empaquetamiento en el ejercicio 5: no excluye solo los esquemas, sino toda razón menor que 2. Por eso la fila de k-center de la figura 93 tiene el punto en "razón cte.", con la razón 2 del más lejano, y tachados exacto, FPTAS y PTAS.

`extra 08/generate.py` comprueba la reducción en 300 grafos chicos. Con la métrica de distancias 1 y 2, "$\mathrm{OPT} \le 1$" coincide con "hay un conjunto dominante de tamaño $\le k$" en los 300. En los grafos que sí lo tienen, el más lejano del capítulo devolvió radio 2, es decir razón 2, en 38: en esas entradas su razón 2 se alcanza.

## (b) Con $k$ fijo hay un algoritmo exacto polinomial

**Algoritmo.** Probar todos los conjuntos $C$ de $k$ puntos, calcular el radio $r(C) = \max_p \min_{c \in C} d(p, c)$ de cada uno, y devolver el de menor radio.

**Teorema B.** El algoritmo es exacto y corre en tiempo $O\bigl(\binom{n}{k}\, n k\bigr) = O(k\, n^{k+1})$. Para cada $k$ fijo es polinomial, de grado $k + 1$.

**Demostración.** *Exacto:* las soluciones de k-center son exactamente los conjuntos de $k$ centros, y una vez fijados los centros, cada punto va a su centro más cercano, así que el radio queda determinado. El algoritmo evalúa todas las soluciones y se queda con la mejor. *Tiempo:* hay $\binom{n}{k} \le n^k$ conjuntos, y evaluar cada uno cuesta $O(nk)$, $k$ distancias por punto. $\blacksquare$

No usa la desigualdad triangular, así que vale para cualquier distancia. Y el tiempo no depende de los valores de las distancias, solo se comparan. Es el oráculo `radio_optimo` del capítulo 21, y verlo como algoritmo exacto para $k$ fijo es la observación del ejercicio.

En el experimento coincide con `radio_optimo` en 100 instancias del plano. Las operaciones contadas, para $n$ de 20 a 80, crecen con pendientes log-log 2.00, 3.03 y 4.09 para $k = 1, 2, 3$: grado $k + 1$, como dice el teorema. El tiempo es polinomial para cada $k$, pero el grado crece con $k$: con $k$ libre no es polinomial, como el teorema A ya exigía.

## (c) Por qué fijar $m$ en el makespan no basta

**Teorema C.** Si P ≠ NP, el makespan con $m = 2$ fijo no tiene algoritmo exacto polinomial.

**Demostración.** Con $m = 2$, el makespan óptimo de $t_1, \dots, t_n$ vale $T/2$ si y solo si las duraciones se reparten en dos grupos de suma $T/2$, es decir, si la instancia de PARTICIÓN con esos números es "sí". En cualquier otro caso, alguna máquina carga más de $T/2$. Un algoritmo exacto polinomial para $m = 2$ decidiría PARTICIÓN, que es NP-completo (capítulo 21, §5). $\blacksquare$

El experimento lo comprueba en 200 instancias: "hay partición" coincide con "el makespan óptimo con $m = 2$ es $T/2$" en las 200.

**La diferencia entre los dos problemas.** En los dos se fija un parámetro que "cuenta" algo, $k$ centros o $m$ máquinas, pero lo que queda por decidir es muy distinto.

- **k-center: la dificultad está en la elección combinatoria, y fijar $k$ la acota.** Una solución se describe con $k$ índices, y todo lo demás, a qué centro va cada punto, se deduce de ellos. Con $k$ fijo hay $\binom{n}{k} = O(n^k)$ soluciones, y se pueden probar todas. Los números no importan: solo se comparan distancias, y se podrían cambiar por su posición en el orden, de 1 a $n^2$, sin cambiar el problema. Por eso k-center es fuertemente NP-duro con $k$ libre, porque el teorema 7 usa distancias 1 y 2, y polinomial con $k$ fijo.
- **Makespan: la dificultad está en los números, y fijar $m$ no los acota.** Aun con $m = 2$, una solución es una asignación de **cada una** de las $n$ tareas, y hay $2^{n-1}$ asignaciones esencialmente distintas. Ninguna parte pequeña de la solución determina el resto. Lo que hace difícil a PARTICIÓN son los números grandes: con $m$ fijo existe la tabla de cargas, pseudopolinomial, de §8 del capítulo y del ejercicio 6, y por eso el problema con $m$ fijo es NP-duro solo **débilmente**, y tiene FPTAS. Con números polinomiales, la tabla sí es polinomial.

Contar soluciones candidatas da la intuición, $n^k$ contra $m^n$, pero no la demostración: hay problemas en P con exponencialmente muchas soluciones. Lo que la demuestra es la reducción desde PARTICIÓN del teorema C.

En una frase: fijar $k$ elimina la explosión combinatoria de k-center, que era toda su dificultad. Fijar $m$ elimina la parte combinatoria del makespan que dependía de $m$, pero deja la dificultad aritmética de los números, que es la de PARTICIÓN. Fijar $m$ da un esquema, el FPTAS, y no un algoritmo exacto.

**Conclusión.** (a) Un PTAS con $\varepsilon = 1/2$ sería una $3/2$-aproximación, contra el teorema 7 del capítulo 21, así que no hay PTAS para k-center métrico si P ≠ NP. (b) Con $k$ fijo, probar los $\binom{n}{k}$ conjuntos de centros es exacto en $O(k\,n^{k+1})$. (c) El makespan con $m = 2$ ya es PARTICIÓN, que es NP-completo, así que fijar $m$ no da exactitud polinomial. La diferencia es que en k-center la dificultad es la elección de $k$ objetos, que fijar $k$ acota, y en el makespan son los números, que fijar $m$ no toca. El experimento respalda las demostraciones, pero no las sustituye.

## Código

**`fig1_k_fijo_vs_m_fijo.png` (k fijo contra m fijo).** A la izquierda, las operaciones de k-center exacto contra $n$ para $k = 1, 2, 3$, con pendientes $k + 1$. A la derecha, las soluciones candidatas $\binom{n}{3}$ de k-center con $k = 3$ contra las $2^{n-1}$ asignaciones de makespan con $m = 2$.
