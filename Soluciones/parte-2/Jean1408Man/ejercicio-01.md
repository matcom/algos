# Ejercicio 1: comprobar un producto de polinomios en Z₁₇

## Enunciado

**[traza]** (capítulos 7 y 15) Alguien afirma que
$$(1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3.$$
(a) Comprueba la afirmación como en el capítulo 15: evalúa los dos lados en $r = 4$ en
$\mathbb Z_{17}$. (b) Encuentra todos los $r \in \mathbb Z_{17}$ para los que la comprobación dice
"sí", y compara esa fracción con la cota $d/p$ del capítulo 7, §13. (c) Da un polinomio de
grado 3, distinto del producto también en $\mathbb Z_{17}$, que pase la comprobación con la mayor
probabilidad posible. ¿Alcanza la cota? ¿Qué afirmaciones falsas sobre los enteros no ve nunca
la comprobación módulo 17? (d) ¿Cuántas rondas independientes hacen falta, según la cota, para
que el error baje de $10^{-6}$? ¿Y si las rondas usan todas el mismo $r$?

## Respuesta corta

- **El producto verdadero** es $C = 4 + 13x + 22x^2 + 15x^3$. La afirmación es falsa, y su
  diferencia con $C$ es $D = 2 - 3x + x^2 = (x-1)(x-2)$.
- **(a)** En $r = 4$: $A(4)B(4) = 6 \cdot 7 = 42 \equiv 8$, y el lado derecho vale $1374 \equiv 14$.
  La comprobación dice **"no"**, y $r = 4$ es un testigo de que la afirmación es falsa.
- **(b)** Dicen "sí" exactamente $r = 1$ y $r = 2$, las raíces de $D$: una fracción de
  $2/17 \approx 0{,}118$. La cota es $d/p = 3/17 \approx 0{,}176$. No se alcanza porque $D$ tiene grado
  2, no 3: los dos lados coinciden en el término $15x^3$.
- **(c)** $Q = C + (x-1)(x-2)(x-3) = -2 + 24x + 16x^2 + 16x^3$ pasa para $r = 1, 2, 3$: $3/17$,
  **justo la cota**. Ningún polinomio de grado 3 distinto de $C$ en $\mathbb Z_{17}$ pasa más (lo
  confirma una búsqueda sobre los $17^4$ polinomios). La comprobación no ve **nunca** una afirmación
  cuya diferencia con $C$ tenga todos los coeficientes múltiplos de 17, como
  $21 + 13x + 22x^2 + 15x^3$: pasa con los 17 valores de $r$.
- **(d)** Con rondas independientes, el error es a lo sumo $(3/17)^k$, y $(3/17)^k < 10^{-6}$ pide
  **$k = 8$**. Si todas las rondas usan el mismo $r$, el error se queda en el de una ronda, $3/17$
  según la cota (y $2/17$ para esta afirmación), con 8 rondas o con mil.

## Modelo

- **Objetos:** polinomios con coeficientes enteros, dados por la lista de coeficientes. $A$ tiene
  grado 2, $B$ grado 1, y la afirmación $C'$ grado 3.
- **Comprobación de una ronda:** se sortea $r$ uniforme en $\mathbb Z_{17} = \{0, \dots, 16\}$, se
  calcula $A(r)$, $B(r)$ y $C'(r)$ módulo 17 con Horner, y se dice "sí" si
  $A(r) B(r) \equiv C'(r) \pmod{17}$.
- **Costo:** operaciones aritméticas módulo 17. Una ronda cuesta $O(d)$, con $d = 3$ el grado de
  los dos lados. Multiplicar $A$ por $B$ con el método escolar cuesta $O(n_A n_B)$; la ventaja crece
  con el grado.
- **Error de un solo lado:** si $C' = AB$, todas las rondas dicen "sí". Un "no" viene con su
  testigo $r$ y prueba que $C' \neq AB$.

**Horner** evalúa $c_0 + c_1 x + \dots + c_d x^d$ recorriendo los coeficientes de arriba abajo:
`v = 0; para i = d, d−1, …, 0: v = (v·r + c_i) mod p`.

> **Invariante.** Después de procesar $c_i$, $v \equiv \sum_{j=i}^{d} c_j r^{j-i} \pmod p$.

- **Inicialización:** después de $c_d$, $v = c_d$.
- **Mantenimiento:** si $v \equiv \sum_{j \ge i+1} c_j r^{j-i-1}$, entonces
  $v r + c_i \equiv \sum_{j \ge i} c_j r^{j-i}$.
- **Conclusión:** después de $c_0$, $v \equiv \sum_j c_j r^j$, que es el valor en $r$. Hace $d$
  multiplicaciones y $d$ sumas.

La implementación, con todas las comprobaciones, está en
[`codigo/ej01_polinomios.py`](codigo/ej01_polinomios.py).

## La cota

> **Teorema.** Sean $C'$ y $AB$ polinomios de grado a lo sumo $d$ que son distintos en $\mathbb Z_p$. Si $r$ es uniforme en $\mathbb Z_p$, la comprobación dice "sí" con probabilidad a lo sumo $d/p$.

*Demostración.* La comprobación dice "sí" exactamente cuando $r$ es raíz de $D = C' - AB$ en
$\mathbb Z_p$. $D$ es un polinomio no nulo en $\mathbb Z_p$ de grado a lo sumo $d$, y $\mathbb Z_p$ es un
cuerpo porque $p$ es primo. Por el teorema del factor, cada raíz $s$ saca un factor $(x - s)$ y
baja el grado en uno, así que $D$ tiene a lo sumo $d$ raíces. De los $p$ valores de $r$, a lo sumo
$d$ dicen "sí". $\square$

La demostración da algo más fino: la probabilidad es exactamente
$(\text{número de raíces de } D \text{ en } \mathbb Z_p)/p$, y eso es a lo sumo $\deg D / p$.

## (a) La traza en $r = 4$

El producto verdadero, término a término:
$$(1 + 2x + 3x^2)(4 + 5x) = 4 + (5 + 8)x + (10 + 12)x^2 + 15x^3 = 4 + 13x + 22x^2 + 15x^3.$$

En $r = 4$, módulo 17:

| | valor | módulo 17 |
|:---|---:|---:|
| $A(4) = 1 + 8 + 48$ | 57 | 6 |
| $B(4) = 4 + 20$ | 24 | 7 |
| $A(4) B(4)$ | 42 | 8 |
| lado derecho $6 + 40 + 368 + 960$ | 1374 | 14 |

$8 \neq 14$: la comprobación dice **"no"**. Como el error es de un lado, eso **demuestra** que la
afirmación es falsa. No hace falta calcular el producto.

## (b) Todos los valores de $r$

La diferencia entre la afirmación y el producto es
$$D = (6 + 10x + 23x^2 + 15x^3) - (4 + 13x + 22x^2 + 15x^3) = 2 - 3x + x^2 = (x - 1)(x - 2).$$

La comprobación dice "sí" exactamente en las raíces de $D$ en $\mathbb Z_{17}$, que son $r = 1$ y
$r = 2$. El script lo confirma probando los 17 valores (tabla completa más abajo).

| | fracción |
|:---|---:|
| medida: $r \in \{1, 2\}$ | $2/17 \approx 0{,}118$ |
| cota $d/p$ con $d = 3$ | $3/17 \approx 0{,}176$ |

La cota se cumple y no se alcanza. La razón está en la demostración: lo que cuenta es el grado de
$D$, no el de los lados. Los dos lados tienen el mismo término $15x^3$, así que $D$ tiene grado 2 y
a lo sumo 2 raíces. Con $\deg D / p = 2/17$ la cota afinada **sí** se alcanza, porque
$D = (x-1)(x-2)$ se factoriza en $\mathbb Z_{17}$ con dos raíces distintas.

![Tres filas de 17 casillas, una por valor de r. La afirmación del enunciado pasa en r = 1 y 2; el polinomio Q pasa en r = 1, 2 y 3; la afirmación C + 17 pasa en los 17 valores.](codigo/figuras/ej01_valores.svg)

## (c) El polinomio que mejor engaña

Sea $Q$ de grado 3, distinto de $C$ en $\mathbb Z_{17}$. Entonces $D = Q - C$ es no nulo en
$\mathbb Z_{17}$ y tiene grado a lo sumo 3. Por el teorema, $Q$ pasa con probabilidad a lo sumo $3/17$.

**La cota se alcanza.** Basta un $D$ con tres raíces distintas:
$$Q = C + (x-1)(x-2)(x-3) = (4 + 13x + 22x^2 + 15x^3) + (-6 + 11x - 6x^2 + x^3) = -2 + 24x + 16x^2 + 16x^3.$$

$Q$ tiene grado 3 (su coeficiente principal es $16 \not\equiv 0$), es distinto de $C$ módulo 17, y
pasa exactamente con $r = 1, 2, 3$: probabilidad $3/17$.

**Todos los que alcanzan la cota.** Son los $Q = C + c(x-a)(x-b)(x-e)$ con $a, b, e$ distintos y
$c \neq 0$. Además $15 + c \not\equiv 0$, para que $Q$ siga teniendo grado 3, así que $c \neq 2$. Son
$15 \cdot \binom{17}{3} = 10\,200$ polinomios. La búsqueda exhaustiva sobre los $17^4$ polinomios de
grado a lo sumo 3 encuentra exactamente esos 10 200 con 3 valores de $r$, y ninguno con más.

**Lo que no ve nunca.** La comprobación módulo 17 decide si $C' \equiv AB$ **módulo 17**, no si
$C' = AB$ en los enteros. Si todos los coeficientes de $D = C' - AB$ son múltiplos de 17, $D$ es
el polinomio cero en $\mathbb Z_{17}$, y la comprobación dice "sí" para los 17 valores de $r$. Por
ejemplo, $21 + 13x + 22x^2 + 15x^3$ difiere de $C$ en 17 en el término independiente, y pasa siempre.

Ninguna otra afirmación falsa pasa siempre. Un polinomio no nulo de $\mathbb Z_{17}$ que se anula en
los 17 puntos tiene grado al menos 17 (como $x^{17} - x$), y aquí $D$ tiene grado a lo sumo 3. Así
que las afirmaciones falsas invisibles son **exactamente** las que son verdaderas módulo 17. Para
verlas hay que usar un primo mayor que el valor absoluto de cualquier coeficiente posible de $D$:
si todos sus coeficientes están entre $-(p-1)$ y $p-1$, entonces $D \equiv 0 \pmod p$ implica
$D = 0$ en los enteros.

## (d) Cuántas rondas

> **Teorema.** Si $C' \ne AB$ en $\mathbb Z_p$ y se hacen $k$ rondas con valores $r_1, \dots, r_k$ independientes, las $k$ dicen "sí" con probabilidad a lo sumo $(d/p)^k$.

*Demostración.* Sea $E_t$ el evento "la ronda $t$ dice sí". Como los $r_t$ son independientes, los
eventos también lo son, y $\Pr[E_1 \cap \dots \cap E_k] = \prod_t \Pr[E_t] \le (d/p)^k$. $\square$

Con $d/p = 3/17$:

| $k$ | $(3/17)^k$ |
|---:|---:|
| 7 | $5{,}33 \cdot 10^{-6}$ |
| 8 | $9{,}41 \cdot 10^{-7}$ |

Hacen falta **$k = 8$ rondas**, es decir $k = \lceil 6 / \log_{10}(17/3) \rceil = \lceil 7{,}96 \rceil$.
Para esta afirmación concreta el error real es $(2/17)^k$, que baja de $10^{-6}$ ya con $k = 7$, pero
eso no se sabe sin conocer $D$. La cota es lo que se puede garantizar para toda afirmación falsa.

## El error plantado: todas las rondas con el mismo $r$

Si se sortea $r$ una vez y se reutiliza, las $k$ rondas hacen la misma cuenta y dan la misma
respuesta. Los eventos $E_t$ son todos el mismo evento, y
$$\Pr[E_1 \cap \dots \cap E_k] = \Pr[E_1] \le 3/17.$$
El error no baja nunca: es $2/17$ para la afirmación del enunciado y $3/17$ para $Q$, con 8 rondas
o con mil. La demostración de (d) lo anunciaba con la palabra **independientes**.

![Fracción de 200 000 corridas que pasan k rondas, en escala logarítmica. Con r nuevo en cada ronda la fracción medida baja siguiendo la curva exacta (2/17)^k, por debajo de la cota (3/17)^k. Con el mismo r la fracción se queda plana en 0,12.](codigo/figuras/ej01_rondas.svg)

La figura lo mide con 200 000 corridas. Con $r$ nuevo, la fracción que pasa sigue a $(2/17)^k$.
En $k = 6$ ninguna corrida pasa, porque se esperaban unas 0,6, y el punto no se dibuja en escala
logarítmica. Con el mismo $r$, la fracción se queda en 0,119.

**Una observación sobre el tamaño.** Aquí $p = 17$ es mayor que $d + 1 = 4$. Entonces evaluar en
4 puntos **fijos** distintos, por ejemplo $0, 1, 2, 3$, decide sin error si $C' \equiv AB$ módulo 17:
dos polinomios de grado a lo sumo 3 que coinciden en 4 puntos son iguales (el teorema de
interpolación). Son 4 evaluaciones, contra 8 rondas al azar para un error de $10^{-6}$. El azar
paga cuando $d$ es enorme y $p \gg d$: una ronda cuesta $O(d)$ y tiene error $d/p$, mientras que la
versión determinista necesita $d + 1$ evaluaciones, que cuestan $\Theta(d^2)$.

## Casos de prueba

[`codigo/ej01_polinomios.py`](codigo/ej01_polinomios.py) comprueba con `assert`:

1. **El producto** se calcula y vale $4 + 13x + 22x^2 + 15x^3$, y $D = (x-1)(x-2)$.
2. **(a):** la ronda con $r = 4$ dice "no".
3. **(b):** los $r$ que dicen "sí" son exactamente $\{1, 2\}$.
4. **(c):** una búsqueda exhaustiva sobre los $17^4$ polinomios de grado a lo sumo 3 encuentra que
   el máximo es 3 valores de $r$, alcanzado por $15 \binom{17}{3} = 10\,200$ polinomios. $Q$ pasa en
   $\{1, 2, 3\}$, y $C + 17$ pasa en los 17.
5. **(d):** el menor $k$ con $(3/17)^k < 10^{-6}$ es 8.

Salida del script:

```
producto verdadero C = [4, 13, 22, 15]   afirmado = [6, 10, 23, 15]
diferencia afirmado - C = [2, -3, 1, 0]  =  (x - 1)(x - 2)

(a) r = 4: A(4) = 6, B(4) = 7, A(4)B(4) = 42 = 8 (mod 17); lado derecho = 14 (mod 17) -> no

(b) r que dicen 'sí': [1, 2]  ->  2/17 = 0.1176;  cota d/p = 3/17 = 0.1765
    r : A(r)B(r)  lado derecho
    0 :       4             6
    1 :       3             3   <- sí
    2 :       0             0   <- sí
    3 :       0             2
    4 :       8            14
    5 :      12             7
    6 :       0             3
    7 :      11             7
    8 :      16             7
    9 :       3             8
   10 :      11            15
   11 :      11            16
   12 :       8            16
   13 :       7             3
   14 :      13            16
   15 :      14             9
   16 :      15             4

(c) fuerza bruta sobre los polinomios de grado 3 mod 17 distintos de C:
    aceptados por 0 valores de r:  26672 polinomios
    aceptados por 1 valores de r:  35479 polinomios
    aceptados por 2 valores de r:   6256 polinomios
    aceptados por 3 valores de r:  10200 polinomios
    ejemplo: Q = C + (x-1)(x-2)(x-3) = [-2, 24, 16, 16]: acepta r = [1, 2, 3] -> 3/17, alcanza la cota
    falso en Z pero invisible mod 17: [21, 13, 22, 15] (difiere en 17): acepta los 17 valores

(d) rondas según la cota (3/17)^k < 1e-6: k = 8  ((3/17)^8 = 9.41e-07, (3/17)^7 = 5.33e-06)
    para esta afirmación concreta (2/17)^k < 1e-6 ya con k = 7

    afirmación del enunciado, 200000 corridas: fracción que pasa k rondas
     k   r nuevo cada ronda   mismo r   (2/17)^k
     1             0.117555    0.1187   0.117647
     2             0.013800    0.1187   0.013841
     3             0.001505    0.1187   0.001628
     4             0.000185    0.1187   0.000192
     6             0.000000    0.1187   0.000003
     8             0.000000    0.1187   0.000000

    Q de (c), 200000 corridas: fracción que pasa k rondas
     k   r nuevo cada ronda   mismo r   (3/17)^k
     1             0.175650    0.1763   0.176471
     2             0.031475    0.1763   0.031142
     3             0.005240    0.1763   0.005496
     4             0.000930    0.1763   0.000970
     6             0.000025    0.1763   0.000030
     8             0.000000    0.1763   0.000001
```

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej01_polinomios.py
python3 codigo/ej01_figuras.py
```

## Conclusión

| Inciso | Respuesta |
|:---|:---|
| (a) | en $r = 4$: $8 \ne 14$, dice "no"; la afirmación es falsa |
| (b) | "sí" solo en $r = 1, 2$: $2/17$, por debajo de la cota $3/17$ porque $D$ tiene grado 2 |
| (c) | $C + (x-1)(x-2)(x-3)$ pasa con $3/17$ y alcanza la cota; no ve las falsas en los enteros que son verdaderas módulo 17 |
| (d) | 8 rondas independientes; con el mismo $r$ el error no baja de una ronda |

La comprobación al azar mira las raíces de la diferencia. Su error depende del grado de la
diferencia y no del de los lados, se amplifica solo con valores independientes, y solo detecta
diferencias que sobreviven módulo $p$.
