# Algoritmos aleatorios I: Las Vegas y costo esperado — Soluciones de los ejercicios

Diseño y Análisis de Algoritmos · Ciencia de la Computación · MatCom · 2026

> **Sobre la lectura.** El archivo subido es un `.md` con el LaTeX en texto plano y sin imágenes, así que no hay nada que se pierda al leerlo como texto. Las figuras de la conferencia las genera un `figuras_08.py` que no venía en el archivo; no las vi, pero el texto las describe.
>
> Las demostraciones usan solo lo que da la propia conferencia: el lema de la §4 ($\Pr[z_i,z_j \text{ se comparan}]=2/(j-i+1)$), la fórmula de la §5, la desigualdad de Markov, el teorema de la §10 y la familia de la §11. Todo lo que se puede comprobar con código está comprobado; los archivos están en esta carpeta y se listan al final.
>
> Notación: $H_n=\sum_{k=1}^n 1/k$, $\ln$ es el logaritmo natural, $\log=\log_2$. Los rangos de los elementos van de 1 a $n$ en los ejercicios 1 y 2 (como $z_1<\dots<z_n$) y de 0 a $n-1$ en el 3 (como en la §8).

---

## Ejercicio 1

**Enunciado.** Para $n=3$ elementos distintos, enumera todas las maneras en que quicksort aleatorio puede elegir sus pivotes, con la probabilidad de cada una, y calcula exacto el número esperado de comparaciones. Compáralo con la fórmula de la sección 5.

**Solución.** Sean $z_1<z_2<z_3$. El primer pivote es uno de los tres con probabilidad $1/3$ cada uno, y cuesta $2$ comparaciones.

- **Pivote $z_2$** (prob. $1/3$): quedan $\{z_1\}$ y $\{z_3\}$, de tamaño 1, que no eligen pivote ni comparan. Total: 2 comparaciones.
- **Pivote $z_1$** (prob. $1/3$): queda $\{z_2,z_3\}$ de tamaño 2, que elige pivote $z_2$ o $z_3$ con prob. $1/2$ cada uno y cuesta 1 comparación (el otro queda solo). Total: 3.
- **Pivote $z_3$** (prob. $1/3$): simétrico, con $\{z_1,z_2\}$. Total: 3.

Todas las secuencias de pivotes posibles:

| secuencia de pivotes | probabilidad | comparaciones |
|---|---|---|
| $(z_2)$ | $1/3$ | 2 |
| $(z_1,\,z_2)$ | $1/3\cdot1/2=1/6$ | 3 |
| $(z_1,\,z_3)$ | $1/6$ | 3 |
| $(z_3,\,z_1)$ | $1/6$ | 3 |
| $(z_3,\,z_2)$ | $1/6$ | 3 |

Las probabilidades suman $\tfrac13+4\cdot\tfrac16=1$. El valor esperado es

$$\mathbb E[C]=\tfrac13\cdot2+4\cdot\tfrac16\cdot3=\tfrac23+2=\boxed{\tfrac83}.$$

**Fórmula de la §5:** $2(n+1)H_n-4n$ con $n=3$ y $H_3=1+\tfrac12+\tfrac13=\tfrac{11}{6}$ da $2\cdot4\cdot\tfrac{11}6-12=\tfrac{44}{3}-\tfrac{36}{3}=\tfrac83$. ✓

**Por indicadoras** (el método de la §4): $\Pr[z_1,z_2\text{ se comparan}]=\tfrac22=1$, $\Pr[z_2,z_3]=1$ y $\Pr[z_1,z_3]=\tfrac23$ (se comparan salvo que $z_2$ sea el primer pivote, con prob. $1/3$). Suma: $1+1+\tfrac23=\tfrac83$, que coincide con la enumeración.

**Comprobación** (`ej01_02.py`): el programa enumera automáticamente las secuencias de pivotes (las 5 de la tabla), y además comprueba, con aritmética exacta de fracciones, que la recurrencia $E(n)=(n-1)+\frac1n\sum_{r=0}^{n-1}\big(E(r)+E(n-1-r)\big)$ da exactamente $2(n+1)H_n-4n$ para $n=1,\dots,40$. ∎

---

## Ejercicio 2

**Enunciado.** Sea $P_k$ el número de comparaciones en que participa el elemento de rango $k$ (como pivote o como comparado) en quicksort aleatorio sobre $n$ elementos distintos. Calcula $\mathbb E[P_k]$ en forma cerrada con números armónicos. ¿Qué rango participa en más comparaciones esperadas, y en cuál menos? Comprueba que $\sum_k\mathbb E[P_k]$ es el doble de la fórmula de la sección 5, y explica por qué el doble.

### Forma cerrada

Sea $X_{kj}=1$ si $z_k$ y $z_j$ se comparan alguna vez. Cada par se compara a lo sumo una vez, así que $P_k=\sum_{j\ne k}X_{kj}$. Por linealidad y por el lema de la §4,

$$\mathbb E[P_k]=\sum_{j\ne k}\Pr[z_k,z_j\text{ se comparan}]=\sum_{j<k}\frac{2}{k-j+1}+\sum_{j>k}\frac{2}{j-k+1}.$$

Con $d=|j-k|$: la primera suma recorre $d=1,\dots,k-1$ y vale $2\sum_{d=1}^{k-1}\frac1{d+1}=2(H_k-1)$. La segunda recorre $d=1,\dots,n-k$ y vale $2(H_{n-k+1}-1)$. Por tanto

$$\boxed{\mathbb E[P_k]=2\big(H_k+H_{n+1-k}\big)-4,\qquad k=1,\dots,n.}$$

(Para $n=1$ da $0$, como debe ser.)

### Qué rango participa en más y en menos

