# Pregunta 4: 

La §11 dio con el árbol la cota superior O(n log n) para T(n) = T(n/3) + T(2n/3) + n. Demuestra que también es Ω(n log n). Cuidado: las ramas del árbol tienen largos distintos. ¿Hasta qué nivel existen todos los nodos?

---

## Convenciones

**Modelo.** Como los tamaños $n/3$ y $2n/3$ no son enteros en general, tomamos $T$ definida en los reales $n \ge 0$:
$$T(n) = T(n/3) + T(2n/3) + n \quad (n \ge 1), \qquad T(n) = t(n) \ge 0 \quad (0 \le n < 1),$$
donde $t$ es un caso base **cualquiera, pero no negativo**. Para la cota inferior no hace falta saber nada más de $t$.

**El árbol.** Cada nodo es una palabra $w \in \{1, 2\}^i$, que dice qué hijo se tomó en cada paso: el hijo **1** tiene tamaño $s/3$ y el hijo **2**, tamaño $2s/3$. El nodo $w$ con $a$ unos y $b$ doses ($a + b = i$) está en el nivel $i$ y tiene tamaño
$$s_w = n \cdot p_w, \qquad p_w = \left(\tfrac13\right)^{a}\left(\tfrac23\right)^{b}.$$
Un nodo es **interno** si $s_w \ge 1$: trabaja $s_w$ y tiene dos hijos. Si $s_w < 1$, es una **hoja** y cuesta $t(s_w) \ge 0$.

**Nivel completo.** El nivel $i$ es completo si sus $2^i$ nodos existen y son todos internos.

---

## ¿Hasta qué nivel existen todos los nodos?

En un mismo nivel, los nodos tienen tamaños distintos. El más chico es siempre el de la rama **siempre-1/3** ($w = 11\cdots1$), con $s = n/3^i$, y el más grande es el de la rama **siempre-2/3**, con $s = n(2/3)^i$.

**Lema 1 (los niveles completos).** El nivel $i$ es completo si y solo si $n/3^{i} \ge 1$, es decir, si y solo si
$$i \le \log_3 n .$$
Los niveles completos son, entonces, $0, 1, \dots, \lfloor \log_3 n \rfloor$.

*Prueba.* Para cada nodo del nivel $i$ vale $p_w \ge (1/3)^i$, porque cada factor es $\ge 1/3$. La igualdad se da en $w = 1^i$.
- ($\Leftarrow$) Si $n/3^i \ge 1$, entonces para todo $j \le i$ y todo nodo $w$ del nivel $j$, $s_w \ge n/3^j \ge n/3^i \ge 1$. Así que todos los nodos de los niveles $0, \dots, i$ son internos. En particular, los nodos de los niveles $0, \dots, i-1$ tienen sus dos hijos, y por inducción en $j$ el nivel $j$ tiene sus $2^j$ nodos.
- ($\Rightarrow$) Si $n/3^i < 1$, el nodo $1^i$, si existe, tiene tamaño $< 1$ y es una hoja, así que el nivel no es completo. $\square$

**Las ramas tienen largos distintos.** La rama siempre-1/3 tiene su último nodo interno en el nivel $\lfloor\log_3 n\rfloor$, y la siempre-2/3, en el nivel $\lfloor\log_{3/2} n\rfloor$. Entre esos dos niveles el árbol se va "deshilachando": hay niveles en los que **algunas** ramas ya se acabaron y otras siguen. Ahí el trabajo del nivel es estrictamente menor que $n$.

Con $n = 81$ (figura 1), los niveles $0, \dots, 4$ son completos ($\log_3 81 = 4$), la rama siempre-2/3 llega hasta el nivel $\lfloor\log_{3/2} 81\rfloor = 10$ y el trabajo por nivel es
$$81,\ 81,\ 81,\ 81,\ 81,\ \ 77{,}33,\ 55{,}11,\ 46{,}22,\ 15{,}80,\ 11{,}59,\ 1{,}40.$$

**Cuidado con el árbol de la §11.** La cota superior se obtiene suponiendo que **todos** los niveles hasta la rama más larga trabajan $n$: $T(n) \le n(\lfloor\log_{3/2} n\rfloor + 1) + \ldots$. Esa suposición sobreestima, y por eso sirve para acotar por arriba. Para la cota inferior hay que hacer lo contrario: quedarse solo con los niveles en los que **seguro** están todos los nodos.

---

## Demostración de la cota $\Omega(n\log n)$

**Lema 2 ($T$ no es negativa).** $T(n) \ge 0$ para todo $n \ge 0$.

