# Pregunta 7: 

Un compañero cambia el final del gadget: une $r_2$ a $T$ y a $B$ en lugar de a $F$ y a $B$. Encuentra **todos** los casos de $(a, b, c)$ en los que la respuesta del gadget es la equivocada y di, en cada uno, si se equivoca coloreando de más o de menos. ¿Qué respondería la reducción con este gadget para una fórmula cuyos literales son todos positivos?

---

**Notación.** El gadget de la §7 tiene dos O encadenados, $p_1 q_1 r_1$ con entradas $a, b$ y $p_2 q_2 r_2$ con entradas $r_1, c$, y termina con $(r_2, F)$ y $(r_2, B)$, que obligan a $r_2 = T$. El gadget **cambiado** termina con $(r_2, T)$ y $(r_2, B)$, que obligan a $r_2 = F$. Un caso es un valor de $(a, b, c)$ en $\{T, F\}^3$. El gadget correcto se colorea en un caso si y solo si alguno de $a, b, c$ es $T$.

## Los casos equivocados

La enumeración de los $3^6 = 729$ coloreos de los internos da:

| caso | TTT | TTF | TFT | TFF | FTT | FTF | FFT | FFF |
|---|---|---|---|---|---|---|---|---|
| correcto | 4 | 2 | 4 | 2 | 4 | 2 | 2 | 0 |
| cambiado | **0** | 2 | 2 | 4 | 2 | 4 | 2 | **4** |

Se equivoca en dos casos, y solo en esos:

- **TTT, colorea de menos.** La cláusula es verdadera, pero el gadget no se puede colorear.
- **FFF, colorea de más.** La cláusula es falsa, pero el gadget se colorea.

**Teorema 1.** El gadget cambiado se colorea en el caso $(a, b, c)$ si y solo si **no** son los tres $T$. Es decir, implementa $(\lnot a \lor \lnot b \lor \lnot c)$ en lugar de $(a \lor b \lor c)$.

*Demostración.* Sea $\sigma$ el intercambio de los colores $T$ y $F$, que deja fijo a $B$.

1. Aplicar $\sigma$ a un coloreo válido da otro coloreo válido, porque solo renombra colores.
2. Las aristas de los dos O no mencionan la paleta, y el final del gadget cambiado, $(r_2, T), (r_2, B)$, es el del correcto, $(r_2, F), (r_2, B)$, con $T$ y $F$ intercambiados. Así que el gadget cambiado es el correcto con los nombres $T$ y $F$ intercambiados. El script lo comprueba comparando las listas de aristas.
3. Entonces el gadget cambiado se colorea en el caso $(a, b, c)$ si y solo si el correcto se colorea en $(\sigma a, \sigma b, \sigma c)$. Por el lema 5, eso pasa si y solo si alguno de $\sigma a, \sigma b, \sigma c$ es $T$, es decir, si alguno de $a, b, c$ es $F$. $\blacksquare$

**Qué pasa dentro.** Sin las dos aristas finales, los colores posibles de $r_2$ son solo $T$ en el caso TTT, solo $F$ en el caso FFF, y los tres colores en los otros seis casos. Es el lema 4(a) aplicado dos veces: con entradas iguales, cada O copia el color a la salida. El gadget correcto exige $r_2 = T$ y descarta solo el caso FFF. El cambiado exige $r_2 = F$ y descarta solo el caso TTT.

## Fórmulas con todos los literales positivos

**La reducción responde "sí" para toda fórmula con todos los literales positivos.**

Se colorean todos los literales positivos $x$ con $F$ y sus negaciones $\lnot x$ con $T$. Las aristas $x$–$\lnot x$, $x$–$B$ y $\lnot x$–$B$ se cumplen. Cada cláusula solo tiene literales positivos, así que su gadget está en el caso FFF, que el gadget cambiado colorea. Los gadgets no interfieren entre sí, como en el teorema 6, y el grafo se colorea.

La respuesta "sí" es **correcta**: una fórmula con todos los literales positivos se satisface siempre, poniendo todas las variables en verdadero. Pero el coloreo dice otra cosa. Si se lee la asignación como en el capítulo, con $x$ verdadera si su vértice es $T$, sale "todas falsas", que no satisface ninguna cláusula. El "sí" llega por la razón equivocada.

**De hecho, la reducción cambiada acierta en toda fórmula.** El paso 2 de la demostración también vale para el grafo completo: la paleta y los gadgets de variable no cambian si se intercambian $T$ y $F$. Así que el grafo de la reducción cambiada es el de la reducción correcta con los vértices $T$ y $F$ renombrados, que es un grafo isomorfo. Por lo tanto, se colorea exactamente cuando el original, y la respuesta es siempre la correcta. Lo que cambia es la lectura: hay que tomar $x$ verdadera si su vértice es $F$. Con esa lectura, cada gadget dice "algún literal es verdadero", que es lo correcto.

**Comprobación.**

- Las 100 fórmulas al azar con todos los literales positivos dan "sí", que es lo correcto.
- En $(x_1 \lor x_2 \lor x_3)(x_2 \lor x_3 \lor x_4)(x_1 \lor x_3 \lor x_4)$ hay coloreo con todos los positivos en $F$.
- La reducción cambiada acierta en 150 fórmulas generales con 3 variables (29 insatisfacibles) y en 100 con 3 a 5 variables y 4 a 14 cláusulas (1 insatisfacible), comparando con la fuerza bruta.

**Conclusión.** El gadget cambiado se equivoca en TTT, donde colorea de menos, y en FFF, donde colorea de más, y acierta en los otros seis casos. Es el gadget correcto con los colores $T$ y $F$ intercambiados, así que implementa $(\lnot a \lor \lnot b \lor \lnot c)$. Con todos los literales positivos, la reducción responde "sí" coloreando todos los literales con $F$. Esa respuesta es correcta, pero la asignación que se lee del coloreo no satisface la fórmula. En general la reducción sigue acertando, porque produce un grafo isomorfo al original; lo que se rompe es la lectura de la asignación, no la respuesta. Por eso conviene comprobar el gadget por casos, como pide la §11: el error en los casos es real, aunque la respuesta final no lo muestre.

## Código

`extra 07/generate.py` enumera los coloreos de los dos gadgets en los 8 casos y los colores posibles de $r_2$. También comprueba que el gadget cambiado es el correcto con $T$ y $F$ intercambiados, y corre la reducción completa con un 3-coloreo por vuelta atrás. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_casos.png` (los casos equivocados).** Los coloreos por caso de los dos gadgets. El cambiado acierta en verde, colorea de más en FFF, en rojo, y colorea de menos en TTT, con 0 coloreos.

**`fig2_reduccion.png` (fórmulas con todos los literales positivos).** La reducción cambiada sobre fórmulas con todos los literales positivos y sobre fórmulas generales: acierta en todas.
