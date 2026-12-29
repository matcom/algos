# Pregunta 1: 

Construye a mano el grafo de la §3 para $(x_1 \lor x_2 \lor \lnot x_3) \land (\lnot x_1 \lor \lnot x_2 \lor x_3)$: cuántos vértices y arcos tiene, y cuáles son los arcos de cada vértice de cláusula. Para la asignación con $x_1$ verdadera y $x_2$, $x_3$ falsas, escribe todos los ciclos hamiltonianos que le corresponden, y comprueba su número con la fórmula de la §4.

---

**Notación.** $\varphi = C_1 \land C_2$ con $C_1 = (x_1 \lor x_2 \lor \lnot x_3)$ y $C_2 = (\lnot x_1 \lor \lnot x_2 \lor x_3)$. Hay $n = 3$ variables y $k = 2$ cláusulas. Como en la §3, $v_{i,p}$ es el vértice $p$ de la fila de $x_i$, con $p = 1, \dots, b$, y la cláusula $j$ usa el par de posiciones $3j, 3j+1$.

## El grafo

Cada fila tiene $b = 3k + 3 = 9$ vértices. Los arcos son:

| pieza | arcos |
|---|---|
| filas: ida y vuelta entre vecinos, $2(b-1) = 16$ por fila | 48 |
| $s \to v_{1,1}$ y $s \to v_{1,9}$ | 2 |
| cadenas: cada extremo de la fila $i$ a cada extremo de la fila $i+1$, 4 por par | 8 |
| $v_{3,1} \to t$, $v_{3,9} \to t$ y $t \to s$ | 3 |
| cláusulas: 2 por literal, 6 por cláusula | 12 |

**Vértices:** $3 \cdot 9 + 2 + 2 = 31$, es decir, $n(3k+3) + k + 2 = 31$.
**Arcos:** $48 + 2 + 8 + 3 + 12 = 73$, es decir, $6nk + 8n + 6k + 1 = 73$.

**Los arcos de los vértices de cláusula.** Un literal positivo $x_i$ de la cláusula $j$ da $v_{i,3j} \to c_j \to v_{i,3j+1}$, que es un desvío **hacia la derecha**. Un literal negativo $\lnot x_i$ da $v_{i,3j+1} \to c_j \to v_{i,3j}$, un desvío **hacia la izquierda**.

- $c_1$, con $p = 3$:
  - $x_1$: $v_{1,3} \to c_1 \to v_{1,4}$;
  - $x_2$: $v_{2,3} \to c_1 \to v_{2,4}$;
  - $\lnot x_3$: $v_{3,4} \to c_1 \to v_{3,3}$.
- $c_2$, con $p = 6$:
  - $\lnot x_1$: $v_{1,7} \to c_2 \to v_{1,6}$;
  - $\lnot x_2$: $v_{2,7} \to c_2 \to v_{2,6}$;
  - $x_3$: $v_{3,6} \to c_2 \to v_{3,7}$.

Cada vértice de cláusula tiene 3 arcos de entrada y 3 de salida. Las posiciones 1, 2, 5 y 8 de cada fila no tienen arcos de cláusula: son los separadores.

## Los ciclos de $x_1 = 1$, $x_2 = 0$, $x_3 = 0$

La fila $i$ se recorre hacia la derecha ($v_{i,1} \to v_{i,9}$) si $x_i$ es verdadera, y hacia la izquierda si es falsa. Con esta asignación:

- la fila 1 va hacia la derecha; la fila 2, hacia la izquierda; la fila 3, hacia la izquierda;
- $C_1$ tiene dos literales verdaderos, $x_1$ y $\lnot x_3$, así que $c_1$ se puede visitar desde la fila 1, con un desvío hacia la derecha entre $v_{1,3}$ y $v_{1,4}$, o desde la fila 3, con un desvío hacia la izquierda entre $v_{3,4}$ y $v_{3,3}$;
- $C_2$ tiene un solo literal verdadero, $\lnot x_2$, así que $c_2$ se visita desde la fila 2, entre $v_{2,7}$ y $v_{2,6}$.

