# Pregunta 2: 

Resuelve T(n) = 2T(n/2) + n/log2 n con el árbol de recursión, para n potencia de 2. ¿A qué caso del teorema de la §6 se parece, y por qué no se aplica?

---

## Convenciones

- Trabajamos con $n = 2^L$ y $L \ge 0$ entero.
- En $n = 1$ la recurrencia no tiene sentido, porque $\log_2 1 = 0$ y $n/\log_2 n$ no está definido. Por eso el caso base es $T(1) = c_0$, con $c_0 \ge 0$ una constante cualquiera, y la recurrencia vale para $L \ge 1$:
  $$T(2^L) = 2\,T(2^{L-1}) + \frac{2^L}{L}.$$
- $H_L = 1 + \frac12 + \cdots + \frac1L$ es el $L$-ésimo número armónico, con $H_0 = 0$.

---

## Resolución con el árbol de recursión

**El árbol.** La raíz tiene tamaño $n$ y cada nodo de tamaño $s \ge 2$ tiene dos hijos de tamaño $s/2$. El nivel $i$ tiene entonces $2^i$ nodos de tamaño $n/2^i = 2^{L-i}$, y los nodos internos ocupan los niveles $i = 0, 1, \dots, L-1$. En el nivel $L$ hay $2^L = n$ hojas de tamaño 1.

**Trabajo de un nodo.** Sin contar a sus hijos, un nodo de tamaño $s = 2^{L-i}$ trabaja
$$\frac{s}{\log_2 s} = \frac{2^{L-i}}{L-i}.$$

**Trabajo de un nivel.** El nivel $i$, con $0 \le i \le L-1$, trabaja
$$2^i \cdot \frac{2^{L-i}}{L-i} = \frac{n}{L-i},$$
y el nivel de las hojas trabaja $n \cdot c_0$. Para $n = 16$ ($L = 4$), los niveles trabajan $\frac{16}{4}, \frac{16}{3}, \frac{16}{2}, \frac{16}{1}$, es decir, $4,\ 5{,}\overline{3},\ 8,\ 16$, más $16c_0$ en las hojas (figura 2).

**Suma por niveles.** Si cambiamos el índice a $j = L - i$, que recorre $L, L-1, \dots, 1$,
$$T(n) = \sum_{i=0}^{L-1} \frac{n}{L-i} + n\,c_0 = n \sum_{j=1}^{L} \frac1j + n\,c_0 = n\,\bigl(H_L + c_0\bigr).$$

La suma ya **no es geométrica**: es la serie armónica, recorrida desde el nivel más profundo hacia la raíz. Los niveles de abajo aportan $n, \frac n2, \frac n3, \dots$ y los de arriba casi lo mismo entre sí ($\frac{n}{L}, \frac{n}{L-1}, \dots$).

El árbol sugiere la forma cerrada. La demostramos ahora sin el dibujo.

**Teorema 1 (forma cerrada).** Para todo $L \ge 0$,
$$T(2^L) = 2^L\,\bigl(c_0 + H_L\bigr).$$

**Demostración** (inducción en $L$).
1. *Base, $L = 0$.* $T(1) = c_0 = 2^0 (c_0 + H_0)$, porque $H_0 = 0$.
2. *Paso.* Supongamos que la fórmula vale para $L - 1 \ge 0$. Por la recurrencia y la hipótesis,
   $$T(2^L) = 2 \cdot 2^{L-1}\bigl(c_0 + H_{L-1}\bigr) + \frac{2^L}{L} = 2^L\Bigl(c_0 + H_{L-1} + \frac1L\Bigr) = 2^L\bigl(c_0 + H_L\bigr). \qquad \blacksquare$$

Por ejemplo, con $c_0 = 0$, $T(16) = 16 \cdot H_4 = 16 \cdot \frac{25}{12} = \frac{100}{3}$, que es lo que da iterar la recurrencia ($T(2) = 2$, $T(4) = 6$, $T(8) = \frac{44}{3}$, $T(16) = \frac{88}{3} + 4 = \frac{100}{3}$).

**Lema 2 (el número armónico).** Para todo $L \ge 1$,
$$\ln(L+1) \;\le\; H_L \;\le\; 1 + \ln L.$$

*Prueba.* La función $1/x$ es decreciente en $(0, \infty)$. Por lo tanto, para cada $j \ge 1$,
$$\int_j^{j+1} \frac{dx}{x} \le \frac1j, \qquad\text{y para } j \ge 2, \qquad \frac1j \le \int_{j-1}^{j} \frac{dx}{x}.$$
Sumando la primera desigualdad para $j = 1, \dots, L$ se obtiene $\ln(L+1) \le H_L$. Sumando la segunda para $j = 2, \dots, L$ y agregando el término $j = 1$ se obtiene $H_L \le 1 + \int_1^L \frac{dx}{x} = 1 + \ln L$. $\square$

**Corolario 3.** $T(n) = \Theta(n \log\log n)$ para $n$ potencia de 2.

