# Pregunta 3: 

[demostración] El algoritmo siguiente busca un conjunto independiente grande: calcula un vertex cover $C$ con `cubrimiento_emparejamiento` y devuelve $V - C$. (a) Demuestra que devuelve un conjunto independiente. (b) Da una familia de grafos, uno para cada $n$ par, donde devuelve el conjunto vacío y el máximo tiene $n/2$ vértices; concluye que no tiene razón constante. (c) Demuestra que si el cubrimiento mínimo de $G$ tiene a lo sumo $n/3$ vértices, el conjunto que devuelve tiene al menos la mitad de los vértices de uno máximo. (d) El teorema 6 del capítulo 16 usa la misma relación entre los dos problemas. Explica qué conserva esa reducción y qué no, y por qué eso no contradice que la reducción sea correcta. (16, 21)

---

Notación: $n = |V|$, $\tau$ es el tamaño de un vertex cover mínimo y $\alpha$ el de un conjunto independiente máximo. Por el lema 5 del capítulo 16, $S$ es independiente si y solo si $V - S$ es un cubrimiento, así que $\alpha = n - \tau$. El algoritmo calcula $C$ con `cubrimiento_emparejamiento`, que mete los dos extremos de un emparejamiento maximal $M$, y devuelve $V - C$.

## (a) Devuelve un conjunto independiente

**Lema A.** $V - C$ es independiente.

**Demostración.** Por el teorema 2 del capítulo 21, $C$ es un vertex cover: toda arista tiene un extremo en $C$. Aplicamos el lema 5 del capítulo 16 con $S = V - C$, que cumple $V - S = C$: como $V - S$ es un cubrimiento, $S$ es independiente. Directamente: si $u, v \in V - C$ fueran adyacentes, la arista $\{u, v\}$ no tendría extremos en $C$. $\square$

## (b) Una familia donde devuelve el vacío

**Familia.** Para $n$ par, sea $G_n$ el grafo de $n/2$ aristas disjuntas $\{0,1\}, \{2,3\}, \dots, \{n-2, n-1\}$, un emparejamiento perfecto.

- El algoritmo recorre las aristas, y cada una está descubierta cuando llega, porque no comparte extremos con las anteriores. Mete los dos extremos de todas: $C = V$, y devuelve $V - C = \emptyset$.
- El máximo tiene $n/2$ vértices: un extremo de cada arista es independiente, y no puede haber más, porque dos vértices de la misma arista son adyacentes. Equivalentemente, $\tau = n/2$, y $\alpha = n - n/2$.

El script lo comprueba para $n = 2, 4, 8, 16, 32$.

**No hay razón constante.** Para maximizar, una razón $c > 0$ pediría $|V - C| \ge c\,\alpha$ en todo grafo. En $G_n$, $0 \ge c \cdot n/2$ obliga a $c \le 0$. Ninguna constante positiva sirve. $\square$

## (c) Si $\tau \le n/3$, devuelve al menos la mitad del máximo

**Teorema B.** Si $\tau \le n/3$, entonces $|V - C| \ge \alpha/2$.

**Demostración.** Por el teorema 2 del capítulo 21, $|C| \le 2\tau$, así que $|V - C| = n - |C| \ge n - 2\tau$. Por el lema 5 del capítulo 16, $\alpha = n - \tau$. Basta ver que $n - 2\tau \ge (n - \tau)/2$, que equivale a $2n - 4\tau \ge n - \tau$, es decir, a $n \ge 3\tau$, que es la hipótesis. $\blacksquare$

En general, el mismo cálculo da

$$\frac{|V - C|}{\alpha} \ge \frac{n - 2\tau}{n - \tau},$$

que vale 1 cuando $\tau = 0$, $1/2$ cuando $\tau = n/3$, y 0 cuando $\tau = n/2$, que es el caso de la familia de (b).

**La cota es justa.** Con $n = 9$ y aristas $\{0,1\}, \{2,3\}, \{4,5\}, \{0,2\}$ (los vértices 6, 7 y 8 aislados), se tiene $\tau = 3 = n/3$. El algoritmo mete $\{0,1,2,3,4,5\}$ y devuelve los 3 aislados, mientras que $\alpha = 6$: exactamente la mitad.