Sea $g(k)=H_k+H_{n+1-k}$. Entonces

$$g(k+1)-g(k)=\frac1{k+1}-\frac1{n+1-k},$$

que es $>0$ si $k+1<n+1-k$, es decir $k<n/2$; es $=0$ si $k=n/2$; y es $<0$ si $k>n/2$. Luego $g$ crece hasta la mitad y decrece después:

- **Más comparaciones:** el rango del **medio**, $k=\lceil n/2\rceil$ (y también $\lfloor n/2\rfloor+1$ si $n$ es par, que empata). Para $n$ impar, $k=\frac{n+1}2$ y $\mathbb E[P_k]=4H_{(n+1)/2}-4\approx 4\ln n-\ldots$
- **Menos comparaciones:** los **extremos**, $k=1$ y $k=n$, con $\mathbb E[P_1]=\mathbb E[P_n]=2H_n-2\approx 2\ln n$.

Intuición: $\mathbb E[P_k]$ suma $2/(d+1)$ sobre las distancias $d$ a los demás elementos, y los términos con $d$ pequeño son los que más pesan. Un elemento central tiene vecinos cercanos a **ambos** lados (distancias $1,1,2,2,\dots$), mientras que un extremo los tiene solo de un lado ($1,2,3,\dots$), así que el central acumula más. Valores calculados (`ej01_02.py`, aritmética exacta):

| $n$ | rango más comparado | $\mathbb E[P_k]$ máx. | extremos $2H_n-2$ |
|---|---|---|---|
| 3 | $k=2$ | 2.000 | 1.667 |
| 10 | $k=5,6$ | 5.467 | 3.858 |
| 50 | $k=25,26$ | 11.341 | 6.998 |
| 51 | $k=26$ | 11.418 | 7.038 |

### La suma es el doble

Usando $\sum_{k=1}^nH_k=\sum_{i=1}^n\frac{n-i+1}{i}=(n+1)H_n-n$ (cada $1/i$ aparece en $H_k$ para $k=i,\dots,n$), y que $k\mapsto n+1-k$ es una permutación de $1..n$:

$$\sum_{k=1}^n\mathbb E[P_k]=2\Big(\sum_kH_k+\sum_kH_{n+1-k}\Big)-4n=4\big[(n+1)H_n-n\big]-4n=4(n+1)H_n-8n=2\big[2(n+1)H_n-4n\big].$$

**Por qué el doble.** Cada comparación involucra exactamente a **dos** elementos distintos (el pivote y el comparado), así que se cuenta una vez en $P$ de cada uno. Por tanto $\sum_kP_k=2C$ en **cada** corrida, no solo en esperanza; tomando esperanza, $\sum_k\mathbb E[P_k]=2\,\mathbb E[C]$. ∎

**Comprobación por simulación** ($n=20$, 60 000 corridas con el quicksort de la conferencia, contando las participaciones de cada elemento): la mayor diferencia con la fórmula es $0.043$, y $\sum_k$ simulado $=142.3$ frente a $2\cdot\mathbb E[C]=142.2$.

![Comparaciones esperadas por rango](img/ej02_rangos.png)

---

## Ejercicio 3 ★

**Enunciado.** Demuestra que quickselect hace a lo sumo $4n$ comparaciones esperadas para todo $k$. Sugerencia: escribe una recurrencia para $T(n)$, el máximo sobre $k$ de la esperanza, acotando el lado por el que se sigue por el mayor de los dos, y demuestra $T(n)\le4n$ por sustitución, sin ignorar pisos ni techos.

Elementos distintos, rangos $0,\dots,n-1$ (como en la §9).

### Recurrencia

Sea $E_k(n)$ el número esperado de comparaciones de quickselect para un arreglo de $n$ elementos y rango $k$, y $T(n)=\max_{0\le k<n}E_k(n)$, con $T(0)=0$ (y $T(1)=0$).

El pivote tiene rango $r$ uniforme en $\{0,\dots,n-1\}$ y cuesta $n-1$ comparaciones. Según $r$:

- $r=k$: termina, no hay más trabajo.
- $r>k$: sigue con los $r$ menores, buscando el mismo $k$.
- $r<k$: sigue con los $n-1-r$ mayores, buscando $k-r-1$.

En todos los casos el tamaño del arreglo en que se sigue, $s_r$, cumple $s_r\le\max(r,\,n-1-r)$ (vale 0 si $r=k$). Entonces

$$E_k(n)\ \le\ (n-1)+\frac1n\sum_{r=0}^{n-1}T(s_r).$$

### Demostración por sustitución (inducción fuerte)

**Hipótesis:** $T(s)\le4s$ para todo $0\le s<n$. Como $s_r\le n-1<n$, la hipótesis da $T(s_r)\le4s_r\le4\max(r,n-1-r)$. Sea $S(n)=\sum_{r=0}^{n-1}\max(r,n-1-r)$, que se calcula **exacto**, sin pisos ni techos:

- $n=2q$ par: los valores $\max(r,n-1-r)$ son $q,q+1,\dots,2q-1$, **cada uno dos veces**: $S=2\sum_{s=q}^{2q-1}s=q(3q-1)=\dfrac{3n^2-2n}{4}$.
- $n=2q+1$ impar: el valor $q$ aparece **una** vez ($r=q$) y los valores $q+1,\dots,2q$ dos veces: $S=q+q(3q+1)=3q^2+2q=\dfrac{3n^2-2n-1}{4}$.

En ambos casos $S(n)\le\dfrac{3n^2-2n}{4}$. Entonces, para todo $k$,

$$E_k(n)\le n-1+\frac4n\cdot\frac{3n^2-2n}{4}=n-1+3n-2=4n-3\le4n.$$

