# Pregunta 7: 

Un algoritmo Las Vegas tiene tiempo esperado a lo sumo T para toda entrada. Usando Markov, construye un algoritmo que siempre termina en tiempo 2T y responde bien con probabilidad al menos 1/2 (y si no, dice "no sé"). Después, repitiendo con monedas nuevas, uno que termina en tiempo 2kT y responde con probabilidad al menos 1 - 2^(-k). ¿Qué tienen que cumplir las repeticiones para que la cuenta valga?
---

## Modelo

$A$ es un algoritmo Las Vegas: con cualquier entrada $x$ y cualesquiera monedas $r$ responde bien, y su tiempo $X = T_A(x, r)$ es una variable aleatoria sobre las monedas. La hipótesis es la de la §1, con el orden de cuantificadores de allí: para **toda** entrada $x$, $\mathbb{E}_r[T_A(x, r)] \le T$. El tiempo se mide en pasos de $A$, y se supone que $T$ es conocido (es una cota calculable para el tamaño de la entrada, como $2n\ln n$ en quicksort). La entrada la fija un adversario que no ve las monedas.

**Markov en la forma que se usa.** Si $X \ge 0$ y $a > 0$, entonces $\Pr[X \ge a] \le \mathbb{E}[X]/a$. Sale de la desigualdad de la §7, $\Pr[X \ge t\,\mathbb{E}[X]] \le 1/t$, con $t = a/\mathbb{E}[X]$ si $\mathbb{E}[X] > 0$. Si $\mathbb{E}[X] = 0$, entonces $X = 0$ con probabilidad 1, y $\Pr[X \ge a] = 0$.

---

## Construye un algoritmo que termina en tiempo 2T y responde bien con probabilidad al menos 1/2

**Algoritmo $B$** (correr con cronómetro):

```
B(x):
    correr A(x) con monedas nuevas, contando sus pasos
    si A termina antes de que el contador pase de 2T:
        devolver la respuesta de A
    si el contador llega a 2T sin que A haya terminado:
        detener A y devolver "no sé"
```

**Teorema 1.** Para toda entrada $x$: (a) $B$ ejecuta a lo sumo $2T$ pasos de $A$; (b) si $B$ responde algo distinto de "no sé", la respuesta es correcta; (c) $\Pr[B(x) = \text{"no sé"}] \le \frac12$.

**Demostración.**
- (a) El contador detiene la simulación en cuanto se cumplen $2T$ pasos.
- (b) Si $B$ responde, devuelve lo que devolvió $A$ al terminar, y $A$ es Las Vegas: su respuesta es siempre correcta.
- (c) Sea $X$ el tiempo que $A$ habría tardado en terminar con esas monedas sobre $x$. $B$ dice "no sé" exactamente cuando $X > 2T$. Por Markov y la hipótesis,
  $$\Pr[X > 2T] \le \Pr[X \ge 2T] \le \frac{\mathbb{E}[X]}{2T} \le \frac{T}{2T} = \frac12.$$
  Como esto vale para cada $x$ fija, la garantía es para toda entrada. $\blacksquare$

El cronómetro agrega una cantidad constante de trabajo por cada paso de $A$, así que, contando también su trabajo, $B$ corre en $O(T)$. Contando pasos de $A$, como pide el enunciado, son a lo sumo $2T$. Lo que se obtiene es un algoritmo **Monte Carlo** del tipo que anuncia el capítulo 15: tiempo acotado siempre, y una probabilidad controlada de no responder. Nunca da una respuesta equivocada.

**La constante $\frac12$ no se puede mejorar usando solo la esperanza.** Considera un algoritmo de juguete que, con probabilidad $q = \frac{T-1}{2T}$, tarda $2T + 1$ pasos y si no, 1 paso. Su esperanza es $(1 - q) + q(2T + 1) = 1 + 2Tq = T$, así que cumple la hipótesis, y $B$ dice "no sé" con probabilidad $q$, que tiende a $\frac12$ cuando $T$ crece. Con $T = 10$, $q = 0{,}45$, y el script mide $0{,}451$ en 100 000 corridas. En cambio, para quicksort aleatorio con $n = 200$ ($T = 2(n+1)H_n - 4n \approx 1563$), ninguna de 20 000 corridas llegó a $2T$: la más larga tardó $1{,}46\,T$. Markov es muy pesimista con quicksort (§7), pero es lo mejor que se puede garantizar conociendo solo $T$.

