# Pregunta 3: 

Usa el teorema de §10 para demostrar que un multigrafo conexo de $n$ vértices tiene a lo sumo $n(n-1)/2$ cortes mínimos distintos. Para cada $n \ge 3$, da un grafo que tenga exactamente esa cantidad y demuéstralo.

---

## A lo sumo $n(n-1)/2$ cortes mínimos

Un corte es una partición $\{S, V \setminus S\}$ con las dos partes no vacías (§8); dos cortes son distintos si son particiones distintas.

**Teorema.** Un multigrafo conexo de $n \ge 2$ vértices tiene a lo sumo $n(n-1)/2$ cortes mínimos distintos.

*Demostración.*

1. Sean $C_1, \dots, C_r$ los cortes mínimos distintos, con lados $\{S_i, V \setminus S_i\}$. Corremos **una vez** la contracción de la §9 sobre el multigrafo.
2. Sea $F_i$ el evento "al terminar, los dos grupos que quedan son exactamente $S_i$ y $V \setminus S_i$". La demostración del teorema de la §10 muestra que, si ninguna arista de $C_i$ se contrae, los grupos finales son $S_i$ y $V \setminus S_i$, y que eso pasa con probabilidad al menos $2/(n(n-1))$. Entonces $\Pr[F_i] \ge 2/(n(n-1))$.
3. Cada corrida termina con **una sola** partición en dos grupos. Si $i \ne j$, las particiones $\{S_i, V \setminus S_i\}$ y $\{S_j, V \setminus S_j\}$ son distintas, así que $F_i$ y $F_j$ no pueden pasar a la vez: los eventos son disjuntos.
4. La suma de las probabilidades de eventos disjuntos es a lo sumo 1:
   $$r \cdot \frac{2}{n(n-1)} \le \sum_{i=1}^{r} \Pr[F_i] \le 1, \qquad\text{así que}\qquad r \le \frac{n(n-1)}{2}. \quad\blacksquare$$

El resultado no tiene nada de aleatorio, pero la demostración usa el algoritmo como herramienta para contar. Además dice algo del caso extremo: si un grafo tiene exactamente $n(n-1)/2$ cortes mínimos, la suma del paso 4 es exactamente 1 y cada desigualdad es una igualdad, así que **la contracción devuelve cada uno con probabilidad exactamente $2/(n(n-1))$** y nunca devuelve un corte que no sea mínimo.

## El ciclo $C_n$ alcanza la cota

Para $n \ge 3$, sea $C_n$ el ciclo con vértices $0, 1, \dots, n - 1$ y aristas $\{i, i + 1 \bmod n\}$.

**Teorema.** $C_n$ tiene corte mínimo de valor 2 y exactamente $\binom{n}{2} = n(n-1)/2$ cortes mínimos.

*Demostración.*

1. *Todo corte vale al menos 2.* Sea $S$ un lado, no vacío y distinto de $V$. Recorriendo el ciclo una vuelta completa desde un vértice de $S$, en algún momento se pasa a un vértice fuera de $S$ (porque $V \setminus S \ne \emptyset$) y después hay que volver a $S$ para cerrar la vuelta. Cada paso de $S$ afuera o de afuera a $S$ usa una arista del corte, distinta en cada caso: al menos 2.
2. *Cada par de aristas da un corte de valor 2.* Sean $e \ne f$ dos aristas. Quitarlas del ciclo deja dos caminos $P_1$ y $P_2$, los dos con al menos un vértice, que juntos cubren todos los vértices. La partición $\{V(P_1), V(P_2)\}$ es un corte, y lo cruzan exactamente $e$ y $f$: las aristas restantes están dentro de $P_1$ o dentro de $P_2$. Vale 2, así que por el paso 1 es mínimo, y $\lambda(C_n) = 2$.
3. *Todo corte mínimo sale así.* Un corte de valor 2 cruza exactamente dos aristas $e$ y $f$. Las demás no cruzan, así que cada uno de los caminos $P_1$ y $P_2$ que quedan al quitar $e$ y $f$ está entero de un lado. No pueden estar los dos del mismo lado, porque el otro quedaría vacío. Entonces el corte es $\{V(P_1), V(P_2)\}$, el que da el paso 2 para el par $\{e, f\}$.
4. *Pares distintos dan cortes distintos.* Un corte determina el conjunto de aristas que lo cruzan, así que dos pares distintos no pueden dar el mismo corte.
5. Los pasos 2 a 4 dan una biyección entre los cortes mínimos y los pares de aristas. Hay $n$ aristas, así que hay $\binom{n}{2} = n(n-1)/2$ cortes mínimos. $\blacksquare$

