# Pregunta 1: 

**[traza]** El árbol tiene los vértices $0, \dots, 8$, raíz $0$, y estos padres: $\text{padre}(1) = \text{padre}(2) = 0$, $\text{padre}(3) = \text{padre}(4) = 1$, $\text{padre}(5) = 3$, $\text{padre}(6) = 4$, $\text{padre}(7) = 5$, $\text{padre}(8) = 7$. Los pesos de $0$ a $8$ son $7, 4, 2, 8, 1, 7, 7, 1, 8$. Calcula a mano $\text{tom}$ y $\text{no}$ de cada vértice, reconstruye el conjunto óptimo y calcula lo que devuelve la variante con error de §5.

---

## Modelo

El árbol, con raíz 0:

| vértice | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| padre | — | 0 | 0 | 1 | 1 | 3 | 4 | 5 | 7 |
| peso $w$ | 7 | 4 | 2 | 8 | 1 | 7 | 7 | 1 | 8 |
| hijos | 1, 2 | 3, 4 | — | 5 | 6 | 7 | — | 8 | — |

Las hojas son 2, 6 y 8. Se usan las recurrencias de §3:

$$\text{tom}(v) = w(v) + \sum_{c} \text{no}(c), \qquad \text{no}(v) = \sum_{c} \max\big(\text{tom}(c), \text{no}(c)\big),$$

con $\text{tom} = w(v)$ y $\text{no} = 0$ en una hoja. Como $\text{padre}(v) < v$, se recorren los vértices de 8 a 0.

## Calcula tom y no de cada vértice

| $v$ | hijos | $\text{tom}(v)$ | $\text{no}(v)$ |
|---|---|---|---|
| 8 | — | $8$ | $0$ |
| 7 | 8 | $1 + 0 = 1$ | $\max(8, 0) = 8$ |
| 6 | — | $7$ | $0$ |
| 5 | 7 | $7 + 8 = 15$ | $\max(1, 8) = 8$ |
| 4 | 6 | $1 + 0 = 1$ | $\max(7, 0) = 7$ |
| 3 | 5 | $8 + 8 = 16$ | $\max(15, 8) = 15$ |
| 2 | — | $2$ | $0$ |
| 1 | 3, 4 | $4 + 15 + 7 = 26$ | $\max(16, 15) + \max(1, 7) = 23$ |
| 0 | 1, 2 | $7 + 23 + 0 = 30$ | $\max(26, 23) + \max(2, 0) = 28$ |

La respuesta es $\max(\text{tom}(0), \text{no}(0)) = \max(30, 28) = 30$, que coincide con la fuerza bruta del capítulo sobre los $2^9 = 512$ subconjuntos.

## Reconstruye el conjunto óptimo

Se baja desde la raíz con la regla de §3: $v$ entra si su padre no entró y $\text{tom}(v) > \text{no}(v)$. En este árbol ningún vértice tiene $\text{tom} = \text{no}$, así que la regla no tiene que desempatar.

| $v$ | ¿padre dentro? | $\text{tom}$ vs. $\text{no}$ | decisión |
|---|---|---|---|
| 0 | (raíz) | $30 > 28$ | **entra** |
| 1 | sí (0) | — | fuera |
| 2 | sí (0) | — | fuera |
| 3 | no (1) | $16 > 15$ | **entra** |
| 4 | no (1) | $1 < 7$ | fuera |
| 5 | sí (3) | — | fuera |
| 6 | no (4) | $7 > 0$ | **entra** |
| 7 | no (5) | $1 < 8$ | fuera |
| 8 | no (7) | $8 > 0$ | **entra** |

El conjunto óptimo es $\{0, 3, 6, 8\}$, con peso $7 + 8 + 7 + 8 = 30$. Es independiente: ningún par es padre e hijo. Tiene dos lugares donde un vértice y su hijo quedan **los dos fuera**: el 1 y su hijo 4 (para tomar el 6), y el 5 y su hijo 7 (para tomar el 8).

