# Pregunta 3: 

★ Demuestra que quickselect hace a lo sumo 4n comparaciones esperadas para todo k. Sugerencia: escribe una recurrencia para T(n), el máximo sobre k de la esperanza, acotando el lado por el que se sigue por el mayor de los dos, y demuestra T(n) ≤ 4n por sustitución, sin ignorar pisos ni techos.

---

## Modelo

Es el `quickselect` de la §8, con elementos distintos (la misma hipótesis que el teorema de la §9). Las posiciones van de 0 a $m - 1$, como en el código: buscar $k$ es buscar el elemento que quedaría en la posición $k$ si el arreglo se ordenara. Una vuelta sobre un arreglo de $m$ elementos cuesta $m - 1$ comparaciones (`cuenta[0] += len(A) - 1`). Si el pivote tiene rango $r \in \{0, \dots, m-1\}$, hay $r$ menores y $m - 1 - r$ mayores, e `iguales` vale 1. Entonces:
- si $k < r$, se sigue con los $r$ menores, buscando la misma posición $k$;
- si $k = r$, se devuelve el pivote y no hay más comparaciones;
- si $k > r$, se sigue con los $m - 1 - r$ mayores, buscando la posición $k - r - 1$.

Sea $C(A, k)$ el número de comparaciones de una corrida y $T(m) = \max_{|A| = m,\ 0 \le k < m} \mathbb{E}[C(A, k)]$, el máximo de la esperanza sobre todas las entradas y todos los $k$, con $T(0) = 0$. Hay que demostrar que $T(n) \le 4n$.

---

## La esperanza depende solo de m y k

**Lema 1.** Si $A$ tiene $m$ elementos distintos, $\mathbb{E}[C(A, k)]$ depende solo de $m$ y de $k$. Se escribe $f(m, k)$, y
$$f(1, 0) = 0, \qquad f(m, k) = (m - 1) + \frac1m\Bigl[\sum_{r = k+1}^{m-1} f(r, k) + \sum_{r = 0}^{k-1} f(m - 1 - r,\ k - 1 - r)\Bigr] \quad (m \ge 2).$$

*Prueba.* Por inducción fuerte en $m$. Con $m = 1$, la única vuelta cuesta $0$ y devuelve el elemento. Con $m \ge 2$, `random.choice` elige una posición uniforme, y como los elementos son distintos, el rango $r$ del pivote es uniforme en $\{0, \dots, m-1\}$. Dado $r$, la vuelta cuesta $m - 1$, y el resto de la corrida es quickselect sobre el subarreglo elegido, que tiene elementos distintos, con monedas nuevas. Por hipótesis inductiva, su esperanza es $f(r, k)$ si $k < r$, 0 si $k = r$ y $f(m - 1 - r, k - 1 - r)$ si $k > r$. Promediando sobre $r$ (esperanza total) sale la fórmula, que solo depende de $m$ y $k$. $\square$

Por lo tanto $T(m) = \max_{0 \le k < m} f(m, k)$. Por ejemplo, $f(3, \cdot) = \frac73, \frac83, \frac73$ y $f(4, \cdot) = \frac{23}{6}, \frac92, \frac92, \frac{23}{6}$. El script calcula $f$ con fracciones exactas y la compara, para $m \le 8$, con la esperanza calculada recorriendo todos los pivotes posibles.

---

## Escribe una recurrencia para T(n)

**Lema 2.** Para $m \ge 1$,
$$T(m) \;\le\; (m - 1) + \frac1m \sum_{r=0}^{m-1} \max\bigl(T(r),\ T(m - 1 - r)\bigr).$$

*Prueba.* Sea $k$ cualquiera. En la fórmula del Lema 1, cada $r$ aporta a lo sumo $\max(T(r), T(m-1-r))$:
- si $k < r$, aporta $f(r, k) \le T(r)$, por la definición de $T$;
- si $k > r$, aporta $f(m - 1 - r, k - 1 - r) \le T(m - 1 - r)$;
- si $k = r$, aporta $0 \le \max(T(r), T(m-1-r))$, porque $T \ge 0$.

En los tres casos el aporte es a lo sumo el máximo de los dos lados. Esto es lo que dice la sugerencia: "el lado por el que se sigue" se acota por "el mayor de los dos". Así que $f(m, k)$ es a lo sumo el lado derecho, que no depende de $k$, y tomando el máximo sobre $k$ se obtiene la desigualdad. $\square$

