# Pregunta 2: 

Demuestra que la fft de la §5 hace exactamente (n/2) log2 n multiplicaciones por potencias de ωn para n potencia de dos. Escribe la recurrencia exacta, sin O, y resuélvela.


---

## Convenciones

La `fft` de la §5 es

```
def fft(a, signo=1):
    n = len(a)                         # n es potencia de dos
    if n == 1:
        return a[:]
    pares, impares = fft(a[0::2], signo), fft(a[1::2], signo)
    y = [0] * n
    for k in range(n // 2):
        t = raiz(n, signo * k) * impares[k]
        y[k], y[k + n // 2] = pares[k] + t, pares[k] - t
    return y
```

Contamos las **multiplicaciones por potencias de $\omega_n$**: las de la línea `t = raiz(n, signo * k) * impares[k]`, que multiplica un valor por $\omega_n^{\pm k}$. Son las que la §5 cuenta como "$n/2$ multiplicaciones" del ciclo de combinar. No contamos el cálculo de `raiz(n, k)` (en el modelo aritmético cuesta $O(1)$, y la §9 los precalcula), ni las sumas y restas. Como en el capítulo, se cuenta la multiplicación aunque el factor sea $\omega^0 = 1$: el código la hace igual. Sea $M(n)$ el número de esas multiplicaciones en una llamada a `fft` con una lista de largo $n = 2^L$.

**Todas son por potencias de $\omega_n$.** Una llamada recursiva de tamaño $m = n/2^i$ multiplica por $\omega_m^{\pm k} = e^{\pm 2\pi i k/m} = \omega_n^{\pm 2^i k}$, que también es una potencia de $\omega_n$. Así que contar las multiplicaciones por potencias de $\omega_m$ en todas las llamadas es contar las multiplicaciones por potencias de $\omega_n$.

---

## Escribe la recurrencia exacta

1. **$n = 1$:** la llamada devuelve `a[:]` y no multiplica: $M(1) = 0$.
2. **$n \ge 2$:** la llamada hace dos llamadas recursivas sobre `a[0::2]` y `a[1::2]`, que tienen exactamente $n/2$ elementos cada una porque $n$ es par, y después el ciclo `for k in range(n // 2)`, que ejecuta la línea de la multiplicación exactamente $n/2$ veces, una por cada $k = 0, \dots, n/2 - 1$, sin ramas que la salten. No hay ninguna otra multiplicación por una potencia de $\omega$ en la llamada.

Entonces, para $n$ potencia de dos,
$$M(1) = 0, \qquad M(n) = 2\,M(n/2) + \frac n2 \quad (n \ge 2).$$
Es una igualdad, no una cota: la fft hace siempre los mismos pasos, sea cual sea el contenido de la lista.

---

## Resuélvela

**Teorema.** Para $n = 2^L$, $M(n) = \dfrac n2 \log_2 n$.

**Demostración** (inducción en $L$).
1. *$L = 0$:* $M(1) = 0 = \frac12 \cdot 0$.
2. *$L \ge 1$:* por hipótesis de inducción, $M(n/2) = \frac{n}{4}\log_2 \frac n2 = \frac n4 (L - 1)$. Entonces
$$M(n) = 2 \cdot \frac n4 (L - 1) + \frac n2 = \frac n2 (L - 1) + \frac n2 = \frac n2 L = \frac n2 \log_2 n. \qquad\blacksquare$$

**De dónde sale (el árbol).** Desenrollando la recurrencia, el nivel $i$ del árbol de recursión ($i = 0, \dots, L - 1$) tiene $2^i$ llamadas de tamaño $n/2^i$, y cada una hace $n/2^{i+1}$ multiplicaciones: el nivel entero hace $2^i \cdot n/2^{i+1} = n/2$. El nivel $L$ son las $n$ hojas, que no multiplican. Así,
$$M(n) = \sum_{i=0}^{L-1} 2^i \cdot \frac{n}{2^{i+1}} = L \cdot \frac n2 .$$
Es la recurrencia de mergesort de la §6 del capítulo 6, con razón $r = a/b^d = 2/2 = 1$: todos los niveles trabajan lo mismo, y el total es un nivel por la altura. Para $n = 4$ da $2 \cdot 2 = 4$, como se contó a mano en el ejercicio 1, y para $n = 8$, $4 \cdot 3 = 12$, las 12 mariposas de la figura 40.

