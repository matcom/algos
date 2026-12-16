# Conferencia 5: cotas mínimas — Soluciones de los ejercicios

Diseño y Análisis de Algoritmos · Ciencia de la Computación · MatCom · 2026

> Las soluciones usan solo las herramientas de la conferencia: árboles de decisión, argumento de información (lemas 1 a 4 y el teorema de ordenamiento) y adversario. Además de la demostración, cada resultado se comprobó con el código del apéndice (`verificacion_c5.py`), que incluye una **búsqueda exhaustiva** de la cota exacta para $n$ pequeño. Las figuras están en `img/`.
>
> Notación: $\log$ es $\log_2$. Una comparación es una pregunta $a_i<a_j$. Salvo que se diga otra cosa, los valores son distintos.

---

## Ejercicio 1 — Máximo y mínimo a la vez

**Enunciado.** Diseña un algoritmo que encuentre el máximo y el mínimo con $\lceil 3n/2\rceil-2$ comparaciones, y demuestra con un adversario que no se puede con menos.

### Algoritmo (por parejas)

1. Si $n$ es impar, inicializa $\text{máx}=\text{mín}=A[1]$ y procesa los demás elementos por parejas. Si $n$ es par, compara $A[1]$ con $A[2]$ (1 comparación) y toma el mayor como $\text{máx}$ y el menor como $\text{mín}$.
2. Para cada pareja $(x,y)$ que queda: compara $x$ con $y$ (1 comparación). Compara el mayor con $\text{máx}$ (1 comparación) y el menor con $\text{mín}$ (1 comparación).

**Correctitud.** El máximo de todos es el máximo de los mayores de las parejas (y del elemento suelto si $n$ es impar), porque el menor de una pareja es menor que el mayor y no puede ser el máximo. El mínimo es análogo.

**Conteo.**
- $n$ impar: hay $\frac{n-1}{2}$ parejas, cada una con 3 comparaciones: $\frac{3(n-1)}{2}=\frac{3n+1}{2}-2=\lceil 3n/2\rceil-2$.
- $n$ par: $1+3\cdot\frac{n-2}{2}=\frac{3n}{2}-2=\lceil 3n/2\rceil-2$.

El número de comparaciones no depende de la entrada, así que es también el peor caso. Para comparar, el método ingenuo (máximo y luego mínimo) usa $(n-1)+(n-2)=2n-3$.

![Máximo y mínimo](img/ej1_maxmin.png)

### Cota mínima con un adversario

Clasificamos cada elemento según su historia de comparaciones:

- **N**: nunca fue comparado.
- **W**: solo ganó (nunca perdió).
- **L**: solo perdió (nunca ganó).
- **B**: ganó y perdió.

**Qué debe saber el algoritmo al terminar** ($n\ge2$). Por el argumento del máximo (sección 5), exactamente un elemento $u$ no perdió nunca (el máximo). Si hubiera dos, el adversario los pondría por encima de todos en cualquier orden. Análogamente, exactamente un elemento $d$ no ganó nunca (el mínimo). Si $u=d$, ese elemento nunca fue comparado y el adversario lo puede poner como máximo o como mínimo, así que $u\ne d$. Por tanto, al final $u$ está en W, $d$ está en L y los otros $n-2$ elementos están en B.

**Potencial.** Definimos $\Phi=\sum_x \varphi(x)$ con $\varphi(\text{N})=2$, $\varphi(\text{W})=\varphi(\text{L})=1$ y $\varphi(\text{B})=0$. Inicialmente $\Phi=2n$, y al terminar $\Phi=2$. Hay que reducir $\Phi$ en $2n-2$.

**Estrategia del adversario.** Contesta según los estados de los dos elementos comparados:

| comparación | respuesta del adversario | reducción de $\Phi$ |
|---|---|---|
| N vs N | cualquiera (ambos cambian a W y L) | **2** |
| N vs W | gana W (N pasa a L) | 1 |
| N vs L | gana N (N pasa a W) | 1 |
| N vs B | cualquiera | 1 |
| W vs W | cualquiera (el perdedor pasa a B) | 1 |
| L vs L | cualquiera (el ganador pasa a B) | 1 |
| W vs L | gana W (nada cambia) | 0 |
| W vs B | gana W | 0 |
| L vs B | gana B | 0 |
| B vs B | consistente con lo ya dicho | 0 |

**Consistencia.** Cada respuesta es compatible con algún orden total, porque nunca cierra un ciclo. Una respuesta "$x$ gana a $y$" cierra un ciclo solo si ya se sabe $y\ge x$ por transitividad. En los casos de la tabla eso es imposible: un elemento que nunca perdió no tiene nada por encima, uno que nunca ganó no tiene nada por debajo, y uno de estado N no fue comparado. El caso B vs B se contesta con cualquier extensión lineal del orden parcial conocido.

**Conteo.** Solo las comparaciones N vs N reducen $\Phi$ en 2, y las demás en a lo sumo 1. Cada comparación N vs N consume dos elementos de estado N, que nunca vuelven a serlo, así que hay a lo sumo $\lfloor n/2\rfloor$ de ellas. Con $c$ comparaciones en total, $\Phi$ se reduce en a lo sumo $c+\lfloor n/2\rfloor$. Entonces
$$c+\lfloor n/2\rfloor\ \ge\ 2n-2\ \Longrightarrow\ c\ \ge\ 2n-2-\lfloor n/2\rfloor=\Big\lceil \frac{3n}{2}\Big\rceil-2.\ ∎$$

