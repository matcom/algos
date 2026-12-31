# Pregunta 3: 

Resuelve T(n) = 2T(sqrt(n)) + log2 n con un cambio de variable. (Pista: mira la recurrencia como función de m = log2 n.)

---

## Convenciones

- Para que $\sqrt n$ sea un entero en **todos** los niveles de la recursión, trabajamos primero con
  $$n = 2^{2^k}, \qquad k \ge 0,$$
  es decir, $n \in \{2, 4, 16, 256, 65536, \dots\}$. Con esos valores, $\sqrt{2^{2^k}} = 2^{2^{k-1}}$ es otra vez de la misma forma, y la recursión baja $2^{2^k} \to 2^{2^{k-1}} \to \cdots \to 2^{2^0} = 2$.
- El caso base es $T(2) = c_0$, con $c_0 \ge 0$ constante. (No se puede bajar a $n = 1$, porque $\sqrt 1 = 1$ y la recursión no avanzaría nunca.)
- Al final extendemos el resultado a **todo** $n$, con la versión $T(n) = 2T(\lfloor\sqrt n\rfloor) + \log_2 n$.

---

## El cambio de variable

**Idea.** La raíz cuadrada achica $n$ muchísimo, pero sobre el **exponente** actúa con suavidad: si $n = 2^m$, entonces $\sqrt n = 2^{m/2}$. Sacar raíz a $n$ es **dividir por 2** a $m = \log_2 n$, y el término $\log_2 n$ es simplemente $m$. Mirada como función de $m$, la recurrencia es de las que ya sabemos resolver.

**Definición.** Para $m = 2^k$, sea
$$S(m) := T(2^m).$$

**Lema 1 (la recurrencia transformada).** Para $m = 2^k$ con $k \ge 1$,
$$S(m) = 2\,S(m/2) + m, \qquad S(1) = c_0.$$

*Prueba.* $S(1) = T(2^1) = c_0$. Para $m = 2^k \ge 2$, $n = 2^m$ cumple $\sqrt n = 2^{m/2}$ con $m/2 = 2^{k-1}$ entero, y $\log_2 n = m$. Entonces
$$S(m) = T(2^m) = 2\,T(2^{m/2}) + m = 2\,S(m/2) + m. \qquad \square$$

Es **exactamente la recurrencia de mergesort**, $2S(m/2) + m$: el caso $r = a/b^d = 2/2^1 = 1$ del teorema de la §6, que da $S(m) = \Theta(m \log m)$. Como queremos el resultado exacto, la resolvemos sin $\Theta$.

**Teorema 2 (forma cerrada de $S$).** Para todo $k \ge 0$,
$$S(2^k) = 2^k\,(c_0 + k), \qquad\text{es decir,}\qquad S(m) = m\,(c_0 + \log_2 m).$$

**Demostración** (inducción en $k$).
1. *Base, $k = 0$.* $S(1) = c_0 = 2^0(c_0 + 0)$.
2. *Paso.* Si $S(2^{k-1}) = 2^{k-1}(c_0 + k - 1)$, por el lema 1
   $$S(2^k) = 2 \cdot 2^{k-1}(c_0 + k - 1) + 2^k = 2^k\,(c_0 + k - 1 + 1) = 2^k\,(c_0 + k). \qquad \blacksquare$$

## Volver a la variable original

Deshacemos el cambio con $m = \log_2 n$ y $\log_2 m = \log_2\log_2 n$.

**Corolario 3.** Para $n = 2^{2^k}$,
$$T(n) = S(\log_2 n) = \log_2 n \cdot \bigl(c_0 + \log_2 \log_2 n\bigr) = \Theta(\log n \cdot \log\log n).$$

*Prueba de la $\Theta$.* Para $n \ge 4$ ($k \ge 1$), $\log_2\log_2 n = k \ge 1$. Entonces
$$\log_2 n\,\log_2\log_2 n \;\le\; T(n) \;\le\; (1 + c_0)\,\log_2 n\,\log_2\log_2 n,$$
porque $c_0 + k \ge k$ y $c_0 + k \le c_0 k + k$. $\square$

**Con números** ($c_0 = 1$). El script itera la recurrencia original con enteros y comprueba la forma cerrada para $k = 0, \dots, 39$ y $c_0 \in \{0, 1, 5\}$.