**Ejemplo.** En $C_5$ los 10 cortes mínimos son los 5 que aíslan un vértice (el par de aristas que lo tocan) y los 5 que separan dos vértices consecutivos del resto (figura 2): $10 = 5 \cdot 4/2$.

**Consecuencia para Karger.** Por la observación del final del primer teorema, en $C_n$ la contracción devuelve cada corte mínimo con probabilidad exactamente $2/(n(n-1))$: la cota de la §10 es exacta en el ciclo. Con $n = 6$, en 30 000 corridas de `karger` del capítulo, las frecuencias de los 15 cortes quedan entre 0.0648 y 0.0685, alrededor de $1/15 \approx 0.0667$, y siempre devuelve 2 aristas.

**Comprobación.** Por fuerza bruta sobre todos los cortes, $C_n$ tiene $\lambda = 2$ y exactamente $n(n-1)/2$ cortes mínimos para $n = 3, \dots, 16$, cada uno con un par distinto de aristas. Las demás familias quedan muy lejos: el completo $K_n$ tiene $n$ (los que aíslan un vértice, para $n \ge 4$), el camino y la estrella tienen $n - 1$, y los dos $K_4$ de la §9 tienen uno solo. En 3 000 multigrafos conexos al azar con $n = 3$ a $10$ ninguno pasa de la cota, y alguno la alcanza (la mayor fracción vista es 1.000). Entre **todos** los grafos simples conexos con vértices numerados de $n = 4, 5, 6$ (38, 728 y 26 704), los que alcanzan la cota son 3, 12 y 60, y todos son ciclos hamiltonianos: exactamente los $(n-1)!/2$ ciclos posibles. Para $n \le 6$, entre grafos simples, el ciclo es el único que la alcanza; no lo afirmamos para $n$ mayores ni para multigrafos.

**Conclusión.** La contracción devuelve cada corte mínimo con probabilidad al menos $2/(n(n-1))$, y los eventos "devuelve el corte $i$" son disjuntos, así que no puede haber más de $n(n-1)/2$. El ciclo $C_n$ los alcanza: sus cortes mínimos valen 2 y corresponden uno a uno a los $\binom{n}{2}$ pares de aristas. En el ciclo la cota de la §10 es exacta.

## Código

`extra 03/generate.py` copia sin cambios `valor`, `corte_bruto` y `karger` de las §8 y §9, y cuenta los cortes mínimos enumerando los $2^{n-1} - 1$ cortes. La salida está en `salida.txt`.

**`fig1_cuantos_cortes.png` (comprobación experimental).** El número de cortes mínimos del ciclo, el completo, el camino y la estrella para cada $n$, contra la cota $n(n-1)/2$: el ciclo va encima de la cota y las demás familias crecen linealmente. Respalda la demostración, pero no la sustituye.

**`fig2_cortes_de_C5.png` (la biyección).** Los 10 cortes mínimos de $C_5$, con el lado $S$ en azul y las dos aristas del corte en naranja punteado: un corte por cada par de aristas.

**`fig3_karger_en_el_ciclo.png` (Karger en el ciclo).** Las frecuencias de los 15 cortes mínimos de $C_6$ en 30 000 corridas de la contracción, contra $1/15$: todas iguales salvo el ruido.
