# Pregunta 7: 

★ En 2-SAT cada cláusula tiene a lo sumo dos literales. Construye el **grafo de implicaciones**: un vértice por literal, y por cada cláusula $(a \lor b)$ las aristas $\lnot a \to b$ y $\lnot b \to a$; una cláusula $(a)$ cuenta como $(a \lor a)$. Demuestra que la fórmula es satisfacible si y solo si ninguna variable $x$ está en la misma componente fuertemente conexa que $\lnot x$, y deduce un algoritmo en tiempo lineal en el tamaño de la fórmula (las componentes fuertemente conexas se calculan con dos DFS, por el algoritmo de Kosaraju). Impleméntalo y pruébalo contra la fuerza bruta en fórmulas al azar de hasta 12 variables.

---

**Notación.** $\varphi$ tiene $n$ variables $x_1, \dots, x_n$ y $m$ cláusulas. Un literal es $x_i$ o $\lnot x_i$, y $\lnot\lnot a = a$. El grafo de implicaciones $G_\varphi$ tiene $2n$ vértices, uno por literal, y por cada cláusula $(a \lor b)$ las aristas $\lnot a \to b$ y $\lnot b \to a$, así que tiene $2m$ aristas. $a \rightsquigarrow b$ significa que hay un camino dirigido de $a$ a $b$.

## Las aristas son implicaciones

**Lema 1.** Si una asignación satisface $\varphi$ y $a \rightsquigarrow b$ en $G_\varphi$, entonces $a$ verdadero implica $b$ verdadero.

*Demostración.* Basta para una arista, y después se encadena a lo largo del camino. La arista $\lnot a \to b$ viene de la cláusula $(a \lor b)$: si $\lnot a$ es verdadero, $a$ es falso, y la cláusula, que es verdadera, obliga a $b$. La arista $\lnot b \to a$ es igual. $\square$

## La caracterización

**Teorema.** $\varphi$ es satisfacible si y solo si ninguna variable $x$ está en la misma componente fuertemente conexa que $\lnot x$.

*Demostración de (⇒).* Supongamos que $x$ y $\lnot x$ están en la misma componente: $x \rightsquigarrow \lnot x$ y $\lnot x \rightsquigarrow x$. Sea cualquier asignación que satisface $\varphi$. Si $x$ es verdadera, por el Lema 1 también lo es $\lnot x$, y es imposible. Si $x$ es falsa, $\lnot x$ es verdadera, y por el Lema 1 $x$ también, otra vez imposible. Así que ninguna asignación satisface $\varphi$.

*Demostración de (⇐).* Se usa una propiedad de Kosaraju.

**Lema 2 (Kosaraju).** El primer DFS recorre $G_\varphi$ y anota el orden en que terminan los vértices. El segundo recorre el grafo transpuesto, empezando por el vértice que terminó último, y numera las componentes $0, 1, 2, \dots$ en el orden en que las encuentra. Esa numeración $c$ es un orden topológico del grafo de componentes: si $a \rightsquigarrow b$, entonces $c(a) \le c(b)$.

*Demostración.* Es la propiedad clásica del algoritmo. Si hay una arista de la componente $K$ a la componente $K'$, el último vértice en terminar dentro de $K$ termina después que todos los de $K'$. El segundo pase, que va por tiempos de terminación decrecientes, encuentra $K$ antes que $K'$. Además, en el transpuesto la arista va de $K'$ a $K$, así que el DFS que arranca en $K$ no puede alcanzar $K'$ y no la mezcla con $K$. Encadenando por el camino, $c(a) \le c(b)$. $\square$

Supongamos ahora que $c(x) \ne c(\lnot x)$ para toda variable, y definamos

$$x \text{ verdadera} \iff c(x) > c(\lnot x).$$

1. *Vale para todo literal $a$:* $a$ es verdadero si y solo si $c(a) > c(\lnot a)$. Para $a = x$ es la definición. Para $a = \lnot x$, $\lnot x$ es verdadero si y solo si $x$ es falsa, es decir, $c(x) < c(\lnot x)$ (los dos valores son distintos), que es $c(a) > c(\lnot a)$.
2. Supongamos que una cláusula $(a \lor b)$ queda falsa: $c(a) < c(\lnot a)$ y $c(b) < c(\lnot b)$.
3. La arista $\lnot a \to b$ y el Lema 2 dan $c(\lnot a) \le c(b)$. La arista $\lnot b \to a$ da $c(\lnot b) \le c(a)$.
4. Encadenando: $c(a) < c(\lnot a) \le c(b) < c(\lnot b) \le c(a)$, y es imposible.
5. Así que toda cláusula es verdadera. Una cláusula unitaria $(a)$, que es $(a \lor a)$, entra en el mismo argumento con $b = a$. $\blacksquare$

