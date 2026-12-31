# Pregunta 8: 

Un texto t y un patrón p son listas de enteros positivos, y el 0 es un comodín que coincide con cualquier cosa, en los dos. Encuentra todas las posiciones i donde p aparece en t con O(|t| log |t|) operaciones aritméticas, usando tres convoluciones. (Pista: busca una suma de términos no negativos que valga 0 justo cuando hay coincidencia en la posición i.)


---

## Modelo

$t = (t_0, \dots, t_{n-1})$ y $p = (p_0, \dots, p_{m-1})$, con $m \le n$, son listas de enteros $\ge 0$, donde el $0$ es el comodín y los demás valores son positivos. Dos símbolos $x, y$ **coinciden** si $x = 0$, $y = 0$ o $x = y$. El patrón **aparece en la posición $i$** ($0 \le i \le n - m$) si $p_j$ coincide con $t_{i+j}$ para todo $j < m$. Se cuentan operaciones aritméticas, como en el capítulo.

La **correlación** de $u$ (largo $m$) con $v$ (largo $n$) es $r_i = \sum_{j<m} u_j v_{i+j}$ para $i = 0, \dots, n - m$. Es una convolución: si $u^R = (u_{m-1}, \dots, u_0)$ es $u$ invertido, entonces
$$(u^R * v)_{i + m - 1} = \sum_{j} u^R_{m-1-j}\, v_{i+j} = \sum_j u_j\, v_{i+j} = r_i ,$$
porque en la convolución los índices suman $(m - 1 - j) + (i + j) = i + m - 1$. Una correlación cuesta entonces una multiplicación de polinomios de la §6: $O(n \log n)$.

---

## La suma que vale 0 justo cuando hay coincidencia

Para cada $i$, sea
$$S_i = \sum_{j=0}^{m-1} p_j\, t_{i+j}\, (p_j - t_{i+j})^2 .$$

**Lema 1.** $S_i = 0$ si y solo si $p$ aparece en la posición $i$.

**Demostración.**
1. Cada término $p_j t_{i+j} (p_j - t_{i+j})^2$ es $\ge 0$: es producto de $p_j \ge 0$, $t_{i+j} \ge 0$ y un cuadrado.
2. Una suma de términos no negativos vale 0 si y solo si cada término vale 0.
3. Un término vale 0 si y solo si alguno de sus factores vale 0: $p_j = 0$, $t_{i+j} = 0$ o $p_j - t_{i+j} = 0$. Eso es exactamente "$p_j$ coincide con $t_{i+j}$".
4. Así que $S_i = 0$ si y solo si todos los pares coinciden, que es la definición de aparición. $\blacksquare$

Las dos partes de la fórmula hacen falta, y el script da un contraejemplo para cada una:
- **Sin el cuadrado**, los términos pueden tener signos distintos y cancelarse: con $p = (1, 2)$ y $t = (2, 1)$, $\sum p_j t_j (p_j - t_j) = -2 + 2 = 0$, y no coinciden.
- **Sin el factor $p_j t_{i+j}$**, el comodín cuenta como un símbolo más: con $p = (1, 0)$ y $t = (1, 5)$, $\sum (p_j - t_j)^2 = 25 \ne 0$, y sí coinciden.

La hipótesis de que los valores no comodín sean **positivos** se usa en el paso 1: con un valor negativo, $p_j t_{i+j}$ podría ser negativo y un término negativo cancelaría a otro positivo.

---

## Tres convoluciones

Desarrollando el cuadrado, $p t (p - t)^2 = p^3 t - 2 p^2 t^2 + p t^3$, así que
$$S_i = \underbrace{\sum_j p_j^3\, t_{i+j}}_{A_i} \;-\; 2 \underbrace{\sum_j p_j^2\, t_{i+j}^2}_{B_i} \;+\; \underbrace{\sum_j p_j\, t_{i+j}^3}_{C_i} .$$
Cada una es una correlación: $A$ de $(p_j^3)$ con $t$, $B$ de $(p_j^2)$ con $(t_k^2)$ y $C$ de $p$ con $(t_k^3)$.

**Algoritmo.**
```
buscar(t, p):
    calcular p², p³, t², t³ término a término           # O(n)
    A ← correlación(p³, t);  B ← correlación(p², t²);  C ← correlación(p, t³)   # 3 convoluciones
    devolver [i para i en 0..n-m si A[i] - 2·B[i] + C[i] == 0]
```

**Teorema.** `buscar` devuelve exactamente las posiciones donde aparece $p$, con $O(n \log n)$ operaciones aritméticas.

**Demostración.** *Corrección:* por la identidad de la correlación, $A_i - 2B_i + C_i = S_i$, y por el lema 1 $S_i = 0$ si y solo si hay aparición en $i$. *Costo:* las potencias y la combinación final son $O(n + m) = O(n)$. Cada correlación es una convolución de listas de largo $m$ y $n$, con $m + n - 1 < 2n$ coeficientes en el producto, así que $N < 4n$ y cuesta $O(N \log N) = O(n \log n)$ por la §6. Tres de ellas son $O(n \log n)$. $\blacksquare$

