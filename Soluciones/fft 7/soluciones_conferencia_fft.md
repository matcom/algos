# Divide y vencerás: la transformada rápida de Fourier — Soluciones de los ejercicios

Diseño y Análisis de Algoritmos · Ciencia de la Computación · MatCom · 2026

> **Sobre la lectura.** El archivo subido es un `.md` con el LaTeX en texto plano y sin imágenes, así que no hay nada que se pierda al leerlo como texto. Las figuras de la conferencia las genera un `figuras_07.py` que no venía en el archivo; no las vi, pero el texto las describe.
>
> Las demostraciones usan solo las definiciones y resultados de la propia conferencia (lema de la mitad, lema de la suma, fórmula de combinación de la §5, teorema de la §2). Todo lo que se puede comprobar numéricamente está comprobado con código; los archivos están en esta carpeta y se listan al final.
>
> Notación: $\omega_n=e^{2\pi i/n}$, $\log=\log_2$, y $[\,\cdot\,]$ es el corchete de Iverson.

---

## Ejercicio 1

**Enunciado.** Calcula a mano la DFT de $(1,2,3,4)$ con la recursión de la §5, escribiendo las DFT de los pares y de los impares antes de combinarlas.

**Solución.** $n=4$ y $\omega_4=i$.

- Pares: $(a_0,a_2)=(1,3)$. Su DFT de tamaño 2 usa $\omega_2=-1$: $P=(1+3,\ 1-3)=(4,\,-2)$.
- Impares: $(a_1,a_3)=(2,4)$: $I=(2+4,\ 2-4)=(6,\,-2)$.

Se combina con $y_k=P_k+\omega_4^kI_k$ e $y_{k+2}=P_k-\omega_4^kI_k$, para $k=0,1$:

| $k$ | $\omega_4^k I_k$ | $y_k=P_k+\omega_4^kI_k$ | $y_{k+2}=P_k-\omega_4^kI_k$ |
|---|---|---|---|
| 0 | $1\cdot 6=6$ | $4+6=10$ | $4-6=-2$ |
| 1 | $i\cdot(-2)=-2i$ | $-2-2i$ | $-2+2i$ |

$$\boxed{\text{DFT}(1,2,3,4)=\big(10,\ -2-2i,\ -2,\ -2+2i\big)}$$

**Comprobación directa**, evaluando $A(x)=1+2x+3x^2+4x^3$ en las raíces cuartas: $A(1)=10$; $A(i)=1+2i-3-4i=-2-2i$; $A(-1)=1-2+3-4=-2$; $A(-i)=1-2i-3+4i=-2+2i$. El programa `ej01_04.py` da el mismo vector con la `fft` y con la `dft` de la conferencia. ∎

---

## Ejercicio 2

**Enunciado.** Demuestra que la `fft` de la §5 hace exactamente $(n/2)\log_2 n$ multiplicaciones por potencias de $\omega_n$ para $n$ potencia de dos. Escribe la recurrencia exacta, sin $O$, y resuélvela.

**Recurrencia.** Sea $M(n)$ el número de multiplicaciones `raiz(n, k) * impares[k]`. La llamada con $n=1$ retorna sin multiplicar. Para $n\ge2$ hace dos llamadas de tamaño $n/2$ y después el ciclo `for k in range(n//2)`, que ejecuta exactamente una multiplicación por iteración (incluidas las de $\omega_n^0=1$, que el código también hace):

$$M(1)=0,\qquad M(n)=2M(n/2)+\frac n2\quad(n\ge2\text{ potencia de dos}).$$

**Solución por sustitución.** Con $n=2^j$ y $m_j=M(2^j)/2^j$, dividiendo por $2^j$:

$$m_j=m_{j-1}+\tfrac12,\qquad m_0=0\ \Longrightarrow\ m_j=\tfrac j2\ \Longrightarrow\ M(n)=\frac n2\log_2 n.$$

**Por inducción** (para que no quede ninguna duda): $M(1)=0=\tfrac12\cdot1\cdot\log 1$. Si $M(n/2)=\tfrac n4\log\tfrac n2=\tfrac n4(\log n-1)$, entonces
$$M(n)=2\cdot\tfrac n4(\log n-1)+\tfrac n2=\tfrac n2\log n-\tfrac n2+\tfrac n2=\tfrac n2\log n.\ \ ∎$$

**Comprobación.** Instrumenté la `fft` con un contador, y los valores para $n=2^0,\dots,2^{10}$ coinciden con la recurrencia y con la fórmula:

| $n$ | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 | 512 | 1024 |
|---|---|---|---|---|---|---|---|---|---|---|
| $M(n)$ | 1 | 4 | 12 | 32 | 80 | 192 | 448 | 1024 | 2304 | 5120 |

**Observación.** Las sumas siguen otra recurrencia, $A(n)=2A(n/2)+n$ con $A(1)=0$, cuya solución es $n\log_2 n$ (hay dos sumas por iteración).

---

## Ejercicio 3

**Enunciado.** Demuestra que aplicar la DFT dos veces a $(a_0,\dots,a_{n-1})$ da $n\cdot(a_0,a_{n-1},a_{n-2},\dots,a_1)$. Usa el resultado para decir qué devuelve `multiplicar` si la tercera FFT usa `signo=1` en lugar de `signo=-1`, y para qué productos ese error pasaría inadvertido.