---

## Repitiendo con monedas nuevas: tiempo 2kT y probabilidad al menos 1 − 2^(−k)

**Algoritmo $B_k$:**

```
B_k(x):
    repetir k veces:
        r ← B(x)                 # cada vez con monedas nuevas
        si r ≠ "no sé": devolver r
    devolver "no sé"
```

**Teorema 2.** Para toda entrada $x$, $B_k$ ejecuta a lo sumo $2kT$ pasos de $A$, toda respuesta que da es correcta, y $\Pr[B_k(x) = \text{"no sé"}] \le 2^{-k}$. Es decir, responde bien con probabilidad al menos $1 - 2^{-k}$.

**Demostración.**
1. **Tiempo.** Hay a lo sumo $k$ corridas de $B$, y cada una ejecuta a lo sumo $2T$ pasos (Teorema 1a).
2. **Correctitud.** Toda respuesta viene de alguna corrida de $B$, y es correcta por el Teorema 1b. Por eso alcanza con la primera, y no hace falta votar.
3. **Probabilidad.** Sea $F_i$ el evento "la corrida $i$ dice no sé". $B_k$ dice "no sé" exactamente cuando ocurren $F_1, \dots, F_k$. Por la regla del producto,
   $$\Pr[F_1 \cap \dots \cap F_k] = \prod_{i=1}^k \Pr[F_i \mid F_1 \cap \dots \cap F_{i-1}].$$
4. **Cada factor es a lo sumo $\frac12$.** La corrida $i$ usa monedas nuevas, independientes de las de las corridas anteriores, y la misma entrada $x$. Condicionar a lo que pasó antes (que solo depende de las monedas viejas) no cambia la distribución de las monedas nuevas. Por eso, condicionado a $F_1 \cap \dots \cap F_{i-1}$, el tiempo de $A$ en la corrida $i$ tiene la misma distribución que $X$, y por el Teorema 1c, $\Pr[F_i \mid \cdots] \le \frac12$.
5. Entonces $\Pr[B_k = \text{"no sé"}] \le 2^{-k}$. $\blacksquare$

**Ejemplo.** Un algoritmo Las Vegas de búsqueda: hay 10 casillas marcadas entre 100, y se sondean casillas al azar (con reposición) hasta dar con una. El número de sondeos es geométrico con éxito $\frac1{10}$, así que $T = 10$ y $\Pr[X > 2T] = 0{,}9^{20} \approx 0{,}1216$. Con monedas nuevas, $B_k$ dice "no sé" con probabilidad exactamente $0{,}1216^k$, que es mucho menos que $2^{-k}$:

| $k$ | medido, monedas nuevas | exacto $0{,}1216^k$ | medido, mismas monedas | cota $2^{-k}$ |
|---|---|---|---|---|
| 1 | 0,12136 | 0,12158 | 0,1236 | 0,5 |
| 2 | 0,01488 | 0,01478 | 0,1199 | 0,25 |
| 3 | 0,00176 | 0,00180 | 0,1222 | 0,125 |
| 4 | 0,00024 | 0,00022 | 0,1191 | 0,0625 |
| 5 | 0,00002 | 0,00003 | 0,1242 | 0,031 |
| 6 | 0 de 50 000 | $3{,}2 \cdot 10^{-6}$ | 0,1199 | 0,016 |

(50 000 corridas por casilla.) En el juguete con $T = 10$, que es casi el peor caso de Markov, $B_k$ mide $0{,}452$, $0{,}201$, $0{,}090$ y $0{,}041$ para $k = 1, \dots, 4$, frente a $q^k = 0{,}45^k$ y a la cota $2^{-k}$.

---

## ¿Qué tienen que cumplir las repeticiones para que la cuenta valga?