**Comprobación exhaustiva.** El código busca, sobre *todos* los algoritmos posibles, el mínimo número de comparaciones en el peor caso: da $1,3,4,6$ para $n=2,3,4,5$, que coincide con $\lceil 3n/2\rceil-2$. El algoritmo por parejas hace exactamente $0,1,3,4,6,7,9,10$ para $n=1,\dots,8$.

---

## Ejercicio 2 — Decidir si un arreglo está ordenado

**Enunciado.** Demuestra que decidir si un arreglo está ordenado requiere $n-1$ comparaciones.

**Por qué no basta información.** Hay solo 2 salidas, y el argumento de información daría $\lceil\log_2 2\rceil=1$. Usamos un adversario.

**Demostración.** Basta considerar entradas de valores distintos: un algoritmo correcto en general lo es también en ellas, así que una cota para ese subconjunto vale para el problema.

El adversario responde según la entrada ordenada $a_1<a_2<\dots<a_n$. Un algoritmo correcto debe contestar "sí" sobre ella.

**Afirmación.** El algoritmo compara, en esa ejecución, cada par de posiciones adyacentes $(i,i+1)$.

Supongamos que no compara el par $(i,i+1)$. Sea $a'$ la entrada que intercambia los valores de las posiciones $i$ e $i+1$: $a'_i=a_{i+1}$ y $a'_{i+1}=a_i$. Para toda comparación entre posiciones $p,q$ con $\{p,q\}\ne\{i,i+1\}$ la respuesta es la misma en $a$ y en $a'$. Los valores $a_i$ y $a_{i+1}$ son consecutivos en el orden, así que ningún otro $a_q$ queda entre ellos: $a_q<a_i\iff a_q<a_{i+1}$, y lo mismo del otro lado. El algoritmo recorre entonces el mismo camino y contesta "sí", pero $a'$ no está ordenado ($a'_i>a'_{i+1}$). Es una contradicción.

Los $n-1$ pares adyacentes son comparaciones distintas, así que hacen falta al menos $n-1$ comparaciones. El recorrido de izquierda a derecha las alcanza. ∎

**Comprobación exhaustiva.** El mínimo exacto es $1,2,3,4,5$ para $n=2,\dots,6$, igual que $n-1$.

---

## Ejercicio 3 — Mezclar una lista de largo $m$ con otra de largo $n$

**Enunciado.** Da la cota de información en función de $m$ y $n$, y un algoritmo que la alcance cuando $m=1$.

### Cota de información

Sean $a_1<\dots<a_m$ y $b_1<\dots<b_n$ las listas, de valores distintos. La salida es el orden de los $m+n$ elementos, y queda determinada por qué posiciones de la secuencia mezclada ocupan los elementos de $A$: hay $\binom{m+n}{m}$ intercalaciones, y todas son posibles.

Dos entradas con intercalaciones distintas difieren en el orden relativo de algún par $a_i,b_j$. Por el argumento del lema 2, la salida depende solo de la hoja y debe ser distinta, así que van a hojas distintas. El árbol tiene al menos $\binom{m+n}{m}$ hojas y, por el lema 1,
$$\boxed{\ \text{comparaciones}\ \ge\ \Big\lceil \log_2\binom{m+n}{m}\Big\rceil\ }$$

Para $m=n$ da $2n-\tfrac12\log_2 n+O(1)$ (la información se queda corta por $\tfrac12\log_2 n$, como dice la sección 4). Para $m=1$ da $\lceil\log_2(n+1)\rceil$.

### Algoritmo para $m=1$

Insertar $x=a_1$ en $b_1<\dots<b_n$ es la búsqueda binaria de la sección 3 sobre los $n+1$ huecos. Con valores distintos nunca aparece "$=$", y cada comparación $x<b_k$ divide los $g$ huecos posibles en partes de tamaño $\lceil g/2\rceil$ y $\lfloor g/2\rfloor$. Empezando con $g=n+1$, quedan 1 hueco tras $\lceil\log_2(n+1)\rceil$ comparaciones, que coincide con la cota. ∎

| $m$ | $n$ | $\lceil\log_2\binom{m+n}{m}\rceil$ | mezcla clásica $m+n-1$ |
|---|---|---|---|
| 1 | 7 | 3 | 7 |
| 1 | 100 | 7 | 100 |
| 1 | 1000 | 10 | 1000 |
| 2 | 100 | 13 | 101 |
| 5 | 100 | 27 | 104 |
| 10 | 100 | 46 | 109 |
| 100 | 100 | 196 | 199 |

**Observación.** Si $m\ll n$, la mezcla clásica ($m+n-1$) está lejísimos de la cota de información (por ejemplo, 100 contra 7 para $m=1$, $n=100$), así que la mezcla secuencial no es óptima en esos casos. Para $m=n$ ambas están a distancia casi constante. Comprobé también que la búsqueda binaria de inserción hace exactamente $\lceil\log_2(n+1)\rceil$ comparaciones en el peor caso para todo $n<200$.

---

## Ejercicio 4 — Mediana de 5 elementos con 6 comparaciones

