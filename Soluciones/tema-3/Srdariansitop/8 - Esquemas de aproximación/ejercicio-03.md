# Pregunta 3: 

Mejora el tiempo del FPTAS a $O(n^2/\varepsilon)$. Sea $G$ el valor que se obtiene metiendo los objetos que caben por orden decreciente de $v_i/p_i$ hasta el primero que no entra, y $L = \max(G, v_{\max})$. Usando la cota de la mochila fraccionaria del capítulo 20, §3, demuestra que $L \le \mathrm{OPT} \le 2L$. Después redondea con $\mu = \varepsilon L/n$ y demuestra la razón $1 - \varepsilon$ y el tiempo. Pista para el tiempo: ¿hasta qué valor redondeado hace falta llenar la tabla? ¿Por qué hace falta el $v_{\max}$ dentro del máximo?

---

Como en el capítulo, primero se tiran los objetos con $p_i > W$, y $n$ y $v_{\max}$ se cuentan sobre los que quedan.

## La cota $L \le \mathrm{OPT} \le 2L$

**Lema A.** Sea $G$ el valor del goloso por densidad, que mete los objetos que caben en orden decreciente de $v_i/p_i$ y se detiene en el primero que no entra, y sea $L = \max(G, v_{\max})$. Entonces $L \le \mathrm{OPT} \le 2L$.

**Demostración.** *$L \le \mathrm{OPT}$.* Los objetos que el goloso mete forman un conjunto factible de valor $G$. El objeto más valioso, solo, es factible porque cabe, y vale $v_{\max}$. El óptimo es al menos cada uno de los dos valores, y por tanto al menos su máximo.

*$\mathrm{OPT} \le 2L$.* Sea $F$ el óptimo de la mochila fraccionaria. Por el lema 1 del capítulo 20, $\mathrm{OPT} \le F$. Por el lema 2, $F$ se obtiene con el mismo orden por densidad: los objetos del goloso enteros y luego una fracción $x_j \in [0, 1)$ del primero que no entra, el objeto $j$. Si todos entran, $F = G$. Entonces

$$\mathrm{OPT} \le F = G + x_j v_j \le G + v_j \le G + v_{\max} \le 2L. \qquad \square$$

## Redondeo y razón $1 - \varepsilon$

El nuevo paso es $\mu = \varepsilon L/n$, con $v'_i = \lfloor v_i/\mu \rfloor$. Se resuelve exacto con la tabla por valores sobre los $v'_i$ y se devuelve el conjunto $S$.

**Teorema B.** $v(S) \ge (1 - \varepsilon)\,\mathrm{OPT}$.

**Demostración.** La cadena es la del teorema 1, con $L$ en lugar de $v_{\max}$:

$$v(S) \ge \mu\, v'(S) \ge \mu\, v'(S^*) > v(S^*) - |S^*|\mu \ge \mathrm{OPT} - n\mu = \mathrm{OPT} - \varepsilon L \ge (1 - \varepsilon)\,\mathrm{OPT}.$$

La última desigualdad usa $L \le \mathrm{OPT}$, del lema A. Las otras son exactamente las del capítulo: cada objeto pierde menos de $\mu$ al redondear, y $S$ es óptimo para $v'$. $\blacksquare$

## El tiempo $O(n^2/\varepsilon)$

La pista pregunta hasta qué valor hace falta llenar la tabla. Todo conjunto factible $A$ cumple

$$v'(A) \le \frac{v(A)}{\mu} \le \frac{\mathrm{OPT}}{\mu} \le \frac{2L}{\varepsilon L/n} = \frac{2n}{\varepsilon}.$$

Así que ningún valor redondeado mayor que $X = \lfloor 2n/\varepsilon \rfloor$ se alcanza con peso a lo sumo $W$. La tabla solo necesita las columnas $x = 0, \dots, X$: las celdas con $x > X$ nunca tendrían un peso factible, y el máximo $x$ factible es el mismo con o sin ellas.

**Teorema C.** El algoritmo corre en tiempo $O(n^2/\varepsilon)$ en el modelo RAM del capítulo.

