# Divide y vencerás y recurrencias — Soluciones de los ejercicios

Diseño y Análisis de Algoritmos · Ciencia de la Computación · MatCom · 2026

> Las soluciones usan las definiciones y resultados del propio capítulo (árbol de recursión, Teorema Maestro con potencias, cambio de variable y monotonía de la §4, mediana de medianas de las §9–§11). Todo lo que se puede comprobar con código está comprobado: los scripts están en `codigo/` y las figuras en `img/`. Los números de tiempos (ejercicio 7) son de la máquina donde se ejecutó; en la tuya saldrán distintos.
>
> Notación: $\log$ es $\log_2$ salvo que se indique otra cosa. Las funciones del capítulo (`karatsuba`, `escolar`, `pivote`, `seleccionar`, `cota`, …) se extrajeron tal cual de `notas.md` a `codigo/capitulo6_funciones.py`.

---

## Ejercicio 1

**Enunciado.** Multiplica $1234\times5678$ a mano con el Karatsuba de la §3 (rellena con ceros el factor más corto antes de partir). Dibuja el árbol de llamadas con sus tamaños y cuenta las multiplicaciones de un dígito. ¿Aparece alguna llamada más grande que la mitad de su padre? ¿Por qué?

### Solución a mano

Con $n=4$, $m=2$: $a=12,\ b=34,\ c=56,\ d=78$. Tres productos:

$$ac=12\cdot56=672,\qquad bd=34\cdot78=2652,\qquad (a+b)(c+d)=46\cdot134=6164.$$

El término del medio es $6164-672-2652=2840$ y el resultado
$$672\cdot10^4+2840\cdot10^2+2652=6\,720\,000+284\,000+2\,652=\mathbf{7\,006\,652}.$$

Cada uno de los tres productos se hace igual, recursivamente (rellenando con ceros, como en el capítulo):

| llamada | partes | tres sub-productos | mult. de un dígito |
|---|---|---|---|
| $12\times56$ ($n=2$) | $a=1,b=2,c=5,d=6$ | $1\cdot5,\ 2\cdot6,\ (3)(11)$ | $1+1+3=5$ |
| $\ \ 3\times11$ ($n=2$) | $a=0,b=3,c=1,d=1$ | $0\cdot1,\ 3\cdot1,\ 3\cdot2$ | 3 |
| $34\times78$ ($n=2$) | $a=3,b=4,c=7,d=8$ | $3\cdot7,\ 4\cdot8,\ (7)(15)$ | $1+1+3=5$ |
| $46\times134$ ($n=3$) | $a=04,b=6,c=13,d=4$ | $4\cdot13,\ 6\cdot4,\ (10)(17)$ | $3+1+3=7$ |

Total: $5+5+7=\mathbf{17}$ multiplicaciones de un dígito (la escolar haría $4^2=16$; coherente con la tabla de la §4, donde Karatsuba solo gana desde $n=8$). El resultado coincide con `karatsuba()` del capítulo.

### Árbol de llamadas

![Árbol de llamadas de Karatsuba para 1234 × 5678](img/ej1_arbol.png)

Tamaños por nivel: nivel 0: $\{4\}$; nivel 1: $\{2,2,3\}$; nivel 2: cinco de tamaño 1 y cuatro de tamaño 2; nivel 3: doce de tamaño 1. En total 25 llamadas y 17 hojas.

### ¿Hay llamadas mayores que la mitad de su padre? Sí

- **$46\times134$ ($n=3$) bajo $n=4$:** $3>4/2$. Es el tercer producto: $c+d=56+78=134$ tiene **3 dígitos** por el acarreo.
- **$3\times11$ y $7\times15$ ($n=2$) bajo padres de $n=2$:** el hijo es tan grande como el padre, por la misma razón ($5+6=11$, $7+8=15$).
- **$4\times13$ y $10\times17$ ($n=2$) bajo $n=3$:** $2>3/2$. La primera es $ac$: con $n$ **impar** la mitad de arriba se queda con $\lceil n/2\rceil$ dígitos (convención de §2). La segunda es otra vez un tercer producto con acarreo ($a+b$ tiene $\le\lceil n/2\rceil+1$ dígitos).

**Por qué.** Los productos $ac$ y $bd$ reciben partes de a lo sumo $\lceil n/2\rceil$ dígitos, pero $a+b$ y $c+d$ pueden tener $\lceil n/2\rceil+1$ dígitos (§4, «el otro paso que todos se saltan: el acarreo»). Por eso un hijo puede ser mayor que $n/2$ (siempre si $n$ es impar) o hasta igual al padre (si $n=2$). Que la recursión termine lo garantiza el valor, no el tamaño: de $a+b\le18$ se pasa a 1 dígito en el nivel siguiente (la comprobación de `suma_mitades` en §4), y la recurrencia correcta es $T(n)\le3T(\lceil n/2\rceil+1)+cn$, que se resuelve con el cambio de variable $S(n)=T(n+2)$. ∎

---

## Ejercicio 2

**Enunciado.** Resuelve $T(n)=2T(n/2)+n/\log_2 n$ con el árbol de recursión, para $n$ potencia de 2. ¿A qué caso del teorema de la §6 se parece y por qué no se aplica?

### Solución

Sea $n=2^L$ y tomemos $T(1)=1$ (en $n=1$ la fórmula $n/\log n$ no está definida, así que $f$ rige desde $n\ge2$). El nivel $i$ ($0\le i\le L-1$) tiene $2^i$ nodos de tamaño $n/2^i=2^{L-i}$, y cada uno trabaja $\dfrac{2^{L-i}}{L-i}$ sin contar a sus hijos. El nivel entero trabaja
$$2^i\cdot\frac{2^{L-i}}{L-i}=\frac{n}{L-i}.$$
Las $n$ hojas cuestan 1 cada una. Sumando (con $j=L-i$):
$$T(n)=n+\sum_{i=0}^{L-1}\frac{n}{L-i}=n\Big(1+\sum_{j=1}^{L}\frac1j\Big)=n\,(1+H_L),$$
con $H_L$ el número armónico. Como $\ln(L+1)\le H_L\le 1+\ln L$,
$$\boxed{T(n)=n(1+H_{\log_2 n})=\Theta(n\log\log n).}$$

