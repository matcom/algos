# Ejercicio 1 · Comprobar un producto de polinomios módulo 17

**[traza]** · capítulos 7 (§2, §13) y 15 (§4 a §6) · Resumen de la Parte II

> Alguien afirma que
> $$(1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3.$$
> (a) Comprueba la afirmación como en el capítulo 15: evalúa los dos lados en $r = 4$ en $\mathbb Z_{17}$.
> (b) Encuentra todos los $r \in \mathbb Z_{17}$ para los que la comprobación dice "sí", y compara esa fracción con la cota $d/p$ del capítulo 7, §13.
> (c) Da un polinomio de grado 3, distinto del producto también en $\mathbb Z_{17}$, que pase la comprobación con la mayor probabilidad posible. ¿Alcanza la cota? ¿Qué afirmaciones falsas sobre los enteros no ve nunca la comprobación módulo 17?
> (d) ¿Cuántas rondas independientes hacen falta, según la cota, para que el error baje de $10^{-6}$? ¿Y si las rondas usan todas el mismo $r$?

Todo lo que se afirma abajo está ejecutado: el código está en [`ejercicio_01.py`](ejercicio_01.py), las figuras las dibuja [`ejercicio_01_figuras.py`](ejercicio_01_figuras.py) y los 24 casos de prueba están en [`test_ejercicio_01.py`](test_ejercicio_01.py). Cuando una cifra del texto sale de una ejecución, la §7 dice de cuál.

## Respuestas

| parte | respuesta |
|---|---|
| (a) | $A(4)B(4) = 6 \cdot 7 \equiv 8$ y $C(4) = 14$ en $\mathbb Z_{17}$. Como $8 \ne 14$, la comprobación dice **"no"**: la afirmación es falsa, y $r = 4$ es un testigo que cualquiera puede repetir. |
| (b) | Dice "sí" exactamente para $r \in \{1, 2\}$: fracción $2/17 \approx 11{,}8\ \%$, por debajo de la cota $d/p = 3/17 \approx 17{,}6\ \%$. No es ajustada porque la diferencia con el producto verdadero es $(x-1)(x-2)$, de grado 2 y no 3. |
| (c) | $C'(x) = 10 + 2x + 28x^2 + 14x^3 \;(\equiv 10 + 2x + 11x^2 + 14x^3)$ pasa con $r \in \{1, 2, 3\}$: $3/17$, **la cota se alcanza**. Las afirmaciones falsas que la comprobación no ve nunca son las que difieren del producto en coeficientes **múltiplos de 17** (y, si se permiten grados $\ge 17$, en múltiplos de $x^{17} - x$ módulo 17). |
| (d) | **8 rondas**: $(3/17)^7 = 5{,}3 \cdot 10^{-6}$ no alcanza y $(3/17)^8 = 9{,}4 \cdot 10^{-7}$ sí. Con el mismo $r$ en todas las rondas, **ninguna cantidad alcanza**: el error se queda en $2/17$ para esta afirmación y en $3/17$ en el peor caso. |

---

## 0. Primero, la verdad

La comprobación existe para **no** calcular el producto, pero para juzgarla necesitamos saber la respuesta correcta. La tabla de productos parciales (cada celda es fila × columna):

| | $4$ | $5x$ |
|---|---|---|
| $1$ | $4$ | $5x$ |
| $2x$ | $8x$ | $10x^2$ |
| $3x^2$ | $12x^2$ | $15x^3$ |

Sumando por grado: $x^0$: $4$; $x^1$: $5 + 8 = 13$; $x^2$: $10 + 12 = 22$; $x^3$: $15$. Entonces

$$AB = 4 + 13x + 22x^2 + 15x^3, \qquad \text{y lo que se afirma es } 6 + 10x + 23x^2 + 15x^3.$$

La afirmación **es falsa**, en tres coeficientes. Pero está fabricada con cuidado: coincide en el coeficiente de $x^3$ y en la suma de todos los coeficientes ($6 + 10 + 23 + 15 = 54 = 6 \cdot 9 = A(1)B(1)$). Llamamos

$$D(x) \;=\; (\text{afirmado}) - AB \;=\; 2 - 3x + x^2 \;=\; (x - 1)(x - 2),$$

de modo que la ronda dice "sí" en $r$ si y solo si $D(r) = 0$. Esa factorización explica casi todo lo que sigue. (El código la confirma con la convolución escolar, con `numpy.convolve` y, módulo 17, con `sympy`: `test_producto_a_mano`, `test_producto_contra_numpy`, `test_diferencia_se_factoriza`.)

## 1. La herramienta: qué demuestra una ronda

**Cómo se le ocurre a uno.** Si $C = AB$, entonces $C(r) = A(r)B(r)$ para todo $r$, porque evaluar respeta sumas y productos. Evaluar un polinomio de grado $d$ cuesta $d$ multiplicaciones con Horner, mucho menos que el producto escolar cuando los grados son grandes. Un $r$ fijo no sirve (el adversario conoce $r$ y fabrica un $C$ que coincide ahí), así que se sortea $r$ *después* de recibir la afirmación, como se sorteó el vector en Freivalds.

**Teorema.** Sea $p$ primo y $A, B, C \in \mathbb Z_p[x]$, con $AB$ y $C$ de grado a lo sumo $d$. Una ronda sortea $r$ uniforme en $\mathbb Z_p$ y dice "sí" si $A(r)B(r) = C(r)$.

1. Si $C = AB$, dice "sí" siempre.
2. Si $C \ne AB$, dice "sí" con probabilidad a lo sumo $d/p$.

*Demostración.* (1) Evaluar en $r$ es un homomorfismo de anillos, así que $(AB)(r) = A(r)B(r)$.

(2) Sea $D = C - AB$, no nulo de grado a lo sumo $d$. La ronda dice "sí" si y solo si $D(r) = 0$. Falta un lema.

*Lema.* Un polinomio no nulo de grado $m$ sobre un cuerpo tiene a lo sumo $m$ raíces. Por inducción en $m$. Si $m = 0$ es una constante no nula y no tiene raíces. Si $m \ge 1$ y tiene una raíz $r_0$, dividimos entre el mónico $x - r_0$: $D = (x - r_0)Q + c$ con $c$ constante, y evaluar en $r_0$ da $c = 0$. Así $D = (x - r_0)Q$ con $Q \ne 0$ de grado $m - 1$. Si $s \ne r_0$ es otra raíz, $0 = (s - r_0)Q(s)$ y, como $s - r_0 \ne 0$ en un cuerpo, $Q(s) = 0$. Las raíces de $D$ son $r_0$ y las de $Q$: a lo sumo $1 + (m - 1) = m$. $\square$

Como $p$ es primo, $\mathbb Z_p$ es un cuerpo y $D$ tiene a lo sumo $d$ raíces entre los $p$ valores de $r$. Entonces $\Pr[D(r) = 0] \le d/p$. $\square$

**Qué dice y qué no dice.** El error es **de un lado**. Un "no" es una prueba: $r$ es un testigo de que $C \ne AB$ en $\mathbb Z_p[x]$, y por eso también en $\mathbb Z[x]$, porque si $C = AB$ con coeficientes enteros, también vale al reducir módulo $p$. Un "sí" no prueba nada sobre los enteros; solo baja la probabilidad de que la afirmación sea falsa.

**Las hipótesis, subrayadas.** La Parte II enseña a leer una demostración buscando lo que usa. Esta usa cuatro cosas, y la §6 rompe cada una con una entrada concreta:

- **H1.** $p$ es primo (el lema pide un cuerpo).
- **H2.** $D \ne 0$ **en $\mathbb Z_p[x]$**, no solo en $\mathbb Z[x]$.
- **H3.** El grado de $D$ es a lo sumo $d$, y $d < p$ para que la cota diga algo.
- **H4.** $r$ es uniforme, y entre rondas, independiente.

## 2. (a) La traza en $r = 4$

Se evalúa cada lado con Horner, reduciendo módulo 17 en cada paso. Los factores se evalúan por separado y se multiplican: nunca se forma $AB$.

**Lado izquierdo.**

| polinomio | pasos de Horner en $\mathbb Z_{17}$ | valor |
|---|---|---|
| $A = 3x^2 + 2x + 1$ | $3 \to 3 \cdot 4 + 2 = 14 \to 14 \cdot 4 + 1 = 57 \equiv 57 - 3 \cdot 17 = 6$ | $A(4) = 6$ |
| $B = 5x + 4$ | $5 \to 5 \cdot 4 + 4 = 24 \equiv 24 - 17 = 7$ | $B(4) = 7$ |
| producto | $6 \cdot 7 = 42 \equiv 42 - 2 \cdot 17 = 8$ | $A(4)B(4) = 8$ |

**Lado derecho.** Los coeficientes del enunciado, de mayor a menor grado, son $15, 23, 10, 6$ (y $23 \equiv 6$):

$$15 \;\to\; 15 \cdot 4 + 23 = 83 \equiv 83 - 4 \cdot 17 = 15 \;\to\; 15 \cdot 4 + 10 = 70 \equiv 2 \;\to\; 2 \cdot 4 + 6 = 14.$$

Entonces $C(4) = 14$.

**Veredicto.** $8 \ne 14$, así que la ronda dice **"no"**. Por el teorema de la §1, es una refutación segura: la afirmación es falsa en $\mathbb Z_{17}[x]$ y, por lo tanto, en $\mathbb Z[x]$.

**Tres caminos al mismo número.** Como esto es una traza, conviene que nada dependa de una sola cuenta:

- *Con enteros y reduciendo al final:* $A(4) = 57$, $B(4) = 24$, $57 \cdot 24 = 1368 = 80 \cdot 17 + 8$, y $C(4) = 1374 = 80 \cdot 17 + 14$. Los restos son $8$ y $14$.
- *Con el producto verdadero reducido:* $AB \equiv 4 + 13x + 5x^2 + 15x^3$, que en $x = 4$ da $4 + 52 + 80 + 960 = 1096 = 64 \cdot 17 + 8$.
- *Con la diferencia:* $D(4) = 16 - 12 + 2 = 6 = 14 - 8$, y también $1374 - 1368 = 6$.

Las tres coinciden (`test_traza_a`, `test_traza_a_con_enteros`).

```python
def evaluar(a, r, p):                  # Horner módulo p: una multiplicación por coeficiente
    acc = 0
    for coef in reversed(a):
        acc = (acc * r + coef) % p
    return acc

def ronda(a, b, c, r, p):              # "sí" si A(r)·B(r) = C(r) en Z_p
    return (evaluar(a, r, p) * evaluar(b, r, p)) % p == evaluar(c, r, p)
```

## 3. (b) Todos los $r$

Como solo hay 17 valores, se prueban todos (columna $D(r) = C(r) - A(r)B(r)$ en $\mathbb Z_{17}$):

| $r$ | $A(r)$ | $B(r)$ | $A(r)B(r)$ | $C(r)$ | $D(r)$ | ronda |
|---:|---:|---:|---:|---:|---:|:---:|
| 0 | 1 | 4 | 4 | 6 | 2 | no |
| **1** | 6 | 9 | 3 | 3 | **0** | **sí** |
| **2** | 0 | 14 | 0 | 0 | **0** | **sí** |
| 3 | 0 | 2 | 0 | 2 | 2 | no |
| 4 | 6 | 7 | 8 | 14 | 6 | no |
| 5 | 1 | 12 | 12 | 7 | 12 | no |
| 6 | 2 | 0 | 0 | 3 | 3 | no |
| 7 | 9 | 5 | 11 | 7 | 13 | no |
| 8 | 5 | 10 | 16 | 7 | 8 | no |
| 9 | 7 | 15 | 3 | 8 | 5 | no |
| 10 | 15 | 3 | 11 | 15 | 4 | no |
| 11 | 12 | 8 | 11 | 16 | 5 | no |
| 12 | 15 | 13 | 8 | 16 | 8 | no |
| 13 | 7 | 1 | 7 | 3 | 13 | no |
| 14 | 5 | 6 | 13 | 16 | 3 | no |
| 15 | 9 | 11 | 14 | 9 | 12 | no |
| 16 | 2 | 16 | 15 | 4 | 6 | no |

![Evaluaciones en los 17 puntos](ejercicio-01-fig-evaluaciones.png)

*Figura 1. Valor de $A(r)B(r)$ (círculos) y de $C(r)$ (cruces) en los 17 puntos de $\mathbb Z_{17}$, para tres afirmaciones. La franja verde marca donde la ronda dice "sí". La fila del medio es la del enunciado, con la traza de (a) marcada en $r = 4$; la de abajo es la afirmación de (c).*

**Respuesta.** La ronda dice "sí" exactamente para $r \in \{1, 2\}$. Hay dos maneras de saber que no hay más, y se confirman entre sí: la tabla las enumera, y $D = (x-1)(x-2)$ es cuadrático, así que tiene a lo sumo dos raíces (lema de la §1).

**Por qué esos dos.**

- $r = 1$: es la comprobación "sumar los coeficientes". Las sumas coinciden ($54 = 54$), así que $D(1) = 0$.
- $r = 2$: $A(2) = 17 \equiv 0$, y los dos lados valen $238 = 14 \cdot 17$ ya en los enteros.
- Los dos son raíces **en $\mathbb Z$**, no una casualidad del 17: para cualquier primo, $r = 1$ y $r = 2$ pasan. Cambiar de primo no arregla nada; solo uno más grande baja la fracción a $2/p$ (`test_b_las_dos_raices_lo_son_en_los_enteros`, primos hasta 200).

**Comparación con la cota.**

$$\frac{2}{17} \approx 0{,}1176 \;\le\; \frac{d}{p} = \frac{3}{17} \approx 0{,}1765,$$

con $d = 3$, el grado del producto. La cota se cumple, pero lo medido es solo $2/3$ de ella. La razón: el término de $x^3$ coincide en las dos afirmaciones, así que $D$ tiene grado 2 y no 3. La misma demostración da entonces $\deg D / p = 2/17$, y esta cota **sí** se alcanza, porque $D$ tiene dos raíces distintas en $\mathbb Z_{17}$. El $d$ del capítulo 7 es lo que el verificador sabe sin conocer $D$; el $\deg D$ es lo que eligió quien fabricó la afirmación. Conviene no confundirlos.

## 4. (c) La afirmación que pasa más veces

### 4.1 Nadie pasa más de $3/17$

Cualquier $C'$ de grado a lo sumo 3 distinto de $AB$ en $\mathbb Z_{17}[x]$ tiene $D' = C' - AB \ne 0$ de grado a lo sumo 3, y el teorema de la §1 le da a lo sumo 3 raíces. Ninguna afirmación pasa con probabilidad mayor que $3/17$. Falta ver si alguna llega.

### 4.2 Construcción

Para que $D'$ tenga 3 raíces hay que **elegirlas**: tres puntos distintos de $\mathbb Z_{17}$, por ejemplo $1, 2, 3$, y

$$D'(x) = (x-1)(x-2)(x-3) = x^3 - 6x^2 + 11x - 6, \qquad C' = AB - D'.$$

Coeficiente a coeficiente: $4 + 6 = 10$; $13 - 11 = 2$; $22 + 6 = 28$; $15 - 1 = 14$. Entonces

$$\boxed{C'(x) = 10 + 2x + 28x^2 + 14x^3 \;\equiv\; 10 + 2x + 11x^2 + 14x^3 \pmod{17}.}$$

Se cumple todo lo que pide el enunciado:

- Tiene **grado 3**, porque $14 \not\equiv 0 \pmod{17}$.
- Es **distinto del producto** en $\mathbb Z_{17}[x]$, porque $D'$ tiene coeficiente director $1 \ne 0$.
- Pasa con $r \in \{1, 2, 3\}$, y con ningún otro (se ve en la fila de abajo de la Figura 1):

| $r$ | $A(r)B(r)$ en $\mathbb Z$ | $C'(r)$ en $\mathbb Z$ |
|---:|---:|---:|
| 1 | $6 \cdot 9 = 54$ | $10 + 2 + 28 + 14 = 54$ |
| 2 | $17 \cdot 14 = 238$ | $10 + 4 + 112 + 112 = 238$ |
| 3 | $34 \cdot 19 = 646$ | $10 + 6 + 252 + 378 = 646$ |

**¿Alcanza la cota? Sí, exactamente:** $3/17 = d/p$. No es una casualidad de este caso: para todo primo $p$ y todo $d < p$ sirve la misma receta, $C' = AB - \prod_{i=1}^{d}(x - a_i)$ con $a_i$ distintos (`test_c_la_cota_es_ajustada_para_todo_grado`, primos hasta 40). La cota $d/p$ no se puede mejorar sin agregar hipótesis sobre la afirmación.

### 4.3 Verificación exhaustiva: las 83 520 afirmaciones

Aquí el cuerpo es tan chico que se puede hacer lo que una demostración nunca permite: **probar todas**. Las afirmaciones de grado $\le 3$ distintas de $AB$ son $17^4 - 1 = 83\,520$, y para cada una se cuenta en cuántos de los 17 puntos pasa.

| puntos que pasan | afirmaciones (enumeradas) | afirmaciones (fórmula) | fracción de las 83 520 |
|---:|---:|---:|---:|
| 0 | 28 304 | 28 304 | 33,9 % |
| 1 | 37 808 | 37 808 | 45,3 % |
| 2 | 6 528 | 6 528 | 7,8 % |
| 3 | 10 880 | 10 880 | 13,0 % |

![Histograma de las 83 520 afirmaciones](ejercicio-01-fig-histograma.png)

*Figura 2. Cuántas afirmaciones falsas de grado $\le 3$ pasan en 0, 1, 2 o 3 puntos. No hay barra en 4: un polinomio no nulo de grado $\le 3$ no tiene cuatro raíces. La afirmación del enunciado está en la barra de 2 y la de (c) en la de 3.*

La columna "fórmula" no sale de enumerar sino de **inclusión-exclusión**. Para un conjunto $S$ de $s \le 3$ puntos, los $D$ que se anulan en $S$ son los múltiplos de $\prod_{a \in S}(x - a)$ por un polinomio de grado $\le 3 - s$: $17^{4-s}$ polinomios, $17^{4-s} - 1$ no nulos, y ninguno si $s \ge 4$. Si $Z_s$ es ese número, la cantidad de $D$ con exactamente $j$ raíces es

$$E_j = \sum_{s \ge j} (-1)^{s-j} \binom{s}{j} \binom{17}{s} Z_s, \qquad E_3 = \binom{17}{3} Z_3 = 680 \cdot 16 = 10\,880.$$

Que la fórmula y la enumeración den lo mismo en las cuatro filas es un buen control de las dos. Y deja tres cosas:

- El máximo es **3**: la cota $d/p$ se alcanza y no se supera, para las 83 520.
- Alcanzarla no es raro: **10 880** afirmaciones lo hacen, las de la forma $AB - c(x-a)(x-b)(x-e)$ con $c \ne 0$ (de ellas, 10 200 tienen grado exactamente 3, como $C'$).
- Una afirmación falsa **típica** es mucho más fácil de atrapar que la peor. Para cada $r$ fijo, los $D$ con $D(r) = 0$ son un hiperplano: $17^3 - 1$ no nulos de $17^4 - 1$. En promedio una afirmación falsa pasa una ronda con probabilidad $\frac{17^3 - 1}{17^4 - 1} \approx 0{,}0588 \approx \frac{1}{17}$, tres veces menor que la cota. La cota habla del adversario, no del azar (`test_c_media_es_un_diecisieteavo`).

### 4.4 Lo que la comprobación módulo 17 no ve nunca

La demostración usó H2 (que $D \ne 0$ **en $\mathbb Z_{17}[x]$**) y H3 (que el grado es menor que $p$). Cada hipótesis que se rompe deja una familia de afirmaciones falsas invisibles.

**Familia 1: diferencias con todos los coeficientes múltiplos de 17.** Si $C' - AB \in 17\,\mathbb Z[x]$ y no es cero, la afirmación es falsa en los enteros, pero $D \equiv 0$ en $\mathbb Z_{17}[x]$ y la ronda dice "sí" **para los 17 valores de $r$**, con probabilidad 1:

$$21 + 13x + 22x^2 + 15x^3 \qquad\text{o}\qquad 4 + 13x + 22x^2 + 32x^3 \qquad\text{o cualquier } AB + 17\cdot(\ldots).$$

Ni cambiar $r$ ni repetir las rondas ayuda: no hay testigo. Es la versión polinómica de la prueba del nueve (que no es más que evaluar en $r = 1$ módulo 9, es decir, sumar dígitos) y deja pasar cualquier error que sea múltiplo de 9. Por eso en la práctica $p$ se sortea entre primos grandes: elegir un $p$ fijo y conocido regala esta familia al adversario (`test_c_multiplos_de_17_son_invisibles`).

**Familia 2: grado $\ge 17$.** Si se permiten afirmaciones de grado alto, $x^{17} - x$ **no** es el polinomio cero en $\mathbb Z_{17}[x]$, pero vale 0 en los 17 puntos (pequeño teorema de Fermat). La afirmación $AB + (x^{17} - x)$ pasa siempre. Con grado 16 la cota es $16/17$ y también se alcanza, y con grado $\ge 17$ la cota $d/p \ge 1$ no dice nada (`test_c_x17_menos_x_tambien`, `test_c_grado_16_pasa_con_16_de_17`). Por eso el verificador debe comprobar primero que el grado de lo afirmado es $\le d$ con $d$ pequeño frente a $p$.

**Caracterización completa.** Una afirmación falsa pasa para todos los $r \in \mathbb Z_{17}$ si y solo si $x^{17} - x$ divide a $D \bmod 17$, incluido $D \equiv 0$ (porque $x^{17} - x = \prod_{a}(x - a)$ y los factores son coprimos). Para afirmaciones de grado $\le 16$, como las del enunciado, solo queda la Familia 1.

## 5. (d) Cuántas rondas

### 5.1 Rondas independientes

Con un $r$ nuevo en cada ronda, los eventos "la ronda $t$ dice sí" son independientes y la probabilidad de que las $k$ pasen es el producto (capítulo 15, §5):

$$\Pr[\text{las } k \text{ rondas dicen sí}] \;\le\; \left(\frac{d}{p}\right)^k = \left(\frac{3}{17}\right)^k.$$

Se pide $(3/17)^k < 10^{-6}$, es decir,

$$k \;>\; \frac{6}{\log_{10}(17/3)} = \frac{6}{0{,}7533} = 7{,}965 \quad\Longrightarrow\quad \boxed{k = 8.}$$

Como la cuenta decide un número de rondas, conviene comprobar las dos desigualdades, la de $k$ y la de $k-1$, con fracciones exactas y no con flotantes:

| $k$ | $(3/17)^k$ | $< 10^{-6}$ |
|---:|---:|:---:|
| 7 | $2187/410\,338\,673 = 5{,}33 \cdot 10^{-6}$ | no |
| **8** | $6561/6\,975\,757\,441 = 9{,}41 \cdot 10^{-7}$ | **sí** |

Para la afirmación concreta del enunciado el error real de una ronda es $2/17$, y bastan **7** rondas: $(2/17)^7 = 3{,}1 \cdot 10^{-7}$, mientras que $(2/17)^6 = 2{,}7 \cdot 10^{-6}$ no alcanza. Las 8 de la cota son las que cubren a *cualquier* afirmación de grado 3, entre ellas $C'$ de la §4. Ocho rondas gastan $8 \log_2 17 \approx 32{,}7$ bits aleatorios.

### 5.2 El mismo $r$ en todas las rondas

Si el $r$ se sortea una vez y se reutiliza, los eventos $E_1, \dots, E_k$ **son el mismo evento**, y

$$\Pr[E_1 \cap \dots \cap E_k] = \Pr[E_1].$$

No hay producto que valga: la hipótesis H4 (independencia) es justo lo que se rompió. El error no depende de $k$: se queda en $2/17 \approx 11{,}8\ \%$ para la afirmación del enunciado y en $3/17 \approx 17{,}6\ \%$ para $C'$, con 8 rondas o con mil millones. **Ninguna cantidad de rondas alcanza** (no hay $k$ que baje de $10^{-6}$, ni de $2/17$). Es el error plantado del capítulo 15, §6, ahora con polinomios.

![Error contra número de rondas](ejercicio-01-fig-rondas.png)

*Figura 3. Para $C'$ (3 raíces, el peor caso): la cota $(3/17)^k$ (naranja), el error medido con 4 millones de corridas con $r$ nuevo en cada ronda (círculos azules; se omiten los puntos con menos de 20 aciertos, donde el ruido de muestreo es mayor que la diferencia que se quiere ver) y con el mismo $r$ (cuadrados rojos, planos en $3/17$). La recta gris es $(2/17)^k$, el error de la afirmación del enunciado, y cruza $10^{-6}$ entre $k = 6$ y $k = 7$. En verde, el muestreo sin repetir (§5.3).*

Para esta $C'$ la cota se **alcanza**, así que los círculos caen sobre la recta naranja: con 3 raíces la cota $(d/p)^k$ es el valor exacto, no una cota floja.

### 5.3 Una observación: sortear sin repetir

Si las rondas sortean $r$ **sin reemplazo** ya no son independientes, pero el error es todavía menor: para $C'$ vale $\binom{3}{k}/\binom{17}{k}$, es decir $3/17,\ 3/136,\ 1/680$ y **0 desde $k = 4$**. Tiene sentido: un cúbico no nulo no puede anularse en cuatro puntos distintos, que es el teorema de unicidad del capítulo 7, §2, con $d + 1 = 4$ puntos. La prueba aleatoria se vuelve una prueba determinista. (`test_d_sin_reemplazo_cuatro_puntos_bastan` comprueba con las 2 380 cuaternas posibles.)

Esto dice algo incómodo sobre el ejercicio: con $d = 3$ y $p = 17$ **no conviene aleatorizar**. Comparar directamente los 4 coeficientes de $AB$ cuesta 6 multiplicaciones, y la comprobación con 8 rondas gasta más. El azar paga cuando $d + 1$ puntos es demasiado: con $d = 10^6$ y $p = 2^{61} - 1$, una sola ronda ya tiene error $\le 10^6/2^{61} \approx 4{,}3 \cdot 10^{-13}$.

## 6. Las hipótesis y la entrada que rompe cada una

La Parte II termina con una receta: subrayar cada hipótesis y preguntar qué entrada la viola. Esta es la lista de este ejercicio, con lo medido:

| hipótesis | entrada que la rompe | qué pasa | prueba |
|---|---|---|---|
| **H1** $p$ primo | módulo 15, $D = x^2 - 1$ | 4 raíces (1, 4, 11, 14) en un polinomio de grado 2: la cota del teorema se rompe | `test_h1_modulo_compuesto` |
| **H2** $D \ne 0$ en $\mathbb Z_p[x]$ | $C' = AB + 17(\ldots)$ | pasa 17 de 17 puntos | `test_c_multiplos_de_17_son_invisibles` |
| **H3** grado $< p$ | $C' = AB + (x^{17} - x)$; o grado 16 | pasa 17 de 17; con grado 16, 16 de 17 | `test_c_x17_menos_x_tambien`, `test_c_grado_16_pasa_con_16_de_17` |
| **H4** independencia entre rondas | el mismo $r$ en las $k$ rondas | el error se queda en $3/17$ para todo $k$ | `test_h4_mismo_r_no_baja_el_error`, `test_d_simulacion_monte_carlo` |

## 7. Casos de prueba y cómo correrlos

```
python ejercicio_01.py            # el informe con todas las cuentas de arriba
python ejercicio_01_figuras.py    # regenera las tres figuras (semilla fija)
python test_ejercicio_01.py       # 24 pruebas, sin dependencias
pytest test_ejercicio_01.py       # las mismas, con pytest
```

Las pruebas por parte:

| parte | pruebas | qué respaldan |
|---|---|---|
| §0 | `test_producto_a_mano`, `test_producto_contra_numpy`, `test_diferencia_se_factoriza` | el producto verdadero y $D = (x-1)(x-2)$, contra `numpy` y `sympy` |
| (a) | `test_traza_a`, `test_traza_a_con_enteros`, `test_el_no_es_un_testigo_en_z` | los valores 6, 7, 8, 14 y 6; y que un "no" en $\mathbb Z_p$ refuta en $\mathbb Z$ (200 pares al azar, 5 primos) |
| (b) | `test_b_pasan_exactamente_1_y_2`, `test_b_las_dos_raices_lo_son_en_los_enteros`, `test_b_suma_de_coeficientes` | los dos puntos, por qué, y que valen para todo primo |
| (c) | `test_c_la_afirmacion_extrema`, `test_c_la_cota_en_las_83520_afirmaciones`, `test_c_media_es_un_diecisieteavo`, `test_c_la_cota_es_ajustada_para_todo_grado`, `test_c_ninguna_afirmacion_de_grado_d_pasa_con_mas_de_d_puntos`, `test_c_producto_verdadero_siempre_dice_si` | la construcción, el barrido exhaustivo con su fórmula, el promedio, y el teorema como propiedad al azar (3 000 casos, primos hasta 97) |
| (c) invisibles | `test_c_multiplos_de_17_son_invisibles`, `test_c_x17_menos_x_tambien`, `test_c_grado_16_pasa_con_16_de_17` | las dos familias de afirmaciones que no se ven |
| (d) | `test_d_numero_de_rondas`, `test_h4_rondas_independientes_exacto`, `test_h4_mismo_r_no_baja_el_error`, `test_d_simulacion_monte_carlo`, `test_d_sin_reemplazo_cuatro_puntos_bastan` | las desigualdades de $k$ y de $k-1$ con fracciones; el error exacto enumerando todos los $r$; la simulación de 400 000 corridas por $k$ a 5 desviaciones; el muestreo sin repetir |
| §6 | `test_h1_modulo_compuesto` y las de H2 a H4 de arriba | la hipótesis rota |

**¿Las pruebas de verdad detectan errores?** Una batería que nunca falla no prueba nada, así que se probó con tres errores plantados en una copia del código. Los tres se atrapan:

| error plantado | pruebas que fallan |
|---|---|
| Horner sin reducir módulo $p$ | 15 de 24 |
| la ronda compara $A(r) + B(r)$ con $C(r)$ | 14 de 24 |
| `comprobar()` reutiliza el mismo $r$ en todas las rondas | **solo `test_d_simulacion_monte_carlo`** |

El tercero es el del capítulo 15, §6: da respuestas correctas con una afirmación verdadera y con una falsa muy distinta, y solo lo delata **medir** el error con $k \ge 2$ sobre una afirmación con pocas raíces.

<details>
<summary>Salida de <code>python ejercicio_01.py</code></summary>

```
== El producto verdadero (oráculo: convolución escolar) ==
A·B                 = 4 + 13x + 22x^2 + 15x^3
lo que se afirma    = 6 + 10x + 23x^2 + 15x^3
D = afirmado - A·B  = 2 - 3x + x^2

== (a) La traza en r = 4 ==
A(4):  3 -> 3 ; 3·4 + 2 = 14 -> 14 ; 14·4 + 1 = 57 -> 6
B(4):  5 -> 5 ; 5·4 + 4 = 24 -> 7
afirmado(4):  15 -> 15 ; 15·4 + 23 = 83 -> 15 ; 15·4 + 10 = 70 -> 2 ; 2·4 + 6 = 14 -> 14
A(4)·B(4) = 6·7 = 42 = 8 (mod 17);   C(4) = 14   -> no

== (b) Los 17 valores de r ==
 r  A(r) B(r) A·B  C(r)  D(r)  veredicto
 0    1    4    4     6     2  no
 1    6    9    3     3     0  sí
 2    0   14    0     0     0  sí
 3    0    2    0     2     2  no
 4    6    7    8    14     6  no
 5    1   12   12     7    12  no
 6    2    0    0     3     3  no
 7    9    5   11     7    13  no
 8    5   10   16     7     8  no
 9    7   15    3     8     5  no
10   15    3   11    15     4  no
11   12    8   11    16     5  no
12   15   13    8    16     8  no
13    7    1    7     3    13  no
14    5    6   13    16     3  no
15    9   11   14     9    12  no
16    2   16   15     4     6  no
pasan r = [1, 2]: 2/17 = 0.1176;  cota d/p = 3/17 = 0.1765

== (c) La afirmación que alcanza la cota ==
(x-1)(x-2)(x-3) = -6 + 11x - 6x^2 + x^3
C' = A·B - (x-1)(x-2)(x-3) = 10 + 2x + 28x^2 + 14x^3   (mod 17: 10 + 2x + 11x^2 + 14x^3)
grado 3; pasan r = [1, 2, 3]: 3/17

== (c) Las 17^4 - 1 afirmaciones de grado <= 3, una por una ==
pasan  enumerado   teoría  fracción
    0      28304    28304    0.3389
    1      37808    37808    0.4527
    2       6528     6528    0.0782
    3      10880    10880    0.1303
total 83520 = 17^4 - 1;  fracción media que pasa 0.05881  (1/17 = 0.05882)

== (d) Número de rondas ==
3 raíces: k = 8; (3/17)^7 = 5.330e-06, (3/17)^8 = 9.405e-07; por logaritmos k = 8
2 raíces: k = 7; (2/17)^6 = 2.651e-06, (2/17)^7 = 3.119e-07; por logaritmos k = 7
```

</details>

<details>
<summary>Salida de <code>python test_ejercicio_01.py</code></summary>

```
ok    test_b_las_dos_raices_lo_son_en_los_enteros
ok    test_b_pasan_exactamente_1_y_2
ok    test_b_suma_de_coeficientes
ok    test_c_grado_16_pasa_con_16_de_17
ok    test_c_la_afirmacion_extrema
ok    test_c_la_cota_en_las_83520_afirmaciones
ok    test_c_la_cota_es_ajustada_para_todo_grado
ok    test_c_media_es_un_diecisieteavo
ok    test_c_multiplos_de_17_son_invisibles
ok    test_c_ninguna_afirmacion_de_grado_d_pasa_con_mas_de_d_puntos
ok    test_c_producto_verdadero_siempre_dice_si
ok    test_c_x17_menos_x_tambien
ok    test_d_numero_de_rondas
ok    test_d_simulacion_monte_carlo
ok    test_d_sin_reemplazo_cuatro_puntos_bastan
ok    test_diferencia_se_factoriza
ok    test_el_no_es_un_testigo_en_z
ok    test_h1_modulo_compuesto
ok    test_h4_mismo_r_no_baja_el_error
ok    test_h4_rondas_independientes_exacto
ok    test_producto_a_mano
ok    test_producto_contra_numpy
ok    test_traza_a
ok    test_traza_a_con_enteros

24 de 24 pruebas pasan
```

</details>

## 8. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-01.md` | este documento |
| `ejercicio_01.py` | polinomios en $\mathbb Z_p$, la ronda, el barrido exhaustivo, la fórmula de inclusión-exclusión, el informe |
| `test_ejercicio_01.py` | los 24 casos de prueba |
| `ejercicio_01_figuras.py` | genera las figuras (semilla 15) |
| `ejercicio-01-fig-evaluaciones.png` | Figura 1 |
| `ejercicio-01-fig-histograma.png` | Figura 2 |
| `ejercicio-01-fig-rondas.png` | Figura 3 |
