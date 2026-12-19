# Ejercicio 1: Comprobar un producto de polinomios en $\mathbb Z_{17}$

> **Enunciado.** **[traza]** (capítulos 7 y 15) Alguien afirma que
> $$(1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3.$$
> (a) Comprueba la afirmación como en el capítulo 15: evalúa los dos lados en $r = 4$ en $\mathbb Z_{17}$.
> (b) Encuentra todos los $r \in \mathbb Z_{17}$ para los que la comprobación dice "sí", y compara esa fracción con la cota $d/p$ del capítulo 7, §13. (c) Da un polinomio de grado 3, distinto del producto también en $\mathbb Z_{17}$, que pase la comprobación con la mayor probabilidad posible. ¿Alcanza la cota? ¿Qué afirmaciones falsas sobre los enteros no ve nunca la comprobación módulo 17? (d) ¿Cuántas rondas independientes hacen falta, según la cota, para que el error baje de $10^{-6}$? ¿Y si las rondas usan todas el mismo $r$?

## 1. Qué se comprueba y con qué herramienta

Escribimos $A(x) = 1 + 2x + 3x^2$, $B(x) = 4 + 5x$ y $C(x) = 6 + 10x + 23x^2 + 15x^3$ (la afirmación). Una **ronda** de la comprobación, igual que la de Freivalds en el capítulo 15, §3, pero con polinomios en lugar de matrices:

1. se sortea $r$ uniforme en $\mathbb Z_{17} = \{0, 1, \dots, 16\}$, **después** de recibir la afirmación;
2. se calculan $A(r)$, $B(r)$ y $C(r)$ módulo 17 con la regla de Horner, que cuesta una multiplicación y una suma por coeficiente;
3. se responde "sí" si $A(r)\,B(r) \equiv C(r) \pmod{17}$, y "no" en otro caso.

Comprobar cuesta $O(n)$ operaciones con factores de $n$ coeficientes, contra $\Theta(n^2)$ del producto escolar o $\Theta(n \log n)$ de la FFT: comprobar es más barato que calcular, que es la tesis del capítulo 15.

**El error es de un solo lado.** Si $C = AB$ como polinomios, entonces $C(r) = A(r)B(r)$ para todo $r$ y la ronda dice "sí" siempre. Por lo tanto un "no" es siempre verdad, y el $r$ que lo produjo es un **testigo** que cualquiera puede volver a evaluar.

**La herramienta.** Sea $D = C - AB$. La ronda dice "sí" exactamente cuando $D(r) \equiv 0 \pmod{17}$, es decir, cuando $r$ es una raíz de $D$ en $\mathbb Z_{17}$. Como 17 es primo, $\mathbb Z_{17}$ es un cuerpo (capítulo 7, §11), y en un cuerpo vale el teorema del factor del capítulo 7, §2: **un polinomio no nulo de grado a lo sumo $d$ tiene a lo sumo $d$ raíces**. De ahí sale la cota del capítulo 7, §13: si $C \ne AB$ en $\mathbb Z_{17}[x]$ y los dos tienen grado a lo sumo $d$, una ronda se equivoca con probabilidad a lo sumo $d/p$. Aquí $d = 3$ y $p = 17$, así que la cota es $3/17 \approx 0{,}176$.

El producto verdadero, para tenerlo a mano:
$$AB = (1 + 2x + 3x^2)(4 + 5x) = 4 + (5 + 8)x + (10 + 12)x^2 + 15x^3 = 4 + 13x + 22x^2 + 15x^3,$$
y la diferencia es
$$D = C - AB = (6 - 4) + (10 - 13)x + (23 - 22)x^2 + (15 - 15)x^3 = x^2 - 3x + 2 = (x - 1)(x - 2).$$

La afirmación es falsa en tres coeficientes, pero la comprobación no lo sabe: solo ve valores en puntos.

## 2. (a) La ronda con $r = 4$

Todo módulo 17, con Horner:

| | cuenta | valor | módulo 17 |
|---|---|---|---|
| $A(4)$ | $1 + 2 \cdot 4 + 3 \cdot 16$ | $57$ | $57 - 51 = 6$ |
| $B(4)$ | $4 + 5 \cdot 4$ | $24$ | $7$ |
| $A(4)\,B(4)$ | $6 \cdot 7$ | $42$ | $42 - 34 = 8$ |
| $C(4)$ | $6 + 10 \cdot 4 + 23 \cdot 16 + 15 \cdot 64$ | $1374$ | $1374 - 80 \cdot 17 = 14$ |

Para no manejar números grandes se puede reducir antes de multiplicar: $4^2 = 16 \equiv -1$ y $4^3 \equiv -4$, así que $C(4) \equiv 6 + 40 + 23 \cdot (-1) + 15 \cdot (-4) = -37 \equiv 14$, y $A(4) \equiv 1 + 8 - 3 = 6$.

Como $8 \not\equiv 14$, **la ronda dice "no"**, y por el error de un solo lado ese "no" es seguro: la afirmación es falsa. El punto $r = 4$ es un testigo. Coincide con $D(4) = 16 - 12 + 2 = 6 \equiv 14 - 8$.

## 3. (b) Todos los $r$ que dicen "sí"

La ronda dice "sí" si y solo si $D(r) = (r - 1)(r - 2) \equiv 0 \pmod{17}$. En un cuerpo un producto es cero solo si un factor lo es (es el mismo paso del lema del capítulo 7, §11), así que
$$\{\, r \in \mathbb Z_{17} : \text{la ronda dice "sí"} \,\} = \{1, 2\}.$$

La tabla completa, que es lo que calcula `prueba_ejercicio_01.py`:

| $r$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $AB(r)$ | 4 | **3** | **0** | 0 | 8 | 12 | 0 | 11 | 16 | 3 | 11 | 11 | 8 | 7 | 13 | 14 | 15 |
| $C(r)$ | 6 | **3** | **0** | 2 | 14 | 7 | 3 | 7 | 7 | 8 | 15 | 16 | 16 | 3 | 16 | 9 | 4 |
| $D(r)$ | 2 | **0** | **0** | 2 | 6 | 12 | 3 | 13 | 8 | 5 | 4 | 5 | 8 | 13 | 3 | 12 | 6 |

La fracción de $r$ que dejan pasar la afirmación falsa es
$$\frac{2}{17} \approx 0{,}118 \;<\; \frac{d}{p} = \frac{3}{17} \approx 0{,}176.$$

**Por qué queda por debajo de la cota.** La cota del capítulo 7, §13 usa solo que los dos lados tienen grado a lo sumo $d = 3$, así que $D$ tiene grado a lo sumo 3 y a lo sumo 3 raíces. Pero aquí los coeficientes principales coinciden ($15 = 15$), el término $x^3$ se cancela, y $D$ tiene grado 2: a lo sumo 2 raíces. En general, la probabilidad exacta de error de una ronda es
$$\frac{\#\{\text{raíces de } D \text{ en } \mathbb Z_p\}}{p} \;\le\; \frac{\deg D}{p} \;\le\; \frac{d}{p},$$
y cada desigualdad puede ser estricta: la primera si $D$ tiene raíces repetidas o un factor sin raíces en $\mathbb Z_{17}$ (por ejemplo $x^2 - 3$, porque 3 no es un cuadrado módulo 17), la segunda si se cancelan los coeficientes de arriba, como aquí.

![Valores de D(r) en Z_17](Ilustraciones/ejercicio-01-valores-en-z17.png)

## 4. (c) La afirmación falsa más difícil de atrapar

**El máximo es $3/17$.** Sea $C'$ cualquier afirmación de grado a lo sumo 3 con $C' \ne AB$ en $\mathbb Z_{17}[x]$. Entonces $D' = C' - AB$ es un polinomio **no nulo** de grado a lo sumo 3 sobre el cuerpo $\mathbb Z_{17}$, que tiene a lo sumo 3 raíces. La ronda dice "sí" con probabilidad a lo sumo $3/17$. Ninguna afirmación así puede pasar más a menudo.

**Cómo alcanzarlo.** Hace falta un $D'$ con exactamente 3 raíces distintas en $\mathbb Z_{17}$: $D' = \lambda (x - a)(x - b)(x - c)$ con $a, b, c$ distintos y $\lambda \ne 0$. Para que $C' = AB + D'$ siga teniendo grado 3 en $\mathbb Z_{17}$ su coeficiente principal $15 + \lambda$ no puede ser múltiplo de 17, es decir, $\lambda \ne 2$. Con $\lambda = 1$ y raíces $0, 1, 2$:
$$D' = x(x - 1)(x - 2) = x^3 - 3x^2 + 2x,$$
$$\boxed{\,C' = AB + D' = 4 + 15x + 19x^2 + 16x^3.\,}$$

Comprobación en los tres puntos: $C'(0) = 4 = AB(0)$; $C'(1) = 4 + 15 + 19 + 16 = 54 = AB(1)$; $C'(2) = 4 + 30 + 76 + 128 = 238 = AB(2)$, y $238 = 14 \cdot 17 \equiv 0$. En los otros 14 puntos $D'(r) \ne 0$. La afirmación "$(1 + 2x + 3x^2)(4 + 5x) = 4 + 15x + 19x^2 + 16x^3$" pasa una ronda con probabilidad exactamente $3/17$.

**Sí, alcanza la cota**, así que la cota $d/p$ no se puede mejorar como enunciado sobre todas las afirmaciones falsas de grado 3. El código lo comprueba enumerando los $17^4 - 1 = 83\,520$ polinomios $D \ne 0$ de grado a lo sumo 3 sobre $\mathbb Z_{17}$ y contando sus raíces:

| raíces en $\mathbb Z_{17}$ | 0 | 1 | 2 | 3 | 4 o más |
|---|---|---|---|---|---|
| polinomios | 28 304 | 37 808 | 6 528 | 10 880 | 0 |

Los 10 880 con tres raíces son exactamente los $\binom{17}{3} \cdot 16$ de la forma $\lambda(x - a)(x - b)(x - c)$; sacando los 680 con $\lambda = 2$, quedan 10 200 afirmaciones de grado 3 que alcanzan la cota.

**Las afirmaciones falsas que la comprobación no ve nunca.** La ronda solo ve $D$ **módulo 17**. Si $C \ne AB$ en los enteros pero cada coeficiente de $D = C - AB$ es múltiplo de 17, entonces $D \equiv 0$ en $\mathbb Z_{17}[x]$, $D(r) \equiv 0$ para todo $r$, y la afirmación pasa **con probabilidad 1**, con una ronda o con mil. Por ejemplo
$$(1 + 2x + 3x^2)(4 + 5x) = 21 + 13x + 39x^2 + 15x^3$$
es falsa (los coeficientes 0 y 2 están corridos en 17) y la comprobación módulo 17 dice siempre "sí".

Y son **exactamente** esas: si $D \not\equiv 0$ en $\mathbb Z_{17}[x]$, tiene grado a lo sumo $3 < 17$ y por tanto a lo sumo 3 raíces, así que algún $r$ lo delata. El teorema del capítulo 7, §2 habla de polinomios no nulos **sobre el cuerpo**, y la reducción módulo 17 puede convertir un $D$ no nulo en el polinomio nulo. Es el mismo fenómeno de la NTT del capítulo 7, §11: el número que se calcula es exacto solo si los coeficientes caben en $[0, p)$. El remedio es el mismo: trabajar con un primo mayor que el doble del valor absoluto de cualquier coeficiente posible de $D$, o sortear también el primo, como el ejercicio 8 del capítulo 15.

## 5. (d) Cuántas rondas

**Con rondas independientes.** Si la afirmación es falsa en $\mathbb Z_{17}$, cada ronda dice "sí" con probabilidad a lo sumo $3/17$, y como cada ronda sortea su propio $r$, independiente de los anteriores, los eventos "la ronda $t$ dice sí" son independientes. Igual que en el teorema del capítulo 15, §5,
$$\Pr[\text{las } k \text{ rondas dicen "sí"}] = \prod_{t=1}^{k} \Pr[\text{la ronda } t \text{ dice "sí"}] \le \left(\frac{3}{17}\right)^k.$$
Queremos $(3/17)^k < 10^{-6}$, es decir,
$$k > \frac{6}{\log_{10}(17/3)} = \frac{6}{0{,}7533} \approx 7{,}96,$$
así que **hacen falta 8 rondas**. Comprobado en aritmética exacta: $(3/17)^7 \approx 5{,}33 \cdot 10^{-6}$ no alcanza y $(3/17)^8 \approx 9{,}41 \cdot 10^{-7}$ sí.

Para la afirmación concreta del enunciado bastarían 7, porque su error por ronda es $2/17$: $(2/17)^6 \approx 2{,}65 \cdot 10^{-6}$ y $(2/17)^7 \approx 3{,}12 \cdot 10^{-7}$. Pero el número de rondas se decide con la cota, que vale para **toda** afirmación falsa: quien comprueba no sabe cuál le van a entregar, y la de la parte (c) obliga a las 8.

**Con el mismo $r$ en todas las rondas** las $k$ evaluaciones son la misma cuenta, y los $k$ eventos son el mismo evento:
$$\Pr[\text{las } k \text{ dicen "sí"}] = \Pr[\text{la primera dice "sí"}],$$
que vale $2/17$ para esta afirmación y $3/17$ para la de (c), **para todo $k$**. El error no baja nunca de $10^{-6}$: ningún número de rondas alcanza. Es exactamente el error plantado del capítulo 15, §6, y la palabra que la demostración usa y que se rompe es "independientes". La simulación de la prueba lo confirma: con $C'$, la fracción que pasa $k$ rondas independientes sigue a $(3/17)^k$ ($0{,}1771$, $0{,}0318$, $0{,}0057$ para $k = 1, 2, 3$), y con el mismo $r$ se queda en $0{,}1762$ con $k = 1, 2, 3$ y $8$.

![Error contra número de rondas](Ilustraciones/ejercicio-01-rondas.png)

**Una observación que solo aparece con $p$ chico.** Las rondas independientes sortean **con reposición**, y pueden repetir puntos; por eso hacen falta 8. Si en cambio se evalúa en 4 puntos **distintos**, por ejemplo $0, 1, 2, 3$, y los 4 dicen "sí", entonces $D$ es un polinomio de grado a lo sumo 3 con 4 raíces y, por el teorema del capítulo 7, §2, $D \equiv 0$ en $\mathbb Z_{17}[x]$: **error 0** (en $\mathbb Z_{17}$), sin azar. La prueba lo verifica sobre los 83 520 polinomios no nulos. No es un atajo general: con factores de $n$ coeficientes hacen falta $2n - 1$ puntos distintos, que cuestan $\Theta(n^2)$ con Horner, lo mismo que multiplicar. El azar gana justamente cuando el grado es grande y una sola evaluación al azar tiene que bastar.

## 6. Comprobación con código

`pruebas/prueba_ejercicio_01.py` (biblioteca estándar, 2 s) comprueba cada número de este documento:

| Comprobación | Resultado |
|---|---|
| Producto escolar contra la afirmación | $AB = 4 + 13x + 22x^2 + 15x^3$, $D = (x - 1)(x - 2)$ |
| (a) $r = 4$ | $A(4)B(4) = 8$, $C(4) = 14$: "no" |
| (b) $r$ que dicen "sí" | $\{1, 2\}$, fracción $2/17$ |
| (c) raíces de los 83 520 $D \ne 0$ de grado $\le 3$ | nunca más de 3; $C'$ pasa en $\{0, 1, 2\}$ |
| (c) afirmación falsa con $D \equiv 0 \pmod{17}$ | pasa en los 17 puntos |
| (d) rondas por la cota | $k = 8$ (y $k = 7$ no alcanza); para esta afirmación, $k = 7$ |
| (d) simulación con 200 000 repeticiones | independientes $\approx (3/17)^k$; mismo $r$: $\approx 3/17$ para todo $k$ |
| 4 puntos distintos | detectan todo $D \not\equiv 0$ de grado $\le 3$ |

## 7. Resumen

| Pregunta | Respuesta |
|---|---|
| (a) ¿Qué dice la ronda con $r = 4$? | $A(4)B(4) \equiv 8$, $C(4) \equiv 14$: "no". La afirmación es falsa y $r = 4$ es un testigo. |
| (b) ¿Qué $r$ dicen "sí"? | Las raíces de $D = (x - 1)(x - 2)$: $r \in \{1, 2\}$, fracción $2/17 < 3/17 = d/p$, porque $D$ tiene grado 2. |
| (c) ¿La peor afirmación? | $C' = 4 + 15x + 19x^2 + 16x^3$, con $D' = x(x-1)(x-2)$: pasa con probabilidad $3/17$ y **alcanza** la cota. Nada de grado $\le 3$ distinto en $\mathbb Z_{17}$ pasa más. |
| (c) ¿Qué no ve nunca? | Las afirmaciones con todos los errores de coeficiente múltiplos de 17 ($D \equiv 0$ en $\mathbb Z_{17}[x]$), como $21 + 13x + 39x^2 + 15x^3$. |
| (d) ¿Cuántas rondas? | 8 rondas independientes: $(3/17)^8 \approx 9{,}4 \cdot 10^{-7}$. Con el mismo $r$, ninguna cantidad alcanza: el error se queda en el de una ronda. |
