# Pregunta 7: 

[cambio de hipótesis] Supón que todos los números de la entrada se escriben en unario, de modo que el número $a$ ocupa $a$ símbolos. (a) Decide cuáles de estos problemas quedan en P: suma de subconjuntos, partición, mochila, 3-PARTICIÓN, el makespan con $m$ parte de la entrada, y el TSP con distancias 1 y 2. Justifica cada uno con un algoritmo o con un teorema del libro. (b) ¿Sigue siendo polinomial la reducción de 3-SAT a suma de subconjuntos del capítulo 19, §8, si su salida se escribe en unario? ¿Y la de 3-PARTICIÓN al makespan del capítulo 23, §8? (c) ¿Qué pasa con el FPTAS de la mochila del capítulo 23 en este modelo? (16, 19, 20, 23)

---

**El modelo.** Si cada número $a$ se escribe con $a$ símbolos, el largo de la entrada $|I|_u$ es al menos la suma de los números que contiene, y por tanto al menos $\mathrm{Max}(I)$. Así, un algoritmo **pseudopolinomial**, polinomial en $|I|$ y $\mathrm{Max}(I)$, es **polinomial** en $|I|_u$ (capítulo 23, §7). Lo que no cambia de clase es lo **fuertemente** NP-duro: por definición, sigue siendo NP-duro con números polinomiales en el tamaño, que es lo que permite el unario.

## (a) Qué problemas quedan en P

| problema | en unario | por qué |
|---|---|---|
| suma de subconjuntos | **en P** | la tabla de sumas alcanzables cuesta $O(nT)$ (capítulo 16, ejercicio 10; capítulo 23, §8), y $n \le |I|_u$, $T \le |I|_u$, así que es $O(|I|_u^2)$ |
| partición | **en P** | es suma de subconjuntos con $T = \tfrac12\sum a_i$ (capítulo 23, §8); misma tabla |
| mochila | **en P** | la tabla por capacidad $O(nW)$ (capítulo 20) o la tabla por valores $O(n\sum v_i)$ (capítulo 23, §2); las dos son $O(|I|_u^2)$ |
| 3-PARTICIÓN | **NP-completo**, no en P si P ≠ NP | es fuertemente NP-completo (Garey y Johnson, capítulo 23, §8): sigue siendo NP-completo en unario |
| makespan, $m$ en la entrada | **NP-duro**, no en P si P ≠ NP | teorema 4 del capítulo 23: fuertemente NP-duro |
| TSP con distancias 1 y 2 | **NP-duro**, no en P si P ≠ NP | NP-completo con distancias 1 y 2 (capítulo 19, §7); en unario, 1 y 2 ocupan uno y dos símbolos, así que el largo cambia por un factor constante |

Las tres primeras son pseudopolinomiales y no son fuertemente NP-duras, así que el unario las vuelve fáciles. Las tres últimas son fuertemente NP-duras, y el unario no les cambia nada: su dificultad no viene del tamaño de los números. El teorema 3 del capítulo 23 lo dice en general: un algoritmo pseudopolinomial para un problema fuertemente NP-duro implicaría P = NP.

En el experimento, la tabla de suma de subconjuntos hace 17 064 pasos con $n = 40$, para una entrada unaria de 1344 símbolos, muy por debajo de $1344^2$.

## (b) ¿Siguen siendo polinomiales las reducciones?

**3-SAT → suma de subconjuntos (capítulo 19, §8): no.** La reducción produce $2n + 2k$ números de $n + k$ dígitos decimales, y la meta $T$ vale del orden de $10^{n + k}$. En decimal, la salida tiene $O((n+k)^2)$ símbolos, y la reducción es polinomial (teorema 5 del capítulo 19). En unario, solo escribir $T$ cuesta $\approx 10^{n+k}$ símbolos, **exponencial** en el tamaño de la fórmula, y ninguna máquina la escribe en tiempo polinomial.

| $n$ | $k$ | literales | salida en decimal | salida en unario |
|---|---|---|---|---|
| 3 | 6 | 18 | 99 | $3.3 \cdot 10^{8}$ |
| 5 | 10 | 30 | 255 | $3.3 \cdot 10^{14}$ |
| 8 | 16 | 48 | 624 | $3.3 \cdot 10^{23}$ |

Esto tiene que ser así, porque no hay contradicción. Si la reducción fuera polinomial en unario, la tabla $O(nT)$, que es polinomial en unario por (a), resolvería 3-SAT en tiempo polinomial. Suma de subconjuntos es NP-dura **solo** gracias a números exponencialmente grandes, y la reducción los necesita.

**3-PARTICIÓN → makespan (capítulo 23, §8): sí.** La reducción copia los números, $t_i = a_i$ y meta $B$, y agrega $m = q$. En unario, la salida mide $\sum a_i + B + q$, apenas más que la entrada, $\sum a_i + B$. Es **lineal**. En el experimento, con $q = 32$ y $B = 100$, la entrada mide 3300 símbolos y la salida 3332. Es la propiedad que el teorema 4 subraya, que la construcción "**no los agranda**", y es la que transmite la dureza fuerte: una reducción polinomial en unario lleva un problema fuertemente NP-duro a uno fuertemente NP-duro.

## (c) El FPTAS de la mochila en este modelo

El FPTAS sigue funcionando igual. Su tiempo es $O(n^3/\varepsilon)$ operaciones sobre enteros (teorema 2 del capítulo 23), y la razón $1 - \varepsilon$ no depende de cómo se escriba la entrada. Pero **deja de hacer falta**:

- La tabla por valores **exacta** cuesta $O(n\sum v_i)$, que en unario es $O(|I|_u^2)$: polinomial, y además sin perder nada.
- El FPTAS llamado con $\varepsilon = 1/(n\,v_{\max} + 1)$ da el óptimo exacto, por el teorema 5 del capítulo 23, en tiempo $O(n^4 v_{\max})$, también polinomial en $|I|_u$. Pero es peor que la tabla exacta.

El FPTAS existe para cuando los números son grandes y se escriben en binario, que es cuando $O(n\sum v_i)$ es exponencial en el tamaño. En unario, ese escenario desaparece: el redondeo convierte números grandes en chicos, y en unario los números ya son, por definición, chicos frente al largo de la entrada. En unario, la mochila está en P, y aproximar no gana nada.

**Conclusión.** En unario, los problemas con algoritmo pseudopolinomial, que son suma de subconjuntos, partición y mochila, quedan en P. Los fuertemente NP-duros, que son 3-PARTICIÓN, makespan con $m$ libre y TSP con distancias 1 y 2, siguen siendo NP-duros. La reducción de 3-SAT a suma de subconjuntos deja de ser polinomial, porque su meta $\sim 10^{n+k}$ ocupa un número exponencial de símbolos. La de 3-PARTICIÓN al makespan sigue siendo lineal, porque copia los números. El FPTAS de la mochila sigue siendo correcto, pero innecesario: la tabla por valores exacta ya es polinomial. Las mediciones ilustran los tamaños, pero no sustituyen los argumentos.

## Código

**`fig1_largo_unario.png` (largo de la salida).** El largo de la salida de la reducción de 3-SAT a suma de subconjuntos, en decimal y en unario, contra el número de literales de la fórmula, en escala logarítmica.
