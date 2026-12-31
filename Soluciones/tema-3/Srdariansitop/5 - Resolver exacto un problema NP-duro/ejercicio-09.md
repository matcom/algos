# Pregunta 9: 

[demostración] Supón la ETH. Demuestra que vertex cover no se resuelve en tiempo $2^{o(k)} \, n^{O(1)}$. Sigue la demostración del teorema 8 y fíjate en cuánto vale el parámetro en la instancia que produce la cadena de reducciones.

---

## Modelo

**Lo que se usa del capítulo.**

- *ETH (§12).* $s_3 > 0$, donde $s_3 = \inf\{\delta : \text{3-SAT se resuelve en } O(2^{\delta n})\}$ y $n$ es el número de variables.
- *Lema de esparcimiento (§12, sin demostración).* Para todo $\varepsilon > 0$ hay una constante $c = c(3, \varepsilon)$ tal que toda fórmula $F$ de 3-SAT con $n$ variables se escribe como $F = F_1 \lor \dots \lor F_t$, con $t \le 2^{\varepsilon n}$. Cada $F_i$ es de 3-SAT sobre las mismas variables y tiene a lo sumo $cn$ cláusulas, y las $F_i$ se calculan en tiempo $\mathrm{poly}(n)\, 2^{\varepsilon n}$.
- *Capítulo 18, §2.* Una fórmula con $m$ cláusulas de exactamente tres literales da un grafo con un vértice por aparición de literal, es decir, $N = 3m$ vértices. Los tres vértices de cada cláusula forman un triángulo, y las apariciones de literales opuestos se unen. La fórmula es satisfacible si y solo si el grafo tiene un independiente de tamaño $m$.
- *Capítulo 16, §10.* $(G, k) \mapsto (G, N - k)$: $G$ tiene un independiente de tamaño $\ge k$ si y solo si tiene un cover de tamaño $\le N - k$.

**Lo que se quiere demostrar.** Si la ETH es cierta, no existe un algoritmo que decida vertex cover con parámetro $k$ (¿tiene $G$ un cover de tamaño $\le k$?) en tiempo $2^{g(k)} N^{d}$, con $d$ constante y $g(k)/k \to 0$. Eso es lo que significa $2^{o(k)}\, n^{O(1)}$.

## Cuánto vale el parámetro

Se sigue la cadena del teorema 8 hasta vertex cover. Para una $F_i$ con $m_i$ cláusulas:

1. El capítulo 18, §2, da un grafo $G_i$ con $N_i = 3m_i$ vértices, y la pregunta es si hay un independiente de tamaño $m_i$.
2. El capítulo 16, §10, convierte la pregunta en si $G_i$ tiene un cover de tamaño $\le k_i$, con

   $$k_i = N_i - m_i = 3m_i - m_i = 2m_i.$$

3. Por el lema de esparcimiento, $m_i \le cn$. Luego

   $$k_i = 2m_i \le 2cn.$$

**Este es el punto.** El parámetro de las instancias producidas es **lineal en el número de variables** $n$. Sin el esparcimiento, $m$ podría ser del orden de $n^3$, con $k = 2m$ igual de grande, y un algoritmo en $2^{o(k)}$ no daría nada en términos de $n$. Con el esparcimiento, $2^{o(k)}$ se convierte en $2^{o(n)}$.

**Ejemplo.** $F = (x_1 \lor x_2 \lor \lnot x_3) \land (\lnot x_1 \lor x_2 \lor x_3) \land (\lnot x_2 \lor \lnot x_3 \lor x_1)$, con $n = 3$ y $m = 3$. El grafo tiene $N = 9$ vértices y 15 aristas: 9 de los triángulos y 6 entre literales opuestos. Se pide un independiente de tamaño 3, o, lo que es lo mismo, un cover de tamaño $k = 9 - 3 = 6 = 2m$. El cover mínimo tiene exactamente 6 vértices. Fuera de él quedan $x_2$ en $C_1$, $x_2$ en $C_2$ y $x_1$ en $C_3$, que es la asignación $x_1 = x_2 = 1$, y satisface las tres cláusulas.

## La demostración

**Teorema.** Si se cumple la ETH, vertex cover con parámetro $k$ no se resuelve en tiempo $2^{o(k)}\, N^{O(1)}$.

**Demostración.** Supongamos un algoritmo $B$ que decide si un grafo de $N$ vértices tiene un cover de tamaño $\le k$ en tiempo a lo sumo $2^{g(k)} N^d$, con $d$ constante y $g(k)/k \to 0$. Demostraremos que $s_3 \le 3\varepsilon$ para todo $\varepsilon > 0$.

