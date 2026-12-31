# Pregunta 8: 

**[demostración]** (a) Demuestra que Held-Karp tiene exactamente $(n-1) 2^{n-2}$ estados y cuenta sus transiciones exactamente, en forma cerrada. Explica con tu fórmula por qué la razón de §10 tiende a $1/4$. (b) Para calcular los conjuntos de tamaño $k$ solo hacen falta los de tamaño $k - 1$. Si se guardan solo esas dos capas, ¿cuánta memoria hace falta? Da el orden exacto en función de $n$, en notación $\Theta$.

---

## Modelo

Held-Karp (§9) con $n$ ciudades: el estado es $(S, j)$ con $\emptyset \ne S \subseteq \{1, \dots, n-1\}$ y $j \in S$. El estado $(S, j)$ con $|S| = k \ge 2$ mira los $k - 1$ candidatos $i \in S \setminus \{j\}$: son sus **transiciones**, lo que cuenta la variable `transiciones` del código. Los estados con $|S| = 1$ no tienen transiciones. Se escribe $m = n - 1$, el número de ciudades sin contar la salida.

## (a) Estados y transiciones, exactos

**Estados: $(n-1)\,2^{n-2}$.** Un estado es un par $(S, j)$ con $j \in S$. Contando por $j$: hay $m = n - 1$ maneras de elegir $j$, y para cada una, $S$ es $\{j\}$ unido a cualquier subconjunto de las otras $m - 1$ ciudades, es decir, $2^{m-1} = 2^{n-2}$ maneras. En total, $(n-1)\,2^{n-2}$. $\square$

**Transiciones: $(n-1)(n-2)\,2^{n-3}$** (para $n \ge 3$; con $n = 2$ hay 0). Una transición es una terna $(S, j, i)$ con $i, j \in S$ e $i \ne j$: el estado $(S, j)$ mirando al candidato $i$. Contando primero el par ordenado $(i, j)$ de ciudades distintas, hay $m(m-1)$ maneras, y después $S$ es $\{i, j\}$ unido a cualquier subconjunto de las otras $m - 2$, es decir, $2^{m-2}$ maneras. En total,

$$T(n) = (n-1)(n-2)\,2^{n-3}. \qquad \square$$

Agrupando por tamaño se obtiene la misma cuenta, $T(n) = \sum_{k} \binom{m}{k} k(k-1)$, porque hay $\binom{m}{k}$ conjuntos de tamaño $k$, $k$ finales para cada uno y $k - 1$ candidatos por estado. La identidad $\binom{m}{k} k (k-1) = m(m-1)\binom{m-2}{k-2}$, sumada sobre $k$, da otra vez $m(m-1)\,2^{m-2}$.

El script comprueba las dos fórmulas contra el contador del `held_karp` del capítulo para $n = 2, \dots, 13$; por ejemplo, con $n = 4$ son 12 estados y 12 transiciones, como en el ejercicio 7.

**Por qué la razón de §10 tiende a $1/4$.** La cota de §10 es $2^{n-1}(n-1)^2$, y

$$\frac{T(n)}{2^{n-1}(n-1)^2} = \frac{(n-1)(n-2)\,2^{n-3}}{2^{n-1}(n-1)^2} = \frac14 \cdot \frac{n-2}{n-1} \;\longrightarrow\; \frac14.$$

La cota sobra por dos factores. El factor $\tfrac12 \cdot \tfrac12 = \tfrac14$ sale de que **un conjunto al azar contiene a una ciudad dada con probabilidad $1/2$**. La cota cuenta todos los $S$ para cada final $j$, y para cada candidato $i$, pero solo la mitad de los conjuntos contiene a $j$, y de esos, solo la mitad contiene a $i$. El factor $\frac{n-2}{n-1}$ sale de que el candidato tiene que ser distinto del final: hay $n - 2$ candidatos posibles, no $n - 1$. La razón crece hacia $1/4$ sin pasarse, como observó §10. Con $n = 12$ vale $10/44 \approx 0{,}2273$, el valor medido.

## (b) La memoria guardando solo dos capas

La **capa** $k$ son los estados con $|S| = k$: $\binom{m}{k}$ conjuntos por $k$ finales, es decir, $L_k = \binom{m}{k}\,k$ números. Para calcular la capa $k$ solo hacen falta los valores de la capa $k - 1$. Guardando solo esas dos, la memoria máxima es

