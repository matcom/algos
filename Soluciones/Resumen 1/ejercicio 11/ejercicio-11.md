# Ejercicio 11 — La mochila entera y los bits

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★ · usa la conferencia 1*

## Enunciado

(Leído de la imagen de la página 4 del PDF, para no equivocar ningún símbolo.)

> La mochila entera se resuelve con programación dinámica en $O(nW)$, donde $W$ es la capacidad (lo vieron en Estructuras de Datos). Mide el tamaño de la entrada en bits, como en la sección 8 de la conferencia 1. ¿Es polinomial ese algoritmo? ¿En qué se parece a la primalidad por división? (C1)

## Respuesta

1. **Tamaño de la entrada.** La entrada es $W$ y $n$ pares (peso, valor), escritos en binario. Su tamaño es
$$L \;=\; (\lfloor\log_2 W\rfloor + 2) \;+\; \sum_{i=1}^{n}\big(\lfloor\log_2 w_i\rfloor + \lfloor\log_2 v_i\rfloor + 4\big) \;=\; \Theta(n\log W + n\log V),$$
   (un bit extra por número como separador; los pesos o valores iguales a $0$ ocupan $1$ bit). **$W$ aporta $\log_2 W$ bits, no $W$.**
2. **¿Es polinomial?** **No.** El costo es *exactamente* $n(W+1)$ celdas, y en la familia $n=1$, $W=2^k-1$ el tamaño es $L=k+5$ y el costo $2^k = 2^{L-5}$: exponencial en $L$. Ningún polinomio lo acota. Es **pseudopolinomial**: polinomial en el *valor* de $W$, exponencial en sus *bits*.
3. **El parecido con la primalidad por división.** Los dos son ciclos cuyo número de vueltas es una potencia del *valor* de un número de la entrada, y por eso exponencial en sus *bits*: la división hace $\approx\sqrt{N}=2^{b/2}$ divisiones para un $N$ de $b$ bits; la mochila hace $n\cdot 2^{b}$ celdas para un $W$ de $b$ bits. **Cada bit más multiplica el costo por $\sqrt2$ en la división y por $2$ en la mochila.** La diferencia importante: para la primalidad *existe* un algoritmo polinomial (Miller-Rabin, AKS); para la mochila no se conoce ninguno, y su versión de decisión es NP-completa (Tema 3).

El resto del documento demuestra cada afirmación, mide los costos con conteo de operaciones reales y verifica todo con 34 pruebas.

---

## 0. Qué problema es

"Mochila entera" lo leo como la **mochila 0/1**: $n$ objetos, el objeto $i$ pesa $w_i\in\mathbb{N}$ y vale $v_i\in\mathbb{N}$; se elige un subconjunto $S$ con $\sum_{i\in S} w_i\le W$ que maximice $\sum_{i\in S} v_i$. "Entera" porque cada objeto va entero o no va (no hay fracciones, como en la mochila fraccionaria que se resuelve con un goloso).

La variante **ilimitada** (cada objeto se puede repetir) tiene el mismo costo $O(nW)$ y exactamente el mismo análisis; la implemento también (`mochila_ilimitada`) y todo lo que se concluye vale para las dos.

---

## 1. El algoritmo, su corrección y su costo exacto

### 1.1 La recurrencia

Sea $T[i][c]$ el mayor valor que se puede lograr con los primeros $i$ objetos y capacidad $c$:

$$T[0][c] = 0, \qquad T[i][c] = \max\Big(T[i-1][c],\; T[i-1][c-w_i] + v_i \ \text{ si } c\ge w_i\Big).$$

La respuesta es $T[n][W]$.

### 1.2 Corrección (invariante)

**Afirmación.** Para todo $i$ y todo $c$: $T[i][c] = \mathrm{OPT}(i,c) := \max\{\sum_{j\in S}v_j : S\subseteq\{1..i\},\ \sum_{j\in S}w_j\le c\}$.