### Demostración

Sea $y=F(a)$, es decir, $y_k=\sum_{j}a_j\omega_n^{jk}$. La entrada $l$ de $F(y)$ es

$$F(y)_l=\sum_{k=0}^{n-1}y_k\,\omega_n^{kl}=\sum_{k}\sum_{j}a_j\,\omega_n^{jk}\omega_n^{kl}=\sum_{j}a_j\sum_{k=0}^{n-1}\omega_n^{k(j+l)}.$$

Por el **lema de la suma**, la suma interior vale $n$ si $n\mid (j+l)$ y $0$ si no. Con $0\le j,l<n$ se tiene $0\le j+l<2n-1$, y $n\mid j+l$ solo si $j+l=0$ o $j+l=n$, es decir, $j\equiv -l\pmod n$, con $j=0$ si $l=0$ y $j=n-l$ si $l\ge1$. Luego

$$F(F(a))_l=n\,a_{(-l)\bmod n}\qquad\Longrightarrow\qquad F(F(a))=n\,(a_0,a_{n-1},a_{n-2},\dots,a_1).\ \ ∎$$

(Es coherente con el Teorema de la §6: $F^{-1}=\tfrac1nF_{\omega^{-1}}$, y $F_{\omega^{-1}}$ es $F$ seguida de la inversión de índices.)

### Qué devuelve `multiplicar` con `signo=1` en la tercera FFT

Sea $c$ el vector de los $m$ coeficientes del producto, rellenado con ceros hasta $N$ ($c_k=0$ para $k\ge m$). Como $N\ge m$ no hay envoltura, y $F(a)\circ F(b)=F(c)$ (el producto punto a punto de las transformadas es la transformada del producto). La tercera FFT, con `signo=1`, calcula $F(F(c))=N\,(c_0,c_{N-1},\dots,c_1)$, y al dividir entre $N$ queda

