# Ejercicio 1. Comprobar un producto de polinomios módulo 17

> **Enunciado.** [traza] (capítulos 7 y 15) Alguien afirma que $(1+2x+3x^2)(4+5x) = 6+10x+23x^2+15x^3$. (a) Comprueba la afirmación como en el capítulo 15: evalúa los dos lados en $r=4$ en $\mathbb{Z}_{17}$. (b) Encuentra todos los $r \in \mathbb{Z}_{17}$ para los que la comprobación dice "sí", y compara esa fracción con la cota $d/p$ del capítulo 7, §13. (c) Da un polinomio de grado 3, distinto del producto también en $\mathbb{Z}_{17}$, que pase la comprobación con la mayor probabilidad posible. ¿Alcanza la cota? ¿Qué afirmaciones falsas sobre los enteros no ve nunca la comprobación módulo 17? (d) ¿Cuántas rondas independientes hacen falta, según la cota, para que el error baje de $10^{-6}$? ¿Y si las rondas usan todas el mismo $r$?

## Respuesta

- **(a)** En $r=4$ el lado izquierdo vale $(1+8+48)(4+20) = 57 \cdot 24 \equiv 6 \cdot 7 = 42 \equiv 8$ y el derecho $6+40+368+960 = 1374 \equiv 14$. Como $8 \ne 14$, la comprobación rechaza: la afirmación es falsa.
- **(b)** Responde "sí" solo para $r \in \{1, 2\}$: la fracción es $2/17 \approx 0.118$, menor que la cota $d/p = 3/17 \approx 0.176$.
- **(c)** $Q = 15 + 7x + 16x^2 + 16x^3$ pasa en $r \in \{1, 2, 3\}$, y la fracción $3/17$ alcanza la cota. La comprobación mod 17 no ve las afirmaciones cuyos coeficientes difieren de los verdaderos en múltiplos de 17.
- **(d)** Hacen falta $8$ rondas con $r$ nuevo en cada una. Si todas usan el mismo $r$, el error se queda en $3/17$ por muchas que sean.

### Justificación

El producto verdadero es $P(x) = 4 + 13x + 22x^2 + 15x^3$. La comprobación acepta en $r$ cuando $P(r) = R(r)$ en $\mathbb{Z}_{17}$, con $R$ el lado derecho afirmado. Eso equivale a que $D = R - P$ se anule en $r$, y

$$
D(x) = 2 - 3x + x^2 = (x-1)(x-2).
$$

**(b)** Las raíces de $D$ en $\mathbb{Z}_{17}$ son $1$ y $2$, y son todas, porque $\mathbb{Z}_{17}$ es un cuerpo. Un polinomio no nulo de grado a lo sumo $d$ tiene a lo sumo $d$ raíces, y aquí $d = 3$ (el grado de $P$ y de $R$), así que la fracción que acepta es a lo sumo $d/p = 3/17$. En este caso es $2/17$, porque $D$ tiene grado $2$.

**(c)** Un $Q$ distinto de $P$ pasa en $r$ si y solo si $Q-P$ se anula en $r$. Como $Q - P$ es no nulo y de grado a lo sumo 3, tiene a lo sumo 3 raíces, así que ningún $Q$ pasa con probabilidad mayor que $3/17$. La cota se alcanza con $Q = P + (x-1)(x-2)(x-3)$, que tiene exactamente tres raíces de diferencia:

$$
Q = 4 + 13x + 22x^2 + 15x^3 + (-6 + 11x - 6x^2 + x^3) \equiv 15 + 7x + 16x^2 + 16x^3,
$$

de grado 3 porque $16 \not\equiv 0$.

La comprobación solo mira los coeficientes módulo 17. Si cada coeficiente afirmado difiere del verdadero en un múltiplo de 17 (por ejemplo, $21$ en lugar de $4$), entonces $D \equiv 0$ como polinomio en $\mathbb{Z}_{17}$, y la afirmación pasa con probabilidad 1 para todo $r$.

**(d)** En una ronda, el error (aceptar una afirmación falsa) es a lo sumo $3/17$. Con $k$ rondas independientes, es a lo sumo $(3/17)^k$, y

$$
\left(\tfrac{3}{17}\right)^k < 10^{-6} \iff k > \frac{6}{\log_{10}(17/3)} \approx 7.97,
$$

o sea $k = 8$. Con $k=7$ la cota vale $5.3 \cdot 10^{-6}$, y con $k=8$, $9.4 \cdot 10^{-7}$. Si todas las rondas usan el mismo $r$, el resultado de todas es el mismo evento ("$r$ es raíz de $D$"), así que el error sigue siendo $3/17$ sin importar $k$: la cuenta del producto de probabilidades necesita independencia.