*Demostración.* Por inducción sobre $i$. Para $i=0$ el único subconjunto es $\emptyset$ y vale $0$. Sea $i\ge1$ y $S$ óptimo para $(i,c)$.

- Si $i\notin S$, entonces $S\subseteq\{1..i-1\}$ es factible para $(i-1,c)$, así que $\mathrm{OPT}(i,c)\le\mathrm{OPT}(i-1,c)=T[i-1][c]$.
- Si $i\in S$, entonces $c\ge w_i$ y $S\setminus\{i\}$ es factible para $(i-1,\,c-w_i)$, así que $\mathrm{OPT}(i,c)\le \mathrm{OPT}(i-1,c-w_i)+v_i = T[i-1][c-w_i]+v_i$.

En ambos casos $\mathrm{OPT}(i,c)\le T[i][c]$. Recíprocamente, cada uno de los dos candidatos del $\max$ se realiza con un subconjunto factible (el mismo $S$ de $i-1$, o $S$ más el objeto $i$), así que $T[i][c]\le\mathrm{OPT}(i,c)$. $\square$

**Versión con una sola fila.** `mochila_01` guarda solo $dp[c]$, que después de procesar el objeto $i$ vale $T[i][c]$. Para que $dp[c-w_i]$ siga siendo el valor *de la fila $i-1$* hay que recorrer $c$ **de mayor a menor** (así $c-w_i<c$ todavía no se sobrescribió). Si se recorre de menor a mayor, $dp[c-w_i]$ ya incluye al objeto $i$ y el algoritmo permite repetirlo: eso es exactamente la mochila ilimitada (`mochila_ilimitada`). El único cambio entre las dos variantes es el sentido de un ciclo.

### 1.3 Costo exacto

El algoritmo visita **todas** las celdas $(i,c)$ con $1\le i\le n$ y $0\le c\le W$, sin importar los valores ni los pesos:

$$\boxed{\;\text{celdas} = n\,(W+1)\;} \qquad\text{(tiempo } \Theta(nW),\ \text{memoria } W+1 \text{ celdas, o } n(W+1) \text{ si se quiere reconstruir la solución).}$$

Esto importa para lo que sigue: $O(nW)$ es una *cota superior*, pero para decir "no es polinomial" necesito que el costo sea realmente grande, y lo es: **el costo es $n(W+1)$ en todas las instancias**, no solo en las peores. Tres pruebas lo comprueban (`TestCostoExacto`): con un contador dentro del ciclo, el costo vale exactamente $n(W+1)$ para ambas variantes en 100 instancias al azar y no cambia con 20 conjuntos distintos de pesos y valores; y al pasar de $W=2^b-1$ a $2^{b+1}-1$ la fórmula se duplica exactamente.

### 1.4 Casos de prueba de corrección

Antes de hablar del costo hay que saber que el algoritmo hace lo que dice (`TestMochilaCorrecta`, 8 pruebas):

| prueba | qué verifica |
|---|---|
| caso a mano | $W=10$, objetos $(5,10),(4,40),(6,30),(3,50)$: el óptimo es $\{(4,40),(3,50)\}$, peso $7$, valor **90** |
| bordes | $W=0$; sin objetos; nada cabe; todo cabe; objeto que cabe justo; objetos de peso $0$ |
| empates / ceros | dos objetos iguales de los que solo cabe uno; valores $0$ |
| contra fuerza bruta | 600 instancias al azar ($n\le 9$, $W\le30$): el DP coincide con probar los $2^n$ subconjuntos (el oráculo, como en la conferencia 2) |
| reconstrucción | 300 instancias: el conjunto devuelto es **factible** (peso $\le W$), **vale lo que dice** y es **óptimo** |
| dos versiones | la de una fila y la de tabla completa dan siempre el mismo valor |
| variante ilimitada | 250 instancias contra fuerza bruta sobre todos los vectores de cantidades |
| ilimitada $\ge$ 0/1 | repetir objetos nunca empeora |

---

