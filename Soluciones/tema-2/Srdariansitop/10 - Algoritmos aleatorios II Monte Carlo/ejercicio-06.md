# Pregunta 6: 

La prueba de Fermat para decidir si un entero impar $n > 2$ es primo elige $a$ al azar en $\{1, \dots, n-1\}$ y responde "primo" si $a^{n-1} \equiv 1 \pmod n$. (a) Demuestra que si $n$ es primo responde siempre "primo". (b) Comprueba con código que $n = 561 = 3 \cdot 11 \cdot 17$ cumple $a^{560} \equiv 1 \pmod{561}$ para todo $a$ coprimo con 561, y calcula la probabilidad exacta de que la prueba declare primo a 561. (c) Busca con código todos los compuestos impares menores que 20 000 con la misma propiedad, y para cada uno calcula esa probabilidad. ¿Cómo cambia con $n$? El teorema de §5 usa una cota del error de una ronda que vale para toda entrada. ¿Qué le pasa a la cantidad de rondas que pide un error de $10^{-9}$ si esa cota depende de $n$ y se acerca a 1?

---

## (a) Si $n$ es primo, la prueba responde siempre "primo"

**Teorema (pequeño teorema de Fermat).** Si $p$ es primo y $p \nmid a$, entonces $a^{p-1} \equiv 1 \pmod p$.

*Demostración.*

1. La función $x \mapsto ax \bmod p$ sobre $\{1, \dots, p-1\}$ es inyectiva: si $ax \equiv ay$, entonces $p \mid a(x - y)$, y como $p$ es primo y no divide a $a$, divide a $x - y$, que está entre $-(p-2)$ y $p - 2$; entonces $x = y$. Tampoco toma el valor 0, porque $p \nmid a$ y $p \nmid x$. Es una permutación de $\{1, \dots, p - 1\}$.
2. Multiplicando todos los valores: $\prod_{x=1}^{p-1} (ax) \equiv \prod_{x=1}^{p-1} x$, es decir, $a^{p-1}(p-1)! \equiv (p-1)! \pmod p$.
3. $(p - 1)!$ no es divisible por $p$ (ningún factor lo es), así que se puede cancelar: $a^{p-1} \equiv 1$. $\square$

Si $n$ es primo, todo $a \in \{1, \dots, n-1\}$ cumple $n \nmid a$, así que $a^{n-1} \equiv 1$ y la prueba responde "primo" con probabilidad 1. El error es de un solo lado: "compuesto" siempre es verdad. El script lo comprueba en los 302 primos impares menores que 2 000, con todos los $a$.

## (b) $n = 561$

**Los $a$ no coprimos nunca engañan.** Si $g = \gcd(a, n) > 1$ y $a^{n-1} \equiv 1 \pmod n$, entonces $g$ divide a $n$ y a $a^{n-1}$, y por lo tanto a $a^{n-1} - (a^{n-1} - 1) = 1$, imposible. Así que, para cualquier $n$, la prueba responde "primo" exactamente con los $a$ coprimos que cumplen $a^{n-1} \equiv 1$.

En $561 = 3 \cdot 11 \cdot 17$ hay $\varphi(561) = 2 \cdot 10 \cdot 16 = 320$ valores coprimos, y el script comprueba que **los 320** cumplen $a^{560} \equiv 1 \pmod{561}$. La probabilidad de que la prueba declare primo a 561 es
$$\frac{\varphi(561)}{560} = \frac{320}{560} = \frac{4}{7} \approx 0.571.$$
Un compuesto con esta propiedad se llama **número de Carmichael**, y para todos ellos la probabilidad de engaño es exactamente $\varphi(n)/(n - 1)$: la prueba solo lo detecta si el azar elige un $a$ con un factor común con $n$.

**Por qué 561 la tiene.** Para cada primo $p \mid 561$, $p - 1$ divide a $560$: $2 \mid 560$, $10 \mid 560$, $16 \mid 560$. Eso basta:

**Lema.** Si $n$ es producto de primos distintos y $p - 1 \mid n - 1$ para cada primo $p \mid n$, entonces $a^{n-1} \equiv 1 \pmod n$ para todo $a$ coprimo con $n$.

*Demostración.* Para cada $p \mid n$, $p \nmid a$, y por (a), $a^{p-1} \equiv 1 \pmod p$. Entonces $a^{n-1} = (a^{p-1})^{(n-1)/(p-1)} \equiv 1 \pmod p$. Cada primo de $n$ divide a $a^{n-1} - 1$, y como son distintos, su producto $n$ también. $\square$

## (c) Todos los compuestos impares menores que 20 000

El script recorre cada compuesto impar $n < 20\,000$ y prueba **todos** los $a$ coprimos, cortando al primer fallo. Hay exactamente 9 con la propiedad, y los 9 cumplen la hipótesis del lema:

| $n$ | factores | $\varphi(n)/(n-1)$ | en decimal | rondas para error $< 10^{-9}$ |
|---|---|---|---|---|
| 561 | $3 \cdot 11 \cdot 17$ | $4/7$ | 0.571 | 38 |
| 1 105 | $5 \cdot 13 \cdot 17$ | $16/23$ | 0.696 | 58 |
| 1 729 | $7 \cdot 13 \cdot 19$ | $3/4$ | 0.750 | 73 |
| 2 465 | $5 \cdot 17 \cdot 29$ | $8/11$ | 0.727 | 66 |
| 2 821 | $7 \cdot 13 \cdot 31$ | $36/47$ | 0.766 | 78 |
| 6 601 | $7 \cdot 23 \cdot 41$ | $4/5$ | 0.800 | 93 |
| 8 911 | $7 \cdot 19 \cdot 67$ | $4/5$ | 0.800 | 93 |
| 10 585 | $5 \cdot 29 \cdot 73$ | $16/21$ | 0.762 | 77 |
| 15 841 | $7 \cdot 31 \cdot 73$ | $9/11$ | 0.818 | 104 |

