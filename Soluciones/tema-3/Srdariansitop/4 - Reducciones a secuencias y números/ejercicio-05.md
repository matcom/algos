# Pregunta 5: 

Demuestra que la reducción de la §8 es **parsimoniosa**: el número de subconjuntos que suman $T$ es igual al número de asignaciones que cumplen la fórmula. ¿Sigue siéndolo con dos holguras de 1 y meta 3?

---

**Notación.** $\varphi$ es una fórmula de 3-SAT con $n$ variables y $k$ cláusulas, y $(N, T)$ es su instancia de la §8: los números $y_i, z_i$, las holguras $g_j = 1$ y $h_j = 2$ en la columna de $C_j$, y la meta $T$ con 1 en cada columna de variable y 4 en cada columna de cláusula, en base 10. $\mathrm{Mod}(\varphi)$ es el conjunto de asignaciones que cumplen $\varphi$, y $\mathrm{Sol}(N, T)$ el de subconjuntos de $N$ que suman $T$. Para una asignación $\alpha$, $t_j(\alpha)$ es el número de literales verdaderos de $C_j$.

## La reducción es parsimoniosa

**Lema 1.** Para cada $t \in \{1, 2, 3\}$ hay exactamente una forma de elegir un subconjunto de $\{g_j, h_j\}$ que sume $4 - t$. Para $t = 0$ no hay ninguna.

*Demostración.* Las sumas de los subconjuntos de $\{1, 2\}$ son $0, 1, 2, 3$, cada una de una sola forma: $\varnothing$, $\{1\}$, $\{2\}$ y $\{1, 2\}$. Hace falta $4 - t \in \{3, 2, 1\}$, que tiene una forma cada uno. $4 - 0 = 4$ no está entre las sumas posibles. $\square$

**Teorema 2.** $|\mathrm{Sol}(N, T)| = |\mathrm{Mod}(\varphi)|$.

*Demostración.* Se define $\Phi : \mathrm{Mod}(\varphi) \to \mathrm{Sol}(N, T)$. A cada $\alpha$ le corresponden $y_i$ si $\alpha(x_i)$ es verdadera, $z_i$ si es falsa, y, para cada cláusula, las holguras únicas del Lema 1 que suman $4 - t_j(\alpha)$. Como $\alpha$ cumple $\varphi$, $t_j(\alpha) \ge 1$ y esas holguras existen. Columna por columna, la suma es 1 en cada variable y $t_j + (4 - t_j) = 4$ en cada cláusula, sin acarreos. Así que $\Phi(\alpha)$ suma $T$.

- *$\Phi$ es inyectiva.* Si $\alpha \ne \alpha'$, difieren en alguna $x_i$, y entonces $\Phi(\alpha)$ contiene $y_i$ y $\Phi(\alpha')$ contiene $z_i$, o al revés.
- *$\Phi$ es sobreyectiva.* Sea $S$ un subconjunto que suma $T$. Como en el teorema 5, no hay acarreos, así que cada columna suma exactamente su dígito de $T$.
  - La columna de $x_i$ suma 1, así que $S$ contiene exactamente uno de $y_i, z_i$. Eso define una asignación $\alpha$.
  - La columna de $C_j$ suma 4: los literales verdaderos aportan $t_j(\alpha)$ y las holguras de $S$ aportan $4 - t_j(\alpha)$. Por el Lema 1, $t_j(\alpha) \ge 1$, así que $\alpha$ cumple $\varphi$, y las holguras de $S$ en la columna $j$ son las únicas posibles, las de $\Phi(\alpha)$.

  Así que $S = \Phi(\alpha)$.

$\Phi$ es una biyección. $\blacksquare$

Una reducción parsimoniosa conserva el número de soluciones, no solo su existencia. Por eso esta misma construcción reduce también la versión de **contar** (#3-SAT a #SUMA-DE-SUBCONJUNTOS). El ejercicio 3 lo ilustra: 10 asignaciones y 10 subconjuntos.

## Con dos holguras de 1 y meta 3

Ahora la cláusula $j$ tiene holguras $g_j = g'_j = 1$, y la meta de su columna es 3. Hace falta completar $3 - t_j$ con un subconjunto de $\{1, 1\}$:

| $t_j$ | falta | formas |
|---|---|---|
| 0 | 3 | ninguna, porque las holguras suman a lo sumo 2 |
| 1 | 2 | 1: $\{g_j, g'_j\}$ |
| 2 | 1 | **2**: $\{g_j\}$ o $\{g'_j\}$ |
| 3 | 0 | 1: $\varnothing$ |

**La reducción sigue siendo correcta**, porque una cláusula sin literales verdaderos sigue sin poder completarse. El argumento del Teorema 2 vale igual, salvo la unicidad del Lema 1. **Pero no es parsimoniosa:**

$$|\mathrm{Sol}(N, T)| = \sum_{\alpha \in \mathrm{Mod}(\varphi)} 2^{\#\{j \,:\, t_j(\alpha) = 2\}},$$

porque cada cláusula con exactamente dos literales verdaderos admite dos elecciones de holgura, de forma independiente. Los conteos coinciden solo si ninguna asignación que cumple tiene una cláusula con dos literales verdaderos.

**Ejemplo.** $(x_1 \lor x_2 \lor x_3)$ tiene 7 asignaciones que la cumplen, y 3 de ellas tienen exactamente dos literales verdaderos. Con $\{1, 2\}$ y meta 4 hay 7 subconjuntos. Con $\{1, 1\}$ y meta 3 hay $3 \cdot 2 + 4 \cdot 1 = 10$.

**Comprobación.** Se tomaron 300 fórmulas al azar, de las cuales 60 son insatisfacibles. Los subconjuntos se contaron partiendo los números en dos mitades.

- Con $\{1, 2\}$ y meta 4, el número de subconjuntos es igual al de asignaciones en todas.
- Con $\{1, 1\}$ y meta 3:
  - difiere en 240, que son todas las satisfacibles;
  - coincide con $\sum_\alpha 2^{\#\{j : t_j = 2\}}$ en todas;
  - la respuesta sí/no coincide con la satisfacibilidad en todas.

**Conclusión.** Con holguras 1 y 2 y meta 4, cada déficit $4 - t \in \{1, 2, 3\}$ se completa de una sola forma. Así, cada asignación que cumple da exactamente un subconjunto que suma $T$, y cada subconjunto viene de una asignación: la reducción es parsimoniosa. Con dos holguras de 1 y meta 3, la reducción sigue siendo correcta, pero una cláusula con dos literales verdaderos se completa de dos formas, y el número de subconjuntos es $\sum_\alpha 2^{(\text{cláusulas con dos literales verdaderos})}$, que en general es mayor que el de asignaciones.

## Código

`extra 05/generate.py` cuenta las formas de completar cada $t$, construye las dos variantes de la reducción, y compara en fórmulas al azar el número de subconjuntos que suman $T$ con el de asignaciones y con la fórmula de la suma. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_conteos.png` (la reducción es parsimoniosa, y con dos holguras de 1 no lo es).** Subconjuntos contra asignaciones en las 300 fórmulas para las dos variantes: con $\{1, 2\}$ todos los puntos están en la diagonal, y con $\{1, 1\}$ quedan por encima.

**`fig2_holguras.png` (con dos holguras de 1 y meta 3).** Cuántas formas hay de completar una cláusula según sus literales verdaderos, con el 2 de $\{1, 1\}$ en $t = 2$.
