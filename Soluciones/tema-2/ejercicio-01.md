# Ejercicio 01: verificación probabilista de un producto de polinomios en $\mathbb{Z}_p$

 Implementación: `ejercicio-01.py`, que contiene las comprobaciones numéricas citadas aquí (`python3 ejercicio-01.py`).

---

## 1. Enunciado

Alguien afirma que
$$(1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3.$$

(a) Comprobar la afirmación como en la conferencia 15: evaluar ambos lados en $r = 4$ en $\mathbb{Z}_{17}$.

(b) Hallar todos los $r \in \mathbb{Z}_{17}$ para los que la comprobación responde "sí" y comparar esa fracción con la cota $d/p$ de la conferencia 7, §13.

(c) Dar un polinomio de grado 3, distinto del producto también en $\mathbb{Z}_{17}$, que pase la comprobación con la mayor probabilidad posible. ¿Se alcanza la cota? ¿Qué afirmaciones falsas sobre $\mathbb{Z}$ no detecta nunca la comprobación módulo 17?

(d) ¿Cuántas rondas independientes se necesitan, según la cota, para que el error sea menor que $10^{-6}$? ¿Y si todas las rondas usan el mismo $r$?

---

## 2. Idea

**Problema.** Dados $A$, $B$ y $C$, decidir si $AB = C$ sin calcular $AB$.

**Punto de partida.** Calcular el producto cuesta $\Theta(n_A n_B)$ con el algoritmo escolar y $\Theta(n \log n)$ con la FFT. Como en Freivalds (conferencia 15), la pregunta es si *comprobar* puede costar menos que *calcular*.

**Observación clave.** En la representación por valores (conferencia 7, §2), multiplicar cuesta una operación por punto: $C(r) = A(r)B(r)$. Si $AB = C$ como polinomios, la igualdad se cumple en todo $r$. Basta entonces comparar en un solo punto.

**Por qué debe ser aleatorio.** Para cualquier $r_0$ fijo existe $C \ne AB$ que pasa la prueba, por ejemplo $C = AB + (x - r_0)$. Un adversario que conozca $r_0$ entregaría ese $C$. Es el mismo argumento que se daba para un vector fijo en Freivalds. Por eso $r$ se sortea *después* de recibir los polinomios.

**Por qué funciona.** Si $AB \ne C$, entonces $D = AB - C$ es un polinomio no nulo de grado a lo sumo $d$, y un polinomio no nulo de grado $\le d$ tiene a lo sumo $d$ raíces en un cuerpo (teorema del factor, conferencia 7, §2). De los $p$ valores posibles de $r$, a lo sumo $d$ no delatan la diferencia.

---

## 3. Algoritmo

**Entrada.** Listas de coeficientes de $A$, $B$, $C$; un primo $p > d$ y un número de rondas $k$. Aquí $d = \max(\deg C,\ \deg A + \deg B)$.

```
comprobar(A, B, C, p, k):
    repetir k veces:
        r ← entero uniforme en {0, ..., p-1}      # sorteo nuevo en cada ronda
        si A(r)·B(r) mod p ≠ C(r) mod p:
            devolver "no"                          # r es un testigo
    devolver "sí"
```

Las evaluaciones se hacen con el esquema de Horner: $v \leftarrow (v\,r + c_i) \bmod p$, recorriendo los coeficientes de mayor a menor grado.

El código incluye además:

- `ingenua`: producto escolar, usado como oráculo;
- `puntos_que_pasan`: recorre todos los $r \in \mathbb{Z}_p$ y da la respuesta exacta de (b) y (c), posible porque $p = 17$ es pequeño;
- `comprobar_mal`: variante incorrecta que sortea $r$ una sola vez (apartado d).

---

## 4. Correctitud

**Teorema.** Sea $p$ primo y $d \ge \deg(AB - C)$.

1. Si $AB = C$, cada ronda responde "sí".
2. Si $AB \ne C$, una ronda responde "sí" con probabilidad a lo sumo $d/p$.
3. Con $k$ rondas independientes, la probabilidad de responder "sí" cuando $AB \ne C$ es a lo sumo $(d/p)^k$.

*Demostración.*

1. Si $AB = C$ como polinomios, entonces $A(r)B(r) = C(r)$ para todo $r$. No interviene el azar.
2. Sea $D = AB - C \ne 0$ en $\mathbb{Z}_p[x]$. La ronda responde "sí" si y solo si $D(r) = 0$. Como $\mathbb{Z}_p$ es un cuerpo ($p$ primo), $D$ tiene a lo sumo $\deg D \le d$ raíces. Con $r$ uniforme en $\mathbb{Z}_p$, $\Pr[D(r) = 0] \le d/p$.
3. Cada ronda sortea su propio $r$, independiente de los anteriores. Los eventos "la ronda $t$ responde sí" son independientes y la probabilidad de su intersección es el producto, que está acotado por $(d/p)^k$. $\square$

**Tipo de error.** Es de un solo lado: un "no" es siempre correcto, porque $r$ es un testigo verificable; un "sí" puede ser erróneo. Esto permite amplificar con la regla "no si alguna ronda dice no".

**Hipótesis que no puede omitirse.** El punto 3 usa la independencia entre rondas. El apartado (d) muestra qué ocurre cuando falla.

---

## 5. Resolución

Datos: $A = 1 + 2x + 3x^2$, $B = 4 + 5x$, $p = 17$, $d = 3$. El producto real sobre $\mathbb{Z}$ es
$$AB = 4 + 13x + 22x^2 + 15x^3,$$
distinto del polinomio afirmado. Veamos qué detecta la comprobación.

### (a) Evaluación en $r = 4$

| Magnitud | Cálculo | Valor en $\mathbb{Z}_{17}$ |
|---|---|---|
| $A(4)$ | $1 + 8 + 48 = 57 = 3 \cdot 17 + 6$ | $6$ |
| $B(4)$ | $4 + 20 = 24 = 17 + 7$ | $7$ |
| $A(4)B(4)$ | $6 \cdot 7 = 42 = 2 \cdot 17 + 8$ | $\mathbf{8}$ |
| $C(4)$ | $6 + 40 + 23 \cdot 16 + 15 \cdot 64 = 1374 = 80 \cdot 17 + 14$ | $\mathbf{14}$ |

Como $8 \ne 14$, la respuesta es **"no"**: la afirmación es falsa y $r = 4$ es un testigo.

### (b) Valores de $r$ que pasan la comprobación

Módulo 17,
$$D = AB - C = (4-6) + (13-10)x + (22-23)x^2 + (15-15)x^3 = -2 + 3x - x^2 = -(x-1)(x-2).$$
La respuesta es "sí" exactamente en las raíces de $D$:
$$\boxed{r \in \{1, 2\}}, \qquad \text{fracción } \frac{2}{17} \approx 0{,}118.$$

La cota con $d = 3$ es $d/p = 3/17 \approx 0{,}176$, y se verifica $2/17 \le 3/17$. La desigualdad es estricta porque los coeficientes de $x^3$ coinciden, de modo que $\deg D = 2 < d$. Con el grado real, la cota $2/17$ sí se alcanza. En la práctica $\deg D$ no se conoce de antemano, por lo que la cota se formula con el mayor grado posible.

### (c) Polinomio de grado 3 con la mayor probabilidad de pasar

Para que $P$ pase en el mayor número de puntos, $D = P - AB$ debe tener el máximo de raíces posible, que es 3, todas distintas en $\mathbb{Z}_{17}$. Se toma
$$P = AB + (x-1)(x-2)(x-3) = AB + x^3 - 6x^2 + 11x - 6 \equiv \mathbf{15 + 7x + 16x^2 + 16x^3} \pmod{17}.$$
Tiene grado 3 (el coeficiente de $x^3$ es $15 + 1 = 16 \ne 0$) y es distinto del producto. Pasa la comprobación exactamente en $r \in \{1, 2, 3\}$, es decir, con probabilidad
$$\frac{3}{17} = \frac{d}{p}.$$
**La cota se alcanza.** Además, el programa recorre los $16 \cdot 17^3$ polinomios de grado exactamente 3 y confirma que ninguno distinto del producto pasa en más de 3 puntos. Alcanzan 3 puntos exactamente $\binom{17}{3} \cdot 15 = 10\,200$ (3 raíces a elegir y una constante $c \ne 2$ para que el coeficiente líder $15 + c$ no se anule).

**Afirmaciones falsas que nunca se detectan.** La prueba trabaja con el polinomio reducido módulo 17. Si una afirmación falsa sobre $\mathbb{Z}$ difiere de $AB$ en un múltiplo de 17 en cada coeficiente, entonces $D \equiv 0$ en $\mathbb{Z}_{17}[x]$ y se anula en los 17 puntos: pasa con probabilidad 1 y repetir rondas no cambia nada. Ejemplos:
$$21 + 13x + 22x^2 + 15x^3 \quad (4 \text{ sustituido por } 4 + 17),$$
$$4 + 13x + 22x^2 + 15x^3 + 17x^4 \quad (\text{término extra que vale } 0 \bmod 17).$$
Con coeficientes en $[0, 34)$ hay $2^4 - 1 = 15$ de estas afirmaciones, y el programa comprueba que todas pasan en los 17 puntos.

Esto no contradice el teorema: en $\mathbb{Z}_{17}[x]$ esas igualdades son verdaderas. El fallo es de modelo, pues se usa una prueba en $\mathbb{Z}_{17}$ para decidir una afirmación sobre $\mathbb{Z}$. Dos remedios son elegir $p$ mayor que cualquier diferencia posible entre coeficientes, o elegir $p$ primo al azar (ejercicio 8 de la conferencia 15). La afirmación del enunciado no cae en este caso: sus diferencias con el producto son $2, -3, 1, 0$, ninguna múltiplo de 17.

### (d) Número de rondas

Con la cota $d/p = 3/17$ por ronda, el error tras $k$ rondas independientes es a lo sumo $(3/17)^k$. Se exige $(3/17)^k < 10^{-6}$:
$$k > \frac{6}{\log_{10}(17/3)} = \frac{6}{0{,}7533} \approx 7{,}96 \quad\Longrightarrow\quad \boxed{k = 8}.$$
Comprobación exacta de las dos desigualdades que deciden $k$ (como se pide en la conferencia 15):

| $k$ | $(3/17)^k$ | ¿$< 10^{-6}$? |
|---|---|---|
| 7 | $5{,}33 \cdot 10^{-6}$ | no |
| 8 | $9{,}41 \cdot 10^{-7}$ | sí |

(Si se supiera que $\deg D = 2$, bastarían 7 rondas, pues $(2/17)^7 < 10^{-6}$. La cota general usa $d = 3$.)

**Mismo $r$ en todas las rondas.** Las $k$ rondas repiten la misma evaluación: o pasan todas o fallan todas. Para el polinomio del apartado (c), el error es exactamente $3/17 \approx 0{,}176$ **para cualquier $k$**, de modo que ningún número de rondas lo lleva a $10^{-6}$. La demostración del punto 3 deja de valer porque los eventos ya no son independientes. El programa lo confirma por enumeración exacta:

| $k$ | $r$ nuevo en cada ronda | mismo $r$ |
|---|---|---|
| 1 | 0,176471 | 0,176471 |
| 2 | 0,031142 | 0,176471 |
| 3 | 0,005496 | 0,176471 |
| 4 | 0,000970 | 0,176471 |

Con $k = 8$ y 200 000 intentos, con $r$ nuevo pasan 0 y con el mismo $r$ pasan 35 312 (esperado: $200\,000 \cdot 3/17 \approx 35\,294$).

*Observación.* Por el teorema de la conferencia 7, §2, dos polinomios de grado $\le 3$ que coinciden en $4$ puntos distintos son iguales, de modo que evaluar en 4 puntos distintos de $\mathbb{Z}_{17}$ da una respuesta determinista. El azar resulta ventajoso cuando $p \gg d$.

---

## 6. Complejidad

Sean $n_A, n_B, n_C$ los números de coeficientes y $n = \max(n_A, n_B, n_C)$.

| Concepto | Coste |
|---|---|
| Una ronda | Tres evaluaciones con Horner, un producto y una comparación: $n_A + n_B + n_C + 1 = O(n)$ operaciones mod $p$ |
| $k$ rondas | $O(kn)$ |
| Bits aleatorios | $k \lceil \log_2 p \rceil$ |
| Error | $0$ si $AB = C$; $\le (d/p)^k$ si $AB \ne C$ |
| Error $\le \delta$ | $k = \lceil \log(1/\delta) / \log(p/d) \rceil$, es decir, $O(n \log(1/\delta))$ en total con $p \ge 2d$ |

En este ejercicio, cada ronda cuesta $3 + 2 + 4 + 1 = 10$ operaciones y las 8 rondas, 80.

**Comparación.** El producto escolar cuesta $\Theta(n_A n_B)$ y la FFT/NTT, $\Theta(n \log n)$. La comprobación cuesta $O(n)$ por ronda, que es el orden de leer la entrada, con $k$ constante para un error fijo. Se gana un factor $\log n$ frente a la FFT a cambio de aceptar una probabilidad de error acotada.

**Tamaño de $p$.** La cota solo es útil si $p > d$. Con una sola ronda y error $< 10^{-6}$ haría falta $p > 3 \cdot 10^6$. Con un primo grande como $998\,244\,353$ basta una ronda en la práctica; el programa lo usa para contrastar con el oráculo 300 pares de polinomios aleatorios con $k = 3$.

---

## 7. Resumen

- Para comprobar $AB = C$ se evalúan los tres polinomios en un $r$ aleatorio de $\mathbb{Z}_p$ y se compara $A(r)B(r)$ con $C(r)$.
- El error es de un solo lado: "no" es siempre correcto (el $r$ es un testigo) y "sí" falla con probabilidad $\le d/p$, porque $AB - C$ tiene a lo sumo $d$ raíces.
- En el ejercicio: $r = 4$ da "no" ($8 \ne 14$); los $r$ que pasan son $\{1, 2\}$, fracción $2/17 < 3/17$; el polinomio $15 + 7x + 16x^2 + 16x^3$ pasa en $\{1, 2, 3\}$ y alcanza la cota $3/17$.
- Las afirmaciones falsas sobre $\mathbb{Z}$ que difieren del producto en múltiplos de 17 pasan con probabilidad 1.
- Se necesitan $k = 8$ rondas independientes para bajar de $10^{-6}$; con el mismo $r$ el error permanece en $3/17$ para cualquier $k$.
- Coste: $O(n)$ por ronda y $O(n \log(1/\delta))$ para error $\delta$.
