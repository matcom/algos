# Pregunta 1: 

**[demostración]** Asigna a cada arista $uv$ de un grafo con $n$ vértices el vector de $\{0, 1\}^n$ con unos en las posiciones $u$ y $v$, con la suma módulo 2. Demuestra que un conjunto de aristas es un bosque si y solo si sus vectores son linealmente independientes sobre ese cuerpo. Concluye que el matroide gráfico es lineal, sin usar la demostración de la §4.

---

## Modelo

Sea $G$ un grafo con vértices $\{0, \dots, n-1\}$; se permiten aristas paralelas y lazos (la prueba no los necesita excluir). El cuerpo es $\mathbb F_2 = \{0, 1\}$ con suma módulo 2. A la arista $e = uv$ se le asigna

$$v_e = \mathbf e_u + \mathbf e_v \in \mathbb F_2^{\,n},$$

el vector con unos en las posiciones $u$ y $v$ (es la columna de $e$ en la matriz de incidencia, leída módulo 2). Un lazo $uu$ da $\mathbf e_u + \mathbf e_u = 0$.

Un conjunto de aristas $S$ es **linealmente independiente** si la familia $(v_e)_{e \in S}$ lo es (como familia: dos aristas paralelas dan el mismo vector dos veces, y eso cuenta como dependencia).

**Dos hechos que se usan.**

1. **Dependencia sobre $\mathbb F_2$ es "un subconjunto suma cero".** Una combinación lineal $\sum_{e \in S} \lambda_e v_e$ con $\lambda_e \in \{0, 1\}$ es la suma de los $v_e$ con $\lambda_e = 1$. Entonces $S$ es dependiente si y solo si existe $\emptyset \ne T \subseteq S$ con $\sum_{e \in T} v_e = 0$.
2. **La suma mide paridades de grados.** La coordenada $x$ de $\sum_{e \in T} v_e$ es el número de extremos de aristas de $T$ iguales a $x$, módulo 2, es decir, $\deg_T(x) \bmod 2$ (un lazo en $x$ aporta 2). Entonces
   $$\sum_{e \in T} v_e = 0 \iff \text{todo vértice tiene grado par en } T.$$

**Lema (grados $\ge 2$ dan un ciclo).** Si $T$ es un conjunto no vacío de aristas en el que todo vértice tocado por $T$ tiene grado al menos 2, entonces $T$ contiene un ciclo.

*Demostración.* Si $T$ tiene un lazo, ese lazo es un ciclo. Si no, sea $P = x_0, x_1, \dots, x_k$ un camino de $T$ con vértices distintos y de largo máximo ($k \ge 1$, porque $T$ tiene alguna arista; existe porque el grafo es finito). Como $\deg_T(x_0) \ge 2$, hay una arista $f \in T$ en $x_0$ distinta de la arista $x_0 x_1$ del camino. Su otro extremo $y$ está en $P$, porque si no, $y, x_0, \dots, x_k$ sería un camino más largo. Si $y = x_j$, entonces $f$ junto con el tramo $x_0, \dots, x_j$ del camino es un ciclo (de largo 2 si $j = 1$ y $f$ es paralela a $x_0x_1$). $\square$

## Bosque si y solo si independiente

**Teorema.** Un conjunto de aristas $S$ es un bosque si y solo si $(v_e)_{e \in S}$ es linealmente independiente sobre $\mathbb F_2$.

**Demostración.**

*($\Leftarrow$, contrarrecíproco: si $S$ no es bosque, es dependiente).* Si $S$ no es un bosque, tiene un ciclo $C \subseteq S$, que es no vacío. En un ciclo cada vértice del ciclo toca exactamente dos aristas del ciclo (un lazo cuenta dos veces en su vértice), y los demás vértices ninguna. Todos los grados en $C$ son pares, así que por el hecho 2, $\sum_{e \in C} v_e = 0$, y por el hecho 1, $S$ es dependiente.

*($\Rightarrow$, contrarrecíproco: si $S$ es dependiente, no es bosque).* Si $S$ es dependiente, por el hecho 1 hay $\emptyset \ne T \subseteq S$ con $\sum_{e \in T} v_e = 0$, y por el hecho 2 todo vértice tiene grado par en $T$. Un vértice tocado por $T$ tiene grado positivo y par, así que al menos 2. Por el lema, $T$ contiene un ciclo, y $S \supseteq T$ no es un bosque. $\blacksquare$

