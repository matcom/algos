# Pregunta 7: 

Supón que n = 3^(k) en lugar de una potencia de dos. Parte A en tres polinomios según el resto del índice módulo 3. Enuncia y demuestra el lema que reemplaza al de la mitad, escribe la fórmula de combinación y la recurrencia, y di cuántas multiplicaciones hace por nivel.

---

## Convenciones

Como en la §4 y la §5: $\omega_n = e^{2\pi i/n}$ y la DFT es $y_k = A(\omega_n^k) = \sum_{j<n} a_j\,\omega_n^{jk}$ para $k = 0, \dots, n-1$. Ahora $n = 3^k$. Escribimos $\omega_3 = e^{2\pi i/3} = -\tfrac12 + \tfrac{\sqrt3}{2} i$, la raíz cúbica principal, que cumple $\omega_3^3 = 1$ y
$$1 + \omega_3 + \omega_3^2 = 0$$
(es $\frac{\omega_3^3 - 1}{\omega_3 - 1}$, porque $\omega_3 \ne 1$; también es el lema de la suma de la §6 con $n = 3$).

---

## Parte A en tres polinomios según el resto del índice módulo 3

Para $r = 0, 1, 2$, sea $A_r$ el polinomio con los coeficientes de índice $\equiv r \pmod 3$:
$$A_r(x) = \sum_{j=0}^{n/3 - 1} a_{3j + r}\, x^j .$$
Cada uno tiene $n/3$ coeficientes. Agrupando los términos de $A$ por el resto del exponente,
$$A(x) = A_0(x^3) + x\,A_1(x^3) + x^2 A_2(x^3),$$
que es la separación de la §3 con tres partes en lugar de dos: el término $a_{3j+r} x^{3j+r} = x^r \cdot a_{3j+r} (x^3)^j$ aparece exactamente una vez, en el sumando $r$. Por ejemplo, con $A = 1 + 2x + \dots + 9x^8$ ($n = 9$): $A_0 = 1 + 4x + 7x^2$, $A_1 = 2 + 5x + 8x^2$ y $A_2 = 3 + 6x + 9x^2$.

Para evaluar $A$ en las $n$ raíces $n$-ésimas hace falta evaluar cada $A_r$ en los **cubos** de esas raíces. El lema siguiente dice que esos cubos son solo $n/3$ puntos, y que vuelven a ser raíces de la unidad.

---

## Enuncia y demuestra el lema que reemplaza al de la mitad

**Lema del tercio.** Sea $n$ divisible por 3. Entonces:
1. $\omega_n^{k + n/3} = \omega_3\, \omega_n^k$ y $\omega_n^{k + 2n/3} = \omega_3^2\, \omega_n^k$ para todo $k$;
2. los cubos de las $n$ raíces $n$-ésimas de la unidad son las $n/3$ raíces $(n/3)$-ésimas, cada una exactamente tres veces: $(\omega_n^k)^3 = \omega_{n/3}^{k}$, y $k$, $k + n/3$ y $k + 2n/3$ tienen el mismo cubo.

**Demostración.**
1. $\omega_n^{n/3} = e^{2\pi i (n/3)/n} = e^{2\pi i/3} = \omega_3$. Entonces $\omega_n^{k + n/3} = \omega_n^k\,\omega_n^{n/3} = \omega_3\,\omega_n^k$, y aplicándolo dos veces, $\omega_n^{k + 2n/3} = \omega_3^2\,\omega_n^k$.
2. $(\omega_n^k)^3 = e^{2\pi i \cdot 3k/n} = e^{2\pi i k/(n/3)} = \omega_{n/3}^k$.
3. Como $\omega_{n/3}^{n/3} = 1$, el valor $\omega_{n/3}^k$ depende solo del resto de $k$ módulo $n/3$. Cuando $k$ recorre $0, \dots, n-1$, ese resto toma cada valor $j \in \{0, \dots, n/3 - 1\}$ exactamente tres veces, en $k = j$, $j + n/3$ y $j + 2n/3$.
4. Las $\omega_{n/3}^j$ con $j < n/3$ son distintas, porque son puntos distintos del círculo (ángulos $2\pi j/(n/3)$ distintos en $[0, 2\pi)$). Así que los cubos son exactamente las $n/3$ raíces $(n/3)$-ésimas, tres veces cada una. $\square$