**Cómo cambia con $n$.** La probabilidad de detectar el compuesto en una ronda es $1 - \varphi(n)/(n-1)$, la fracción de $a$ con un factor común con $n$, y depende de los factores primos, sobre todo del menor: con un 3 es $3/7$, con un 5 va de $0.24$ a $0.30$, con un 7 baja a $0.18$–$0.25$. No es monótona en $n$ (10 585 engaña menos que 6 601), pero en la tabla tiende a subir, porque los Carmichael más grandes tienden a tener factores más grandes.

**Comparación con los demás compuestos.** Si un compuesto impar $n$ tiene algún $a$ coprimo con $a^{n-1} \not\equiv 1$, la prueba lo detecta con probabilidad al menos $1/2$. Los $a$ coprimos que engañan son cerrados por producto módulo $n$, así que forman un subgrupo del grupo de unidades módulo $n$. Ese subgrupo no es todo el grupo, y por el teorema de Lagrange su tamaño divide a $\varphi(n)$: es a lo sumo $\varphi(n)/2 \le (n-1)/2$. En los 1 065 compuestos impares no Carmichael menores que 3 000, el script mide como máximo $0.480$ de $a$ que engañan ($n = 2\,701 = 37 \cdot 73$), siempre por debajo de $1/2$ (figura 1). Los Carmichael son justo los que escapan de esta cota.

## Rondas cuando la cota depende de $n$

El teorema de la §5 dice que $k$ rondas fallan con probabilidad a lo sumo $\varepsilon^k$ cuando cada ronda falla con probabilidad a lo sumo $\varepsilon$, **la misma para toda entrada**. Por eso, con $\varepsilon = 1/2$, el número de rondas para $10^{-9}$ es 30, sea cual sea $n$. Si la cota de una ronda es $\varepsilon(n)$, hacen falta
$$k(n) = \left\lceil \frac{\ln 10^{9}}{\ln (1/\varepsilon(n))} \right\rceil \text{ (o uno más si da exacto)}, \qquad k(n) \approx \frac{20.7}{1 - \varepsilon(n)} \text{ cuando } \varepsilon(n) \to 1,$$
porque $\ln(1/\varepsilon) \approx 1 - \varepsilon$. Ya no hay un número de rondas que sirva para todo $n$: cuanto más se acerca $\varepsilon(n)$ a 1, más rondas, sin cota.

**Que se acerca a 1, con ejemplos.** Si $6k + 1$, $12k + 1$ y $18k + 1$ son primos, su producto $n$ (un número de Chernick) cumple $n - 1 = 36k(36k^2 + 11k + 1)$, que es múltiplo de $6k$, $12k$ y $18k$. Por el lema, es un Carmichael, y
$$\varepsilon(n) = \frac{\varphi(n)}{n-1} = \frac{6k \cdot 12k \cdot 18k}{36k(36k^2 + 11k + 1)} = \frac{36k^2}{36k^2 + 11k + 1} \xrightarrow[k \to \infty]{} 1.$$
Los ocho primeros $k$ que dan tres primos son 1, 6, 35, 45, 51, 55, 56 y 100. Con $k = 6$, $n = 294\,409$, $\varepsilon \approx 0.951$ y hacen falta 412 rondas; con $k = 100$, $n = 1\,299\,963\,601$, $\varepsilon \approx 0.99695$ y hacen falta 6 787. El script comprueba con el lema todos los de la lista y, recorriendo todos los $a$, el de $k = 6$. No afirmamos que haya infinitos números de Chernick: eso es una pregunta abierta, y para la conclusión basta con que $\varepsilon(n)$ no tenga una cota uniforme menor que 1 en estos ejemplos.

**Conclusión.** Para un primo la prueba de Fermat nunca se equivoca, por el pequeño teorema de Fermat. 561 engaña con probabilidad exacta $4/7$, porque engaña con todo $a$ coprimo, y los 9 Carmichael menores que 20 000 engañan con probabilidades de $4/7$ a $9/11$. Como esa probabilidad depende de $n$ y se acerca a 1 (en los números de Chernick, como $36k^2/(36k^2 + 11k + 1)$), el número de rondas para un error de $10^{-9}$ crece como $20.7/(1 - \varepsilon(n))$ y deja de ser una constante. Es lo que la §5 evitaba con una cota uniforme. La prueba de Miller-Rabin (ejercicio 9) recupera esa cota uniforme.

## Código

`extra 06/generate.py` hace todas las cuentas con aritmética entera (`pow(a, e, n)`) y fracciones exactas. La salida está en `salida.txt`.

**`fig1_probabilidad_de_engano.png` (los compuestos que engañan).** Para cada compuesto impar no Carmichael menor que 3 000 (gris), la fracción de $a$ que responden "primo", siempre por debajo de la línea de $1/2$, y para los 9 Carmichael menores que 20 000 (azul), $\varphi(n)/(n-1)$, entre $0.57$ y $0.82$.

**`fig2_rondas.png` (las rondas).** Las rondas necesarias para error $< 10^{-9}$ en función de la probabilidad de detección por ronda $1 - \varepsilon$, en escala logarítmica, con los Carmichael (azul), los números de Chernick (naranja) y el caso $\varepsilon = 1/2$ (estrella, 30 rondas).
