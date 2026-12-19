# Ejercicio-09

Quickselect, mediana de las medianas, y un híbrido que corta a $4n$ comparaciones.

## Enunciado

**Implementar y medir :** (a) Corre quickselect 10 000 veces sobre una misma entrada de $n = 10^5$ elementos distintos buscando la mediana, y dibuja la distribución del número de comparaciones dividido entre $n$. Compara la fracción de corridas que pasan de $t$ veces la media con lo que permite Markov, para varios $t$. (b) Diseña un híbrido: quickselect que, si ya gastó $4n$ comparaciones, sigue con la mediana de las medianas sobre el pedazo que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también. (c) Mide el híbrido y los dos algoritmos originales con entradas al azar, ordenadas y con todas las claves iguales. ¿Qué hipótesis hace falta revisar en el último caso?

El código está en `ejercicio-09.py`. En quickselect el pivote se cobra $m - 1$ comparaciones por ronda; en la mediana de las medianas se cobran las de la inserción de cada grupo y una o dos por elemento al repartir.

## Idea del ejercicio

Los dos algoritmos resuelven lo mismo —el $k$-ésimo menor; aquí $k = \lfloor (n-1)/2 \rfloor$, la mediana— y los dos son lineales, pero la garantía no es la misma.

Quickselect elige el pivote al azar, reparte en menores, iguales y mayores, y sigue solo en la cubeta que contiene al $k$-ésimo. Siempre responde bien: es Las Vegas. En esperanza hace $O(n)$ comparaciones (la cuenta por fases da a lo sumo $8n$), y en la práctica unas $3{,}4n$. El peor caso sigue siendo $\Theta(n^2)$: si cada pivote es el mínimo de lo que queda, cada ronda quita un solo elemento.

La mediana de las medianas no tira monedas. Parte en grupos de 5, toma la mediana de cada grupo, y el pivote es la mediana de esas medianas, calculada con el mismo algoritmo. Eso descarta al menos $3n/10 - 6$ elementos en cada llamada, y la recurrencia
$$T(n) \le T(\lceil n/5 \rceil) + T(7n/10 + 6) + an$$
cierra en $O(n)$ por sustitución, porque $\frac15 + \frac{7}{10} < 1$. La constante es más grande: lo medido anda por $8$ a $10$ comparaciones por elemento.

La idea del híbrido es no pagar esa constante siempre. Uno corre quickselect, que casi nunca se pasa de $4n$, y solo si ya gastó $4n$ comparaciones entrega el pedazo que queda a la mediana de las medianas. El azar se usa mientras conviene; el peor caso lo tapa un algoritmo determinista lineal. Como toda corrida queda acotada por $O(n)$, la esperanza también.

El inciso (a) mira la cola de quickselect y la compara con Markov. El (c) pone a los tres contra tres familias de entradas, y la de claves iguales rompe una hipótesis de la cuenta esperada.

## (a) Distribución de quickselect y Markov

Fijé una permutación de $\{0, \dots, n-1\}$ con $n = 10^5$, y corrí quickselect $10\,000$ veces sobre la misma entrada, buscando la mediana. Lo aleatorio son las monedas del algoritmo, no la entrada.

![Distribución de comparaciones por elemento](ejercicio-09-histograma.png)

| | valor |
|---|---|
| media de $C/n$ | $3{,}389$ |
| mínimo | $1{,}504$ |
| máximo | $8{,}393$ |
| desv. est. | $0{,}979$ |
| peor corrida / media | $2{,}48$ |

La masa se amontona un poco a la izquierda de $4$ y tiene una cola corta hacia la derecha. Ninguna corrida se acercó al peor caso $n(n-1)/2$. El tope $4n$ del híbrido queda a $1{,}18$ veces la media: una fracción chica de las corridas lo cruza, y esas son las que pagan la mediana de las medianas.