## 2. El tamaño de la entrada, en bits

La sección 8 de la conferencia 1 dice que para escribir $n$ en binario hacen falta $b=\lfloor\log_2 n\rfloor+1$ bits (igual a $\lceil\log_2(n+1)\rceil$), y que un algoritmo se mide en función del tamaño de su entrada porque eso es lo que ocupa en memoria y lo que hay que leer. Lo aplico a la mochila.

**Codificación.** La entrada es $W$ seguido de $n$ pares $(w_i,v_i)$, todos enteros $\ge0$ en binario. Para saber dónde termina cada número hace falta algún delimitador; cualquier codificación razonable gasta $O(1)$ bits por número, y fijo $1$:

$$\mathrm{bits}(x) = \max(1,\lfloor\log_2 x\rfloor+1),\qquad L = \big(\mathrm{bits}(W)+1\big) + \sum_{i=1}^n\big(\mathrm{bits}(w_i)+1+\mathrm{bits}(v_i)+1\big).$$

(`tamano_bits` en `ej11_mochila.py`; una prueba la verifica a mano: $W=10$, objetos $(5,10)$ y $(3,1)$ dan $5+9+5=19$ bits.)

**Consecuencias.**

- $L=\Theta(n\log W + n\log V)$ con $V=\max v_i$ (suponiendo $w_i\le W$, porque un objeto más pesado que la mochila se descarta).
- $L\ge n$: cada objeto ocupa varios bits. Por eso si algo es polinomial en $n$, es polinomial en $L$.
- **$W$ aporta $\lfloor\log_2 W\rfloor+1$ bits.** Pasar de $W=1$ a $W=2^k-1$ agrega exactamente $k-1$ bits a la entrada (hay una prueba para eso). El número $W$ puede ser astronómico sin que la entrada deje de ser corta.

**Lema (valor contra bits).** Si $b=\mathrm{bits}(x)$ entonces $2^{b-1}\le x<2^{b}$. Por tanto, un costo $x^c$ (con $c>0$) cumple $2^{c(b-1)}\le x^c<2^{cb}$: **es exponencial en los bits para cualquier $c>0$**.

Este lema es la clave de todo el ejercicio. Una función *polinomial en el valor* de un número es *exponencial en los bits* de ese número, porque un bit más duplica el valor.

![Un bit más en W duplica la tabla](ej11_fig4_tabla_duplica.png)

*Figura 4. La entrada crece en un bit cada fila; la tabla (una fila de $W+1$ celdas) se duplica.*

---

## 3. ¿Es polinomial? No: es pseudopolinomial

**Definición** (conferencia 1, sección 8). Un algoritmo es *polinomial* si su costo es polinomial en el tamaño de la entrada. Si es polinomial en el *valor* de un número de la entrada pero no en su cantidad de bits, se dice *pseudopolinomial*. El PDF anuncia que la mochila "es el ejemplo clásico".

### 3.1 No es polinomial

**Teorema 1.** No existe un polinomio $p$ tal que el costo del algoritmo sea $\le p(L)$ para toda instancia.

*Demostración.* Para cada $k\ge1$ sea $I_k$ la instancia con **un** objeto de peso $1$ y valor $1$, y capacidad $W=2^k-1$.

- Tamaño: $\mathrm{bits}(W)=k$, así que $L = (k+1) + (1+1) + (1+1) = k+5$.
- Costo (sección 1.3, exacto): $n(W+1) = 2^k$.

Si existiera $p$ de grado $d$ con costo $\le p(L)$, habría una constante $C$ con $p(L)\le C\,L^d$ para $L\ge1$, y entonces $2^k\le C\,(k+5)^d$ para todo $k$. Pero $2^k/(k+5)^d\to\infty$. Contradicción. $\square$