**Una precisión: las triviales.** De esas multiplicaciones, las de $k = 0$ son por $\omega^0 = 1$ y no hacen nada; hay una por cada llamada interna, y las llamadas internas son $1 + 2 + \dots + n/2 = n - 1$. Si no se cuentan, la recurrencia es $M'(1) = 0$, $M'(n) = 2M'(n/2) + n/2 - 1$, y la solución es
$$M'(n) = \frac n2 \log_2 n - n + 1,$$
porque $2\left(\frac n4 (L-1) - \frac n2 + 1\right) + \frac n2 - 1 = \frac n2 L - n + 1$, con $M'(1) = 0$. Con $n = 1024$: $5120$ multiplicaciones en total, $1023$ de ellas por 1, y $4097$ no triviales.

**Comprobación con código.** El script instrumenta la `fft` de la §5 con un contador en la línea de la multiplicación, sin cambiar lo que calcula (para $n \le 256$ comprueba que da lo mismo que la `dft`). Para $n = 2^0, 2^1, \dots, 2^{16}$, el conteo coincide exactamente con $M(n)$ calculada por la recurrencia y con $(n/2)\log_2 n$ (por ejemplo, $114\,688$ con $n = 16\,384$ y $524\,288$ con $n = 65\,536$), cada nivel de la recursión hace exactamente $n/2$, y las no triviales son exactamente $(n/2)\log_2 n - n + 1$.

**Conclusión.** La fft de la §5 hace $M(1) = 0$ y $M(n) = 2M(n/2) + n/2$ multiplicaciones por potencias de $\omega_n$, exactamente, porque el ciclo de combinar se ejecuta $n/2$ veces en cada llamada de tamaño $n$. La solución es $M(n) = \frac n2 \log_2 n$: $\log_2 n$ niveles de $n/2$ cada uno. Sin contar las $n - 1$ multiplicaciones por $\omega^0 = 1$, son $\frac n2 \log_2 n - n + 1$.

## Código

`extra 02/generate.py` copia `raiz`, `dft` y `fft` de la §4 y la §5, y agrega a la `fft` un contador por nivel de la recursión, más uno para los factores $\omega^0 = 1$. Calcula $M(n)$ con la recurrencia y la compara con lo contado y con la fórmula para $n$ hasta $2^{16}$. Todos los números de la solución salen de su salida.

**`fig1_arbol_de_multiplicaciones.png` (Escribe la recurrencia exacta).** El árbol de recursión para $n = 16$. Cada llamada muestra su tamaño $m$ y, en rojo, sus $m/2$ multiplicaciones. A la derecha, la suma de cada nivel: $8$ en los 4 niveles internos, y $0$ en las hojas.

**`fig2_contadas_contra_formula.png` (comprobación experimental).** A la izquierda, en escala log-log, las multiplicaciones contadas en la fft (rojo), la fórmula $(n/2)\log_2 n$ (verde) y las no triviales (azul), para $n = 2$ a $2^{16}$. A la derecha, la razón entre contadas y fórmula, que es exactamente 1 en todos los $n$. Respalda la demostración, pero no la sustituye.

**`fig3_recurrencia_por_niveles.gif` (Resuélvela).** La recurrencia desenrollada para $n = 32$, un nivel por fotograma: cada barra es un nivel, de altura $2^i \cdot n/2^{i+1} = 16$, y el título lleva el acumulado, que termina en $(n/2)\log_2 n = 16 \cdot 5 = 80$.