Más fino: $T(n)=n\ln\log_2 n+O(n)$. Se puede verificar por inducción sobre $L$: $U(L)=T(2^L)/2^L$ cumple $U(L)=U(L-1)+1/L$, $U(0)=1$.

![Trabajo por nivel y T(n)/n](img/ej2_niveles.png)

*Figura.* A la izquierda, el trabajo por nivel para $n=2^{16}$: va de $n/16$ a $n$, armónico. A la derecha, $T(n)/n$ crece como $\ln L$, muy por debajo de $L=\log_2 n$.

**Comprobación** (`codigo/ex23.py`, con fracciones exactas): $T(2^L)=2^L(1+H_L)$ para $L=0,\dots,59$; y la razón $T/(n\log_2\log_2 n)$ baja despacio de $1.09$ ($L=16$) a $0.85$ ($L=1024$) hacia $\ln2\approx0.69$, mientras que $T/(n\log n)\to0$.

### ¿A qué caso se parece y por qué no se aplica?

Aquí $a=b=2$, y el número de hojas es $n^{\log_b a}=n$. Se parece al caso **$r=1$** ($d=1$): trabajo de la raíz $\approx n$ igual al de las hojas, que daría $\Theta(n\log n)$. Pero el teorema de la §6 exige $f(n)=\Theta(n^d)$, y $n/\log n$ **no es $\Theta(n^d)$ para ningún $d$**: con $d=1$ la razón $f(n)/n=1/\log n\to0$, con $d<1$ se tiene $f\in\omega(n^d)$, con $d>1$ se tiene $f\in o(n^d)$. Está en la «brecha» entre los casos.

Y la respuesta no es $n\log n$: en el caso $r=1$ el $\log n$ sale de que **cada uno de los $L+1$ niveles trabaja $\Theta(n)$**; aquí el nivel $i$ trabaja $n/(L-i)$, que solo llega a $n$ en el último. La serie ya no es geométrica ni constante, sino armónica, y su suma es $\log L=\log\log n$ en vez de $L=\log n$. ∎

---

## Ejercicio 3

**Enunciado.** Resuelve $T(n)=2T(\sqrt n)+\log_2 n$ con un cambio de variable ($m=\log_2 n$).

### Solución

Sea $n=2^m$, de modo que $\sqrt n=2^{m/2}$ y $\log_2 n=m$. Definimos $S(m)=T(2^m)$. Entonces
$$S(m)=2\,S(m/2)+m,$$
que es la recurrencia de mergesort: $a=b=2$, $d=1$, $r=a/b^d=1$. Por el Teorema Maestro de la §6, $S(m)=\Theta(m\log m)$, y deshaciendo el cambio:
$$\boxed{T(n)=\Theta(\log n\cdot\log\log n).}$$

### Con rigor (valor exacto y caso general)

Tomamos $T(2)=1$ y $n=2^{2^k}$, es decir $m=2^k$. Con $S(1)=T(2)=1$:
$$\frac{S(2^k)}{2^k}=\frac{S(2^{k-1})}{2^{k-1}}+1\ \Longrightarrow\ S(2^k)=2^k(k+1),\quad\text{o sea}\quad T(n)=\log_2 n\,(\log_2\log_2 n+1).$$
(Comprobado hasta $k=39$ con enteros exactos y contra la recurrencia directa en $n$ hasta $n=2^{32}$: $T=1,4,12,32,80,192,448$ para $k=0,\dots,6$.)

Para un $n$ cualquiera, tomamos $T$ no decreciente (el peor costo sobre entradas de a lo sumo $n$, como en la §4). Si $2^{2^{k-1}}<n\le2^{2^k}$, entonces $2^{k-1}<\log_2 n\le 2^k$ y $k-1<\log_2\log_2 n\le k$, de modo que:

- $T(n)\le T(2^{2^k})=2^k(k+1)<2\log n\,(\log\log n+2)$;
- $T(n)\ge T(2^{2^{k-1}})=2^{k-1}k\ge\tfrac12\log n\,\log\log n$.

La raíz cuadrada entera $\lfloor\sqrt n\rfloor$ se maneja con la misma monotonía. ∎

**Comprobación con el árbol.** El nivel $i$ tiene $2^i$ nodos de tamaño $n^{1/2^i}$, cada uno con trabajo $\log n/2^i$: **cada nivel trabaja $\log n$**. Los tamaños bajan hasta $O(1)$ tras $\log\log n$ niveles, así que el total es $\log n\cdot\log\log n$.

---

## Ejercicio 4

**Enunciado.** La §11 dio con el árbol la cota superior $O(n\log n)$ para $T(n)=T(n/3)+T(2n/3)+n$. Demuestra que también es $\Omega(n\log n)$. Cuidado: las ramas del árbol tienen largos distintos. ¿Hasta qué nivel existen todos los nodos?

### Modelo y fórmula exacta

Trabajamos con tamaños reales (el árbol de la §11): $T(x)=0$ si $x<1$ y $T(x)=T(x/3)+T(2x/3)+x$ si $x\ge1$. Al desplegar la recurrencia, un nodo de tamaño $<1$ cuesta 0 y todos sus descendientes son aún menores, luego
$$T(x)=\sum_{v\,:\ \text{tam}(v)\ge1}\text{tam}(v),$$
la suma de los tamaños $\ge1$ en el árbol binario completo (hijos de tamaño $s/3$ y $2s/3$). Dos hechos:

1. Los tamaños se **conservan**: los dos hijos suman exactamente el tamaño del padre ($\frac s3+\frac{2s}3=s$). Si un nivel está completo, su suma es exactamente $x$.
2. El nodo **más chico** del nivel $i$ es el de la rama que siempre toma $1/3$: tiene tamaño $x/3^i$; el **más grande** es el de la rama que siempre toma $2/3$: $x(2/3)^i$.

### Cota inferior

El nivel $i$ es completo (sus $2^i$ nodos cuentan) mientras $x/3^i\ge1$, es decir, **hasta el nivel $\lfloor\log_3 x\rfloor$**: ahí existen todos los nodos. Esos $\lfloor\log_3 x\rfloor+1$ niveles suman $x$ cada uno:
$$T(x)\ \ge\ x\,(\lfloor\log_3 x\rfloor+1)\ \ge\ x\log_3 x=\frac{x\log_2 x}{\log_2 3}=\Omega(x\log x).$$
Por arriba, un nodo del nivel $i$ cuenta solo si $x(2/3)^i\ge1$, así que no hay trabajo más allá del nivel $\log_{3/2}x$ (la rama larga), y cada nivel suma a lo sumo $x$:
$$T(x)\le x\,(\lfloor\log_{3/2}x\rfloor+1).$$
Luego $x(\lfloor\log_3x\rfloor+1)\le T(x)\le x(\lfloor\log_{3/2}x\rfloor+1)$, es decir, $\boxed{T=\Theta(n\log n)}$. ∎

![Trabajo por nivel de T(n)=T(n/3)+T(2n/3)+n](img/ej4_niveles.png)

*Figura.* Para $n=3^{10}$, cada nivel hasta $\log_3 n=10$ suma exactamente $n$; después van desapareciendo nodos (las ramas cortas se acaban) hasta el nivel $\log_{3/2}n\approx27$.

### Segunda demostración, por sustitución (mejor constante)

Probemos por inducción fuerte (sobre $\lfloor\log_{3/2}x\rfloor$) que $T(x)\ge x\log_2x$ para todo $x\ge1$.

- **Base, $1\le x<3$.** Aquí $T(x/3)=0$. Si $x<1.5$, $T(x)=x\ge x\log_2x$ porque $\log_2x\le1$. Si $1.5\le x<3$, $T(x)\ge x+\frac{2x}3=\frac{5x}3\ge x\log_2x$, porque $\log_2x<\log_23<\frac53$.
- **Paso, $x\ge3$.** Con $x/3$ y $2x/3$ en $[1,x)$:
$$T(x)\ge\tfrac x3\log\tfrac x3+\tfrac{2x}3\log\tfrac{2x}3+x=x\log x-x\big(\log_23-\tfrac23\big)+x=x\log x+x\big(\tfrac53-\log_23\big)\ \ge\ x\log x,$$
pues $\log_23<5/3\iff3<2^{5/3}\approx3.17$. ∎

La constante $\log_23-\frac23\approx0.918$ es la entropía de la partición $(\frac13,\frac23)$.

### Comprobación

`codigo/ex4.py`: en el modelo real, las dos cotas del árbol y $T(x)\ge x\log_2x$ valen en 317 valores de $x$ (incluidos los bordes $1,\ 1.5,\ 3,\ 3^k$). En el modelo entero $T(n)=T(\lceil n/3\rceil)+T(\lfloor2n/3\rfloor)+n$, $T(1)=1$ (que conserva los tamaños, pues $\lceil n/3\rceil+\lfloor2n/3\rfloor=n$), $T(n)\ge n\lceil\log_3n\rceil$ para todo $2\le n\le10^6$. Numéricamente $T(n)/(n\log_2n)$ es $1.209,\,1.168,\,1.148,\,1.137,\,1.129$ para $n=10^2,\dots,10^6$, bajando hacia $1/0.918\approx1.089$: entre las dos cotas, como debe ser.

---

## Ejercicio 5

**Enunciado.** Una versión de la selección reparte en menores que $x$ y mayores que $x$, sin cubeta de iguales. Si $k$ es el número de menores devuelve $x$; si es menor, sigue en los menores; si no, sigue en los mayores con $k$ menos los menores menos 1. Pasa miles de pruebas con elementos distintos. Construye la entrada más corta en la que falla y explica qué hace la cubeta de iguales de la §9 que esta versión no hace.

### La versión (mismo pivote que la §9)

```python
def seleccionar_sin_iguales(A, k, cuenta, g=5):
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]          # caso base de la §9
    x = pivote(A, cuenta, g)                         # mediana de medianas
    menores = [a for a in A if a < x]
    mayores = [a for a in A if a > x]                # «mayores que x»: estrictos
    if k == len(menores):
        return x
    if k < len(menores):
        return seleccionar_sin_iguales(menores, k, cuenta, g)
    return seleccionar_sin_iguales(mayores, k - len(menores) - 1, cuenta, g)
```

Con elementos distintos pasa 5 000 instancias al azar: `menores`, $\{x\}$ y `mayores` son una partición de $A$, y es lo que el código supone.

### La entrada más corta que falla: $n=6$

Con el caso base de la §9 (`len(A) <= 5` se resuelve ordenando), toda entrada de $n\le5$ se resuelve bien, así que la falla necesita $n\ge6$. Una búsqueda exhaustiva sobre todos los arreglos de longitud $n=1,\dots,6$ con alfabeto $\{0,1,2\}$ y todas las $k$ da: **0 fallos para $n\le5$ y 2 410 fallos entre las $729\cdot6$ combinaciones $(A,k)$ de $n=6$.**

- $A=[0,0,0,0,0,1]$, $k=1$: el pivote es $x=0$, `menores` $=[\,]$, `mayores` $=[1]$. Como $k=1\neq0$ y $1\not<0$, sigue en `mayores` con $k'=1-0-1=0$ y **devuelve 1**, pero el segundo menor es $\mathbf0$. Respuesta incorrecta sin ningún aviso.
- $A=[0,0,0,0,0,0]$, $k\ge1$: `mayores` queda vacío y el programa termina con **`IndexError`**.