*Prueba.* Sea $n = 2^L$ con $L \ge 2$, de modo que $\ln L \ge \ln 2 > 0$.
- *Cota inferior.* Por el teorema 1 y el lema 2, $T(n) \ge n\,H_L \ge n \ln(L+1) \ge n \ln L$.
- *Cota superior.* $T(n) = n(c_0 + H_L) \le n(c_0 + 1 + \ln L)$. Como $\ln L \ge \ln 2$, la constante cumple $c_0 + 1 \le \frac{c_0 + 1}{\ln 2}\ln L$, así que $T(n) \le \bigl(1 + \frac{c_0+1}{\ln 2}\bigr)\, n \ln L$.

Con $L = \log_2 n$, el factor $\ln L = \ln \log_2 n$ es $\Theta(\log \log n)$ en cualquier base (cambiar de base multiplica por una constante). $\square$

El script lo confirma con aritmética exacta (fracciones): $T(2^L) = 2^L(c_0 + H_L)$ para $L = 0, \dots, 60$ y $c_0 \in \{0, 1, 7\}$. Por ejemplo, $T(2^{60})/2^{60} = H_{60} \approx 4{,}68$, mientras que $L = 60$: la función crece muchísimo más despacio que $n \log n$.

---

## ¿A qué caso del teorema de la §6 se parece?

Recordemos el teorema: si $T(n) = aT(n/b) + \Theta(n^d)$ y $r = a/b^d$, entonces $T(n)$ es $\Theta(n^d)$ si $r < 1$, $\Theta(n^d \log n)$ si $r = 1$ y $\Theta(n^{\log_b a})$ si $r > 1$.

Aquí $a = b = 2$ y el número de hojas es $n^{\log_b a} = n$. El trabajo de la raíz, $n/\log_2 n$, es **casi** $n$: le falta solo un factor logarítmico.

**Se parece al caso $r = 1$** (el de mergesort, $2T(n/2) + n$, con $d = 1$ y $r = 2/2^1 = 1$). En ese caso todos los niveles trabajan lo mismo. Aquí los niveles de arriba trabajan casi lo mismo: la razón entre el nivel $i+1$ y el nivel $i$ es
$$\frac{n/(L-i-1)}{n/(L-i)} = \frac{L-i}{L-i-1} = 1 + \frac{1}{L-i-1},$$
que es casi 1 cerca de la raíz (en $n = 2^{30}$, la razón entre el nivel 1 y el 0 es $30/29 \approx 1{,}034$). Si uno "redondea" $n/\log_2 n$ a $n^1$, el teorema contestaría $\Theta(n \log n)$.

También se puede caer en la tentación contraria: como $f(n)$ es un poco más chico que el número de hojas, $n^{\log_b a} = n$, uno pensaría que "ganan las hojas", como en el caso $r > 1$, y contestaría $\Theta(n)$.

Las dos respuestas están mal. La verdadera, $\Theta(n \log\log n)$, queda **estrictamente entre** las dos:
$$\frac{n \log\log n}{n} = \log\log n \to \infty, \qquad \frac{n \log\log n}{n \log n} = \frac{\log\log n}{\log n} \to 0.$$

## ¿Por qué no se aplica?

**La razón formal: $f(n) = n/\log_2 n$ no es $\Theta(n^d)$ para ningún $d$.** El teorema exige un trabajo $f(n) = \Theta(n^d)$ con $d \ge 0$ **constante**, y ese $d$ no existe.

**Proposición 4.** Para todo $d \ge 0$, $\dfrac{n}{\log_2 n} \ne \Theta(n^d)$.

*Prueba.* Consideramos el cociente $q_d(n) = \dfrac{n/\log_2 n}{n^d} = \dfrac{n^{1-d}}{\log_2 n}$. Ser $\Theta(n^d)$ exige que $q_d$ quede entre dos constantes positivas para todo $n$ grande.
- *Si $d \ge 1$:* $n^{1-d} \le 1$, así que $q_d(n) \le 1/\log_2 n \to 0$. Ninguna constante positiva acota a $q_d$ por debajo, y $f \ne \Omega(n^d)$.
- *Si $0 \le d < 1$:* sea $\varepsilon = 1 - d > 0$. Con $n = 2^k$, $q_d(2^k) = 2^{\varepsilon k}/k$, y $2^{\varepsilon k}/k \to \infty$ porque una exponencial le gana a cualquier polinomio. Ninguna constante acota a $q_d$ por arriba, y $f \ne O(n^d)$. $\square$

El script calcula cuándo se ve eso en la práctica: con $d = 0{,}9$, el cociente recién supera 1 desde $\log_2 n = 59$ (figura 5). Ningún experimento con $n$ "razonable" distinguiría $n/\log n$ de $n^{0{,}9}$, pero la demostración sí.

