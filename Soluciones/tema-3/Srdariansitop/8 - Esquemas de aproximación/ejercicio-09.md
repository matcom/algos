# Pregunta 9: 

Mide la calidad de `fptas_mochila` contra `fuerza_bruta` para $\varepsilon \in \{1/2, 1/4, 1/8\}$ en instancias de 6 a 12 objetos, con valores al azar y con valores casi iguales. Después busca, con búsqueda local sobre pesos y valores, entradas de 6 objetos que minimicen la razón para $\varepsilon = 1/2$. ¿Qué tan cerca de $1 - \varepsilon$ llegas? Explica, mirando la demostración del teorema 1, qué tendría que pasar a la vez para alcanzarla.

---

## Medición contra la fuerza bruta

`extra 09/generate.py` corre `fptas_mochila` del capítulo y `fuerza_bruta` sobre 100 instancias por cada combinación de $\varepsilon$ y $n$, con $n = 6, \dots, 12$, pesos entre 1 y 30 y $W = \sum p_i/2$. Hay dos clases de valores: **al azar**, entre 1 y 1000, y **casi iguales**, entre 1000 y 1030. Cada fila resume 700 instancias:

| valores | $\varepsilon$ | razón media | peor razón | da el óptimo |
|---|---|---|---|---|
| al azar | 1/2 | 0.9987 | 0.9582 | 87 % |
| al azar | 1/4 | 0.9996 | 0.9689 | 92 % |
| al azar | 1/8 | 0.9999 | 0.9930 | 97 % |
| casi iguales | 1/2 | 0.9986 | 0.9903 | 40 % |
| casi iguales | 1/4 | 0.9988 | 0.9867 | 45 % |
| casi iguales | 1/8 | 0.9996 | 0.9938 | 67 % |

- **Muy lejos de la cota.** Con $\varepsilon = 1/2$, el teorema permite perder la mitad, y el peor caso medido pierde un 4 %.
- **Valores casi iguales.** El FPTAS acierta el óptimo **con mucha menos frecuencia**: un 40 % frente a un 87 %. Pero cuando falla, pierde poco. Con $v_i \in [1000, 1030]$ y $\mu = \varepsilon v_{\max}/n$, todos los redondeados quedan en uno o dos valores vecinos, así que la tabla solo distingue cuántos objetos entran y no cuáles. Elige casi al azar entre conjuntos del mismo tamaño, que valen casi lo mismo. Por la misma razón, su peor razón es mejor que con valores al azar.
- **Al crecer $n$, el peor caso mejora** en las dos clases, aunque el paso $\mu$ se achica con $n$ y la pérdida absoluta admitida $n\mu = \varepsilon v_{\max}$ es la misma.

## Búsqueda local del peor caso con 6 objetos y $\varepsilon = 1/2$

La búsqueda parte de una entrada al azar, con pesos entre 1 y 50, valores entre 1 y 10 000 y un $W$ al azar. Aplica movimientos sobre un valor, sobre un peso o sobre $W$: perturbar, sortear de nuevo, o copiar el valor o el peso de otro objeto, para provocar empates. Acepta el movimiento si la razón no sube. Con 24 reinicios de 2500 pasos:

- La mejor razón fue $9793/13873 \approx 0.70590$, y la mediana de los reinicios fue 0.778.
- La mejor entrada fue: pesos $9, 1, 15, 15, 7, 6$, valores $816, 816, 816, 9793, 816, 816$, $W = 114$. Todos caben juntos, y $\mu = 9793/12 \approx 816.08$.
- Los cinco objetos de 816 están **justo por debajo de un paso** y se redondean a 0. El de 9793 se redondea a $12 = n/\varepsilon$. La tabla devuelve solo el objeto 4, el conjunto más liviano con valor redondeado 12, y pierde $5 \cdot 816$ contra el óptimo, que es meter todo: 13 873.

