# Pregunta 3: 

Muestra que pasar $(x_1 \land y_1) \lor \cdots \lor (x_n \land y_n)$ a FNC por distributividad da $2^n$ cláusulas. Después demuestra que **toda** FNC equivalente sobre las mismas $2n$ variables tiene al menos $2^n$ cláusulas. Pista: mira qué literales contiene una cláusula que la fórmula implica, y qué asignaciones hacen falsa la fórmula.

---

**Notación.** $\varphi_n = (x_1 \land y_1) \lor \cdots \lor (x_n \land y_n)$ tiene $2n$ variables y $2n$ literales. Una **elección** es un vector $c \in \{x, y\}^n$, y $z_i(c)$ es la variable que $c$ elige del par $i$. Para cada elección se definen

$$D_c = \big(z_1(c) \lor \cdots \lor z_n(c)\big), \qquad \alpha_c = \text{"cada } z_i(c) \text{ falsa, la otra variable del par verdadera"}.$$

Una cláusula $D$ es **implicada** por $\varphi_n$ si toda asignación que hace verdadera a $\varphi_n$ hace verdadera a $D$.

## La distributividad da $2^n$ cláusulas

$(A_1 \land B_1) \lor R \equiv (A_1 \lor R) \land (B_1 \lor R)$. Aplicada a cada término, la disyunción se reparte sobre las dos variables de cada par, y por inducción en $n$ queda

$$\varphi_n \equiv \bigwedge_{c \in \{x,y\}^n} D_c.$$

- *Caso base*, $n = 1$: $x_1 \land y_1$ es ya $(x_1) \land (y_1)$.
- *Paso:* $\varphi_{n+1} = \varphi_n \lor (x_{n+1} \land y_{n+1}) \equiv (\varphi_n \lor x_{n+1}) \land (\varphi_n \lor y_{n+1})$. Por hipótesis $\varphi_n = \bigwedge_c D_c$, y como $\lor$ distribuye sobre $\land$, $\varphi_n \lor z \equiv \bigwedge_c (D_c \lor z)$.

Son $2^n$ cláusulas, todas distintas (difieren en algún par) y ninguna tautológica (todas tienen solo literales positivos), cada una con $n$ literales. La fórmula de $2n$ literales se convierte en una FNC de $n 2^n$ literales.

## Toda FNC equivalente tiene al menos $2^n$ cláusulas

**Lema 1.** $\alpha_c$ hace falsa a $\varphi_n$.

*Demostración.* En cada par $i$, una de las dos variables, $z_i(c)$, es falsa, así que $x_i \land y_i$ es falsa para todo $i$. $\square$

**Lema 2.** Si $D$ es una cláusula implicada por $\varphi_n$ y $\alpha_c$ la hace falsa, entonces $D$ contiene el literal positivo $z_i(c)$ para todo $i$.

*Demostración.* Fijemos $i$ y supongamos que $z_i(c) \notin D$.

1. Como $\alpha_c$ hace falsa a $D$, todos sus literales son falsos en $\alpha_c$. En particular, $\lnot z_i(c) \notin D$, porque $z_i(c)$ es falsa en $\alpha_c$ y $\lnot z_i(c)$ sería verdadero. Así que $D$ no tiene ningún literal de la variable $z_i(c)$.
2. Sea $\beta$ igual a $\alpha_c$ salvo que $z_i(c)$ es verdadera. Por el paso 1, $D$ no mira esa variable, así que $\beta$ también hace falsa a $D$.
3. En $\beta$ las dos variables del par $i$ son verdaderas: la otra ya lo era en $\alpha_c$. Entonces $\beta$ hace verdadera a $\varphi_n$.
4. Pero $D$ es implicada por $\varphi_n$, así que $\beta$ debería hacerla verdadera. Contradicción. $\square$

**Teorema.** Toda FNC $\psi$ sobre las variables $x_1, y_1, \dots, x_n, y_n$ equivalente a $\varphi_n$ tiene al menos $2^n$ cláusulas.