**La razón de fondo: la demostración del teorema no se puede imitar.** La prueba de la §6 usa que el nivel $i$ trabaja $\Theta(n^d r^i)$, es decir, que **cada nivel es $r$ veces el anterior, con $r$ fijo**, y suma una serie geométrica. Aquí la razón entre niveles consecutivos es $1 + \frac{1}{L-i-1}$:

- no es constante, porque va de casi 1 en la raíz a 2 entre los dos últimos niveles internos (figura 4);
- y ninguno de los tres desenlaces de una serie geométrica ocurre. No es $r = 1$: los niveles no son iguales y la suma no es $n(L+1)$, sino $n H_L$. No es $r > 1$: el último nivel interno, que trabaja $n$, es una fracción $1/H_L \to 0$ del total, así que las hojas no mandan. No es $r < 1$: la raíz, que trabaja $n/L$, también es una fracción que tiende a 0.

El costo se reparte entre todos los niveles en proporciones $1, \frac12, \frac13, \dots$ contadas desde abajo, y por eso aparece un número armónico, es decir, un logaritmo **del número de niveles**: $\log L = \log\log n$.

**Comentario.** Es la misma situación que la §7 del capítulo con $2T(n/2) + n\log_2 n$, donde el trabajo por nivel "baja de a poco" y la suma es aritmética. Aquí, en cambio, sube de a poco y la suma es armónica. Las versiones extendidas del Teorema Maestro que admiten $f(n) = n^{\log_b a}\log^k n$ dan, para $k = -1$, exactamente $\Theta(n^{\log_b a}\log\log n)$, que coincide con lo que obtuvimos. La versión con potencias de la §6 no cubre este caso.

**Conclusión.** Para $n = 2^L$, $T(n) = n\,(T(1) + H_{\log_2 n}) = \Theta(n \log\log n)$. Se parece al caso $r = 1$, el de mergesort, porque $n/\log_2 n$ es casi $n^{\log_2 2} = n$. Pero el teorema no se aplica, porque $n/\log_2 n$ no es $\Theta(n^d)$ para ningún $d$: los niveles no forman una progresión geométrica y la respuesta queda entre $\Theta(n)$ y $\Theta(n \log n)$.

## Código

`extra 02/generate.py` itera la recurrencia con `fractions.Fraction`, sin redondeo, y comprueba la forma cerrada $T(2^L) = 2^L(c_0 + H_L)$ para $L \le 60$ y tres valores de $c_0$. También comprueba que la suma de los niveles da $n H_L$ y que vale el lema 2 para $L \le 40$. Imprime los valores de $H_L$ que cita el texto, $T(16) = 100/3$ y el primer $\log_2 n$ desde el que $f(n)/n^{0{,}9}$ supera 1.

**`fig1_trabajo_por_nivel.png` (el trabajo por nivel).** Para $n = 2^{10}$, compara el trabajo de cada nivel con el de mergesort, que es $n$ en todos. Aquí el nivel $i$ trabaja $n/(10 - i)$: sube hacia las hojas, pero de a poco. La suma da $n H_{10} \approx 2999{,}3$, contra $n \cdot L = 10240$ de mergesort.

**`fig2_arbol_de_recursion.png` (resolución con el árbol).** El árbol completo para $n = 16$, con el trabajo $s/\log_2 s$ de cada nodo y el total de cada nivel a la derecha: $n/4, n/3, n/2, n/1$, más $16 \cdot T(1)$ en las hojas. Es el cálculo de la sección de resolución, hecho con números.

**`fig3_crecimiento.png` (corolario 3).** A la izquierda, $T(n)/n$ evaluado exactamente con $T(1) = 0$, junto a $\ln L + \gamma$ y a las dos cotas del lema 2: los puntos quedan siempre entre ellas. A la derecha, $T(n)/n$ comparado con lo que darían $\Theta(n)$ (una constante) y $\Theta(n \log n)$ (que crece como $L$): la curva queda en medio.

**`fig4_razon_entre_niveles.png` (por qué no se aplica).** La razón entre niveles consecutivos para $n = 2^{30}$. Si el teorema se aplicara, sería una recta horizontal, la $r$ fija. En cambio, empieza en $30/29 \approx 1{,}03$ y termina en 2.

**`fig5_f_no_es_potencia.png` (proposición 4).** $\log_2(f(n)/n^d)$ para $d = 1;\ 0{,}99;\ 0{,}95;\ 0{,}9$. Con $d = 1$ baja sin parar, porque el cociente tiende a 0. Con $d < 1$ termina subiendo sin cota, pero recién para $n$ astronómicos: con $d = 0{,}9$, el cociente pasa de 1 desde $\log_2 n = 59$. Ilustra la proposición, pero no la sustituye.

**`fig6_suma_de_niveles.gif` (animación de la suma).** Para $n = 2^{12}$, va sumando los niveles uno por uno y muestra el acumulado dividido por $n$. Se ve cómo los últimos niveles aportan $\ldots, \frac13, \frac12, 1$ y el total se queda en $H_{12} \approx 3{,}10$, muy lejos de $L = 12$.
