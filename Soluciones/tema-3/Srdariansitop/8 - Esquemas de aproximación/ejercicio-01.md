# Pregunta 1: 

Ejecuta a mano `fptas_mochila` con $\varepsilon = 1/2$ sobre cinco objetos de pesos $7, 1, 8, 4, 4$, valores $46, 50, 54, 48, 9$ y capacidad $W = 10$. Calcula $\mu$ y los valores redondeados, llena la tabla por valores y di qué conjunto devuelve. Encuentra el óptimo y compara la razón obtenida con $1 - \varepsilon$. ¿Cuál de los pasos de la demostración del teorema 1 es el que más pierde en esta entrada?

---

## El paso y los valores redondeados

Todos los objetos caben solos ($p_{\max} = 8 \le 10$), así que el filtro no tira ninguno, y $n = 5$, $v_{\max} = 54$.

$$\mu = \frac{\varepsilon\, v_{\max}}{n} = \frac{54/2}{5} = \frac{27}{5} = 5.4, \qquad v'_i = \Bigl\lfloor \frac{v_i}{\mu} \Bigr\rfloor = \Bigl\lfloor \frac{5 v_i}{27} \Bigr\rfloor.$$

| objeto | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| peso $p_i$ | 7 | 1 | 8 | 4 | 4 |
| valor $v_i$ | 46 | 50 | 54 | 48 | 9 |
| $v_i/\mu$ | $230/27 \approx 8.52$ | $250/27 \approx 9.26$ | $10$ | $80/9 \approx 8.89$ | $5/3 \approx 1.67$ |
| $v'_i$ | 8 | 9 | 10 | 8 | 1 |

El objeto más valioso queda en $v'_3 = n/\varepsilon = 10$. Ningún objeto pierde un paso entero: el que más pierde es el 4, que pierde $48 - 5.4 \cdot 8 = 4.8 < 5.4$.

## La tabla por valores