**Demostración.** Filtrar es $O(n)$. Calcular $G$ pide ordenar por densidad, en $O(n\log n)$, y recorrer, en $O(n)$. El redondeo es $O(n)$. La tabla truncada tiene $n$ filas de $X + 1 = O(n/\varepsilon)$ celdas, con trabajo constante por celda, así que cuesta $O(n^2/\varepsilon)$. La reconstrucción es $O(n)$. Como $\log n \le n \le n/\varepsilon$, el orden domina a todo lo demás y el total es $O(n^2/\varepsilon)$. $\blacksquare$

La mejora frente al capítulo es que allí la cota de la suma redondeada era $V' \le n \cdot n/\varepsilon$, porque se usaba $v_{\max}$, que puede ser $n$ veces menor que $\mathrm{OPT}$. Aquí, $L$ está a un factor 2 del óptimo, y el valor redondeado útil es $O(n/\varepsilon)$ en lugar de $O(n^2/\varepsilon)$.

## Por qué hace falta $v_{\max}$ dentro del máximo

Sin $v_{\max}$, es decir con $L = G$, sigue valiendo $G \le \mathrm{OPT}$, pero **no** $\mathrm{OPT} \le 2G$. La cota fraccionaria da $\mathrm{OPT} \le G + v_j$, y el objeto $j$ que el goloso no pudo meter puede valer muchísimo más que $G$. Por ejemplo, con $W = 1000$:

- objeto 1 con $p = 1$, $v = 2$, densidad 2;
- objeto 2 con $p = 1000$, $v = 1000$, densidad 1.

El goloso mete el objeto 1, y el objeto 2 ya no entra: $G = 2$, mientras que $\mathrm{OPT} = 1000 = 500\,G$.

Con $L = G = 2$, el paso es $\mu = \varepsilon G/n = 1/2$ con $\varepsilon = 1/2$, y el objeto 2 se redondea a $v' = 2000$, muy por encima de $X = 2n/\varepsilon = 8$. La tabla truncada no lo ve, y el algoritmo devuelve 2, con razón $0.002$. Con $L = \max(G, v_{\max}) = 1000$ devuelve 1000.

El goloso solo falla cuando el objeto que no entra es grande, y en ese caso $v_{\max}$ lo cubre. Es el mismo argumento que da razón $1/2$ al "goloso o el mejor objeto solo".

## Experimento

`extra 03/generate.py` implementa `fptas_rapido` con la tabla truncada en $X = \lfloor 2n/\varepsilon \rfloor$:

- **Lema A y razón.** En 500 instancias por cada $\varepsilon \in \{1, 1/2, 1/4, 1/10\}$, con óptimo por fuerza bruta, siempre $L \le \mathrm{OPT} \le 2L$. El cociente $\mathrm{OPT}/L$ llegó como mucho a 1.70. Las peores razones fueron 0.526, 0.841, 0.930 y 0.963, todas por encima de $1 - \varepsilon$.
- **Truncar no cambia nada.** Contra la tabla completa sobre los mismos $v'$, el valor redondeado óptimo coincidió en las 500 instancias.
- **Celdas con $\varepsilon = 1/4$:**

| $n$ | capítulo ($\sim n^3/\varepsilon$) | rápido ($\sim n^2/\varepsilon$) | cociente |
|---|---|---|---|
| 10 | 2 160 | 810 | 2.7 |
| 40 | 127 000 | 12 840 | 9.9 |
| 160 | 8 882 880 | 204 960 | 43.3 |

  El cociente crece aproximadamente linealmente en $n$, como predice pasar de $n^3$ a $n^2$.

**Conclusión.** Con $L = \max(G, v_{\max})$, la cota fraccionaria da $L \le \mathrm{OPT} \le 2L$. El paso $\mu = \varepsilon L/n$ conserva la razón $1 - \varepsilon$, porque $L \le \mathrm{OPT}$. Como $\mathrm{OPT} \le 2L$, ningún conjunto factible tiene valor redondeado mayor que $2n/\varepsilon$, y truncar la tabla ahí da tiempo $O(n^2/\varepsilon)$. Sin $v_{\max}$, $G$ puede ser arbitrariamente menor que el óptimo, y la tabla truncada pierde la solución buena. El experimento respalda la demostración, pero no la sustituye.

## Código

**`fig1_celdas.png` (las celdas).** Las celdas que llena `fptas_mochila` contra las de la versión truncada, en función de $n$, en escala log-log. Las pendientes son 3 y 2.