No hace falta saber que $T$ es creciente: el máximo se toma entre los dos valores $T(r)$ y $T(m-1-r)$, no entre los tamaños.

---

## La suma del lado mayor, sin ignorar pisos ni techos

Sea $S(m) = \sum_{r=0}^{m-1} \max(r, m - 1 - r)$.

**Lema 3.** $S(2q) = q(3q - 1)$ y $S(2q + 1) = q(3q + 2)$. En los dos casos, $S(m) = \left\lfloor \frac{m(3m - 2)}{4} \right\rfloor \le \frac{3m^2 - 2m}{4}$.

*Prueba.* La función $r \mapsto \max(r, m-1-r)$ es simétrica respecto de $\frac{m-1}{2}$: los valores de $r$ y de $m - 1 - r$ son iguales.

- **$m = 2q$ par.** Para $r = q, \dots, 2q - 1$ el máximo es $r$, y la mitad $r = 0, \dots, q - 1$ repite los mismos valores en espejo. Entonces $S = 2\sum_{t=q}^{2q-1} t = 2 \cdot \frac{q\,(q + 2q - 1)}{2} = q(3q - 1)$.
- **$m = 2q + 1$ impar.** El centro $r = q$ aporta $q$. Para $r = q + 1, \dots, 2q$ el máximo es $r$, y los $r < q$ los repiten en espejo. Entonces $S = q + 2\sum_{t=q+1}^{2q} t = q + q(3q + 1) = q(3q + 2)$.

**Comparación con $\frac{3m^2 - 2m}{4}$.** Con $m = 2q$: $\frac{12q^2 - 4q}{4} = 3q^2 - q = S$, y la igualdad es exacta. Con $m = 2q + 1$: $\frac{3(4q^2 + 4q + 1) - 2(2q + 1)}{4} = 3q^2 + 2q + \frac14 = S + \frac14$. En los dos casos $S(m)$ es el piso de $\frac{m(3m-2)}{4}$ y no lo supera. $\square$

Por ejemplo, $S(2) = 2$, $S(3) = 5$, $S(4) = 10$, $S(5) = 16$ y $S(10) = 70$. El script comprueba la fórmula para $m \le 5000$.

---

## Demuestra T(n) ≤ 4n por sustitución

**Teorema.** Para todo $n \ge 1$, $T(n) \le 4n - 3$. En particular, quickselect hace a lo sumo $4n$ comparaciones esperadas para todo $k$ y toda entrada de $n$ elementos distintos.

**Demostración.** Por inducción fuerte en $m$, se prueba la afirmación más débil $T(j) \le 4j$ para todo $j \ge 0$, y de paso se obtiene $T(m) \le 4m - 3$ para $m \ge 1$.

1. **Base.** $T(0) = 0 \le 0$. $T(1) = f(1, 0) = 0 \le 4 \cdot 1 - 3$.
2. **Hipótesis.** Sea $m \ge 2$ y supongamos $T(j) \le 4j$ para todo $0 \le j < m$.
3. **Los dos lados.** Para cada $r \in \{0, \dots, m-1\}$, los tamaños $r$ y $m - 1 - r$ son menores que $m$. Por la hipótesis, $T(r) \le 4r \le 4\max(r, m-1-r)$, y lo mismo para $T(m-1-r)$. Entonces $\max(T(r), T(m-1-r)) \le 4\max(r, m - 1 - r)$.
4. **Sustitución en el Lema 2.**
   $$T(m) \le (m - 1) + \frac4m \sum_{r=0}^{m-1} \max(r, m-1-r) = (m - 1) + \frac{4\,S(m)}{m}.$$
5. **Lema 3.** $\frac{4S(m)}{m} \le \frac{3m^2 - 2m}{m} = 3m - 2$. Entonces $T(m) \le (m - 1) + (3m - 2) = 4m - 3 \le 4m$.

Esto cierra la inducción. Además el paso 5 da $T(m) \le 4m - 3$ para todo $m \ge 2$, y la base lo da para $m = 1$. $\blacksquare$

**Dónde están los pisos y techos.** El único sitio donde podían esconderse es la suma del lado mayor: "los dos lados miden a lo sumo $\frac34 m$ en promedio" es aproximado, y el redondeo cambia con la paridad de $m$. El Lema 3 calcula $S(m)$ exacto en los dos casos. El caso impar tiene un $\frac14$ de sobra a favor, y eso alcanza. La cota $4m - 3$ queda $3$ por debajo de $4m$, así que tampoco hay que absorber un error en la constante.

