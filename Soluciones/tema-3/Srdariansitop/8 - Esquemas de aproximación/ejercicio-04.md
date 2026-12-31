# Pregunta 4: 

Usa el corolario 6 para demostrar que, si P ≠ NP, ni el clique máximo ni la coloración con el menor número de colores tienen FPTAS. Después demuestra algo más fuerte para la coloración, usando que 3-coloración es NP-completa (capítulo 18): si P ≠ NP, no hay algoritmo polinomial de razón menor que $4/3$, y por tanto tampoco PTAS.

---

## Clique y coloración no tienen FPTAS

El corolario 6 pide tres cosas: que el problema sea fuertemente NP-duro, que su objetivo sea entero y que el óptimo esté acotado por un polinomio en $|I|$ y $\mathrm{Max}(I)$.

**Teorema A.** Si P ≠ NP, ni el clique máximo ni la coloración mínima tienen FPTAS.

**Demostración.** Revisamos las tres hipótesis.

1. **Fuertemente NP-duros.** Las dos versiones de decisión ("¿hay un clique de tamaño $\ge k$?" y "¿se colorea con $\le k$ colores?") son NP-completas; para la coloración basta 3-coloración, del capítulo 18. Cada versión de optimización es al menos tan difícil como su decisión: con el óptimo se contesta comparando con $k$. Los únicos números de la entrada son índices de vértices y el entero $k$, que se puede suponer $\le n$, porque si $k > n$ la respuesta es trivial. Así que $\mathrm{Max}(I) \le |I|$ en **todas** las entradas: la restricción "números polinomiales" no excluye nada, y el problema restringido es el problema entero, que es NP-duro. Es el caso "problema sin números" del capítulo, como vertex cover.
2. **Objetivo entero.** El tamaño de un clique y el número de colores son enteros.
3. **Óptimo acotado.** $\omega(G) \le n$ y $\chi(G) \le n$, porque un color por vértice siempre sirve. Así que $\mathrm{OPT} \le n \le |I|$.

El corolario 6 concluye que ninguno de los dos tiene FPTAS si P ≠ NP.

Directamente, por el teorema 5: un FPTAS llamado con $\varepsilon = 1/(n+1)$ devolvería el óptimo exacto en tiempo polinomial en $n$ y en $n + 1$, y resolvería un problema NP-duro. $\blacksquare$

El corolario 6 deja abierta la posibilidad de un PTAS. Para la coloración se puede cerrar con un argumento de brecha.

## Coloración: no hay razón menor que $4/3$

**Teorema B.** Si P ≠ NP, no existe un algoritmo polinomial $A$ para la coloración con razón $\rho < 4/3$, es decir, que siempre dé una coloración válida con $A(G) \le \rho\,\chi(G)$ colores.

**Demostración.** Supongamos que $A$ existe, con $\rho < 4/3$. Construimos un decisor de 3-coloración: dado $G$, ejecuta $A(G)$ y responde "sí" si y solo si $A(G) \le 3$.

- *Si $\chi(G) \le 3$:* $A(G) \le \rho\,\chi(G) \le 3\rho < 4$, y como $A(G)$ es entero, $A(G) \le 3$. El decisor dice "sí".
- *Si $\chi(G) \ge 4$:* toda coloración válida usa al menos $\chi(G) \ge 4$ colores, así que $A(G) \ge 4$. El decisor dice "no".

El decisor es correcto y corre en tiempo polinomial, porque $A$ lo hace. Como 3-coloración es NP-completa, eso implica P = NP, una contradicción. $\blacksquare$

**Corolario C.** Si P ≠ NP, la coloración no tiene PTAS.

**Demostración.** Un PTAS llamado con el valor fijo $\varepsilon = 1/4$ sería un algoritmo polinomial de razón $1 + 1/4 = 5/4 < 4/3$, que el teorema B excluye. $\square$

**Dónde está la fuerza.** El argumento usa que los valores del óptimo son enteros pequeños. Entre "3" y "4" hay un salto relativo de $4/3$, y ninguna razón menor puede confundir los dos casos. El corolario 6 es más débil porque solo usa que el óptimo es polinomial, lo que le basta para excluir un FPTAS. El teorema B mira el valor concreto en el que se esconde la dificultad, $\chi = 3$, y por eso excluye también el PTAS. El mismo argumento no sirve para clique, porque decidir si $\omega \ge 3$ es fácil: la dificultad de clique está en valores de $k$ que crecen con $n$, y para clique se conocen imposibilidades más fuertes con otras técnicas, que el capítulo no trata.

## Comprobación en grafos chicos

`extra 04/generate.py` calcula $\chi$ por vuelta atrás y $\omega$ por fuerza bruta:

- En 300 grafos aleatorios de 3 a 9 vértices, siempre $1 \le \omega \le \chi \le n$. Las frecuencias de $\chi$ fueron $\{1{:}\ 11,\ 2{:}\ 98,\ 3{:}\ 115,\ 4{:}\ 53,\ 5{:}\ 21,\ 6{:}\ 2\}$.
- **La brecha.** Se simula el peor algoritmo que la razón permite, el que devuelve $\lfloor \rho\,\chi \rfloor$ colores. Con $\rho = 13/10$ y con $\rho = 133/100$, la prueba "$A(G) \le 3$" coincide con "$\chi \le 3$" en los 300 grafos. Con $\rho = 4/3$ coincide solo en 176, porque $\lfloor 4/3 \cdot 3 \rfloor = 4$ y los grafos con $\chi = 3$ se confunden con los de $\chi = 4$. La cota $4/3$ es exactamente el borde del argumento.
- **Un algoritmo real.** First-fit en orden aleatorio, sobre 300 grafos con una 3-coloración plantada, usó 4 colores o más en 75 de ellos, con peor razón $5/3$. Sus malos casos son justo los que el teorema dice que nadie puede evitar en tiempo polinomial.

**Conclusión.** Clique y coloración no tienen números grandes: $\mathrm{Max}(I) \le |I|$ y $\mathrm{OPT} \le n$. Son fuertemente NP-duros con objetivo entero acotado, y el corolario 6 les quita el FPTAS. Para la coloración, la brecha entre $\chi = 3$ y $\chi \ge 4$ convierte cualquier algoritmo de razón $< 4/3$ en un decisor de 3-coloración, así que no hay tal algoritmo si P ≠ NP. En particular no hay PTAS: bastaría $\varepsilon = 1/4$. Los cálculos en grafos chicos ilustran el argumento, pero no lo sustituyen.

## Código

**`fig1_brecha.png` (la brecha).** A la izquierda, la rueda par $W_4$, con $\chi = 3$, y la rueda impar $W_5$, con $\chi = 4$ aunque su clique máximo es 3, con coloraciones óptimas. A la derecha, el intervalo de salidas que una razón $\rho$ permite cuando $\chi = 3$: con $\rho < 4/3$ no llega a 4, y los dos casos quedan separados.