Cada vértice de cláusula se visita exactamente una vez, desde una sola fila. Los ciclos son los dos que resultan de elegir la fila de $c_1$:

**Ciclo 1** ($c_1$ desde la fila 3):

$s \to v_{1,1} \to v_{1,2} \to \cdots \to v_{1,9} \to v_{2,9} \to v_{2,8} \to v_{2,7} \to c_2 \to v_{2,6} \to v_{2,5} \to \cdots \to v_{2,1} \to v_{3,9} \to v_{3,8} \to \cdots \to v_{3,4} \to c_1 \to v_{3,3} \to v_{3,2} \to v_{3,1} \to t \to s.$

**Ciclo 2** ($c_1$ desde la fila 1):

$s \to v_{1,1} \to v_{1,2} \to v_{1,3} \to c_1 \to v_{1,4} \to \cdots \to v_{1,9} \to v_{2,9} \to v_{2,8} \to v_{2,7} \to c_2 \to v_{2,6} \to \cdots \to v_{2,1} \to v_{3,9} \to v_{3,8} \to \cdots \to v_{3,1} \to t \to s.$

Los dos pasan por los 31 vértices. Entre filas usan los arcos de las cadenas: de $v_{1,9}$ a $v_{2,9}$, porque la fila 2 empieza por la derecha, y de $v_{2,1}$ a $v_{3,9}$. Ningún otro ciclo corresponde a esta asignación. $c_2$ no se puede visitar desde la fila 1 ni desde la 3: sus desvíos van en el sentido de $\lnot x_1$ (hacia la izquierda) y de $x_3$ (hacia la derecha), y esas filas se recorren en el sentido contrario.

**La fórmula de la §4.** El número de ciclos de una asignación es el producto, sobre las cláusulas, del número de literales verdaderos:

$$\underbrace{2}_{C_1:\ x_1,\ \lnot x_3} \cdot \underbrace{1}_{C_2:\ \lnot x_2} = 2,$$

que son los dos ciclos de arriba. Sumando sobre las 8 asignaciones, la fórmula predice 12 ciclos en total. La búsqueda exhaustiva encuentra exactamente 12, con 2 por cada asignación que satisface $\varphi$ y 0 para 001 y 110, las dos que no la satisfacen.

**Conclusión.** El grafo de la §3 para $\varphi$ tiene 31 vértices y 73 arcos, y cada vértice de cláusula recibe un desvío por literal: hacia la derecha para los positivos y hacia la izquierda para los negativos. La asignación $x_1 = 1$, $x_2 = x_3 = 0$ deja dos literales verdaderos en $C_1$ y uno en $C_2$, y le corresponden $2 \cdot 1 = 2$ ciclos hamiltonianos: $c_1$ se visita desde la fila 1 o desde la fila 3, y $c_2$ siempre desde la fila 2.

## Código

`extra 01/generate.py` construye el grafo con la función de la §3, cuenta vértices y arcos, lista los arcos de los vértices de cláusula, y enumera todos los ciclos hamiltonianos por búsqueda en profundidad desde $s$, con la poda de alcanzabilidad. Después los agrupa por asignación y los compara con la fórmula de la §4. La salida está en `salida.txt`. La comprobación respalda el razonamiento, pero no lo sustituye.

**`fig1_ciclos.png` (los ciclos de $x_1 = 1$, $x_2 = 0$, $x_3 = 0$).** Los dos ciclos sobre el grafo completo: las filas en azul, con su sentido, y los desvíos por $c_1$ y $c_2$ en naranja.

**`fig2_por_asignacion.png` (la fórmula de la §4).** Ciclos encontrados y predichos para cada una de las 8 asignaciones.