| $k$ | $n = 2^{2^k}$ | $m = \log_2 n$ | $T(n)$ iterando | $m(1 + k)$ |
|---|---|---|---|---|
| 0 | 2 | 1 | 1 | 1 |
| 1 | 4 | 2 | 4 | 4 |
| 2 | 16 | 4 | 12 | 12 |
| 3 | 256 | 8 | 32 | 32 |
| 4 | 65536 | 16 | 80 | 80 |
| 5 | $2^{32}$ | 32 | 192 | 192 |

Por ejemplo, $T(16) = 2T(4) + 4 = 2(2T(2) + 2) + 4 = 2 \cdot 4 + 4 = 12$.

---

## Comprobación con el árbol de recursión

El mismo resultado sale del árbol, sin cambiar de variable. Es una buena manera de ver por qué el resultado tiene esa forma.

- El nivel $i$ tiene $2^i$ nodos de tamaño $n^{1/2^i} = 2^{m/2^i}$.
- Cada nodo trabaja $\log_2\bigl(n^{1/2^i}\bigr) = m/2^i$.
- El nivel completo trabaja $2^i \cdot m/2^i = m = \log_2 n$: **todos los niveles trabajan lo mismo**, como en mergesort.
- El tamaño llega a 2 cuando $m/2^i = 1$, es decir, en el nivel $i = \log_2 m = k$. Hay $k$ niveles internos ($i = 0, \dots, k-1$) y $2^k = m$ hojas, cada una de costo $c_0$.

Por lo tanto, $T(n) = k \cdot m + m\,c_0 = \log_2 n\,(\log_2\log_2 n + c_0)$, igual que antes. Para $n = 2^{16}$, son 4 niveles de 16 más $16\,c_0$ en las hojas: $T(2^{16}) = 64 + 16c_0$, que da $80$ con $c_0 = 1$ (figura 2).

**Por qué no se puede usar directamente el teorema de la §6.** El teorema pide subproblemas de tamaño $n/b$ con $b > 1$ constante. Aquí el subproblema mide $\sqrt n = n / \sqrt n$, y el "divisor" $\sqrt n$ no es constante. El cambio de variable convierte la raíz en una división por 2 y deja la recurrencia en la forma que el teorema sí cubre.

---

## Extensión a todo $n$

Para $n$ que no es una "torre" $2^{2^k}$, la versión natural es
$$T(n) = 2\,T\bigl(\lfloor \sqrt n \rfloor\bigr) + \log_2 n \quad (n \ge 4), \qquad T(2) = T(3) = c_0,$$
que coincide con la anterior en las torres, porque ahí $\lfloor\sqrt n\rfloor = \sqrt n$. (Para $n \ge 4$ vale $\lfloor\sqrt n\rfloor \ge 2$, así que la recursión siempre cae en el dominio.)

**Lema 4 (monotonía).** $T$ es no decreciente en $\{2, 3, 4, \dots\}$.

*Prueba.* Primero, $T(n) \ge c_0$ para todo $n$, por inducción: vale en 2 y 3, y para $n \ge 4$, $T(n) \ge 2c_0 \ge c_0$. Después probamos $T(n) \le T(n+1)$ por inducción fuerte en $n$.
- $n = 2$: $T(2) = T(3)$.
- $n = 3$: $T(3) = c_0 \le 2c_0 + 2 = T(4)$.
- $n \ge 4$: $2 \le \lfloor\sqrt n\rfloor \le \lfloor\sqrt{n+1}\rfloor < n$. Por hipótesis de inducción, $T$ es no decreciente en $\{2, \dots, n\}$, así que $T(\lfloor\sqrt n\rfloor) \le T(\lfloor\sqrt{n+1}\rfloor)$. Como además $\log_2 n < \log_2(n+1)$, se obtiene $T(n) \le T(n+1)$. $\square$

**Teorema 5.** Para todo $n \ge 16$,
$$\tfrac14\,\log_2 n\,\log_2\log_2 n \;\le\; T(n) \;\le\; (c_0 + 3)\,\log_2 n\,\log_2\log_2 n,$$
así que $T(n) = \Theta(\log n \log\log n)$ para todo $n$, no solo para las torres.

