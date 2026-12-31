# Pregunta 3: 

**[demostración]** (capítulos 8, 13 y 15) Un algoritmo Monte Carlo $M$ corre en tiempo $T$ y devuelve un objeto (un corte, un producto, una asignación), que es correcto con probabilidad al menos $p > 0$ para toda entrada. Un verificador determinista decide en tiempo $T'$ si un objeto es correcto. (a) Construye con los dos un algoritmo Las Vegas y demuestra que su tiempo esperado es a lo sumo $(T + T')/p$ para toda entrada. ¿Qué tienen que cumplir las corridas de $M$? (b) ¿Por qué no se puede aplicar a Freivalds? (c) Aplícalo a la contracción de Karger con el verificador "calcula el corte mínimo global con $n - 1$ flujos máximos y compara" del capítulo 15, §8. ¿Cuánto cuesta, y por qué no tiene sentido? (d) El ejercicio 7 del capítulo 8 va en la otra dirección. Si aplicas (a) al algoritmo que construye ese ejercicio, ¿qué obtienes?

---

**Modelo.** $M(x, r)$ es la salida de $M$ con la entrada $x$ y las monedas $r$. Las hipótesis son:

- **(H1)** $M$ termina en a lo sumo $T$ pasos para toda $x$ y toda $r$: es Monte Carlo, con el tiempo fijo y la respuesta suelta (capítulo 15, §1).
- **(H2)** Para **toda** entrada $x$, $\Pr_r[M(x, r) \text{ es correcto}] \ge p$.
- **(H3)** $V(x, y)$ es determinista, termina en a lo sumo $T'$ pasos y dice "sí" si y solo si $y$ es un objeto correcto para $x$: no acepta objetos malos ni rechaza buenos.

## (a) El algoritmo Las Vegas y su tiempo esperado

```
LV(x):
    repetir:
        sortear monedas r nuevas, independientes de las anteriores
        y ← M(x, r)                     (a lo sumo T pasos)
        si V(x, y) = "sí":  devolver y   (a lo sumo T' pasos)
```

**Teorema.** Para toda entrada $x$, $LV(x)$ devuelve siempre un objeto correcto, termina con probabilidad 1, y su tiempo esperado es a lo sumo $(T + T')/p$.

**Demostración.**

1. *Siempre acierta.* $LV$ solo devuelve un $y$ que $V$ aceptó, y por (H3) ese $y$ es correcto.
2. *Fallar $i-1$ veces seguidas.* Fijamos $x$. Sea $F_k$ el suceso "la corrida $k$ produce un objeto incorrecto" y $N$ el número de corridas. $N \ge i$ ocurre exactamente cuando fallan las $i - 1$ primeras, así que
   $$\Pr[N \ge i] = \Pr[F_1 \cap \dots \cap F_{i-1}] = \prod_{k=1}^{i-1} \Pr[F_k \mid F_1 \cap \dots \cap F_{k-1}].$$
   Las monedas de la corrida $k$ son independientes de las anteriores, y $F_1, \dots, F_{k-1}$ dependen solo de esas anteriores (la entrada $x$ está fija), así que condicionar no cambia nada: $\Pr[F_k \mid F_1 \cap \dots \cap F_{k-1}] = \Pr[F_k] \le 1 - p$ por (H2). Entonces $\Pr[N \ge i] \le (1 - p)^{i-1}$.
3. *Termina.* $\Pr[N = \infty] \le \Pr[N \ge i] \le (1-p)^{i-1}$ para todo $i$, y como $p > 0$ eso tiende a 0.
4. *Número esperado de corridas.* Para una variable que toma valores en $\{1, 2, \dots\}$, $\mathbb E[N] = \sum_{i \ge 1} \Pr[N \ge i]$, así que
   $$\mathbb E[N] \le \sum_{i \ge 1} (1 - p)^{i-1} = \frac{1}{p}.$$
5. *Tiempo.* Cada corrida cuesta a lo sumo $T + T'$ pasos por (H1) y (H3), y el tiempo total es a lo sumo $N (T + T')$. Por linealidad, $\mathbb E[\text{tiempo}] \le (T + T')\,\mathbb E[N] \le (T + T')/p$. Ningún paso usó nada de $x$ salvo (H1) a (H3), que valen para toda entrada. $\blacksquare$

**Qué tienen que cumplir las corridas de $M$.**