*Prueba.* Por inducción en $j \ge 0$, sobre los intervalos $I_j = [0, (3/2)^j)$.
- *Base, $j = 0$:* en $[0, 1)$, $T = t \ge 0$.
- *Paso:* sea $n \in I_j \setminus I_{j-1}$, así que $n \ge 1$. Entonces $n/3 \le 2n/3 < (3/2)^{j-1}$, los dos argumentos están en $I_{j-1}$ y, por hipótesis, $T(n) = T(n/3) + T(2n/3) + n \ge 0 + 0 + n \ge 0$.

Como $\bigcup_j I_j = [0, \infty)$, vale para todo $n$. $\square$

**Lema 3 (desenrollar $i$ niveles completos).** Si $n/3^{i-1} \ge 1$ (es decir, si los niveles $0, \dots, i-1$ son completos), entonces
$$T(n) = i \cdot n + \sum_{w \in \{1,2\}^i} T(n\,p_w).$$

*Prueba* (inducción en $i$).
1. *$i = 0$:* la suma tiene un solo término, $w$ vacía con $p_w = 1$, y queda $T(n) = T(n)$.
2. *Paso de $i$ a $i + 1$:* supongamos $n/3^{i} \ge 1$. Entonces también $n/3^{i-1} \ge 1$ y vale la fórmula para $i$. Cada nodo del nivel $i$ cumple $n p_w \ge n/3^i \ge 1$, así que se le puede aplicar la recurrencia:
   $$T(n p_w) = T\!\left(n p_w \cdot \tfrac13\right) + T\!\left(n p_w \cdot \tfrac23\right) + n p_w = T(n p_{w1}) + T(n p_{w2}) + n p_w.$$
   Sumando sobre las $2^i$ palabras,
   $$\sum_{w \in \{1,2\}^i} T(n p_w) = \sum_{w' \in \{1,2\}^{i+1}} T(n p_{w'}) + n\sum_{w \in \{1,2\}^i} p_w,$$
   y por el binomio, $\sum_{w} p_w = \left(\frac13 + \frac23\right)^i = 1$. Reemplazando en la fórmula para $i$, queda $T(n) = (i+1)\,n + \sum_{w'} T(n p_{w'})$. $\square$

La identidad $\sum_w p_w = 1$ es lo que dice el árbol: **los tamaños de un nivel completo suman exactamente $n$**, porque los dos hijos de cada nodo se reparten su tamaño entero ($\frac s3 + \frac{2s}{3} = s$).

**Teorema 4 (cota inferior).** Para todo $n \ge 1$,
$$T(n) \;\ge\; n\,\bigl(\lfloor \log_3 n \rfloor + 1\bigr) \;\ge\; n \log_3 n .$$
En particular, $T(n) = \Omega(n \log n)$.

**Demostración.** Sea $i = \lfloor\log_3 n\rfloor + 1 \ge 1$. Entonces $n/3^{i-1} = n/3^{\lfloor\log_3 n\rfloor} \ge 1$, y el lema 3 da
$$T(n) = i \cdot n + \sum_{w \in \{1,2\}^i} T(n p_w) \;\ge\; i \cdot n,$$
porque cada término de la suma es $\ge 0$ por el lema 2. Por último, $\lfloor\log_3 n\rfloor + 1 > \log_3 n$. $\blacksquare$

En palabras: hay $\lfloor\log_3 n\rfloor + 1$ niveles en los que existen todos los nodos, cada uno trabaja exactamente $n$, y el resto del árbol no puede restar nada.

### Otra demostración, por sustitución

La misma cota sale sin árbol. Probamos, por inducción sobre los intervalos $I_j$ del lema 2, que
$$T(n) \ge n \log_3 n \quad\text{para todo } n \ge 1 .$$
- *Si $1 \le n < 3$:* $T(n) \ge n$ (por la recurrencia y el lema 2), y $n \log_3 n < n$ porque $\log_3 n < 1$.
- *Si $n \ge 3$:* los dos argumentos cumplen $n/3 \ge 1$ y $2n/3 \ge 2 \ge 1$, y son menores que $n$. Por hipótesis de inducción,
  $$T(n) \ge \tfrac n3\log_3\tfrac n3 + \tfrac{2n}{3}\log_3\tfrac{2n}{3} + n = \tfrac n3(\log_3 n - 1) + \tfrac{2n}{3}(\log_3 n + \log_3 2 - 1) + n = n\log_3 n + \tfrac{2n}{3}\log_3 2 \;\ge\; n \log_3 n. \qquad \blacksquare$$

La cuenta muestra de dónde viene el margen: el término $+n$ paga exactamente lo que se pierde al bajar un nivel ($\frac n3 + \frac{2n}{3} = n$), y sobra $\frac{2n}{3}\log_3 2 > 0$. Esta prueba es la "sustitución" de la §10, pero ahora para una cota **inferior**: no hace falta que las fracciones sumen menos de 1, basta con que sumen **exactamente** 1.

