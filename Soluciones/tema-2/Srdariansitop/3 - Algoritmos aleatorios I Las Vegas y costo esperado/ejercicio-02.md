# Pregunta 2: 

Sea Pk el número de comparaciones en que participa el elemento de rango k (como pivote o como comparado) en quicksort aleatorio sobre n elementos distintos. Calcula E[Pk] en forma cerrada con números armónicos. ¿Qué rango participa en más comparaciones esperadas, y en cuál menos? Comprueba que Σ_k E[Pk] (la suma sobre todos los k) es el doble de la fórmula de la sección 5, y explica por qué el doble.

---

## Modelo

Es el quicksort aleatorio de la §2 sobre $n$ elementos distintos $z_1 < z_2 < \dots < z_n$, con la notación de la §4: $X_{ij} = 1$ si $z_i$ y $z_j$ se comparan alguna vez. $H_m = 1 + \frac12 + \dots + \frac1m$, con $H_0 = 0$. El rango $k$ va de 1 a $n$, así que el elemento de rango $k$ es $z_k$.

**Hechos de la §4 que se usan.**
1. Toda comparación es entre el pivote y otro elemento del subarreglo, es decir, entre **dos** elementos distintos.
2. Dos elementos se comparan a lo sumo una vez.
3. (Lema) $\Pr[X_{ij} = 1] = \dfrac{2}{j - i + 1}$ para $i < j$.

---

## Calcula E[Pk] en forma cerrada

**Lema 1.** En cada corrida, $P_k = \sum_{j \ne k} X_{kj}$ (con $X_{kj} = X_{jk}$).

*Prueba.* Por el hecho 1, $z_k$ participa en una comparación exactamente cuando la comparación es entre $z_k$ y algún otro $z_j$. Por el hecho 2, para cada $j$ hay a lo sumo una comparación entre $z_k$ y $z_j$, y hay una exactamente cuando $X_{kj} = 1$. Entonces el número de comparaciones en que participa $z_k$ es el número de $j \ne k$ con $X_{kj} = 1$. Esto cuenta igual si $z_k$ es el pivote o el comparado. $\square$

**Teorema 1.** Para $1 \le k \le n$,
$$\mathbb{E}[P_k] = 2\bigl(H_k + H_{n+1-k} - 2\bigr).$$

**Demostración.**
1. Por el Lema 1 y la linealidad de la esperanza (que no pide independencia, §1), $\mathbb{E}[P_k] = \sum_{j \ne k} \Pr[X_{kj} = 1] = \sum_{j \ne k} \frac{2}{|j - k| + 1}$, por el hecho 3.
2. **Los de abajo.** Con $j < k$ y $d = k - j$, que va de 1 a $k - 1$:
   $$\sum_{j<k} \frac{2}{k - j + 1} = \sum_{d=1}^{k-1} \frac{2}{d+1} = 2\sum_{t=2}^{k} \frac1t = 2(H_k - 1).$$
   Con $k = 1$ la suma es vacía y la fórmula da $2(H_1 - 1) = 0$, así que vale también.
3. **Los de arriba.** Con $j > k$ y $d = j - k$, que va de 1 a $n - k$, de la misma forma se obtiene $2(H_{n-k+1} - 1)$, que vale 0 si $k = n$.
4. Sumando los dos pasos, $\mathbb{E}[P_k] = 2(H_k - 1) + 2(H_{n+1-k} - 1)$. $\blacksquare$

**Ejemplos.** Con $n = 3$: $\mathbb{E}[P_1] = 2(1 + \frac{11}{6} - 2) = \frac53$, $\mathbb{E}[P_2] = 2(\frac32 + \frac32 - 2) = 2$ y $\mathbb{E}[P_3] = \frac53$. Se puede comprobar con las cinco maneras del ejercicio 1: $z_2$ participa en 2 comparaciones en todas ellas, y $z_1$ participa en 1 comparación (manera 3, probabilidad $\frac13$) o en 2 (las otras, probabilidad $\frac23$), así que $\mathbb{E}[P_1] = \frac13 + \frac43 = \frac53$. Con $n = 20$: $\mathbb{E}[P_1] = \mathbb{E}[P_{20}] \approx 5{,}1955$, $\mathbb{E}[P_5] \approx 7{,}3281$ y $\mathbb{E}[P_{10}] = \mathbb{E}[P_{11}] \approx 7{,}8977$.