## Lo que devuelve la variante con error de §5

La variante cambia la segunda fórmula por $\text{no}(v) = \sum_c \text{tom}(c)$: "si no tomo $v$, tomo a todos sus hijos".

| $v$ | $\text{tom}(v)$ | $\text{no}(v)$ variante | ¿igual a la correcta? |
|---|---|---|---|
| 8 | $8$ | $0$ | sí |
| 7 | $1$ | $\text{tom}(8) = 8$ | sí |
| 6 | $7$ | $0$ | sí |
| 5 | $7 + 8 = 15$ | $\text{tom}(7) = 1$ | **no** (era 8) |
| 4 | $1$ | $\text{tom}(6) = 7$ | sí |
| 3 | $8 + 1 = 9$ | $\text{tom}(5) = 15$ | **no** (era $16 \mid 15$) |
| 2 | $2$ | $0$ | sí |
| 1 | $4 + 15 + 7 = 26$ | $\text{tom}(3) + \text{tom}(4) = 9 + 1 = 10$ | **no** (era 23) |
| 0 | $7 + 10 + 0 = 17$ | $\text{tom}(1) + \text{tom}(2) = 26 + 2 = 28$ | **no** (era 30 \| 28) |

La variante devuelve $\max(17, 28) = \mathbf{28}$, en lugar de 30.

**Por qué.** El óptimo necesita dejar fuera a dos vértices seguidos en dos lugares, y la variante lo prohíbe.

- **El 5 y el 7.** Con el 5 fuera, la variante obliga a tomar el 7, de peso 1, y pierde el 8. Su $\text{no}(5) = 1$ en vez de 8, y por eso $\text{tom}(3) = 9$ en vez de 16.
- **El 1 y el 4.** Con el 1 fuera, la variante obliga a tomar el 3 y el 4. Pero el 4 pesa 1 y bloquea al 6, que pesa 7, y el 3 arrastra el error anterior. Su $\text{no}(1) = 10$ en vez de 23.

Con eso, $\text{tom}(0)$ cae de 30 a 17, y gana $\text{no}(0) = 28$: es el conjunto $\{1, 2, 5, 6, 8\}$, que es independiente y pesa $4 + 2 + 7 + 7 + 8 = 28$. Es una solución válida pero no óptima, como predice §5: la variante solo contempla el caso "contiene a $c_i$" en la cota superior de $\text{no}(v)$.

**Conclusión.** Los valores son $\text{tom} = (30, 26, 2, 16, 1, 15, 7, 1, 8)$ y $\text{no} = (28, 23, 0, 15, 7, 8, 0, 8, 0)$ para los vértices 0 a 8. El óptimo es $\{0, 3, 6, 8\}$, de peso 30. La variante con error devuelve 28, porque no puede dejar fuera a la vez al 1 y al 4, ni al 5 y al 7.

## Código

`extra 01/generate.py` usa `hijos_de`, `fuerza_bruta`, `conjunto_independiente` y `reconstruir` del capítulo, y la variante de §5 (separada en una función que devuelve también las tablas). Imprime cada valor, el conjunto reconstruido y el resultado de la fuerza bruta. La salida queda en `salida.txt`, y las tablas de arriba salen de ella.

**`fig1_tom_no.png` (Calcula tom y no, y reconstruye).** El árbol con $\text{tom} \mid \text{no}$ al lado de cada vértice, y en verde el conjunto óptimo $\{0, 3, 6, 8\}$.

**`fig2_de_abajo_arriba.gif` (Calcula tom y no).** El cálculo vértice por vértice, de 8 a 0. En cada cuadro, el vértice que se calcula está en naranja, y el título muestra la cuenta con los valores de sus hijos.

**`fig3_variante_con_error.png` (La variante con error).** La DP correcta al lado de la variante. Los vértices cuyos valores cambian (5, 3, 1 y 0) están marcados en rojo.
