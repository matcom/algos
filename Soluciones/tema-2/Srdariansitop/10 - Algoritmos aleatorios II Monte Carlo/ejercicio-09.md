# Pregunta 9: 

La prueba de Miller-Rabin para un impar $n > 3$ escribe $n - 1 = 2^s d$ con $d$ impar, elige $a$ al azar en $\{2, \dots, n-2\}$ y calcula $x = a^d \bmod n$. Si $x = 1$ o $x = n - 1$, responde "primo". Si no, eleva $x$ al cuadrado hasta $s - 1$ veces, y responde "primo" si en algún momento obtiene $n - 1$; si nunca, responde "compuesto". Impleméntala con `pow(a, d, n)`, y compara su respuesta con 10 rondas independientes contra una criba de Eratóstenes para todo $n$ impar con $5 \le n < 10^6$. Después, para cada compuesto impar menor que $10^4$, calcula la fracción exacta de bases $a \in \{2, \dots, n-2\}$ que lo declaran primo. ¿Cuál es la mayor fracción, y en qué $n$? ¿Qué hacen los compuestos del ejercicio 6 con esta prueba?

---

## La implementación y la comparación con la criba

`ronda(n, a)` escribe $n - 1 = 2^s d$, calcula `x = pow(a, d, n)`, responde "primo" si $x \in \{1, n-1\}$ y, si no, eleva al cuadrado hasta $s - 1$ veces buscando $n - 1$. Con 10 rondas independientes ($a$ uniforme en $\{2, \dots, n-2\}$ en cada una), "primo" si las 10 lo dicen.

Contra una criba de Eratóstenes, sobre los 500 000 impares $5 \le n < 10^6$ (78 496 primos y 421 502 compuestos), las respuestas coinciden en **todos**: 0 diferencias.

## Por qué un primo nunca se declara compuesto

**Teorema.** Si $n > 3$ es primo, toda base $a \in \{2, \dots, n-2\}$ responde "primo".

*Demostración.*

1. Por el pequeño teorema de Fermat (ejercicio 6), $a^{n-1} = a^{2^s d} \equiv 1 \pmod n$.
2. Módulo un primo, $y^2 \equiv 1$ implica $n \mid (y - 1)(y + 1)$, así que $y \equiv 1$ o $y \equiv -1$.
3. Considera la sucesión $a^d, a^{2d}, \dots, a^{2^s d}$, en la que cada término es el cuadrado del anterior y el último vale 1. Si $a^d \equiv 1$, la ronda responde "primo". Si no, sea $a^{2^i d}$ el primer término igual a 1, con $i \ge 1$. El anterior, $y = a^{2^{i-1} d}$, cumple $y^2 \equiv 1$ e $y \not\equiv 1$, así que por el paso 2 vale $n - 1$. Como $i - 1 \le s - 1$, la ronda lo ve (es $x$ o uno de los $s - 1$ cuadrados) y responde "primo". $\blacksquare$

El error es entonces de un solo lado: "compuesto" siempre es verdad, y por eso tiene sentido la regla de la §5, "compuesto si alguna ronda lo dice". El script lo comprueba con todas las bases para cada primo $5 \le p < 2\,000$.

## La fracción exacta de bases mentirosas

Para cada uno de los 3 771 compuestos impares $9 \le n < 10^4$, el script prueba las $n - 3$ bases de $\{2, \dots, n-2\}$:

- **La mayor fracción es $14/59 \approx 0.237$, en $n = 1\,891 = 31 \cdot 61$.** Le siguen 703 ($8/35 \approx 0.229$), 8 911 ($0.200$), 91 ($2/11 \approx 0.182$) y 2 701 ($0.179$).
- Ningún compuesto del tramo pasa de $1/4$.
- 2 552 de los 3 771 no tienen **ninguna** base mentirosa en $\{2, \dots, n-2\}$ (las bases $1$ y $n - 1$, que siempre mienten, están excluidas por el enunciado).

En 1 891, $n - 1 = 1\,890 = 2 \cdot 945$, así que $s = 1$ y la ronda se reduce a preguntar si $a^{945} \equiv \pm 1$: no hay cuadrados que puedan descubrir una raíz de 1 distinta de $\pm 1$.

La cota de $1/4$ que se ve en el tramo es un teorema conocido (Rabin y Monier), que **no demostramos aquí**. Lo que sí está comprobado es que vale para todo compuesto impar menor que $10^4$. Si vale en general, 10 rondas dan error a lo sumo $4^{-10} \approx 9.5 \cdot 10^{-7}$ para todo $n$, una cota uniforme como la que la §5 necesita.

