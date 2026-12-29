# Pregunta 1: 

Construye el grafo de conjunto independiente de la §2 para $(x_1 \lor x_2 \lor x_3) \land (x_1 \lor \lnot x_2 \lor x_4) \land (\lnot x_1 \lor x_3 \lor \lnot x_4) \land (x_2 \lor x_3 \lor x_4)$. Encuentra a mano un independiente de tamaño 4 y lee la asignación. Después construye el grafo del primer intento, con un vértice por literal: ¿tiene un independiente de tamaño 4?

---

**Notación.** $\varphi = C_1 \land C_2 \land C_3 \land C_4$ con

$$C_1 = (x_1 \lor x_2 \lor x_3),\quad C_2 = (x_1 \lor \lnot x_2 \lor x_4),\quad C_3 = (\lnot x_1 \lor x_3 \lor \lnot x_4),\quad C_4 = (x_2 \lor x_3 \lor x_4).$$

Escribimos $\ell^{(j)}$ para la aparición del literal $\ell$ en la cláusula $C_j$.

## El grafo de la §2

Hay un vértice por aparición: $3 \cdot 4 = 12$ vértices. Las aristas son de dos clases.

- **Triángulos.** Las tres apariciones de cada cláusula forman un triángulo: $4 \cdot 3 = 12$ aristas.
- **Conflictos.** Se une cada aparición con las de su literal opuesto en otras cláusulas: 6 aristas.
  - $x_1^{(1)}$ y $x_1^{(2)}$ con $\lnot x_1^{(3)}$.
  - $\lnot x_2^{(2)}$ con $x_2^{(1)}$ y con $x_2^{(4)}$.
  - $\lnot x_4^{(3)}$ con $x_4^{(2)}$ y con $x_4^{(4)}$.
  - $x_3$ no aparece negada y no tiene conflictos.

En total hay 18 aristas, y se busca un independiente de tamaño $k = 4$, el número de cláusulas.

## Un independiente de tamaño 4, a mano

Un independiente tiene a lo sumo un vértice por triángulo, así que uno de tamaño 4 elige exactamente una aparición por cláusula. $x_3$ está en $C_1$, $C_3$ y $C_4$, y nunca aparece negada: elegir sus tres apariciones no crea conflictos. Falta $C_2$, donde se elige $x_1^{(2)}$. Su único conflicto es $\lnot x_1^{(3)}$, que no se eligió. El independiente es

$$S = \{x_3^{(1)},\ x_1^{(2)},\ x_3^{(3)},\ x_3^{(4)}\}.$$

**La asignación.** Como en la dirección (⇐) del Teorema 1, se hace verdadero cada literal elegido: $x_1 = 1$ y $x_3 = 1$. $x_2$ y $x_4$ no tienen testigo y quedan libres. Se comprueba: $x_3$ cumple $C_1$, $C_3$ y $C_4$, y $x_1$ cumple $C_2$. Las 4 elecciones de $x_2$ y $x_4$ satisfacen $\varphi$.

En total el grafo tiene 38 independientes de tamaño 4 y ninguno de tamaño 5, y $\varphi$ tiene 9 modelos de 16.

## El primer intento: un vértice por literal

Ahora hay un vértice por **literal distinto**: $x_1, \lnot x_1, x_2, \lnot x_2, x_3, x_4, \lnot x_4$, que son 7. Se unen dos literales si están en una misma cláusula, y $\ell$ con $\lnot \ell$. Eso da 14 aristas, y se pide un independiente de tamaño 4.

**Afirmación.** Este grafo no tiene un independiente de tamaño 4, aunque $\varphi$ es satisfacible. El mayor tiene 2 vértices.

*Demostración.* Por las aristas $\ell$–$\lnot \ell$, un independiente toma a lo sumo un literal por variable, así que tiene a lo sumo 4 vértices, y para tener 4 necesita uno de cada variable, en particular $x_3$, que es el único literal de $x_3$. Pero $x_3$ comparte cláusula con $x_1, x_2$ (en $C_1$), con $\lnot x_1, \lnot x_4$ (en $C_3$) y con $x_4$ (en $C_4$). Su único no vecino es $\lnot x_2$, así que un independiente que contiene a $x_3$ tiene a lo sumo 2 vértices. $\square$

El script confirma que el mayor independiente tiene 2 vértices, por ejemplo $\{x_1, \lnot x_4\}$. Sin las aristas $\ell$–$\lnot \ell$ llega a 3, que tampoco alcanza.

**Por qué falla.** En la asignación $x_1 = x_3 = 1$, $x_3$ es el testigo de **tres** cláusulas. En el grafo por literal es un solo vértice, y el independiente lo cuenta una vez. Además, $x_1$ y $x_3$ comparten $C_1$ y quedan unidos, aunque los dos sean verdaderos a la vez. El tamaño 4 cuenta cláusulas, y con un vértice por literal no hay forma de que un literal cuente por cada cláusula que satisface. El grafo de la §2 lo arregla con un vértice por **aparición**: el mismo $x_3$ aparece tres veces, y cada copia cuenta para su cláusula.

**Conclusión.** El grafo de la §2 para $\varphi$ tiene 12 vértices y 18 aristas (12 de triángulo y 6 de conflicto). El independiente $\{x_3^{(1)}, x_1^{(2)}, x_3^{(3)}, x_3^{(4)}\}$ da la asignación $x_1 = x_3 = 1$, que satisface $\varphi$ con cualquier valor de $x_2$ y $x_4$. El grafo con un vértice por literal tiene 7 vértices y su mayor independiente tiene 2, porque $x_3$ satisface tres cláusulas pero cuenta una sola vez.

## Código

`extra 01/generate.py` construye los dos grafos, comprueba el independiente elegido a mano y la asignación, y busca por fuerza bruta los independientes de tamaño 4 y el mayor independiente del primer intento. La salida está en `salida.txt`. La comprobación respalda el razonamiento, pero no lo sustituye.

**`fig1_grafo_apariciones.png` (el grafo de la §2 y el independiente de tamaño 4).** Los cuatro triángulos, las 6 aristas de conflicto en naranja y el independiente $S$ en verde.

**`fig2_primer_intento.png` (el primer intento).** El grafo de 7 literales, con las aristas $\ell$–$\lnot\ell$ en naranja y un independiente máximo, de tamaño 2, en verde.
