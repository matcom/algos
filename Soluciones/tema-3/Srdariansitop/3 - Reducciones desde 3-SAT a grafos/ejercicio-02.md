# Pregunta 2: 

Implementa la enumeración de la §7 de forma que, para cada una de las 12 aristas del gadget, construya el gadget sin esa arista y diga en cuáles de los 8 casos cambia la respuesta. ¿Hay aristas que sobran? Para cada una que sobre, explica con el lema 4 por qué, y di si la demostración del lema 5 la usaba.

---

**Notación.** El gadget de la §7 tiene seis vértices internos y 12 aristas:

- *Primer O*: el triángulo $p_1 q_1 r_1$, con las entradas $(p_1, a)$ y $(q_1, b)$.
- *Segundo O*: el triángulo $p_2 q_2 r_2$, con las entradas $(p_2, r_1)$ y $(q_2, c)$.
- *Final*: $(r_2, F)$ y $(r_2, B)$.

Un **caso** es un valor de $(a, b, c)$ en $\{T, F\}^3$, con la paleta $T, F, B$ fija. La respuesta del caso es si los seis internos se pueden colorear. Con el gadget completo, los coloreos (de $3^6 = 729$) son 4, 2, 4, 2, 4, 2, 2 y 0 para TTT, TTF, TFT, TFF, FTT, FTF, FFT y FFF: solo FFF no se colorea, como pide el lema 5.

## La enumeración

Para cada arista se construye el gadget sin ella y se cuentan los coloreos de los 8 casos. Antes, una observación que reduce el trabajo:

**Observación.** Quitar una arista solo puede agregar coloreos: un coloreo válido sigue siéndolo con una restricción menos. Así que los siete casos con algún T siguen coloreándose, y el único que puede cambiar es FFF, que puede pasar de 0 coloreos a alguno.

El resultado (coloreos de 729, en el orden de arriba):

| arista quitada | TTT | TTF | TFT | TFF | FTT | FTF | FFT | FFF | cambia |
|---|---|---|---|---|---|---|---|---|---|
| $(p_1, q_1)$ | 10 | 5 | 7 | 3 | 7 | 3 | 7 | 2 | FFF |
| $(q_1, r_1)$ | 6 | 3 | 9 | 5 | 7 | 3 | 5 | 2 | FFF |
| $(p_1, r_1)$ | 6 | 3 | 7 | 3 | 9 | 5 | 5 | 2 | FFF |
| $(p_1, a)$ | 6 | 3 | 5 | 2 | 6 | 3 | 5 | 2 | FFF |
| $(q_1, b)$ | 6 | 3 | 6 | 3 | 5 | 2 | 5 | 2 | FFF |
| $(p_2, q_2)$ | 8 | 4 | 8 | 4 | 8 | 4 | 4 | 2 | FFF |
| $(q_2, r_2)$ | 4 | 6 | 4 | 6 | 4 | 6 | 2 | 2 | FFF |
| $(p_2, r_2)$ | 4 | 2 | 8 | 4 | 8 | 4 | 6 | 2 | FFF |
| $(p_2, r_1)$ | 4 | 2 | 6 | 3 | 6 | 3 | 4 | 2 | FFF |
| $(q_2, c)$ | 4 | 4 | 4 | 4 | 4 | 4 | 2 | 2 | FFF |
| $(r_2, F)$ | 4 | 4 | 6 | 6 | 6 | 6 | 4 | 4 | FFF |
| $(r_2, B)$ | 4 | 4 | 6 | 4 | 6 | 4 | 4 | 0 | ninguno |

Once de las 12 aristas son necesarias: sin cualquiera de ellas FFF se colorea, y la reducción diría "sí" a fórmulas insatisfacibles. **Sobra una sola: $(r_2, B)$.** Tampoco hay dos aristas que se puedan quitar a la vez sin cambiar algún caso.

## Por qué sobra $(r_2, B)$

**Afirmación.** Sin la arista $(r_2, B)$, el gadget sigue coloreándose exactamente en los siete casos con algún T.

*Demostración.* Los siete casos con algún T se siguen coloreando, por la Observación. Queda el caso FFF:

1. El primer O tiene las entradas $a = b = F$. Por el lema 4(a), todo coloreo da $r_1 = F$. Esto usa el triángulo $p_1 q_1 r_1$ y las aristas $(p_1, a)$ y $(q_1, b)$: $p_1 \ne F$ y $q_1 \ne F$ obligan a que $\{p_1, q_1\} = \{T, B\}$, y $r_1$ toma el color que queda.
2. El segundo O tiene las entradas $r_1 = F$ y $c = F$. Por el lema 4(a) otra vez, $r_2 = F$.
3. La arista $(r_2, F)$ prohíbe $r_2 = F$, así que no hay coloreo.

El paso 3 usa solo $(r_2, F)$. El script lo confirma: en el caso FFF, sin ninguna de las dos aristas de $r_2$, el único color posible de $r_2$ es F. La arista $(r_2, B)$ prohíbe un color, B, que en el caso FFF nunca aparece. $\square$

**Por qué las otras once no sobran.** Cada una sostiene uno de los tres pasos. Sin una arista de un triángulo, ese O ya no fuerza su salida a F: el color de $r$ deja de quedar determinado por los de $p$ y $q$. Sin una arista de entrada, $p$ o $q$ puede tomar el color F. Y sin $(r_2, F)$, el paso 3 desaparece.

**¿La usaba la demostración del lema 5?** La demostración dice que en el caso FFF $r_2$ queda F, y eso contradice que $r_2$ es vecino de F y de B. La contradicción solo necesita $(r_2, F)$. En el gadget completo $(r_2, B)$ obliga a $r_2$ a ser T, y la otra dirección del lema construye coloreos con $r_2 = T$, que siguen siendo válidos sin esa arista. Así que la demostración menciona $(r_2, B)$, pero no la necesita: sin ella, el lema 5 se demuestra igual, con $r_2 \in \{T, B\}$ en lugar de $r_2 = T$.

Quitarla solo cambia el número de coloreos, porque $r_2$ puede tomar también el color B: crece en seis casos, y en TTF, TFF, FTF y FFT se duplica.

**Conclusión.** Al quitar una arista, el único caso que puede cambiar es FFF. Cambia con 11 de las 12 aristas: sin cualquiera de ellas, los dos O no fuerzan $r_1 = r_2 = F$, o la última arista no lo prohíbe. La única que sobra es $(r_2, B)$, porque en el caso FFF el lema 4(a) ya fuerza $r_2 = F$, y basta $(r_2, F)$ para la contradicción. La demostración del lema 5 la menciona, pero no la necesita.

## Código

`extra 02/generate.py` enumera los 729 coloreos de los internos en los 8 casos, para el gadget completo y para cada gadget con una arista menos. También prueba todos los pares de aristas y los colores posibles de $r_2$ en el caso FFF. La salida está en `salida.txt`. La comprobación respalda el razonamiento, pero no lo sustituye.

**`fig1_tabla.png` (la enumeración).** La tabla de coloreos por arista quitada y por caso. El caso FFF en naranja es el que cambia; la última fila, la de $(r_2, B)$, no cambia.

**`fig2_r2.png` (por qué sobra $(r_2, B)$).** Coloreos por caso del gadget completo, sin $(r_2, B)$ y sin $(r_2, F)$. Sin $(r_2, B)$ crecen los números pero FFF sigue en 0; sin $(r_2, F)$, FFF tiene 4.