Lo mismo que en la §4: no basta con que los cubos sean un tercio de los puntos; lo que hace seguir a la recursión es que el conjunto de abajo vuelve a ser de raíces de la unidad. Con $n = 3^k$, $n/3 = 3^{k-1}$ vuelve a ser divisible por 3 hasta llegar a $n = 1$. El script comprueba las dos partes para $n = 3$ a $243$.

---

## La fórmula de combinación

Sean $Y^{(r)} = \operatorname{DFT}(A_r)$, de tamaño $n/3$: $Y^{(r)}_k = A_r(\omega_{n/3}^k)$.

**Teorema (combinación de base 3).** Para $0 \le k < n/3$, con $t_1 = \omega_n^k\, Y^{(1)}_k$ y $t_2 = \omega_n^{2k}\, Y^{(2)}_k$:
$$\begin{aligned}
y_k &= Y^{(0)}_k + t_1 + t_2, \\
y_{k + n/3} &= Y^{(0)}_k + \omega_3\, t_1 + \omega_3^2\, t_2, \\
y_{k + 2n/3} &= Y^{(0)}_k + \omega_3^2\, t_1 + \omega_3\, t_2 .
\end{aligned}$$

**Demostración.** Sea $q \in \{0, 1, 2\}$ y $x = \omega_n^{k + qn/3}$.
1. Por la separación, $y_{k + qn/3} = A_0(x^3) + x\,A_1(x^3) + x^2 A_2(x^3)$.
2. Por la parte 2 del lema, $x^3 = \omega_{n/3}^{k + qn/3} = \omega_{n/3}^k$ (porque $\omega_{n/3}^{n/3} = 1$), así que $A_r(x^3) = Y^{(r)}_k$ para los tres $q$.
3. Por la parte 1, $x = \omega_3^q\,\omega_n^k$ y $x^2 = \omega_3^{2q}\,\omega_n^{2k}$. Entonces $y_{k + qn/3} = Y^{(0)}_k + \omega_3^q\, t_1 + \omega_3^{2q}\, t_2$.
4. Con $q = 0$, $1$ y $2$ salen las tres fórmulas, usando $\omega_3^{4} = \omega_3$ para $q = 2$.

La corrección de la FFT de base 3 sale por inducción en $k$ ($n = 3^k$), con el caso $n = 1$, $y_0 = a_0$, igual que en la §5. $\blacksquare$

**La forma con menos multiplicaciones.** Con $1 + \omega_3 + \omega_3^2 = 0$, $\omega_3 = -\tfrac12 + \tfrac{\sqrt3}2 i$ y $\omega_3^2 = -\tfrac12 - \tfrac{\sqrt3}2 i$, sean $s = t_1 + t_2$ y $d = t_1 - t_2$. Entonces
$$y_k = Y^{(0)}_k + s, \qquad y_{k + n/3} = Y^{(0)}_k - \tfrac12 s + \tfrac{\sqrt3}{2} i\, d, \qquad y_{k + 2n/3} = Y^{(0)}_k - \tfrac12 s - \tfrac{\sqrt3}{2} i\, d .$$
Es la misma cuenta: $\omega_3 t_1 + \omega_3^2 t_2 = -\tfrac12(t_1 + t_2) + \tfrac{\sqrt3}2 i (t_1 - t_2)$, y la tercera sale igual con $\omega_3$ y $\omega_3^2$ intercambiados, que cambia el signo de $\tfrac{\sqrt3}2 i$. El script comprueba las dos versiones contra la `dft` del capítulo para $n = 1, 3, \dots, 729$.