1. *Fijar $\varepsilon$.* Sea $\varepsilon > 0$ y $c = c(3, \varepsilon)$ la constante del lema de esparcimiento. Como $g(k)/k \to 0$, existe $K_0$ tal que $g(k) \le \frac{\varepsilon}{2c} k$ para todo $k \ge K_0$. Sea $G_0 = \max_{k < K_0} g(k)$, que es una constante, porque solo depende de $\varepsilon$.
2. *El algoritmo para 3-SAT.* Dada $F$ con $n$ variables:
   1. se calcula $F_1, \dots, F_t$ con el lema, con $t \le 2^{\varepsilon n}$, en tiempo $\mathrm{poly}(n)\, 2^{\varepsilon n}$;
   2. para cada $F_i$ se construye $(G_i, k_i)$ como arriba, en tiempo polinomial en $m_i \le cn$, y se ejecuta $B$;
   3. se responde "satisfacible" si $B$ dice sí para alguna $i$.

   Si alguna cláusula de una $F_i$ tiene menos de tres literales, se completa repitiendo uno, como dice la §12. Si $F_i$ no tiene cláusulas, es satisfacible y se responde sí directamente.
3. *Correctitud.* $F$ es satisfacible si y solo si alguna $F_i$ lo es (lema de esparcimiento), si y solo si algún $G_i$ tiene un independiente de tamaño $m_i$ (capítulo 18, §2), si y solo si algún $G_i$ tiene un cover de tamaño $\le k_i$ (capítulo 16, §10).
4. *El costo de una llamada a $B$.* $k_i = 2m_i \le 2cn$ y $N_i = 3m_i \le 3cn$.
   - Si $k_i \ge K_0$: $g(k_i) \le \frac{\varepsilon}{2c} k_i \le \frac{\varepsilon}{2c} \cdot 2cn = \varepsilon n$.
   - Si $k_i < K_0$: $g(k_i) \le G_0$.

   En los dos casos, $g(k_i) \le \varepsilon n + G_0$, y la llamada cuesta a lo sumo $2^{G_0}\, 2^{\varepsilon n} (3cn)^d = \mathrm{poly}(n)\, 2^{\varepsilon n}$.
5. *El costo total.*

   $$\underbrace{\mathrm{poly}(n)\, 2^{\varepsilon n}}_{\text{esparcir}} + \underbrace{2^{\varepsilon n}}_{t} \cdot \Bigl(\underbrace{\mathrm{poly}(n)}_{\text{reducir}} + \underbrace{\mathrm{poly}(n)\, 2^{\varepsilon n}}_{B}\Bigr) = \mathrm{poly}(n)\, 2^{2\varepsilon n} = O(2^{3\varepsilon n}).$$

6. *Conclusión.* 3-SAT se resuelve en $O(2^{3\varepsilon n})$ para todo $\varepsilon > 0$, luego $s_3 = 0$, lo que contradice la ETH. $\blacksquare$

**El paso que el teorema 8 deja implícito.** En el punto 4 se usa que $k_i$ es a lo sumo una **constante** por $n$ ($2c$, que depende de $\varepsilon$ pero no de $n$). Por eso $\varepsilon$ se reparte como $\frac{\varepsilon}{2c}$ al elegir $K_0$. Si el parámetro creciera más rápido que linealmente en $n$, ese reparto no se podría hacer.

**Qué dice y qué no.** El teorema 4 da $O(2^k(n + m))$, y bajo la ETH el exponente lineal en $k$ no se puede mejorar a $o(k)$. Lo que sí se puede bajar es la base: $1.2738$ en Chen, Kanj y Xia, citado en la §9. Además, como en el capítulo, el resultado es una implicación: vale mientras se acepte la ETH, y la §12 explica por qué hoy hay que leerla con fecha.

## Comprobación con código

`extra 09/generate.py` implementa la cadena 3-SAT → independiente (capítulo 18, §2) → vertex cover (capítulo 16, §10). El lema de esparcimiento no está implementado, porque el capítulo no lo demuestra y no lo comprobamos. En 600 fórmulas al azar, con $n$ entre 3 y 6 y $m$ entre 1 y 8, "$F$ es satisfacible" coincide siempre con "el grafo tiene un cover de tamaño $\le 2m$", y en todas sale $N = 3m$ y $k = 2m$. En el ejemplo, el cover mínimo tiene 6 vértices. La comprobación respalda la cadena de reducciones, pero no sustituye a la demostración.

**Conclusión.** En la cadena del teorema 8, el vertex cover que se produce tiene parámetro $k = N - m = 2m$, y el lema de esparcimiento acota $m \le cn$. Con eso, el parámetro es lineal en el número de variables, y un algoritmo en $2^{o(k)}\, n^{O(1)}$ para vertex cover resolvería 3-SAT en $2^{O(\varepsilon n)}$ para todo $\varepsilon$, lo que contradice la ETH.

## Código

**`fig1_cadena.png` (la demostración).** La cadena de la demostración, con los tamaños en cada paso. De la fórmula de $n$ variables se pasa a $t \le 2^{\varepsilon n}$ fórmulas de a lo sumo $cn$ cláusulas, de ahí a grafos de $3m_i \le 3cn$ vértices, y de ahí a vertex cover con parámetro $k_i = 2m_i \le 2cn$. Al final, el costo total $O(2^{3\varepsilon n})$.

**`fig2_ejemplo.png` (cuánto vale el parámetro).** El grafo de la fórmula del ejemplo: un triángulo por cláusula y arcos discontinuos entre literales opuestos. En verde, un cover mínimo, de tamaño $6 = 2m$. En naranja, el independiente de tamaño $m = 3$ que queda fuera, que se lee como la asignación $x_1 = x_2 = 1$.