**Comprobación.** El script compara la fórmula, en fracciones exactas, con la suma directa del paso 1 para todo $n \le 40$ y todo $k$. También la compara con una enumeración de **todas** las corridas posibles para $n \le 6$, que no usa el lema de la §4 (por ejemplo, con $n = 6$ da $\frac{29}{10}, \frac{107}{30}, \frac{23}{6}, \frac{23}{6}, \frac{107}{30}, \frac{29}{10}$). Hay coincidencia en todos los casos. Además, una simulación de 20 000 corridas del código con $n = 20$ queda a menos de $2{,}3$ errores estándar de la fórmula en los 20 rangos (cada media tiene un error estándar de alrededor de $0{,}03$).

---

## ¿Qué rango participa en más comparaciones esperadas, y en cuál menos?

Sea $f(k) = H_k + H_{n+1-k}$, de modo que $\mathbb{E}[P_k] = 2f(k) - 4$. Es simétrica: $f(k) = f(n + 1 - k)$.

**Teorema 2.** Sea $n \ge 3$. El mínimo de $\mathbb{E}[P_k]$ se alcanza exactamente en los dos extremos, $k = 1$ y $k = n$, y vale $2(H_n - 1)$. El máximo se alcanza en el medio: si $n$ es impar, solo en $k = \frac{n+1}{2}$, con valor $4H_{(n+1)/2} - 4$; si $n$ es par, en $k = \frac n2$ y $k = \frac n2 + 1$, con valor $2(H_{n/2} + H_{n/2+1} - 2)$. Con $n = 2$ los dos rangos valen 1, y con $n = 1$ el único vale 0.

**Demostración.** Para $1 \le k \le n - 1$,
$$f(k+1) - f(k) = \frac{1}{k+1} - \frac{1}{n+1-k},$$
porque $H_{k+1} - H_k = \frac1{k+1}$ y $H_{n-k} - H_{n+1-k} = -\frac{1}{n+1-k}$. Los dos denominadores son positivos, así que la diferencia es
- $> 0$ si $k + 1 < n + 1 - k$, es decir, si $k < n/2$;
- $= 0$ si $k = n/2$, lo que solo pasa con $n$ par;
- $< 0$ si $k > n/2$.

Entonces $f$ crece estrictamente mientras $k < n/2$ y decrece estrictamente después, con un único escalón plano entre $\frac n2$ y $\frac n2 + 1$ si $n$ es par. El máximo está en el medio, como dice el enunciado. El mínimo está en uno de los extremos, y por la simetría $f(1) = f(n)$ está en los dos. Con $n \ge 3$ hay al menos un paso estricto desde cada extremo hacia el medio, así que ningún otro $k$ empata con el mínimo. Los valores salen de sustituir: $f(1) = 1 + H_n$ da $2(H_n - 1)$, y $f(\frac{n+1}2) = 2H_{(n+1)/2}$ da $4H_{(n+1)/2} - 4$. $\blacksquare$

**Por qué.** Lo que más pesa en $\sum_{j\ne k} 2/(|j-k|+1)$ son los vecinos cercanos: los dos vecinos inmediatos aportan 1 cada uno, los dos a distancia 2 aportan $2/3$ cada uno, etc. Un elemento del medio tiene vecinos a los dos lados, dos a cada distancia hasta $\approx n/2$. Un extremo solo los tiene de un lado, uno a cada distancia hasta $n - 1$. Asintóticamente el mínimo es $2H_n - 2 \sim 2\ln n$ y el máximo $\sim 4\ln n$: el del medio participa en casi el doble. Con $n = 20$, el máximo $7{,}8977$ (rangos 10 y 11) y el mínimo $5{,}1955$ (rangos 1 y 20). Con $n = 100$, $14{,}036$ (rangos 50 y 51) y $8{,}375$.

---

## Comprueba que la suma es el doble de la fórmula de la sección 5

**Teorema 3.** $\displaystyle\sum_{k=1}^n \mathbb{E}[P_k] = 2\bigl(2(n+1)H_n - 4n\bigr)$.

