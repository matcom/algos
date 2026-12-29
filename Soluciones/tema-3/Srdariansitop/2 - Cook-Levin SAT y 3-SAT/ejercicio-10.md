# Pregunta 10: 

Demuestra que SAT está en P si cada variable aparece a lo sumo dos veces en la fórmula. Separa el caso de dos apariciones con el mismo signo del de signos opuestos, y en el segundo junta las dos cláusulas en una sin la variable. Demuestra que eso no cambia la satisfacibilidad y que el proceso es polinomial.

---

**Notación.** $\varphi$ es una FNC con variables $x_1, \dots, x_n$ y $L$ literales en total, en la que cada variable aparece a lo sumo dos veces. Una cláusula es un conjunto de literales: los repetidos se juntan, y una cláusula que contiene $x$ y $\lnot x$ es verdadera con toda asignación (tautológica) y se borra. La cláusula vacía es falsa con toda asignación.

## El algoritmo

Se recorren las variables una por una. Para cada $x$ que todavía aparece:

1. **Un solo signo** (una aparición, o dos con el mismo signo). Se fija $x$ para hacer verdaderos esos literales y se borran las cláusulas que los contienen. Es la regla del literal puro.
2. **Dos apariciones con signos opuestos**, en cláusulas distintas $(x \lor A)$ y $(\lnot x \lor B)$. Las dos se reemplazan por $(A \lor B)$, que ya no tiene $x$. Es la resolución sobre $x$. Si $A \lor B$ es tautológica se borra, y si es la cláusula vacía la fórmula es insatisfacible. Que las dos apariciones estén en la misma cláusula no puede pasar: esa cláusula sería tautológica y ya se habría borrado.

Si el recorrido termina sin la cláusula vacía, ya no quedan cláusulas, porque cada cláusula restante tendría alguna variable sin procesar, y se responde "satisfacible".

## Los pasos no cambian la satisfacibilidad

**Lema 1 (literal puro).** Si $x$ aparece solo como $x$, entonces $\varphi$ es satisfacible si y solo si lo es $\varphi'$, que es $\varphi$ sin las cláusulas que contienen $x$.

*Demostración.* (⇒) Una asignación que satisface $\varphi$ satisface cada cláusula de $\varphi'$, porque $\varphi' \subseteq \varphi$. (⇐) Si $\alpha$ satisface $\varphi'$, que no menciona $x$, la extensión con $x = $ verdadero satisface además las cláusulas borradas, que contienen $x$. Con $\lnot x$ es igual, poniendo $x = $ falso. $\square$

**Lema 2 (resolución).** Sean $(x \lor A)$ y $(\lnot x \lor B)$ las únicas cláusulas con $x$, y sea $\varphi'$ el resultado de reemplazarlas por $(A \lor B)$. Entonces $\varphi$ es satisfacible si y solo si $\varphi'$ lo es.

*Demostración.*

(⇒) Sea $\alpha$ que satisface $\varphi$. Si $\alpha(x)$ es verdadera, $(\lnot x \lor B)$ obliga a que $B$ sea verdadera. Si es falsa, $(x \lor A)$ obliga a que lo sea $A$. En los dos casos, $A \lor B$ es verdadera, y las demás cláusulas de $\varphi'$ están en $\varphi$.

(⇐) Sea $\alpha$ que satisface $\varphi'$, que no menciona $x$. Si $A$ es verdadera en $\alpha$, se pone $x = $ falso: $(x \lor A)$ se cumple por $A$, y $(\lnot x \lor B)$ por $\lnot x$. Si no, $B$ es verdadera, porque $A \lor B$ lo es, y se pone $x = $ verdadero: $(x \lor A)$ se cumple por $x$, y $(\lnot x \lor B)$ por $B$. Las demás cláusulas no mencionan $x$. $\square$

La demostración de (⇐) también dice cómo **reconstruir** una asignación: se deshacen los pasos en orden inverso, y en cada resolución se elige $x$ según si $A$ ya es verdadera.

**Lema 3 (invariante).** Después de cada paso, toda variable sigue apareciendo a lo sumo dos veces.

*Demostración.* Borrar cláusulas no agrega apariciones. En la resolución, cada literal de $A \lor B$ estaba en $(x \lor A)$ o en $(\lnot x \lor B)$, que se borran, así que ninguna variable gana apariciones; puede perder alguna si un literal estaba en $A$ y en $B$ y se junta. $\square$