$$M(n) = \max_{1 \le k \le m} \big(L_{k-1} + L_k\big).$$

**$M(n) = \Theta\big(2^n \sqrt n\big)$.** Se usa que $L_k = \binom{m}{k}k = m\binom{m-1}{k-1}$, y que el coeficiente binomial central es $\binom{M}{\lfloor M/2 \rfloor} = \Theta(2^M / \sqrt M)$. Este resultado se obtiene de la fórmula de Stirling y se cita sin demostración.

- **Cota superior.** Cada $L_k = m\binom{m-1}{k-1} \le m\binom{m-1}{\lfloor (m-1)/2 \rfloor} = m \cdot \Theta(2^{m-1}/\sqrt{m}) = \Theta(2^m \sqrt m)$, así que $M(n) \le 2 \max_k L_k = O(2^m \sqrt m)$.
- **Cota inferior.** Con $k - 1 = \lfloor (m-1)/2 \rfloor$, el término $L_k$ solo ya es $m \binom{m-1}{\lfloor (m-1)/2 \rfloor} = \Omega(2^m \sqrt m)$.

Con $m = n - 1$, $2^m\sqrt m = \Theta(2^n \sqrt n)$. $\square$

Comparada con la tabla entera, $(n-1)\,2^{n-2} = \Theta(2^n n)$, guardar dos capas ahorra un factor $\Theta(\sqrt n)$, no una constante. La razón $M(n)/(2^n\sqrt n)$ se acerca a $1/\sqrt{2\pi} \approx 0{,}399$, como predice Stirling para las dos capas centrales: el script da 0,3502, 0,3743, 0,3824 y 0,3865 para $n = 10, 20, 30, 40$. Las dos capas son, respecto de la tabla completa, el 49 % con $n = 10$, el 35 % con $n = 20$ y el 25 % con $n = 40$: la fracción baja como $1/\sqrt n$, lentamente.

Dos precisiones:

- **Con la tabla del código de §9.** El código reserva una fila de $n$ números para **cada** máscara, $2^{n-1} n$ números en total, aunque solo $(n-1)\,2^{n-2}$ son estados. Es el doble de lo necesario, pero sigue siendo $\Theta(2^n n)$.
- **Para guardar solo dos capas** hay que indexar los conjuntos de un tamaño fijo, por ejemplo con un diccionario o con el sistema combinatorio de numeración, en lugar de usar la máscara como índice de una lista de $2^{n-1}$ filas. Si no, la lista vuelve a tener $2^{n-1}$ filas. Además, la reconstrucción de la gira necesita los predecesores de todas las capas: con solo dos capas se obtiene el costo, pero para la gira hay que guardar los predecesores aparte o recalcular.

**Conclusión.** Hay $(n-1)\,2^{n-2}$ estados, uno por cada final y cada conjunto que lo contiene, y $(n-1)(n-2)\,2^{n-3}$ transiciones, una por cada par ordenado final–candidato y cada conjunto que contiene a los dos. Dividido por la cota de §10, queda $\frac14 \cdot \frac{n-2}{n-1} \to \frac14$. Guardando dos capas, la memoria es $\Theta(2^n\sqrt n)$, dominada por las capas centrales, frente a $\Theta(2^n n)$ de la tabla completa.

## Código

`extra 08/generate.py` corre el `held_karp` del capítulo para $n = 2, \dots, 13$ y comprueba con `assert` que sus contadores coinciden con las fórmulas cerradas y con las sumas por capas. También calcula $M(n)$ y su razón con $2^n\sqrt n$ hasta $n = 40$. La salida queda en `salida.txt`.

**`fig1_razon.png` ((a) por qué tiende a 1/4).** La razón transiciones/cota medida, sobre la curva $(n-2)/(4(n-1))$, que se acerca a $1/4$.

**`fig2_capas.png` ((b) las capas).** Para $n = 20$, cuántos números tiene cada capa; en verde las dos capas consecutivas más pesadas, que son las centrales.

**`fig3_memoria.png` ((b) el orden).** Las razones $M(n)/(2^n\sqrt n)$ y $(n-1)2^{n-2}/(2^n n)$: la primera se acerca a $1/\sqrt{2\pi}$ y la segunda a $1/4$. Las dos se estabilizan, así que los órdenes son $\Theta(2^n\sqrt n)$ y $\Theta(2^n n)$. Respalda la demostración, pero no la sustituye.