(Dos pruebas lo comprueban: `test_costo_es_exactamente_2_a_la_L_menos_5` verifica $L=k+5$, costo $=2^k$ y costo $=2^{L-5}$ para $k=1..59$, calculando $L$ con la función de tamaño y el costo con la fórmula; `test_cociente_T_sobre_L_a_la_d_diverge` verifica que $T/L^d$ pasa de $10^{50}$ para $d=1,2,3,5,10$.)

**¿Desde dónde gana la exponencial?** El menor $k$ con $2^k>(k+5)^d$, es decir, desde qué tamaño ya no hay polinomio de grado $d$ con constante $1$ que alcance:

| grado $d$ | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|
| menor $k$ con $2^k>(k+5)^d$ | 4 | 8 | 13 | 25 | 61 |

Un grado más alto retrasa el cruce, pero no lo evita nunca (la prueba verifica que de ahí en adelante la desigualdad se mantiene en los 200 valores siguientes, y que justo antes no valía).

### 3.2 Agregar objetos tampoco lo arregla

Se podría pensar que la instancia $n=1$ es un caso degenerado. No lo es: con $n=k$ objetos de peso $W=2^k-1$ el tamaño es $L=\Theta(k^2)$ (cada objeto ocupa $\approx k$ bits) y el costo $k\,2^k$; para $k=40,60,80,120$ el costo supera a $L^3$ (`test_si_se_agregan_objetos_tampoco_se_arregla`). El costo es exponencial en $\sqrt L$, que ya basta.

### 3.3 Cuándo sí es polinomial

**Teorema 2.** Si $W\le n^c$ para alguna constante $c$ (o, equivalente en la práctica, si $W$ se escribe en unario), el algoritmo es polinomial en $L$.

*Demostración.* Costo $=n(W+1)\le n(n^c+1)\le 2n^{c+1}\le 2L^{c+1}$, usando $L\ge n$. En unario, $W$ ocupa $W$ bits, así que $L\ge W$ y el costo $n(W+1)\le (n+1)L$. $\square$

(Una prueba verifica $n(n^2+1)\le 2L^3$ en instancias con $W=n^2$ para $n=2..59$.)

![El mismo algoritmo con dos codificaciones](ej11_fig3_codificaciones.png)

*Figura 3. Mismo algoritmo, misma tabla, mismos cálculos: con $W$ en binario el costo crece como $2^L$; con $W$ en unario, como $L$. "Polinomial" es una propiedad del algoritmo **junto con** cómo se mide la entrada.*

### 3.4 Qué dice y qué no dice esto

- **Pseudopolinomial no quiere decir "malo en la práctica".** Con $W=8191$ (13 bits) y $n=100$ son $8{,}2\cdot10^5$ celdas: instantáneo. Lo que dice es que el costo lo decide el *valor* de $W$, y por eso el algoritmo se vuelve inservible cuando $W$ tiene decenas de bits (sección 5).
- **El teorema 1 es sobre este algoritmo, no sobre el problema.** No prueba que la mochila no tenga un algoritmo polinomial. Eso es otra pregunta: la versión de decisión de la mochila es **NP-completa** (Karp, 1972; es material del Tema 3, aquí lo cito sin demostrarlo). Un algoritmo polinomial *en los bits* para ella daría $\mathrm{P}=\mathrm{NP}$. No hay contradicción con el $O(nW)$: NP-completo se mide en bits, y el $O(nW)$ no es polinomial en bits. Que exista un algoritmo pseudopolinomial es lo que se llama NP-completitud *débil*.
- **Con bits de verdad el costo es aún mayor.** El modelo de la conferencia cuenta cada suma como $1$, válido cuando los números caben en una palabra. Los valores acumulados llegan a $nV$ y tienen $\log(nV)$ bits, así que en operaciones de bits (sección 9 de la conferencia) el costo es $O(nW\log(nV))$. Sigue siendo exponencial en los bits de $W$; el factor extra no cambia la conclusión.

---

## 4. En qué se parece a la primalidad por división

### 4.1 La estructura común

