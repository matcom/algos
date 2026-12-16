# Conferencia 2: el oficio algorítmico — Soluciones de los ejercicios

Diseño y Análisis de Algoritmos · Ciencia de la Computación · MatCom · 2026

> **Cómo está hecho.** Las soluciones usan solo lo que está en la conferencia (más resultados elementales que se demuestran aquí). Todo lo que se puede comprobar con código está comprobado: el script completo es `verificacion_c2.py` (también va en el apéndice) y las figuras están en `img/`. Para que las figuras se vean, deja esta carpeta `img/` junto al `.md`.
>
> **Notación.** $L$ es la recta de corte, $\delta=\min(\delta_I,\delta_D)$, y "orden por $y$" es el orden de la franja que usa el algoritmo de la sección 7.

**Resumen de resultados**

| # | Resultado |
|---|---|
| 1 | Siempre existe un par mínimo consecutivo. Si $d_{\min}>0$, *todos* los pares mínimos son consecutivos. Con $d_{\min}=0$ puede haber uno no consecutivo (por ejemplo $0,0,0$). |
| 2 | Cada lado de $L$ admite a lo sumo **3** puntos, no 4. Por tanto basta mirar **5** vecinos, y 5 no se puede mejorar *para el lema tal como está enunciado*. |
| 3 | En $\mathbb R^3$ la franja es una losa infinita en la tercera coordenada. Para toda constante $c$ hay una entrada con el par más cercano a más de $c$ posiciones. |
| 4 | Falla la reducción a la franja (el único caso de la sección 5) y el empaquetamiento. El diámetro se calcula con la envolvente convexa. |
| 5 | La reducción a la franja sobrevive. **El lema de la franja no**: los puntos del mismo color pueden amontonarse. |
| 6 | $\mathbb E[\text{reconstrucciones}]=2(H_n-\tfrac32)$ exacto. Medido: 11.8, 16.4 y 21.9, frente a 11.97, 16.58 y 21.18. Barajar no cambia nada con puntos i.i.d. |
| 7 | Puntos en una recta con huecos decrecientes, insertados en orden creciente: $n-2$ reconstrucciones y trabajo $\sim n^2/2$. Lo improbable es el **orden**, no la entrada. |
| 8 | No hay reducción "natural" inversa que conserve la respuesta. De haber una barata, ED y CP serían equivalentes: los algoritmos se transferirían en un sentido y las cotas en el otro. |

---

## Ejercicio 1

**Enunciado.** Demuestra formalmente el lema de la sección 3, cubriendo el caso de empates: si hay varios pares mínimos, ¿la demostración sigue funcionando?

**Planteamiento.** Sean $x_1\le x_2\le\dots\le x_n$ con $n\ge2$. Para $i<j$ sea $d(i,j)=x_j-x_i\ge0$, y $d^*=\min_{i<j}d(i,j)$.

La frase "el par más cercano es consecutivo" tiene dos lecturas. La demostración de la conferencia prueba la primera.

- **(A)** Existe un par mínimo consecutivo.
- **(B)** *Todo* par mínimo es consecutivo.

### (A) Existe un par mínimo consecutivo — verdadero siempre

Entre todos los pares mínimos elijo $(i,j)$ con $j-i$ **mínimo**. Si fuera $j>i+1$, entonces $i<i+1<j$ y, por estar ordenada la sucesión, $x_i\le x_{i+1}$. Luego
$$d(i+1,j)=x_j-x_{i+1}\ \le\ x_j-x_i=d^*.$$
Pero $(i+1,j)$ es un par de índices distintos, así que $d(i+1,j)\ge d^*$. Por tanto $d(i+1,j)=d^*$: es un par mínimo con $j-(i+1)<j-i$, lo que contradice la elección. Luego $j=i+1$. ∎

**Observaciones sobre la demostración de la conferencia.**

1. Funciona con empates, porque solo usa "$\le$" ("al menos tan cercano"), nunca "$<$".
2. La frase "repitiendo el argumento" necesita que el proceso termine. Elegir el par con $j-i$ mínimo lo hace explícito: el índice $j-i$ es un natural que baja estrictamente.

### (B) Todo par mínimo es consecutivo — verdadero solo si $d^*>0$

Si $d^*>0$ y $(i,j)$ es mínimo con $j>i+1$, entonces
$$d^*=d(i,j)=d(i,i+1)+d(i+1,j)\ \ge\ d^*+d^*=2d^*,$$
porque $(i,i+1)$ y $(i+1,j)$ son pares y valen al menos $d^*$. Esto implica $d^*\le0$, una contradicción. ∎

Si $d^*=0$ (valores repetidos), (B) puede fallar: en $0,0,0$ el par $(x_1,x_3)$ es mínimo y no es consecutivo.

### Consecuencia para el algoritmo

El algoritmo calcula $\min_i (x_{i+1}-x_i)$. Cada hueco es un par, así que es $\ge d^*$, y por (A) alguno vale exactamente $d^*$. Entonces devuelve $d^*$ y un par mínimo válido, **con o sin empates**.

**Comprobación** (20 000 listas aleatorias de 2 a 8 enteros en $[0,6]$): (A) se cumplió siempre. (B) se cumplió siempre que $d^*>0$. Hubo 4 495 listas con $d^*=0$ y un mínimo no consecutivo.

---

## Ejercicio 2

**Enunciado.** El lema de la franja da 7, y en la figura 6 basta mirar 3. Mejora la constante con el mismo tipo de argumento: ¿cuántos puntos a distancia al menos $\delta$ entre sí caben de cada lado de $L$ dentro del rectángulo?

**Respuesta.** A lo sumo **3** por lado (la conferencia cuenta 4). Entonces $R$ tiene a lo sumo 6 puntos y **basta comparar con los 5 siguientes**. Con 5 no se puede mejorar el lema.

![Seis puntos en el rectángulo](img/c2_ej2_seis_puntos.png)

*Figura.* Una configuración con 6 puntos y $p$, $q$ a 5 posiciones.

### Paso 0: del conteo de puntos a posiciones

Sean $p,q$ en la franja con $d(p,q)<\delta$ y $p$ antes que $q$ en el orden por $y$, así que $p_y\le q_y$. Sea $S$ el conjunto de puntos de la franja con $y\in[p_y,q_y]$. Todo punto que está entre $p$ y $q$ en el orden tiene $y$ en ese intervalo, luego
$$\text{pos}(q)-\text{pos}(p)\ \le\ |S|-1 .$$
Como $q_y-p_y\le d(p,q)<\delta$, cada punto de $S$ está en $|x-L_x|<\delta$ y $y\in[p_y,\,p_y+\delta)$.

Los puntos de $S$ del lado izquierdo ($x\le L_x$) están en la caja **semiabierta**
$$B_I=(L_x-\delta,\,L_x]\times[p_y,\,p_y+\delta).$$
Los del lado derecho están en $B_D=[L_x,\,L_x+\delta)\times[p_y,\,p_y+\delta)$, que es la reflexión de $B_I$. Dentro de cada lado, los puntos están a distancia $\ge\delta$ entre sí por definición de $\delta_I$ y $\delta_D$. **Entre lados no hay restricción.**

Basta probar:

> **Lema.** En $(0,1]\times[0,1)$ no caben 4 puntos con distancias mutuas $\ge 1$. (Escalamos $\delta=1$; $B_D$ se reduce a este caso reflejando $x$.)

### Paso 1: a lo sumo 4

Dividimos el cuadrado cerrado $[0,1]^2$ en 4 cuadrados cerrados de lado $\tfrac12$. Su diámetro es $\tfrac{\sqrt2}{2}<1$, así que cada uno contiene a lo sumo un punto (este es el empaquetamiento de la conferencia).

Si hubiera 4 puntos, contando incidencias punto–cuadrado:
$$4\ \le\ \#\{\text{incidencias}\}\ \le\ 4 .$$
Por tanto cada punto está en **exactamente un** cuadrado (ninguno sobre las rectas $x=\tfrac12$, $y=\tfrac12$) y cada cuadrado tiene exactamente uno.

### Paso 2: 4 puntos obligan a las 4 esquinas