No llegó a $1 - \varepsilon = 0.5$. Se quedó en 0.706, y la razón es que **no se puede**: la cota fina de la sección siguiente es $12/17 \approx 0.70588$, y la búsqueda local quedó a $3 \cdot 10^{-5}$ de ella.

## Qué tendría que pasar a la vez, y la cota fina

La cadena del teorema 1 es

$$v(S) \;\overset{(1)}{\ge}\; \mu\, v'(S) \;\overset{(2)}{\ge}\; \mu\, v'(S^*) \;\overset{(3)}{>}\; \mathrm{OPT} - |S^*|\mu \;\overset{(4)}{\ge}\; \mathrm{OPT} - n\mu \;=\; \mathrm{OPT} - \varepsilon\, v_{\max} \;\overset{(5)}{\ge}\; (1 - \varepsilon)\,\mathrm{OPT}.$$

Para que la razón fuera $1 - \varepsilon$, las cinco desigualdades tendrían que ser casi igualdades **a la vez**:

1. los objetos de $S$ no pierden nada al redondear;
2. $S$ y $S^*$ empatan en valor redondeado;
3. **cada** objeto de $S^*$ pierde casi un paso $\mu$ entero;
4. $S^*$ tiene los $n$ objetos;
5. $\mathrm{OPT} = v_{\max}$.

Las condiciones 4 y 5 son incompatibles con $n \ge 2$: si $S^*$ tiene los $n$ objetos, $\mathrm{OPT} = \sum_i v_i > v_{\max}$. Pero hay una segunda restricción que la cadena no usa: el objeto de valor $v_{\max}$ cabe solo y tiene $v' = \lfloor n/\varepsilon \rfloor$, así que el $S$ elegido nunca vale menos que $\mu \lfloor n/\varepsilon \rfloor \approx v_{\max}$. Con las dos se obtiene la cota exacta.

**Lema A (cota fina).** Sea $n \ge 1$ el número de objetos que caben, $0 < \varepsilon \le 1$ y $q = \lfloor n/\varepsilon \rfloor$. Entonces

$$\frac{v(S)}{\mathrm{OPT}} \;\ge\; \frac{q}{q + n - 1}.$$

**Demostración.** Con $n = 1$, el algoritmo devuelve el único objeto, y la razón es 1. Sea $n \ge 2$ y $\mu = \varepsilon v_{\max}/n$.

*Primera cota: $v(S) \ge \mu q$.* El objeto de valor $v_{\max}$ es factible solo, con $v' = \lfloor n/\varepsilon \rfloor = q$. Como $S$ es óptimo para los redondeados, $v'(S) \ge q$, y por (1), $v(S) \ge \mu q$.

*Segunda cota: $v(S) \ge \mathrm{OPT} - (n - 1)\mu$.* Hay dos casos.

- Si $|S^*| \le n - 1$, se sigue directamente de (1)–(3).
- Si $|S^*| = n$, todos los objetos caben juntos. El mayor valor redondeado factible es entonces $V' = \sum_i v'_i$, y todo conjunto con ese valor contiene a todos los objetos con $v'_i \ge 1$. Así que $S$ solo puede omitir objetos con $v'_i = 0$, es decir con $v_i < \mu$. Son a lo sumo $n - 1$, porque el de $v_{\max}$ tiene $v' = q \ge 1$. Entonces $v(S) \ge \mathrm{OPT} - (n-1)\mu$.

*Combinando.* Si $\mathrm{OPT} \le \mu(q + n - 1)$, la primera cota da $v(S)/\mathrm{OPT} \ge \mu q/\mathrm{OPT} \ge q/(q + n - 1)$. Si $\mathrm{OPT} > \mu(q + n - 1)$, la segunda da $v(S)/\mathrm{OPT} \ge 1 - (n-1)\mu/\mathrm{OPT} > 1 - (n - 1)/(q + n - 1) = q/(q + n - 1)$. $\square$