La primalidad por división (sección 1 de la conferencia 1) prueba los divisores $d=2,3,\dots$ mientras $d^2\le N$. Para un $N$ de $b$ bits, en el peor caso (un primo) son $\approx\sqrt N$ divisiones, y por el lema de la sección 2: $2^{(b-1)/2}\le\sqrt N<2^{b/2}$.

La mochila hace $n(W+1)$ celdas; con $W$ de $b$ bits, $n\,2^{b-1}\lesssim n(W+1)\le n\,2^b$.

| | primalidad por división | mochila (DP) |
|---|---|---|
| número que manda | $N$ | $W$ |
| bits del número | $b=\lfloor\log_2N\rfloor+1$ | $b=\lfloor\log_2W\rfloor+1$ |
| costo en función del **valor** | $\approx N^{1/2}$ | $n(W+1)$ |
| costo en función de los **bits** | $\approx 2^{b/2}$ | $\approx n\,2^{b}$ |
| por cada bit más | $\times\sqrt2\approx\times1{,}41$ | $\times2$ |
| ¿polinomial en el tamaño? | no | no |
| ¿el *problema* tiene algoritmo polinomial? | **sí**: Miller-Rabin (aleatorio), AKS (determinista, 2002) | no se conoce; su decisión es NP-completa |

Son dos instancias del mismo fenómeno: **costo polinomial en el valor de un número, que es exponencial en su tamaño en bits**. El PDF lo dice para los dos: la primalidad es "exponencial en el tamaño de la entrada", y la mochila es "el ejemplo clásico" de pseudopolinomial.

### 4.2 Las diferencias que importan

1. **El exponente.** $N^{1/2}$ contra $W^{1}$: la división gana $\sqrt2$ por bit, la mochila $2$ por bit. Cada *dos* bits de $N$ cuestan lo mismo que *un* bit de $W$.
2. **El problema de fondo.** Para la primalidad el algoritmo por división es *malo*, no el problema: hay otro polinomial. Para la mochila el problema parece difícil de verdad, y la pseudopolinomialidad es lo mejor que se sabe en tiempo exacto sin tocar el modelo (Tema 3).
3. **El costo no es el mismo en todas las entradas.** Un compuesto con un divisor pequeño sale de `es_primo` enseguida; el costo máximo $\approx\sqrt N$ lo pagan los primos. La mochila paga exactamente $n(W+1)$ en *todas* las instancias de ese tamaño. Por eso en el experimento de abajo mido la división sobre el mayor primo menor que $2^b$.
4. **Dos parámetros.** La mochila tiene además el factor $n$ (polinomial) multiplicando; la primalidad no.

---

## 5. Mediciones

Todos los números de esta sección salen de correr código (`ej11_experimentos.py`, `ej11_mochila.py`), contando operaciones y no segundos (sección 2 de la conferencia 1).

### 5.1 Pendientes: cuánto sube $\log_2(\text{costo})$ por cada bit

Si el costo es $2^{mb}$, entonces $\log_2(\text{costo})=mb$ es una **recta de pendiente $m$** al graficarlo contra $b$. Si es polinomial en $b$ (por ejemplo $b^3$), $\log_2 b^3 = 3\log_2 b$ es una curva que se aplana.

**Mochila** ($n=5$ objetos al azar, $W=2^b-1$, $b=1..20$): las celdas medidas son **exactamente** $5\cdot 2^b$ (de $10$ celdas para $b=1$ a $5\,242\,880$ para $b=20$), y la pendiente por mínimos cuadrados es $1{,}0000$.

**División** (el mayor primo menor que $2^b$, $b=4..40$; las divisiones se *cuentan* ejecutando el programa del PDF):

| $b$ | primo | divisiones medidas | $2^{b/2}$ |
|---|---|---|---|
| 8 | 251 | 14 | 16 |
| 16 | 65 521 | 254 | 256 |
| 24 | 16 777 213 | 4 094 | 4 096 |
| 32 | 4 294 967 291 | 65 534 | 65 536 |
| 40 | 1 099 511 627 689 | 1 048 574 | 1 048 576 |

