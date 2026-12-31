# Pregunta 8: 

Un servidor reparte peticiones entre n réplicas eligiendo una al azar para cada petición, y se quiere saber cuántas peticiones hacen falta en promedio hasta que cada réplica recibió al menos una. Modela el problema con variables aleatorias (sugerencia: cuántas peticiones hacen falta para pasar de i réplicas vistas a i + 1), calcula la esperanza exacta en función de n y compárala con una simulación para n = 50.

---

## Modela el problema con variables aleatorias

**Modelo.** Las réplicas son $1, \dots, n$. La petición $t = 1, 2, \dots$ va a la réplica $R_t$, y las $R_t$ son independientes y uniformes en $\{1, \dots, n\}$. Sea
$$X = \min\{t : \{R_1, \dots, R_t\} = \{1, \dots, n\}\},$$
el número de peticiones hasta que cada réplica recibió al menos una. Se pide $\mathbb{E}[X]$.

**Las fases.** Una réplica está **vista** si ya recibió alguna petición. Para $i = 0, 1, \dots, n-1$, la **fase $i$** empieza justo después de la petición que hizo llegar a $i$ el número de réplicas vistas (para $i = 0$, al principio) y termina con la petición que la hace llegar a $i + 1$. Sea $X_i$ el número de peticiones de la fase $i$. Como cada petición aumenta las réplicas vistas en 0 o en 1, se pasa por todas las fases en orden, y
$$X = X_0 + X_1 + \dots + X_{n-1}.$$

**Lema 1.** $X_i$ es geométrica con probabilidad de éxito $p_i = \dfrac{n - i}{n}$: $\Pr[X_i = j] = (1 - p_i)^{j-1} p_i$ para $j \ge 1$. Además, $X_0, \dots, X_{n-1}$ son independientes.

*Prueba.* Durante la fase $i$ hay exactamente $i$ réplicas vistas, así que una petición termina la fase si y solo si va a una de las $n - i$ no vistas. Fijado todo lo que pasó hasta el comienzo de la fase (que depende solo de las peticiones anteriores), cada petición de la fase es independiente de las anteriores y cae en una no vista con probabilidad $\frac{n-i}{n}$. Entonces la fase dura $j$ peticiones si las $j - 1$ primeras caen en réplicas vistas y la $j$-ésima no, con probabilidad $(1 - p_i)^{j-1}p_i$. Esta distribución no depende de lo que pasó antes de la fase, así que $X_i$ es independiente de $X_0, \dots, X_{i-1}$. $\square$

La independencia no hace falta para la esperanza (la linealidad no la pide, §1). Solo se usa para la varianza, más abajo.

**Lema 2.** Si $Y$ es geométrica con éxito $p \in (0, 1]$, entonces $\mathbb{E}[Y] = 1/p$.

*Prueba.* $Y \ge 1$ siempre, y con probabilidad $1 - p$ el primer intento falla y lo que queda vuelve a ser geométrica con éxito $p$ (las monedas siguientes son nuevas). Entonces $\mathbb{E}[Y] = 1 + (1 - p)\,\mathbb{E}[Y]$, y despejando, $\mathbb{E}[Y] = 1/p$. Para despejar hay que saber que $\mathbb{E}[Y]$ es finita, y lo es: $\mathbb{E}[Y] = \sum_{j \ge 1} j(1-p)^{j-1}p$ converge porque $1 - p < 1$. $\square$

---

## Calcula la esperanza exacta en función de n

**Teorema.** $\displaystyle \mathbb{E}[X] = \sum_{i=0}^{n-1} \frac{n}{n - i} = n H_n$, con $H_n = 1 + \frac12 + \dots + \frac1n$.

**Demostración.** Por linealidad y los Lemas 1 y 2,
$$\mathbb{E}[X] = \sum_{i=0}^{n-1} \mathbb{E}[X_i] = \sum_{i=0}^{n-1} \frac{n}{n - i} = n\sum_{k=1}^{n} \frac1k = nH_n,$$
cambiando la variable a $k = n - i$, que recorre $n, n-1, \dots, 1$. $\blacksquare$

**Valores.** $n = 1$: 1. $n = 2$: 3. $n = 3$: $\frac{11}{2}$. $n = 4$: $\frac{25}{3}$. $n = 10$: $\frac{7381}{252} \approx 29{,}29$. Con $n = 2$, por ejemplo, la primera petición siempre es nueva, y después hay que esperar a la otra réplica, que cuesta en promedio 2 peticiones: $1 + 2 = 3$.

**Comprobación independiente.** El script calcula también $\mathbb{E}[X] = \sum_{t \ge 0}\Pr[X > t]$ con inclusión-exclusión sobre las réplicas que faltan: $\Pr[X > t] = \sum_{j=1}^n (-1)^{j+1}\binom nj (1 - \frac jn)^t$, que sumada en $t$ da $\sum_{j=1}^n (-1)^{j+1}\binom nj \frac nj$. Con fracciones exactas, coincide con $nH_n$ para todo $n \le 60$, sin usar las fases.