(Si el caso base fuera solo $n=1$ y el pivote cualquier elemento, bastaría $A=[0,0]$, $k=1$, por el mismo mecanismo; con el caso base de la §9 el mínimo es $n=6$.)

### Qué hace la cubeta de iguales

Los elementos iguales a $x$ (aparte del pivote) no están en `menores` ni en `mayores`: **desaparecen**, pero sus posiciones en el orden siguen contando. Si $E$ es el conjunto de iguales, el $k$-ésimo menor de $A$ con $k\ge|{<}|+|E|$ es el $(k-|{<}|-|E|)$-ésimo de `mayores`; la versión con dos cubetas resta solo $|{<}|+1$, y se equivoca en $|E|-1$ posiciones. La §9 hace tres cosas bien:

1. **Cuenta bien:** devuelve $x$ si $k<|{<}|+|{=}|$, y si no sigue con $k-|{<}|-|{=}|$.
2. **Saca a todos los iguales del problema a la vez**, y no solo al pivote.
3. **Mantiene la cota de la §9** ($\le7n/10+6$ por lado), que cuenta los «mayores o iguales» y funciona justamente porque los iguales tienen cubeta propia.

El punto 3 se ve poniendo los iguales a un lado (una variante *correcta*, `mayores` $=$ todos los $\ge x$ salvo una copia de $x$). Sobre $n$ elementos iguales, el pivote no descarta nada más que a sí mismo:

| $n$ | cubeta de iguales (§9) | iguales a la derecha |
|---|---|---|
| 100 | 339 | 9 169 |
| 200 | 695 | 37 389 |
| 400 | 1 391 | 149 695 |
| 800 | 2 797 | 599 191 |

Lineal frente a cuadrático (el factor se cuadruplica al duplicar $n$). `codigo/ex5.py` reproduce todo, y la versión de la §9 es correcta en **todas** las entradas con $n\le8$ y alfabeto $\{0,1,2\}$.

---

## Ejercicio 6

**Enunciado.** Con grupos de 7, rehaz el conteo de la §9 y la recurrencia de la §10. ¿Sigue siendo lineal? ¿Cómo cambian la razón con que decrece el árbol y el trabajo por elemento de cada nivel?

### Conteo (§9 con $g=7$)

Hay $\lceil n/7\rceil$ medianas y $x$ es la mediana de ellas, así que al menos $\lceil\frac12\lceil n/7\rceil\rceil$ son $\ge x$. En un grupo de 7 ordenado, la mediana es el cuarto: **cada una arrastra 3 elementos más** $\ge$ ella, o sea 4 por grupo (en la §9 eran 3 con grupos de 5). Quitando, como allá, el grupo de $x$ y el último grupo (posiblemente incompleto):
$$4\Big(\Big\lceil\tfrac12\Big\lceil\tfrac n7\Big\rceil\Big\rceil-2\Big)\ \ge\ 4\Big(\frac n{14}-2\Big)=\frac{2n}7-8$$
elementos son $\ge x$. Entonces la cubeta de menores tiene a lo sumo $n-\big(\frac{2n}{7}-8\big)=\frac{5n}7+8$ elementos, y por simetría la de mayores también.

### Recurrencia (§10 con $g=7$)

$$T(n)\le T(\lceil n/7\rceil)+T(5n/7+8)+an.$$
Y $\frac17+\frac57=\frac67<1$: **sigue siendo lineal**.

- **Árbol.** El nivel $i$ trabaja a lo sumo $(6/7)^i\,an$ y $T(n)\le an\sum_i(6/7)^i=7an$.
- **Sustitución.** Probamos $T(n)\le cn$ por inducción fuerte. Para $n<126$, $T(n)$ es una constante y basta tomar $c$ grande. Para $n\ge126$, suponiendo $T(m)\le cm$ para $m<n$:
$$T(n)\le c\Big(\frac n7+1\Big)+c\Big(\frac{5n}7+8\Big)+an=\frac{6cn}7+9c+an\ \le\ cn\iff c\Big(\frac n7-9\Big)\ge an.$$
Con $n\ge126$, $\frac n7-9\ge\frac n{14}$ (equivale a $n\ge126$), así que basta $c\ge14a$. ∎

### Fórmula general en $g$

Repitiendo el conteo para $g$ impar (cada grupo aporta $\frac{g+1}2$ elementos $\ge x$): la cubeta mayor tiene a lo sumo $\frac{3g-1}{4g}n+O(1)$ elementos y la suma de fracciones es
$$\frac1g+\frac{3g-1}{4g}=\frac{3(g+1)}{4g},$$
que es $<1$ **si y solo si $g>3$**:

| $g$ | 3 | 5 | 7 | 9 | 11 |
|---|---|---|---|---|---|
| suma de fracciones | $1$ | $9/10$ | $6/7$ | $5/6$ | $9/11$ |
| lado grande | $2/3$ | $7/10$ | $5/7$ | $13/18$ | $8/11$ |

Con $g=3$ no hay margen (error plantado de la §11); $g=5$ es el primer grupo impar que funciona.

### Cómo cambian la razón y el trabajo por elemento

- **Razón con que decrece el árbol:** de $9/10$ a $6/7$. El árbol decrece más rápido y la suma geométrica baja de $10an$ a $7an$. En la recurrencia exacta de la §10 con $a=1$:

| $n$ | $g=3$ | $g=5$ | $g=7$ | $g=9$ |
|---|---|---|---|---|
| $10^3$ | 5.05 | 4.18 | 3.96 | 3.84 |
| $10^5$ | 12.15 | 7.20 | 6.00 | 5.44 |
| $10^7$ | 19.37 | 8.66 | 6.66 | 5.85 |