1. **Monedas nuevas e independientes de las anteriores.** Es el paso 4: hace falta que, condicionado a que las corridas $1, \dots, i-1$ fallaron, la corrida $i$ siga fallando con probabilidad a lo sumo $\frac12$. Si se reusan las monedas (por ejemplo, con un `random.seed(0)` fijo al empezar cada corrida), la corrida $i$ repite exactamente a la $1$, los eventos $F_i$ son el mismo evento, y $\Pr[\text{"no sé"}] = \Pr[F_1]$ no baja con $k$. Es la columna "mismas monedas" de la tabla, que se queda en $\approx 0{,}12$. Lo mismo pasa, en parte, si las monedas de una corrida dependen de las de otra de forma que el fallo de una haga más probable el de la siguiente.
2. **La misma entrada fija, elegida sin ver las monedas.** La hipótesis $\mathbb{E}[T_A(x, r)] \le T$ es para cada $x$ fija, con la esperanza sobre las monedas. Si un adversario pudiera elegir o cambiar la entrada después de ver las monedas, Markov no se aplicaría a la corrida (es la situación del ejercicio 10).
3. **Cada corrida empieza de cero y tiene su propio presupuesto $2T$.** El Teorema 1c habla de una corrida completa de $A$ desde el principio. Por eso la cuenta multiplica $k$ factores de $\frac12$. Para comparar, una sola corrida con presupuesto $2kT$ solo garantiza, por Markov, $\Pr[X > 2kT] \le \frac{1}{2k}$, que es mucho peor que $2^{-k}$: reiniciar con monedas nuevas es lo que convierte una cota lineal en una exponencial.
4. **Las respuestas tienen que ser verificables como correctas sin más trabajo**, cosa que aquí es automática: $A$ es Las Vegas, así que la primera respuesta que aparece es correcta y no hay que combinar corridas. Con un algoritmo que puede equivocarse habría que votar, y la cuenta sería otra (capítulo 15).

**Conclusión.** Correr $A$ con un cronómetro de $2T$ pasos y decir "no sé" si se acaba da un algoritmo que siempre termina en tiempo $2T$, nunca se equivoca y responde con probabilidad al menos $\frac12$, porque por Markov $\Pr[X > 2T] \le T/(2T)$. Repetirlo hasta $k$ veces da tiempo $2kT$ y probabilidad de responder al menos $1 - 2^{-k}$, siempre que cada repetición use monedas nuevas, independientes de las anteriores, sobre la misma entrada fija. Así, condicionado a los fallos anteriores, cada corrida vuelve a fallar con probabilidad a lo sumo $\frac12$. Con las monedas reusadas, repetir no sirve de nada.

## Código

`extra 07/generate.py` implementa un reloj que corta a $A$ al pasar del presupuesto, $B$ y $B_k$ (con la opción de reusar las monedas), y tres algoritmos Las Vegas: el quicksort aleatorio de la §2 (tiempo = comparaciones), la búsqueda al azar y el algoritmo de juguete. Mide la cola del tiempo contra Markov y la probabilidad de "no sé" de $B_k$. La salida queda en `salida.txt`.

**`fig1_esquema.png` (los dos algoritmos).** A la izquierda, $B$: correr $A$ contando pasos, devolver su respuesta si terminó en $2T$ pasos, y "no sé" si no, con la cuenta de Markov. A la derecha, $B_k$: corridas de $B$ con monedas nuevas, la primera respuesta que aparezca, el tiempo $2kT$ y el producto de probabilidades condicionales.

**`fig2_cola_y_markov.png` (Construye un algoritmo que termina en 2T).** A la izquierda, el histograma de las comparaciones de 20 000 corridas de quicksort con $n = 200$, con $T$ y el corte en $2T$, al que ninguna corrida llega. A la derecha, $\Pr[X > tT]$ medido para quicksort y para el juguete, contra la cota $1/t$ de Markov. El juguete se queda en $0{,}45$ hasta $t = 2$, muy cerca de la cota. Respalda la demostración, pero no la sustituye.

**`fig3_repeticiones.png` (¿Qué tienen que cumplir las repeticiones?).** Para la búsqueda al azar, la probabilidad de "no sé" de $B_k$ en escala logarítmica, en función de $k$. Con monedas nuevas, los puntos caen sobre $0{,}1216^k$, por debajo de la cota $2^{-k}$ (con $k = 6$ no hubo ningún "no sé" en 50 000 corridas). Con las mismas monedas en cada corrida, la curva se queda plana en $\approx 0{,}12$.