**Enunciado.** Da un algoritmo que encuentre la mediana de 5 elementos con 6 comparaciones.

### Algoritmo

Sean $x_1,\dots,x_5$.

1. Compara $x_1$ con $x_2$ y llama $a<b$ al par ordenado.
2. Compara $x_3$ con $x_4$ y llama $c<d$ al par ordenado.
3. Compara $b$ con $d$. Si $b>d$, intercambia los nombres de los pares $(a,b)\leftrightarrow(c,d)$. Ahora $a<b<d$ y $c<d$.
4. Sea $e=x_5$. Compara $c$ con $e$ y llama $p<q$ al par ordenado.
5. Compara $b$ con $q$.
   - Si $b<q$: la respuesta es $\max(b,p)$ (6.ª comparación: $p$ contra $b$).
   - Si $b>q$: la respuesta es $\max(a,q)$ (6.ª comparación: $a$ contra $q$).

![Mediana de 5](img/ej4_mediana5.png)

### Correctitud

**Paso A: $d$ no es la mediana y se puede descartar.** Tras el paso 3, $d>a,b,c$. Entonces la mediana de los cinco es el 3.er menor de $T=\{a,b,c,e\}$:

- Si $e<d$: $d$ es el máximo de los cinco, y el 3.er menor de todos es el 3.er menor de $T$.
- Si $e>d$: $e$ es mayor que $a,b,c,d$, y los cinco ordenados son (los tres de $\{a,b,c\}$ en algún orden), $d$, $e$. La mediana es $\max(a,b,c)$, que es el 3.er menor de $T$ (con $e$ el mayor de $T$).

**Paso B: el 3.er menor de 4 elementos es el 2.º mayor.** Hay que hallar el 2.º mayor de $\{a,b,p,q\}$ sabiendo $a<b$ y $p<q$ (note que $\{c,e\}=\{p,q\}$).

- Si $b<q$: $q>b>a$ y $q>p$, así que $q$ es el máximo. El 2.º mayor es el mayor de $\{a,b,p\}$, que es $\max(b,p)$ porque $a<b$.
- Si $b>q$: $b>a$ y $b>q>p$, así que $b$ es el máximo. El 2.º mayor es el mayor de $\{a,p,q\}$, que es $\max(a,q)$ porque $p<q$.

**Conteo.** Hay una comparación en cada uno de los pasos 1, 2, 3, 4 y 5, y una más al final: **6 en total**, en todos los casos. ∎

**Comprobación.** Sobre las 120 permutaciones, el algoritmo devuelve siempre la mediana con exactamente 6 comparaciones. La búsqueda exhaustiva sobre *todos* los algoritmos da que el mínimo exacto es 6, así que **5 no alcanzan**, como afirma el enunciado, y el algoritmo es óptimo.

---

## Ejercicio 5 — Distinción de elementos: $\Omega(n\log n)$

**Enunciado.** Demuestra $\Omega(n\log n)$ con un árbol de decisión. ¿Por qué no basta contar salidas, si solo hay dos?

**Modelo.** Los valores son números reales, y cada comparación puede responder $<$, $=$ o $>$. El árbol de decisión es ternario.

**Por qué no basta contar salidas.** Con 2 salidas, el árbol podría tener 2 hojas y altura 1, y la información da solo $\log_2 2=1$. Lo que importa son las hojas "sí" (todos distintos): cada una es un *certificado* de que no hay empates. Veremos que hacen falta muchísimas, aunque todas tengan la misma etiqueta.

**Paso 1: las $n!$ permutaciones van a hojas distintas.** Sean $\pi\ne\sigma$ dos permutaciones de $\{1,\dots,n\}$, vistas como entradas. Ambas son de valores distintos, así que el algoritmo contesta "sí" en ambas. Supongamos que llegan a la misma hoja $\ell$.

- Los caminos a una hoja "sí" no usan ramas "$=$" (una entrada con todos los valores distintos nunca recibe "$=$"). Entonces $\ell$ queda descrita por un conjunto $E$ de desigualdades estrictas $x_p<x_q$, y una entrada llega a $\ell$ si y solo si las cumple todas.
- Como $\pi\ne\sigma$, existen posiciones $i,j$ con $\pi_i<\pi_j$ y $\sigma_i>\sigma_j$.
- Sea $x(t)=(1-t)\pi+t\sigma$ con $t\in[0,1]$. Cada desigualdad $x_p<x_q$ de $E$ vale en $\pi$ y en $\sigma$, así que vale en $x(t)$ para todo $t$ (combinación convexa de dos desigualdades estrictas). Entonces $x(t)$ llega a $\ell$ para todo $t$.
- La diferencia $x_i(t)-x_j(t)$ es lineal en $t$, negativa en $t=0$ y positiva en $t=1$. Se anula en $t^*=\dfrac{\pi_j-\pi_i}{(\pi_j-\pi_i)+(\sigma_i-\sigma_j)}\in(0,1)$.
- Luego $x(t^*)$ tiene $x_i=x_j$ y llega a $\ell$, donde el algoritmo contesta "sí, todos distintos". Es un error.

![Región convexa](img/ej5_convexa.png)

*Figura.* En el plano $(x_i,x_j)$, la región de una hoja es convexa. Si contuviera a $\pi$ (sobre la diagonal) y a $\sigma$ (bajo ella), contendría el punto de empate $x(t^*)$.