(`T(n)/n`; con $g=7$ se verifica $T(n)\le14n$ para todo $n<30\,000$, con máximo $5.65$; la demostración da $c=14a$ y $n_0=126$, frente a $c=20a$ y $n_0=140$ de $g=5$.)

![T(n)/n con grupos de g](img/ej6_grupos.png)

- **Trabajo por elemento de cada nivel ($a$):** *sube*. Ordenar un grupo de $g$ con inserción cuesta hasta $\binom g2$ comparaciones, es decir $\frac{g-1}2$ por elemento: 2 para $g=5$, 3 para $g=7$. La tabla anterior cobra $a=1$ para todo $g$ y por eso **no mide esa ventaja**. Midiendo comparaciones reales por elemento (mediana de $n=16000$ elementos al azar): $g=3$: 12.30; $g=5$: 9.73; $g=7$: 9.91; $g=9$: 10.44; $g=11$: 11.38. El árbol baja más rápido pero cada nivel cuesta más, y el efecto neto es casi nulo ($g=5$ y $g=7$ empatan).

También se comprobó el conteo: sobre 3 000 repartos al azar con $g=7$ ninguno pasa de $5n/7+8$ (el peor con $n\ge200$ deja $0.565\,n$), y la entrada construida del capítulo ($g=7$, $n=1407$) deja $1003=0.713\,n$ en un lado: la cota $5/7=0.714$ se alcanza.

---

## Ejercicio 7

**Enunciado.** Con el parámetro `umbral` de Karatsuba, mide para varios umbrales y varios $n$ cuál es el mejor en tu máquina. ¿Coincide con el cruce de la figura de la §5? ¿Por qué no tendría que coincidir?

### Mediciones (esta máquina, mínimo de 3–5 repeticiones, milisegundos)

| $n$ | escolar | $u=1$ | 2 | 4 | 8 | 16 | 32 | 64 | 128 |
|---|---|---|---|---|---|---|---|---|---|
| 16 | **0.02** | 0.39 | 0.19 | 0.06 | 0.03 | | | | |
| 32 | **0.07** | 1.23 | 0.52 | 0.24 | 0.13 | 0.09 | | | |
| 64 | 0.30 | 3.45 | 1.49 | 0.74 | 0.44 | 0.31 | **0.26** | | |
| 128 | 1.16 | 10.44 | 4.71 | 2.38 | 1.39 | 1.01 | **0.85** | 0.91 | |
| 256 | 4.92 | 31.33 | 14.29 | 7.19 | 4.26 | 3.18 | **2.72** | 2.85 | 3.61 |
| 512 | 21.1 | 94.46 | 46.3 | 21.57 | 12.92 | 9.62 | **8.64** | 9.05 | 10.74 |
| 1024 | 90.21 | 285.14 | 131.1 | 68.3 | 40.53 | 29.96 | **26.56** | 27.41 | 31.57 |

![Mapa de tiempos relativos y equilibrio de un nivel](img/ej7_umbral.png)

*Figura.* A la izquierda, tiempo de Karatsuba con cada umbral dividido por el de la escolar (verde: gana Karatsuba; ★: mejor umbral del $n$; en $n=16$ y $32$ el ★ marca el mejor Karatsuba, pero la escolar gana). A la derecha, el punto de equilibrio de **un solo nivel** de recursión.

**Resultado.** El mejor umbral es **32 para todo $n\ge64$**, y es plano entre 16 y 64 (en $n=1024$: $29.96,\ 26.56,\ 27.41$ ms). Para $n$ pequeño, el mejor es «no recursar» ($n=16,32$: la escolar). Con `umbral=16` la razón escolar/Karatsuba es $0.86,\ 0.97,\ 1.16,\ 1.55,\ 2.19,\ 3.01$ para $n=32,\dots,1024$: **el cruce de la §5 con umbral 16 cae entre 64 y 128**, mientras que el del mejor Karatsuba cae entre 32 y 64.

### ¿Por qué no tiene que coincidir?

1. **Son dos cantidades distintas.** El *cruce* de la figura compara el algoritmo entero con umbral 16 fijo contra la escolar, en función de $n$. El *mejor umbral* es el tamaño donde un nivel más de recursión deja de compensar. Eso se mide aparte: un nivel de Karatsuba contra la escolar (panel derecho) se equilibra en $s^*\approx40$ dígitos, y el mejor umbral (32) queda justo al lado. Con umbral 16, el algoritmo gasta niveles entre 16 y 40 donde recursar *pierde* ($1.39\times$ a 16, $1.05\times$ a 32), y por eso el cruce tarda más ($n\approx128$) que con el mejor umbral ($n\approx64$).
2. **Los tamaños de hoja no son $u$.** Con acarreo (§4), una llamada de tamaño $n$ pasa a $\lceil n/2\rceil+1$, y las hojas quedan entre $\approx u/2$ y $u+1$. Si $n/2^k$ cae justo por encima o por debajo del umbral, se ejecuta un nivel más o uno menos: el mejor umbral depende de $n$ a saltos (para $n=16,32,64$ es $8,16,32$; luego se estabiliza).
3. **Es una medida de esta máquina y de este intérprete.** Cada llamada crea listas, suma, resta y desplaza (§5); el costo por llamada frente al de una multiplicación de un dígito es una constante de Python y de la memoria. En CPython real el umbral está en 70 dígitos de 30 bits (§5). Y se toma el mínimo de pocas repeticiones, así que las diferencias de menos de 10 % (como $26.56$ frente a $27.41$) son ruido.

Para repetir en tu máquina: `python3 ex7.py 16,32,64,128,256 5`, `python3 ex7.py 512,1024 3` y `python3 ex7b.py` (en `codigo/`).

---

## Ejercicio 8