**Markov.** Si $X \ge 0$ y $t > 0$, entonces $\Pr[X \ge t\,\mathbb{E}[X]] \le 1/t$. La demostración es de dos líneas: $\mathbb{E}[X] \ge \mathbb{E}[X \cdot [X \ge t\mathbb{E}[X]]] \ge t\,\mathbb{E}[X]\cdot \Pr[X \ge t\mathbb{E}[X]]$, y se divide por $t\,\mathbb{E}[X]$. Solo usa la media, así que es débil. Con $X = C$:

| $t$ | fracción medida | Markov $1/t$ |
|---:|---:|---:|
| $1{,}1$ | $0{,}328$ | $0{,}909$ |
| $1{,}2$ | $0{,}229$ | $0{,}833$ |
| $1{,}5$ | $0{,}058$ | $0{,}667$ |
| $2{,}0$ | $0{,}0035$ | $0{,}500$ |
| $3{,}0$ | $0$ | $0{,}333$ |

Markov se cumple, como tiene que ser, y se pasa por mucho. En $t = 2$ permite la mitad de las corridas y se midió el $0{,}35\,\%$; en $t = 3$ permite un tercio y no hubo ninguna. La cola real es más delgada que lo que se puede decir con solo la media. Aun así Markov basta para saber que pasarse de $4n$ no es el caso típico: $4n$ es $t \approx 1{,}18$ veces la media, y Markov da $\le 0{,}85$, mientras que lo medido es cerca de $0{,}23$.

## (b) El híbrido

### Algoritmo

Sea $n_0$ el largo de la entrada original y $A$, $k$ el pedazo y el rango que quedan.

1. Mientras $A$ tenga más de $5$ elementos y se hayan gastado **menos** de $4n_0$ comparaciones:
   - elegir un pivote $x$ uniforme en $A$;
   - repartir en menores, iguales y mayores ($m - 1$ comparaciones);
   - seguir en la única cubeta que contiene al $k$-ésimo, actualizando $k$.
2. Si el pivote era la respuesta, devolverlo.
3. Si ya se gastaron $4n_0$ comparaciones, devolver la mediana de las medianas de $A$ con el $k$ que quedó.

La mediana de las medianas: grupos de $5$, mediana de cada grupo por inserción, pivote = mediana de esas $\lceil m/5 \rceil$ medianas calculada por recursión, tres cubetas, recursión en una.

### Demostración de correctitud

Los tres algoritmos son correctos por el mismo invariante.

**Invariante.** En todo momento el $k$-ésimo menor del pedazo $A$ es el $k_0$-ésimo menor de la entrada original.

*Quickselect.* Vale al empezar, con $A$ la entrada y $k = k_0$. El pivote $x$ parte en $L = \{a : a < x\}$, $E = \{a : a = x\}$ y $G = \{a : a > x\}$. Si $k < |L|$, el $k$-ésimo está en $L$ y es el $k$-ésimo de $L$. Si $|L| \le k < |L| + |E|$, el $k$-ésimo es $x$. Si $k \ge |L| + |E|$, está en $G$ y es el $(k - |L| - |E|)$-ésimo de $G$. La cubeta de los iguales no es un adorno: todos los iguales a $x$ salen del problema de una vez.

*Mediana de las medianas.* El mismo reparto, con un pivote que no es al azar sino la mediana de las medianas. El argumento no usa cómo se eligió $x$, solo que se reparte bien. El caso base, $|A| \le 5$, ordena el grupo y devuelve la posición $k$.

*Híbrido.* Cada ronda de quickselect preserva el invariante. Cuando se corta, el pedazo que queda y su $k$ siguen cumpliéndolo, y la mediana de las medianas devuelve ese elemento. Por lo tanto el híbrido siempre responde el $k_0$-ésimo.

**Terminación.** Cada ronda de quickselect saca al menos los iguales al pivote, así que $|A|$ baja. La mediana de las medianas termina porque las dos llamadas recursivas son sobre $\lceil m/5 \rceil$ y a lo sumo $7m/10 + 6$, las dos estrictamente menores que $m$ para $m \ge 6$. El híbrido o bien termina en quickselect, o bien entrega un pedazo más chico a un algoritmo que termina.

### Complejidad temporal