Llamo $A,B,C,D$ a los puntos de los cuadrados inferior-izquierdo, inferior-derecho, superior-izquierdo y superior-derecho. Defino ocho números en $[0,\tfrac12)$:
$$\alpha=x_A,\ \alpha'=x_C,\ \beta=1-x_B,\ \beta'=1-x_D,\qquad \gamma=y_A,\ \gamma'=y_B,\ \eta=1-y_C,\ \eta'=1-y_D .$$

Para cada par tenemos una desigualdad. Por ejemplo, de $|AB|\ge1$:
$$(1-\alpha-\beta)^2+(\gamma'-\gamma)^2\ge1.$$
Como $(1-t)^2=1-t(2-t)$ y $2-t\ge1$ para $t=\alpha+\beta\in[0,1)$, resulta $(\gamma'-\gamma)^2\ge(\alpha+\beta)(2-\alpha-\beta)\ge\alpha+\beta$. Las otras tres desigualdades salen igual:

$$(\gamma'-\gamma)^2\ge\alpha+\beta,\qquad(\eta'-\eta)^2\ge\alpha'+\beta',\qquad(\alpha'-\alpha)^2\ge\eta+\gamma,\qquad(\beta'-\beta)^2\ge\eta'+\gamma'.$$

Sea $M$ el máximo de los ocho números ($M<\tfrac12$). Para $u,v\ge0$ se tiene $|u-v|\le\max(u,v)\le M$, así que cada una de las cuatro sumas es $\le M^2$. Como los sumandos son $\ge0$, **cada uno de los ocho números es $\le M^2$**. En particular $M\le M^2$, y como $0\le M<1$, resulta $M=0$.

Entonces los ocho números son 0: los 4 puntos son exactamente las esquinas del cuadrado. Pero entonces $x_A=\alpha=0$, y el cuadrado $(0,1]\times[0,1)$ no contiene esa esquina (ni la $(0,1)$). Contradicción. ∎

(En el cuadrado cerrado el argumento prueba que 4 puntos a distancia $\ge1$ son necesariamente las 4 esquinas. En la caja de la franja, que es semiabierta porque la franja es $|x-L_x|<\delta$ estricta y $q_y<p_y+\delta$, las esquinas faltan.)

### Paso 3: conclusión

Cada lado aporta a lo sumo 3 puntos, así que $|S|\le 6$ y
$$\text{pos}(q)-\text{pos}(p)\le 5 .$$
Basta comparar cada punto de la franja con los **5** siguientes (en lugar de 7).

### Paso 4: 5 no se puede mejorar para el lema

Hay 3 puntos a distancia $\ge\delta$ dentro de una caja semiabierta: un triángulo equilátero de lado $\delta$ girado $15^\circ$ tiene caja envolvente de $0{,}966\,\delta\times0{,}966\,\delta$, menor que $\delta\times\delta$. Pongo uno a cada lado de $L$, el derecho como giro de $180^\circ$ del izquierdo (con $\delta=1$):

- Izquierdo: $(0,0)=p$, $(-0{,}966;\,0{,}259)$, $(-0{,}259;\,0{,}966)$.
- Derecho: $(x,y)\mapsto(-x,\,0{,}966-y+0{,}002)$, con $q=(0;\,0{,}968)$.

**Salida del código:**
```text
triángulo izq: lados [1.0, 1.0, 1.0], ancho 0.9659, alto 0.9659
triángulo der: lados [1.0, 1.0, 1.0], ancho 0.9659, alto 0.9659
delta_I = 1.000000, delta_D = 1.000000, delta = 1.000000, puntos en la franja: 6
d(p,q) = 0.9679 < delta;  posiciones en el orden por y: p -> 0,  q -> 5  (diferencia 5)
```
Los seis puntos están en la franja, $d(p,q)=0{,}968<\delta$ y las posiciones difieren en **5**. El lema con constante 4 es falso.

**Matiz.** En este ejemplo el par más cercano *global* no es $(p,q)$: $p$ tiene otro vecino cruzado mucho más cerca y adyacente en el orden. Que 5 sea óptimo es una afirmación sobre el lema ("todo par a distancia $<\delta$"), no sobre cuántos vecinos necesita el algoritmo para ser correcto.

---

## Ejercicio 3

**Enunciado.** Par más cercano en $\mathbb R^3$, cortando por un plano. ¿En qué se convierte la franja? Explica por qué ordenar la franja por una coordenada y mirar un número constante de vecinos ya no alcanza.

### La franja es una losa

Cortamos por el plano $L:\ x=L_x$. Un par cruzado a distancia $<\delta$ tiene ambos puntos con $|x-L_x|<\delta$ (la misma cuenta de la sección 5). La **franja** es ahora la **losa** $\{|x-L_x|<\delta\}$: ancho $2\delta$ en $x$, e **infinita en $y$ y en $z$**.

### Por qué falla el argumento

En $\mathbb R^2$ la ventana $[p_y,p_y+\delta]$ del orden por $y$ recorta el rectángulo $2\delta\times\delta$, que es **acotado** y por eso admite un número acotado de puntos a distancia $\ge\delta$ (empaquetamiento). En $\mathbb R^3$ la misma ventana recorta $2\delta\times\delta\times\mathbb R$, una columna **infinita en $z$**. Dentro caben tantos puntos como se quiera a distancia $\ge\delta$ (basta ponerlos con paso $\delta$ en $z$), y nada acota la distancia en posiciones entre un punto y su vecino cruzado.

Es la dificultad del calentamiento: un orden total de $\mathbb R^k$ no conserva la cercanía. Ordenar por $y$ resuelve una de las dos coordenadas libres, y la otra queda sin control.

### Construcción explícita

Dado $k$ y $\tau\in(0,\tfrac12)$:

- $p=(0,0,0)$ y $q=(0,\tau,0)$.
- Rellenos a la izquierda: $a_j=(-\tau,\ y_j,\ j)$ para $j=1,\dots,k-1$.
- Rellenos a la derecha: $b_j=(+\tau,\ y'_j,\ j)$ para $j=1,\dots,k-1$.
- Todos los $y_j,y'_j$ son distintos y están en $(0,\tau)$.

![Losa y orden por y](img/c2_ej3_losa.png)

**Propiedades.**

1. Dentro de cada lado los puntos están separados por $\ge1$ (paso $1$ en $z$), luego $\delta\approx1>\tau$ y todo cae en la losa.
2. $d(p,q)=\tau$. Los pares $a_j b_j$ distan $\ge2\tau>\tau$ (la diferencia en $x$ es $2\tau$). Cualquier otro par distinto está a $\ge1>\tau$.
3. Por tanto $(p,q)$ es el **único** par más cercano.
4. En el orden por $y$: $p$ va primero, los $2(k-1)$ rellenos van en medio y $q$ va último, así que $p$ y $q$ están a $2k-1$ posiciones.

**Comprobación:**
```text
k=  5: n= 10  par mínimo = (p,q): True  dist 0.001 (siguiente 0.002062);  posiciones: p=0, q=9
k= 20: n= 40  par mínimo = (p,q): True  dist 0.001 (siguiente 0.002062);  posiciones: p=0, q=39
k=100: n=200  par mínimo = (p,q): True  dist 0.001 (siguiente 0.002062);  posiciones: p=0, q=199
```
Dada cualquier constante $c$, tomo $k>c$: mirar $c$ vecinos en el orden por $y$ **no encuentra** el par más cercano. Intercambiando los papeles de $y$ y $z$ se construye lo mismo para el orden por $z$.

### Qué sí funciona

Con el mismo cuidado de la sección 9 en $\mathbb R^d$: celdas de lado $\delta/\sqrt d$ (dos puntos de una celda semiabierta distan $<\delta$) y un bloque de $(2\lceil\sqrt d\,\rceil+1)^d$ celdas por consulta, una constante para $d$ fijo. Esto da costo esperado $O(n)$ en el modelo con parte entera y *hash*. El $O(n\log n)$ determinista del enunciado usa otras técnicas.

---

## Ejercicio 4

**Enunciado.** El par más lejano (el diámetro). ¿Funciona el mismo divide y vencerás? Di exactamente cuál paso falla y por qué.

**Respuesta.** No. El paso que falla es el que reduce el caso cruzado a una franja estrecha (el "único caso" de la sección 5). Con él cae el lema de la franja.

### Qué usa el argumento original

Para el mínimo, "si el par cruzado mejora $\delta$ ($d(p,q)<\delta$), ambos están a distancia $<\delta$ de $L$" porque $|p_x-q_x|\le d(p,q)$. La implicación es **de cercanía a cercanía**: una distancia pequeña fuerza una diferencia pequeña en $x$.

### Qué pasa con el máximo

Para el máximo la desigualdad apunta al revés: que $d(p,q)$ sea grande **no limita** $|p_x-q_x|$ de nada. Un par cruzado que mejora $D=\max(D_I,D_D)$ puede tener sus extremos a cualquier distancia de $L$: de hecho, cuanto más lejos de $L$, mejor candidato es. No existe ninguna franja de ancho función de $D$ que lo contenga.

![Contraejemplo para el par más lejano](img/c2_ej4_lejano.png)

Entrada $(-8,0),(-8,0.5),(8,0.3),(8,0.8)$: cada mitad tiene diámetro $0.5$, la franja es estrecha y no contiene ningún punto, pero el par más lejano cruza $L$ con sus extremos a distancia 8 de ella.

**Comprobación.** Cambié `min` por `max` en el código de la sección 7 y la franja por $|x-L_x|<D$, comparando *todos* los pares de la franja:
```text
fuerza bruta: 16.0200, par ((-8.0, 0.0), (8.0, 0.8))
divide y vencerás con franja |x-L| < D (aun comparando TODA la franja): 0.5000, par ((-8.0, 0.0), (-8.0, 0.5))
```

### El segundo golpe: el empaquetamiento

La demostración del lema usa que los puntos del mismo lado están a distancia **al menos** $\delta$ (una cota inferior, que limita cuántos caben). Para el diámetro $D_I$, $D_D$ son cotas **superiores**: acotan que los puntos del mismo lado estén lejos, no que estén separados. No hay nada que impida amontonar puntos en una región.

### Qué queda de pie

Sin la franja, el paso de combinación tendría que mirar todos los pares cruzados: $T(n)=2T(n/2)+\Theta(n^2)=\Theta(n^2)$.

El diámetro de un conjunto del plano es el de su envolvente convexa, y se calcula en $O(n\log n)$: la envolvente se halla con un divide y vencerás **cuyo invariante es la envolvente, no el diámetro**, y luego se recorre con calibradores rotatorios en tiempo lineal.

---

## Ejercicio 5

**Enunciado.** Par más cercano bicromático: cada punto es rojo o azul y se busca el par más cercano con un punto de cada color. ¿Sobrevive el lema de la franja? Justifica.

**Respuesta.** **No.** La reducción a la franja sobrevive, el lema no.

### Qué sobrevive

Sea $\delta=\min(\delta_I,\delta_D)$ con $\delta_I,\delta_D$ las distancias bicromáticas mínimas dentro de cada mitad (con $+\infty$ si no hay pares rojo–azul). Un par cruzado de colores distintos con $d(p,q)<\delta$ tiene $|p_x-q_x|\le d(p,q)<\delta$, luego ambos puntos están en la franja $|x-L_x|<\delta$. **Esta parte sigue valiendo.**

### Qué falla

La demostración del lema afirma: "los puntos de un mismo lado están a distancia al menos $\delta$ entre sí, por definición de $\delta_I$ y $\delta_D$". En el problema bicromático $\delta_I$ solo acota las distancias entre puntos **de distinto color**. Dos rojos del mismo lado pueden estar a distancia 0.001. El empaquetamiento se desmorona y no hay constante.

### Contraejemplo

Sea $m=10$ y $\varepsilon=0.004$ ($n=2m+4=24$):

- $p=(-\varepsilon,0)$ **rojo**, $q=(\varepsilon,(m+1)\varepsilon)$ **azul**.
- $m$ rojos apilados $r_i=(-0.5,\ i\varepsilon)$ para $i=1,\dots,m$, entre $p$ y $q$ en el orden por $y$.
- Para que $\delta_I,\delta_D$ sean finitos y la franja los contenga: un azul en $(-100,0)$ y $m+1$ rojos en $(100+j,0)$.

![Contraejemplo bicromático](img/c2_ej5_bicromatico.png)

El par rojo–azul más cercano es $(p,q)$ con $d=\sqrt{4\varepsilon^2+(11\varepsilon)^2}=0.0447$. Cualquier $(r_i,q)$ está a $\ge0.5$. En el orden por $y$ de la franja, $p$ es el 1.º, los rojos van del 2.º al 11.º y $q$ es el 12.º: **11 posiciones** de diferencia, y con $m$ arbitrario, $m+1$.

**Comprobación** con el divide y vencerás de la sección 7 adaptado (solo compara pares de distinto color):

| vecinos que mira | resultado | veredicto |
|---|---|---|
| 7 | 0.50402 | incorrecto |
| 10 | 0.50402 | incorrecto |
| 11 | 0.04472 | correcto |
| 10⁹ (toda la franja) | 0.04472 | correcto |

Que con "toda la franja" salga bien confirma que la parte que falla es exactamente el lema, no la reducción a la franja.

### Cómo se resuelve entonces

Con otras herramientas: por ejemplo, el diagrama de Voronoi de los puntos de un color más localización de los del otro, en $O(n\log n)$.

---

## Ejercicio 6

**Enunciado.** Implementa el algoritmo de la sección 9, cuenta las reconstrucciones para $n=10^3,10^4,10^5$ y compara con $2\ln n$. Después quita la permutación aleatoria. Explica por qué, con puntos uniformes, la cuenta no cambia, y qué clase de entrada sí la cambia.

### Una cuenta exacta

El paso $k$ (inserción de $p_k$, para $k\ge3$) reconstruye si y solo si $p_k$ es uno de los dos puntos del par más cercano de $S_k=\{p_1,\dots,p_k\}$ (con par único, como ocurre casi seguramente con puntos continuos: si $p_k$ está en el par, $\delta$ baja estrictamente; si no, no cambia). Dado el conjunto $S_k$, $p_k$ es uniforme en $S_k$. Entonces $\Pr[\text{reconstruir en el paso }k]=\tfrac2k$ **exactamente**, y por linealidad
$$\mathbb E[\#\text{reconstrucciones}]=\sum_{k=3}^{n}\frac2k=2\Big(H_n-\frac32\Big),\qquad \mathbb E[\text{trabajo de reconstrucción}]=\sum_{k=3}^{n}\frac2k\cdot k=2(n-2).$$
La cota $2\ln n$ de la conferencia sobrestima en unos $2\cdot1.5-2\gamma\approx1.85$.

### Medición

40 instancias independientes para $n=10^3$ y $10^4$, y 15 para $n=10^5$ (en la conferencia: 3 permutaciones de una sola instancia). Media (desviación típica):

| $n$ | $2(H_n-\tfrac32)$ | $2\ln n$ | barajado | sin barajar | ordenado por $x$ |
|---|---|---|---|---|---|
| 1 000 | 11.97 | 13.82 | 11.80 (3.35) | 12.00 (3.43) | 8.38 (2.75) |
| 10 000 | 16.58 | 18.42 | 16.43 (3.71) | 17.05 (3.43) | 10.20 (3.09) |
| 100 000 | 21.18 | 23.03 | 21.87 (2.95) | 21.27 (4.33) | 11.80 (4.77) |

El trabajo de reconstrucción medido es $1.95n$, $2.29n$ y $2.17n$ (barajado), frente a $2(n-2)\approx2n$.

![Reconstrucciones medidas y teóricas](img/c2_ej6_reconstrucciones.png)

### Por qué barajar no cambia nada con puntos uniformes

Los puntos son **i.i.d.**, así que la sucesión $(X_1,\dots,X_n)$ es *intercambiable*: para toda permutación fija $\sigma$, $(X_{\sigma(1)},\dots,X_{\sigma(n)})$ tiene la misma ley. En particular, barajar la lista no cambia su distribución, y el orden de entrada ya es una permutación uniforme del conjunto. El análisis hacia atrás solo usa que, dado el conjunto, el último punto es uniforme en él, y eso ya se cumple sin barajar. Medido: 12.00, 17.05 y 21.27 contra 11.80, 16.43 y 21.87, diferencias dentro del ruido.

### Qué entradas sí cambian la cuenta

Las que tienen un **orden** correlacionado con el par más cercano. Ejemplo extremo (ejercicio 7): puntos con huecos decrecientes en orden creciente, con $n-2$ reconstrucciones. Un ejemplo suave está en la tabla: ordenar por $x$ **baja** la cuenta a la mitad aproximadamente (8.4, 10.2 y 11.8). Una explicación plausible, que no demuestro: el punto nuevo siempre es el extremo derecho del conjunto y solo tiene vecinos por un lado, así que pertenece menos al par más cercano.

---

## Ejercicio 7

**Enunciado.** Construye una entrada y un orden de inserción que fuercen al algoritmo de la sección 9 a $\Theta(n^2)$. ¿Por qué la permutación aleatoria lo hace improbable, y qué es exactamente lo que se vuelve improbable?

### Construcción

Los puntos están sobre el eje $x$, con **huecos estrictamente decrecientes**:
$$x_1=0,\qquad x_{i+1}=x_i+g_i,\qquad g_i=2-\tfrac in\quad(i=1,\dots,n-1),$$
y se insertan en orden creciente. Los huecos bajan de casi 2 a casi 1.

**Análisis.** Tras insertar $p_1,\dots,p_k$, la distancia mínima es el último hueco $g_{k-1}$ (todos los pares están a distancia $\ge$ algún hueco, y $g_{k-1}$ es el menor). Al insertar $p_{k+1}$, $d(p_{k+1},p_k)=g_k<g_{k-1}=\delta$, así que $\delta$ **baja estrictamente en cada inserción**. Hay reconstrucción en los pasos $3,\dots,n$:
$$\#\text{reconstrucciones}=n-2,\qquad \text{trabajo}=\sum_{k=3}^{n}k=\frac{n(n+1)}{2}-3=\Theta(n^2).$$
Las consultas de $5\times5$ celdas cuestan $O(1)$ cada una y no cambian el orden de magnitud.

### Medición

| $n$ | orden | reconstr. | trabajo | trabajo$/n^2$ | tiempo |
|---|---|---|---|---|---|
| 250 | creciente | 248 | 31 372 | 0.502 | 0.006 s |
| 250 | barajado | 11.6 | 550 | 0.0088 | 0.001 s |
| 1 000 | creciente | 998 | 500 497 | 0.500 | 0.086 s |
| 1 000 | barajado | 10.6 | 1 838 | 0.0018 | 0.003 s |
| 4 000 | creciente | 3 998 | 8 001 997 | 0.500 | 1.707 s |
| 4 000 | barajado | 16.8 | 10 337 | 0.0007 | 0.013 s |

![Crecimiento cuadrático frente a casi lineal](img/c2_ej7_cuadratico.png)

El trabajo creciente da $n^2/2$ exactamente y el tiempo cuadruplica al duplicar $n$ (pendiente 2). La **misma** entrada con orden barajado hace solo 11–17 reconstrucciones y tiene pendiente 1.

### Por qué la permutación lo hace improbable

Revelo la permutación **al revés**: primero $p_n$, luego $p_{n-1}$, etc. Dado el historial $(p_n,\dots,p_{k+1})$, el conjunto $S_k$ queda fijado y $p_k$ es **uniforme en $S_k$**. El evento $E_k$ = "$p_k$ está en el par más cercano de $S_k$" tiene entonces probabilidad $\le 2/k$ condicional a cualquier historial, y los eventos $E_{k+1},\dots,E_n$ dependen solo de ese historial. Por la regla de la cadena:

$$\Pr[\text{reconstruir en todos los pasos}]\ \le\ \prod_{k=3}^{n}\frac2k=\frac{2^{n-1}}{n!}\ \longrightarrow 0\ \text{(superexponencialmente)}.$$

Para un costo $\Theta(n^2)$ basta el valor esperado: $\mathbb E[\text{trabajo}]\le\sum_k\frac2k\cdot k=2n$, y por Markov
$$\Pr[\text{trabajo}\ge n^2/4]\ \le\ \frac{2n}{n^2/4}=\frac8n .$$

### Qué es exactamente lo que se vuelve improbable

**No** una entrada: el conjunto de puntos de la recta con huecos decrecientes no es "malo" por sí mismo. Con orden barajado, esa misma entrada hace 11–17 reconstrucciones. Lo improbable es el **orden de inserción**: en las $n!$ permutaciones, las que hacen que cada punto nuevo caiga en el par más cercano del prefijo son una fracción $\le 2^{n-1}/n!$.

La garantía es "**para toda entrada**, en esperanza sobre las monedas del algoritmo", no "en promedio sobre entradas". El azar lo pone el algoritmo, no el mundo, y por eso ningún adversario con la entrada fija puede forzar el peor caso, salvo con probabilidad despreciable.

---

## Ejercicio 8

**Enunciado.** La reducción de la sección 8 va de distinción de elementos a par más cercano. ¿Hay una reducción en la dirección contraria? Si la hubiera, ¿qué se podría concluir?

Escribo ED = distinción de elementos y CP = par más cercano.

![Direcciones de una reducción](img/c2_ej8_reducciones.png)

### Qué transfiere cada dirección

Una reducción $A\to B$ con costo $R(n)$ da:

- **Algoritmos hacia atrás:** $T_A(n)\le T_B(n)+R(n)$.
- **Cotas hacia adelante:** $T_B(n)\ge T_A(n)-R(n)$.

Informa de verdad solo si $R(n)$ es **menor** que lo que se quiere probar. Por eso la reducción de la sección 8 (costo $O(n)$) sirve para la cota $\Omega(n\log n)$.

### ¿Existe la inversa CP → ED?

1. **Como reducción "muchos a uno" con la respuesta preservada: no.** ED responde un bit; CP responde un par o una distancia. Con un solo bit no se recupera un par. Lo más que cabe es una reducción con varias llamadas, o entre versiones de decisión.
2. **La versión con distancia 0 sí tiene inversa.** "¿Hay dos puntos iguales en el plano?" se reduce a ED con $(x,y)\mapsto x+r\,y$ para un $r$ aleatorio: los puntos iguales siempre chocan, y dos puntos distintos chocan solo si $r=\frac{x'-x}{y-y'}$, de probabilidad 0 con $r$ continuo, o $\le n^2/|\text{rango}|$ con $r$ de un conjunto finito. Cuesta $O(n)$, con error de un solo lado.
3. **CP general (umbral $\delta>0$ o minimización):** ED solo sabe de **igualdad exacta**, y CP necesita comparar magnitudes. No conozco una reducción barata y no es obvio que exista.
4. **Una reducción que no informa.** En el modelo de árboles de decisión algebraicos, CP cuesta $O(n\log n)$, lo mismo que ED. "Resolver CP ignorando el oráculo" es una reducción de Turing trivial. Es válida, pero con $R(n)=\Theta(n\log n)$ no dice nada.

### Qué se concluiría si existiera una inversa barata ($R(n)=O(n)$)

- **ED y CP serían equivalentes**: misma complejidad en todo modelo donde valgan las reducciones.
- **Los algoritmos pasarían de ED a CP.** En el modelo algebraico, ordenar daría CP en $O(n\log n)$. En RAM con *hash*, ED es $O(n)$ esperado, luego CP también sería $O(n)$ esperado, que es justo lo que da la sección 9 directamente.
- **Las cotas ya viajan de ED a CP** por la reducción que tenemos, así que de la inversa no sale una cota nueva en ese modelo.
- **Explicaría la sección 10:** ED y CP escapan del modelo algebraico por el mismo mecanismo (parte entera y tabla *hash*), y ambos quedan en $O(n)$ esperado en el modelo más fuerte.

---

## Apéndice A: salida completa de `verificacion_c2.py`

```text
=== Ej. 1: lema 1D con empates ===
20000 listas ordenadas: siempre existe un par mínimo consecutivo;
si d_min > 0 todos los mínimos son consecutivos;
con d_min = 0 hubo 4495 listas con un mínimo NO consecutivo (p.ej. 0,0,0)

=== Ej. 2: constante del lema de la franja ===
triángulo izq: lados [1.0, 1.0, 1.0], ancho 0.9659, alto 0.9659
triángulo der: lados [1.0, 1.0, 1.0], ancho 0.9659, alto 0.9659
delta_I = 1.000000, delta_D = 1.000000, delta = 1.000000, puntos en la franja: 6
d(p,q) = 0.9679 < delta;  posiciones en el orden por y: p -> 0,  q -> 5  (diferencia 5)

=== Ej. 3: R^3 ===
k=  5: n= 10  par mínimo = (p,q): True  dist 0.001 (siguiente 0.002062);  posiciones: p=0, q=9  -> hay que mirar 9 vecinos
k= 20: n= 40  par mínimo = (p,q): True  dist 0.001 (siguiente 0.002062);  posiciones: p=0, q=39  -> hay que mirar 39 vecinos
k=100: n=200  par mínimo = (p,q): True  dist 0.001 (siguiente 0.002062);  posiciones: p=0, q=199  -> hay que mirar 199 vecinos

=== Ej. 4: par más lejano ===
fuerza bruta: 16.0200, par ((-8.0, 0.0), (8.0, 0.8))
divide y vencerás con franja |x-L| < D (aun comparando TODA la franja): 0.5000, par ((-8.0, 0.0), (-8.0, 0.5))

=== Ej. 5: bicromático ===
n = 24.  Fuerza bruta: 0.04472 (par (p,q): True)
  D&C con          7 vecinos: 0.50402  INCORRECTO
  D&C con         10 vecinos: 0.50402  INCORRECTO
  D&C con         11 vecinos: 0.04472  correcto
  D&C con 1000000000 vecinos: 0.04472  correcto

=== Ej. 6: reconstrucciones ===
n=  1,000  (T=40 instancias)  E exacta = 2(H_n - 3/2) = 11.97   2 ln n = 13.82
            barajado: media 11.80 (desv. 3.35)   trabajo de reconstrucción       1954 = 1.95 n    0.003s
         sin barajar: media 12.00 (desv. 3.43)   trabajo de reconstrucción       2158 = 2.16 n    0.004s
      ordenado por x: media  8.38 (desv. 2.75)   trabajo de reconstrucción       1012 = 1.01 n    0.003s
n= 10,000  (T=40 instancias)  E exacta = 2(H_n - 3/2) = 16.58   2 ln n = 18.42
            barajado: media 16.43 (desv. 3.71)   trabajo de reconstrucción      22906 = 2.29 n    0.040s
         sin barajar: media 17.05 (desv. 3.43)   trabajo de reconstrucción      21564 = 2.16 n    0.035s
      ordenado por x: media 10.20 (desv. 3.09)   trabajo de reconstrucción       9036 = 0.90 n    0.033s
n=100,000  (T=15 instancias)  E exacta = 2(H_n - 3/2) = 21.18   2 ln n = 23.03
            barajado: media 21.87 (desv. 2.95)   trabajo de reconstrucción     216556 = 2.17 n    0.550s
         sin barajar: media 21.27 (desv. 4.33)   trabajo de reconstrucción     207159 = 2.07 n    0.380s
      ordenado por x: media 11.80 (desv. 4.77)   trabajo de reconstrucción      95635 = 0.96 n    0.457s

=== Ej. 7: entrada adversaria (puntos en una recta con huecos decrecientes) ===
     n        orden  reconstr.    trabajo  trabajo/n^2    tiempo
   250    creciente        248      31372        0.502    0.006s
   250     barajado       11.6        550      0.00881    0.001s
   500    creciente        498     125247        0.501    0.021s
   500     barajado       10.4        983      0.00393    0.001s
  1000    creciente        998     500497        0.500    0.082s
  1000     barajado       10.6       1838      0.00184    0.002s
  2000    creciente       1998    2000997        0.500    0.318s
  2000     barajado       15.8       5420      0.00136    0.005s
  4000    creciente       3998    8001997        0.500    1.414s
  4000     barajado       16.8      10337      0.00065    0.010s

figuras escritas en /mnt/user-data/outputs/img
```

## Apéndice B: código completo (`verificacion_c2.py`)

```python
"""Verificación numérica y figuras de los ejercicios de la Conferencia 2.

Uso:  python3 verificacion_c2.py        (escribe las figuras en ./img/)
"""
import math
import os
import random
import time
from itertools import combinations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
os.makedirs(IMG, exist_ok=True)


# ======================================================================
#  Código de la conferencia (secciones 4, 7 y 9), sin cambios salvo lo
#  que se indica
# ======================================================================
def dist2(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def fuerza_bruta(P):
    par = min(combinations(P, 2), key=lambda par: dist2(*par))
    return dist2(*par) ** 0.5, par


def par_mas_cercano(P, vecinos=7):
    Q = sorted(P)                                        # por x
    Y = sorted(range(len(Q)), key=lambda j: Q[j][1])     # índices, por y
    d2, par = _rec(Q, Y, 0, len(Q), vecinos)
    return d2 ** 0.5, par


def _rec(Q, Y, lo, hi, vecinos):
    if hi - lo <= 3:
        mejor = (float("inf"), None)
        for a in range(lo, hi):
            for b in range(a + 1, hi):
                if dist2(Q[a], Q[b]) < mejor[0]:
                    mejor = (dist2(Q[a], Q[b]), (Q[a], Q[b]))
        return mejor
    medio = (lo + hi) // 2
    izq = _rec(Q, [j for j in Y if j < medio], lo, medio, vecinos)
    der = _rec(Q, [j for j in Y if j >= medio], medio, hi, vecinos)
    d2, par = izq if izq[0] <= der[0] else der
    delta, corte = d2 ** 0.5, Q[medio][0]
    franja = [j for j in Y if abs(Q[j][0] - corte) < delta]
    for a in range(len(franja)):
        for b in range(a + 1, min(a + 1 + vecinos, len(franja))):
            if dist2(Q[franja[a]], Q[franja[b]]) < d2:
                d2 = dist2(Q[franja[a]], Q[franja[b]])
                par = (Q[franja[a]], Q[franja[b]])
    return d2, par


def par_mas_cercano_aleatorio(P, semilla=0, barajar=True):
    """Sección 9. Añade (a) el parámetro `barajar` y (b) el contador `trabajo`
    (inserciones en la tabla hash hechas por las reconstrucciones)."""
    pts = list(P)
    if barajar:
        random.Random(semilla).shuffle(pts)
    d2, par = dist2(pts[0], pts[1]), (pts[0], pts[1])
    lado = d2 ** 0.5 / 2
    celda = lambda q: (int(q[0] // lado), int(q[1] // lado))
    rejilla = {celda(q): q for q in pts[:2]}
    reconstrucciones, trabajo = 0, 0
    for i in range(2, len(pts)):
        p = pts[i]
        antes, (cx, cy) = d2, celda(p)
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                q = rejilla.get((cx + dx, cy + dy))
                if q is not None and dist2(p, q) < d2:
                    d2, par = dist2(p, q), (p, q)
        if d2 < antes:
            lado = d2 ** 0.5 / 2
            rejilla = {celda(q): q for q in pts[:i + 1]}
            reconstrucciones += 1
            trabajo += i + 1
        else:
            rejilla[(cx, cy)] = p
    return d2 ** 0.5, par, reconstrucciones, trabajo


# ======================================================================
#  Ejercicio 1: el lema 1D y los empates
# ======================================================================
def e1():
    print("=== Ej. 1: lema 1D con empates ===")
    random.seed(1)
    n_casos, con_empate_no_consecutivo = 0, 0
    for _ in range(20000):
        n = random.randint(2, 8)
        xs = sorted(random.randint(0, 6) for _ in range(n))
        pares = [(abs(xs[j] - xs[i]), i, j) for i in range(n) for j in range(i + 1, n)]
        dmin = min(p[0] for p in pares)
        minimos = [(i, j) for d, i, j in pares if d == dmin]
        assert any(j == i + 1 for i, j in minimos)            # existe uno consecutivo
        if dmin > 0:
            assert all(j == i + 1 for i, j in minimos)         # y entonces todos lo son
        elif any(j > i + 1 for i, j in minimos):
            con_empate_no_consecutivo += 1
        n_casos += 1
    print(f"{n_casos} listas ordenadas: siempre existe un par mínimo consecutivo;")
    print("si d_min > 0 todos los mínimos son consecutivos;")
    print(f"con d_min = 0 hubo {con_empate_no_consecutivo} listas con un mínimo NO consecutivo (p.ej. 0,0,0)\n")


# ======================================================================
#  Ejercicio 2: constante óptima del lema de la franja
# ======================================================================
def config_seis_puntos():
    """Dos triángulos equiláteros de lado 1 girados 15 grados, uno a cada lado de L (x=0)."""
    c15, s15 = math.cos(math.radians(15)), math.sin(math.radians(15))
    c75, s75 = math.cos(math.radians(75)), math.sin(math.radians(75))
    izq = [(0.0, 0.0), (-c15, s15), (-c75, s75)]                 # p = (0, 0)
    eps = 0.002
    der = [(-x, s75 - y + eps) for x, y in izq]                  # giro de 180 grados
    return izq, der


def e2():
    print("=== Ej. 2: constante del lema de la franja ===")
    izq, der = config_seis_puntos()
    for nombre, T in (("izq", izq), ("der", der)):
        d = [math.dist(a, b) for a, b in combinations(T, 2)]
        xs, ys = [t[0] for t in T], [t[1] for t in T]
        print(f"triángulo {nombre}: lados {[round(v, 6) for v in d]}, "
              f"ancho {max(xs) - min(xs):.4f}, alto {max(ys) - min(ys):.4f}")
    P = izq + der
    p, q = izq[0], max(der, key=lambda t: t[1])
    Q = sorted(P)
    medio = len(Q) // 2
    d_i = min(math.dist(a, b) for a, b in combinations(Q[:medio], 2))
    d_d = min(math.dist(a, b) for a, b in combinations(Q[medio:], 2))
    delta, corte = min(d_i, d_d), Q[medio][0]
    franja = sorted((t for t in Q if abs(t[0] - corte) < delta), key=lambda t: t[1])
    print(f"delta_I = {d_i:.6f}, delta_D = {d_d:.6f}, delta = {delta:.6f}, puntos en la franja: {len(franja)}")
    print(f"d(p,q) = {math.dist(p, q):.4f} < delta;  posiciones en el orden por y: "
          f"p -> {franja.index(p)},  q -> {franja.index(q)}  (diferencia {franja.index(q) - franja.index(p)})\n")
    return P


# ======================================================================
#  Ejercicio 3: R^3, la franja es una losa y el orden por y no basta
# ======================================================================
def construir_3d(k, tau=1e-3):
    p, q = (0.0, 0.0, 0.0), (0.0, tau, 0.0)
    izq = [(-tau, tau * j / (2 * k), float(j)) for j in range(1, k)]
    der = [(+tau, tau * (k + j) / (2 * k), float(j)) for j in range(1, k)]
    return p, q, izq, der


def e3():
    print("=== Ej. 3: R^3 ===")
    for k in (5, 20, 100):
        p, q, izq, der = construir_3d(k)
        pts = [p, q] + izq + der
        orden = sorted(pts, key=lambda t: t[1])
        par_min = min(combinations(pts, 2), key=lambda ab: math.dist(*ab))
        unico = sorted(math.dist(a, b) for a, b in combinations(pts, 2))[:2]
        print(f"k={k:3d}: n={len(pts):3d}  par mínimo = (p,q): {set(par_min) == {p, q}}  "
              f"dist {unico[0]:.4g} (siguiente {unico[1]:.4g});  posiciones: p={orden.index(p)}, q={orden.index(q)}  "
              f"-> hay que mirar {orden.index(q) - orden.index(p)} vecinos")
    print()


# ======================================================================
#  Ejercicio 4: par más lejano, el mismo divide y vencerás
# ======================================================================
def lejano_bruta(P):
    par = max(combinations(P, 2), key=lambda par: dist2(*par))
    return dist2(*par), par


def lejano_dc_ingenuo(P, vecinos=7):
    """El divide y vencerás de la sección 5 con max en lugar de min (franja de ancho 2D)."""
    Q = sorted(P)
    Y = sorted(range(len(Q)), key=lambda j: Q[j][1])
    return _rec_lej(Q, Y, 0, len(Q), vecinos)


def _rec_lej(Q, Y, lo, hi, vecinos):
    if hi - lo <= 3:
        mejor = (-1.0, None)
        for a in range(lo, hi):
            for b in range(a + 1, hi):
                if dist2(Q[a], Q[b]) > mejor[0]:
                    mejor = (dist2(Q[a], Q[b]), (Q[a], Q[b]))
        return mejor
    medio = (lo + hi) // 2
    izq = _rec_lej(Q, [j for j in Y if j < medio], lo, medio, vecinos)
    der = _rec_lej(Q, [j for j in Y if j >= medio], medio, hi, vecinos)
    d2, par = izq if izq[0] >= der[0] else der
    D, corte = d2 ** 0.5, Q[medio][0]
    franja = [j for j in Y if abs(Q[j][0] - corte) < D]
    for a in range(len(franja)):
        for b in range(a + 1, min(a + 1 + vecinos, len(franja))):
            if dist2(Q[franja[a]], Q[franja[b]]) > d2:
                d2 = dist2(Q[franja[a]], Q[franja[b]])
                par = (Q[franja[a]], Q[franja[b]])
    return d2, par


PUNTOS_E4 = [(-8.0, 0.0), (-8.0, 0.5), (8.0, 0.3), (8.0, 0.8)]


def e4():
    print("=== Ej. 4: par más lejano ===")
    d2b, parb = lejano_bruta(PUNTOS_E4)
    d2, par = lejano_dc_ingenuo(PUNTOS_E4, vecinos=10 ** 9)
    print(f"fuerza bruta: {d2b ** 0.5:.4f}, par {parb}")
    print(f"divide y vencerás con franja |x-L| < D (aun comparando TODA la franja): {d2 ** 0.5:.4f}, par {par}\n")


# ======================================================================
#  Ejercicio 5: par más cercano bicromático
# ======================================================================
def bic_bruta(P):
    mejor = (float("inf"), None)
    for a, b in combinations(P, 2):
        if a[2] != b[2] and dist2(a, b) < mejor[0]:
            mejor = (dist2(a, b), (a, b))
    return mejor[0] ** 0.5, mejor[1]


def bic_dc(P, vecinos=7):
    Q = sorted(P)
    Y = sorted(range(len(Q)), key=lambda j: Q[j][1])
    d2, par = _rec_bic(Q, Y, 0, len(Q), vecinos)
    return d2 ** 0.5, par


def _rec_bic(Q, Y, lo, hi, vecinos):
    if hi - lo <= 3:
        mejor = (float("inf"), None)
        for a in range(lo, hi):
            for b in range(a + 1, hi):
                if Q[a][2] != Q[b][2] and dist2(Q[a], Q[b]) < mejor[0]:
                    mejor = (dist2(Q[a], Q[b]), (Q[a], Q[b]))
        return mejor
    medio = (lo + hi) // 2
    izq = _rec_bic(Q, [j for j in Y if j < medio], lo, medio, vecinos)
    der = _rec_bic(Q, [j for j in Y if j >= medio], medio, hi, vecinos)
    d2, par = izq if izq[0] <= der[0] else der
    delta, corte = d2 ** 0.5, Q[medio][0]
    franja = [j for j in Y if abs(Q[j][0] - corte) < delta]
    for a in range(len(franja)):
        for b in range(a + 1, min(a + 1 + vecinos, len(franja))):
            A, B = Q[franja[a]], Q[franja[b]]
            if A[2] != B[2] and dist2(A, B) < d2:
                d2, par = dist2(A, B), (A, B)
    return d2, par


ROJO, AZUL = 0, 1


def instancia_bic(m=10, eps=0.004):
    p = (-eps, 0.0, ROJO)
    q = (eps, (m + 1) * eps, AZUL)
    rojos = [(-0.5, i * eps, ROJO) for i in range(1, m + 1)]
    izquierda = [(-100.0, 0.0, AZUL)] + rojos + [p]
    derecha = [q] + [(100.0 + j, 0.0, ROJO) for j in range(m + 1)]
    return izquierda + derecha, p, q, rojos


def e5():
    print("=== Ej. 5: bicromático ===")
    P, p, q, rojos = instancia_bic(10)
    db, parb = bic_bruta(P)
    print(f"n = {len(P)}.  Fuerza bruta: {db:.5f} (par (p,q): {set(parb) == {p, q}})")
    for v in (7, 10, 11, 10 ** 9):
        d, par = bic_dc(P, vecinos=v)
        print(f"  D&C con {v:>10} vecinos: {d:.5f}  {'correcto' if abs(d - db) < 1e-12 else 'INCORRECTO'}")
    print()
    return P, p, q, rojos


# ======================================================================
#  Ejercicio 6: reconstrucciones del algoritmo de la sección 9
# ======================================================================
def e6(trials=(40, 40, 15)):
    print("=== Ej. 6: reconstrucciones ===")
    random.seed(7)
    res = {}
    for n, T in zip((1_000, 10_000, 100_000), trials):
        H = sum(1 / k for k in range(1, n + 1))
        exacto = 2 * (H - 1.5)
        fila = {"exacto": exacto, "2ln": 2 * math.log(n), "T": T}
        for modo in ("barajado", "sin barajar", "ordenado por x"):
            cuentas, trabajos, tiempos = [], [], []
            for t in range(T):
                P = [(random.random(), random.random()) for _ in range(n)]
                if modo == "ordenado por x":
                    P.sort()
                t0 = time.perf_counter()
                r = par_mas_cercano_aleatorio(P, semilla=t, barajar=(modo == "barajado"))
                tiempos.append(time.perf_counter() - t0)
                cuentas.append(r[2])
                trabajos.append(r[3])
            m = sum(cuentas) / T
            sd = (sum((c - m) ** 2 for c in cuentas) / (T - 1)) ** 0.5
            fila[modo] = (m, sd, sum(trabajos) / T, sum(tiempos) / T)
        res[n] = fila
        print(f"n={n:>7,}  (T={T} instancias)  E exacta = 2(H_n - 3/2) = {exacto:5.2f}   2 ln n = {fila['2ln']:5.2f}")
        for modo in ("barajado", "sin barajar", "ordenado por x"):
            m, sd, w, tm = fila[modo]
            print(f"     {modo:>15}: media {m:5.2f} (desv. {sd:4.2f})   trabajo de reconstrucción {w:10.0f} = {w / n:4.2f} n   {tm:6.3f}s")
    print()
    return res


# ======================================================================
#  Ejercicio 7: entrada adversaria
# ======================================================================
def linea_decreciente(n):
    xs = [0.0]
    for i in range(1, n):
        xs.append(xs[-1] + (2 - i / n))
    return [(x, 0.0) for x in xs]


def e7(tamanos=(250, 500, 1000, 2000, 4000)):
    print("=== Ej. 7: entrada adversaria (puntos en una recta con huecos decrecientes) ===")
    filas = []
    print(f"{'n':>6} {'orden':>12} {'reconstr.':>10} {'trabajo':>10} {'trabajo/n^2':>12} {'tiempo':>9}")
    for n in tamanos:
        P = linea_decreciente(n)
        verdad = min(b[0] - a[0] for a, b in zip(P, P[1:]))
        t0 = time.perf_counter()
        d, _, rec, w = par_mas_cercano_aleatorio(P, barajar=False)
        t_adv = time.perf_counter() - t0
        assert abs(d - verdad) < 1e-9
        rec_r, w_r, t_r = [], [], []
        for s in range(5):
            t0 = time.perf_counter()
            d, _, r2, w2 = par_mas_cercano_aleatorio(P, semilla=s, barajar=True)
            t_r.append(time.perf_counter() - t0)
            rec_r.append(r2)
            w_r.append(w2)
            assert abs(d - verdad) < 1e-9
        print(f"{n:>6} {'creciente':>12} {rec:>10} {w:>10} {w / n ** 2:>12.3f} {t_adv:>8.3f}s")
        print(f"{n:>6} {'barajado':>12} {sum(rec_r) / 5:>10.1f} {sum(w_r) / 5:>10.0f} {sum(w_r) / 5 / n ** 2:>12.5f} {sum(t_r) / 5:>8.3f}s")
        filas.append((n, rec, w, t_adv, sum(rec_r) / 5, sum(w_r) / 5, sum(t_r) / 5))
    print()
    return filas


# ======================================================================
#  Figuras
# ======================================================================
AZ, NA, RJ, GR = "#1f77b4", "#d95f02", "#c0143c", "#666666"


def fig_e2(P):
    izq, der = config_seis_puntos()
    p, q = izq[0], max(der, key=lambda t: t[1])
    orden = sorted(izq + der, key=lambda t: t[1])
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    top = q[1]
    ax.add_patch(Rectangle((-1, p[1]), 2, 1.0, color="#dff0f5", zorder=0))
    ax.add_patch(Rectangle((-1, p[1]), 1, 1.0, fill=False, ls="--", ec=AZ, lw=1))
    ax.add_patch(Rectangle((0, p[1]), 1, 1.0, fill=False, ls="--", ec=NA, lw=1))
    ax.axvline(0, color=RJ, lw=1.5)
    ax.text(0.03, 1.04, "L", color=RJ)
    ax.add_patch(Polygon(izq, closed=True, fill=False, ec=AZ, lw=1.5))
    ax.add_patch(Polygon(der, closed=True, fill=False, ec=NA, lw=1.5))
    for t in izq:
        ax.plot(*t, "o", color=AZ, ms=8, zorder=3)
    for t in der:
        ax.plot(*t, "o", color=NA, ms=8, zorder=3)
    ax.plot([p[0], q[0]], [p[1], q[1]], color=RJ, lw=2, zorder=2)
    for i, t in enumerate(orden, 1):
        lado = -1 if t in izq else 1
        ax.annotate(f"{i}" + (" = p" if t == p else " = q" if t == q else ""), t,
                    xytext=(t[0] + 0.07 * (1 if t[0] >= 0 else -1) * (1 if t != p and t != q else 0) + (0.07 if t in (p, q) and t == q else -0.07 if t == p else 0),
                            t[1] + 0.02), fontsize=10)
    ax.annotate("", (-1, -0.12), (1, -0.12), arrowprops=dict(arrowstyle="<->"))
    ax.text(0, -0.2, "ancho de la franja 2δ  (δ = 1)", ha="center", fontsize=9)
    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-0.3, 1.15)
    ax.set_aspect("equal")
    ax.set_title("Ej. 2: 6 puntos en R; p y q están a 5 posiciones en el orden por y")
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej2_seis_puntos.png"), dpi=140)
    plt.close(fig)


def fig_e3():
    k = 6
    tau = 0.12
    p = (0.0, 0.0, 0.0)
    q = (0.0, tau, 0.0)
    izq = [(-tau, tau * j / (2 * k), float(j)) for j in range(1, k)]
    der = [(+tau, tau * (k + j) / (2 * k), float(j)) for j in range(1, k)]
    fig = plt.figure(figsize=(10, 4.6))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    ax.scatter(*zip(*izq), color=AZ, s=40, label="lado izquierdo")
    ax.scatter(*zip(*der), color=NA, s=40, label="lado derecho")
    ax.scatter(*zip(*[p, q]), color=RJ, s=90, label="p, q (par más cercano)")
    ax.plot([p[0], q[0]], [p[1], q[1]], [p[2], q[2]], color=RJ, lw=2)
    ax.set_xlabel("x (L es x = 0)")
    ax.set_ylabel("y")
    ax.set_zlabel("z")
    ax.set_xlim(-0.3, 0.3)
    ax.set_ylim(-0.1, 0.25)
    ax.set_title("La losa |x| < δ es infinita en z")
    ax.legend(loc="upper left", fontsize=8)
    ax2 = fig.add_subplot(1, 2, 2)
    pts = [p, q] + izq + der
    orden = sorted(pts, key=lambda t: t[1])
    for i, t in enumerate(orden):
        c = RJ if t in (p, q) else AZ if t in izq else NA
        ax2.plot(i + 1, 0, "o", color=c, ms=11)
    ax2.annotate("", (len(orden), 0.25), (1, 0.25), arrowprops=dict(arrowstyle="<->", color=RJ))
    ax2.text((len(orden) + 1) / 2, 0.33, f"p y q están a {2 * k - 1} posiciones", ha="center", color=RJ)
    ax2.set_xlim(0, len(orden) + 1)
    ax2.set_ylim(-0.4, 0.6)
    ax2.set_yticks([])
    ax2.set_xlabel("posición en el orden por y")
    ax2.set_title(f"Orden por y de la franja (k = {k}, n = {len(pts)})")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej3_losa.png"), dpi=140)
    plt.close(fig)


def fig_e4():
    P = PUNTOS_E4
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    D = 0.5
    ax.axvspan(-D, D, color="#dff0f5", label=f"franja |x - L| < D = {D}")
    ax.axvline(0, color=RJ, lw=1.5)
    ax.text(0.15, 0.95, "L", color=RJ)
    ax.plot([p[0] for p in P[:2]], [p[1] for p in P[:2]], "o-", color=AZ, label="izquierda (D_I = 0.5)")
    ax.plot([p[0] for p in P[2:]], [p[1] for p in P[2:]], "o-", color=NA, label="derecha (D_D = 0.5)")
    ax.plot([P[0][0], P[3][0]], [P[0][1], P[3][1]], "--", color=RJ, lw=1.6, label="par más lejano (16.02)")
    ax.set_xlim(-9.5, 9.5)
    ax.set_ylim(-0.4, 1.2)
    ax.set_title("Ej. 4: el par más lejano cruza L y sus extremos están lejos de L")
    ax.legend(fontsize=8, loc="upper center", ncol=2)
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej4_lejano.png"), dpi=140)
    plt.close(fig)


def fig_e5(p, q, rojos):
    fig, ax = plt.subplots(figsize=(5.8, 5.4))
    ax.axvline(0, color=RJ, lw=1.2)
    for r in rojos:
        ax.plot(r[0], r[1], "o", color="#e41a1c", ms=7)
    ax.plot(p[0], p[1], "o", color="#e41a1c", ms=10, mec="k")
    ax.plot(q[0], q[1], "o", color="#1f4fd8", ms=10, mec="k")
    ax.plot([p[0], q[0]], [p[1], q[1]], color="k", lw=2)
    orden = sorted([p, q] + rojos, key=lambda t: t[1])
    for i, t in enumerate(orden, 1):
        ax.annotate(str(i), t[:2], xytext=(t[0] + (0.02 if t[0] > -0.1 else -0.035), t[1]), fontsize=9)
    ax.annotate("p", p[:2], xytext=(p[0] - 0.06, p[1] - 0.004), fontsize=10)
    ax.annotate("q", q[:2], xytext=(q[0] + 0.045, q[1] - 0.004), fontsize=10)
    ax.text(-0.5, 0.054, "10 rojos apilados\n(ningún azul cerca)", ha="center", fontsize=9)
    ax.set_xlim(-0.65, 0.12)
    ax.set_ylim(-0.01, 0.07)
    ax.set_title("Ej. 5: el par rojo-azul más cercano (p, q)\nqueda a 11 posiciones en el orden por y")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej5_bicromatico.png"), dpi=140)
    plt.close(fig)


def fig_e6(res):
    ns = list(res)
    x = range(len(ns))
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ancho = 0.2
    modos = [("barajado", AZ), ("sin barajar", NA), ("ordenado por x", GR)]
    for k, (modo, color) in enumerate(modos):
        ax.bar([i + (k - 1.5) * ancho for i in x], [res[n][modo][0] for n in ns], ancho,
               yerr=[res[n][modo][1] for n in ns], capsize=3, color=color, label=modo)
    ax.bar([i + 1.5 * ancho for i in x], [res[n]["exacto"] for n in ns], ancho, color="#2ca02c",
           label="teoría: 2(H_n − 3/2)")
    ax.plot([i for i in x], [res[n]["2ln"] for n in ns], "k_", ms=40, mew=2, label="2 ln n (la conferencia)")
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"n = {n:,}" for n in ns])
    ax.set_ylabel("reconstrucciones (media ± desv.)")
    ax.set_title("Ej. 6: reconstrucciones con puntos uniformes")
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej6_reconstrucciones.png"), dpi=140)
    plt.close(fig)


def fig_e7(filas):
    ns = [f[0] for f in filas]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4))
    a.loglog(ns, [f[1] for f in filas], "o-", color=RJ, label="orden creciente (adversario): n − 2")
    a.loglog(ns, [f[4] for f in filas], "s-", color=AZ, label="orden barajado")
    a.loglog(ns, [2 * math.log(n) for n in ns], "k--", lw=1, label="2 ln n")
    a.set_xlabel("n")
    a.set_ylabel("reconstrucciones")
    a.legend(fontsize=8)
    a.set_title("Número de reconstrucciones")
    b.loglog(ns, [f[3] for f in filas], "o-", color=RJ, label="orden creciente")
    b.loglog(ns, [f[6] for f in filas], "s-", color=AZ, label="orden barajado")
    ref = [filas[0][3] * (n / ns[0]) ** 2 for n in ns]
    b.loglog(ns, ref, "k:", label="pendiente 2")
    ref1 = [filas[0][6] * (n / ns[0]) for n in ns]
    b.loglog(ns, ref1, "k--", lw=1, label="pendiente 1")
    b.set_xlabel("n")
    b.set_ylabel("segundos")
    b.legend(fontsize=8)
    b.set_title("Tiempo: la misma entrada, dos órdenes")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej7_cuadratico.png"), dpi=140)
    plt.close(fig)


def fig_e8():
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    for (x, y, t) in ((1.0, 2.2, "distinción de\nelementos (ED)"), (6.6, 2.2, "par más\ncercano (CP)")):
        ax.add_patch(Rectangle((x, y), 2.4, 1.2, fill=False, ec="k", lw=1.4))
        ax.text(x + 1.2, y + 0.6, t, ha="center", va="center", fontsize=11)
    ax.add_patch(FancyArrowPatch((3.5, 3.1), (6.5, 3.1), arrowstyle="-|>", mutation_scale=16, color=AZ, lw=2))
    ax.text(5.0, 3.35, "x_i ↦ (x_i, 0)   costo O(n)", ha="center", color=AZ, fontsize=9)
    ax.add_patch(FancyArrowPatch((6.5, 2.5), (3.5, 2.5), arrowstyle="-|>", mutation_scale=16, color=RJ, lw=2, ls="--"))
    ax.text(5.0, 2.15, "¿?  (CP → ED, hipotética)", ha="center", color=RJ, fontsize=9)
    ax.text(5.0, 1.45, "cotas mínimas viajan con la flecha:  ED ≥ Ω(n log n)  ⟹  CP ≥ Ω(n log n)", ha="center", color=AZ, fontsize=9)
    ax.text(5.0, 0.95, "algoritmos viajan contra la flecha:  CP en O(f)  ⟹  ED en O(f + n)", ha="center", color=AZ, fontsize=9)
    ax.text(5.0, 0.35, "con las dos flechas: equivalentes salvo el costo de las reducciones", ha="center", color=RJ, fontsize=9)
    ax.set_title("Ej. 8: la dirección de una reducción decide qué se transfiere", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej8_reducciones.png"), dpi=140)
    plt.close(fig)


# ======================================================================
if __name__ == "__main__":
    e1()
    P2 = e2()
    e3()
    e4()
    P5, p5, q5, rojos5 = e5()
    res6 = e6()
    filas7 = e7()
    fig_e2(P2)
    fig_e3()
    fig_e4()
    fig_e5(p5, q5, rojos5)
    fig_e6(res6)
    fig_e7(filas7)
    fig_e8()
    print("figuras escritas en", IMG)
```