$\mathrm{peso}_i(x)$ es el menor peso con el que se consigue valor redondeado **exactamente** $x$ usando los objetos $1, \dots, i$. La recurrencia es $\mathrm{peso}_i(x) = \min(\mathrm{peso}_{i-1}(x), \mathrm{peso}_{i-1}(x - v'_i) + p_i)$. La suma de los redondeados es $V' = 36$. Mostramos solo las columnas que llegan a ser alcanzables; las demás valen $\infty$ en todas las filas.

| $x$ | 0 | 1 | 8 | 9 | 10 | 11 | 16 | 17 | 18 | 19 | 20 | 25 | 26 | 27 | 28 | 35 | 36 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| obj. 1 | 0 | – | 7 | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| obj. 2 | 0 | – | 7 | 1 | – | – | – | 8 | – | – | – | – | – | – | – | – | – |
| obj. 3 | 0 | – | 7 | 1 | 8 | – | – | 8 | 15 | 9 | – | – | – | 16 | – | – | – |
| obj. 4 | 0 | – | **4** | 1 | 8 | – | 11 | **5** | 12 | 9 | – | 12 | 19 | 13 | – | 20 | – |
| obj. 5 | 0 | 4 | 4 | 1 | **5** | 12 | 11 | 5 | **9** | 9 | 13 | 12 | 16 | 13 | 17 | 20 | 24 |

Algunas actualizaciones, como ejemplo:

- Con el objeto 4 ($v' = 8$, $p = 4$), el valor 8 pasa de peso 7 (objeto 1) a peso 4. El valor 17 pasa de 8 ($\{1, 2\}$) a $1 + 4 = 5$ ($\{2, 4\}$).
- Con el objeto 5 ($v' = 1$, $p = 4$), el valor 18 baja de 12 a $\mathrm{peso}(17) + 4 = 9$ ($\{2, 4, 5\}$), y el valor 10 baja de 8 a $\mathrm{peso}(9) + 4 = 5$ ($\{2, 5\}$).

**La respuesta.** El mayor $x$ con $\mathrm{peso}_5(x) \le 10$ es $x = 19$, con peso 9. Los valores 20 o más pesan al menos 12. La reconstrucción hacia atrás da el conjunto $S = \{2, 3\}$: el objeto 3 mejoró el valor 19 al pasar de 10 a 19, con $9 + 10$, y el objeto 2 dejó el valor 9. Su peso es $1 + 8 = 9 \le 10$, y su **valor real** es $50 + 54 = 104$.

## El óptimo y la razón

Por fuerza bruta, el óptimo es $S^* = \{2, 4, 5\}$, con peso $1 + 4 + 4 = 9$ y valor $50 + 48 + 9 = 107$. En valores redondeados vale $9 + 8 + 1 = 18 < 19$, y por eso la tabla prefirió $\{2, 3\}$: el redondeo le quitó a $S^*$ casi dos pasos ($0.26 + 0.89 + 0.67$) y a $\{2, 3\}$ solo $0.26$.

$$\frac{v(S)}{\mathrm{OPT}} = \frac{104}{107} \approx 0.972 \;\ge\; 1 - \varepsilon = 0.5.$$

El FPTAS se equivoca, pero pierde menos de un 3 %, muy lejos del 50 % que le permite la garantía.

## Qué paso de la demostración pierde más

La cadena del teorema 1, con los números de esta entrada:

| eslabón | valor | lo que pierde |
|---|---|---|
| $v(S)$ | $104$ | |
| $\ge \mu\, v'(S) = 5.4 \cdot 19$ | $102.6$ | $1.4$ (redondeo de $S$) |
| $\ge \mu\, v'(S^*) = 5.4 \cdot 18$ | $97.2$ | $5.4$ ($S$ es óptimo con $v'$: $19 \ge 18$) |
| $> v(S^*) - \lvert S^* \rvert\,\mu = 107 - 16.2$ | $90.8$ | $6.4$ (se suponen 3 pasos enteros perdidos; se perdieron $9.8$) |
| $\ge \mathrm{OPT} - n\mu = 107 - 27$ | $80$ | $10.8$ ($\lvert S^* \rvert = 3$ en lugar de $n = 5$) |
| $\ge (1 - \varepsilon)\,\mathrm{OPT} = 53.5$ | $53.5$ | $\mathbf{26.5}$ ($v_{\max} = 54 \le \mathrm{OPT} = 107$) |

El paso que más pierde es el **último**, el que usa $v_{\max} \le \mathrm{OPT}$: reemplaza $\varepsilon\, v_{\max} = 27$ por $\varepsilon\,\mathrm{OPT} = 53.5$. En esta entrada, el óptimo vale casi el doble del objeto más valioso, porque junta tres objetos buenos. Ese paso solo es ajustado cuando el óptimo es un único objeto, y entonces los pasos anteriores no pueden perder mucho, porque $|S^*| = 1$. Es el conflicto que el capítulo señala al final de la §4.

**Conclusión.** Con $\mu = 27/5$, los valores redondeados son $8, 9, 10, 8, 1$. La tabla da como mayor valor alcanzable con peso a lo sumo 10 el $x = 19$, con el conjunto $\{2, 3\}$ de valor real 104. El óptimo es $\{2, 4, 5\}$, con valor 107, así que la razón es $104/107 \approx 0.972$, muy por encima de $1 - \varepsilon = 0.5$. El paso que más pierde es $v_{\max} \le \mathrm{OPT}$, con 26.5 de los 50.5 de holgura total.

## Código

`extra 01/generate.py` usa `mochila_valores` y `fptas_mochila` del capítulo, con una opción para guardar la tabla después de cada objeto. Imprime $\mu$, los redondeados, la tabla completa, el conjunto, el óptimo por fuerza bruta y la cadena de la demostración con lo que pierde cada eslabón.

**`fig1_fptas_a_mano.png` (el redondeo y la cadena).** A la izquierda, cada valor partido en $\mu\, v'_i$, lo que ve el algoritmo, y lo que tira el redondeo. A la derecha, los eslabones de la cadena del teorema 1, con lo que pierde cada uno.