**Peor caso, $O(n)$.** Sea $n = n_0$ el tamaño original. El híbrido mira el tope al **empezar** cada ronda. La última ronda de quickselect arranca con menos de $4n$ comparaciones ya gastadas y cobra $m - 1 \le n - 1$. En total la fase aleatoria gasta menos de $5n$ comparaciones, y deja un pedazo de $m \le n$ elementos.

Falta acotar la mediana de las medianas sobre esos $m$. Hay $\lceil m/5 \rceil$ medianas y $x$ es la mediana de ellas, así que al menos $\lceil \frac12 \lceil m/5 \rceil \rceil$ son $\ge x$. Cada una arrastra dos elementos más de su grupo. Descontando el grupo de $x$ y el último grupo, que puede estar incompleto,
$$3\Bigl(\Bigl\lceil \tfrac12 \Bigl\lceil \tfrac{m}{5} \Bigr\rceil \Bigr\rceil - 2\Bigr) \ge \tfrac{3m}{10} - 6$$
elementos son $\ge x$, y por simetría otros tantos son $\le x$. La cubeta de la recursión tiene a lo sumo $7m/10 + 6$ elementos. Con $a$ la constante del trabajo lineal (ordenar grupos y repartir),
$$T(m) \le T(\lceil m/5 \rceil) + T(7m/10 + 6) + am.$$
**El paso que cierra la cuenta:** $\frac15 + \frac{7}{10} = \frac{9}{10} < 1$. Ese décimo paga los $+1$ y $+6$. Por inducción fuerte, $T(m) \le cm$ para un $c$ que se elige así: si $m < 140$, $T(m)$ es constante y basta $c$ grande; si $m \ge 140$,
$$T(m) \le c\Bigl(\tfrac{m}{5} + 1\Bigr) + c\Bigl(\tfrac{7m}{10} + 6\Bigr) + am = \tfrac{9cm}{10} + 7c + am,$$
y eso es $\le cm$ cuando $c(\frac{m}{10} - 7) \ge am$. Con $m \ge 140$ se tiene $\frac{m}{10} - 7 \ge \frac{m}{20}$, así que basta $c \ge 20a$. Entonces $T(m) = O(m) = O(n)$.

El híbrido, en **cualquier** corrida, gasta $< 5n + T(m) = O(n)$ comparaciones. El peor caso es $O(n)$.

**Costo esperado, también $O(n)$.** Sea $T_h(x, r)$ el número de comparaciones con la entrada $x$ y las monedas $r$. Acabamos de ver que existe una constante $C$ —por ejemplo $C = 5 + c$— tal que $T_h(x, r) \le C\,|x|$ para **toda** $x$ y **toda** $r$. En particular
$$\max_{|x|=n} \mathbb{E}_r[T_h(x, r)] \le C n = O(n).$$
No hace falta linealidad ni fases: una cota de peor caso es una cota de la esperanza. Eso es lo que se gana al cortar. Quickselect puro no tiene esa cota pathwise: hay monedas con $n(n-1)/2$ comparaciones, y la esperanza $O(n)$ sale de promediar una cola que Markov no descarta del todo.

(El $4n$ no es mágico. La cuenta por fases de quickselect da $\mathbb{E}[C] \le 8n$, y lo medido es $3{,}4n$. Cortar a $4n$ es cortar un poco por encima de lo típico y bastante por debajo de la cota floja de $8n$.)

### Complejidad espacial

Quickselect iterativo con tres listas nuevas por ronda usa $O(n)$ memoria extra: se descarta el pedazo anterior, y el actual nunca es más largo que $n$. La versión in-place del .py reordena el arreglo y usa $O(1)$ extra en esa fase.

La mediana de las medianas es recursiva. Las dos llamadas de cada nivel son secuenciales (primero las medianas, después un lado), así que la pila tiene profundidad $O(\log n)$: cada llamada baja al menos a $7/10$ del tamaño, salvo el techo y el $+6$, que para $n$ grande no importan. En cada marco se guardan las cubetas, de largo $O(n)$ en la raíz y geométricamente menores hacia abajo. El extra total es $O(n)$.

