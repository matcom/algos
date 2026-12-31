# Pregunta 4: 

En **empaquetamiento en cajas** hay $n$ objetos de tamaños en $(0, 1]$ y cajas de capacidad 1, y se quiere usar el menor número de cajas. Supón que PARTICIÓN (¿se pueden repartir enteros positivos en dos grupos de igual suma?) es NP-completo, como pide uno de los ejercicios del capítulo 19. Demuestra que si P ≠ NP no hay algoritmo polinomial de razón $\alpha < 3/2$ para empaquetamiento en cajas.

---

## La idea

El argumento es el mismo que el del teorema 7 del capítulo: una reducción que lleva cada instancia de PARTICIÓN a una de empaquetamiento en cajas donde el óptimo solo puede valer 2 o al menos 3, sin valores intermedios. Un algoritmo con razón menor que $3/2$ podría distinguir esos dos casos, y con eso decidiría PARTICIÓN.

## La reducción

Sea $a_1, \dots, a_n$ una instancia de PARTICIÓN, con enteros positivos, y sea $S = \sum_i a_i$. Antes de reducir, hay dos casos que se responden "no" directamente:

- si $S$ es impar, no hay partición posible;
- si algún $a_i > S/2$, tampoco: el grupo que contiene a $a_i$ ya suma más de la mitad.

Fuera de esos casos, cada entero se convierte en un objeto de tamaño

$$s_i = \frac{2a_i}{S}.$$

Cada $s_i$ está en $(0, 1]$ porque $0 < a_i \le S/2$. La suma de los tamaños es $\sum_i s_i = 2$. La conversión es polinomial: son $n$ fracciones cuyos numeradores y denominadores tienen tamaño polinomial en la entrada.

**Lema A.** Sea $\mathrm{OPT}$ el menor número de cajas para $s_1, \dots, s_n$.

- Si hay partición, $\mathrm{OPT} = 2$.
- Si no la hay, $\mathrm{OPT} \ge 3$.

**Demostración.** Siempre $\mathrm{OPT} \ge 2$: una sola caja tiene capacidad 1, y la suma de los tamaños es 2.

Supongamos que hay un grupo $I$ con $\sum_{i \in I} a_i = S/2$. Sus objetos suman $\sum_{i \in I} 2a_i/S = 1$, y el resto también suma 1. Cada grupo cabe exactamente en una caja, así que $\mathrm{OPT} = 2$.

Al revés, supongamos que los objetos caben en dos cajas, con contenidos $I$ y $J$. Cada caja suma a lo sumo 1, y las dos juntas suman 2, así que las dos suman exactamente 1. Para $I$ eso es $\sum_{i \in I} 2a_i/S = 1$, es decir, $\sum_{i \in I} a_i = S/2$, una partición. Por contrarrecíproco, si no hay partición, dos cajas no alcanzan y $\mathrm{OPT} \ge 3$. $\square$

## El teorema

**Teorema B.** Si P ≠ NP, ningún algoritmo polinomial tiene razón $\alpha < 3/2$ para empaquetamiento en cajas.

**Demostración.** Supongamos que $A$ es un algoritmo polinomial que siempre usa a lo sumo $\alpha \cdot \mathrm{OPT}$ cajas, con $\alpha < 3/2$. Para decidir PARTICIÓN en una instancia $a_1, \dots, a_n$:

1. Si $S$ es impar o algún $a_i > S/2$, respondemos "no".
2. Si no, construimos $s_1, \dots, s_n$ y corremos $A$. Respondemos "sí" si $A$ usó 2 cajas, y "no" si usó más.

La respuesta es correcta en los dos casos:

- *Hay partición.* Por el lema A, $\mathrm{OPT} = 2$, y $A$ usa a lo sumo $\alpha \cdot 2 < 3$ cajas. Como el número de cajas es entero, $A$ usa 2 cajas, o sea, exactamente el óptimo.
- *No hay partición.* Por el lema A, toda forma de empaquetar usa al menos 3 cajas, y en particular la de $A$.