Como vale para todo $k$, $T(n)\le4n-3\le4n$. El caso base ($T(0)=0\le0$) está incluido en la hipótesis. ∎

### Comprobaciones

- Las dos fórmulas exactas de $S(n)$ se comprobaron para todo $n<300$ (`ej03.py`).
- **Cálculo exacto de $E_k(n)$** para todo $n\le2000$ y todo $k$, con la recurrencia $E_k(n)=(n-1)+\frac1n\Big[\sum_{r>k}E_k(r)+\sum_{r<k}E_{k-r-1}(n-1-r)\Big]$ (sumas acumuladas, $O(N^2)$ en total). Se validó contra simulación del quickselect de la conferencia ($n=60$, 60 000 corridas: $110.58\pm0.16$ simulado frente a $110.64$ exacto para $k=0$; $175.43\pm0.22$ frente a $175.47$ para $k=30$).
- Resultado: $T(n)\le4n-3$ para **todo** $n=1,\dots,2000$ (ver abajo). El máximo se alcanza en la **mediana** (para $n=1000$, en $k=499$).

| $n$ | $T(n)$ | $T(n)/n$ | $4n-3$ | $E_0(n)/n$ (mínimo) |
|---|---|---|---|---|
| 10 | 19.27 | 1.927 | 37 | 1.414 |
| 100 | 306.94 | 3.069 | 397 | 1.896 |
| 1 000 | 3 336.33 | 3.336 | 3 997 | 1.985 |
| 2 000 | 6 717.09 | 3.359 | 7 997 | 1.992 |

La conferencia midió $3{,}29$ comparaciones por elemento en la mediana ($n=1000$, 200 corridas); el valor exacto es $3{,}336$. El límite de $T(n)/n$ es $2+2\ln2\approx3{,}386$ (valor conocido de la literatura, no demostrado aquí; los datos se acercan a él por abajo).

### Observación

La cota $4n$ es exactamente la que produce **la recurrencia**: la recurrencia con igualdad, $R(n)=n-1+\frac1n\sum_rR(\max(r,n-1-r))$, vale $1543.2\approx3.87\,n$ en $n=399$ y crece como $4n$. La cota no es el valor real ($\approx3{,}39n$) porque la recurrencia reemplaza el lado por el que se sigue por **el mayor de los dos**, y el algoritmo no siempre sigue por el mayor. Frente al $8n$ de la §9, la cuenta por recurrencia gana un factor 2 porque promedia exactamente sobre todos los pivotes en cada vuelta, en lugar de usar fases y distinguir pivotes centrales de los que no lo son.

(Con elementos repetidos, la partición en tres partes solo achica más los lados, como dice la §9.)

![Quickselect: esperanza exacta frente a las cotas](img/ej03_quickselect.png)

---

## Ejercicio 4

**Enunciado.** Si en la familia de la sección 11 se permite $a=0$, ¿sigue siendo universal? Da valores de $p$, $m$, $x$ e $y$ que respondan, y demuestra que de todos modos la probabilidad de colisión de cualquier par es a lo sumo $1/m+1/p$.

### Respuesta: no es universal

Sea la familia $h_{a,b}(x)=((ax+b)\bmod p)\bmod m$ con $a,b\in\{0,\dots,p-1\}$ (los $p^2$ pares con $a$ y $b$ uniformes).

**Contraejemplo:** $p=5$, $m=2$, $x=0$, $y=1$. Enumerando las 25 funciones:

- con $a=0$ (5 funciones): $h(0)=h(1)=b\bmod2$, chocan las 5;
- con $a\neq0$ (20 funciones): por la biyección $(a,b)\mapsto(r,s)$ de la §11, chocan los pares $(r,s)$, $r\ne s$, con $r\equiv s\pmod 2$ en $\{0,..,4\}$: las clases $\{0,2,4\}$ y $\{1,3\}$ dan $3\cdot2+2\cdot1=8$ pares ordenados de 20, es decir, 8 funciones.

Total: $5+8=13$ de 25, $\Pr[h(0)=h(1)]=\tfrac{13}{25}=0{,}52>\tfrac12=\tfrac1m$. Si se pregunta por otro par $x\neq y$ en $\{0,..,4\}$, da lo mismo: la probabilidad **no depende del par** (se verificó enumerando todos).

### Cota $1/m+1/p$

Condicionando en $a$ (uniforme en $\{0,\dots,p-1\}$):

$$\Pr[h(x)=h(y)]=\underbrace{\tfrac1p\cdot1}_{a=0}+\tfrac{p-1}{p}\,\Pr[h(x)=h(y)\mid a\ne0]\ \le\ \frac1p+\frac{p-1}{p}\cdot\frac1m\ \le\ \frac1m+\frac1p.$$

Con $a=0$, $h(x)=h(y)=b\bmod p\bmod m$ para **toda** pareja, así que el aporte es exactamente $1\cdot\Pr[a=0]=1/p$. Con $a\ne0$, elegir $(a,b)$ uniforme es elegir la familia original de la §11, que es universal (teorema de la §11): la probabilidad es $\le1/m$. $\square$

### Qué tan lejos queda de la universalidad (resultado más fino)