**Comprobación.** El script calcula $f(m, k)$ exacto para $m \le 40$ (con fracciones) y $m \le 1000$ (en flotante), y comprueba el Lema 2 y $T(m) \le 4m - 3$ en todos esos tamaños. Por ejemplo, $T(1..8) = 0, 1, \frac83, \frac92, \frac{101}{15}, \frac{269}{30}, \frac{402}{35}, \frac{5861}{420}$. Los valores de $T(m)/m$ son:

| $m$ | $T(m)/m$ | peor $k$ | $f(m, 0)/m$ | $U(m)/m$ |
|---|---|---|---|---|
| 10 | 1,9271 | 4 | 1,4142 | 2,1803 |
| 100 | 3,0694 | 49 | 1,8963 | 3,6062 |
| 1000 | 3,3363 | 499 | 1,9850 | 3,9383 |

Aquí $U$ es la solución exacta de la recurrencia del Lema 2 tomada con igualdad, $U(m) = m - 1 + \frac1m\sum_r \max(U(r), U(m-1-r))$. El valor exacto en la mediana se acerca a $2 + 2\ln 2 \approx 3{,}386$, el límite conocido para la mediana (D. E. Knuth); aquí solo se observa numéricamente, no se demuestra. En cambio, $U(m)/m$ sube hacia 4 ($3{,}94$ con $m = 1000$). Esto sugiere que **4 es lo mejor que da este método**: acotar el lado por el que se sigue por el mayor de los dos pierde lo que separa $3{,}39$ de $4$, y la sustitución no puede compensarlo. Con una simulación de 2000 corridas del código para cada $k$, con $n = 1000$, se mide $3{,}309 \pm 0{,}022$ en la mediana y $2{,}008 \pm 0{,}017$ en $k = 0$, frente a $3{,}336$ y $1{,}985$ exactos. El capítulo midió $3{,}29$.

**Conclusión.** Con $T(m)$, el máximo sobre $k$ de la esperanza, el lado por el que se sigue se acota por el mayor de los dos: $T(m) \le m - 1 + \frac1m\sum_r \max(T(r), T(m-1-r))$. Suponiendo $T(j) \le 4j$ para $j < m$, todo se reduce a la suma exacta $\sum_r \max(r, m-1-r) = \lfloor m(3m-2)/4 \rfloor$, y se obtiene $T(m) \le 4m - 3$. Quickselect hace entonces a lo sumo $4n$ comparaciones esperadas para todo $k$, la mitad de la cota $8n$ de la §9.

## Código

`extra 03/generate.py` implementa el `quickselect` de la §8 y calcula la tabla exacta $f(m, k)$ con la recurrencia del Lema 1, en $O(m^2)$ con sumas parciales por columna y por diagonal. Comprueba la tabla contra la definición, verifica los Lemas 2 y 3 y la cota $4m - 3$, calcula $U(m)$ y simula el código. La salida queda en `salida.txt`.

**`fig1_recurrencia.png` (Escribe una recurrencia para T(n)).** Una vuelta con $m = 12$: el pivote de rango $r$ (azul) deja $r$ menores y $m - 1 - r$ mayores. Se sigue por el lado que contiene a $k$ (verde), cuyo costo es a lo sumo $\max(T(r), T(m-1-r))$. Abajo está la recurrencia del Lema 2.

**`fig2_esperanza_por_k.png` (La esperanza depende solo de m y k).** La esperanza exacta $f(n, k)/n$ en función de $k/(n-1)$, para $n = 10, 100, 1000$. Los extremos valen cerca de 2, en las tres curvas el peor $k$ es la mediana, y todo queda por debajo de la cota 4.

**`fig3_cotas.png` (Demuestra T(n) ≤ 4n).** En escala logarítmica de $m$: la cota $8$ de la §9, la cota demostrada $(4m - 3)/m$, la solución $U(m)/m$ de la recurrencia con el lado mayor, el valor exacto $T(m)/m$ y una simulación en la mediana con $n = 1000$. Respalda la demostración, pero no la sustituye.

**`fig4_suma_del_lado_mayor.gif` (La suma del lado mayor, animación).** Para $m = 2, \dots, 16$, las barras $\max(r, m-1-r)$: azul cuando el mayor es el lado derecho y verde cuando es el izquierdo. La línea roja es el promedio que permite la cota, $\frac{3m}{4} - \frac12$. El título compara $S(m)$ con $(3m^2 - 2m)/4$: iguales si $m$ es par, y $\frac14$ por debajo si es impar.