**Paso 2: cota.** Hay al menos $n!$ hojas "sí", y todos sus caminos usan solo las ramas $<$ y $>$. Esas hojas viven en un árbol binario (el que queda al quitar las ramas "$=$"), así que por el lema 1 su altura es al menos $\log_2 n!$. Por el lema 3,
$$\text{comparaciones}\ \ge\ \log_2 n!\ \ge\ n\log_2 n-1{,}443\,n=\Omega(n\log n).\ ∎$$

**Es ajustada.** Ordenar y comparar vecinos cuesta $O(n\log n)$. Es la misma idea del lema 4 (huecos de la búsqueda binaria): se cuentan certificados distintos, no salidas distintas.

---

## Ejercicio 6 — El tercer mayor

**Enunciado.** Extiende el torneo para encontrarlo y cuenta cuántas comparaciones usa en el peor caso. ¿Qué dice la cota de información?

### Algoritmo

Sea $K=\lceil\log_2 n\rceil$.

1. Corre el torneo de la sección 7 y guarda, para cada elemento, la lista de a quiénes venció directamente. Cuesta $n-1$ comparaciones. Sea $m$ el máximo y $M$ el conjunto de elementos que perdieron directamente contra $m$. Se tiene $|M|\le K$.
2. Encuentra el segundo mayor $s$ como el mayor de $M$: $|M|-1\le K-1$ comparaciones.
3. El tercer mayor $t$ perdió directamente contra alguien mayor que él, y los únicos mayores son $m$ y $s$. Por tanto $t\in (M\setminus\{s\})\cup B(s)$, donde $B(s)$ son los elementos que $s$ venció directamente en el torneo. Se tiene $|M\setminus\{s\}|\le K-1$. Además $s$ perdió contra $m$ en alguna ronda $r\le K$ y antes ganó $r-1$ partidos, así que $|B(s)|\le K-1$. Entonces el conjunto de candidatos $C$ tiene a lo sumo $2K-2$ elementos, y su máximo cuesta $|C|-1\le 2K-3$ comparaciones.

**Total:**
$$(n-1)+(K-1)+(2K-3)=\boxed{\,n+3\lceil\log_2 n\rceil-5\,}$$

**Refinamiento.** Si en el paso 2 se encuentra $s$ con *otro torneo* dentro de $M$ (que también cuesta $|M|-1$), entonces el máximo de $M\setminus\{s\}$ perdió directamente contra $s$ en ese torneo, así que solo hay $\le\lceil\log_2 K\rceil$ candidatos de $M$ en lugar de $K-1$. El total baja a
$$n+2\lceil\log_2 n\rceil+\lceil\log_2\lceil\log_2 n\rceil\rceil-4.$$

### Comprobación del peor caso

Medido exhaustivamente ($n\le8$) y con 60 000 entradas aleatorias ($n>8$). El código verifica además en cada caso que la respuesta es correcta:

| $n$ | simple (medido) | cota $n+3K-5$ | refinado (medido) | cota refinada | $\lceil\log_2 n(n-1)(n-2)\rceil$ |
|---|---|---|---|---|---|
| 4 | 5 | 5 | 5 | 5 | 5 |
| 5 | 8 | 9 | 8 | 9 | 6 |
| 6 | 9 | 10 | 9 | 10 | 7 |
| 7 | 11 | 11 | 10 | 11 | 8 |
| 8 | 12 | 12 | 11 | 12 | 9 |
| 9 | 15 | 16 | 14 | 15 | 9 |
| 10 | 16 | 17 | 15 | 16 | 10 |
| 12 | 18 | 19 | 17 | 18 | 11 |

Para $n=1024$: cota simple 1049, refinada 1044, información 30.

### Qué dice la cota de información

Hay $n(n-1)(n-2)$ salidas posibles (la terna: mayor, segundo, tercero), así que
$$\text{comparaciones}\ \ge\ \lceil\log_2 n(n-1)(n-2)\rceil\approx 3\log_2 n.$$
Es **inútil**: para $n=1024$ da 30, pero hacen falta más de 1000. Es el mismo fenómeno que con el máximo ($\log n$ contra $n-1$) y con el segundo mayor ($2\log n$ contra $n+\log n-2$): la información cuenta salidas, no el trabajo de descartar a los demás.

**Cota inferior elemental.** Se necesitan al menos $n-2$ comparaciones: si hubiera menos, a lo sumo $n-3$ elementos habrían perdido alguna vez, así que habría tres elementos $u_1,u_2,u_3$ que nunca perdieron. Son incomparables entre sí, y el adversario puede ponerlos por encima de todos los demás en cualquier orden. El tercer mayor sería entonces el menor de los tres, que puede ser cualquiera de ellos según el orden elegido, y el algoritmo se equivoca en al menos dos de las tres opciones. Así, el costo de encontrar el tercero está entre $n-2$ y $n+O(\log n)$.

---

## Ejercicio 7 — Radix sort

**Enunciado.** Radix sort ordena $n$ enteros de $b$ bits en $O(nb/\log n)$ pasos usando dígitos de $\log_2 n$ bits. ¿En qué modelo? ¿Contradice la sección 3?

### El algoritmo y su costo