Por el Lema 3, al llegar a cada variable se está siempre en el caso 1 o en el caso 2.

**Teorema.** SAT restringido a fórmulas con cada variable a lo sumo dos veces está en P.

*Demostración.* Por los Lemas 1 y 2, cada paso conserva la satisfacibilidad, y por el Lema 3 cada variable cae en uno de los dos casos. Si aparece la cláusula vacía, la fórmula del momento es insatisfacible, y por lo tanto también $\varphi$. Si no, al final no queda ninguna cláusula, la fórmula vacía es satisfacible, y por lo tanto también $\varphi$.

*Costo.* Cada variable se procesa una vez: a lo sumo $n$ pasos. En cada paso, con un índice de apariciones por variable, se encuentran las dos cláusulas y se escribe $A \lor B$, cuyo tamaño es menor que el de las dos cláusulas borradas, así que el tamaño total de la fórmula nunca crece y queda $\le L$. Cada paso cuesta $O(L)$, y el total es $O(nL)$, polinomial. $\blacksquare$

**Ejemplo.** $(x_1 \lor x_2)(\lnot x_1 \lor x_3)(\lnot x_2 \lor \lnot x_3)(x_4)(\lnot x_4 \lor x_5)$:

- $x_1$, con signos opuestos: $(x_1 \lor x_2)$ y $(\lnot x_1 \lor x_3)$ se juntan en $(x_2 \lor x_3)$.
- $x_2$, con signos opuestos: $(x_2 \lor x_3)$ y $(\lnot x_2 \lor \lnot x_3)$ dan $(x_3 \lor \lnot x_3)$, tautológica, que se borra.
- $x_3$: ya no aparece.
- $x_4$, con signos opuestos: $(x_4)$ y $(\lnot x_4 \lor x_5)$ dan $(x_5)$.
- $x_5$, puro: $x_5 = 1$, y no queda nada. Satisfacible.

Deshaciendo los pasos: $x_5 = 1$, $x_3 = 0$ (libre), $x_2 = 1$ (porque $A = \{x_3\}$ es falsa), $x_4 = 1$ (porque $A = \varnothing$) y $x_1 = 0$ (porque $A = \{x_2\}$ es verdadera). Esta asignación satisface las 5 cláusulas. En cambio, $(x_1)(\lnot x_1 \lor x_2)(\lnot x_2)$ da $(x_2)$ y después la cláusula vacía: insatisfacible.

**Comprobación.**

- En 2 400 fórmulas al azar con $n$ de 1 a 12 y cada variable a lo sumo dos veces, la decisión coincide con la fuerza bruta en todas, y cada asignación reconstruida satisface su fórmula.
- Ninguna variable llegó a tener más de 2 apariciones en el momento de procesarla: es el Lema 3.
- La fracción de satisfacibles va de 0.82 con $n = 1$ a 0.70 con $n = 12$.
- Con fórmulas de 1 727 a 509 966 literales, el tiempo va de 1.4 a 903.9 ms: entre 753 y 1 772 ns por literal. Crece algo más que linealmente, dentro de la cota polinomial $O(nL)$ demostrada; en fórmulas al azar las cláusulas resueltas son cortas y cada paso es barato.

**Conclusión.** Con a lo sumo dos apariciones por variable, cada variable es pura, y se fija y borra sus cláusulas, o aparece una vez con cada signo, y la resolución junta sus dos cláusulas en una sin ella. Los dos pasos conservan la satisfacibilidad, no aumentan las apariciones de ninguna variable y eliminan una variable cada uno. Así que en a lo sumo $n$ pasos de costo $O(L)$ se decide la fórmula y se reconstruye una asignación. Con tres apariciones el problema ya es NP-completo (ejercicio 6).

## Código

`extra 10/generate.py` implementa el algoritmo con índice de apariciones y la reconstrucción de la asignación, lo compara con la fuerza bruta en fórmulas al azar y mide el tiempo. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_tiempo.png` (costo).** El tiempo contra los literales de la fórmula, en escala log-log, junto a una recta proporcional al tamaño.

**`fig2_pasos.png` (comprobación).** Para cada $n$, el promedio de pasos de literal puro y de resolución, y la fracción de fórmulas satisfacibles.