**Exactitud.** Con la FFT de punto flotante, $S_i = 0$ se decidiría redondeando, con los riesgos de la §10. El script usa la NTT de la §11 módulo $P = 998244353$, que calcula cada $A_i, B_i, C_i$ módulo $P$ sin error. Así $S_i \bmod P$ es exacto, y $S_i \equiv 0$ equivale a $S_i = 0$ mientras $S_i < P$. Con valores entre $1$ y $v$, cada término es $p\,t\,(p - t)^2 < v^2 \cdot v^2 = v^4$, así que $S_i < m v^4$. En las pruebas ($v \le 20$, $m \le 300$) es $S_i < 4{,}8 \cdot 10^7 < P$. Para valores más grandes basta un primo mayor, o la sustitución de Kronecker de la §12.

**Ejemplo.** $t = (2, 1, 1, 0, 2, 1, 1, 0, 1)$ y $p = (2, 0, 1)$:

| $i$ | ventana | términos | $S_i$ |
|---|---|---|---|
| 0 | $(2, 1, 1)$ | $0, 0, 0$ | **0** |
| 1 | $(1, 1, 0)$ | $2, 0, 0$ | 2 |
| 2 | $(1, 0, 2)$ | $2, 0, 2$ | 4 |
| 3 | $(0, 2, 1)$ | $0, 0, 0$ | **0** |
| 4 | $(2, 1, 1)$ | $0, 0, 0$ | **0** |
| 5 | $(1, 1, 0)$ | $2, 0, 0$ | 2 |
| 6 | $(1, 0, 1)$ | $2, 0, 0$ | 2 |

Por ejemplo, en $i = 1$ el primer término es $2 \cdot 1 \cdot (2 - 1)^2 = 2$. Las tres correlaciones dan $A = (17, 8, 10, 1, 17, 8, 9)$, $B = (17, 4, 8, 1, 17, 4, 5)$ y $C = (17, 2, 10, 1, 17, 2, 3)$, y $A - 2B + C = (0, 2, 4, 0, 0, 2, 2)$: el patrón aparece en $i = 0, 3, 4$.

**Comprobación.** El script compara `buscar` con la fuerza bruta en todos los textos de largo 1 a 6 y patrones de largo 1 a 3 con valores en $\{0, 1, 2\}$ (42 237 pares, 89 544 apariciones), y en 300 pares al azar con $|t| \le 300$ y valores hasta 20. Coinciden en todos.

**Costo medido.** Con $|p| = |t|/4$ y todo 1, el peor caso de la fuerza bruta (que compara las $(n - m + 1)m$ parejas), las convoluciones hacen $9 \cdot \tfrac N2 \log_2 N$ mariposas (3 correlaciones, cada una con 3 NTT): 1 032 192 con $|t| = 8192$, contra 12 584 960 comparaciones de la fuerza bruta. En tiempo, en Python puro, la fuerza bruta gana hasta $|t| = 2048$ y pierde desde $|t| = 4096$ ($0{,}22$ s contra $0{,}38$ s; con $|t| = 8192$, $0{,}48$ s contra $1{,}29$ s). Los tiempos varían de una corrida a otra; los conteos no.

**Conclusión.** $S_i = \sum_j p_j t_{i+j}(p_j - t_{i+j})^2$ es una suma de términos no negativos, cada uno nulo justo cuando $p_j$ y $t_{i+j}$ coinciden (por comodín o por igualdad). Desarrollada, $S_i = \sum p_j^3 t_{i+j} - 2\sum p_j^2 t_{i+j}^2 + \sum p_j t_{i+j}^3$ son tres correlaciones, es decir, tres convoluciones con el patrón invertido, y las apariciones son los $i$ con $S_i = 0$, en $O(|t| \log |t|)$ operaciones.

## Código

`extra 08/generate.py` implementa una NTT iterativa (la `fft_iter` de la §9 con la aritmética módulo $998244353$ de la §11), la correlación como convolución con el patrón invertido, `buscar` con las tres correlaciones y la fuerza bruta. Corre el ejemplo, las comprobaciones exhaustiva y al azar, los dos contraejemplos, la cota de $S_i$ y el conteo de operaciones. La salida queda en `salida.txt`.

**`fig1_sumas_del_ejemplo.png` (La suma que vale 0...).** El texto y el patrón del ejemplo (el comodín como `*`), y $S_i$ para cada posición: en verde los ceros ($i = 0, 3, 4$), en rojo los positivos.

**`fig2_tres_convoluciones.png` (Tres convoluciones).** Para el mismo ejemplo, $A_i$, $-2B_i$, $C_i$ y su suma $S_i$, por posición: en las apariciones las tres se cancelan exactamente.

**`fig3_operaciones_y_tiempo.png` (Tres convoluciones).** A la izquierda, las operaciones contadas de los dos métodos contra $|t|$ (con $|p| = |t|/4$), con pendiente 2 la fuerza bruta y casi 1 las convoluciones. A la derecha, el tiempo medido. Respalda el costo, que está demostrado en el teorema.

**`fig4_deslizar.gif` (animación).** El patrón deslizándose sobre el texto: en cada posición, las celdas que coinciden en verde y las que no en rojo, con los términos y $S_i$.