Se parte cada clave en $\lceil b/\log_2 n\rceil$ dígitos de $d=\lceil\log_2 n\rceil$ bits, cada uno con valor en $[0,2^d)$ y $2^d<2n$. Se ordena por conteo (estable) sucesivamente por cada dígito, del menos al más significativo. Cada pasada cuesta $O(n+2^d)=O(n)$ y hay $\lceil b/d\rceil$ pasadas:
$$O\Big(\frac{b}{\log n}\cdot n\Big)=O\Big(\frac{nb}{\log n}\Big).$$

### Modelo

Es el modelo **word RAM** de la sección 9 de la conferencia 1: celdas de $w$ bits con $w\ge\log_2 n$, operaciones sobre palabras en tiempo 1. Hacen falta extraer un dígito (desplazamiento y máscara) y, sobre todo, **usar el dígito como índice de un arreglo** (acceso directo). Las claves deben caber en $O(1)$ palabras.

### ¿Contradice la sección 3?

**No.** El teorema de la sección 3 es una afirmación sobre *algoritmos de comparaciones*, que solo pueden preguntar $a_i<a_j$. Radix sort no es de ese tipo: usa los valores como direcciones de memoria, igual que el ordenamiento por conteo de la sección 9, y por eso queda fuera del modelo. Es la regla de la conferencia: una cota mínima viene con su modelo pegado.

**¿Cuándo gana?** Radix sort supera a $\lceil\log_2 n!\rceil\approx n\log n$ cuando $b=o(\log^2 n)$. Por ejemplo, si $b=c\log n$ cuesta $O(cn)=O(n)$. Para $b\ge\log^2 n$ deja de ser mejor.

![Radix sort frente a la cota](img/ej7_radix.png)

*Figura.* Para $n=2^{20}$ (dígitos de 20 bits), radix sort gana por debajo de unos 120 bits por clave, bastante más de los 64 de una palabra.

Medido en el código (cada paso es una iteración de un bucle), con salida comprobada contra `sorted`:

| $n$ | $b$ | dígitos | pasos de radix | $\lceil\log_2 n!\rceil$ | $n\,b/\log_2 n$ |
|---|---|---|---|---|---|
| 1000 | 20 | 2 | 6 048 | 8 530 | 2 007 |
| 100 000 | 32 | 2 | 662 144 | 1 516 705 | 192 659 |
| 100 000 | 64 | 4 | 1 324 288 | 1 516 705 | 385 318 |
| 1 000 000 | 40 | 2 | 6 097 152 | 18 488 885 | 2 006 867 |

Los pasos de radix son unas 3 veces $nb/\log_2 n$ (esa es la constante oculta del $O$: $2n+2^d$ por pasada) y quedan por debajo de $\lceil\log_2 n!\rceil$ en todos los casos, sin hacer una sola comparación.

---

## Ejercicio 8 — ¿Un ordenamiento con $n\log_2 n-2n$ comparaciones?

**Enunciado.** Alguien afirma tener un algoritmo de ordenamiento por comparaciones que hace a lo sumo $n\log_2 n-2n$ comparaciones para todo $n$ grande. ¿Puede existir? Justifica con la sección 3.

**No puede existir.**

Por el teorema de la sección 3, todo algoritmo de ordenamiento por comparaciones hace en el peor caso al menos
$$\lceil\log_2 n!\rceil\ \ge\ n\log_2 n-1{,}443\,n\qquad\text{para todo }n\ge1.$$

El algoritmo afirmado haría a lo sumo $n\log_2 n-2n$ comparaciones, y
$$n\log_2 n-2n\ <\ n\log_2 n-1{,}443\,n\ \le\ \lceil\log_2 n!\rceil,$$
porque $2>1{,}443$. Haría entonces menos comparaciones que la cota mínima, **para todo $n\ge1$** (no solo para $n$ grande). Contradicción.

**Lectura con el árbol.** Su árbol de decisión tendría altura $h\le n\log_2 n-2n<\log_2 n!$, luego a lo sumo $2^h<n!$ hojas (lema 1). Por el lema 2 hacen falta $n!$ hojas, así que dos órdenes distintos llegarían a la misma hoja y recibirían la misma salida, mal para uno de los dos.

**Qué tan por debajo queda.** Por Stirling, $\log_2 n!=n\log_2 n-n\log_2 e+O(\log n)$, y la brecha con la afirmación es $\big(2-\log_2 e\big)n+O(\log n)\approx 0{,}557\,n$.

| $n$ | $n\log_2 n-2n$ | $\lceil\log_2 n!\rceil$ | diferencia | diferencia$/n$ |
|---|---|---|---|---|
| 10 | 13 | 22 | 9 | 0,878 |
| 100 | 464 | 525 | 61 | 0,606 |
| 1 000 | 7 966 | 8 530 | 564 | 0,564 |
| 100 000 | 1 460 964 | 1 516 705 | 55 741 | 0,557 |
| 1 000 000 | 17 931 569 | 18 488 885 | 557 316 | 0,557 |
| 10 000 000 | 212 534 967 | 218 108 030 | 5 573 063 | 0,557 |

![Brecha de la afirmación](img/ej8_brecha.png)

**Matiz.** Esto vale solo para algoritmos de comparaciones. Un algoritmo que use los valores como índices (conteo, radix, ejercicio 7) puede hacer 0 comparaciones sin contradecir nada. ∎