- **Monedas nuevas en cada corrida**, independientes de las anteriores. Es lo que hace valer la igualdad del paso 2. Con las mismas monedas, $M$ repite el mismo objeto malo y $LV$ no termina nunca: es el error plantado de la §6 del capítulo 15.
- **Sobre la misma entrada, y con la garantía (H2) para cada entrada**, no en promedio sobre las entradas. Si una entrada tuviera probabilidad de acierto 0, $LV$ no terminaría con ella.
- **Un verificador exacto.** Si aceptara un objeto malo, se perdería el paso 1; si rechazara uno bueno, el acierto de una corrida sería menor que $p$ y se perdería el paso 2.

## (b) Por qué no se aplica a Freivalds

Freivalds no devuelve un objeto que se pueda comprobar barato: devuelve "sí" o "no" a la pregunta $AB = C$. El error es de un lado (capítulo 15, §7). Un "no" trae un testigo $r$, y se comprueba en $O(n^2)$ calculando $A(Br)$ y $Cr$. Un "sí" no trae nada: es exactamente la respuesta que puede ser falsa, y el único verificador determinista que la decide es decidir si $AB = C$, es decir, multiplicar. Con ese $V$, $T'$ es el costo del producto ($O(n^3)$ con el algoritmo de la escuela), y el esquema cuesta más que multiplicar directamente, que era lo que Freivalds quería evitar.

Tampoco sirve aceptar solo los "no" con testigo, que sí son verificables: si $AB = C$, Freivalds no dice "no" nunca, la probabilidad de acierto de (H2) para esa entrada es 0, y $LV$ no termina. El esquema necesita que **toda** respuesta correcta se pueda verificar barato, y en Freivalds la respuesta "sí" no tiene certificado.

## (c) Karger con el verificador de flujos

**Las piezas.**

- $M$ es una contracción de Karger (capítulo 15, §9): ordena las $m$ aristas al azar y las une con unión-búsqueda hasta que quedan dos grupos. Cuesta $T = O(m)$ operaciones de unión-búsqueda, y por la §10 devuelve un corte mínimo con probabilidad al menos $p = \frac{2}{n(n-1)}$.
- $V$ es el de la §8: fija un vértice $v$ de grado mínimo $\delta$, calcula los $n - 1$ flujos máximos de $v$ a cada otro vértice, toma el menor valor $\lambda$ y compara $\lambda$ con el tamaño del corte. Cada flujo vale a lo sumo $\delta$, así que Ford-Fulkerson hace a lo sumo $\delta$ aumentos de costo $O(m)$, y $T' = O(n\,\delta\,m)$.

**El costo.** Por (a),
$$\mathbb E[\text{tiempo}] \le \frac{T + T'}{p} = \frac{n(n-1)}{2}\,\bigl(O(m) + O(n \delta m)\bigr) = O(n^3 \delta\, m).$$

**Por qué no tiene sentido.** El verificador ya resuelve el problema él solo. Para comparar tiene que calcular $\lambda$, y el flujo máximo que alcanza el menor valor da también un corte mínimo: los vértices alcanzables desde $v$ en su red residual (teorema de Max-Flow Min-Cut, capítulo 13, §6). Correr $V$ una vez cuesta $T'$ y ya da la respuesta, de manera determinista; el esquema lo corre en promedio $1/p$ veces, hasta $\binom n2$. Aun guardando $\lambda$ y comparando solo tamaños en cada corrida, el esquema cuesta $T' + O(m)/p \ge T'$: nunca menos que el verificador solo. Karger tiene sentido porque es más barato que los flujos en multigrafos densos (capítulo 15, §8), y un verificador que cuesta lo que el algoritmo determinista se come esa ventaja. El esquema de (a) solo conviene cuando verificar es mucho más barato que resolver.

**Medido.** En un ciclo de 10 vértices con todas las aristas dobles salvo dos simples ($m = 18$, corte mínimo único de tamaño 2), una contracción examina a lo sumo $T = 34$ aristas y el verificador $T' = 294$. Karger acierta en $2\,220$ de $20\,000$ corridas, $p \approx 0.111$ (la cota de la §10 es $2/90 \approx 0.022$). En 5 000 ejecuciones del esquema, todas devuelven el corte mínimo, con 9.20 corridas de media (cerca de $1/p \approx 9.0$, y por debajo de la cota 45) y un costo medio de 3 003 aristas examinadas: **10.2 veces el verificador solo**. La cota $(T + T')\binom n2$ da 14 760.