La demostración de (⇐) no solo decide: **construye** la asignación.

## El algoritmo y su costo

```
2-SAT(φ):
    armar G_φ y su transpuesto              (2n vértices, 2m aristas)
    c ← componentes de Kosaraju, en orden topológico
    si c(x_i) = c(¬x_i) para algún i: devolver "insatisfacible"
    devolver x_i ← [c(x_i) > c(¬x_i)] para cada i
```

Armar los dos grafos cuesta $O(n + m)$. Cada DFS visita los $2n$ vértices y mira cada una de las $2m$ aristas una vez, así que es $O(n + m)$. Comparar las componentes cuesta $O(n)$. En total el algoritmo es $O(n + m)$, lineal en el tamaño de la fórmula. Contando cada inserción de arista, cada arista mirada y cada vértice sacado de la pila, son exactamente $4n + 8m$ operaciones.

**Ejemplo.** $\varphi = (x_1 \lor x_2) \land (\lnot x_1 \lor x_3) \land (\lnot x_2 \lor \lnot x_3) \land (x_1)$. Kosaraju da dos componentes: $\{\lnot x_1, x_2, \lnot x_3\}$ con número 0 y $\{x_1, \lnot x_2, x_3\}$ con número 1. Ninguna variable está con su negación, y la regla da $x_1 = $ V, $x_2 = $ F, $x_3 = $ V, que satisface las cuatro cláusulas. Si se agrega $(\lnot x_3)$, aparece el ciclo $x_3 \to \lnot x_3 \to \lnot x_1 \to x_1 \to x_3$. Sus aristas vienen de $(\lnot x_3)$, de $(\lnot x_1 \lor x_3)$, de $(x_1)$ y otra vez de $(\lnot x_1 \lor x_3)$. Con ese ciclo, $x_3$ y $\lnot x_3$ quedan en la misma componente, y la fórmula es insatisfacible, como confirma la fuerza bruta.

**Comprobación.** Se generaron 3 000 fórmulas al azar con $n$ de 1 a 12 variables, hasta $3n$ cláusulas y algunas cláusulas unitarias; 1 867 son satisfacibles. La decisión coincide con la fuerza bruta en todas, y toda asignación que el algoritmo devuelve satisface la fórmula. Con $n = 12$ y sin cláusulas unitarias, la fracción de fórmulas satisfacibles baja de 1.00 con $m/n = 0.6$ a 0.94 con $m/n = 1$, a 0.70 con $1.6$ y a 0.10 con $3$.

**Tiempo.** Con $m = n$ desde 1 000 hasta 300 000, el algoritmo hace siempre exactamente 6 operaciones por unidad de $n + m$. El tiempo de Python, en cambio, pasa de 958 a 2 852 ns por unidad: las operaciones son lineales, pero con listas grandes cada una cuesta más (es un efecto de la memoria, no del algoritmo).

**Conclusión.** Cada cláusula $(a \lor b)$ da dos implicaciones, $\lnot a \to b$ y $\lnot b \to a$. Si $x$ y $\lnot x$ están en la misma componente fuertemente conexa, cada una obliga a la otra y no hay asignación posible. Si no, darle a cada literal el valor "verdadero" cuando su componente está después que la de su negación, en el orden topológico de Kosaraju, satisface todas las cláusulas. Esto da un algoritmo $O(n + m)$ que además devuelve la asignación.

## Código

`extra 07/generate.py` implementa el grafo de implicaciones, Kosaraju iterativo con contador de operaciones y la asignación, y los compara con la fuerza bruta en fórmulas al azar con hasta 12 variables. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_grafo_de_implicaciones.png` (el ejemplo).** El grafo de implicaciones de $\varphi$ con cada componente fuertemente conexa de un color: cada literal está en una componente distinta de la de su negación.

**`fig2_tiempo_y_fraccion.png` (costo y comprobación).** A la izquierda, las operaciones y el tiempo medido, los dos por unidad de $n + m$: las operaciones son constantes y el tiempo crece por la memoria. A la derecha, la fracción de fórmulas satisfacibles con $n = 12$ en función de $m/n$.