---

## Resumen

| Ej. | Resultado | Herramienta |
|---|---|---|
| 1 | máx y mín: $\lceil 3n/2\rceil-2$, óptimo | adversario con potencial N/W/L/B |
| 2 | ordenado: $n-1$ | adversario + intercambio de vecinos |
| 3 | mezclar $m,n$: $\lceil\log\binom{m+n}{m}\rceil$; para $m=1$ es $\lceil\log(n+1)\rceil$ | información (lemas 1 y 2) |
| 4 | mediana de 5: 6 comparaciones (óptimo, verificado) | diseño + descarte de $d$ |
| 5 | distinción: $\Omega(n\log n)$ | hojas "sí" + convexidad |
| 6 | tercer mayor: $n+3\lceil\log n\rceil-5$ (refinado $n+2\lceil\log n\rceil+\lceil\log\lceil\log n\rceil\rceil-4$) | torneo + candidatos |
| 7 | radix: word RAM, no contradice la cota | modelo |
| 8 | $n\log n-2n$ imposible | teorema de la sección 3 |

---

## Apéndice: código de verificación

Es el contenido de `verificacion_c5.py`. La función `min_comparisons` hace una búsqueda exhaustiva sobre todos los algoritmos de comparaciones: representa el estado como el conjunto de permutaciones consistentes con las respuestas, y calcula el menor número de comparaciones en el peor caso con el que se determina el objetivo (máximo y mínimo, "está ordenado", mediana). Es una comprobación para $n$ pequeño, no una demostración.