$$\boxed{c'_l=c_{(-l)\bmod N},\qquad 0\le l<m\quad(\text{con } c_k=0\text{ si }k\ge m)}$$

Es decir: **el mismo producto pero con los coeficientes $c_1,\dots,c_{N-1}$ en orden inverso** (el $c_0$ se queda). Al recortar `c[:m]`, si $N>m$ los ceros de relleno que quedan al principio de la lista invertida sustituyen a los primeros coeficientes. Con $(1+x)^2=1+2x+x^2$: $m=3$, $N=4$, la salida es $c'=(c_0,c_3,c_2)=(1,0,1)$ en vez de $(1,2,1)$.

### Productos para los que el error pasa inadvertido

El error es invisible si y solo si $c'_l=c_l$ para todo $l<m$, es decir, si

$$c_l=c_{(-l)\bmod N}\quad\text{para } 1\le l<m\qquad(c_k=0\text{ si }k\ge m).$$

- **Siempre** si $m\le2$: no hay nada que invertir ($m=1$ es un producto de constantes, y $m=2$ es una constante por un polinomio de grado 1).
- Cuando $N=m$ (es decir, $m$ es potencia de dos), si y solo si $c_1,\dots,c_{m-1}$ es **capicúa**: $c_l=c_{m-l}$. Ejemplo: $(1+x)(1+x+2x^2)=1+2x+3x^2+2x^3$ sale bien con la FFT equivocada.
- Cuando $N>m$ la condición es más exigente: exige $c_l=0$ para $1\le l\le N-m$, y como el coeficiente principal $c_{m-1}\ne0$ es raro que se cumpla; en la práctica solo $m\le 2$ o productos muy especiales.

**Comprobación** (`ej01_04.py`): en los 169 pares de largos $1\le n_A,n_B\le13$ con coeficientes al azar, la salida coincide con la predicción $c_{(-l)\bmod N}$ y es distinta del producto correcto en 166. Los 3 pares inadvertidos son los de $m\le2$, que es lo que predice el análisis.

---

## Ejercicio 4

**Enunciado.** Comprueba que $998244353=119\cdot2^{23}+1$ admite una NTT de tamaño $2^{23}$ y no de tamaño $2^{24}$. Halla una raíz de orden 8 en $\mathbb Z_{998244353}$ y comprueba que su orden es exactamente 8, no un divisor de 8.

Sea $p=998244353$.

### La factorización de $p-1$

$119\cdot2^{23}=119\cdot8388608=998244352=p-1$, así que $p=119\cdot2^{23}+1$. Además $119=7\cdot17$ es impar, luego $v_2(p-1)=23$: $2^{23}\mid p-1$ y $2^{24}\nmid p-1$. Que $p$ es primo se comprobó por división de prueba hasta $\sqrt p\approx31600$.

### Existe NTT de tamaño $2^{23}$ y no de tamaño $2^{24}$

Una NTT de tamaño $n$ necesita (§11) un $\omega\in\mathbb Z_p$ de orden **exactamente** $n$.

- **Condición necesaria.** Por el pequeño teorema de Fermat, $\omega^{p-1}=1$. El orden $d$ de $\omega$ divide a $p-1$: si $p-1=qd+r$ con $0\le r<d$, entonces $\omega^{r}=1$, y por minimalidad de $d$ debe ser $r=0$. Luego solo hay elementos de orden $n$ si $n\mid p-1$.
- **Condición suficiente** (§11). Si $g$ es raíz primitiva, $\omega=g^{(p-1)/n}$ tiene orden exactamente $n$.

Como $2^{23}\mid p-1$, existe $\omega$ de orden $2^{23}$: $\omega=g^{119}$. Como $2^{24}\nmid p-1$, **no existe** ningún elemento de orden $2^{24}$ y por tanto no hay NTT de ese tamaño. Además $2^{23}<p$, de modo que $n=2^{23}$ es invertible módulo $p$. ∎

### Una raíz de orden 8

Los factores primos de $p-1$ son $\{2,7,17\}$, y el criterio de la §11 ($g^{(p-1)/q}\ne1$ para cada $q$) da $g=3$ como raíz primitiva. Tomamos

$$\omega=3^{(p-1)/8}=3^{124780544}\bmod p=\boxed{372528824}.$$

**Su orden es exactamente 8.** Calculando:

| $k$ | 1 | 2 | 4 | 8 |
|---|---|---|---|---|
| $\omega^k \bmod p$ | 372528824 | 911660635 | 998244352 $=-1$ | 1 |

- $\omega^8=1$, así que el orden $d$ de $\omega$ divide a 8 (mismo argumento de la división con resto).
- Si $d<8$, entonces $d\mid 4$ y $\omega^4=1$; pero $\omega^4=998244352=p-1\equiv-1\ne1$. Luego $d=8$.

(Esto coincide con el Lema de la §11, que da $\omega^{n/2}=-1$ para $\omega$ de orden $n$.) Las 8 potencias $\omega^0,\dots,\omega^7$ son además distintas entre sí. ∎

---

## Ejercicio 5

**Enunciado.** Multiplica enteros de un millón de dígitos con la FFT de punto flotante (`numpy.fft`), agrupando los dígitos en base $10^k$. Mide, para $k=1,2,\dots$, el error máximo antes de redondear y el primer $k$ con el que el producto sale equivocado.

### Método

- Cada factor es un entero aleatorio de $10^6$ dígitos, partido en $L=\lceil10^6/k\rceil$ coeficientes base $10^k$.
- Se multiplica con `numpy.fft.rfft`/`irfft` de tamaño $N=2^{\lceil\log_2(2L-1)\rceil}$ (FFT real, equivalente a la `con_floats` de la §10 con un FFT de mejor calidad que la recursiva).
- **Producto exacto de referencia:** sustitución de Kronecker en base $10^w$ con el módulo `decimal` (cuya multiplicación usa una transformada numérica exacta). Se validó contra `ingenua` en 50 pares al azar y contra la identidad $C(1)=A(1)B(1)$ en cada corrida.
- **Error máximo:** $\max_i|\tilde c_i-c_i|$ con $c_i$ exacto, calculado con enteros de Python.
- **Producto equivocado:** se propaga el acarreo en base $10^k$ con los coeficientes redondeados y con los exactos, y se comparan los enteros resultantes.

### Resultados

| $k$ | $L$ | $N$ | error máx. | coef. mal | $c_{\max}$ | $C(1)$ | ¿producto mal? |
|---|---|---|---|---|---|---|---|
| 1 | 1 000 000 | $2^{21}$ | $1.5\cdot10^{-8}$ | 0 | $2.0\cdot10^{7}$ | $2.0\cdot10^{13}$ | no |
| 2 | 500 000 | $2^{20}$ | $5.4\cdot10^{-7}$ | 0 | $1.2\cdot10^{9}$ | $6.1\cdot10^{14}$ | no |
| 3 | 333 334 | $2^{20}$ | $4.6\cdot10^{-5}$ | 0 | $8.3\cdot10^{10}$ | $2.8\cdot10^{16}$ | no |
| 4 | 250 000 | $2^{19}$ | $3.9\cdot10^{-3}$ | 0 | $6.3\cdot10^{12}$ | $1.6\cdot10^{18}$ | no |
| 5 | 200 000 | $2^{19}$ | $0.28$ | 0 | $5.0\cdot10^{14}$ | $1.0\cdot10^{20}$ | no |
| **6** | 166 667 | $2^{19}$ | **23** | 301 435 | $4.2\cdot10^{16}$ | $7.0\cdot10^{21}$ | **sí** |
| 7 | 142 858 | $2^{19}$ | $2.4\cdot10^{3}$ | 285 464 | $3.6\cdot10^{18}$ | $5.1\cdot10^{23}$ | sí |
| 8 | 125 000 | $2^{18}$ | $2.1\cdot10^{5}$ | 249 998 | $3.1\cdot10^{20}$ | $3.9\cdot10^{25}$ | sí |

![Error de numpy.fft al multiplicar enteros de un millón de dígitos](img/ej05_error.png)

### Conclusiones

1. **El primer $k$ con producto equivocado es $k=6$.** Con $k=5$ el producto sale bien, pero con poco margen: el error máximo es $0.28$, y con otras 4 semillas dio $0.250$ a $0.281$ (siempre $<0.5$).
2. **A partir de $k=3$ el error crece entre 70 y 100 veces por cada unidad de $k$** ($85,\ 72,\ 82,\ 103,\ 90$), en línea con $C(1)$ (que crece unas 100 veces por unidad): es el comportamiento que explica la §10, con error proporcional al tamaño de los valores intermedios.
3. **Dos causas acumuladas para $k=6$.** Con $k=6$, $c_{\max}=4.2\cdot10^{16}>2^{53}\approx9.0\cdot10^{15}$: ni siquiera el redondeo perfecto de un `float` podría representar todos los coeficientes exactos. Con $k=5$, $c_{\max}=5\cdot10^{14}<2^{53}$ sí cabe, y el cuello de botella es el error de la FFT, que aún queda por debajo de $1/2$.
4. **Comparación con la §10.** Con 53 bits, `numpy.fft` (pocketfft) aguanta una base más alta que la FFT recursiva en Python de la conferencia, pero el patrón es el mismo: para cada base hay un tamaño desde el cual el resultado es basura.

Código: `ej05.py` (todo el experimento), `ej05_extra.py` (semillas de $k=5$) y `ej05_fig.py` (figura).

---

## Ejercicio 6

**Enunciado.** En la figura de la §10, la base $10^6$ redondea mal recién con $N=2^{14}$. Construye entradas en base $10^6$ para las que `con_floats` redondea algún coeficiente al entero equivocado con un $N$ menor. Explica por qué tus entradas son peores que las de la figura.

### Resultado de la construcción

Primero reproduje el dato de la conferencia con su misma semilla (`random.seed(10*e+k)`): con $N=2^{14}$ salen **2629** coeficientes equivocados, y en la rejilla de la figura ($N=2^4,2^6,\dots,2^{14}$) los tamaños anteriores no fallan (0 coeficientes mal desde $2^4$ hasta $2^{12}$).

**Entradas propuestas: todos los coeficientes valen $B-1=999999$** (los dos factores, $N/2$ coeficientes cada uno). Con `con_floats` de la conferencia:

| $N$ | error máx. (azar $[0,B)$) | error máx. (todo $B-1$) | coef. mal (azar) | coef. mal (todo $B-1$) |
|---|---|---|---|---|
| $2^{10}$ | 0.055 | 0.19 | 0 | 0 |
| $2^{11}$ | 0.078 | **0.50** | 0 | **1** |
| $2^{12}$ | 0.25 | **1.00** | 0 | **785** |
| $2^{13}$ | 0.50 | 2.25 | 3 | 5 963 |
| $2^{14}$ | 1.00 | 4.25 | 2 490 | 13 964 |

![Error máximo para distintas familias de entradas](img/ej06_entradas.png)

Es decir, con $N=2^{12}$ (el punto anterior de la rejilla de la figura) las entradas al azar no fallan ni una vez y las mías fallan en **785 coeficientes**; y ya con $N=2^{11}$ aparece un fallo. También probé "$B-1$ menos un ruido en $\{0,1\}$", "$B-1$ menos un ruido en $[0,1000)$" y bits al azar en $\{0,B-1\}$: la de ruido en $\{0,1\}$ también falla desde $2^{11}$ (1 coeficiente) y con 592 coeficientes mal en $N=2^{12}$; la de ruido en $[0,1000)$ falla desde $2^{12}$ (464 coeficientes mal); y la última no mejora a la de azar uniforme.

*(Nota de honestidad: con otra semilla, las entradas al azar uniformes en $[0,B)$ pueden fallar ya en $N=2^{13}$ — salieron 3 coeficientes mal. La rejilla de la figura solo muestra exponentes pares. El contraste robusto es el de $N=2^{12}$ y $N=2^{11}$.)*

### Por qué son peores

Cada operación de la FFT redondea con un error proporcional al tamaño de los números que toca (§10), y la inversa mezcla los errores de los $N$ valores en cada coeficiente. Entonces, cuanto mayores sean los valores intermedios, mayor el error. Con coeficientes en $[0,B)$, los valores de la transformada cumplen $|A(\omega^k)|\le A(1)$ (desigualdad triangular, como en la §10), y el producto más grande es $A(1)B(1)=C(1)$.

- **Con entradas al azar** la media de cada coeficiente es $B/2$, luego $A(1)\approx LB/2$ y $C(1)\approx (LB/2)^2$.
- **Con todos los coeficientes en $B-1$** se alcanza el máximo posible, $A(1)=L(B-1)$ y $C(1)\approx(LB)^2$, o sea **4 veces mayor**. Además, por Parseval, la energía $\sum|a_j|^2$ es $L(B-1)^2$ frente a $LB^2/3$ de la entrada uniforme: **3 veces mayor**, y esa energía está concentrada en las frecuencias bajas.

La medición cuadra con ese orden de magnitud: la razón entre los errores máximos es $1.00/0.25=4$ en $N=2^{12}$, $2.25/0.50=4.5$ en $2^{13}$ y $4.25/1.00\approx4$ en $2^{14}$, es decir, el factor 4 de $C(1)$. Como el error crece aproximadamente de forma lineal con $N$ (se duplica, más o menos, con cada duplicación de $N$), multiplicar el error por 4 equivale a adelantar el fallo unos dos pasos de potencia de dos. La explicación es de orden de magnitud, no una cota (la da el análisis de error de la FFT), igual que en la conferencia; lo que se afirma es lo medido.

Código: `ej06.py` y `ej06_fig.py`.

---

## Ejercicio 7

**Enunciado.** Supón que $n=3^k$ en lugar de una potencia de dos. Parte $A$ en tres polinomios según el resto del índice módulo 3. Enuncia y demuestra el lema que reemplaza al de la mitad, escribe la fórmula de combinación y la recurrencia, y di cuántas multiplicaciones hace por nivel.

### La partición

Sea $A_r(x)=\sum_{i}a_{3i+r}x^i$ para $r=0,1,2$ (cada uno con $n/3$ coeficientes). Entonces

$$A(x)=A_0(x^3)+x\,A_1(x^3)+x^2A_2(x^3).$$

### Lema de los tercios

**Lema.** Sea $3\mid n$ y $\omega_3:=\omega_n^{n/3}=e^{2\pi i/3}$. Entonces:

1. $\omega_3^3=1$ y $1+\omega_3+\omega_3^2=0$; además $\omega_n^{k+jn/3}=\omega_3^{\,j}\,\omega_n^k$ para $j=0,1,2$.
2. Los cubos de las $n$ raíces $n$-ésimas de la unidad son las $n/3$ raíces $(n/3)$-ésimas, **cada una exactamente tres veces**: $(\omega_n^{k})^3=(\omega_n^{k+n/3})^3=(\omega_n^{k+2n/3})^3=\omega_{n/3}^{k}$.

*Demostración.* (1) $\omega_3^3=\omega_n^n=1$. Por el lema de la suma con $n=3$ y $k=1$ (como $3\nmid1$), $1+\omega_3+\omega_3^2=0$. Además $\omega_n^{k+jn/3}=\omega_n^k(\omega_n^{n/3})^j=\omega_3^j\omega_n^k$.

(2) $(\omega_n^{k+jn/3})^3=\omega_n^{3k}\,\omega_n^{jn}=\omega_n^{3k}=e^{2\pi i\,3k/n}=e^{2\pi i\,k/(n/3)}=\omega_{n/3}^k$. Esto depende solo de $k\bmod n/3$, y cuando $k$ recorre $0,\dots,n-1$ cada resto $k_0\in\{0,\dots,n/3-1\}$ aparece exactamente en $k_0,\ k_0+n/3,\ k_0+2n/3$, es decir, tres veces. Las $\omega_{n/3}^{k_0}$ son distintas porque son puntos distintos del círculo. $\square$

Como $n/3=3^{k-1}$ vuelve a ser potencia de 3 y los $n/3$ puntos de abajo vuelven a ser raíces de la unidad, la recursión sigue hasta $n=1$.

### Fórmula de combinación

Sean $P^{(r)}_k=A_r(\omega_{n/3}^k)$ las DFT de tamaño $n/3$ de $A_0,A_1,A_2$. Para $0\le k<n/3$ y $j=0,1,2$,

$$y_{k+jn/3}=A(\omega_n^{k+jn/3})=\sum_{r=0}^{2}\big(\omega_n^{k+jn/3}\big)^rA_r\big((\omega_n^{k+jn/3})^3\big)=\sum_{r=0}^{2}\omega_3^{\,jr}\,\omega_n^{rk}\,P^{(r)}_k,$$

usando el lema. Con $t_k=\omega_n^kP^{(1)}_k$ y $u_k=\omega_n^{2k}P^{(2)}_k$:

$$\begin{aligned}
y_k&=P^{(0)}_k+t_k+u_k,\\
y_{k+n/3}&=P^{(0)}_k+\omega_3\,t_k+\omega_3^{2}\,u_k,\\
y_{k+2n/3}&=P^{(0)}_k+\omega_3^{2}\,t_k+\omega_3\,u_k.
\end{aligned}$$

**Ahorro.** Como $\omega_3^2=-1-\omega_3$, con $d_k=\omega_3(t_k-u_k)$ se obtiene
$$y_{k+n/3}=P^{(0)}_k-u_k+d_k,\qquad y_{k+2n/3}=P^{(0)}_k-t_k-d_k,$$
que usa una sola multiplicación por $\omega_3$ en lugar de cuatro.

### Recurrencia y costo

$$T(n)=3\,T(n/3)+\Theta(n)\ \Longrightarrow\ T(n)=\Theta(n\log n)$$
por el Teorema Maestro con $a=b=3$ y $d=1$ (la profundidad es $\log_3n$).

**Multiplicaciones por nivel** (en un nivel con bloques de tamaño $m$, repartidas en $n/m$ bloques, y contando como el código las de $k=0$):

| Variante | por cada $k<n/3$ | por nivel (en total) | total del algoritmo |
|---|---|---|---|
| fórmula tal cual | $2$ (twiddles) $+\,4$ (por $\omega_3,\omega_3^2$) $=6$ | $\dfrac n3\cdot6=\boldsymbol{2n}$ | $2n\log_3n$ |
| con $d_k=\omega_3(t_k-u_k)$ | $2+1=3$ | $\dfrac n3\cdot3=\boldsymbol{n}$ | $n\log_3n$ |

La recurrencia exacta de la variante con ahorro es $M(1)=0$, $M(n)=3M(n/3)+n$, cuya solución (misma técnica que el ejercicio 2: $M(3^j)/3^j=M(3^{j-1})/3^{j-1}+1$) es $M(n)=n\log_3n$.

**Comparación con la base 2.** $n\log_3n=\frac{1}{\log_23}\,n\log_2n\approx0.631\,n\log_2n$, mientras que la base 2 hace $\frac12\,n\log_2n$ multiplicaciones: en multiplicaciones la base 2 gana, pero la de base 3 permite tamaños $3^k$.

**Comprobación** (`ej07_10.py`): implementé la `fft3` en ambas variantes. Coincide con la `dft` para $n=3^0,\dots,3^5$, y los contadores dan exactamente $2n\log_3n$ y $n\log_3n$ (por ejemplo, $n=243$: 2430 y 1215; los twiddles son $2n\log_3 n/3=810$ en ambos casos, 162 por cada una de las 5 etapas).

---

## Ejercicio 8

**Enunciado.** Un texto $t$ y un patrón $p$ son listas de enteros positivos, y el $0$ es un comodín que coincide con cualquier cosa, en los dos. Encuentra todas las posiciones $i$ donde $p$ aparece en $t$ con $O(|t|\log|t|)$ operaciones aritméticas, usando tres convoluciones.

Sean $n=|t|$, $m=|p|\le n$, con $t_j,p_j\ge0$ (el $0$ es el comodín).

### Idea

Para cada posición $i\in\{0,\dots,n-m\}$ definimos

$$S_i=\sum_{j=0}^{m-1}p_j\,t_{i+j}\,(p_j-t_{i+j})^2.$$

**Lema.** $S_i=0$ si y solo si $p$ aparece en $t$ en la posición $i$, es decir, si para todo $j$: $p_j=0$, o $t_{i+j}=0$, o $p_j=t_{i+j}$.

*Demostración.* Cada sumando es un producto de factores $\ge0$ ($p_j\ge0$, $t_{i+j}\ge0$ y un cuadrado), luego es $\ge0$, y una suma de términos no negativos es $0$ si y solo si todos lo son. El sumando $j$ es $0$ si y solo si $p_j=0$, o $t_{i+j}=0$, o $p_j=t_{i+j}$, que es exactamente "coincide en $j$" con el comodín. $\square$

### Las tres convoluciones

Desarrollando, $p\,t\,(p-t)^2=p^3t-2p^2t^2+pt^3$, así que

$$S_i=\underbrace{\sum_jp_j^3\,t_{i+j}}_{C^{(1)}_i}\;-\;2\underbrace{\sum_jp_j^2\,t_{i+j}^2}_{C^{(2)}_i}\;+\;\underbrace{\sum_jp_j\,t_{i+j}^3}_{C^{(3)}_i}.$$

Cada una es una **correlación**, que es una convolución con el patrón invertido. Sea $\bar f_j=f_{m-1-j}$. Entonces $(\bar f*g)_{i+m-1}=\sum_j\bar f_{m-1-j}\,g_{i+j}=\sum_jf_j\,g_{i+j}$. Por tanto:

1. $C^{(1)}_i=\big(\overline{p^3}*t\big)_{i+m-1}$,
2. $C^{(2)}_i=\big(\overline{p^2}*t^2\big)_{i+m-1}$,
3. $C^{(3)}_i=\big(\bar p*t^3\big)_{i+m-1}$,

donde $p^3,p^2,t^2,t^3$ son las listas con cada entrada elevada. Las respuestas son las $i\in\{0,\dots,n-m\}$ con $S_i=0$.

### Costo

Elevar las listas cuesta $O(n)$. Cada convolución se hace con la FFT en $O(N\log N)$ con $N<2(n+m)\le4n$, es decir, $O(n\log n)$; las tres suman $O(n\log n)$, y combinar los $S_i$ cuesta $O(n)$. Total: $O(|t|\log|t|)$ operaciones aritméticas, aunque haya $\Theta(nm)$ pares $(i,j)$. ∎

### Exactitud numérica

En el modelo aritmético de la conferencia (operaciones exactas) no hay nada más que decir. Si se usa la NTT módulo $p$, cada $C^{(\cdot)}_i<m\,V^4$ con $V$ el mayor valor; si $mV^4<p$ las sumas se recuperan sin reducir y $S_i=0$ no da falsos positivos. Con `float`, el error de la §10 vuelve a aplicar.

**Comprobación** (`ej07_10.py`, con NTT módulo 998244353 y la condición $mV^4<p$ comprobada con `assert`): coincide con la fuerza bruta en 600 casos al azar con comodines en el texto y en el patrón. Ejemplo: $t=(1,2,3,0,2,3,1,2)$, $p=(2,0,1)$ aparece en las posiciones $i=1$ y $i=4$.

---

## Ejercicio 9

**Enunciado.** Enuncia el invariante de `fft_iter`: qué contiene cada bloque de tamaño $m$ después de la etapa de bloques de tamaño $m$. Demuéstralo por inducción en las etapas, usando la fórmula de combinación de la §5 y la permutación por inversión de bits.

### Notación

Sea $n=2^b$. Para $x<2^L$, $\mathrm{rev}_L(x)$ es $x$ con sus $L$ bits leídos al revés. Para $s=0,\dots,b$ y $0\le r<2^{b-s}$ definimos

$$\rho(s,r)=\mathrm{rev}_{b-s}(r),\qquad c^{(s,r)}_j=a_{\rho(s,r)+j\,2^{b-s}}\quad(0\le j<2^s),$$

es decir, $c^{(s,r)}$ es la subsecuencia de $a$ formada por los índices congruentes con $\rho(s,r)$ módulo $2^{b-s}$.

### Invariante

> Después de la etapa con bloques de tamaño $m=2^s$ (con $s=0$: después de la permutación inicial), **el bloque $r$**, es decir, las posiciones $rm,\dots,(r+1)m-1$, **contiene, en ese orden, la DFT de tamaño $m$ de $c^{(s,r)}$**:
> $$\text{pos}[rm+k]=\sum_{j=0}^{m-1}a_{\rho(s,r)+j\,n/m}\;\omega_m^{jk},\qquad 0\le k<m.$$

Es lo que "la recursión habría juntado en ese subárbol". Para $s=b$ hay un solo bloque, $\rho=\mathrm{rev}_0(0)=0$ y $c^{(b,0)}=a$: es la DFT completa.

### Dos hechos sobre la inversión de bits

**(i)** $\mathrm{rev}_{L+1}(2r+e)=e\cdot2^L+\mathrm{rev}_L(r)$ para $r<2^L$ y $e\in\{0,1\}$. En efecto, el bit menos significativo $e$ de $2r+e$ pasa a ser el más significativo del invertido, y los $L$ bits de $r$ se invierten entre sí en las posiciones bajas.

**(ii)** Por (i), con $L=b-s$: $\rho(s-1,2r)=\mathrm{rev}_{b-s+1}(2r)=\rho(s,r)$ y $\rho(s-1,2r+1)=\mathrm{rev}_{b-s+1}(2r+1)=\rho(s,r)+2^{b-s}=\rho(s,r)+n/m$.

### Demostración por inducción en $s$

**Base ($s=0$, $m=1$).** Tras la permutación, la posición $r$ contiene $a_{\mathrm{rev}_b(r)}=a_{\rho(0,r)}$, y la DFT de tamaño 1 de $c^{(0,r)}=(a_{\rho(0,r)})$ es esa misma entrada. ✓

**Paso ($s-1\to s$, $m=2^s$, $m'=m/2$).** Fijemos un bloque $r$ de tamaño $m$. Antes de la etapa sus dos mitades son los bloques $2r$ y $2r+1$ de tamaño $m'$. Por hipótesis de inducción:

- la primera mitad contiene $P=\mathrm{DFT}_{m'}\big(c^{(s-1,2r)}\big)$,
- la segunda contiene $I=\mathrm{DFT}_{m'}\big(c^{(s-1,2r+1)}\big)$.

Sea $\rho=\rho(s,r)$ y $c=c^{(s,r)}$, con $c_j=a_{\rho+jn/m}$. Entonces, por (ii),

- los términos pares $c_{2j'}=a_{\rho+j'\,n/m'}$ forman $c^{(s-1,2r)}$ (residuo $\rho$, paso $n/m'$),
- los impares $c_{2j'+1}=a_{\rho+n/m+j'\,n/m'}$ forman $c^{(s-1,2r+1)}$ (residuo $\rho+n/m$, paso $n/m'$).

Es decir, $P$ e $I$ son exactamente las DFT de tamaño $m/2$ de los pares y de los impares de $c$. Por la **fórmula de combinación de la §5** (con $\omega_m$, $k<m/2$):

$$\mathrm{DFT}_m(c)_k=P_k+\omega_m^kI_k,\qquad \mathrm{DFT}_m(c)_{k+m/2}=P_k-\omega_m^kI_k.$$

El código hace, para cada $k<m/2$ del bloque que empieza en `s`, `i = s+k`, `j = s+k+m//2`, `t = w[k]*a[j]` con `w[k]` $=\omega_m^k$, y luego `a[i], a[j] = a[i]+t, a[i]-t`. Lee solo `a[i]` $=P_k$ y `a[j]` $=I_k$ y escribe solo `a[i]` y `a[j]`, así que las mariposas de una misma etapa tocan parejas disjuntas y no interfieren. Resulta `a[i]`$=P_k+\omega_m^kI_k$ y `a[j]`$=P_k-\omega_m^kI_k$: el bloque contiene la $\mathrm{DFT}_m(c)$ en orden. ✓ $\square$

(Con `signo=-1` todo es igual cambiando $\omega_m$ por $\omega_m^{-1}$: el lema de la mitad vale igual.)

**Comprobación** (`ej07_10.py`): para $n=1,2,4,8,16,64$ comparé, después de **cada** etapa y para **cada** bloque, el contenido real de `fft_iter` con la DFT directa de $c^{(s,r)}$ (error $<10^{-9}$), y la identidad (i) para todo $L\le6$.

---

## Ejercicio 10 ★

**Enunciado.** Dados $r_1,\dots,r_n$, calcula los coeficientes de $(x-r_1)(x-r_2)\cdots(x-r_n)$ con $O(n\log^2n)$ operaciones aritméticas. Escribe la recurrencia y resuélvela con el árbol de recursión del capítulo 6. ¿Por qué no sale $O(n\log n)$?

### Algoritmo (árbol de subproductos)

Sea $\Pi(l,r)=\prod_{i=l}^{r}(x-r_i)$.

- Si $l=r$: $\Pi=(-r_l,\ 1)$ (dos coeficientes).
- Si no: $h=\lfloor(l+r)/2\rfloor$ y $\Pi(l,r)=\Pi(l,h)\cdot\Pi(h+1,r)$, con el producto hecho con la FFT del capítulo.

**Correctitud**: por inducción, cada factor es el producto de los binomios de su mitad, y el producto de polinomios es asociativo. Cada $\Pi$ de $s$ raíces es mónico de grado $s$ y tiene $s+1$ coeficientes.

### Recurrencia

Multiplicar dos polinomios de $\approx n/2+1$ coeficientes cuesta $\Theta(n\log n)$ operaciones (tres FFT de tamaño $N<2(n+1)$ más $N$ productos). Entonces

$$T(1)=\Theta(1),\qquad T(n)=2\,T(n/2)+\Theta(n\log n).$$

### Árbol de recursión

El nivel $j$ ($j=0,\dots,\log n-1$) tiene $2^j$ nodos con $n/2^j$ raíces cada uno, y cada uno paga $c\,\frac{n}{2^j}\log\frac{n}{2^j}$. El costo del nivel es

$$2^j\cdot c\,\frac{n}{2^j}\Big(\log n-j\Big)=c\,n\,(\log n-j).$$

Las hojas cuestan $\Theta(n)$ en total. Sumando,

$$T(n)=\sum_{j=0}^{\log n-1}c\,n(\log n-j)+\Theta(n)=c\,n\,\frac{\log n\,(\log n+1)}{2}+\Theta(n)=\boldsymbol{\Theta(n\log^2n)}.\ \ ∎$$

### ¿Por qué no sale $O(n\log n)$?

Porque **todos los niveles cuestan casi lo mismo**. El nivel $j$ cuesta $c\,n(\log n-j)$, no decrece geométricamente, así que el árbol no está dominado por la raíz. Los primeros $\frac12\log n$ niveles ($j\le\frac12\log n$) cuestan cada uno al menos $\frac c2\,n\log n$, y por tanto, solo ellos suman

$$\ge\frac{\log n}{2}\cdot\frac c2\,n\log n=\frac c4\,n\log^2n=\Omega(n\log^2n).$$

La FFT paga $n\log n$ *en cada nivel* y hay $\log n$ niveles: el $\log n$ extra es la profundidad del árbol (en la terminología del Teorema Maestro, $f(n)=n\log n$ está en el caso $f=\Theta(n^{\log_ba}\log^kn)$ con $k=1$, que da $\Theta(n^{\log_b a}\log^{k+1}n)$). Este análisis prueba que **este algoritmo** es $\Theta(n\log^2n)$; no afirma nada sobre si el problema admite una cota mejor.

### Comprobación

- **Corrección:** el algoritmo con NTT módulo 998244353 coincide con el producto directo $O(n^2)$ para $n=1,2,3,5,8,16,33,64$.
- **Costo exacto contado** (butterflies de las 3 FFT más los $N$ productos, con relleno a potencia de dos, para $n=2^L$): cada producto del nivel con $s$ raíces usa $N=2s$ y cuesta $3s(\log s+1)+2s$, y la suma sobre los niveles da
 $$T(n)=n\Big(\tfrac32L(L+1)+5L\Big)=\tfrac32\,nL^2+\tfrac{13}2\,nL.$$
 Esta fórmula coincide con el conteo del programa para todo $n=2^1,\dots,2^{16}$. Entonces $T(n)/(n\log^2n)\to\tfrac32$ (vale $1.906$ en $n=2^{16}$), mientras que $T(n)/(n\log n)=\tfrac32L+\tfrac{13}2$ crece sin cota.

![Costo medido del árbol de subproductos](img/ej10_costes.png)

---

## Archivos de esta entrega

| Archivo | Contenido |
|---|---|
| `lib_fft.py` | funciones de la conferencia (`fft`, `fft_iter`, `ntt`, `multiplicar_ntt`, `con_floats`, ...), copiadas tal cual |
| `ej01_04.py` | ejercicios 1, 2, 3 y 4 |
| `ej05.py`, `ej05_extra.py`, `ej05_fig.py` | ejercicio 5 (con `ej05_*.json` de resultados) |
| `ej06.py`, `ej06_fig.py` | ejercicio 6 (con `ej06_resultados.json`) |
| `ej07_10.py`, `ej10_fig.py` | ejercicios 7, 8, 9 y 10 (con `ej10_costes.json`) |
| `img/ej05_error.png`, `img/ej06_entradas.png`, `img/ej10_costes.png` | figuras de este documento |

Para reproducir todo: `python3 ej01_04.py`, `python3 ej05.py 1 2 3 4 5 6 7 8` (tarda unos 15 s), `python3 ej06.py`, `python3 ej07_10.py`. El ejercicio 5 necesita `numpy`.
