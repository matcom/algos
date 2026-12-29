# Pregunta 6: 

Demuestra que 3-SAT sigue siendo NP-completo si cada variable aparece a lo sumo tres veces en la fórmula, permitiendo cláusulas de dos o tres literales. Pista: reemplaza las apariciones de una variable por copias distintas, y obliga a las copias a valer lo mismo con cláusulas de dos literales.

---

**El problema.** 3-SAT-3: fórmulas en FNC con cláusulas de 2 o 3 literales, en las que cada variable aparece a lo sumo tres veces (contando sus apariciones positivas y negativas). Se reduce desde 3-SAT, que es NP-completo (Corolario 5 del capítulo).

## Está en NP

Una instancia de 3-SAT-3 es una fórmula de SAT, y una asignación que la satisface es un certificado que se comprueba en tiempo lineal.

## La reducción

Sea $\varphi$ una fórmula de 3-SAT con variables $x_1, \dots, x_n$, y sea $k$ el número de apariciones de una variable $x$.

- Si $k \le 1$, $x$ se deja como está.
- Si $k \ge 2$, se crean $k$ copias $x^{(1)}, \dots, x^{(k)}$, la aparición $i$-ésima de $x$ se reemplaza por $x^{(i)}$ (con su mismo signo), y se agrega el **ciclo**

$$(\lnot x^{(1)} \lor x^{(2)})\,(\lnot x^{(2)} \lor x^{(3)})\,\cdots\,(\lnot x^{(k-1)} \lor x^{(k)})\,(\lnot x^{(k)} \lor x^{(1)}),$$

es decir, las implicaciones $x^{(1)} \to x^{(2)} \to \cdots \to x^{(k)} \to x^{(1)}$.

Sea $\varphi'$ el resultado.

**Forma.** Las cláusulas originales siguen teniendo 3 literales (o los que tenían), y las del ciclo tienen 2. Cada copia aparece exactamente tres veces: una en su cláusula original, una como $\lnot x^{(i)}$ y una como $x^{(i)}$ en el ciclo. Con $k = 2$ el ciclo es $(\lnot x^{(1)} \lor x^{(2)})(\lnot x^{(2)} \lor x^{(1)})$, y cada copia también aparece tres veces.

**Tamaño.** Si $\varphi$ tiene $m$ cláusulas y $L \le 3m$ apariciones en total, $\varphi'$ tiene a lo sumo $L$ variables y $m + L$ cláusulas. Se escribe en tiempo lineal.

**Lema.** Una asignación satisface el ciclo de $x$ si y solo si da el mismo valor a todas las copias de $x$.

*Demostración.*

(⇐) Si todas valen lo mismo, cada cláusula $(\lnot x^{(i)} \lor x^{(i+1)})$ es $(\lnot v \lor v)$, que es verdadera.

(⇒) Si alguna copia es verdadera, las implicaciones del ciclo la propagan a la siguiente, y así a todas, porque el ciclo pasa por todas. Así que, o todas son falsas, o todas son verdaderas. $\square$

**Teorema.** $\varphi$ es satisfacible si y solo si $\varphi'$ es satisfacible. Así que 3-SAT $\le_p$ 3-SAT-3, y 3-SAT-3 es NP-completo.

*Demostración.*

(⇒) Si $\alpha$ satisface $\varphi$, se da a cada copia $x^{(i)}$ el valor $\alpha(x)$. Por el Lema los ciclos se cumplen, y cada cláusula original con copias tiene, literal por literal, los mismos valores que en $\alpha$, así que es verdadera.

(⇐) Si $\beta$ satisface $\varphi'$, por el Lema todas las copias de $x$ tienen el mismo valor, que llamamos $\alpha(x)$. Cada cláusula de $\varphi$ tiene en $\alpha$ los mismos valores que su versión con copias en $\beta$, así que es verdadera. $\blacksquare$

El Lema da algo más: los modelos de $\varphi'$ y los de $\varphi$ están en biyección, porque las copias quedan forzadas a valer lo mismo.

**Por qué tres y no dos.** Con a lo sumo dos apariciones por variable, SAT está en P (ejercicio 10). El ciclo usa justo dos apariciones de cada copia, y la tercera es la que la conecta con su cláusula. Ese es el mínimo para que la construcción funcione.

**Ejemplo.** $\varphi = (x \lor y \lor z)(\lnot x \lor y \lor \lnot z)(x \lor \lnot y \lor z)(\lnot x \lor \lnot y \lor \lnot z)$: cada variable aparece 4 veces. $\varphi'$ tiene 12 variables (4 copias de cada una), las 4 cláusulas con copias, como $(x_1 \lor y_1 \lor z_1)(\lnot x_2 \lor y_2 \lor \lnot z_2) \cdots$, y 12 cláusulas de ciclo. Las dos fórmulas tienen 4 modelos.

**Comprobación.** Se probaron 600 fórmulas 3-SAT al azar, 540 satisfacibles y 60 no; las insatisfacibles son las 8 cláusulas sobre $x$, $y$ y $z$:

- en ninguna $\varphi'$ hay una variable con más de 3 apariciones ni una cláusula que no tenga 2 o 3 literales;
- la satisfacibilidad de $\varphi$ (fuerza bruta) y la de $\varphi'$ (DPLL) coinciden siempre;
- en las 401 cuya $\varphi'$ tiene a lo sumo 16 variables, el número de modelos es el mismo.

Con $m = 160$ cláusulas y $L = 480$ apariciones, $\varphi'$ tiene 480 variables y 640 cláusulas: $L$ y $m + L$.

**Conclusión.** Cada aparición de una variable se convierte en una copia nueva, y un ciclo de implicaciones $x^{(1)} \to \cdots \to x^{(k)} \to x^{(1)}$, con cláusulas de dos literales, obliga a todas las copias a valer lo mismo. Cada copia aparece tres veces, la fórmula crece linealmente y la satisfacibilidad se conserva. Así que 3-SAT con a lo sumo tres apariciones por variable sigue siendo NP-completo.

## Código

`extra 06/generate.py` implementa la transformación. Comprueba la forma de la fórmula resultante, la equisatisfacibilidad (fuerza bruta y DPLL) y la igualdad del número de modelos en fórmulas al azar, y mide el tamaño. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_copias.png` (el ejemplo).** La fórmula del ejemplo, sus cláusulas con copias y los tres ciclos de implicaciones.

**`fig2_tamano.png` (tamaño).** Variables y cláusulas de $\varphi'$ contra las apariciones $L$ de $\varphi$, sobre las rectas $L$ y $4L/3$.