```python
import math, random
from functools import lru_cache
from itertools import permutations

# =====================================================================
# Utilidad: cota mínima EXACTA para n pequeño, por búsqueda exhaustiva.
# Estado = conjunto de permutaciones consistentes con las respuestas (bitmask).
# can(S, d): ¿se puede determinar goal(p) para todo p en S con d comparaciones?
# =====================================================================
def min_comparisons(n, goal):
    perms = list(permutations(range(n)))
    pair_mask = []
    for i in range(n):
        for j in range(i + 1, n):
            m = 0
            for k, p in enumerate(perms):
                if p[i] < p[j]:
                    m |= 1 << k
            pair_mask.append(m)
    clases = {}
    for k, p in enumerate(perms):
        g = goal(p)
        clases[g] = clases.get(g, 0) | (1 << k)
    cm = list(clases.values())
    full = (1 << len(perms)) - 1

    @lru_cache(maxsize=None)
    def can(S, d):
        if any((S & ~c) == 0 for c in cm):
            return True
        if d == 0:
            return False
        for m in pair_mask:
            A, B = S & m, S & ~m
            if A and B and can(A, d - 1) and can(B, d - 1):
                return True
        return False

    d = 0
    while not can(full, d):
        d += 1
    return d

# ---------------- Ej 1: máximo y mínimo ----------------
def max_min(A):
    cnt, n = 0, len(A)
    if n % 2:
        mx = mn = A[0]; ini = 1
    else:
        cnt += 1
        mn, mx = (A[0], A[1]) if A[0] < A[1] else (A[1], A[0]); ini = 2
    for i in range(ini, n - 1, 2):
        x, y = A[i], A[i + 1]
        cnt += 1
        lo, hi = (x, y) if x < y else (y, x)
        cnt += 1
        if hi > mx: mx = hi
        cnt += 1
        if lo < mn: mn = lo
    return mn, mx, cnt

print("== Ej 1: máximo y mínimo ==")
for n in range(1, 9):
    peor = 0
    for P in permutations(range(n)):
        mn, mx, c = max_min(list(P))
        assert (mn, mx) == (0, n - 1)
        peor = max(peor, c)
    print(f"n={n}: peor caso del algoritmo = {peor}, ceil(3n/2)-2 = {math.ceil(3*n/2)-2}")
for n in range(2, 6):
    r = min_comparisons(n, lambda p, n=n: (p.index(n - 1), p.index(0)))
    print(f"n={n}: mínimo EXACTO sobre todos los algoritmos = {r}, ceil(3n/2)-2 = {math.ceil(3*n/2)-2}")

# ---------------- Ej 2: ¿está ordenado? ----------------
print("\n== Ej 2: ¿está ordenado? ==")
for n in range(2, 7):
    r = min_comparisons(n, lambda p, n=n: all(p[i] < p[i + 1] for i in range(n - 1)))
    print(f"n={n}: mínimo EXACTO = {r}, n-1 = {n-1}")

# ---------------- Ej 3: mezclar m con n ----------------
print("\n== Ej 3: cota de información de mezclar m con n ==")
print(f"{'m':>4} {'n':>5} {'ceil(log2 C(m+n,m))':>20} {'m+n-1 (mezcla)':>15}")
for m, n in [(1, 7), (1, 100), (1, 1000), (2, 100), (5, 100), (10, 100), (100, 100)]:
    print(f"{m:>4} {n:>5} {math.ceil(math.log2(math.comb(m + n, m))):>20} {m + n - 1:>15}")
def insertar(A, x):
    lo, hi, c = 0, len(A), 0
    while lo < hi:
        mid = (lo + hi) // 2
        c += 1
        if x < A[mid]: hi = mid
        else: lo = mid + 1
    return lo, c
ok = True
for n in range(0, 200):
    A = list(range(0, 2 * n, 2))
    peor = max(insertar(A, x)[1] for x in range(-1, 2 * n + 1, 2))
    ok &= (peor == math.ceil(math.log2(n + 1)))
print("búsqueda binaria de inserción: peor caso = ceil(log2(n+1)) para n<200:", ok)

# ---------------- Ej 4: mediana de 5 ----------------
def median5(x):
    cnt = [0]
    def lt(u, v):
        cnt[0] += 1
        return u < v
    a, b = (x[0], x[1]) if lt(x[0], x[1]) else (x[1], x[0])
    c, d = (x[2], x[3]) if lt(x[2], x[3]) else (x[3], x[2])
    if not lt(b, d):
        a, b, c, d = c, d, a, b
    p, q = (c, x[4]) if lt(c, x[4]) else (x[4], c)
    if lt(b, q):
        r = b if lt(p, b) else p
    else:
        r = q if lt(a, q) else a
    return r, cnt[0]
print("\n== Ej 4: mediana de 5 ==")
res = {median5(list(P)) for P in permutations(range(5))}
print("resultados (mediana, comparaciones) sobre las 120 permutaciones:", sorted(res))
print("mínimo EXACTO sobre todos los algoritmos:", min_comparisons(5, lambda p: p.index(2)))

# ---------------- Ej 6: tercer mayor ----------------
def torneo(A):
    cnt = 0
    vencio = {x: [] for x in A}
    jug = list(A)
    while len(jug) > 1:
        ronda = []
        for i in range(0, len(jug) - 1, 2):
            a, b = jug[i], jug[i + 1]
            cnt += 1
            g, p = (a, b) if a > b else (b, a)
            vencio[g].append(p); ronda.append(g)
        if len(jug) % 2: ronda.append(jug[-1])
        jug = ronda
    return jug[0], vencio, cnt

def tercero_simple(A):
    m, vencio, cnt = torneo(A)
    M = vencio[m]
    s = M[0]
    for y in M[1:]:
        cnt += 1
        if y > s: s = y
    C = [y for y in M if y != s] + vencio[s]
    t = C[0]
    for y in C[1:]:
        cnt += 1
        if y > t: t = y
    return t, cnt

def tercero_refinado(A):
    m, vencio, cnt = torneo(A)
    M = vencio[m]
    perdio_ante = {x: [] for x in M}      # knockout dentro de M
    jug = list(M)
    while len(jug) > 1:
        ronda = []
        for i in range(0, len(jug) - 1, 2):
            a, b = jug[i], jug[i + 1]
            cnt += 1
            g, p = (a, b) if a > b else (b, a)
            perdio_ante[g].append(p); ronda.append(g)
        if len(jug) % 2: ronda.append(jug[-1])
        jug = ronda
    s = jug[0]
    C = perdio_ante[s] + vencio[s]
    t = C[0]
    for y in C[1:]:
        cnt += 1
        if y > t: t = y
    return t, cnt

print("\n== Ej 6: tercer mayor ==")
print(f"{'n':>4} {'simple (peor medido)':>21} {'n+3K-5':>7} {'refinado (peor medido)':>23} {'n+2K+ceil(log2 K)-4':>20} {'info ceil(log2 n(n-1)(n-2))':>28}")
random.seed(1)
for n in range(3, 13):
    K = math.ceil(math.log2(n))
    if n <= 8:
        muestras = [list(P) for P in permutations(range(n))]
    else:
        muestras = [random.sample(range(10 * n), n) for _ in range(60000)]
    ps = pr = 0
    for A in muestras:
        t, c1 = tercero_simple(A); assert t == sorted(A)[-3]
        t, c2 = tercero_refinado(A); assert t == sorted(A)[-3]
        ps, pr = max(ps, c1), max(pr, c2)
    kk = math.ceil(math.log2(K)) if K > 1 else 0
    print(f"{n:>4} {ps:>21} {n+3*K-5:>7} {pr:>23} {n+2*K+kk-4:>20} {math.ceil(math.log2(n*(n-1)*(n-2))):>28}")
for n in (64, 1024, 2**16):
    K = math.ceil(math.log2(n))
    print(f"n={n}: n+3K-5={n+3*K-5}, n+2K+ceil(log2 K)-4={n+2*K+math.ceil(math.log2(K))-4}, info={math.ceil(math.log2(n*(n-1)*(n-2)))}")

# ---------------- Ej 7: radix sort ----------------
def radix_sort(A, b):
    n = len(A)
    d = max(1, math.ceil(math.log2(n)))
    base, mask, pasos = 1 << d, (1 << d) - 1, 0
    for shift in range(0, b, d):
        cuenta = [0] * (base + 1)
        for x in A:
            cuenta[((x >> shift) & mask) + 1] += 1; pasos += 1
        for v in range(base):
            cuenta[v + 1] += cuenta[v]; pasos += 1
        salida = [None] * n
        for x in A:
            dig = (x >> shift) & mask
            salida[cuenta[dig]] = x; cuenta[dig] += 1; pasos += 1
        A = salida
    return A, pasos
print("\n== Ej 7: radix sort ==")
random.seed(5)
print(f"{'n':>8} {'b':>4} {'dígitos':>8} {'pasos':>10} {'ceil(log2 n!)':>14} {'n·b/log2 n':>12}")
for n, b in [(1000, 20), (100_000, 32), (100_000, 64), (1_000_000, 40)]:
    A = [random.getrandbits(b) for _ in range(n)]
    R, pasos = radix_sort(A, b)
    assert R == sorted(A)
    d = math.ceil(math.log2(n))
    print(f"{n:>8} {b:>4} {math.ceil(b/d):>8} {pasos:>10,} {math.ceil(math.lgamma(n+1)/math.log(2)):>14,} {n*b/math.log2(n):>12,.0f}")

# ---------------- Ej 8: n log2 n - 2n ----------------
print("\n== Ej 8: la afirmación n·log2 n - 2n ==")
print(f"{'n':>10} {'n log2 n - 2n':>15} {'ceil(log2 n!)':>15} {'diferencia':>12} {'dif/n':>7}")
for n in (10, 100, 1000, 10**4, 10**5, 10**6, 10**7):
    afirm = n * math.log2(n) - 2 * n
    cota = math.ceil(math.lgamma(n + 1) / math.log(2))
    print(f"{n:>10} {afirm:>15,.0f} {cota:>15,} {cota-afirm:>12,.0f} {(cota-afirm)/n:>7.3f}")
```

