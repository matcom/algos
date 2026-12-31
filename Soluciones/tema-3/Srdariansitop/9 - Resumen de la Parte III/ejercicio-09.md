# Pregunta 9: 

[implementar y medir] Compón la reducción de 3-SAT a conjunto independiente del capítulo 18, §2 con `independiente_max` del capítulo 20, §10, y úsalo para decidir fórmulas al azar con $n$ de 3 a 6 variables y $m = 2n$ y $m = 4n$ cláusulas. Cuenta las llamadas a `rec` y compáralas con los $2^n$ casos de la fuerza bruta sobre la fórmula y con la cota $2\alpha^{3m}$ del teorema 7 del capítulo 20. Explica lo que ves con el tamaño de la instancia que produce la reducción. ¿Por qué el teorema 8 del capítulo 20 puede usar esta misma reducción para pasar la ETH, si como algoritmo es tan mala? (17, 18, 20)

---

## La composición

Dada una fórmula $\varphi$ con $n$ variables y $m$ cláusulas, `a_independiente` (capítulo 18, §2) construye el grafo $G_\varphi$, con un triángulo por cláusula y aristas entre apariciones opuestas: $N = 3m$ vértices. `independiente_max` (capítulo 20, §10) calcula $\alpha(G_\varphi)$, y se responde "satisfacible" si y solo si $\alpha(G_\varphi) \ge m$.

**Corrección.** Es el teorema 1 del capítulo 18: $\varphi$ es satisfacible si y solo si $G_\varphi$ tiene un independiente de tamaño $m$. `independiente_max` es exacto por los lemas 5 y 6 del capítulo 20. `extra 09/generate.py` comprobó la respuesta contra la fuerza bruta sobre la fórmula en las 64 fórmulas, sin diferencias.

## Las medidas

Se usaron 8 fórmulas al azar por fila, generadas como `formula_al_azar` del capítulo 18. La constante es $\alpha = 1.380278$, la raíz de $x^4 = x^3 + 1$.

| $m$ | $n$ | $N = 3m$ | llamadas a `rec` (media / máx.) | $2^n$ | cota $2\alpha^{3m}$ |
|---|---|---|---|---|---|
| $2n$ | 3 | 18 | 41 / 55 | 8 | 661 |
| $2n$ | 4 | 24 | 88 / 141 | 16 | $4.6\cdot10^3$ |
| $2n$ | 5 | 30 | 185 / 275 | 32 | $3.2\cdot10^4$ |
| $2n$ | 6 | 36 | 608 / 875 | 64 | $2.2\cdot10^5$ |
| $4n$ | 3 | 36 | 310 / 431 | 8 | $2.2\cdot10^5$ |
| $4n$ | 4 | 48 | 1526 / 2477 | 16 | $1.1\cdot10^7$ |
| $4n$ | 5 | 60 | 9004 / 13 095 | 32 | $5.0\cdot10^8$ |
| $4n$ | 6 | 72 | 30 485 / 48 387 | 64 | $2.4\cdot10^{10}$ |

- **Contra $2^n$.** La composición hace siempre **muchas más** llamadas que los $2^n$ casos de probar todas las asignaciones. Son entre 5 y 10 veces más con $m = 2n$, y entre 39 y 476 veces más con $m = 4n$. Y la diferencia crece con $n$.
- **Contra la cota.** Las llamadas quedan muy por debajo de $2\alpha^{3m}$, como debe ser con un teorema de peor caso, pero siguen la tendencia de una exponencial en $m$, no en $n$.

## Por qué: el tamaño de la instancia

La fuerza bruta sobre la fórmula es exponencial en el número de **variables**, $n$. La reducción produce un grafo cuyo tamaño depende del número de **cláusulas**, $N = 3m$, y `independiente_max` es exponencial en $N$. Su cota es

$$2\alpha^{3m} = 2\,(\alpha^{3})^{m} \approx 2 \cdot 2.63^m,$$

que con $m = cn$ es $2\,(\alpha^{3c})^n$. Con $c = 2$, la base es $\alpha^6 \approx 6.9$, y con $c = 4$, es $\alpha^{12} \approx 47.8$. Las dos superan con creces la base 2 de la fuerza bruta. La reducción multiplica el tamaño por $3c$, y ese factor va al **exponente**. Además, el grafo pierde la estructura de la fórmula: `independiente_max` no sabe que sus vértices vienen de literales, explora conjuntos de apariciones, y muchas de sus ramas son combinaciones de testigos que la fuerza bruta nunca distinguiría, porque corresponden a la misma asignación. Es lo que el ejercicio 2 vio en pequeño: una asignación tiene $\prod_j t_j$ independientes.

## ¿Por qué el teorema 8 puede usar esta reducción?

El teorema 8 del capítulo 20 no la usa como algoritmo para resolver 3-SAT rápido, sino como **contrarrecíproco**: si conjunto independiente se resolviera en $2^{o(N)}$, 3-SAT se resolvería en $2^{o(n)}$. Para eso no importa la base, sino que el crecimiento sea lineal:

- el lema de esparcimiento parte la fórmula en $t \le 2^{\varepsilon n}$ fórmulas con $m_i \le cn$ cláusulas, es decir con $m$ **lineal** en $n$;
- la reducción da grafos con $N_i = 3m_i \le 3cn$ vértices, también **lineal** en $n$;
- un tiempo $2^{g(N)}$ con $g(N)/N \to 0$ cumple $g(3cn) \le \varepsilon n$ para $n$ grande, porque una función $o(N)$ compuesta con una función lineal sigue siendo $o(n)$.

Las constantes $3$ y $c$ son las que en el experimento hacen la base enorme, $\alpha^{3c}$ en lugar de 2. Pero desaparecen dentro del $o(\cdot)$: $2^{o(3cn)} = 2^{o(n)}$. Una reducción mala como algoritmo, porque multiplica el exponente por $3c$, es buena para transportar cotas inferiores del tipo "no hay $2^{o(n)}$", siempre que el tamaño crezca **linealmente**. Lo que sí la arruinaría es un crecimiento superlineal, como $m = \Theta(n^3)$ cláusulas sin esparcimiento, porque $2^{o(n^3)}$ ya no dice nada sobre $2^{o(n)}$. Por eso el teorema necesita el lema de esparcimiento y no solo la reducción.

**Conclusión.** La composición decide bien las 64 fórmulas, pero hace más llamadas que los $2^n$ casos de la fuerza bruta: hasta 476 veces más con $m = 4n$. Es porque `independiente_max` es exponencial en $N = 3m$ vértices, y la cota $2\alpha^{3m}$ equivale a una base $\alpha^{3c}$ en $n$, que con $c = 2$ ya es 6.9. Para el teorema 8, la base no importa: solo importa que $N$ sea lineal en $n$, lo que el lema de esparcimiento garantiza, porque así un $2^{o(N)}$ se convierte en un $2^{o(n)}$. Las mediciones respaldan el argumento, pero no lo sustituyen.

## Código

**`fig1_llamadas.png` (llamadas a `rec`).** Las llamadas medias a `rec` con $m = 2n$ y $m = 4n$, la cota $2\alpha^{3m}$ de cada caso y los $2^n$ casos de la fuerza bruta, contra $n$, en escala logarítmica.
