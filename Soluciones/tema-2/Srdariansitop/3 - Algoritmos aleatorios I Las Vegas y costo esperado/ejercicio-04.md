# Pregunta 4: 

Si en la familia de la sección 11 se permite a = 0, ¿sigue siendo universal? Da valores de p, m, x e y que respondan, y demuestra que de todos modos la probabilidad de colisión de cualquier par es a lo sumo 1/m + 1/p.

---

## Modelo

La familia de la §11 es $h_{a,b}(x) = ((ax + b) \bmod p) \bmod m$, con $p$ primo, universo $U = \{0, \dots, p-1\}$, $a \in \{1, \dots, p-1\}$ y $b \in \{0, \dots, p-1\}$, es decir, $p(p-1)$ funciones. Si además se permite $a = 0$, la familia pasa a ser
$$\mathcal H_0 = \{h_{a,b} : a, b \in \{0, \dots, p-1\}\},$$
con $p^2$ funciones, y $h$ se elige uniforme en $\mathcal H_0$. La definición de universal es la de la §10: para todo par $x \ne y$ de $U$, $\Pr_h[h(x) = h(y)] \le 1/m$. Para cada residuo $c \in \{0, \dots, m-1\}$, sea $n_c = |\{v \in \{0, \dots, p-1\} : v \equiv c \pmod m\}|$, de modo que $\sum_c n_c = p$.

---

## ¿Sigue siendo universal?

**No.** Un contraejemplo con números pequeños: $p = 3$, $m = 2$, $x = 0$, $y = 1$. Hay $3^2 = 9$ funciones, y $h_{a,b}(0) = b \bmod 2$, $h_{a,b}(1) = ((a + b) \bmod 3) \bmod 2$:

| | $b = 0$ | $b = 1$ | $b = 2$ |
|---|---|---|---|
| $a = 0$ | $0, 0$ choca | $1, 1$ choca | $0, 0$ choca |
| $a = 1$ | $0, 1$ | $1, 0$ | $0, 0$ choca |
| $a = 2$ | $0, 0$ choca | $1, 0$ | $0, 1$ |

(Cada casilla tiene $h(0), h(1)$.) Chocan 5 de las 9, así que $\Pr[h(0) = h(1)] = 5/9 \approx 0{,}556 > 1/2 = 1/m$, y la familia no es universal. La fila $a = 0$ choca entera, porque con $a = 0$ la función es la constante $b \bmod m$ y manda **todas** las claves a la misma cubeta. Las otras 6 funciones son la familia del capítulo, y en ellas el par choca 2 veces de 6, es decir, $1/3 \le 1/2$.

Con los números del capítulo ($p = 37$, $m = 8$) pasa lo mismo, aunque por poco: con $a = 0$ permitido, el par $(0, 1)$ choca en $173$ de $1369$ funciones, $0{,}12637 > 0{,}125$. Sin $a = 0$ choca en $136$ de $1332$, $0{,}10210$, que es el "peor par $0{,}102$" de la figura 44.

---

## Demuestra que la probabilidad de colisión es a lo sumo 1/m + 1/p

**Teorema 1.** Para todo par $x \ne y$ de $\{0, \dots, p-1\}$,
$$\Pr_{h \in \mathcal H_0}[h(x) = h(y)] \le \frac1m + \frac1p - \frac{1}{pm} < \frac1m + \frac1p.$$

**Demostración.** Elegir $(a, b)$ uniforme en $\{0,\dots,p-1\}^2$ es elegir $a$ uniforme y, de forma independiente, $b$ uniforme. Se separa según $a$ (probabilidad total).

1. **$a = 0$**, con probabilidad $\frac1p$. Entonces $h(x) = h(y) = b \bmod m$, y el par choca con probabilidad condicional 1.
2. **$a \ne 0$**, con probabilidad $1 - \frac1p$. Condicionado a esto, $(a, b)$ es uniforme entre los $p(p-1)$ pares con $a \ne 0$, es decir, $h$ es uniforme en la familia de la §11. Por el teorema de la §11 (que usa que $p$ es primo y que $x, y \in \{0, \dots, p-1\}$), el par choca con probabilidad condicional a lo sumo $\frac1m$.
3. Juntando las dos partes:
   $$\Pr[h(x) = h(y)] \le \frac1p \cdot 1 + \Bigl(1 - \frac1p\Bigr)\frac1m = \frac1m + \frac1p - \frac{1}{pm}.$$
   Como $\frac1{pm} > 0$, la cota es estrictamente menor que $\frac1m + \frac1p$. $\blacksquare$

Para $p = 3$, $m = 2$, el teorema permite hasta $\frac12 + \frac13 - \frac16 = \frac23$, y el valor real es $\frac59$. Para $p = 37$, $m = 8$, permite hasta $0{,}149$ (o $0{,}152$ con la cota más floja $\frac1m + \frac1p$), y el valor real es $0{,}126$.

**Lectura.** Permitir $a = 0$ añade una fracción $\frac1p$ de funciones que son pésimas (todo a una cubeta), y eso es lo único que se pierde: con $p$ grande frente a $m$, el exceso sobre $\frac1m$ es despreciable. El resultado se suele llamar "casi universal", y para el teorema de la §10 sigue alcanzando, porque da un largo esperado de a lo sumo $1 + (n-1)(\frac1m + \frac1p)$.

---

## Cuándo es universal: el valor exacto

El contraejemplo no es una casualidad del par $(0, 1)$. Con $a = 0$, la familia falla para **todo** par y **todo** $m$ distinto de $1$ y de $p$.

