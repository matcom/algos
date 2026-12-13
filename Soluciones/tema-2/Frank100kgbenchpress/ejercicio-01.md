## Solución

Sean

$$
P(x)=(1+2x+3x^2)(4+5x)
$$

y

$$
Q(x)=6+10x+23x^2+15x^3.
$$

Desarrollando el producto:

$$
P(x)=4+13x+22x^2+15x^3.
$$

Por tanto, la afirmación propuesta consiste en comprobar si $P(x)=Q(x)$.

Trabajando en $\mathbb{Z}_{17}$, tenemos:

$$
P(x)\equiv 4+13x+5x^2+15x^3\pmod{17}.
$$

La diferencia entre ambos polinomios es:

$$
\begin{aligned}
P(x)-Q(x)
&=-2+3x-x^2\\
&\equiv 15+3x+16x^2\pmod{17}.
\end{aligned}
$$

### (a) Comprobación en $r=4$

Evaluamos ambos lados en $r=4$.

Para el lado izquierdo:

$$
\begin{aligned}
P(4)
&=(1+2(4)+3(4)^2)(4+5(4))\\
&=(1+8+48)(4+20)\\
&=57\cdot 24\\
&=1368\\
&\equiv 8\pmod{17}.
\end{aligned}
$$

Para el lado derecho:

$$
\begin{aligned}
Q(4)
&=6+10(4)+23(4)^2+15(4)^3\\
&=6+40+368+960\\
&=1374\\
&\equiv 14\pmod{17}.
\end{aligned}
$$

Como

$$
P(4)\not\equiv Q(4)\pmod{17},
$$

la comprobación devuelve «no», detectando que la afirmación es falsa.

### (b) Valores de $r$ para los que la comprobación dice «sí»

La comprobación devuelve «sí» cuando:

$$
P(r)-Q(r)\equiv 0\pmod{17}.
$$

Sustituyendo la diferencia obtenida:

$$
-2+3r-r^2=0.
$$

Reordenando y factorizando:

$$
\begin{aligned}
r^2-3r+2&=0\\
(r-1)(r-2)&=0.
\end{aligned}
$$

Por tanto, los únicos valores que hacen que la comprobación devuelva «sí» son:

$$
\boxed{r=1,\; 2}.
$$

Como hay 17 elementos en $\mathbb{Z}_{17}$, la probabilidad de que la comprobación dé un falso positivo es:

$$
\boxed{\frac{2}{17}}.
$$

Según la cota del capítulo 7, un polinomio no nulo de grado $d$ sobre un campo con $p$ elementos tiene como máximo $d$ raíces distintas. Por tanto, la probabilidad de error está acotada por:

$$
\frac{d}{p}=\frac{2}{17}.
$$

En este caso, la probabilidad observada alcanza exactamente la cota teórica.

### (c) Construcción de un polinomio cúbico distinto que pase la comprobación con la mayor probabilidad posible

Queremos construir un polinomio $C(x)$, de grado 3 y distinto de $P(x)$ en $\mathbb{Z}_{17}[x]$, tal que la comprobación pase para el mayor número posible de valores de $r$.

Para conseguirlo, buscamos que la diferencia $P(x)-C(x)$ tenga tres raíces distintas. Tomamos:

$$
P(x)-C(x)=x(x-1)(x-2).
$$

Desarrollando:

$$
P(x)-C(x)=x^3-3x^2+2x.
$$

Despejando $C(x)$:

$$
\begin{aligned}
C(x)
&=P(x)-x(x-1)(x-2)\\
&=4+13x+22x^2+15x^3\\
&\quad -(x^3-3x^2+2x)\\
&=4+11x+25x^2+14x^3.
\end{aligned}
$$

Trabajando en $\mathbb{Z}_{17}$, obtenemos:

$$
\boxed{C(x)=4+11x+8x^2+14x^3}.
$$

Este polinomio es distinto de $P(x)$ y tiene grado 3.

La comprobación pasa cuando:

$$
P(r)-C(r)=r(r-1)(r-2)\equiv 0\pmod{17}.
$$

Esto sucede exactamente para:

$$
r=0,\; 1,\; 2.
$$

Por tanto, la probabilidad de que la comprobación dé «sí» es:

$$
\boxed{\frac{3}{17}}.
$$

Un polinomio no nulo de grado 3 sobre un campo no puede tener más de tres raíces distintas. Por tanto, no es posible conseguir una probabilidad mayor.

La cota teórica es:

$$
\frac{d}{p}=\frac{3}{17}.
$$

En consecuencia, la cota también se alcanza en este caso.

#### Afirmaciones falsas sobre los enteros que la comprobación módulo 17 nunca detecta

La comprobación no puede detectar diferencias entre polinomios que se anulan para todos los elementos de $\mathbb{Z}_{17}$.

Esto puede suceder de dos maneras:

1. Cuando la diferencia entre los polinomios tiene todos sus coeficientes múltiplos de 17. Por ejemplo:

$$
P(x)\quad\text{y}\quad P(x)+17x^2
$$

son polinomios distintos sobre los enteros, pero idénticos módulo 17.

2. Cuando la diferencia, reducida módulo 17, es múltiplo de $x^{17}-x$. Esto se debe a que todos los elementos de $\mathbb{Z}_{17}$ satisfacen:

$$
r^{17}=r.
$$

Por ejemplo, la afirmación $x^{17}=x$ es falsa como igualdad de polinomios sobre los enteros, pero pasa la comprobación para todos los valores de $r\in\mathbb{Z}_{17}$.

En general, si la diferencia de dos polinomios tiene una reducción módulo 17 divisible por $x^{17}-x$, la comprobación nunca podrá distinguirlos.

### (d) Número de rondas independientes necesarias para reducir el error por debajo de $10^{-6}$

Para la afirmación original, la diferencia entre los polinomios tiene grado 2. Según la cota, la probabilidad de error en una ronda es como máximo:

$$
\frac{2}{17}.
$$

Si realizamos $k$ rondas independientes, escogiendo un nuevo valor aleatorio de $r$ en cada una, la probabilidad de que todas las comprobaciones den un falso positivo queda acotada por:

$$
\left(\frac{2}{17}\right)^k.
$$

Queremos que:

$$
\left(\frac{2}{17}\right)^k<10^{-6}.
$$

Comprobamos:

$$
\left(\frac{2}{17}\right)^6
\approx 2.65\cdot 10^{-6}>10^{-6},
$$

mientras que:

$$
\left(\frac{2}{17}\right)^7
\approx 3.12\cdot 10^{-7}<10^{-6}.
$$

Por tanto, para la afirmación original hacen falta:

$$
\boxed{k=7\text{ rondas independientes}.}
$$

Si aplicamos el mismo razonamiento al polinomio cúbico construido en el apartado (c), la cota de error por ronda es $3/17$. En ese caso:

$$
\left(\frac{3}{17}\right)^7
\approx 5.33\cdot 10^{-6}>10^{-6},
$$

$$
\left(\frac{3}{17}\right)^8
\approx 9.40\cdot 10^{-7}<10^{-6}.
$$

Por tanto, para el caso cúbico serían necesarias:

$$
\boxed{k=8\text{ rondas independientes}.}
$$

#### ¿Qué sucede si todas las rondas utilizan el mismo valor de $r$?

En ese caso no se consigue reducir la probabilidad de error, porque las comprobaciones no son independientes.

Si el valor elegido hace que los dos polinomios coincidan módulo 17, todas las rondas devolverán «sí». Si no coinciden, todas devolverán «no».

Por tanto, repetir la comprobación utilizando el mismo $r$ mantiene la probabilidad de error original: $2/17$ para la afirmación del ejercicio o $3/17$ para el ejemplo cúbico.

Para reducir la probabilidad de error es imprescindible elegir un nuevo valor aleatorio e independiente de $r$ en cada ronda.