**Salida obtenida:**

```text
== Ej 1: máximo y mínimo ==
n=1: peor caso del algoritmo = 0, ceil(3n/2)-2 = 0
n=2: peor caso del algoritmo = 1, ceil(3n/2)-2 = 1
n=3: peor caso del algoritmo = 3, ceil(3n/2)-2 = 3
n=4: peor caso del algoritmo = 4, ceil(3n/2)-2 = 4
n=5: peor caso del algoritmo = 6, ceil(3n/2)-2 = 6
n=6: peor caso del algoritmo = 7, ceil(3n/2)-2 = 7
n=7: peor caso del algoritmo = 9, ceil(3n/2)-2 = 9
n=8: peor caso del algoritmo = 10, ceil(3n/2)-2 = 10
n=2: mínimo EXACTO sobre todos los algoritmos = 1, ceil(3n/2)-2 = 1
n=3: mínimo EXACTO sobre todos los algoritmos = 3, ceil(3n/2)-2 = 3
n=4: mínimo EXACTO sobre todos los algoritmos = 4, ceil(3n/2)-2 = 4
n=5: mínimo EXACTO sobre todos los algoritmos = 6, ceil(3n/2)-2 = 6

== Ej 2: ¿está ordenado? ==
n=2: mínimo EXACTO = 1, n-1 = 1
n=3: mínimo EXACTO = 2, n-1 = 2
n=4: mínimo EXACTO = 3, n-1 = 3
n=5: mínimo EXACTO = 4, n-1 = 4
n=6: mínimo EXACTO = 5, n-1 = 5

== Ej 3: cota de información de mezclar m con n ==
   m     n  ceil(log2 C(m+n,m))  m+n-1 (mezcla)
   1     7                    3               7
   1   100                    7             100
   1  1000                   10            1000
   2   100                   13             101
   5   100                   27             104
  10   100                   46             109
 100   100                  196             199
búsqueda binaria de inserción: peor caso = ceil(log2(n+1)) para n<200: True

== Ej 4: mediana de 5 ==
resultados (mediana, comparaciones) sobre las 120 permutaciones: [(2, 6)]
mínimo EXACTO sobre todos los algoritmos: 6

== Ej 6: tercer mayor ==
   n  simple (peor medido)  n+3K-5  refinado (peor medido)  n+2K+ceil(log2 K)-4  info ceil(log2 n(n-1)(n-2))
   3                     3       4                       3                    4                            3
   4                     5       5                       5                    5                            5
   5                     8       9                       8                    9                            6
   6                     9      10                       9                   10                            7
   7                    11      11                      10                   11                            8
   8                    12      12                      11                   12                            9
   9                    15      16                      14                   15                            9
  10                    16      17                      15                   16                           10
  11                    17      18                      16                   17                           10
  12                    18      19                      17                   18                           11
n=64: n+3K-5=77, n+2K+ceil(log2 K)-4=75, info=18
n=1024: n+3K-5=1049, n+2K+ceil(log2 K)-4=1044, info=30
n=65536: n+3K-5=65579, n+2K+ceil(log2 K)-4=65568, info=48

== Ej 7: radix sort ==
       n    b  dígitos      pasos  ceil(log2 n!)   n·b/log2 n
    1000   20        2      6,048          8,530        2,007
  100000   32        2    662,144      1,516,705      192,659
  100000   64        4  1,324,288      1,516,705      385,318
 1000000   40        2  6,097,152     18,488,885    2,006,867

== Ej 8: la afirmación n·log2 n - 2n ==
         n   n log2 n - 2n   ceil(log2 n!)   diferencia   dif/n
        10              13              22            9   0.878
       100             464             525           61   0.606
      1000           7,966           8,530          564   0.564
     10000         112,877         118,459        5,582   0.558
    100000       1,460,964       1,516,705       55,741   0.557
   1000000      17,931,569      18,488,885      557,316   0.557
  10000000     212,534,967     218,108,030    5,573,063   0.557
```