**Corolario B.** Para $n \ge 2$ y $0 < \varepsilon < 1$, la razón de `fptas_mochila` es siempre **estrictamente** mayor que $1 - \varepsilon$. Con $n = 6$ y $\varepsilon = 1/2$, es al menos $12/17 \approx 0.706$.

**Demostración.** Como $q > n/\varepsilon - 1$ y $q/(q + n - 1)$ crece con $q$, basta ver que $(n/\varepsilon - 1)/(n/\varepsilon + n - 2) > 1 - \varepsilon$. Multiplicando, eso equivale a $n/\varepsilon - 1 > n/\varepsilon - 2 - \varepsilon n + 2\varepsilon$, es decir, a $1 + \varepsilon(n - 2) > 0$, que vale para $n \ge 2$. Con $n = 6$ y $\varepsilon = 1/2$, $q = 12$ y la cota es $12/17$. $\square$

Cuando $n$ crece, la cota tiende a $1/(1 + \varepsilon)$, que también es mayor que $1 - \varepsilon$. El teorema 1 es correcto, pero no es ajustado.

**La cota fina se alcanza en el límite.** Con $\mu = 100 \cdot s$ y $W = 5$:

- el objeto 1 tiene peso 5 y valor $12\mu$;
- los objetos 2 a 6 tienen peso 1 y valores $3\mu - 1$ (tres de ellos) y $4\mu - 1$ (dos).

Los cinco chicos, el $S^*$, se redondean a $2, 2, 2, 3, 3$, con suma 12, y cada uno pierde casi un paso. El objeto 1 tiene $v' = 12$ y pesa lo mismo que $S^*$, y como la tabla solo reemplaza si mejora **estrictamente** el peso, se queda con él. El FPTAS devuelve $12\mu$ contra $\mathrm{OPT} = 17\mu - 5$:

| $\mu$ | 100 | 1 000 | 10 000 | 1 000 000 |
|---|---|---|---|---|
| razón | 0.70796 | 0.70609 | 0.70590 | 0.70588 |

Es la estructura de las condiciones de arriba, con lo único que se puede hacer: la condición 3 con $n - 1$ objetos en lugar de $n$, la 5 relajada a $\mathrm{OPT} = v_{\max} + (n - 1)\mu$, y las condiciones 1 y 2 exactas, con el objeto $v_{\max}$ empatado con $S^*$. La búsqueda local encontró por su cuenta la otra forma del mismo peor caso: el caso $|S^*| = n$, con cinco objetos justo por debajo de $\mu$ que se redondean a 0. En 3000 instancias al azar, con $n \le 9$ y $\varepsilon \in \{1, 1/2, 1/3, 1/4, 1/8\}$, la cota $q/(q + n - 1)$ no se violó nunca.

**Conclusión.** Medido contra la fuerza bruta, el FPTAS queda muy por encima de $1 - \varepsilon$: el peor caso de 4200 instancias pierde un 4 %. Con valores casi iguales acierta menos veces, pero pierde aún menos. La búsqueda local con 6 objetos y $\varepsilon = 1/2$ bajó hasta 0.70590, no hasta 0.5. Para llegar a $1 - \varepsilon$ harían falta a la vez que el óptimo tenga los $n$ objetos, cada uno perdiendo casi un paso, y que valga solo $v_{\max}$, lo cual es contradictorio. Además, el objeto más valioso garantiza $v(S) \ge \mu\lfloor n/\varepsilon\rfloor$. Juntando las dos cosas, la razón exacta en el peor caso es $q/(q + n - 1)$, $12/17$ para este caso, y una familia explícita se le acerca tanto como se quiera. El experimento respalda la demostración, pero no la sustituye.

## Código

**`fig1_medicion_y_busqueda.png` (medición y búsqueda local).** A la izquierda, la peor razón medida contra $n$ para cada $\varepsilon$ y cada clase de valores. A la derecha, la evolución de los 8 mejores reinicios de la búsqueda local, que se pegan a la cota fina $12/17$ y quedan lejos de $1 - \varepsilon$.
