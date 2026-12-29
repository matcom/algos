# Pregunta 9: 

En EXACTAMENTE-UNO-3SAT una cláusula de tres literales se cumple si tiene exactamente uno verdadero. Demuestra que es NP-completo reduciendo desde 3-SAT, con un número fijo de cláusulas y variables nuevas por cláusula. Comprueba tu gadget con fuerza bruta sobre los 8 casos de la cláusula original.

---

**El problema.** Una instancia de EXACTAMENTE-UNO-3SAT es una conjunción de cláusulas de tres literales, y una asignación la cumple si cada cláusula tiene **exactamente un** literal verdadero. Escribimos $R(\ell_1, \ell_2, \ell_3)$ para una cláusula.

## Está en NP

Una asignación es el certificado. Se cuentan los literales verdaderos de cada cláusula en tiempo lineal.

## El gadget

Para la cláusula $(x \lor y \lor z)$ de 3-SAT, donde $x$, $y$ y $z$ son literales, se agregan cuatro variables nuevas $a, b, c, d$, propias de esa cláusula, y tres cláusulas:

$$R(\lnot x, a, b)\ \land\ R(b, y, c)\ \land\ R(c, d, \lnot z).$$

Es un número fijo por cláusula: 3 cláusulas y 4 variables nuevas.

**Lema.** Para cada valor de $(x, y, z)$, hay una extensión $(a, b, c, d)$ que cumple las tres cláusulas si y solo si $x \lor y \lor z$ es verdadera.

*Demostración.* $R(b, y, c)$ dice que exactamente uno de $b$, $y$, $c$ es verdadero. Hay tres casos.

1. *$y$ verdadero.* Entonces $b = c = 0$. $R(\lnot x, a, 0)$ pide exactamente uno entre $\lnot x$ y $a$, es decir, $a = x$. $R(0, d, \lnot z)$ pide $d = z$. La extensión existe y es única.
2. *$y$ falso y $b$ verdadero* (así que $c = 0$). $R(\lnot x, a, 1)$ pide $\lnot x = 0$ y $a = 0$, es decir, $x$ verdadero. $R(0, d, \lnot z)$ da $d = z$. Este caso es posible si y solo si $x$ es verdadero.
3. *$y$ falso y $c$ verdadero* (así que $b = 0$). $R(1, d, \lnot z)$ pide $d = 0$ y $\lnot z = 0$, es decir, $z$ verdadero. $R(\lnot x, a, 0)$ da $a = x$. Este caso es posible si y solo si $z$ es verdadero.

Así que hay extensión si y solo si $y$, $x$ o $z$ es verdadero. $\square$

**La fuerza bruta sobre los 8 casos** confirma el Lema, con el número de extensiones $(a\,b\,c\,d)$:

| $x\,y\,z$ | $x \lor y \lor z$ | extensiones |
|---|---|---|
| 000 | 0 | ninguna |
| 001 | 1 | 0010 |
| 010 | 1 | 0000 |
| 011 | 1 | 0001 |
| 100 | 1 | 0100 |
| 101 | 1 | 0101, 1010 |
| 110 | 1 | 1000 |
| 111 | 1 | 1001 |

Hay dos extensiones solo en $x\,y\,z = 101$, donde valen los casos 2 y 3 a la vez. Como $x$, $y$ y $z$ son literales, el gadget funciona con cualquier combinación de signos en la cláusula original: el script lo comprueba en los $8 \times 8 = 64$ casos.

## La reducción

**Teorema.** 3-SAT $\le_p$ EXACTAMENTE-UNO-3SAT, así que EXACTAMENTE-UNO-3SAT es NP-completo.

*Demostración.* Cada cláusula de $\varphi$, con exactamente tres literales (ejercicio 5), se reemplaza por su gadget, con variables nuevas propias. La instancia tiene $n + 4m$ variables y $3m$ cláusulas, y se escribe en tiempo lineal.

(⇒) Si $\alpha$ satisface $\varphi$, cada cláusula es verdadera, y por el Lema su gadget tiene una extensión. Como las variables nuevas de cada gadget son propias, las extensiones se eligen de forma independiente, y juntas cumplen la instancia.

(⇐) Si $\beta$ cumple la instancia, cumple cada gadget, y por el Lema, la restricción de $\beta$ a las variables originales hace verdadera cada cláusula de $\varphi$. $\blacksquare$

**Comprobación.**

- La fuerza bruta sobre los 8 casos, con los 8 signos de la cláusula original: 0 fallos.
- 150 fórmulas al azar con 3 variables y 1 a 8 cláusulas (15 insatisfacibles) y 150 con 4 variables, comparadas por fuerza bruta con la instancia de exactamente-uno: 0 fallos.
- 60 fórmulas de hasta 3 cláusulas, buscando sobre **todas** las variables de la instancia (hasta 15): 0 fallos.
- De las 8 elecciones de signo para $x$, $y$ y $z$ en esta forma de gadget, solo funciona la del enunciado: $\lnot x$, $y$, $\lnot z$.

**Conclusión.** Las tres cláusulas $R(\lnot x, a, b) \land R(b, y, c) \land R(c, d, \lnot z)$, con cuatro variables nuevas, tienen una extensión exactamente cuando $x \lor y \lor z$. La cláusula del medio elige cuál de $b$, $y$, $c$ es el verdadero, y las de los extremos solo aceptan $b$ si $x$ es verdadero, y $c$ si $z$ lo es. Aplicado a cada cláusula con variables propias, da una reducción lineal desde 3-SAT, y EXACTAMENTE-UNO-3SAT es NP-completo.

## Código

`extra 09/generate.py` implementa el gadget y la reducción. Recorre los 8 casos (y los 64 con signos), compara 3-SAT con exactamente-uno por fuerza bruta en fórmulas al azar y prueba las 8 elecciones de signo del gadget. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_ocho_casos.png` (la fuerza bruta sobre los 8 casos).** La tabla de los 8 casos de $(x, y, z)$ con sus extensiones: solo $000$ no tiene ninguna.

**`fig2_comprobacion.png` (comprobación).** Las fórmulas al azar de los dos grupos, satisfacibles e insatisfacibles, con 0 fallos de la reducción.
