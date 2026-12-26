# Pregunta 1: 

En la ronda de Freivalds, sortea cada $r_j$ uniforme e independiente en $\{0, 1, \dots, q-1\}$ en lugar de $\{0, 1\}$. Demuestra que si $AB \ne C$ la ronda dice "sí" con probabilidad a lo sumo $1/q$, y da, para cada $q$, una matriz $D = AB - C$ con la que la probabilidad es exactamente $1/q$. ¿Qué cambia si todas las cuentas se hacen módulo un primo $p \ge q$, y qué hay que suponer entonces sobre las entradas de $D$?

---

## La cota $1/q$

La ronda sortea $r = (r_1, \dots, r_n)$ con cada $r_j$ uniforme en $\{0, 1, \dots, q - 1\}$, independientes, y dice "sí" si $A(Br) = Cr$. Con $D = AB - C$, la ronda dice "sí" si y solo si $Dr = 0$, por la asociatividad del producto, como en la §4.

**Teorema.** Si $AB = C$, la ronda dice "sí" siempre. Si $AB \ne C$, dice "sí" con probabilidad a lo sumo $1/q$.

*Demostración.*

1. *Si $AB = C$*, entonces $A(Br) = (AB)r = Cr$ para todo $r$.
2. *Si $AB \ne C$*, $D \ne 0$: elegimos una entrada $d_{ij} \ne 0$ y miramos la componente $i$,
   $$(Dr)_i = d_{ij}\, r_j + S, \qquad S = \sum_{l \ne j} d_{il}\, r_l.$$
3. *Decisiones diferidas.* $S$ depende solo de las $r_l$ con $l \ne j$, y $r_j$ es independiente de ellas. Fijemos un valor cualquiera de esas $n - 1$ coordenadas; eso fija $S$.
4. Con $S$ fijo, $(Dr)_i = 0$ pide $r_j = -S/d_{ij}$, que es **un solo número**. Entre los $q$ valores posibles de $r_j$, a lo sumo uno lo cumple (ninguno si $-S/d_{ij}$ no es un entero entre 0 y $q - 1$). Como $r_j$ es uniforme, $\Pr[(Dr)_i = 0 \mid \text{las otras coordenadas}] \le 1/q$.
5. Promediando sobre los valores de las otras coordenadas, $\Pr[(Dr)_i = 0] \le 1/q$. Y como $Dr = 0$ exige $(Dr)_i = 0$, $\Pr[Dr = 0] \le 1/q$. $\blacksquare$

Es la demostración de la §4 sin cambios; lo único que usa del rango de $r_j$ es que tiene $q$ valores **distintos** y equiprobables, de los cuales una ecuación lineal en $r_j$ con coeficiente no nulo deja a lo sumo uno.

## Una matriz que alcanza $1/q$, para cada $q$

Sea $D$ la matriz con **una sola entrada no nula**, $d_{ij} = 1$, y ceros en todo lo demás (cualquier $n \ge 1$). Entonces $Dr$ tiene una sola componente posiblemente no nula, $(Dr)_i = r_j$, y
$$Dr = 0 \iff r_j = 0,$$
que pasa con probabilidad exactamente $1/q$. Para que sea un caso de Freivalds basta tomar cualquier $A$ y $B$ y $C = AB - D$: es una $C$ con una sola entrada equivocada en 1.

**Ejemplo con números.** Con $q = 7$ y $n = 2$, la fila $d = (1, 0)$ anula a $r$ en los 7 vectores $(0, r_2)$, de los 49: $7/49 = 1/7$. La fila $(2, -1)$ anula a los $r$ con $r_2 = 2r_1$, que en $\{0, \dots, 6\}^2$ son 4 de 49, menos que $1/7$: para $r_1 \ge 4$ el valor pedido para $r_2$ se sale del rango. La figura 2 muestra las dos grillas.

**Comprobación exacta.** El script enumera, con fracciones exactas, todas las $D \ne 0$ de $2 \times 2$ con entradas en $\{-2, \dots, 2\}$ para $q = 2, \dots, 7$, y todas las de $3 \times 3$ con entradas en $\{-1, 0, 1\}$ para $q = 2, 3$, contra todos los $q^n$ vectores $r$. En todos los casos el peor es **exactamente $1/q$**. Y para la $D$ de una sola entrada, la probabilidad es exactamente $1/q$ para $q = 2, \dots, 12$ y $n = 1, 2, 3$. En una simulación con $n = 30$ y una entrada mala, la fracción de 20 000 matrices que pasan una ronda sigue a $1/q$: 0.5046 con $q = 2$, 0.2511 con $q = 4$, …, 0.0150 con $q = 64$.

