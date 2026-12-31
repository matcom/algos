# Ejercicio 1. Verificación aleatoria de un producto de polinomios

> **[traza]** (capítulos 7 y 15) Alguien afirma que
> $$(1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3.$$
> (a) Comprueba la afirmación como en el capítulo 15: evalúa los dos lados en $r = 4$
> en $\mathbb Z_{17}$.
> (b) Encuentra todos los $r \in \mathbb Z_{17}$ para los que la comprobación dice
> "sí", y compara esa fracción con la cota $d/p$ del capítulo 7, §13.
> (c) Da un polinomio de grado 3, distinto del producto también en $\mathbb Z_{17}$,
> que pase la comprobación con la mayor probabilidad posible. ¿Alcanza la cota?
> ¿Qué afirmaciones falsas sobre los enteros no ve nunca la comprobación módulo 17?
> (d) ¿Cuántas rondas independientes hacen falta, según la cota, para que el error
> baje de $10^{-6}$? ¿Y si las rondas usan todas el mismo $r$?

## Resumen

En $r=4$ salen los residuos $8$ y $14$, así que la ronda rechaza. La igualdad falsa
solo pasa en $r=1,2$ y su probabilidad de error es $2/17$. Se construye un candidato
cúbico que alcanza $3/17$. Con esa cota hacen falta ocho rondas independientes para
bajar de $10^{-6}$. Si se reutiliza el punto, la probabilidad es la de una sola ronda.

[Capítulo 7. La transformada rápida de Fourier](../../../Lectures/2026/07-fft/notas.md) ·
[Capítulo 15. Algoritmos Monte Carlo](../../../Lectures/2026/15-monte-carlo/notas.md)

## 1. Evaluación en el punto dado

Sean $A=1+2x+3x^2$, $B=4+5x$, $P=AB$ y $Q=6+10x+23x^2+15x^3$. Como en el
capítulo 15, §3, se comparan las evaluaciones $A(r)B(r)$ y $Q(r)$. En $r=4$,

$$A(4)=57\equiv 6,\qquad B(4)=24\equiv 7,\qquad
P(4)\equiv 6\cdot 7\equiv 8\pmod{17}.$$

Por su parte, $Q(4)=6+40+368+960=1374\equiv14\pmod{17}$. Como $8\ne14$, la ronda
rechaza, y el punto $4$ es un testigo de que la igualdad es falsa.

## 2. Puntos que aceptan y cota del error

Para contar los puntos que aceptan, calculamos el producto completo y restamos:

$$P=4+13x+22x^2+15x^3,\qquad P-Q=-2+3x-x^2=-(x-1)(x-2).$$

Como $\mathbb Z_{17}$ es un cuerpo, la diferencia se anula exactamente en $1$ y $2$.
Con $r$ uniforme hay error con probabilidad $2/17$. El capítulo 7, §13, da la cota
$3/17$ al usar el grado máximo de los dos polinomios. Aquí el término cúbico se
cancela, y usar el grado de la diferencia da la cota ajustada $2/17$.

## 3. Un candidato que alcanza la cota y el efecto del módulo

Tomemos $Q^*=P+x(x-1)(x-2)$. Sus coeficientes en los enteros son los de
$4+15x+19x^2+16x^3$. En $\mathbb Z_{17}$ el coeficiente líder es $16$, así que
$Q^*$ tiene grado 3 y es distinto de $P$. La diferencia se anula exactamente en
$0,1,2$, de modo que la probabilidad de aceptar es $3/17$. Una diferencia no nula
de grado a lo sumo 3 tiene a lo sumo tres raíces, por lo que esa probabilidad es
máxima.

En este ejercicio todos los candidatos son de grado a lo sumo 3. Una igualdad falsa
sobre los enteros pasa en los 17 puntos si y solo si los coeficientes de la diferencia
son todos múltiplos de 17. En efecto, una diferencia no nula en $\mathbb Z_{17}[x]$
tendría a lo sumo tres raíces y no podría anularse en los 17 puntos. Por ejemplo,
$P+17x$ siempre pasa. Si se permiten grados mayores, también pueden pasar
diferencias que se reducen a un polinomio no nulo que se anula
en todo el cuerpo, como $x^{17}-x$. En general, son las diferencias divisibles por
$x^{17}-x$ después de reducir los coeficientes módulo 17, porque ese polinomio es
$\prod_{a\in\mathbb Z_{17}}(x-a)$.

## 4. Rondas independientes

La prueba sigue la del capítulo 15, §§5–6. Se rechaza si alguna ronda da valores
distintos. Para una afirmación falsa cuyo residuo es un polinomio no nulo de grado
a lo sumo 3, con puntos uniformes independientes el error acumulado está acotado por
$(3/17)^k$. Se cumple

$$(3/17)^8 < 10^{-6} < (3/17)^7,$$

así que, según la cota, **ocho rondas** bastan. En el peor caso también son
necesarias: el error de $Q^*$ es exactamente $(3/17)^k$, y con siete rondas todavía
supera $10^{-6}$. Para el candidato original, el error exacto $(2/17)^k$ baja del
umbral desde la séptima ronda.

Si todas las rondas usan el mismo $r$, coinciden sus resultados. El error sigue
siendo $2/17$ para $Q$ y $3/17$ para $Q^*$, por lo que ninguna cantidad de rondas lo
baja de $10^{-6}$. Si la igualdad falsa se vuelve una identidad módulo 17, ni
siquiera las rondas independientes ayudan.

## 5. Verificación numérica

El cuaderno [`ejercicio-01.ipynb`](ejercicio-01.ipynb) calcula el producto por
convolución, evalúa ambos candidatos en los 17 puntos mediante Horner y verifica
con fracciones exactas los números mínimos de rondas. Ejecuta sus celdas con Python 3
y `matplotlib` para reproducir los resultados y la figura.

![Figura 1](ejercicio-01.png)

*Figura 1. Puntos de aceptación del candidato original y del que alcanza la cota.
A la derecha, probabilidad de error con puntos independientes y con un solo punto
reutilizado.*

## 6. Conclusiones

La prueba detecta una desigualdad cuando encuentra un punto donde los residuos
difieren. El grado de la diferencia controla cuántos puntos pueden ocultarla, y
la independencia entre puntos permite multiplicar las probabilidades de error.