**Demostración (con la forma cerrada).**
1. **Suma de armónicos.** $\sum_{k=1}^n H_k = \sum_{k=1}^n \sum_{i=1}^{k} \frac1i = \sum_{i=1}^n \frac{n - i + 1}{i} = (n+1)H_n - n$, intercambiando el orden de la suma: $\frac1i$ aparece en $H_i, H_{i+1}, \dots, H_n$, que son $n - i + 1$ términos.
2. Cuando $k$ recorre $1, \dots, n$, $n + 1 - k$ también recorre $1, \dots, n$. Por eso $\sum_k (H_k + H_{n+1-k}) = 2\sum_k H_k = 2(n+1)H_n - 2n$.
3. Entonces $\sum_k \mathbb{E}[P_k] = 2\bigl(2(n+1)H_n - 2n\bigr) - 4n = 4(n+1)H_n - 8n = 2\bigl(2(n+1)H_n - 4n\bigr)$. $\blacksquare$

Con $n = 3$: $\frac53 + 2 + \frac53 = \frac{16}{3} = 2 \cdot \frac83$. Con $n = 20$: $142{,}2101$ en los dos lados. El script comprueba la igualdad en fracciones exactas para $n = 1, \dots, 60$.

---

## Explica por qué el doble

Cada comparación tiene **dos participantes**: el pivote y el elemento con el que se compara. Por eso se cuenta exactamente dos veces en $\sum_k P_k$: una en el $P$ del pivote y otra en el $P$ del otro. Esto no pasa solo en esperanza, sino en cada corrida:
$$\sum_{k=1}^n P_k = \sum_{k} \sum_{j \ne k} X_{kj} = 2\sum_{i<j} X_{ij} = 2C,$$
porque cada par $\{i, j\}$ aparece una vez como $(k, j) = (i, j)$ y otra como $(k, j) = (j, i)$. Tomando esperanzas, $\sum_k \mathbb{E}[P_k] = 2\,\mathbb{E}[C] = 2(2(n+1)H_n - 4n)$. Es otra demostración del Teorema 3, que no necesita la forma cerrada. En la simulación con $n = 20$, la media de $\sum_k P_k$ es $142{,}41$, cerca de $142{,}21$.

**Conclusión.** $\mathbb{E}[P_k] = 2(H_k + H_{n+1-k} - 2)$. El elemento del medio (o los dos del medio, si $n$ es par) participa en más comparaciones esperadas, unas $4\ln n$. Los extremos $z_1$ y $z_n$ participan en menos, $2(H_n - 1) \approx 2\ln n$. Sumando sobre todos los rangos se obtiene $2(2(n+1)H_n - 4n)$, el doble de la fórmula de la §5, porque cada comparación tiene dos participantes y se cuenta una vez en el $P$ de cada uno.

## Código

`extra 02/generate.py` comprueba la forma cerrada con fracciones exactas de tres maneras: contra la suma del lema de la §4, contra una enumeración de todas las corridas para $n \le 6$ y contra el doble de la fórmula de la §5. Además verifica dónde crece y dónde decrece el perfil, y simula el código de la §2 contando las participaciones. La salida queda en `salida.txt`.

**`fig1_perfil_participacion.png` (Calcula E[Pk] y ¿qué rango participa más?).** Con $n = 20$, barras con $\mathbb{E}[P_k]$ para cada rango: en verde los máximos (rangos 10 y 11) y en rojo los mínimos (1 y 20). Los puntos negros son las medias de 20 000 corridas del código, que respaldan la fórmula, pero no la sustituyen.

**`fig2_matriz_de_pares.png` (Explica por qué el doble).** A la izquierda, la matriz de $\Pr[z_i \text{ y } z_j \text{ se comparan}] = 2/(|i - j| + 1)$ con $n = 10$. A la derecha, la suma de cada fila, que es $\mathbb{E}[P_k]$. La matriz es simétrica: cada par aparece dos veces, una en la fila de cada elemento. Por eso el total, $48{,}875$, es el doble de $\mathbb{E}[C] = 24{,}437$.

**`fig3_extremos_y_suma.png` (máximo, mínimo y suma).** A la izquierda, el máximo y el mínimo de $\mathbb{E}[P_k]$ para $n$ hasta 200, junto a $4\ln n$ y $2\ln n$. A la derecha, $\sum_k \mathbb{E}[P_k]$ sobre la curva $2 \cdot (2(n+1)H_n - 4n)$, con la fórmula de la §5 en gris.