## (d) Aplicado al algoritmo del ejercicio 7 del capítulo 8

Ese ejercicio parte de un Las Vegas $A$ con tiempo esperado a lo sumo $T$ para toda entrada y construye $B$: correr $A$ con un cronómetro de $2T$ pasos, devolver su respuesta si termina, y decir "no sé" si no. Por Markov, $\Pr[\text{tiempo de } A \ge 2T] \le \frac12$, así que $B$:

- termina siempre en a lo sumo $2T$ pasos, como pide (H1);
- devuelve la respuesta correcta con probabilidad al menos $p = \frac12$ para toda entrada, como pide (H2) si llamamos "objeto" a lo que devuelve $B$;
- nunca devuelve una respuesta incorrecta, porque $A$ es Las Vegas.

Por el tercer punto, un objeto de $B$ es correcto si y solo si no es "no sé", y el verificador $V(x, y) =$ "¿$y \ne$ no sé?" cumple (H3) con $T' = O(1)$. Aplicando (a), se obtiene un Las Vegas con tiempo esperado

$$\frac{2T + O(1)}{1/2} = 4T + O(1).$$

**Lo que se obtiene** es otra vez un Las Vegas para el mismo problema: el algoritmo "correr $A$ con monedas nuevas, cortarlo a los $2T$ pasos y volver a empezar". La ida (Las Vegas → Monte Carlo, por Markov) y la vuelta (Monte Carlo + verificador → Las Vegas, por (a)) cuestan juntas un factor 4 en el tiempo esperado, y nada más. El verificador es gratis porque $B$ sabe cuándo falla: es la diferencia con Karger y con Freivalds, que no lo saben.

**Medido.** Con el quicksort aleatorio del capítulo 8 sobre $n = 60$ y $T = 2n \ln n \approx 491.3$, quicksort hace 330.7 comparaciones de media; cortado en $2T$ y reiniciado, 331.2, sin ningún corte en 3 000 ejecuciones, muy lejos de $4T \approx 1\,965.3$. Con un algoritmo de juguete de tiempo $X = 2^G$, $\Pr[G = g] = \frac34 \left(\frac14\right)^g$ y $\mathbb E[X] = \frac32$, el corte en $2T = 3$ actúa en 6 734 de 100 000 ejecuciones y el tiempo medio reiniciado es 1.404, por debajo de $4T = 6$ (y hasta de $T$: cortar las corridas largas puede ahorrar tiempo).

**Conclusión.** Repetir $M$ con monedas nuevas hasta que el verificador acepte da un Las Vegas con tiempo esperado a lo sumo $(T + T')/p$ para toda entrada, si las corridas son independientes y el verificador es exacto. A Freivalds no se aplica porque su respuesta "sí" no tiene un verificador más barato que multiplicar. A Karger se aplica, pero cuesta $O(n^3 \delta m)$ y el verificador de flujos ya resolvía el problema solo. Aplicado al algoritmo cortado del ejercicio 7 del capítulo 8, devuelve un Las Vegas con tiempo esperado $4T + O(1)$: la ida y vuelta entre las dos clases cuesta un factor 4.

## Código

`extra 03/generate.py` implementa la contracción de Karger con unión-búsqueda, el verificador de $n - 1$ flujos con caminos aumentantes por BFS, el esquema de (a) y el reinicio de (d). Cuenta las aristas examinadas como medida de tiempo. La salida está en `salida.txt`. Las mediciones respaldan la demostración de (a), pero no la sustituyen.

**`fig1_corridas_geometricas.png` (a).** El histograma de las corridas de Karger que necesita el esquema en 5 000 ejecuciones: tiene forma geométrica, con media 9.2 junto a $1/p \approx 9.0$, y la cota $\binom{10}{2} = 45$ queda a la derecha.

**`fig2_costo_del_esquema.png` (c).** Las aristas examinadas por el verificador solo (294), por una contracción (34), por el esquema medido (3 003) y por la cota $(T + T')\binom n2$ (14 760), en escala logarítmica.

**`fig3_vuelta_a_las_vegas.png` (d).** Los tiempos del algoritmo reiniciado para el quicksort aleatorio y para el juguete $2^G$, con la media de $A$ sin cortar y la cota $4T$.
