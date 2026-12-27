# Ejercicio 1: verificar un producto de polinomios

> 1. **[traza]** (capítulos 7 y 15) Alguien afirma que
>    $$(1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3.$$
>    (a) Comprueba la afirmación
>    como en el capítulo 15: evalúa los dos lados en $r = 4$ en $\mathbb Z_{17}$.
>    (b) Encuentra todos los $r \in \mathbb Z_{17}$ para los que la comprobación dice
>    "sí", y compara esa fracción con la cota $d/p$ del capítulo 7, §13. (c) Da un
>    polinomio de grado 3, distinto del producto también en $\mathbb Z_{17}$, que pase
>    la comprobación con la mayor probabilidad posible. ¿Alcanza la cota? ¿Qué
>    afirmaciones falsas sobre los enteros no ve nunca la comprobación módulo 17? (d) ¿Cuántas rondas independientes hacen
>    falta, según la cota, para que el error baje de $10^{-6}$? ¿Y si las rondas usan
>    todas el mismo $r$?

**Código:** [`ejercicio-01.py`](ejercicio-01.py). Recorre los 17 residuos y calcula
las cotas con fracciones exactas.

**Resultado.** La igualdad es falsa. Solo pasa en $1$ y $2$. En el peor caso
entre cúbicas distintas del producto módulo 17, el error es $3/17$ por ronda
y hacen falta **8 rondas independientes** para la garantía pedida.

**Intuición.** Si los valores difieren en un solo punto, ya tenemos un
contraejemplo. Si coinciden, quizá escogimos una raíz de la diferencia.
Para saber con qué probabilidad ocurre eso, contamos esas raíces.

## (a) ¿Qué pasa en 4?

Llamemos $P$ al producto y $Q$ al lado derecho. Sin desarrollar el producto,
obtenemos, módulo 17,

$$
P(4)=(1+8+48)(4+20)=57\cdot24=1368\equiv8,
$$

$$
Q(4)=6+40+368+960=1374\equiv14.
$$

Como $8\ne14$, la comprobación rechaza la igualdad. También queda refutada
sobre los enteros: dos enteros iguales tienen el mismo residuo.

## (b) ¿Dónde dice «sí»?

Desarrollemos ahora el producto para ver qué se cancela:

$$
P(x)=4+13x+22x^2+15x^3,\qquad Q(x)-P(x)=2-3x+x^2=(x-1)(x-2).
$$

Como $\mathbb Z_{17}$ es un cuerpo, el producto de los dos factores se anula
exactamente en $1$ y $2$. Con $r$ uniforme, la probabilidad es **$2/17$**.
La cota $d/p$ da $3/17$ si solo sabemos que ambos grados son a lo sumo 3.
Aquí se cancelan los términos cúbicos: con el grado real de la diferencia,
la cota baja a $2/17$ y se alcanza.

## (c) ¿Cómo alcanzar $3/17$?

Podemos conservar las dos raíces y agregar una tercera, el cero. Basta proponer

$$
R(x)=P(x)+x(x-1)(x-2)=4+15x+19x^2+16x^3.
$$

El coeficiente cúbico cambia de 15 a 16, así que $R$ sigue siendo cúbico y
distinto de $P$ módulo 17. Pasa exactamente en $0,1,2$. Es óptimo: cada raíz
distinta aporta un factor lineal y una diferencia no nula de grado a lo sumo
3 admite a lo sumo tres de esos factores.

**¿Qué errores quedan ocultos?** Sumar 17 al término constante de $P$ cambia
el producto sobre los enteros y pasa en los 17 puntos. Para grados a lo sumo 3
esto ocurre exactamente cuando todas las diferencias de coeficientes son
múltiplos de 17 y alguna es distinta de cero sobre los enteros. En efecto,
al reducir módulo 17 queda el polinomio cero; en sentido inverso, tener 17
raíces obliga a que la diferencia reducida sea cero por la cota anterior.

Si se permiten grados arbitrarios, basta y es necesario que la diferencia
reducida sea divisible por $\prod_{a\in\mathbb Z_{17}}(x-a)=x^{17}-x$:
cada punto debe ser raíz. El propio $x^{17}-x$ se anula en todo el cuerpo
por el pequeño teorema de Fermat, aunque tiene coeficientes no nulos.

## (d) ¿Cuántas rondas?

Aceptamos solo si todas las rondas pasan. Para una propuesta fija distinta
módulo 17 y de grado a lo sumo 3, con $k$ elecciones uniformes independientes,
la probabilidad de aceptar es a lo sumo $(3/17)^k$. La cota decrece y

$$
(3/17)^7\approx5{,}33\cdot10^{-6},\qquad
(3/17)^8\approx9{,}405\cdot10^{-7}.
$$

Por eso **8 es el mínimo según la cota general**. Si repetimos el mismo $r$,
todas las respuestas coinciden con la primera. El error sigue en $2/17$ para
$Q$ y en $3/17$ para $R$: **ningún número de repeticiones basta**.
Para $P+17$ el error sobre los enteros es 1 incluso con puntos independientes.