---

## Conclusión: $T(n) = \Theta(n \log n)$

Junto con la cota de la §11 queda $T(n) = \Theta(n\log n)$. Para que el cierre sea completo, la cota superior también sale de los mismos lemas, si el caso base está acotado, $t \le B$:
- Cada nivel trabaja **a lo sumo** $n$, porque los tamaños de los nodos internos de un nivel suman a lo sumo $\sum_w p_w\, n = n$.
- Un nodo del nivel $i$ es interno solo si $n(2/3)^i \ge 1$, es decir, si $i \le \log_{3/2} n$: hay a lo sumo $\lfloor\log_{3/2} n\rfloor + 1$ niveles con trabajo.
- En un árbol binario completo, las hojas son una más que los nodos internos. Los internos son a lo sumo $n$ por nivel (cada uno mide $\ge 1$ y suman $\le n$), así que las hojas cuestan a lo sumo $B\,(n(\lfloor\log_{3/2} n\rfloor + 1) + 1)$.

Por lo tanto,
$$n \log_3 n \;\le\; T(n) \;\le\; (1 + B)\,n\,(\lfloor\log_{3/2} n\rfloor + 1) + B.$$

Las dos cotas son $\Theta(n \log n)$, con constantes distintas: $\log_3 n \approx 0{,}91\ln n$ y $\log_{3/2} n \approx 2{,}47 \ln n$. El valor verdadero queda en medio. Con base $t = 0$, el script calcula $T(81) \approx 612{,}5$, entre $81 \cdot 5 = 405$ y $81 \cdot 11 = 891$, y $T(3^8) \approx 94\,836$, entre $9 \cdot 3^8 = 59\,049$ y $22 \cdot 3^8 = 144\,342$.

**Respuesta.** Todos los nodos existen hasta el nivel $\lfloor\log_3 n\rfloor$, el de la rama que siempre toma $1/3$, que es la más corta. Esos $\lfloor\log_3 n\rfloor + 1$ niveles trabajan $n$ cada uno, y con eso $T(n) \ge n\log_3 n = \Omega(n\log n)$. Los niveles más profundos, donde las ramas se van acabando, solo pueden sumar, nunca restar.

## Código

`extra 04/generate.py` calcula $T(n)$ exactamente, con base $t = 0$, de dos maneras que se comprueban entre sí: por recursión directa y sumando, para cada par $(a, b)$, los $\binom{a+b}{a}$ nodos internos de tamaño $n\,3^{-a}(2/3)^{b}$. Para unos 1500 valores de $n$ entre 1 y $10^9$ comprueba la cota del teorema 4, la de la sustitución ($T(n) - n\log_3 n \ge \frac{2n}{3}\log_3 2 \approx 0{,}42\,n$; el mínimo medido es $1{,}34\,n$) y la cota superior $n(\lfloor\log_{3/2} n\rfloor + 1)$. Los números de la solución salen de su salida.

**`fig1_arbol_en_franjas.png` (¿Hasta qué nivel existen todos los nodos?).** El árbol de $n = 81$ dibujado en franjas: cada nivel es una franja de ancho $n$ y cada nodo ocupa un tramo de largo igual a su tamaño, con sus hijos debajo, repartiéndose su tramo en $1/3$ y $2/3$. Los niveles $0, \dots, 4$ (azul) son franjas llenas que trabajan exactamente $81$. Desde el nivel 5 (naranja) aparecen huecos de las ramas que ya terminaron, en gris claro las hojas, y el trabajo baja: 77, 55, 46, ... hasta que la rama siempre-2/3 termina en el nivel 10.

**`fig2_trabajo_por_nivel.png` (demostración de la cota).** El trabajo de cada nivel para $n = 3^8$: los niveles $0, \dots, 8$ trabajan exactamente $n$, y su suma, $9n = 59\,049$, ya es una cota inferior de $T(n) \approx 94\,836$. Los niveles naranja, incompletos, decaen hasta el 21.

**`fig3_cotas.png` (conclusión).** $T(n)/n$, calculado exactamente para $1 \le n \le 10^9$, junto a la escalera $\lfloor\log_3 n\rfloor + 1$ del teorema 4 y a la cota superior $\log_{3/2} n + 1$. La curva queda siempre entre las dos, y las dos son rectas en escala logarítmica: $T(n) = \Theta(n\log n)$. Es una comprobación numérica, que respalda la demostración pero no la reemplaza.

**`fig4_niveles_animados.gif` (animación).** Construye la figura 1 nivel por nivel y lleva la cuenta de los niveles completos y del trabajo acumulado. Se ve que, a partir del nivel 5, cada nivel nuevo aporta menos que $n$.