## Los compuestos del ejercicio 6

**Lema.** Toda base que engaña a Miller-Rabin engaña también a Fermat.

*Demostración.* Si $a^d \equiv 1$, entonces $a^{n-1} = (a^d)^{2^s} \equiv 1$. Si $a^{2^i d} \equiv -1$ para algún $i \le s - 1$, elevando al cuadrado $s - i \ge 1$ veces, $a^{n-1} \equiv 1$. $\square$

En los 9 números de Carmichael menores que 20 000, Fermat se engaña con todas las bases coprimas, entre el 57 % y el 82 % de $\{2, \dots, n-2\}$. Miller-Rabin se engaña con muchas menos:

| $n$ | engañan a Fermat | engañan a Miller-Rabin | fracción M-R | 10 rondas dicen "primo" |
|---|---|---|---|---|
| 561 | 318 | 8 | 0.0143 | $3.7 \cdot 10^{-19}$ |
| 1 105 | 766 | 28 | 0.0254 | $1.1 \cdot 10^{-16}$ |
| 1 729 | 1 294 | 160 | 0.0927 | $4.7 \cdot 10^{-11}$ |
| 2 465 | 1 790 | 68 | 0.0276 | $2.6 \cdot 10^{-16}$ |
| 2 821 | 2 158 | 268 | 0.0951 | $6.1 \cdot 10^{-11}$ |
| 6 601 | 5 278 | 328 | 0.0497 | $9.2 \cdot 10^{-14}$ |
| 8 911 | 7 126 | 1 780 | 0.1998 | $1.0 \cdot 10^{-7}$ |
| 10 585 | 8 062 | 628 | 0.0594 | $5.4 \cdot 10^{-13}$ |
| 15 841 | 12 958 | 808 | 0.0510 | $1.2 \cdot 10^{-13}$ |

(Aquí las bases de Fermat se cuentan en $\{2, \dots, n-2\}$; por eso 561 da 318 y no los 320 coprimos del ejercicio 6, que incluían $a = 1$ y $a = n - 1$.) La última columna es exacta: $(\text{fracción})^{10}$. El que más resiste es 8 911, el tercero de toda la tabla de compuestos, y aun así 10 rondas lo detectan salvo con probabilidad $10^{-7}$. Donde Fermat necesitaba 93 rondas para $10^{-9}$, Miller-Rabin necesita 13 ($(445/2227)^{13} \approx 8.1 \cdot 10^{-10} < 10^{-9} \le (445/2227)^{12} \approx 4.0 \cdot 10^{-9}$).

**Por qué.** Un Carmichael cumple $a^{n-1} \equiv 1$ para todo $a$ coprimo, pero al ser compuesto (y libre de cuadrados con al menos dos factores) tiene raíces cuadradas de 1 distintas de $\pm 1$. Miller-Rabin no mira solo el final de la sucesión de cuadrados: mira el **paso** en que aparece el 1, y si el término anterior no es $n - 1$, encontró una de esas raíces, que es un testigo de que $n$ es compuesto.

**Conclusión.** Miller-Rabin con 10 rondas coincide con la criba en todos los impares menores que $10^6$, y para un primo no puede fallar. Entre los compuestos impares menores que $10^4$, la mayor fracción de bases mentirosas es $14/59 \approx 0.237$, en $n = 1\,891 = 31 \cdot 61$, siempre por debajo de $1/4$. Los Carmichael, que engañaban a Fermat con todas las bases coprimas, engañan a Miller-Rabin con entre el 1.4 % y el 20 % de las bases, porque Miller-Rabin además detecta las raíces de 1 distintas de $\pm 1$.

## Código

`extra 09/generate.py` implementa la ronda con `pow(a, d, n)`, la criba con numpy, y cuenta las bases mentirosas exactamente. La salida está en `salida.txt`.

**`fig1_fraccion_de_bases.png` (la búsqueda exhaustiva).** Para cada compuesto impar menor que $10^4$, la fracción exacta de bases que dicen "primo", con los Carmichael en azul y el máximo, $n = 1\,891$, marcado con una estrella. Todo queda bajo la línea de $1/4$.

**`fig2_carmichael.png` (Fermat contra Miller-Rabin).** Para los 9 Carmichael del ejercicio 6, en escala logarítmica, la fracción de bases que engañan a Fermat (naranja, alrededor de 0.6 a 0.8) y a Miller-Rabin (azul, de 0.014 a 0.2).