*Demostración.*

1. Cada cláusula de $\psi$ es implicada por $\varphi_n$: si $\varphi_n$ es verdadera, también lo es $\psi$, y entonces todas sus cláusulas.
2. Para cada elección $c$, por el Lema 1, $\alpha_c$ hace falsa a $\varphi_n$, y por lo tanto a $\psi$. Así que alguna cláusula $E_c$ de $\psi$ es falsa en $\alpha_c$.
3. *Las $E_c$ son distintas.* Sean $c \ne c'$, que difieren en el par $i$: $z_i(c') \ne z_i(c)$, así que $z_i(c')$ es la variable del par $i$ que $\alpha_c$ pone verdadera. Por el Lema 2 aplicado a $c'$, $E_{c'}$ contiene el literal positivo $z_i(c')$, que es verdadero en $\alpha_c$. Entonces $E_{c'}$ es verdadera en $\alpha_c$, y no puede ser $E_c$.
4. Hay $2^n$ elecciones y otras tantas cláusulas distintas en $\psi$. $\blacksquare$

La idea de la pista: las asignaciones $\alpha_c$ son $2^n$ asignaciones que hacen falsa la fórmula y que están "lejos" unas de otras. Una cláusula implicada no puede ser falsa en dos de ellas, porque tendría que contener un literal que es verdadero en la otra. Cada una necesita su propia cláusula.

**Ejemplo.** Con $n = 2$, $\varphi_2 = (x_1 \land y_1) \lor (x_2 \land y_2) \equiv (x_1 \lor x_2)(x_1 \lor y_2)(y_1 \lor x_2)(y_1 \lor y_2)$. La asignación $\alpha_{(x,y)}$, con $x_1 = 0$, $y_1 = 1$, $x_2 = 1$ e $y_2 = 0$, hace falsa solo a $(x_1 \lor y_2)$.

**Comprobación.**

- La FNC distributiva es equivalente a la fórmula en todas las asignaciones, para $n \le 8$.
- Para $n \le 4$, el script enumera las $3^{2n} - 1$ cláusulas no vacías sobre las $2n$ variables. Las implicadas son $5^n$: 5, 25, 125 y 625.
- Ninguna cláusula implicada que sea falsa en algún $\alpha_c$ deja de contener todos los $z_i(c)$: es el Lema 2.
- Las implicadas minimales son exactamente las $2^n$ cláusulas $D_c$.
- Una búsqueda exhaustiva del menor conjunto de cláusulas implicadas que hace falsas todas las asignaciones falsas de la fórmula (que son $3^n$) da 2, 4, 8 y 16 cláusulas: justo $2^n$.

**Conclusión.** La distributividad convierte $\varphi_n$, de $2n$ literales, en $2^n$ cláusulas $D_c$, una por cada forma de elegir una variable de cada par. Ninguna FNC sobre las mismas variables puede hacerlo mejor. Cada asignación $\alpha_c$, que hace falsa la variable elegida de cada par y verdadera la otra, necesita una cláusula falsa, y esa cláusula tiene que contener todas las variables elegidas. Así, cláusulas de elecciones distintas no pueden coincidir. Por eso la §6 usa variables nuevas en lugar de distributividad.

## Código

`extra 03/generate.py` construye la FNC distributiva y comprueba la equivalencia. Para $n \le 4$ enumera todas las cláusulas implicadas, verifica el Lema 2 y calcula por fuerza bruta la FNC mínima. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_tamano.png` (la distributividad da $2^n$ cláusulas).** Las $2^n$ cláusulas de la FNC contra los $2n$ literales de la fórmula, en escala logarítmica, con los mínimos por fuerza bruta para $n \le 4$ sobre la curva $2^n$.

**`fig2_asignaciones.png` (toda FNC equivalente tiene al menos $2^n$ cláusulas).** Para $n = 3$, qué cláusula $D_{c'}$ hace falsa cada asignación $\alpha_c$: la matriz es la identidad, así que cada asignación necesita su propia cláusula.
