# Ejercicio 3. De Monte Carlo a Las Vegas

> **Enunciado.** [demostración] (capítulos 8, 13 y 15) Un algoritmo Monte Carlo $M$ corre en tiempo $T$ y devuelve un objeto (un corte, un producto, una asignación), que es correcto con probabilidad al menos $p > 0$ para toda entrada. Un verificador determinista decide en tiempo $T'$ si un objeto es correcto. (a) Construye con los dos un algoritmo Las Vegas y demuestra que su tiempo esperado es a lo sumo $(T+T')/p$ para toda entrada. ¿Qué tienen que cumplir las corridas de $M$? (b) ¿Por qué no se puede aplicar a Freivalds? (c) Aplícalo a la contracción de Karger con el verificador "calcula el corte mínimo global con $n-1$ flujos máximos y compara" del capítulo 15, §8. ¿Cuánto cuesta, y por qué no tiene sentido? (d) El ejercicio 7 del capítulo 8 va en la otra dirección. Si aplicas (a) al algoritmo que construye ese ejercicio, ¿qué obtienes?

## Respuesta

- **(a)** Repetir "correr $M$ con monedas nuevas y verificar" hasta que el verificador acepte. Es siempre correcto y su tiempo esperado es a lo sumo $(T+T')/p$, si las corridas son independientes y cada una acierta con probabilidad al menos $p$ sobre la misma entrada.
- **(b)** Freivalds responde sí/no. No hay un objeto que verificar más barato que resolver el problema.
- **(c)** Cuesta $O(n^2)$ veces lo que cuesta el verificador, que ya resuelve el problema por sí solo.
- **(d)** Un Las Vegas con tiempo esperado a lo sumo $4E + O(1)$, del mismo orden que el que se tenía al principio.

### Justificación

**(a)** El algoritmo:

```
repetir:
    x ← M(entrada), con monedas nuevas
    si el verificador acepta x: devolver x
```

Solo devuelve objetos aceptados por el verificador, así que siempre responde bien. Sea $N$ el número de vueltas. Si las corridas son independientes (monedas nuevas cada vez) y cada una acierta con probabilidad al menos $p$ sin importar lo que pasó antes, entonces $\Pr[N > k] \le (1-p)^k$, porque las primeras $k$ corridas tienen que fallar. Entonces

$$
\mathbb{E}[N] = \sum_{k \ge 0} \Pr[N > k] \le \sum_{k\ge 0} (1-p)^k = \frac{1}{p}.
$$

Cada vuelta cuesta a lo sumo $T + T'$, así que el tiempo es a lo sumo $N(T+T')$ y su esperanza, a lo sumo $(T+T')/p$, para toda entrada (la esperanza es solo sobre las monedas). Lo que tienen que cumplir las corridas: independencia entre ellas y probabilidad de acierto al menos $p$ en cada una para la misma entrada. Si reutilizan las mismas monedas, o dependen unas de otras, $\Pr[N > k] \le (1-p)^k$ deja de valer y el algoritmo puede no terminar.

**(b)** Freivalds decide si $AB = C$ y devuelve un bit. El verificador tendría que decidir si ese bit es correcto, es decir, si $AB = C$, y un verificador determinista para eso es multiplicar las matrices, que cuesta más que Freivalds. Con $T' \ge$ costo del mejor algoritmo determinista, $(T+T')/p \ge T'$, y el verificador por sí solo ya resuelve el problema.

**(c)** Una corrida de contracción de Karger devuelve un corte, y acierta con probabilidad $p \ge 2/(n(n-1))$ (capítulo 15, §10). El verificador cuesta $T' = (n-1)\,F$, con $F$ el costo de un flujo máximo. Entonces el tiempo esperado es a lo sumo

$$
(T + T')\,\frac{n(n-1)}{2} \;\ge\; \frac{n(n-1)}{2}\,(n-1)\,F .
$$

No tiene sentido porque el verificador ya calcula el corte mínimo: bastaba con devolverlo, a costo $(n-1)F$. El Las Vegas cuesta unas $n^2/2$ veces más que el verificador.

**(d)** El ejercicio 7 parte de un Las Vegas con tiempo esperado $E$ y lo corta en $2E$: por Markov termina en ese tiempo con probabilidad al menos $1/2$, y si no, responde "no sé". Ese algoritmo es un Monte Carlo con $T = 2E$ y $p = 1/2$. Su verificador solo tiene que mirar que la respuesta no sea "no sé", y cuesta $T' = O(1)$, porque toda respuesta que no sea "no sé" es correcta. Por (a), el Las Vegas que sale cuesta en esperanza a lo sumo

$$
\frac{2E + O(1)}{1/2} = 4E + O(1).
$$

Se vuelve a un Las Vegas con el mismo orden de tiempo esperado que el original, con una constante $4$ de más. Las dos construcciones son inversas salvo por constantes, y no se gana nada.