Pendiente medida (ajuste con $b\ge8$): $0{,}5026$, contra $\tfrac12$ de la teoría. El programa del PDF reproduce sus propios números en las pruebas: $97\to8$, $10\,007\to99$, $1\,000\,003\to999$, $1\,000\,000\,007\to31\,621$ divisiones.

![Pendientes en bits](ej11_fig1_pendientes.png)

*Figura 1. $\log_2$ del costo contra los bits. Las dos exponenciales son rectas (pendientes $1$ y $\tfrac12$); el algoritmo polinomial en los bits ($b^3$) se aplana. Los puntos son medidas reales; las rectas punteadas, la fórmula.*

### 5.2 Lo que esto cuesta de verdad

$n=100$ objetos, $W=2^b-1$, $10^9$ celdas por segundo (el modelo de la sección 7 de la conferencia 1):

| bits de $W$ | celdas | tiempo (mochila) | tiempo (división, mismo $b$) |
|---|---|---|---|
| 10 | $1{,}0\cdot10^{5}$ | 102 µs | 0,03 µs |
| 20 | $1{,}0\cdot10^{8}$ | 0,105 s | 1,0 µs |
| 30 | $1{,}1\cdot10^{11}$ | 1,8 min | 33 µs |
| 32 | $4{,}3\cdot10^{11}$ | 7,2 min | 66 µs |
| 40 | $1{,}1\cdot10^{14}$ | 1,3 días | 1,05 ms |
| 50 | $1{,}1\cdot10^{17}$ | 3,6 años | 34 ms |
| **64** | $1{,}8\cdot10^{21}$ | **58 500 años** | 4,3 s |

**El mayor $b$ que cabe en una hora** ($3{,}6\cdot10^{12}$ operaciones): $35$ bits para la mochila con $n=100$ (una capacidad de hasta $3{,}4\cdot10^{10}$), $41$ con $n=1$, y **$83$ bits** para la primalidad por división. La división aguanta más del doble de bits, por la pendiente $\tfrac12$.

**La memoria se acaba antes que la paciencia** (conferencia 1, sección 6). Con 8 bytes por celda: para $b=30$ una sola fila ocupa **8 GB** y la tabla completa $n\times W$ (la que sirve para reconstruir la solución) **800 GB**; para $b=32$, 32 GB y 3,2 TB; para $b=40$, 8 TB y 800 TB. Mucho antes de que el tiempo sea el problema, la tabla ya no cabe en la máquina.

![Tiempo y memoria](ej11_fig2_tiempo_memoria.png)

*Figura 2. Tiempo (izquierda) y memoria (derecha) contra los bits de $W$. Las rectas en escala logarítmica son las exponenciales.*

---

## 6. Casos de prueba