**Ejemplo.** $n = 3$, $A = 1 + 2x + 3x^2$: los $A_r$ son constantes y $Y^{(r)}_0 = a_r$. Con $k = 0$: $t_1 = 2$, $t_2 = 3$, $y_0 = 1 + 2 + 3 = 6$, $y_1 = 1 + 2\omega_3 + 3\omega_3^2 = 1 - \tfrac12 \cdot 5 + \tfrac{\sqrt3}2 i (2 - 3) = -\tfrac32 - \tfrac{\sqrt3}2 i$, y $y_2 = -\tfrac32 + \tfrac{\sqrt3}2 i$, como da el script. Con $n = 9$ y $A = 1 + 2x + \dots + 9x^8$: $Y^{(0)}_0 = 12$, $Y^{(1)}_0 = 15$, $Y^{(2)}_0 = 18$ (las sumas de coeficientes), y con $k = 0$: $y_0 = 45$, $y_3 = 12 + 15\omega_3 + 18\omega_3^2 = -4{,}5 - 1{,}5\sqrt3\, i \approx -4{,}5 - 2{,}598 i$ e $y_6 = -4{,}5 + 2{,}598 i$.

---

## La recurrencia

Se resuelven tres subproblemas de tamaño $n/3$, y la combinación hace, para cada uno de los $n/3$ valores de $k$, una cantidad constante de operaciones (2 multiplicaciones por los $\omega_n^{k}$, $\omega_n^{2k}$, 2 o 4 por constantes y 6 sumas). Así:
$$T(1) = \Theta(1), \qquad T(n) = 3\,T(n/3) + \Theta(n).$$
Por el Teorema Maestro del capítulo 6, con $a = b = 3$ y $d = 1$, $a/b^d = 1$, así que $T(n) = \Theta(n \log n)$: la misma clase que la de base 2, con $\log_3 n$ niveles en lugar de $\log_2 n$.

---

## Cuántas multiplicaciones hace por nivel

En el nivel $j$ del árbol ($j = 0, \dots, \log_3 n - 1$, contando desde la raíz) hay $3^j$ combinaciones de tamaño $m = n/3^j$, y cada una recorre $k < m/3$.

**Teorema (multiplicaciones por nivel).**
1. Por los factores $\omega_m^k$ y $\omega_m^{2k}$ (los "giros"), cada nivel hace $3^j \cdot \tfrac{m}{3} \cdot 2 = \tfrac{2n}{3}$ multiplicaciones.
2. Con la combinación directa, además, 4 multiplicaciones por constantes por cada $k$ ($\omega_3 t_1$, $\omega_3^2 t_2$, $\omega_3^2 t_1$, $\omega_3 t_2$): $\tfrac{4n}{3}$ por nivel, y en total **$2n$ por nivel**.
3. Con la forma de $s$ y $d$, solo 2 multiplicaciones por constantes por cada $k$ ($\tfrac12 s$ y $\tfrac{\sqrt3}2 i\, d$): $\tfrac{2n}{3}$ por nivel, y en total **$\tfrac{4n}{3}$ por nivel**.

**Demostración.** El número de $k$ en un nivel es $3^j \cdot \tfrac{m}{3} = 3^j \cdot \tfrac{n}{3^{j+1}} = \tfrac n3$, el mismo en todos los niveles. Se multiplica por las multiplicaciones por $k$ de cada versión: 2 giros, más 4 o 2 constantes. $\blacksquare$

Con $\log_3 n$ niveles, los totales son $\tfrac{2n}{3}\log_3 n$ giros, $2n \log_3 n$ multiplicaciones con la combinación directa y $\tfrac{4n}{3} \log_3 n$ con la forma de $s$ y $d$. El script los cuenta para $n = 3$ a $3^8 = 6561$ y coinciden: por ejemplo, con $n = 729$ son 6 niveles de $486 + 972 = 1458$ (directa) o $486 + 486 = 972$ (rápida), en total 8748 y 5832.

**Comparación con la base 2.** La FFT de la §5 hace $n/2$ multiplicaciones por nivel, en $\log_2 n$ niveles: $\tfrac n2 \log_2 n$. Pasando todo a unidades de $n \log_2 n$ (con $\log_3 n = \log_2 n / \log_2 3$):