**Experimento.** En 600 grafos al azar, con $n$ de 4 a 12, $V - C$ siempre fue independiente. En los 300 con $\tau \le n/3$, la razón nunca bajó de $1/2$. En `fig1_razon_vs_tau.png`, muchos grafos caen justo sobre la curva $(n - 2\tau)/(n - \tau)$: es cuando el algoritmo paga exactamente $2\tau$, porque el emparejamiento maximal que encuentra tiene $\tau$ aristas.

## (d) Qué conserva la reducción del teorema 6

El teorema 6 del capítulo 16 reduce CONJUNTO-INDEPENDIENTE a VERTEX-COVER con $(G, k) \mapsto (G, n - k)$, usando exactamente la relación $\alpha = n - \tau$ de este algoritmo.

**Lo que conserva:**

- las **respuestas** sí/no: $G$ tiene un independiente de tamaño $\ge k$ si y solo si tiene un cubrimiento de tamaño $\le n - k$;
- las **soluciones**, por complemento;
- los **óptimos**: $\alpha = n - \tau$.

Por eso transporta algoritmos **exactos**: un algoritmo exacto para uno da un algoritmo exacto para el otro.

**Lo que no conserva: la razón de aproximación.** El complemento convierte un error **aditivo** en el mismo error aditivo. Si el cubrimiento tiene $|C| = \tau + e$, el independiente tiene $|V - C| = \alpha - e$. Pero la razón es **relativa**, y cada problema divide por su propio óptimo:

$$\frac{|C|}{\tau} = 1 + \frac{e}{\tau} \le 2 \qquad\text{pero}\qquad \frac{|V - C|}{\alpha} = 1 - \frac{e}{n - \tau}.$$

El error $e$ puede llegar a $\tau$. Dividido por $\tau$ eso es a lo sumo 1, y da la razón 2 del cubrimiento; dividido por $\alpha = n - \tau$ puede ser 1 entero cuando $\tau = \alpha$, y entonces el independiente pierde todo. En la familia de (b), $e = \tau = n/2 = \alpha$, y la razón del independiente es 0.

**Por qué eso no contradice que la reducción sea correcta.** Una reducción polinomial, según la definición del capítulo 16, §5, solo promete que la respuesta de la instancia nueva es la misma que la de la original. Es una afirmación sobre preguntas de sí/no, y la reducción la cumple. No promete nada sobre soluciones **aproximadas**, que no son respuestas de sí/no: un cubrimiento a un factor 2 del óptimo no es la respuesta a ninguna pregunta de la forma "¿hay uno de tamaño $\le k$?". Para transportar razones hacen falta reducciones con más estructura, que acoten cómo cambia el error relativo. La del teorema 6 no lo hace, y este ejercicio muestra que no puede: vertex cover tiene razón 2, y este algoritmo para independiente no tiene ninguna razón constante.

**Conclusión.** $V - C$ es independiente porque $C$ es un cubrimiento (lema 5 del capítulo 16). En $n/2$ aristas disjuntas, $C = V$ y el algoritmo devuelve $\emptyset$ contra un máximo de $n/2$, así que no tiene razón constante. Si $\tau \le n/3$, $n - 2\tau \ge (n - \tau)/2$ da al menos la mitad del máximo, y la cota se alcanza. La reducción del teorema 6 conserva respuestas, soluciones y óptimos, pero no la razón: convierte un error aditivo en el mismo error aditivo, y cada problema lo divide por un óptimo distinto. Una reducción solo tiene que conservar respuestas, así que no hay contradicción. El experimento respalda las demostraciones, pero no las sustituye.

## Código

**`fig1_razon_vs_tau.png` (razón contra $\tau/n$).** La razón $|V - C|/\alpha$ de cada grafo al azar contra $\tau/n$, con la curva $(n - 2\tau)/(n - \tau)$, la línea $\tau = n/3$ y la familia de aristas disjuntas, que cae en $(1/2, 0)$.