Con $p=mt+s$ y $0\le s<m$ (es decir $s=p\bmod m$), las clases de $\{0,\dots,p-1\}$ módulo $m$ son $s$ de tamaño $t+1$ y $m-s$ de tamaño $t$, y la fracción de pares $(r,s')$, $r\neq s'$, que chocan es

$$q=\frac{\sum_cn_c(n_c-1)}{p(p-1)}=\frac{t\,(p-m+s)}{p(p-1)}.$$

Entonces $\Pr=\frac1p+\frac{p-1}{p}q=\frac1p+\frac{t(p-m+s)}{p^2}$, y como $mt=p-s$,

$$m\,p^2\Pr=mp+(p-s)(p-m+s)=p^2+s(m-s)\quad\Longrightarrow\quad\boxed{\Pr[h(x)=h(y)]=\frac1m+\frac{s(m-s)}{m\,p^2},\quad s=p\bmod m.}$$

Como $p$ es primo y $2\le m<p$, $m\nmid p$, o sea $1\le s\le m-1$, y el exceso $\frac{s(m-s)}{mp^2}$ es **estrictamente positivo**: con $a=0$ permitido **nunca** es universal. El exceso es pequeño: $s(m-s)\le m^2/4$, así que $\le\frac{m}{4p^2}<\frac1{4p}$, consistente con la cota $1/m+1/p$.

**Comprobación** (`ej04_05.py`, enumeración exacta con fracciones): la fórmula coincide con la enumeración para todo primo $p<40$ y todo $m$ entre 2 y $p-1$, y ninguno de los 406 pares $(p,m)$ con $p<60$ es universal. Ejemplos: $(p,m)=(5,2)\to0{,}52$ frente a $0{,}50$; $(5,3)\to0{,}36$ frente a $0{,}333$; $(7,2)\to0{,}5102$; $(13,5)\to0{,}2071$ frente a $0{,}2$. ∎

---

## Ejercicio 5

**Enunciado.** Quita el término $b$: $h_a(x)=(ax\bmod p)\bmod m$, con $a$ entre 1 y $p-1$. Para $p\in\{5,7,11,13\}$ y todo $m$ entre 2 y $p-1$, enumera la probabilidad de colisión de cada par de claves de $\{0,\dots,p-1\}$. ¿Es universal? Si no, da el par y los valores que lo muestran, y busca la mayor razón entre la probabilidad de colisión y $1/m$ en lo que enumeraste.

### Respuesta: no es universal

Se enumeraron los $28$ pares $(p,m)$ con $p\in\{5,7,11,13\}$ y $2\le m\le p-1$, y para cada uno las probabilidades de colisión de todos los pares $x<y$ (fracciones exactas, `ej04_05.py`). En **20 de los 28** casos algún par pasa de $1/m$; solo se cumple $\Pr\le1/m$ para todos los pares en $(5,2),(5,4),(7,3),(7,6),(11,5),(11,10),(13,6),(13,12)$, es decir (en lo enumerado) $m=(p-1)/2$ y $m=p-1$. Como una familia es universal solo si se cumple para **todo** par, la familia no es universal en general.

**Ejemplo pequeño:** $p=5$, $m=3$, par $(x,y)=(1,4)$. Con $a=1,2,3,4$:

| $a$ | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| $h_a(1)=(a\bmod5)\bmod3$ | 1 | 2 | 0 | 1 |
| $h_a(4)=(4a\bmod5)\bmod3$ | 1 | 0 | 2 | 1 |

Chocan en $a=1$ y $a=4$: $\Pr=\tfrac24=\tfrac12>\tfrac13=\tfrac1m$ (razón $1{,}5$).

### La mayor razón enumerada

| $p$ | $m$ | par | $\Pr$ de colisión | $1/m$ | razón $=\Pr\cdot m$ |
|---|---|---|---|---|---|
| 5 | 3 | $(1,4)$ | $1/2$ | $0{,}333$ | $1{,}500$ |
| 7 | 5 | $(1,6)$ | $1/3$ | $0{,}200$ | $1{,}667$ |
| 11 | 9 | $(1,10)$ | $1/5$ | $0{,}111$ | $1{,}800$ |
| 13 | 11 | $(1,12)$ | $1/6$ | $0{,}091$ | **$1{,}833$** |

**La mayor razón en todo lo enumerado es $11/6\approx1{,}833$**, con $p=13$, $m=11$, par $(1,12)$. En todos los casos la razón máxima se da con $m=p-2$ y un par $(x,-x)$, y vale $2(p-2)/(p-1)$.

### Demostración del patrón general ($m=p-2$, par $(x,\,p-x)$)

Sea $x\ne0$ y $y=p-x$. Cuando $a$ recorre $1,\dots,p-1$, $r=ax\bmod p$ recorre $1,\dots,p-1$ (biyección, porque $x$ es invertible), y $ay\bmod p=p-r$. Con $m=p-2\ge3$ y $p$ impar:

- $r=1$: $s=p-1=m+1$, y $1\bmod m=1=s\bmod m$: **chocan**. Igual en $r=p-1$ ($s=1$).
- $r=2$ y $r=p-2$: $\{r,s\}=\{2,p-2\}$, con $(p-2)\bmod m=0\ne2$: no chocan.
- $3\le r\le p-3$: $r$ y $s=p-r$ están en $[3,p-3]\subset[0,m-1]$, así que chocan solo si $r=s$, es decir $r=p/2$, imposible.

Hay exactamente 2 colisiones de $p-1$:

$$\Pr=\frac2{p-1}=\frac1m\cdot\frac{2(p-2)}{p-1}>\frac1m\quad(p\ge5).$$

**Comprobado** para $p=5,7,11,13,17,19,23$. Y un barrido más amplio ($p$ primo hasta 41, todos los $m$ y todos los pares) da la razón máxima $2(p-2)/(p-1)$ en cada $p$ (por ejemplo $1{,}95$ en $p=41$); crece hacia $2$. Eso es una observación sobre lo enumerado: no demuestro que $2$ sea el supremo para todo $p$.

### Los pares con el 0 nunca violan

Para $x=0$: $h_a(0)=0$ siempre, y $h_a(y)=0$ si y solo si $ay\bmod p$ es un múltiplo de $m$ en $\{1,\dots,p-1\}$. Hay $\lfloor(p-1)/m\rfloor$ de esos valores y $ay\bmod p$ recorre todos de forma biyectiva, así que $\Pr=\frac{\lfloor(p-1)/m\rfloor}{p-1}\le\frac1m$. Es decir, los pares con $0$ no son el problema: lo son pares como $(x,-x)$, que sin $b$ quedan atados de forma rígida ($s=-r$ módulo $p$) y chocan demasiado. El término $b$ rompe esa rigidez en la demostración de la §11, donde hace que $(a,b)\mapsto(r,s)$ sea una biyección.

![Familia sin el término b](img/ej05_sin_b.png)

*Izquierda: $\Pr\cdot m$ para $p=13$, $m=11$: todos los pares $(x,p-x)$ valen $1{,}8$ (rojo); el resto queda bajo 1. Derecha: la razón máxima por $p$ sigue la curva $2(p-2)/(p-1)$.*

---

## Ejercicio 6

**Enunciado.** Con el pivote en la posición del medio del subarreglo (`A[len(A) // 2]`) y la partición del código de la sección 2, que conserva el orden relativo, construye para cada $n$ una permutación de $\{0,\dots,n-1\}$ con la que quicksort hace $n(n-1)/2$ comparaciones. Comprueba tu construcción con código para $n$ hasta 1 000.

### Idea

Para llegar a $(n-1)+(n-2)+\dots+1$ hay que lograr que **cada pivote sea el mínimo** del subarreglo (así "menores" queda vacío y "mayores" tiene todos los demás). Como la partición conserva el orden relativo, el subarreglo siguiente es la lista actual sin el pivote. Se construye **al revés**.

### Construcción

$$L_1=[n-1],\qquad L_m=L_{m-1}\text{ con el valor }n-m\text{ insertado en la posición }\lfloor m/2\rfloor\quad(m=2,\dots,n).$$

La permutación es $L_n$. En código: `L=[n-1]; for m in range(2,n+1): L.insert(m//2, n-m)`.

Ejemplos: $n=5$: $[4,2,0,1,3]$. $n=12$: $[11,9,7,5,3,1,0,2,4,6,8,10]$.

### Demostración

**Afirmación.** Quicksort con pivote `A[len(A)//2]` sobre $L_m$ hace exactamente $m(m-1)/2$ comparaciones. Inducción en $m$.

- $m=1$: no hace nada, $0=1\cdot0/2$ comparaciones.
- $m\ge2$: $L_m$ se obtuvo insertando $n-m$ en el índice $\lfloor m/2\rfloor$ (válido: $\lfloor m/2\rfloor\le m-1$ para $m\ge1$, y para $m=2$ es el final). El pivote es `L_m[m//2]`$=n-m$. Los elementos de $L_{m-1}$ son $n-m+1,\dots,n-1$, todos **mayores**, así que $n-m$ es el mínimo: `menores` $=[\,]$, `iguales` $=[n-m]$, y `mayores` es $L_m$ sin esa posición, o sea $L_{m-1}$, **con el orden relativo conservado**. Esta partición cuesta $m-1$ comparaciones; por hipótesis, ordenar $L_{m-1}$ cuesta $\frac{(m-1)(m-2)}2$. Total: $(m-1)+\frac{(m-1)(m-2)}2=\frac{m(m-1)}2$. $\square$

Es una permutación de $\{0,\dots,n-1\}$ porque inserta los valores $n-1$ (al inicio) y luego $n-2,n-3,\dots,0$, uno cada vez.

### Comprobación

`ej06.py` construye $L_n$ y ejecuta el `quicksort` de la conferencia con `A[len(A)//2]` para **todo $n=1,\dots,1000$**: en todos los casos `comparaciones == n(n-1)//2` (8.4 s en total). Además, para $n=12$ verificó que cada pivote es el mínimo de su subarreglo, y para $n=1000$:

| entrada | comparaciones |
|---|---|
| la permutación construida | **499 500** $=n(n-1)/2$ |
| ya ordenada | 7 987 |
| permutación al azar (media de 20) | 11 034 |

Nótese que la entrada **ordenada** es excelente para esta regla (el del medio es la mediana): la entrada mala hay que fabricarla conociendo la regla, que es lo que dice la §2 ("quien conoce la regla fabrica la entrada"). ∎

---

## Ejercicio 7

**Enunciado.** Un algoritmo Las Vegas tiene tiempo esperado a lo sumo $T$ para toda entrada. Usando Markov, construye un algoritmo que siempre termina en tiempo $2T$ y responde bien con probabilidad al menos $1/2$ (y si no, dice "no sé"). Después, repitiendo con monedas nuevas, uno que termina en tiempo $2kT$ y responde con probabilidad al menos $1-2^{-k}$. ¿Qué tienen que cumplir las repeticiones para que la cuenta valga?

### Primera parte: $A_1$

Sea $A$ el algoritmo Las Vegas y $X$ su tiempo en una entrada fija ($\mathbb E[X]\le T$).

**$A_1$:** simular $A$ contando los pasos; si termina en a lo sumo $2T$ pasos, devolver su respuesta; si no, **abortar** y devolver "no sé".

- **Tiempo:** nunca pasa de $2T$ pasos (cuenta de pasos en el modelo; contar cuesta una constante por paso).
- **Correctitud:** cuando responde, es la respuesta de $A$, que siempre es correcta.
- **Probabilidad de decir "no sé":** es $\Pr[X>2T]\le\Pr[X\ge2T]$. Si $\mathbb E[X]>0$, como $2T\ge2\,\mathbb E[X]$, Markov (con $t=2$) da $\Pr[X\ge2T]\le\Pr[X\ge2\,\mathbb E[X]]\le\tfrac12$; si $\mathbb E[X]=0$, $X=0$ casi seguro y no aborta nunca. Por tanto $\Pr[\text{responde}]\ge\tfrac12$. $\square$

### Segunda parte: $A_k$

**$A_k$:** repetir $A_1$ hasta $k$ veces; devolver la primera respuesta distinta de "no sé" y, si todas las veces dicen "no sé", devolver "no sé".

- **Tiempo:** a lo sumo $k\cdot2T=2kT$.
- **Probabilidad de fallar:** $\Pr[\text{todas fallan}]=\prod_{i=1}^k\Pr[\text{la repetición }i\text{ falla}]\le2^{-k}$, así que responde con probabilidad $\ge1-2^{-k}$. Cuando responde, es correcta.
- **Tiempo esperado** si se corta al primer éxito: $\le2T\sum_{i\ge0}2^{-i}=4T$.

### Qué tienen que cumplir las repeticiones

1. **Monedas nuevas e independientes** en cada repetición. Si no (por ejemplo, la misma semilla), la repetición $i$ repite exactamente a la primera y la probabilidad de fallar sigue siendo $1/2$, no $2^{-k}$. La independencia es lo que permite **multiplicar** las probabilidades.
2. **La misma entrada** en todas: el algoritmo no debe modificarla (o hay que restaurarla), y la cota $\mathbb E[X]\le T$ debe valer para esa entrada en cada repetición. Con una entrada que un adversario pueda cambiar mirando los intentos anteriores, la cuenta ya no vale (ver ejercicio 10).
3. Que cada repetición parta de cero (sin estado de la anterior) y que se conozca una cota $T$.

### Comprobaciones (`ej07.py`)

**Quicksort real** ($n=200$, $T=\mathbb E[C]=1563.0$, 6 000 corridas por fila; cuando responde, siempre es igual a `sorted`):

| tope | $\Pr[\text{"no sé"}]$ medido | cota de Markov $1/t$ |
|---|---|---|
| $1{,}0\,T$ | 0.443 | 1 |
| $1{,}1\,T$ | 0.115 | 0.909 |
| $1{,}2\,T$ | 0.022 | 0.833 |
| $1{,}5\,T$ | 0.000 | 0.667 |
| $2\,T$ | 0.000 | 0.500 |

La cota es holgada para quicksort, porque su cola es delgada (como decía la §7).

**Algoritmo sintético con Markov casi ajustado.** Un Las Vegas que tarda 1 paso con prob. $1-p$ y $2T_0+1$ pasos con prob. $p=\frac{T_0-1}{2T_0}$ ($T_0=100$) tiene $\mathbb E[X]=100$ y $\Pr[X>2T_0]=0{,}495$, casi el $1/2$ que permite Markov. Con $k$ repeticiones independientes:

| $k$ | 1 | 2 | 3 | 4 | 5 | 8 |
|---|---|---|---|---|---|---|
| $\Pr[\text{todas dicen «no sé»}]$ medido | 0.4954 | 0.2466 | 0.1222 | 0.0610 | 0.0292 | 0.00388 |
| cota $2^{-k}$ | 0.5 | 0.25 | 0.125 | 0.0625 | 0.03125 | 0.00391 |

![Amplificación por repetición](img/ej07_repeticion.png) ∎

---

## Ejercicio 8

**Enunciado.** Un servidor reparte peticiones entre $n$ réplicas eligiendo una al azar para cada petición, y se quiere saber cuántas peticiones hacen falta en promedio hasta que cada réplica recibió al menos una. Modela el problema con variables aleatorias (sugerencia: cuántas peticiones hacen falta para pasar de $i$ réplicas vistas a $i+1$), calcula la esperanza exacta en función de $n$ y compárala con una simulación para $n=50$.

### Modelo

Cada petición elige una réplica uniforme e independiente de las demás. Sea $X$ el número de peticiones hasta que las $n$ réplicas recibieron al menos una, y para $i=0,\dots,n-1$ sea $X_i$ el número de peticiones **mientras hay exactamente $i$ réplicas vistas**, hasta que aparece la $(i+1)$-ésima. Cada petición cae en exactamente una fase, así que

$$X=\sum_{i=0}^{n-1}X_i.$$

Con $i$ réplicas vistas, una petición es "nueva" con probabilidad $p_i=\frac{n-i}{n}$, independiente de las anteriores. Luego $X_i$ es geométrica: $\Pr[X_i=t]=(1-p_i)^{t-1}p_i$, con

$$\mathbb E[X_i]=\sum_{t\ge1}t(1-p_i)^{t-1}p_i=\frac1{p_i}=\frac{n}{n-i}.$$

### Esperanza exacta

Por linealidad (no hace falta independencia):

$$\mathbb E[X]=\sum_{i=0}^{n-1}\frac n{n-i}=n\sum_{k=1}^n\frac1k=\boxed{n\,H_n}\ \approx\ n\ln n+\gamma n+\tfrac12.$$

Para $n=50$: $H_{50}=4.499205\dots$, y $\mathbb E[X]=50H_{50}=\mathbf{224.96}$. La aproximación $n\ln n+\gamma n+\frac12=224.962$.

En este caso las $X_i$ sí son independientes (sin memoria: lo que pasa después de ver la réplica $i+1$ no depende de cómo se llegó a ella), y eso da la varianza $\operatorname{Var}[X]=\sum_i\frac{1-p_i}{p_i^2}=n^2H_n^{(2)}-nH_n$, con $H_n^{(2)}=\sum1/k^2$: para $n=50$, $3837.9$, desviación $61.95$.

### Simulación (`ej08.py`)

200 000 corridas con $n=50$: **media $224.84\pm0.14$**, desviación $61.87$. La media coincide con $nH_n=224.96$ (a menos de un error estándar) y la desviación con la teórica $61.95$. Para otros $n$:

| $n$ | 5 | 10 | 20 | 50 | 100 |
|---|---|---|---|---|---|
| simulación | 11.402 | 29.306 | 72.066 | 224.852 | 519.301 |
| $nH_n$ | 11.417 | 29.290 | 71.955 | 224.960 | 518.738 |

![Peticiones hasta ver las 50 réplicas](img/ej08_replicas.png)

Es el problema del coleccionista de cupones. La última réplica domina: $\mathbb E[X_{49}]=50$ de las $\approx225$ peticiones, y el último cuarto de réplicas cuesta más que todas las anteriores juntas. ∎

---

## Ejercicio 9

**Enunciado.** Inserta $n$ claves en $n$ cubetas eligiendo la cubeta de cada una uniforme e independiente, y mide la lista más larga para $n=10^3,10^4,10^5,10^6$, con 20 repeticiones cada una. Compárala con $\ln n/\ln\ln n$. ¿Crece igual? ¿La constante se estabiliza en esos tamaños? ¿Por qué el teorema de la sección 10 no dice nada sobre esta cantidad?

### Medición (`ej09.py`; 20 repeticiones por $n$; `numpy.bincount`)

| $n$ | mín | media | máx | $\ln n/\ln\ln n$ | media / ref. |
|---|---|---|---|---|---|
| $10^3$ | 5 | 5.25 | 6 | 3.574 | 1.469 |
| $10^4$ | 6 | 6.35 | 7 | 4.148 | 1.531 |
| $10^5$ | 7 | 7.90 | 10 | 4.712 | 1.677 |
| $10^6$ | 8 | 9.00 | 11 | 5.261 | 1.711 |

(Como comprobación del modelo: la fracción de cubetas con carga $0,1,2,3,\dots$ para $n=10^6$ fue $0.3676, 0.3682, 0.1842, 0.0610,\dots$ frente a Poisson(1): $0.3679, 0.3679, 0.1839, 0.0613,\dots$)

### ¿Crece igual? ¿Se estabiliza la constante?

- **La forma sí:** la lista más larga crece muy despacio con $n$ (de 5 a 9 al multiplicar $n$ por 1 000), como una función como $\ln n/\ln\ln n$ (que va de 3.6 a 5.3).
- **La constante no se estabiliza, y no vale 1:** el cociente medido/referencia **sube** en estos tamaños: $1.47,\ 1.53,\ 1.68,\ 1.71$. El teorema clásico dice que la carga máxima es $(1+o(1))\,\ln n/\ln\ln n$, pero el $o(1)$ es del orden de $\ln\ln\ln n/\ln\ln n$, que casi no baja.
- Una referencia mejor es resolver $x!=n$ (porque la probabilidad de que una cubeta tenga $\ge k$ claves es $\approx1/k!$, y se busca $k$ con $n/k!\approx1$): da $6.2,\ 7.3,\ 8.4,\ 9.5$, bastante más cerca de lo medido ($5.3,\ 6.4,\ 7.9,\ 9.0$). Su cociente con $\ln n/\ln\ln n$ sube de $1.73$ ($n=10^3$) a $1.80$, **alcanza su máximo $\approx1.80$ cerca de $n\approx10^{8}$ y solo entonces empieza a bajar**, hasta $1.65$ en $n=10^{100}$. O sea, el cociente "se acerca a 1" solo a escalas astronómicas; en los tamaños medidos es $1.5$–$1.7$ y aumenta.

![Carga máxima frente a ln n / ln ln n](img/ej09_carga_maxima.png)

### Por qué el teorema de la §10 no dice nada sobre la lista más larga

1. **Habla de otra cantidad.** El teorema acota el largo esperado de la lista de **una** clave fija $x$ (a lo sumo $1+(n-1)/m$). La lista más larga es el **máximo** de $n$ largos, y la esperanza de un máximo no es el máximo de las esperanzas: $n$ variables con media $\approx1$ pueden tener un máximo mucho mayor.
2. **La universalidad solo controla pares.** Su hipótesis, $\Pr[h(x)=h(y)]\le1/m$, es una condición sobre **cada par**. Para acotar la cola de una carga ($\Pr[\text{carga}\ge k]\approx1/k!$) hace falta control sobre $k$ claves a la vez, y eso no lo da. Lo que sí se obtiene de la universalidad sola es lo que hace la §11: $\mathbb E[L]\le\sqrt n+\tfrac12$, mucho más grande que $\ln n/\ln\ln n$.
3. En el modelo ideal de este ejercicio (cada clave en una cubeta uniforme e independiente) la carga de una cubeta es $\mathrm{Bin}(n,1/n)\approx\mathrm{Poisson}(1)$, que decae como $1/k!$, y de ahí el $\ln n/\ln\ln n$: es un modelo **más exigente** que la universalidad. ∎

---

## Ejercicio 10

**Enunciado.** Supón que el adversario ve los bits aleatorios de quicksort antes de elegir la entrada. ¿Qué queda de la garantía de la sección 5? Responde construyendo, a partir de una sucesión fija de monedas, la entrada que el adversario elegiría. ¿Es mejor un quicksort que baraja la entrada con `random.seed(0)` escrito en el código, antes de ordenarla con el primer elemento como pivote?

### Qué queda de la garantía: nada

La garantía de la §5 es $\max_x\mathbb E_r[C(x,r)]\le2n\ln n$: **primero** se fija la entrada $x$ y **después** se promedia sobre las monedas. Si el adversario ve las monedas $r$ antes de elegir $x$, el orden de los cuantificadores se invierte y lo que importa es $\mathbb E_r\big[\max_xC(x,r)\big]$. Como siempre $\max_x\mathbb E_r\le\mathbb E_r\max_x$, la primera no dice nada sobre la segunda. Y la segunda es lo peor posible:

> **Para toda sucesión fija de monedas $r$ existe una entrada $x_r$ con $C(x_r,r)=n(n-1)/2$.**

### Construcción de la entrada del adversario

Las monedas determinan, para cada llamada, qué posición del subarreglo se elige como pivote. Supongamos que en la llamada sobre un subarreglo de tamaño $m$ el pivote es la posición $i_m$ (que depende solo de las monedas, no de los valores). El adversario quiere que **cada pivote sea el mínimo** del subarreglo. Entonces las llamadas siguen la trayectoria forzada de tamaños $n,n-1,\dots,2$ y las posiciones $i_n,i_{n-1},\dots,i_2$ se calculan "en seco" sobre esas monedas (el adversario simula $i_m$ para $m=n,n-1,\dots,2$ en ese orden). La entrada es, igual que en el ejercicio 6,

$$L_1=[n-1],\qquad L_m=L_{m-1}\text{ con el valor }n-m\text{ insertado en la posición }i_m.$$

Por el mismo argumento por inducción del ejercicio 6, en la llamada sobre $L_m$ el pivote $L_m[i_m]=n-m$ es el mínimo, la partición deja $0\mid m-1$ y el costo total es $\sum_{m=2}^n(m-1)=n(n-1)/2$.

### Comprobación con el código real (`ej10.py`)

En CPython `random.choice(A)` consume las mismas monedas que `random.choice(range(len(A)))`, así que el adversario puede calcular $i_m$ llamando a `random.choice(range(m))` con la misma semilla.

```python
random.seed(semilla)
indices = {m: random.choice(range(m)) for m in range(n, 1, -1)}   # el adversario ve las monedas
x = [n - 1]
for m in range(2, n + 1):
    x.insert(indices[m], n - m)
random.seed(semilla)                    # el algoritmo corre con esas mismas monedas
comparaciones(x, random.choice)         # -> n(n-1)/2
```

- $n=600$, `semilla=12345`: **179 700 $=n(n-1)/2$ comparaciones**; funciona para 6 semillas distintas.
- **La misma entrada con 200 monedas nuevas:** media $6\,006$, máximo $7\,219$, y la fórmula de la §5 da $5\,984$. Es decir, la garantía de la §5 **sigue valiendo para esa entrada** cuando las monedas son nuevas; lo que se rompe es la hipótesis de que el adversario no las ve.

### ¿Mejora barajar con `random.seed(0)`? No

Con `random.seed(0)` escrito en el código, las "monedas" son **conocidas por cualquiera que lea el código**: `random.shuffle` con esa semilla aplica una permutación $\pi_n$ que depende solo de $n$. Entonces el algoritmo es **determinista** y el adversario (que ve el código, y por tanto la semilla) hace lo siguiente: calcula $\text{idx}=\pi_n(0,\dots,n-1)$ y arma $x$ con $x[\text{idx}[j]]=j$; al barajarla queda **ordenada**, y quicksort con el primero como pivote hace $n(n-1)/2$.

| $n$ | entrada del adversario | ya ordenada | inversa | al azar (media de 10) | $n(n-1)/2$ |
|---|---|---|---|---|---|
| 200 | **19 900** | 1 418 | 1 418 | 1 528 | 19 900 |
| 1 000 | **499 500** | 10 730 | 10 730 | 9 940 | 499 500 |

Lo único que cambia es **cuáles** entradas son malas: la ordenada, que era mala para "el primero", pasa a ser buena, y malas pasan a ser las que el adversario fabrica con $\pi_n^{-1}$. La garantía que sí se obtiene (porque barajar una permutación uniforme da otra uniforme) es la del **caso promedio**: $2(n+1)H_n-4n$ sobre entradas al azar, que un adversario rompe, exactamente la distinción de la tabla de la §7. Para tener un costo **esperado** de verdad, el azar tiene que ser **secreto** para el adversario (una semilla del sistema operativo, no una semilla escrita en el código ni una predecible como la hora).

**Regla de la §12:** una garantía esperada vale para toda entrada **mientras el azar lo ponga el algoritmo y el adversario no lo vea**. ∎

---

## Archivos de esta entrega

| Archivo | Contenido |
|---|---|
| `lib_lv.py` | funciones de la conferencia (`quicksort`, `comparaciones`, `quickselect`), copiadas tal cual |
| `ej01_02.py` | ejercicios 1 y 2 (enumeración exacta, forma cerrada, simulación) |
| `ej03.py` | ejercicio 3 (esperanza exacta de quickselect hasta $n=2000$, cota $4n-3$) |
| `ej04_05.py` | ejercicios 4 y 5 (enumeración exacta de las familias de hash) |
| `ej06.py` | ejercicio 6 (construcción para todo $n\le1000$) |
| `ej07.py`, `ej08.py`, `ej09.py` | ejercicios 7, 8 y 9 (simulaciones) |
| `ej10.py` | ejercicio 10 (adversario que ve las monedas) |
| `figuras.py` | genera las figuras de `img/` a partir de los `.json` de resultados |
| `img/*.png` | `ej02_rangos`, `ej03_quickselect`, `ej05_sin_b`, `ej07_repeticion`, `ej08_replicas`, `ej09_carga_maxima` |

Para reproducir todo: `python3 ej01_02.py`, `python3 ej03.py`, `python3 ej04_05.py`, `python3 ej06.py`, `python3 ej07.py`, `python3 ej08.py`, `python3 ej09.py`, `python3 ej10.py` y `python3 figuras.py` (en este orden, porque `figuras.py` lee los `.json` de los demás). Necesita `numpy` y `matplotlib`.