**Demostración.** Sea $k \ge 2$ con $2^{2^k} \le n < 2^{2^{k+1}}$, y escribamos $\ell = \log_2 n \in [2^k, 2^{k+1})$ y $\lambda = \log_2 \ell \in [k, k+1)$. Por el lema 4 y el corolario 3, aplicado en las dos torres vecinas:
- *Arriba:* $T(n) \le T\bigl(2^{2^{k+1}}\bigr) = 2^{k+1}(c_0 + k + 1)$. Como $2^k \le \ell$ y $k \le \lambda$, esto es $\le 2\ell\,(c_0 + 1 + \lambda)$. Con $\lambda \ge 2$, $c_0 + 1 \le \frac{c_0+1}{2}\lambda$, y queda $T(n) \le 2\ell\lambda\bigl(1 + \frac{c_0+1}{2}\bigr) = (c_0 + 3)\,\ell\lambda$.
- *Abajo:* $T(n) \ge T\bigl(2^{2^k}\bigr) = 2^k(c_0 + k) \ge 2^k k$. Como $\ell < 2^{k+1}$, $2^k > \ell/2$. Como $\lambda < k + 1$ y $\lambda \ge 2$, $k > \lambda - 1 \ge \lambda/2$. Entonces $T(n) > \frac{\ell}{2}\cdot\frac{\lambda}{2} = \frac{\ell\lambda}{4}$. $\blacksquare$

El script evalúa la versión con piso hasta $n = 2^{4096}$ (en $n = 2^e$ y $2^e \pm 1$). Con $c_0 = 1$, el cociente $T(n)/(\log_2 n \log_2\log_2 n)$ queda entre $0{,}826$ y $1{,}500$, dentro de las cotas $\frac14$ y $c_0 + 3 = 4$ del teorema. También comprueba la monotonía del lema 4 para $2 \le n \le 2^{20}$.

**Conclusión.** Con $m = \log_2 n$, la recurrencia $T(n) = 2T(\sqrt n) + \log_2 n$ se convierte en la de mergesort, $S(m) = 2S(m/2) + m$, cuya solución es $S(m) = m(c_0 + \log_2 m)$. Al volver a $n$:
$$T(n) = \log_2 n\,\bigl(T(2) + \log_2\log_2 n\bigr) = \Theta(\log n \cdot \log\log n),$$
exacto en $n = 2^{2^k}$ y, por monotonía, con las mismas cotas asintóticas para todo $n$.

## Código

`extra 03/generate.py` itera la recurrencia original con enteros exactos sobre las torres $n = 2^{2^k}$ (representando $n$ por su exponente) y comprueba $T(2^{2^k}) = 2^k(c_0 + k) = S(2^k)$ para $k \le 39$ y tres valores de $c_0$. También evalúa la versión con piso (`math.isqrt`) para todo $n$, comprueba la monotonía del lema 4 hasta $2^{20}$ y mide el cociente del teorema 5 hasta $2^{4096}$. Las cifras de la tabla y de la sección de extensión salen de su salida.

**`fig1_cambio_de_variable.png` (el cambio de variable).** Tres columnas: la recurrencia en $n$, la recurrencia en $m = \log_2 n$ (que es la de mergesort) y el resultado al deshacer el cambio. Abajo, la tabla de valores para $k = 0, \dots, 5$, con $T(n)$ iterado y $m(1 + k)$, que coinciden.

**`fig2_arbol_de_recursion.png` (comprobación con el árbol).** El árbol completo para $n = 2^{16}$. Cada nodo muestra su tamaño ($2^{16}, 2^8, 2^4, 2^2$) y lo que trabaja ($16, 8, 4, 2$). A la derecha se ve que cada uno de los 4 niveles trabaja $\log_2 n = 16$, y que hay $16$ hojas $T(2)$, en total $T(2^{16}) = 80$ con $c_0 = 1$.

**`fig3_crecimiento.png` (extensión a todo $n$).** A la izquierda, el cociente $T(n)/(\log_2 n \log_2\log_2 n)$: en verde, las torres, con el valor exacto $(c_0 + k)/k \to 1$, y en azul y naranja, la versión con piso en $n = 2^e$ y $n = 2^e - 1$. El cociente oscila (los saltos aparecen cuando $\lfloor\sqrt n\rfloor$ cruza una torre), pero queda acotado. A la derecha, $T(n)$ comparado con $\log_2 n$ y $(\log_2 n)^2$: crece apenas más rápido que $\log n$.

**`fig4_niveles_del_arbol.gif` (animación nivel por nivel).** Para $n = 2^{32}$, baja un nivel por fotograma. A la izquierda, el trabajo de cada nodo, que es $\log_2$ de su tamaño y se divide por 2 en cada nivel. A la derecha, el número de nodos, que se duplica, y el trabajo del nivel, que se mantiene siempre en $\log_2 n = 32$. Muestra por qué el cambio de variable da exactamente la recurrencia de mergesort.