El híbrido es la suma: $O(n)$ extra, $O(\log n)$ de pila si llega a la mediana de las medianas.

## (c) Mediciones y la hipótesis que hay que revisar

Los tres algoritmos sobre $n = 10^5$, buscando la mediana. Quickselect y el híbrido, $40$ corridas cada uno (las monedas cambian); la mediana de las medianas es determinista, una basta. La tabla es $C/n$.

| entrada | quickselect | mediana de medianas | híbrido |
|---|---:|---:|---:|
| al azar | $3{,}24$ ($1{,}83$–$5{,}21$) | $9{,}92$ | $4{,}01$ ($1{,}93$–$10{,}38$) |
| ordenada | $3{,}49$ ($1{,}74$–$6{,}53$) | $7{,}47$ | $3{,}70$ ($1{,}65$–$7{,}72$) |
| todas iguales | $1{,}00$ | $3{,}50$ | $1{,}00$ |

Varias cosas se leen de una vez.

Sobre al azar y ordenada, quickselect y el híbrido andan cerca, y la mediana de las medianas paga su constante. El híbrido sale un poco **peor en media** que quickselect ($4{,}0$ contra $3{,}2$ al azar): cerca de un cuarto de las corridas cruzan $4n$ y entonces pagan $T(m)$ sobre el pedazo, que es lineal pero con constante $8$–$10$. A cambio, el híbrido nunca puede irse a $\Theta(n^2)$. En lo medido el máximo del híbrido fue $10{,}4n$, lineal; el de quickselect, $8{,}4n$ en $10\,000$ corridas, también lineal **en esas corridas**, pero eso no es una garantía.

La entrada ordenada no rompe a quickselect: el pivote es al azar entre los que quedan, no es el primero. Un adversario que manda la lista ordenada no ve las monedas, y la media se queda en $3{,}5n$, la misma orden de magnitud que al azar. Eso es justo la diferencia entre costo esperado y caso promedio.

**El último caso.** Con todas las claves iguales, quickselect y el híbrido hacen exactamente $n - 1$ comparaciones: el primer pivote es igual a todo $A$, la cubeta de los iguales se lleva el arreglo entero, y se devuelve $x$. La mediana de las medianas sigue siendo lineal ($3{,}5n$), porque ordena grupos y reparte aunque no haya nada que descartar por valor.

La hipótesis que hay que revisar es los elementos son distintos.

La cuenta esperada de quickselect por fases lo usa dos veces. Un pivote de rango $r$ deja $r$ menores y $m - 1 - r$ mayores, y se llama central si los dos lados tienen $\le 3m/4$ elementos; con claves distintas hay al menos $m/2$ pivotes centrales, cada ronda es central con probabilidad $\ge 1/2$, y de ahí $\mathbb{E}[C] \le 8n$. Con todas las claves iguales **no hay rangos distintos**: no existe $z_1 < z_2 < \dots < z_n$, y el pivote no parte en dos lados, parte en una sola cubeta de iguales. El lema de los pivotes centrales no se aplica tal cual. El algoritmo, con tres cubetas, no se rompe: se pone **mejor**, $n - 1$ comparaciones, determinista.

Si se partiera en dos, con los iguales a un lado, esta misma entrada haría $n(n-1)/2$ comparaciones, con pivotes al azar y todo. La cubeta de los iguales es lo que hace que la hipótesis «distintos» sea solo de la demostración, no del código. Una batería de permutaciones no tiene claves repetidas y no ve nunca este caso; por eso el enunciado pide medirlo.

## Cómo correrlo

```bash
python3 ejercicio-09.py            # n = 10^5, 10 000 corridas; tarda unos minutos
python3 ejercicio-09.py --rapido   # n y corridas chicos, para depurar
python3 ejercicio-09.py --solo-pruebas
```

Las pruebas comparan contra `sorted(A)[k]`, con repetidos, entrada ordenada y todas las claves iguales. El histograma queda en `figuras/ejercicio-09-histograma.png`.