**Tamaño.** La §5 demuestra $H_n \le 1 + \ln n$, y con el mismo argumento de la integral ($1/k \ge \int_k^{k+1} dt/t$) sale $H_n \ge \ln(n+1)$, así que $\mathbb{E}[X] = n\ln n + O(n)$. Más precisamente, $nH_n \approx n\ln n + \gamma n + \frac12$, con $\gamma \approx 0{,}5772$. Para ver todas las réplicas hacen falta unas $\ln n$ peticiones por réplica, no 1. Casi todo el costo está en las últimas fases: la fase $i$ cuesta $\frac{n}{n-i}$, que es 1 al principio y $n$ al final, cuando falta una sola réplica.

**Varianza.** Por la independencia del Lema 1 y la varianza de una geométrica, $\frac{1-p}{p^2}$,
$$\operatorname{Var}[X] = \sum_{i=0}^{n-1} \frac{1 - p_i}{p_i^2} = n^2\sum_{k=1}^n \frac{1}{k^2} - nH_n < \frac{\pi^2}{6}n^2.$$
La desviación estándar es menor que $\frac{\pi}{\sqrt6}n \approx 1{,}28\,n$: del orden de $n$, pequeña frente a la media $n\ln n$.

---

## Compárala con una simulación para n = 50

**Exacto.** $H_{50} \approx 4{,}499205$, así que $\mathbb{E}[X] = 50\,H_{50} \approx 224{,}960$ peticiones ($n\ln n = 195{,}6$ y $n\ln n + \gamma n + \frac12 \approx 224{,}962$). La varianza es $\approx 3837{,}9$, con desviación estándar $\approx 61{,}95$. Las últimas 10 fases suman $146{,}45$ en promedio, casi dos tercios del total.

**Simulación.** 100 000 corridas del proceso con $n = 50$ (semilla fija):

| | valor |
|---|---|
| media medida | $224{,}847 \pm 0{,}196$ (error estándar) |
| $nH_n$ | $224{,}960$ |
| diferencia | $-0{,}113$, es decir, $0{,}58$ errores estándar |
| desviación medida | $61{,}87$ (exacta $61{,}95$) |
| mínimo y máximo | 90 y 743 |
| corridas con más de $2nH_n$ | $0{,}57\,\%$ |

La media simulada queda a menos de un error estándar de la fórmula. La media medida de cada fase también coincide con $\frac{n}{n-i}$: $1{,}000$, $1{,}994$ y $50{,}033$ para $X_0$, $X_{25}$ y $X_{49}$, frente a 1, 2 y 50.

**Conclusión.** El número de peticiones es una suma de $n$ geométricas independientes, una por fase, y la fase $i$ (de $i$ a $i + 1$ réplicas vistas) tiene éxito $\frac{n-i}{n}$ y esperanza $\frac{n}{n-i}$. Por linealidad, $\mathbb{E}[X] = nH_n \approx n\ln n$. Con $n = 50$ son $224{,}96$ peticiones, y 100 000 simulaciones dan $224{,}85 \pm 0{,}20$.

## Código

`extra 08/generate.py` calcula $nH_n$ y la varianza con fracciones exactas, compara $nH_n$ con la fórmula de inclusión-exclusión para $n \le 60$ y simula el reparto de peticiones registrando la longitud de cada fase. La salida queda en `salida.txt`.

**`fig1_una_corrida.png` (Modela el problema).** Una corrida con $n = 10$. Arriba, las réplicas vistas en función de las peticiones, con las fases $X_0, \dots, X_9$ sombreadas y su longitud. Abajo, la réplica que recibe cada petición: azul si es nueva y gris si ya estaba vista. La última fase es la más larga.

**`fig2_esperanza_por_fase.png` (Calcula la esperanza exacta).** Con $n = 50$, $\mathbb{E}[X_i] = \frac{n}{n-i}$ para cada fase (barras, en escala logarítmica) y la media medida en 100 000 corridas (puntos). La suma de las barras es $nH_n$.

**`fig3_simulacion_n50.png` (Compárala con una simulación).** El histograma de 100 000 corridas con $n = 50$, con $nH_n$, la media simulada y $n\ln n$. La cola a la derecha es la de la última fase, geométrica con media 50. La simulación respalda el cálculo, pero no lo sustituye.

**`fig4_por_replica.png` (Tamaño).** $\mathbb{E}[X]/n = H_n$ en función de $n$ (escala logarítmica), junto a $\ln n$ y a simulaciones para varios $n$. Las peticiones por réplica crecen como $\ln n$, a distancia casi constante ($\gamma$) de $\ln n$.