**Teorema 2.** Para todo par $x \ne y$ de $\{0, \dots, p-1\}$,
$$\Pr_{h \in \mathcal H_0}[h(x) = h(y)] = \frac{\sum_{c=0}^{m-1} n_c^2}{p^2},$$
que no depende del par. Este valor es $\le \frac1m$ si y solo si $m = 1$ o $m = p$. Por lo tanto $\mathcal H_0$ es universal solo con $m \in \{1, p\}$.

**Demostración.**
1. **Las funciones con $a \ne 0$.** Por la biyección de la §11, $(a, b) \mapsto (r, s) = ((ax + b) \bmod p, (ay + b) \bmod p)$ manda los $p(p-1)$ pares con $a \ne 0$ sobre los $p(p-1)$ pares $(r, s)$ con $r \ne s$, y el par choca si y solo si $r \equiv s \pmod m$. El número de funciones que chocan es entonces el número de pares ordenados de valores distintos de $\{0, \dots, p-1\}$ en una misma clase módulo $m$: $\sum_c n_c(n_c - 1)$.
2. **Las funciones con $a = 0$.** Chocan las $p$.
3. **Total.** $p + \sum_c n_c(n_c - 1) = \sum_c n_c + \sum_c n_c^2 - \sum_c n_c = \sum_c n_c^2$, de $p^2$ funciones. No aparecen ni $x$ ni $y$.
4. **Cuándo es $\le 1/m$.** Por la desigualdad de Cauchy-Schwarz con los vectores $(n_0, \dots, n_{m-1})$ y $(1, \dots, 1)$, $p^2 = \bigl(\sum_c n_c\bigr)^2 \le m\sum_c n_c^2$, con igualdad si y solo si todos los $n_c$ son iguales. Entonces $\frac{\sum n_c^2}{p^2} \ge \frac1m$ siempre, y vale $\le \frac1m$ (con igualdad) exactamente cuando todos los $n_c$ son iguales, es decir, cuando $m$ divide a $p$. Como $p$ es primo, eso es $m = 1$ o $m = p$. Si $m > p$, hay clases vacías y clases con un elemento, así que la desigualdad es estricta. $\blacksquare$

**Ejemplos.** Con $p = 3$, $m = 2$: $n = (2, 1)$ y $\frac{4 + 1}{9} = \frac59$. Con $p = 37 = 4 \cdot 8 + 5$, $m = 8$: cinco clases con 5 valores y tres con 4, así que $\sum n_c^2 = 5 \cdot 25 + 3 \cdot 16 = 173$, y se obtiene $\frac{173}{1369}$. Con $m = p$, todos los $n_c$ valen 1, y la probabilidad es $\frac{p}{p^2} = \frac1m$: con $a = 0$ las funciones son constantes, pero con $a \ne 0$ y $m = p$ la función es inyectiva en $\{0, \dots, p-1\}$, así que nunca hay choque, y las dos partes se compensan exactamente.

**Comprobación.** Para todo primo $p < 30$, todo $m$ entre 1 y $p + 5$ y todos los pares de $\{0, \dots, p-1\}$, el script cuenta las colisiones función por función. Comprueba que la probabilidad es la misma para todos los pares y vale $\sum n_c^2/p^2$, que no pasa de $\frac1m + \frac1p - \frac1{pm}$, y que queda $\le \frac1m$ exactamente cuando $m \in \{1, p\}$. Con $2 \le m \le p - 1$, la mayor razón entre la probabilidad y $\frac1m$ en ese barrido es $1{,}1249$, con $p = 29$ y $m = 22$.

**Conclusión.** Con $a = 0$ permitido, la familia **deja de ser universal**: con $p = 3$, $m = 2$, $x = 0$, $y = 1$ la probabilidad de colisión es $5/9 > 1/2$. En general, falla para todo par en cuanto $m \notin \{1, p\}$. De todos modos, la fracción $\frac1p$ de funciones constantes es lo único que estorba, y la probabilidad de colisión de cualquier par queda en a lo sumo $\frac1p + (1 - \frac1p)\frac1m < \frac1m + \frac1p$.

## Código

`extra 04/generate.py` enumera la familia con $a = 0$ permitido y cuenta, par por par, cuántas funciones hacen chocar a las dos claves. Imprime el ejemplo $p = 3$, $m = 2$ función por función, el caso $p = 37$, $m = 8$ con y sin $a = 0$, y el barrido sobre primos $p < 30$ que comprueba los Teoremas 1 y 2. La salida queda en `salida.txt`.

**`fig1_ejemplo_p3_m2.png` (¿Sigue siendo universal?).** Las nueve funciones con $p = 3$, $m = 2$, con los valores en $x = 0$ e $y = 1$. En rojo, las que hacen chocar al par. La fila $a = 0$ (recuadro azul) choca entera, y en total chocan 5 de 9.

**`fig2_tablero_p37_m8.png` (Demuestra que es a lo sumo 1/m + 1/p).** El tablero $a \times b$ con $p = 37$, $m = 8$ para el par $(0, 1)$: en rojo, las funciones que chocan. La fila $a = 0$ aporta 37 de 37, y las demás filas 136 de 1332, por debajo de $p(p-1)/m = 166{,}5$. Es la separación en dos partes de la demostración del Teorema 1.

**`fig3_barrido_en_m.png` (Cuándo es universal).** Con $p = 37$ y $m$ de 2 a 50, a la izquierda la probabilidad de colisión (la misma para todo par) con $a = 0$ permitido y sin él, junto a $\frac1m$ y $\frac1m + \frac1p$. A la derecha, la misma probabilidad multiplicada por $m$: con $a = 0$ queda por encima de 1 en todo $m$ salvo $m = p$, y siempre por debajo de $(\frac1m + \frac1p)\,m$. Respalda los teoremas, pero no los sustituye.