## Cuentas módulo un primo $p \ge q$

Las entradas de $Br$, $A(Br)$ y $Cr$ crecen con $q$; para que no crezcan, se puede hacer todo módulo un primo $p$ y decir "sí" si $A(Br) \equiv Cr \pmod p$, es decir, si $Dr \equiv 0 \pmod p$.

**Qué sigue igual.** Si **alguna** entrada de $D$ no es múltiplo de $p$, sea $d_{ij} \not\equiv 0$. En $\mathbb{Z}_p$, que es un cuerpo porque $p$ es primo, $d_{ij}$ tiene inverso, y $(Dr)_i \equiv 0$ pide $r_j \equiv -S \cdot d_{ij}^{-1} \pmod p$: **una sola clase de restos**. Como $q \le p$, los valores $0, 1, \dots, q - 1$ son restos distintos módulo $p$, y a lo sumo uno está en esa clase. El resto de la demostración es igual: la ronda dice "sí" con probabilidad a lo sumo $1/q$.

**Qué cambia.**

1. **Hay que suponer que $D$ no es cero módulo $p$**, es decir, que alguna entrada de $AB - C$ no es múltiplo de $p$. Si todas lo son, $Dr \equiv 0$ para todo $r$, y la ronda dice "sí" **siempre**, aunque $AB \ne C$. Por ejemplo, con $p = 5$ y $D = \begin{pmatrix} 5 & 0 \\ 0 & 10 \end{pmatrix}$, el script da probabilidad 1. La manera práctica de garantizarlo es acotar las entradas: si $|d_{ij}| < p$ para todo $i, j$, entonces $D \ne 0$ implica $D \not\equiv 0$. Con entradas de $A$, $B$ y $C$ en $[-M, M]$, $|d_{ij}| \le nM^2 + M$; con $n = 30$ y $M = 9$ eso es 2 439, y basta el primo 2 441.
2. **Hace falta $q \le p$.** Si $q > p$, varios valores de $r_j$ caen en la misma clase, y la cota se rompe: la probabilidad puede llegar a $\lceil q/p \rceil / q$. Con $p = 5$ y $D$ de $2 \times 2$, el peor caso exacto es $1/q$ para $q = 2, \dots, 5$, y $1/3$, $2/7$, $1/4$, $2/9$, $1/5$ para $q = 6, \dots, 10$, todos por encima de $1/q$ (figura 3).
3. **Lo que se gana**: cada número intermedio tiene $O(\log p)$ bits en lugar de crecer con $n$, $M$ y $q$.

**Conclusión.** Con $r_j$ uniforme en $\{0, \dots, q - 1\}$, las decisiones diferidas dan que, fijadas las demás coordenadas, a lo sumo uno de los $q$ valores de $r_j$ anula la componente elegida: la ronda dice "sí" con probabilidad a lo sumo $1/q$ si $AB \ne C$. La matriz con una sola entrada no nula alcanza exactamente $1/q$. Módulo un primo $p \ge q$ el argumento sigue en el cuerpo $\mathbb{Z}_p$, siempre que alguna entrada de $D$ no sea múltiplo de $p$, lo que se garantiza eligiendo $p$ mayor que el valor absoluto de cualquier entrada de $D$; con $q > p$ la cota falla.

## Código

`extra 01/generate.py` copia sin cambios `matriz`, `producto` y `por_vector` de la §3 y añade la ronda con $q$ valores, la probabilidad exacta por enumeración y la búsqueda del peor caso. La salida está en `salida.txt`.

**`fig1_medido_vs_1_sobre_q.png` (comprobación experimental).** La fracción de matrices con una entrada mala ($n = 30$) que pasan una ronda, para $q = 2, 4, \dots, 64$, contra $1/q$, en ejes logarítmicos. Respalda la demostración, pero no la sustituye.

**`fig2_un_valor_por_columna.png` (decisiones diferidas).** Con $q = 7$, la grilla de los 49 vectores $(r_1, r_2)$ para tres filas $d$, con los que cumplen $d \cdot r = 0$ en naranja. En las tres filas el coeficiente de $r_1$ no es nulo, así que en cada línea horizontal ($r_2$ fijo, que es "fijar las demás coordenadas") hay a lo sumo un punto naranja: a lo sumo 7 de 49. La fila $(1, 0)$ los alcanza.

**`fig3_modulo_p.png` (módulo $p$).** Con $p = 5$, el peor caso exacto sobre las $D$ de $2 \times 2$ que no son cero módulo 5, para $q = 2, \dots, 10$, contra $1/q$: coinciden hasta $q = p$ y se separan después. La línea en 1 es el caso $D = pE$.
