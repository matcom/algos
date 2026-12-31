# Ejercicio 9. Decidir 3-SAT mediante conjunto independiente

> **[implementar y medir]** (capítulos 17, 18 y 20) Compón la reducción
> de 3-SAT a conjunto independiente del capítulo 18, §2 con
> `independiente_max` del capítulo 20, §10, y úsalo para decidir
> fórmulas al azar con $n$ de 3 a 6 variables y $m=2n$ y $m=4n$
> cláusulas. Cuenta las llamadas a `rec` y compáralas con los $2^n$
> casos de la fuerza bruta sobre la fórmula y con la cota
> $2\alpha^{3m}$ del teorema 7 del capítulo 20. Explica lo que ves con
> el tamaño de la instancia que produce la reducción. ¿Por qué el
> teorema 8 del capítulo 20 puede usar esta misma reducción para pasar
> la ETH, si como algoritmo es tan mala?

## Resumen

Cada cláusula aporta tres vértices, así que el algoritmo de conjunto
independiente trabaja sobre $N=3m$ vértices. La cota que usa la base
$\alpha\approx1{,}380278$ se aplica a $N$, mientras que la fuerza bruta
enumera $2^n$ asignaciones. En las 96 fórmulas probadas hubo más
llamadas a `rec` que asignaciones. Para el teorema 8, el esparcimiento permite
que $N$ sea lineal en $n$ y por eso conserva un exponente sublineal.

[Capítulo 17, §10. 3-SAT](../../../Lectures/2026/17-cook-levin/notas.md) ·
[Capítulo 18, §§2–3. Reducción y oráculo](../../../Lectures/2026/18-reducciones-grafos/notas.md) ·
[Capítulo 20, §§10–12. Algoritmo, recurrencia y ETH](../../../Lectures/2026/20-exactos/notas.md)

## 1. Construcción y decisión

La función `a_independiente` crea un triángulo por cláusula y
agrega una arista entre apariciones de cláusulas distintas cuando
sus literales son opuestos. Tiene $N=3m$ vértices y el tamaño de
independiente pedido es $m$. Numeramos los vértices de 0 a $N-1$
para pasar sus aristas a `independiente_max`.

Si la fórmula es satisfacible, elegir un literal verdadero de
cada cláusula da un independiente de tamaño $m$. No puede haber
conflictos entre literales verdaderos. A la inversa, un independiente
de tamaño $m$ tiene uno por triángulo y no contiene literales
opuestos. Podemos hacer verdaderos todos los literales que escogió,
asignar las variables restantes de cualquier modo y satisfacer la
fórmula. Con el máximo que devuelve el algoritmo basta verificar
si su tamaño alcanza $m$.

## 2. Protocolo y cotas

Generamos doce fórmulas por cada par $(n,m)$, con semilla 92026.
Cada cláusula usa tres variables distintas escogidas uniformemente
y cada signo se elige de manera independiente. Se permiten cláusulas
repetidas entre sí y se conservan al hacer la reducción, de modo
que cada fórmula genera exactamente $3m$ vértices.

Contamos las llamadas a `rec`, incluida la inicial y las que
resuelven un caso base. Para la fuerza bruta probamos las $2^n$
asignaciones de cada fórmula, sin parar al encontrar una que la
satisface. Comparamos la decisión obtenida por las dos vías.

El teorema 7 del capítulo 20 acota las llamadas por $C(N)$, con
$C(0)=C(1)=C(2)=C(3)=1$ y
$C(N)=1+C(N-1)+C(N-4)$ para $N\ge4$. También prueba
$C(N)<2\alpha^N$, donde $\alpha$ es la raíz mayor que 1 de
$x^4=x^3+1$. Por eso las últimas dos columnas usan $N=3m$.

## 3. Resultados

La columna «Sí» cuenta las fórmulas satisfacibles de las doce
de cada fila. Las decisiones de las dos vías coincidieron en
las 96 fórmulas.

| $n$ | $m$ | $N$ | Sí | Mínimo | Mediana | Máximo | $2^n$ | $C(N)$ | $2\alpha^{3m}$ aprox. |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 6 | 18 | 12 | 19 | 36 | 55 | 8 | 361 | $661$ |
| 3 | 12 | 36 | 11 | 117 | 329 | 429 | 8 | 119727 | $2{,}19\cdot10^5$ |
| 4 | 8 | 24 | 12 | 29 | 66 | 141 | 16 | 2503 | $4{,}57\cdot10^3$ |
| 4 | 16 | 48 | 11 | 735 | 1203 | 2381 | 16 | 5725233 | $1{,}05\cdot10^7$ |
| 5 | 10 | 30 | 12 | 67 | 230 | 451 | 32 | 17313 | $3{,}16\cdot10^4$ |
| 5 | 20 | 60 | 9 | 4183 | 7746 | 14391 | 32 | 273772865 | $5\cdot10^8$ |
| 6 | 12 | 36 | 12 | 227 | 490 | 1193 | 64 | 119727 | $2{,}19\cdot10^5$ |
| 6 | 24 | 72 | 9 | 13111 | 35263 | 84049 | 64 | 13091444419 | $2{,}39\cdot10^{10}$ |