**Ejemplo.** En el grafo de la figura 1, el ciclo $1\text{–}2\text{–}5\text{–}1$ da los vectores $\mathbf e_1 + \mathbf e_2$, $\mathbf e_2 + \mathbf e_5$ y $\mathbf e_1 + \mathbf e_5$. Cada vértice del ciclo aparece en dos de ellos, y la suma es 0: son dependientes. El bosque $\{01, 12, 03, 45\}$ da cuatro vectores independientes. Se ve por el método de las hojas: el vértice 3 aparece en un solo vector ($\mathbf e_0 + \mathbf e_3$), así que en cualquier combinación nula ese coeficiente es 0. Quitado ese vector, el vértice 2 queda en uno solo, y así sucesivamente. Es otra demostración de "bosque ⇒ independiente", por inducción quitando hojas.

## Concluye que el matroide gráfico es lineal

La familia de vectores $(v_e)_{e \in E}$ en $\mathbb F_2^{\,n}$ define un matroide lineal (§4): sus independientes son los conjuntos de aristas cuyos vectores son linealmente independientes. Por el teorema, esa familia es **exactamente** la de los bosques. Entonces el matroide gráfico de $G$ **es** el matroide lineal de las columnas de la matriz de incidencia de $G$ sobre $\mathbb F_2$, y en particular es un matroide.

Para que esto no use la demostración gráfica de la §4, conviene ver de dónde salen los tres axiomas:
- (I1) y (I2): la familia vacía es independiente, y una subfamilia de una independiente también lo es.
- (I3) sale del argumento lineal de la §4, que solo usa dimensiones: si $|A| < |B|$ y ningún vector de $B$ se pudiera agregar a $A$, los $|B|$ vectores independientes de $B$ vivirían en el espacio generado por $A$, de dimensión $|A| < |B|$, lo cual es imposible. Traducido a grafos, dice que alguna arista de $B$ no es "combinación" de las de $A$, es decir, une dos componentes de $A$. Pero no hizo falta contar componentes.

Las aristas paralelas dan vectores repetidos y los lazos el vector cero. Por eso el matroide lineal se toma sobre la **familia** indexada por las aristas y no sobre el conjunto de vectores; con un grafo simple los vectores son distintos y no hay diferencia.

**Comentario.** El rango del matroide gráfico es entonces el rango de la matriz de incidencia sobre $\mathbb F_2$, que vale $n - c$, con $c$ el número de componentes conexas de $G$. Es la cuenta "un bosque con $k$ aristas tiene $n - k$ componentes" de la §4, vista desde el álgebra lineal.

**Conclusión.** Un ciclo da una combinación nula porque cada vértice del ciclo aparece dos veces, y al revés, una combinación nula tiene todos los grados pares, y un conjunto de aristas con grados pares no nulos tiene un ciclo. Por eso bosques e independientes sobre $\mathbb F_2$ coinciden, y el matroide gráfico es el matroide lineal de la matriz de incidencia módulo 2, con el intercambio heredado del álgebra lineal.

## Código

`extra 01/generate.py` representa cada vector de $\mathbb F_2^{\,n}$ como un entero de $n$ bits (sumar es hacer XOR) y decide la independencia por eliminación gaussiana. Compara con el `es_bosque` del capítulo en **todos** los subconjuntos de aristas de $K_n$ para $n \le 5$: 1, 2, 8, 64 y 1024 subconjuntos, de los cuales 1, 2, 7, 38 y 291 son bosques, y en todos coinciden las dos respuestas. Además prueba 3000 multigrafos al azar con aristas paralelas y lazos, y comprueba que todo subconjunto que suma cero tiene todos los grados pares. La salida queda en `salida.txt`.

**`fig1_ciclo_y_bosque.png` (el ejemplo).** Arriba, el ciclo $1\text{–}2\text{–}5$ y sus tres vectores como columnas de una matriz: a la derecha de cada fila está la suma, que es 2 en los vértices del ciclo y 0 en los demás, así que todo se anula módulo 2. Abajo, un bosque de 4 aristas y sus vectores; las hojas dan filas con un solo 1, y los vectores son independientes.

**`fig2_demostracion.png` (Bosque si y solo si independiente).** Las dos direcciones de la demostración. En rojo, un ciclo da una suma nula. En azul, una suma nula da grados pares, y por el lema un ciclo.

**`fig3_comprobacion.png` (comprobación).** Para $n = 1, \dots, 5$, el número de subconjuntos de aristas de $K_n$ y el de bosques, que coincide con el de independientes en $\mathbb F_2$, en escala logarítmica. Respalda la demostración, pero no la sustituye.
