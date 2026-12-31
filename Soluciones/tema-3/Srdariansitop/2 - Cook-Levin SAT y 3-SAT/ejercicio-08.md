# Pregunta 8: 

★ En NAE-3SAT ("no todos iguales") una cláusula de tres literales se cumple si tiene al menos uno verdadero y al menos uno falso. Demuestra que es NP-completo. Antes, observa qué le pasa a una asignación que cumple una instancia si cambias el valor de todas las variables.

---

**El problema.** Una instancia de NAE-3SAT es una conjunción de cláusulas de tres literales. Una asignación la cumple si en cada cláusula hay al menos un literal verdadero **y** al menos uno falso. Escribimos $\mathrm{NAE}(\ell_1, \ell_2, \ell_3)$ para una cláusula.

## La observación: el complemento

**Lema 1.** Si $\alpha$ cumple una instancia de NAE-3SAT, su complemento $\bar\alpha$, que cambia el valor de todas las variables, también la cumple.

*Demostración.* En $\bar\alpha$ cada literal tiene el valor opuesto al que tiene en $\alpha$. Una cláusula con al menos un literal verdadero y uno falso en $\alpha$ tiene, en $\bar\alpha$, al menos uno falso (el que era verdadero) y uno verdadero (el que era falso). $\square$

Consecuencia: en una instancia satisfacible siempre hay una asignación que la cumple con **cualquier** variable prefijada en falso. Esa libertad es la que usa la reducción: una variable global $s$ hace de constante "falso".

## Está en NP

Una asignación es el certificado. Se comprueba cláusula por cláusula en tiempo lineal.

## La reducción desde 3-SAT

Sea $\varphi$ una fórmula de 3-SAT con cláusulas de exactamente tres literales; el ejercicio 5 rellena las más cortas. Se agrega **una** variable nueva $s$ para toda la fórmula, y una variable nueva $z_i$ por cláusula, y cada cláusula $C_i = (a \lor b \lor c)$ se reemplaza por

$$\mathrm{NAE}(a, b, z_i) \ \land\ \mathrm{NAE}(\lnot z_i, c, s).$$

Con $n$ variables y $m$ cláusulas, la instancia tiene $n + m + 1$ variables y $2m$ cláusulas. Se escribe en tiempo lineal.

**Teorema.** $\varphi$ es satisfacible si y solo si la instancia $f(\varphi)$ de NAE-3SAT se puede cumplir. Así que 3-SAT $\le_p$ NAE-3SAT, y NAE-3SAT es NP-completo.

*Demostración.*

(⇒) Sea $\alpha$ que satisface $\varphi$. Se extiende con $s = $ falso y $z_i = \lnot(a \lor b)$ para cada cláusula $C_i = (a \lor b \lor c)$.

1. *$\mathrm{NAE}(a, b, z_i)$.* Si $a = b = $ falso, $z_i = $ verdadero: hay uno de cada. Si $a$ o $b$ es verdadero, $z_i = $ falso, y hay uno de cada.
2. *$\mathrm{NAE}(\lnot z_i, c, s)$.* Como $s = $ falso, falta un literal verdadero. Si $a$ o $b$ es verdadero, $z_i = $ falso y $\lnot z_i$ es verdadero. Si no, $c$ es verdadero, porque $\alpha$ satisface $C_i$.

(⇐) Sea $\beta$ que cumple $f(\varphi)$. Por el Lema 1, se puede suponer $\beta(s) = $ falso: si no, se toma $\bar\beta$. Sea $\alpha$ la restricción de $\beta$ a las variables de $\varphi$, y sea $C_i = (a \lor b \lor c)$.

1. $\mathrm{NAE}(\lnot z_i, c, s)$ con $s$ falso pide un literal verdadero: $\lnot z_i$ o $c$.
2. Si $c$ es verdadero, $C_i$ se cumple.
3. Si no, $\lnot z_i$ es verdadero, es decir, $z_i$ es falso. Entonces $\mathrm{NAE}(a, b, z_i)$ pide un literal verdadero entre $a$ y $b$, y $C_i$ se cumple.

Así que $\alpha$ satisface $\varphi$. $\blacksquare$

**Por qué hace falta $s$.** Sin un literal que haga de "falso", una cláusula $\mathrm{NAE}$ prohíbe también que los tres literales sean verdaderos, y eso no tiene análogo en 3-SAT. $s$, junto con el Lema 1 para poder fijarla en falso, convierte la segunda cláusula en un "o" de dos literales, mientras que la primera, con $z_i$ libre, solo es un "o" de $a$ y $b$ cuando $z_i$ es falso. La única cosa prohibida de más, que $a$, $b$ y $z_i$ sean los tres verdaderos, se evita eligiendo $z_i$.

**Comprobación.**

- *Simetría.* En 3 506 pares de una instancia NAE al azar y una asignación que la cumple, el complemento siempre la cumple.
- *Reducción.* Se probaron 600 fórmulas 3-SAT al azar, en tres grupos de 200. Con $n = 3$ y $m$ de 1 a 8 hay 50 insatisfacibles, entre ellas las 8 cláusulas sobre $x$, $y$ y $z$. En las 600, la respuesta de 3-SAT y la de NAE coinciden por fuerza bruta.
- *La extensión de (⇒).* La extensión explícita $z_i = \lnot(a \lor b)$, $s = $ falso cumple $f(\varphi)$ en todas las asignaciones que satisfacen $\varphi$.

**Conclusión.** Cambiar todas las variables conserva las instancias de NAE que se cumplen, y eso permite fijar una variable global $s$ en falso. Con ella, $(a \lor b \lor c)$ se convierte en $\mathrm{NAE}(a, b, z) \land \mathrm{NAE}(\lnot z, c, s)$: dos cláusulas y una variable nueva por cláusula, más $s$. La reducción es lineal y conserva la satisfacibilidad, así que NAE-3SAT es NP-completo.

## Código

`extra 08/generate.py` comprueba la simetría por complemento e implementa la reducción. Compara 3-SAT y NAE por fuerza bruta, y prueba la extensión de la dirección (⇒). La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_gadget.png` (la reducción).** Las 8 asignaciones de $(a, b, c)$ con $s = 0$ y $z = \lnot(a \lor b)$: las dos cláusulas NAE se cumplen justo cuando $a \lor b \lor c$ es verdadera.

**`fig2_comprobacion.png` (comprobación).** Las 600 fórmulas al azar en los tres grupos, satisfacibles e insatisfacibles, con 0 fallos de la reducción en cada uno.