Esto decide PARTICIÓN en tiempo polinomial. Como PARTICIÓN es NP-completo, se tendría P = NP, contra la hipótesis. $\blacksquare$

**Dónde entra el número $3/2$.** Lo que importa es la separación entre el óptimo de las instancias "sí", que es 2, y el de las "no", que es al menos 3. Su cociente es $3/2$. Con $\alpha < 3/2$, el algoritmo no puede devolver 3 cajas cuando el óptimo es 2. Con $\alpha = 3/2$ sí podría, y el argumento ya no funciona.

**Lo que el teorema no dice.** El teorema prohíbe razón $\alpha < 3/2$ en el sentido estricto del capítulo, $c \le \alpha\,\mathrm{OPT}$ en toda entrada. Las entradas que lo prueban tienen óptimo 2, es decir, son pequeñas. No impide algoritmos con garantías del tipo $c \le \alpha\,\mathrm{OPT} + \text{constante}$ con $\alpha$ cerca de 1. Esos algoritmos existen para empaquetamiento en cajas, y por eso el teorema no contradice que este problema se aproxime bien cuando el óptimo es grande.

## Comprobación con código

`extra 04/generate.py` hace dos comprobaciones.

**El lema A.** Hace 1500 sorteos con $n$ de 2 a 8 y $a_i$ de 1 a 12. Reduce los 614 que no se resuelven por la paridad ni por el caso $a_i > S/2$: 441 con partición y 173 sin partición. En cada uno compara una búsqueda exhaustiva de partición con el empaquetamiento óptimo, calculado por ramificación con fracciones exactas. Las dos afirmaciones del lema, "$\mathrm{OPT} = 2$ si y solo si hay partición" y "sin partición, $\mathrm{OPT} \ge 3$", no fallan en ninguno.

**Un algoritmo concreto.** Corre *first fit decreasing* (FFD), un algoritmo polinomial conocido, sobre 5787 instancias "sí" al azar. Usa 3 cajas, una razón de exactamente $3/2$, en 1866 de ellas.

- Un ejemplo es $[2, 3, 7, 7, 6, 5]$. Los tamaños son $\tfrac{7}{15}, \tfrac{7}{15}, \tfrac25, \tfrac13, \tfrac15, \tfrac{2}{15}$. FFD llena la primera caja con los dos de $7/15$ y la segunda con $2/5 + 1/3 + 1/5$, y el $2/15$ ya no cabe en ninguna de las dos.
- La partición sí existe: $\{7, 6, 2\}$ y $\{7, 5, 3\}$, que suman 15 cada uno. Las dos cajas se llenan exactamente: $\tfrac{7}{15} + \tfrac25 + \tfrac{2}{15} = 1$ y $\tfrac{7}{15} + \tfrac13 + \tfrac15 = 1$.

Es lo que el teorema B predice: un algoritmo polinomial no puede tener razón menor que $3/2$, salvo que P = NP.

**Conclusión.** Al escalar PARTICIÓN a objetos de tamaño $2a_i/S$, las instancias "sí" caben en 2 cajas y las "no" necesitan al menos 3. Un algoritmo de razón menor que $3/2$ diferenciaría esos dos casos, y con eso decidiría PARTICIÓN en tiempo polinomial. Por lo tanto, si P ≠ NP, esa razón es imposible. El experimento respalda la demostración, pero no la sustituye.

## Código

**`fig1_reduccion.png` (la reducción y un algoritmo).** Tres empaquetamientos con la capacidad 1 en línea discontinua.

1. La instancia "sí" $[3,3,2,2,2]$ ($S = 12$). Los tamaños son $\tfrac12, \tfrac12, \tfrac13, \tfrac13, \tfrac13$ y llenan dos cajas exactas.
2. La instancia "no" $[3,3,3,1]$ ($S = 10$, y ningún grupo suma 5). Los tamaños son $\tfrac35, \tfrac35, \tfrac35, \tfrac15$. Dos objetos de $3/5$ no caben juntos, así que el óptimo es 3.
3. FFD sobre la instancia "sí" $[2,3,7,7,6,5]$, donde usa 3 cajas.