Para $n=6$ y $m=24$, la mediana es 35263 llamadas frente a 64
asignaciones. El máximo de 84049 llamadas queda muy por debajo de
la cota del teorema. Comparar llamadas y asignaciones muestra el
tamaño de las búsquedas. Procesar un nodo del grafo y comprobar
una asignación tienen costos distintos, así que la comparación
no mide tiempos.

## 4. Qué cambia al medir en variables de la fórmula

Aunque $\alpha<2$, para $m=2n$ el término exponencial del límite
de llamadas es $\alpha^{6n}=(\alpha^6)^n$. Para $m=4n$ pasa a ser
$\alpha^{12n}=(\alpha^{12})^n$. Esas bases efectivas son
$\alpha^6\approx6{,}915$ y $\alpha^{12}\approx47{,}819$.
Son bases de una cota superior, y los conteos reales pueden
quedar muy por debajo. En particular, el teorema 7 cuenta como si
cada bifurcación quitara solo un vértice en una rama y cuatro en la
otra. En el código, incluir un vértice con más de tres vecinos
elimina más de cuatro vértices, y los subgrafos de grado máximo
a lo sumo dos se resuelven en una llamada.

Los conteos medidos también crecen más rápido que $2^n$. De $n=3$ a
$n=6$, la mediana pasa de 36 a 490 llamadas con $m=2n$ y de 329 a 35263
con $m=4n$. Son factores medios de unas $2{,}4$ y $4{,}75$ veces por cada
variable, contra 2 de la fuerza bruta. En este rango la desventaja
aumenta con $n$.

La cota $\alpha^{3m}$ queda por debajo de $2^n$ solo si

$$m<\frac{\ln 2}{3\ln\alpha}\,n\approx0{,}717\,n,$$

es decir, con menos cláusulas que variables. Un algoritmo mejor no
cambia la situación. Con la base $1{,}1996$ de Xiao y Nagamochi
(capítulo 20, §11) haría falta $m<1{,}27\,n$, y para $m=2n$ la base
efectiva ya es $1{,}1996^6\approx2{,}98$. Lo que pesa es que el grafo
tiene $3m$ vértices.

## 5. Por qué sirve para trasladar la ETH

El teorema 8 del capítulo 20 plantea un supuesto distinto del
algoritmo medido: que existe un algoritmo para conjunto independiente
que corre en tiempo $2^{o(N)}$. Para aplicarlo a 3-SAT, el lema de
esparcimiento descompone la fórmula, para cada $\varepsilon>0$ fijo,
en a lo sumo $2^{\varepsilon n}$ fórmulas con $O(n)$ cláusulas cada
una. La fórmula es satisfacible si y solo si alguna de esas fórmulas
lo es. Sus cláusulas pueden tener menos de tres literales, y se
completan repitiendo uno, porque la reducción recibe exactamente tres.
La reducción da un grafo de $O(n)$ vértices por fórmula.

Para $\varepsilon$ fijo, el tiempo hipotético $2^{o(N)}$ por grafo
se vuelve $2^{o(n)}$. El tiempo total, con el costo polinomial
por instancia, es $2^{\varepsilon n+o(n)}$ salvo factores
polinomiales. Como $\varepsilon$ puede ser arbitrariamente pequeño,
el ínfimo $s_3$ de los exponentes de 3-SAT sería 0, lo cual
contradice la ETH. Aquí basta que la reducción controle el tamaño
linealmente. Una constante como 6 o 12 cambia una base exponencial
fija, y aun así un exponente sublineal sigue siendo sublineal.

El teorema es una implicación y vale aunque la ETH resulte falsa, como
afirma un manuscrito de octubre de 2026 todavía por confirmar
(capítulo 20, §12). En ese caso no daría ninguna cota para conjunto
independiente.

## 6. Reproducción

El cuaderno [ejercicio-09.ipynb](ejercicio-09.ipynb) genera y decide
las 96 fórmulas por ambas vías, verifica las cotas y prueba además
una fórmula insatisfacible con los ocho patrones de signo sobre
tres variables. Ejecuta sus celdas con Python 3 y `matplotlib`
para reproducir la tabla y la figura.

![Figura 1. Llamadas, asignaciones y cota del teorema 7](ejercicio-09.png)

*Figura 1. La franja cubre el mínimo y el máximo de llamadas en
doce fórmulas por punto. El eje vertical es logarítmico y se
comparte entre ambos paneles.*

## 7. Conclusiones

La base de un algoritmo exponencial debe leerse junto con el
tamaño que multiplica su exponente. Una reducción lineal basta
para trasladar una cota subexponencial y puede encarecer mucho
un algoritmo con una base fija.
