# Pregunta 9: 

★ Supón que existe una reducción polinomial de 3-SAT a suma de subconjuntos en la que la meta $T$ de la instancia construida es siempre a lo sumo $p(|\varphi|)$, con $p$ un polinomio. Demuestra que entonces $P = NP$. ¿Qué dice esto de cualquier reducción de 3-SAT a suma de subconjuntos, si $P \ne NP$?

---

**Notación.** $f$ es una reducción polinomial de 3-SAT a SUMA-DE-SUBCONJUNTOS: calcula, en tiempo $q(|\varphi|)$ con $q$ un polinomio, una instancia $f(\varphi) = (a_1, \dots, a_r; T)$ tal que $\varphi$ es satisfacible si y solo si algún subconjunto de los $a_i$ suma $T$. La hipótesis es que $T \le p(|\varphi|)$ para un polinomio $p$.

## Si la meta es polinomial, P = NP

**Lema 1 (programación dinámica).** SUMA-DE-SUBCONJUNTOS se decide en $O(r \cdot T)$ operaciones aritméticas sobre números de $O(\log T)$ bits.

*Demostración.* Sea $A_i[s]$ verdadero si algún subconjunto de $a_1, \dots, a_i$ suma $s$, para $s = 0, \dots, T$. Entonces:

- $A_0[s]$ es verdadero solo para $s = 0$;
- $A_i[s] = A_{i-1}[s] \lor (s \ge a_i \land A_{i-1}[s - a_i])$, porque un subconjunto de los primeros $i$ números usa $a_i$ o no lo usa.

La respuesta es $A_r[T]$. Hay $r$ capas de $T + 1$ casillas, y cada una cuesta $O(1)$ operaciones. Los $a_i > T$ no pueden estar en un subconjunto que sume $T$ y se descartan, comparándolos con $T$ en tiempo lineal en su longitud. $\square$

**Teorema 2.** Si existe $f$ con $T \le p(|\varphi|)$ para toda $\varphi$, entonces $P = NP$.

*Demostración.* El algoritmo para 3-SAT es:

1. calcular $f(\varphi)$, en tiempo $q(|\varphi|)$;
2. correr la programación dinámica del Lema 1.

La salida de $f$ se escribe en tiempo $q(|\varphi|)$, así que $r \le q(|\varphi|)$, y descartar los $a_i > T$ cuesta otro $O(q(|\varphi|))$. La tabla cuesta

$$O(r \cdot T) = O\big(q(|\varphi|) \cdot p(|\varphi|)\big)$$

operaciones sobre números de $O(\log p(|\varphi|))$ bits, que es polinomial. Por la corrección de $f$, la respuesta es la de 3-SAT, así que 3-SAT $\in$ P. Como 3-SAT es NP-completo, todo problema de NP se reduce a él en tiempo polinomial, y la composición de dos algoritmos polinomiales es polinomial. Así que NP $\subseteq$ P, y como P $\subseteq$ NP, $P = NP$. $\blacksquare$

## Lo que esto dice si P ≠ NP

**Corolario 3.** Si $P \ne NP$, para **toda** reducción polinomial $f$ de 3-SAT a SUMA-DE-SUBCONJUNTOS y **todo** polinomio $p$ hay infinitas fórmulas $\varphi$ con $T(f(\varphi)) > p(|\varphi|)$.

*Demostración.* Es la contrarrecíproca del Teorema 2, más un detalle. Si solo un número finito de fórmulas tuviera $T > p(|\varphi|)$, el algoritmo del Teorema 2 podría tener sus respuestas en una tabla fija y correr la programación dinámica en las demás. Seguiría siendo polinomial, y daría $P = NP$. $\blacksquare$

Dicho en bits: la meta, y con ella algunos de los números, tiene que tener una cantidad de bits que no es $O(\log |\varphi|)$ en infinitas entradas. Escrito en decimal, $T$ tiene a lo sumo $\log_{10} p(|\varphi|) = O(\log |\varphi|)$ dígitos solo si es polinomial. La dureza de SUMA-DE-SUBCONJUNTOS está en el **tamaño de los números**, no en cuántos hay.

- La reducción de la §8 lo cumple: $T = 1\cdots1\,4\cdots4$ tiene $n + k$ dígitos, así que vale alrededor de $10^{n + k}$, exponencial en $|\varphi|$.
- La programación dinámica es **pseudopolinomial**: polinomial en el valor de $T$, pero exponencial en su número de bits. SUMA-DE-SUBCONJUNTOS es NP-completo en sentido débil. Si los números se escriben en unario, el problema está en P, y si $P \ne NP$ no hay reducción polinomial de 3-SAT a la versión unaria.

**Ejemplo y comprobación.** La programación dinámica coincide con la fuerza bruta en 500 instancias al azar. Con $n = 3$, la meta de la §8 para fórmulas de $|\varphi| = 4, 16, 28, 40, 52$ símbolos (contando 4 por cláusula) vale alrededor de $10^{3.0}, 10^{6.0}, 10^{9.0}, 10^{12.0}, 10^{15.0}$. Sobre esas instancias, la programación dinámica hace:

| $k$ | $r$ | $T$ | pasos | $2^r$ |
|---|---|---|---|---|
| 1 | 8 | 1114 | 6694 | 256 |
| 3 | 12 | 111444 | 1114674 | 4096 |
| 5 | 16 | 11144444 | 156044454 | 65536 |

Con cada cláusula $T$ gana un dígito, y los pasos se multiplican por 13.3, 12.5, 12.0 y 11.7, más rápido que los $2^r$ subconjuntos de la fuerza bruta, que se multiplican por 4. Con la meta exponencial de la §8, la programación dinámica no ayuda.

**Conclusión.** Si alguna reducción polinomial de 3-SAT a SUMA-DE-SUBCONJUNTOS diera metas acotadas por un polinomio, la programación dinámica $O(r \cdot T)$ decidiría 3-SAT en tiempo polinomial, y $P = NP$. Si $P \ne NP$, toda reducción así tiene que producir, en infinitas fórmulas, metas superpolinomiales, es decir, números con una cantidad de bits que no es $O(\log |\varphi|)$, como los $n + k$ dígitos de la §8. SUMA-DE-SUBCONJUNTOS es difícil solo cuando los números son grandes.

## Código

`extra 09/generate.py` implementa la programación dinámica y la compara con fuerza bruta. Mide la meta de la reducción de la §8 en función de $|\varphi|$ y cuenta los pasos que la programación dinámica hace sobre esas instancias. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_metas.png` (lo que esto dice si P ≠ NP).** $\log_{10} T$ de la §8 contra $|\varphi|$, que crece en línea recta (exponencial), comparado con $\log_{10} |\varphi|^3$, que crece como un logaritmo.

**`fig2_pasos.png` (si la meta es polinomial, P = NP).** Los pasos de la programación dinámica sobre la instancia de la §8 contra los $2^r$ subconjuntos, en escala logarítmica: con meta exponencial, $O(r \cdot T)$ también es exponencial.
