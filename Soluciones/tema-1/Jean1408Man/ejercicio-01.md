# Ejercicio 1 - Una computadora mil veces más rápida

## Enunciado

Una computadora nueva es **1000 veces más rápida** que la anterior. Se pide
estimar cuánto puede crecer, en una hora, el tamaño de entrada que se puede
resolver con:

1. un algoritmo de costo $\Theta(n^2)$;
2. un algoritmo de costo $\Theta(n\log n)$.

Trabajaremos como en la Conferencia 1: el tiempo es proporcional al número de
operaciones. Si la computadora original puede hacer $B$ operaciones en una
hora, la nueva puede hacer $1000B$ operaciones en una hora.

Para estimar los factores, modelamos los costos como $c n^2$ y $c n\log_2 n$,
respectivamente. La constante $c$ de cada algoritmo se mantiene al cambiar de
computadora y se cancela al comparar los presupuestos. Las cifras concretas
de la conferencia usan $c=1$; la notación $\Theta$ por sí sola no fija esa constante.

---

## 1. Algoritmo cuadrático

Llamemos $n_0$ al mayor tamaño de entrada que resuelve la computadora original
en una hora. Como su costo es proporcional a $n^2$:

$$
c n_0^2 = B.
$$

Sea $n_1$ el mayor tamaño que puede resolver la computadora nueva en una hora.
Como tiene mil veces más presupuesto de operaciones:

$$
c n_1^2 = 1000B.
$$

Dividiendo ambas igualdades, desaparecen $B$ y $c$:

$$
\frac{n_1^2}{n_0^2}=1000
\quad\Longrightarrow\quad
\frac{n_1}{n_0}=\sqrt{1000}\approx31.62.
$$

**Resultado.** Con un algoritmo cuadrático, una computadora 1000 veces más
rápida permite tratar entradas aproximadamente **31.6 veces más grandes**.

### Estimación numérica de la conferencia

La Conferencia 1 considera una computadora de $10^9$ operaciones por segundo. En
una hora puede hacer:

$$
B = 3600\cdot10^9 = 3.6\cdot10^{12}\text{ operaciones}.
$$

Con $c=1$, los tamaños máximos estimados son:

$$
\begin{aligned}
n_0 &= \sqrt{3.6\cdot10^{12}}\approx1.90\cdot10^6,\\
n_1 &= \sqrt{1000\cdot3.6\cdot10^{12}}=6.0\cdot10^7.
\end{aligned}
$$

Es decir, se pasa aproximadamente de **1 900 000** a **60 000 000** elementos.

---

## 2. Algoritmo casi lineal

Ahora el costo para una entrada de tamaño $n$ es proporcional a $n\log_2 n$.
Para la computadora original:

$$
c n_0\log_2 n_0 = B.
$$

Para la computadora mil veces más rápida:

$$
c n_1\log_2 n_1 = 1000B.
$$

No basta con multiplicar $n_0$ por 1000, porque al aumentar $n$ también aumenta
el término $\log_2 n$. Para ver el factor con precisión, escribimos:

$$
n_1 = x n_0.
$$

donde $x$ es el factor por el que crece el tamaño de entrada. Dividiendo las
ecuaciones de costo y sustituyendo $n_1=x n_0$, queda:

$$
\begin{aligned}
x\log_2(x n_0) &= 1000\log_2 n_0,\\
x\bigl(\log_2 n_0+\log_2 x\bigr) &= 1000\log_2 n_0.
\end{aligned}
$$

Esta ecuación muestra dos cosas importantes:

- el factor $x$ es menor que 1000, porque $x>1$ y $\log_2 x$ es positivo;
- a diferencia del caso cuadrático, $x$ depende del tamaño inicial
  $n_0$, por lo que no hay un único factor exacto sin fijar un presupuesto.

### Estimación numérica de la conferencia

Con $B=3.6\cdot10^{12}$ y $c=1$, resolvemos numéricamente las ecuaciones
anteriores. Los tamaños máximos, coherentes con la tabla de la Conferencia 1, son:

$$
\begin{aligned}
n_0 &\approx 9.8575\cdot10^{10},\\
n_1 &\approx 7.8009\cdot10^{13}.
\end{aligned}
$$

Entonces el factor real es:

$$
\frac{n_1}{n_0}
\approx\frac{7.8009\cdot10^{13}}{9.8575\cdot10^{10}}
\approx791.37.
$$

**Resultado.** Con un algoritmo de costo $n\log_2 n$, la computadora mil veces
más rápida permite tratar entradas aproximadamente **791 veces más grandes**
con el presupuesto de la conferencia.

---

## Conclusión y comparación

| Costo del algoritmo | Factor de aceleración de la máquina | Factor de crecimiento de la entrada |
| --- | ---: | ---: |
| $\Theta(n^2)$ | 1000 | $\sqrt{1000}\approx31.6$ |
| $\Theta(n\log_2 n)$ | 1000 | Aproximadamente **791** |

La conclusión es que una mejora de hardware beneficia mucho más a un
algoritmo casi lineal que a uno cuadrático. Aunque ambas computadoras difieren
por un factor de 1000 en velocidad, el algoritmo cuadrático solo gana un factor
de unas 32 veces en el tamaño de la entrada que logra procesar.