| | por nivel | total / $(n \log_2 n)$ |
|---|---|---|
| base 2 | $n/2$ | $0{,}5$ |
| base 3, directa | $2n$ | $2/\log_2 3 \approx 1{,}262$ |
| base 3, con $s$ y $d$ | $4n/3$ | $(4/3)/\log_2 3 \approx 0{,}841$ |
| base 3, solo los giros | $2n/3$ | $(2/3)/\log_2 3 \approx 0{,}421$ |

Contando solo los giros (multiplicaciones complejas generales), la base 3 hace un poco menos que la base 2 ($0{,}42$ contra $0{,}5$), pero las multiplicaciones por constantes la ponen por encima. Las de la forma de $s$ y $d$ son más baratas que una multiplicación compleja general: $\tfrac12 s$ es multiplicar por un real, y $\tfrac{\sqrt3}2 i\, d$ son dos multiplicaciones reales y un intercambio de partes. Cuál gana en tiempo depende de cómo se cuente cada una; en multiplicaciones contadas como iguales, gana la base 2. (Los giros con $k = 0$ son por 1 y se podrían saltar, tanto en una base como en la otra; el conteo de arriba los incluye, como el de la §5.)

**Conclusión.** Partiendo $A = A_0(x^3) + x A_1(x^3) + x^2 A_2(x^3)$ por el resto del índice módulo 3, el lema del tercio ($\omega_n^{k + n/3} = \omega_3 \omega_n^k$, y los cubos de las raíces $n$-ésimas son las raíces $(n/3)$-ésimas, tres veces cada una) da la combinación $y_{k + qn/3} = Y^{(0)}_k + \omega_3^q\, \omega_n^k Y^{(1)}_k + \omega_3^{2q}\, \omega_n^{2k} Y^{(2)}_k$ para $q = 0, 1, 2$. La recurrencia es $T(n) = 3T(n/3) + \Theta(n) = \Theta(n \log n)$. Cada nivel hace $2n/3$ multiplicaciones por los giros, más $4n/3$ por constantes con la fórmula directa ($2n$ en total) o $2n/3$ usando $1 + \omega_3 + \omega_3^2 = 0$ ($4n/3$ en total).

## Código

`extra 07/generate.py` implementa `fft3` (combinación directa), `fft3_rapida` (con $s$ y $d$) y la `fft` de base 2 de la §5, con contadores de multiplicaciones por nivel. Las compara con la `dft` del capítulo, comprueba el lema del tercio, calcula los ejemplos y cuenta las multiplicaciones para $n = 3$ a $3^8$ y $n = 2$ a $2^{13}$, comprobando con `assert` las fórmulas $2n/3$, $2n$ y $4n/3$ por nivel. Todos los números de la solución salen de su salida.

**`fig1_lema_del_tercio.png` (Enuncia y demuestra el lema...).** A la izquierda, las 9 raíces novenas, coloreadas según $k \bmod 3$; a la derecha, sus cubos, que caen en las 3 raíces cúbicas, tres en cada una ($k$, $k+3$ y $k+6$). Es la figura 39 del capítulo, con tres en lugar de dos.

**`fig2_mariposa_de_tres.png` (La fórmula de combinación).** La combinación para un $k$: tres entradas ($Y^{(0)}_k$, $t_1$, $t_2$), tres salidas, y en cada flecha el factor ($1$, $\omega_3$ u $\omega_3^2$); abajo, la forma con $s$ y $d$.

**`fig3_multiplicaciones.png` (Cuántas multiplicaciones hace por nivel).** Las multiplicaciones contadas por el script, divididas entre $n \log_2 n$, para la base 2 y las tres cuentas de la base 3: son rectas horizontales en $0{,}5$; $1{,}26$; $0{,}84$ y $0{,}42$. Respalda el conteo, pero el conteo está demostrado en el texto.

**`fig4_niveles.gif` (La recurrencia).** El árbol de recursión de $n = 27$ nivel por nivel: cada nivel parte los índices por el resto módulo 3, y en cada nivel de combinación se hacen $2n/3 = 18$ giros.