**Enunciado.** Una inversión de $A$ es un par $i<j$ con $A[i]>A[j]$. Cuéntalas en $O(n\log n)$, y demuestra que el paso de combinar cuenta bien las que cruzan de una mitad a la otra.

### Algoritmo (mergesort que cuenta)

```python
def contar_inversiones(A):
    """Devuelve (A ordenado, número de inversiones) en O(n log n)."""
    n = len(A)
    if n <= 1:
        return list(A), 0
    m = n // 2
    L, invL = contar_inversiones(A[:m])
    R, invR = contar_inversiones(A[m:])
    S, cruzan, p, q = [], 0, 0, 0
    while p < len(L) and q < len(R):
        if L[p] <= R[q]:                  # empate: sale primero L; un empate NO es inversión
            S.append(L[p]); p += 1
        else:                             # R[q] < L[p]: R[q] forma inversión con L[p:], len(L)-p elementos
            S.append(R[q]); q += 1
            cruzan += len(L) - p
    S += L[p:] + R[q:]
    return S, invL + invR + cruzan
```

### Correctitud (inducción sobre $n$)

**Descomposición.** Todo par $i<j$ está en uno de tres casos: ambos en la mitad izquierda, ambos en la derecha, o $i$ a la izquierda y $j$ a la derecha (las posiciones de la izquierda preceden a las de la derecha). Así
$$\text{inv}(A)=\text{inv}(A_L)+\text{inv}(A_R)+\text{cruzan},\qquad \text{cruzan}=\#\{(l,r)\in A_L\times A_R:\ l>r\}.$$
Por hipótesis de inducción las llamadas recursivas devuelven $\text{inv}(A_L)$, $\text{inv}(A_R)$ y las mitades ordenadas $L$, $R$. Como el cruce solo depende de los **multiconjuntos** de las mitades, no del orden interno, se puede calcular sobre $L$ y $R$ ordenados.

**El paso de combinar cuenta exactamente `cruzan`.** Cada elemento $r=R[q]$ se cuenta una sola vez: justo cuando sale a $S$. En ese momento, $L[p]>R[q]$ (rama `else`) y:

- **Los restantes de $L$ son todos mayores que $r$.** $L$ es ascendente, luego $L[p]\le L[p+1]\le\dots$, y todos son $\ge L[p]>r$. Son $|L|-p$ elementos.
- **Los de $L$ ya emitidos no lo son.** Un $L[p']$ con $p'<p$ salió en una comparación con algún $R[q']$ con $q'\le q$ y en la rama `if`: $L[p']\le R[q']\le R[q]$ (por $R$ ascendente). Como $L[p']\le r$, **no** forma inversión con $r$ (el empate no cuenta, pues la inversión exige $>$ estricto: de ahí el `<=` y que en un empate salga primero $L$).

Entonces $r$ forma inversión exactamente con los $|L|-p$ elementos restantes de $L$. Cuando uno de los dos arreglos se agota, los elementos que quedan de $R$ no se cuentan: eso ocurre solo si $L$ se agotó ($p=|L|$), y entonces cada uno aportaría $|L|-p=0$. Sumando sobre todos los $r\in R$ se obtiene $\sum_r\#\{l\in L:l>r\}=\text{cruzan}$. Además `S` queda ordenado (es el merge de mergesort), lo que mantiene la hipótesis de inducción. ∎

### Complejidad

El combinar hace $O(n)$ trabajo (una pasada, cada elemento sale una vez), así que
$$T(n)=2T(n/2)+O(n)\ \Longrightarrow\ T(n)=\Theta(n\log n)$$
(caso $r=1$ de la §6, igual que mergesort).

### Comprobación

`codigo/ex8.py`: coincide con la fuerza bruta $O(n^2)$ en 3 000 arreglos al azar con muchos repetidos (alfabetos de 2, 5 y $10^6$ valores), en **las 720 permutaciones de 6 elementos**, y en los extremos ($n=0$, ordenado $\to0$, invertido $\to\binom n2$, todos iguales $\to0$). El ejemplo $[2,4,1,3,5]$ da 3 (los pares $(2,1),(4,1),(4,3)$).

| $n$ | comparaciones | $n\log_2n$ | cociente | mergesort (s) | fuerza bruta (s) |
|---|---|---|---|---|---|
| 1 024 | 8 938 | 10 240 | 0.873 | 0.0013 | 0.0157 |
| 4 096 | 44 019 | 49 152 | 0.896 | 0.0063 | 0.2611 |
| 65 536 | 965 560 | 1 048 576 | 0.921 | 0.14 | — |
| 1 048 576 | 19 645 688 | 20 971 520 | 0.937 | 3.34 | — |

![Conteo de inversiones](img/ej8_inversiones.png)

---

## Ejercicio 9

**Enunciado.** Dados dos arreglos ordenados de largo $n$, encuentra el $k$-ésimo menor de su unión en $O(\log n)$ comparaciones, con su recurrencia.

### Idea

Con la convención del capítulo ($k=0$ es el mínimo) sea $K=k+1$. En cada paso se compara **una vez** $A[i-1]$ con $B[j-1]$, donde $i=\min(|A|,\lfloor K/2\rfloor)$ y $j=\min(|B|,\lfloor K/2\rfloor)$, y se descartan los $i$ primeros de $A$ (si $A[i-1]\le B[j-1]$) o los $j$ primeros de $B$, restando lo descartado de $k$.

```python
def kesimo(A, B, k):
    """k-ésimo menor (k = 0 es el mínimo) de la unión de A y B ordenados."""
    a0, b0 = 0, 0                                  # A[a0:] y B[b0:] siguen en juego
    while True:
        la, lb = len(A) - a0, len(B) - b0
        if la == 0: return B[b0 + k]
        if lb == 0: return A[a0 + k]
        if k == 0:  return min(A[a0], B[b0])
        K = k + 1
        i, j = min(la, K // 2), min(lb, K // 2)
        if A[a0 + i - 1] <= B[b0 + j - 1]:
            a0 += i; k -= i                        # estos i están entre los k menores
        else:
            b0 += j; k -= j
```

### Correctitud

Para romper empates se ordena la unión por (valor, origen $A<B$, posición): un orden total donde el $k$-ésimo es único.

**Lo que se descarta está antes del objetivo.** Si $A[i-1]\le B[j-1]$, los elementos que preceden a $A[i-1]$ en ese orden son: $i-1$ de $A$, y de $B$ solo los $B[t]<A[i-1]\le B[j-1]$, es decir $t<j-1$ (a lo sumo $j-1$). Su posición es, entonces,
$$\le(i-1)+(j-1)\le2\lfloor K/2\rfloor-2\le K-2=k-1<k.$$
Así $A[i-1]$, y con él $A[0..i-1]$, están **estrictamente antes** de la posición $k$: descartar esos $i$ elementos corre el objetivo a la posición $k-i$. El caso $A[i-1]>B[j-1]$ es simétrico: ahora $A[t]\le B[j-1]<A[i-1]$ obliga $t<i-1$ y la cuenta es la misma. La condición «$i,j\ge1$» vale porque $K\ge2$ y ninguna lista está vacía.

### Recurrencia y costo

Cada vuelta hace **una** comparación, y hay dos casos:

- Si se descartan $\lfloor K/2\rfloor$ elementos, $K$ pasa a $K-\lfloor K/2\rfloor=\lceil K/2\rceil$.
- Si se descartan $i=|A|<\lfloor K/2\rfloor$ (todo $A$, porque era más corta), la vuelta siguiente termina sin comparar, pues $A$ queda vacío. Ambas listas no pueden ser cortas a la vez: $|A|+|B|\ge K$.

Cuando $K=1$, queda una comparación. Luego
$$T(K)\le T(\lceil K/2\rceil)+1,\quad T(1)=1\ \Longrightarrow\ T(K)\le\lceil\log_2K\rceil+1.$$
Es el caso $a=1,\ b=2,\ d=0$ ($r=1$) de la §6: $\Theta(\log K)$. Como $K\le2n$: $\boxed{T\le\lceil\log_2 2n\rceil+1=\log_2n+O(1)}$ comparaciones, $O(\log n)$. Para la mediana ($k=n-1$) la recurrencia es $T(n)=T(n/2)+1$. ∎

### Comprobación

`codigo/ex9.py`: correcto en **127 008** casos exhaustivos (largos 0..5, alfabeto 4, todas las $k$, con repetidos) y en 20 000 pares al azar con largos distintos y repetidos, con 0 violaciones de $\lceil\log_2K\rceil+1$. El máximo medido para dos arreglos de largo $n$ **alcanza** la cota: $3,4,6,10,14,18,22$ para $n=2,4,16,2^8,2^{12},2^{16},2^{20}$, es decir $\log_2n+2$.

![Comparaciones del k-ésimo de dos arreglos](img/ej9_comparaciones.png)

---

## Ejercicio 10 ★

**Enunciado.** Toom-3 parte cada número en tres, $x=x_2\cdot10^{2m}+x_1\cdot10^m+x_0$, y calcula el producto con 5 productos de un tercio del tamaño. Escribe la recurrencia y su exponente, y compáralo con el de Karatsuba. Explica por qué no alcanzan 4 productos con la misma idea de evaluar e interpolar.

### Recurrencia y exponente

Con $m=\lceil n/3\rceil$, los cinco productos son de números de a lo sumo $m+1$ dígitos (las sumas y combinaciones pueden acarrear uno, como en la §4), y las evaluaciones, la interpolación y la recomposición cuestan $O(n)$ (sumas, restas y divisiones exactas por las constantes 2 y 6):
$$T(n)\le5\,T(\lceil n/3\rceil+1)+cn.$$
Con el mismo cambio de variable $S(n)=T(n+2)$ y la monotonía de la §4 se reduce a $S(n)\le5S(\lceil n/3\rceil)+c(n+2)$, con $T(n)$ constante para $n\le4$ (la recursión baja a tamaño $\le2$ en dos niveles). El Teorema Maestro con $a=5$, $b=3$, $d=1$ da $r=5/3>1$: manda el trabajo en las hojas.
$$\boxed{T(n)=\Theta\big(n^{\log_35}\big)\approx\Theta(n^{1.465})}$$
frente a $\log_23\approx1.585$ de Karatsuba: Toom-3 gana un factor $n^{0.12}$ asintóticamente.

### Cómo se calculan los 5 productos

Los números son polinomios de grado 2 en $t=10^m$: $X(t)=x_2t^2+x_1t+x_0$ e $Y(t)$ igual, y el producto $P(t)=X(t)Y(t)=p_0+p_1t+p_2t^2+p_3t^3+p_4t^4$ tiene **grado 4**. El resultado buscado es $P(10^m)$. Se evalúa $P$ en $t=0,\,1,\,-1,\,-2,\,\infty$ (el valor en $\infty$ es el coeficiente líder $x_2y_2$), cinco productos recursivos:
$$r_0=x_0y_0,\ \ r_1=(x_0{+}x_1{+}x_2)(y_0{+}y_1{+}y_2),\ \ r_{-1}=(x_0{-}x_1{+}x_2)(y_0{-}y_1{+}y_2),$$
$$r_{-2}=(x_0{-}2x_1{+}4x_2)(y_0{-}2y_1{+}4y_2),\ \ r_\infty=x_2y_2.$$
Interpolando (se despeja de $r_1\pm r_{-1}$ y de $r_{-2}=p_0-2p_1+4p_2-8p_3+16p_4$):
$$p_0=r_0,\quad p_4=r_\infty,\quad p_2=\frac{r_1+r_{-1}}2-r_0-r_\infty,$$
$$t=\frac{r_1-r_{-1}}2\ (=p_1+p_3),\qquad u=r_{-2}-p_0-4p_2-16p_4\ (=-2p_1-8p_3),$$
$$p_3=-\frac{u+2t}6,\qquad p_1=t-p_3,$$
y el resultado es $\sum_ip_i\,10^{im}$. Todas las divisiones son exactas.

**Comprobación** (`codigo/ex10.py`): coincide con el `*` de Python en 3 000 pares al azar y en casos borde ($0$, $10^{30}-1$, …). Ejemplo con $x=123\,456\,789$, $y=987\,654\,321$ ($m=3$): $r=(253269,\ 2684016,\ 298224,\ 1092609,\ 121401)$ y se recuperan $p=(253269,\ 662382,\ 1116450,\ 530514,\ 121401)$, que coinciden con la convolución directa.

### Comparación medida

Multiplicaciones de un dígito sobre números al azar de $n=3^k$ dígitos (la base de Toom-3 es la escolar para $n\le2$):

| $n$ | $n^2$ | Karatsuba | Toom-3 | $K/n^{1.585}$ | $T_3/n^{1.465}$ |
|---|---|---|---|---|---|
| 9 | 81 | 69 | 64 | 2.12 | 2.56 |
| 27 | 729 | 383 | 325 | 2.06 | 2.60 |
| 81 | 6 561 | 2 259 | 1 715 | 2.13 | 2.74 |
| 243 | 59 049 | 11 983 | 8 637 | 1.98 | 2.76 |
| 729 | 531 441 | 70 269 | 42 334 | 2.04 | 2.71 |
| 2 187 | 4 782 969 | 411 763 | 210 697 | 2.09 | 2.70 |

Las dos últimas columnas se quedan casi quietas: los exponentes $1.585$ y $1.465$ describen bien los datos. La pendiente local entre $n=3^k$ y $3^{k+1}$ es $1.52$–$1.62$ para Karatsuba y $1.45$–$1.51$ para Toom-3.

![Toom-3 frente a Karatsuba](img/ej10_toom.png)

Esto cuenta multiplicaciones de un dígito; no medí segundos. Como en el ejercicio 7, en tiempo real pesarían las constantes de la evaluación y la interpolación.

### Por qué no alcanzan 4 productos

$P$ tiene grado 4, luego **5 coeficientes** desconocidos $p_0,\dots,p_4$. Cada producto $X(t_i)Y(t_i)$ entrega **un valor** de $P$, una ecuación lineal. Con 4 puntos $t_1,\dots,t_4$ el sistema es de $4$ ecuaciones con $5$ incógnitas: hay una familia entera de polinomios de grado $\le4$ con los mismos 4 valores. En concreto, $q(t)=\prod_i(t-t_i)$ (no nulo, de grado 4) vale 0 en los cuatro puntos, y $P$ y $P+q$ son indistinguibles con esos valores y tienen coeficientes distintos. Un polinomio de grado $\le d$ queda determinado por $d+1$ valores y por menos no: aquí hacen falta $5=2\cdot3-1$.

### Generalización

Partir en $k$ pedazos da polinomios de grado $k-1$, producto de grado $2k-2$ y por tanto $2k-1$ productos; el exponente es $\log_k(2k-1)$:

| $k$ | 2 (Karatsuba) | 3 (Toom-3) | 4 | 5 | 8 | 16 | 64 |
|---|---|---|---|---|---|---|---|
| productos | 3 | 5 | 7 | 9 | 15 | 31 | 127 |
| exponente | 1.585 | 1.465 | 1.404 | 1.365 | 1.302 | 1.239 | 1.165 |

Tiende a 1 cuando $k\to\infty$, pero la interpolación ($(2k-1)\times(2k-1)$ con coeficientes racionales) y las constantes crecen, y por eso en la práctica se usan $k$ pequeños. Karatsuba es el caso $k=2$ con los puntos $0,1,\infty$ ($bd$, $(a+b)(c+d)$, $ac$); el límite de la idea, evaluando en raíces de la unidad, es la FFT del capítulo 7. (Es un resultado conocido de la complejidad bilineal que $2k-1$ productos son también el mínimo para *cualquier* algoritmo bilineal, no solo para evaluar e interpolar; no se usa aquí.) ∎

---

## Apéndice: archivos de código

Todo en `codigo/`; se ejecuta con `python3 <archivo>` desde esa carpeta (las figuras se escriben en `../img/`).

| archivo | qué hace |
|---|---|
| `capitulo6_funciones.py` | funciones del capítulo, extraídas tal cual de `notas.md` (`karatsuba`, `escolar`, `pivote`, `seleccionar`, `cota`, `construida`, …) |
| `ex1.py`, `fig1.py` | traza del árbol de Karatsuba para $1234\times5678$ y su figura |
| `ex23.py` | verificación exacta de $T(2^L)=2^L(1+H_L)$ y de $T(2^{2^k})=2^k(k+1)$ |
| `ex4.py` | cotas del árbol de $T(n/3)+T(2n/3)+n$, modelo real y entero |
| `ex5.py` | selección sin cubeta de iguales; búsqueda exhaustiva de la entrada mínima; variante cuadrática |
| `ex6.py` | grupos de 7, fórmula en $g$, recurrencia y comparaciones medidas |
| `ex7.py`, `ex7b.py` | tiempos por umbral y equilibrio de un nivel (`tiempos_*.json`, `equilibrio_un_nivel.json`) |
| `ex8.py` | conteo de inversiones, pruebas y escalado |
| `ex9.py` | $k$-ésimo de dos arreglos ordenados, pruebas exhaustivas y cota de comparaciones |
| `ex10.py` | Toom-3, interpolación, conteos frente a Karatsuba |
| `figs_dyv.py` | las demás figuras de `img/` |
