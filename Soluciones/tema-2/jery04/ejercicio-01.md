# Ejercicio 1: Comprobar un producto de polinomios en $\mathbb{Z}_{17}$

> **Enunciado:** Alguien afirma que $(1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3$. (a) Comprueba la afirmación evaluando los dos lados en $r = 4$ en $\mathbb{Z}_{17}$. (b) Encuentra todos los $r \in \mathbb{Z}_{17}$ para los que la comprobación dice "sí" y compara esa fracción con la cota $d/p$. (c) Da un polinomio de grado 3, distinto del producto también en $\mathbb{Z}_{17}$, que pase la comprobación con la mayor probabilidad posible. ¿Alcanza la cota? ¿Qué afirmaciones falsas sobre los enteros no ve nunca la comprobación módulo 17? (d) ¿Cuántas rondas independientes hacen falta, según la cota, para que el error baje de $10^{-6}$? ¿Y si las rondas usan todas el mismo $r$?


## 1. Enunciado preciso del problema

**Qué es la entrada.** Tres polinomios: los factores $A(x) = 1 + 2x + 3x^2$, $B(x) = 4 + 5x$ y el supuesto producto $C(x) = 6 + 10x + 23x^2 + 15x^3$.

**Qué es la salida.** Una respuesta "sí" o "no" a la pregunta $A \cdot B = C$, obtenida sin calcular el producto: se sortea $r$ y se compara $A(r)B(r)$ con $C(r)$.

**Precisiones que fijo antes de calcular:**

- Toda la aritmética de la comprobación es módulo $p = 17$, que es primo, así que $\mathbb{Z}_{17}$ es un cuerpo.
- En cada ronda $r$ se elige uniforme en $\mathbb{Z}_{17}$.
- El grado relevante es $d = 3$, el mayor entre el grado de $AB$ y el de $C$.

## 2. Observación clave

La comprobación dice "sí" exactamente cuando $r$ es raíz de $D(x) = A(x)B(x) - C(x)$. Por el teorema del capítulo 7, §2, un polinomio no nulo de grado a lo sumo $d$ sobre un cuerpo tiene a lo sumo $d$ raíces. Por eso, si $D \neq 0$, la probabilidad de error es a lo sumo $d/p$. Es la misma idea de Freivalds (capítulo 15): un "no" trae un testigo y un "sí" solo dice que no se vio la diferencia.

## 3. Procedimiento

### (a) Comprobación en $r = 4$

$$A(4) = 1 + 8 + 48 = 57 \equiv 6 \pmod{17}$$
$$B(4) = 4 + 20 = 24 \equiv 7 \pmod{17}$$
$$A(4)\,B(4) \equiv 42 \equiv 8 \pmod{17}$$
$$C(4) = 6 + 40 + 368 + 960 = 1374 \equiv 14 \pmod{17}$$

Como $8 \neq 14$, la respuesta es "no". Esta respuesta es segura: la afirmación es falsa y $r = 4$ lo demuestra.

### (b) Todos los $r$ que dicen "sí"

El producto verdadero es

$$A(x)B(x) = 4 + 13x + 22x^2 + 15x^3,$$

y entonces

$$D(x) = AB - C = -2 + 3x - x^2 = -(x - 1)(x - 2).$$

Como estamos en un cuerpo, $D(r) = 0$ solo si $r = 1$ o $r = 2$. La fracción de valores que dejan pasar la afirmación es $2/17 \approx 0{,}118$.

La cota es $d/p = 3/17 \approx 0{,}176$. No se alcanza porque el término cúbico de $C$ es correcto: $D$ tiene grado 2 y no puede tener más de dos raíces.

### (c) El peor polinomio de grado 3

Para engañar con la mayor probabilidad, la diferencia debe tener tres raíces distintas. Elijo $D(x) = (x-1)(x-2)(x-3) = x^3 - 6x^2 + 11x - 6$ y defino $Q = AB - D$:

$$Q(x) \equiv 10 + 2x + 11x^2 + 14x^3 \pmod{17}.$$

El polinomio $Q$ es distinto de $AB$ en $\mathbb{Z}_{17}$ (difieren en todos los coeficientes) y pasa la comprobación exactamente para $r \in \{1, 2, 3\}$. Su probabilidad de error es $3/17$, así que la cota se alcanza.

Como control, en $r = 1$: $Q(1) = 37 \equiv 3$ y $A(1)B(1) = 54 \equiv 3$. En $r = 4$: $Q(4) = 1090 \equiv 2 \neq 8$.

**Afirmaciones que la comprobación no ve nunca.** Son las de la forma $C = AB + 17E$, con $E \neq 0$ un polinomio de coeficientes enteros. Sobre los enteros son falsas, pero módulo 17 la diferencia es el polinomio nulo y todo $r$ dice "sí". Por ejemplo, $C(x) = 21 + 13x + 22x^2 + 15x^3$ pasa siempre. Si además se admiten grados altos, tampoco se ven las diferencias múltiplos de $x^{17} - x$, que se anula en todo $\mathbb{Z}_{17}$; eso no ocurre con grado 3.

### (d) Número de rondas

Con $k$ rondas independientes, y respondiendo "no" si alguna dice "no", el error es a lo sumo $(3/17)^k$. Necesito

$$\left(\frac{3}{17}\right)^k < 10^{-6} \iff k > \frac{6 \ln 10}{\ln(17/3)} \approx \frac{13{,}816}{1{,}735} \approx 7{,}97.$$

Hacen falta $k = 8$ rondas: $(3/17)^7 \approx 5{,}3 \cdot 10^{-6}$ todavía no basta y $(3/17)^8 \approx 9{,}4 \cdot 10^{-7}$ sí.

Si todas usan el mismo $r$, los eventos "la ronda $t$ dice sí" son el mismo evento:

$$\Pr[E_1 \cap \dots \cap E_k] = \Pr[E_1] \le \frac{3}{17}.$$

El error no baja con ningún $k$. Es el error plantado del capítulo 15, §6: la multiplicación de probabilidades necesita independencia.

## Interpretación

Una sola evaluación ya atrapa esta afirmación falsa con probabilidad $15/17$. La garantía, sin embargo, se enuncia para la peor entrada, que es una diferencia con $d$ raíces distintas. Además, la garantía vale sobre $\mathbb{Z}_p$: para que sirva sobre los enteros, $p$ tiene que ser mayor que cualquier coeficiente posible de la diferencia.
