# Pregunta 2: 

Demuestra CLIQUE $\le_p$ VERTEX-COVER directamente, con una sola construcción y sin citar los teoremas 4 y 6: escribe $f$, su costo, y las dos direcciones de la equivalencia.

---

**Los problemas (capítulo 16, §2).** CLIQUE: dado $(G, k)$, ¿tiene $G$ un clique de tamaño **al menos** $k$? VERTEX-COVER: dado $(G, k)$, ¿tiene $G$ una cobertura de vértices (un conjunto que toca todas las aristas) de tamaño **a lo sumo** $k$? $G = (V, E)$ tiene $n$ vértices, y $\bar G = (V, \bar E)$ es su complemento: $uv \in \bar E$ si y solo si $u \ne v$ y $uv \notin E$.

## La reducción $f$

$$f(G, k) = \begin{cases} (\bar G,\ n - k) & \text{si } k \le n, \\ (K_2,\ 0) & \text{si } k > n, \end{cases}$$

donde $(K_2, 0)$, una sola arista y tamaño 0, es una instancia "no" fija de VERTEX-COVER: ninguna cobertura vacía toca la arista. El segundo caso solo evita escribir un tamaño negativo; si $k > n$, $G$ no tiene $k$ vértices y la respuesta a CLIQUE es "no".

**Costo.** Se arma la matriz de adyacencia de $G$ en $O(n^2 + m)$ y se recorren los $\binom n2$ pares, escribiendo los que no son aristas: $O(n^2)$ en total. La salida tiene $\binom n2 - m$ aristas y el número $n - k$, de tamaño polinomial en la entrada. La matriz es simétrica, así que no importa si la entrada trae la arista $uv$ como $(u, v)$ o como $(v, u)$: es exactamente el error plantado de la §11, que un complemento que solo busca $(u, v)$ con $u < v$ comete.

## La equivalencia

**Lema.** Para todo $S \subseteq V$: $S$ es un clique de $G$ si y solo si $V \setminus S$ es una cobertura de vértices de $\bar G$.

*Demostración.*

(⇒) Sea $S$ un clique de $G$ y sea $uv$ una arista de $\bar G$. Entonces $uv \notin E$. Si $u$ y $v$ estuvieran los dos en $S$, serían dos vértices distintos del clique sin arista entre ellos, lo que es imposible. Así que alguno de los dos está en $V \setminus S$, y la arista queda cubierta.

(⇐) Sea $V \setminus S$ una cobertura de $\bar G$ y sean $u \ne v$ en $S$. Si $uv$ fuera una arista de $\bar G$, tendría un extremo en $V \setminus S$, y ninguno de los dos lo está. Así que $uv \notin \bar E$, es decir, $uv \in E$: dos vértices cualesquiera de $S$ son adyacentes en $G$. $\square$

**Teorema.** Para todo $(G, k)$: $(G, k) \in \text{CLIQUE}$ si y solo si $f(G, k) \in \text{VERTEX-COVER}$. Con el costo de arriba, CLIQUE $\le_p$ VERTEX-COVER.

*Demostración.* Si $k > n$, las dos respuestas son "no". Sea $k \le n$.

(⇒) *Si $G$ tiene un clique $S$ con $|S| \ge k$*, por el Lema, $C = V \setminus S$ es una cobertura de $\bar G$, y $|C| = n - |S| \le n - k$. Así que $(\bar G, n - k)$ es una instancia "sí". (Si $k \le 0$, sirve $S = \varnothing$ y $C = V$, con $n \le n - k$.)

(⇐) *Si $\bar G$ tiene una cobertura $C$ con $|C| \le n - k$*, sea $S = V \setminus C$. Por el Lema, aplicado a $S$ (con $V \setminus S = C$), $S$ es un clique de $G$, y $|S| = n - |C| \ge k$. Así que $(G, k)$ es una instancia "sí". $\blacksquare$

La dirección (⇐) es la que importa para la correctitud: es la que impide que $f$ convierta una instancia "no" en una "sí". Sin ella, $f(G, k) = (K_1, 0)$, siempre "sí", cumpliría la (⇒).

**Ejemplo.** $G$ con los vértices $0, \dots, 5$ y las aristas $01, 02, 12, 23, 13, 34, 45, 05$, y $k = 3$. El clique $\{1, 2, 3\}$ da $f(G, 3) = (\bar G, 3)$, con $\bar G$ formado por $03, 04, 14, 15, 24, 25, 35$, y la cobertura $V \setminus S = \{0, 4, 5\}$, de tamaño $3 = 6 - 3$: cada arista de $\bar G$ tiene un extremo en ella. Con $k = 4$, $G$ no tiene un clique de 4, y $\bar G$ no tiene una cobertura de 2.

**Comprobación.** El script recorre **todos** los grafos etiquetados con $n \le 5$ (1 100 grafos), y para cada uno todo $k$ de $-1$ a $n + 2$, con las aristas guardadas en un orden al azar dentro de cada par: en los 9 805 pares $(G, k)$, CLIQUE sobre $(G, k)$ y VERTEX-COVER sobre $f(G, k)$ dan la misma respuesta: 5 121 son "sí" y 4 684 son "no", y no hay ningún fallo. Con $n = 10, 100, 1\,000$, la salida tiene exactamente $\binom n2 - m$ aristas.

**Conclusión.** $f(G, k) = (\bar G, n - k)$ (y una instancia "no" fija si $k > n$) se calcula en $O(n^2)$ y conserva la respuesta, porque $S$ es un clique de $G$ si y solo si $V \setminus S$ cubre $\bar G$, y $|S| \ge k$ si y solo si $|V \setminus S| \le n - k$. Así que CLIQUE $\le_p$ VERTEX-COVER, con una sola construcción.

## Código

`extra 02/generate.py` implementa $f$, el complemento con matriz simétrica, y las decisiones de CLIQUE y VERTEX-COVER por fuerza bruta, y recorre todos los grafos con $n \le 5$. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_ejemplo.png` (el ejemplo).** A la izquierda, $G$ con el clique $\{1, 2, 3\}$ en azul. A la derecha, $\bar G$ con la cobertura $\{0, 4, 5\}$ en naranja: no hay aristas de $\bar G$ dentro de $\{1, 2, 3\}$.

**`fig2_comprobacion.png` (comprobación exhaustiva).** Para cada $n \le 5$, el número de pares $(G, k)$ "sí" y "no" de CLIQUE, y los fallos de $f$: 0 en todos.