`ej11_test.py` tiene **34 pruebas** (`python3 -m unittest ej11_test -v`, menos de un segundo; necesita `numpy`, que importa `ej11_experimentos`). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestMochilaCorrecta` | 8 | el algoritmo es correcto: casos a mano, bordes, 600 instancias contra fuerza bruta, solución reconstruida factible y óptima, variante ilimitada |
| `TestCostoExacto` | 3 | el contador vale exactamente $n(W+1)$ (ambas variantes); no depende de pesos ni valores; un bit más de $W$ duplica el costo, exacto |
| `TestTamanoEnBits` | 5 | bits de números conocidos ($0\to1$, $255\to8$, $256\to9$, $10^9\to30$); tamaño de una instancia a mano ($=19$); $W$ aporta $k-1$ bits al pasar de $1$ a $2^k-1$; $L\ge n$ |
| `TestNoEsPolinomial` | 5 | $L=k+5$ y costo $=2^{L-5}$; los umbrales $4,8,13,25,61$; $T/L^d\to\infty$; más objetos no lo arreglan; el lema valor-contra-bits |
| `TestPseudopolinomial` | 2 | con $W=n^2$ el costo es $\le 2L^3$; con $W$ en unario es lineal en $L$ |
| `TestPrimalidadPorDivision` | 4 | las divisiones que imprime el PDF (secciones 1 y 8); corrección de `es_primo`; el peor caso de un primo de $b$ bits está entre $2^{(b-1)/2}$ y $2^{b/2}$ para $b=4..35$ |
| `TestPendientes` | 4 | la mochila tiene pendiente exacta $1$ y duplica en cada bit; la división $\approx0{,}5$; la mochila crece más por bit; un polinomio en $b$ tiene pendiente que tiende a $0$ |
| `TestTiempoYMemoria` | 3 | los números de la tabla de la sección 5.2; $35/83/41$ bits en una hora; $8$ GB y $800$ GB |

Al escribir las pruebas aparecieron tres errores, **los tres de las pruebas y ninguno del código**, y vale la pena registrarlos porque son del tipo que la conferencia 2 advierte: yo había calculado a mano $L=k+4$ cuando el tamaño exacto es $k+5$ (olvidé el separador de $W$); había supuesto que $n=k$ objetos de peso $1$ daban $L=O(k^2)$, y dan $L=5k+1$ (para eso hacen falta pesos grandes, como en la sección 3.2); y comparé la tabla del PDF con tolerancia de $0{,}1\,\%$ cuando el PDF imprime tres cifras ($4{,}29\cdot10^9$ frente a $2^{32}=4{,}2950\cdot10^9$ difieren un $0{,}12\,\%$). Las tres pruebas fallaron y las tres afirmaciones de este documento se escriben con los valores corregidos.

---

## 7. Qué se lleva de este ejercicio

1. **El tamaño de la entrada se mide en bits, y un número cuesta $\log_2$ de su valor.** $W$ aporta $\lfloor\log_2W\rfloor+1$ bits, no $W$.
2. **Un costo polinomial en el valor es exponencial en los bits** (lema de la sección 2). La mochila con programación dinámica ($n(W+1)$ celdas, exacto) y la primalidad por división ($\approx\sqrt N$) son dos instancias: pendientes $1$ y $\tfrac12$ en la figura 1.
3. **"Polinomial" depende de cómo se escribe la entrada.** Con $W$ en unario, o acotado por un polinomio en $n$, el mismo algoritmo es polinomial (teorema 2, figura 3). Con $W$ en binario, no lo es (teorema 1).
4. **Pseudopolinomial no es lo mismo que difícil, ni que imposible.** Para la primalidad había un algoritmo mejor. Para la mochila, la versión de decisión es NP-completa (débilmente): el $O(nW)$ es lo mejor que se sabe en tiempo exacto sin salirse del problema, y el Tema 3 vuelve sobre esto.
5. **Antes de confiar en un $O(nW)$, preguntar de dónde viene $W$.** Si es un conteo (objetos, filas), está bien. Si es una cantidad física escrita en una palabra de 64 bits, la tabla necesita más memoria que existe.

---

## Archivos de esta carpeta (ejercicio 11)

| archivo | contenido |
|---|---|
| `ejercicio-11.md` | este documento |
| `ej11_mochila.py` | mochila 0/1 (una fila y tabla completa con reconstrucción), mochila ilimitada, fuerza bruta de las dos, `tamano_bits`, `es_primo` del PDF con contador, tablas de tiempo y memoria. `python3 ej11_mochila.py` imprime la tabla de la sección 5.2 |
| `ej11_experimentos.py` | las mediciones de la sección 5.1 (`python3 ej11_experimentos.py`, unos 2 s) |
| `ej11_test.py` | las 34 pruebas |
| `ej11_figuras.py` | genera las cuatro figuras (necesita `matplotlib` y `numpy`) |
| `ej11_fig1_pendientes.png`, `ej11_fig2_tiempo_memoria.png`, `ej11_fig3_codificaciones.png`, `ej11_fig4_tabla_duplica.png` | figuras 1 a 4 |
