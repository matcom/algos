# Ejercicio 9: quickselect, Markov y un híbrido con la mediana de las medianas

## Enunciado

**[implementar y medir]** (capítulos 6 y 8) (a) Corre quickselect 10 000 veces sobre
una misma entrada de $n = 10^5$ elementos distintos buscando la mediana, y dibuja la
distribución del número de comparaciones dividido entre $n$. Compara la fracción de
corridas que pasan de $t$ veces la media con lo que permite Markov (capítulo 8, §7),
para varios $t$. (b) Diseña un híbrido: quickselect que, si ya gastó $4n$
comparaciones, sigue con la mediana de las medianas del capítulo 6 sobre el pedazo
que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también.
(c) Mide el híbrido y los dos algoritmos originales con entradas al azar, ordenadas
y con todas las claves iguales. ¿Qué hipótesis del capítulo 8 hace falta revisar en
el último caso?

## Respuesta corta

- **(a) La cola es mucho más delgada que la de Markov.** En 10 000 corridas la media es
  $3{,}38\,n$ comparaciones, con desviación $0{,}97\,n$. Pasan de $1{,}5$ veces la media el
  5,8 % de las corridas (Markov permite 66,7 %), de 2 veces el 0,32 % (Markov: 50 %), y de
  3 veces ninguna (Markov: 33 %). La peor corrida hizo $2{,}36$ veces la media.
- **(b) El híbrido.** Antes de cada vuelta de quickselect mira cuánto lleva gastado. Si ya
  son $4n$ o más, termina con la mediana de las medianas sobre lo que queda.
  - **Peor caso:** la parte rápida nunca pasa de $5n$, porque una vuelta cuesta menos de
    $n$, y la mediana de las medianas cuesta a lo sumo $c\,m \le c\,n$ sobre un pedazo de
    $m$ elementos. Total $O(n)$, para toda entrada y toda sucesión de pivotes. Con
    pivotes elegidos por un adversario quickselect hace $n/2$ comparaciones por elemento,
    y el híbrido nunca más de $14{,}5\,n$.
  - **Esperado:** con las mismas monedas, el híbrido repite las vueltas de quickselect
    hasta que cambia, y solo cambia si quickselect habría gastado $4n$ o más. Entonces
    $\mathbb E[H] \le \mathbb E[C] + \Pr[C \ge 4n] \cdot c\,n = O(n)$.
  - **El precio:** $4n$ está cerca de la media, y el híbrido cambia en el 24,9 % de las
    corridas. En promedio gasta $3{,}71\,n$ en vez de $3{,}38\,n$.
- **(c) Tres tipos de entrada.**
  - Con pivote al azar, el orden de la entrada no le importa a quickselect.
  - Con todas las claves iguales, el quickselect del capítulo 8 termina en la primera
    vuelta, con $n - 1$ comparaciones, porque tiene una cubeta para los iguales.
- **La hipótesis a revisar** es "elementos distintos", en el lema de los pivotes
  centrales, que sostiene el teorema de las $8n$ comparaciones esperadas.
  - Con tres cubetas el lema sigue valiendo con repetidos, porque los lados solo se
    achican, y lo demuestro.
  - Con la partición en dos ("mayores o iguales" a un lado), el lema falla: con todas
    las claves iguales ningún pivote es central y el costo es $3n^2/8$. El híbrido
    también rescata esa versión: $8{,}5\,n$.

## Modelo

- **Costo:** comparaciones entre elementos. Los índices, las listas y los contadores son
  gratis.
- **Quickselect** es el del capítulo 8, §8: pivote $x$ elegido uniformemente entre los
  elementos del arreglo, con monedas nuevas en cada vuelta. Reparte en menores, iguales
  y mayores, y sigue por la cubeta que contiene la posición $k$. Como en las notas, una
  vuelta sobre $m$ elementos cuenta $m - 1$ comparaciones: una comparación de tres vías
  de cada elemento con el pivote.
- **La mediana de las medianas** es la del capítulo 6, §9, con su propio conteo:
  ordena los grupos de 5 por inserción y reparte con una o dos comparaciones de dos
  vías por elemento. Su peor caso es $T_{MM}(m) \le c\,m$ (capítulo 6, §10).
- Una comparación de tres vías vale a lo sumo dos de dos vías. Mezclar los dos conteos en
  el híbrido cambia constantes, no órdenes.
- La entrada de (a) es fija: $10^5$ enteros distintos al azar, sacados una vez con semilla.
  Lo aleatorio son solo las monedas del algoritmo. Se busca la mediana,
  $k = \lfloor (n-1)/2 \rfloor$.

## (a) La distribución de las comparaciones y Markov

Diez mil corridas de quickselect en Python puro sobre $10^5$ elementos tardan demasiado.
El script hace la partición con numpy (`quickselect_np`), que con el mismo generador elige
los mismos pivotes y cuenta lo mismo que la versión de referencia: se comprueba con
`assert` en 500 entradas chicas. Las 10 000 corridas tardan menos de un minuto.

![Histograma de las comparaciones por elemento en 10 000 corridas de quickselect sobre la misma entrada de cien mil elementos: una campana asimétrica con el máximo cerca de 3 y una cola a la derecha que se apaga antes de 8. Líneas verticales en la media 3,38, en 1,2 y 1,5 veces la media, y en 4n.](codigo/figuras/ej09_distribucion.svg)

La media medida, $3{,}377\,n$, coincide con el valor exacto conocido para la mediana,
$2(1 + \ln 2)\,n \approx 3{,}386\,n$ (Knuth, 1971). Lo que la figura muestra y la media no
dice es la forma: la distribución está concentrada y la cola derecha es corta. La primera
vuelta siempre cuesta $n - 1$, así que ninguna corrida baja de 1. La mejor corrida, con
$1{,}52\,n$, tuvo un primer pivote muy cerca de la mediana.

| $t$ | corridas con $C \ge t \cdot$ media | Markov: a lo sumo $1/t$ |
|---:|---:|---:|
| 1,1 | 32,7 % | 90,9 % |
| 1,2 | 23,0 % | 83,3 % |
| 1,3 | 15,0 % | 76,9 % |
| 1,5 | 5,8 % | 66,7 % |
| 2 | 0,32 % | 50,0 % |
| 3 | 0 % | 33,3 % |

> **Desigualdad de Markov.** Si $X \ge 0$ y $t > 0$, entonces $\Pr[X \ge t\,\mathbb E[X]] \le 1/t$.

Markov se cumple en todas las filas, como tiene que ser, pero queda lejos: en $t = 2$
permite cien veces más corridas de las que hubo. La razón es que Markov usa solo dos datos,
la media y que $X \ge 0$, y por eso tiene que valer también para la peor distribución con
esa media: casi toda la masa en 0 y un poco en $t$ veces la media. La distribución de
quickselect no se parece a esa. Cada vuelta tiene monedas independientes, y una racha de
pivotes malos se vuelve improbable muy rápido.

Un dato para (b): el **24,3 %** de las corridas llega a $4n$ comparaciones.

## (b) El híbrido

```python
def hibrido(A, k, rng, presupuesto=4):
    n, gastado = len(A), 0
    while True:
        if gastado >= presupuesto * n:
            return seleccionar(A, k)        # mediana de las medianas sobre lo que queda
        x = A[rng.randrange(len(A))]
        gastado += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]
```

La implementación completa, que cuenta las dos partes por separado, está en
[`codigo/ej09_quickselect.py`](codigo/ej09_quickselect.py).

### Correctitud

> **Invariante.** Al empezar cada vuelta, el $k$-ésimo menor del arreglo actual $A$ es el $k$-ésimo menor de la entrada.

- **Inicialización:** $A$ es la entrada.
- **Mantenimiento:** es el de quickselect. Si $k$ cae en los menores, los $k + 1$ menores
  de $A$ están todos entre los menores. Si cae en los iguales, la respuesta es $x$. Si
  cae en los mayores, quitar los $|\text{menores}| + |\text{iguales}|$ elementos que están
  antes corre la posición en esa cantidad.
- **Conclusión:** el híbrido devuelve $x$ en el caso de los iguales, o el $k$-ésimo de
  $A$ calculado por la mediana de las medianas, que es correcta para toda entrada (también
  con repetidos, por su cubeta de iguales). Por el invariante, las dos respuestas son el
  $k$-ésimo de la entrada.
- **Terminación:** cada vuelta que no termina quita al menos el pivote, así que $|A|$ baja
  estrictamente, y la mediana de las medianas termina.

### Peor caso

> **Teorema 1.** Para toda entrada de $n$ elementos y toda sucesión de pivotes, el híbrido hace a lo sumo $5n + c\,n$ comparaciones, donde $c$ es la constante del peor caso de la mediana de las medianas.

*Demostración.* Sea $q$ lo gastado por la parte rápida. Una vuelta solo se ejecuta si,
antes de ella, $q < 4n$, y cuesta $|A| - 1 \le n - 1$. Así que después de cualquier vuelta
$q < 4n + n - 1 < 5n$. Si el híbrido cambia, el pedazo que queda tiene $m \le n$
elementos, y la mediana de las medianas cuesta $T_{MM}(m) \le c\,m \le c\,n$. $\square$

El teorema no usa el azar ni que los elementos sean distintos: vale aunque los pivotes los
elija un adversario. El script lo prueba con el peor adversario de cada vuelta: el pivote
es el extremo más alejado de la posición buscada, así que cada vuelta quita un solo
elemento.

| $n$ | quickselect / $n$ | híbrido / $n$ | parte rápida / $n$ | mediana de medianas / $n$ |
|---:|---:|---:|---:|---:|
| 250 | 124,5 | 13,22 | 4,94 | 8,28 |
| 1 000 | 499,5 | 14,12 | 4,99 | 9,13 |
| 4 000 | 1 999,5 | 14,46 | 5,00 | 9,46 |
| 8 000 | 3 999,5 | 13,69 | 5,00 | 8,69 |

Quickselect hace $\approx n^2/2$ comparaciones con esos pivotes. El híbrido gasta casi
exactamente $5n$ en la parte rápida, como dice la demostración, y la mediana de las
medianas termina el trabajo sobre un pedazo de $n - 5$ elementos.

![Comparaciones por elemento contra n, en escala logarítmica, con pivotes de adversario: quickselect sube en línea recta, proporcional a n; el híbrido queda plano, cerca de 14.](codigo/figuras/ej09_adversario.svg)

### Costo esperado

> **Teorema 2.** Para toda entrada, $\mathbb E[H] \le \mathbb E[C] + \Pr[C \ge 4n] \cdot c\,n \le 8n + c\,n$, donde $H$ son las comparaciones del híbrido y $C$ las de quickselect.

*Demostración.* Corremos quickselect y el híbrido con las **mismas monedas**: el pivote de
la vuelta $j$ es el mismo en los dos mientras ambos sigan en la parte de quickselect.
Mientras el híbrido no cambia, hace exactamente las vueltas de quickselect.

- Si quickselect termina habiendo gastado menos de $4n$, el híbrido no cambia nunca y
  gasta lo mismo: $H = C$.
- Si el híbrido cambia, lo hace con $q \ge 4n$ ya gastado y sin haber terminado, así que
  quickselect habría gastado $C \ge q \ge 4n$. La parte rápida del híbrido es un prefijo de
  las vueltas de quickselect, así que cuesta a lo sumo $C$. La mediana de las medianas
  cuesta a lo sumo $c\,n$.

En los dos casos $H \le C + [C \ge 4n] \cdot c\,n$. Tomando esperanza,
$\mathbb E[H] \le \mathbb E[C] + \Pr[C \ge 4n]\, c\,n$. Por el teorema del capítulo 8, §9,
$\mathbb E[C] \le 8n$, y la probabilidad es a lo sumo 1. $\square$

Hay que notar dos cosas.

- **Markov no ayuda aquí.** Con $\mathbb E[C] \le 8n$, Markov da $\Pr[C \ge 4n] \le 2$, que no
  dice nada. La demostración no lo necesita: el término es a lo sumo $c\,n$ y basta.
- **Lo que mide el experimento.** En 10 000 corridas sobre la entrada de (a), el híbrido
  cambió en el **24,9 %** (la tabla de (a) predecía el 24,3 %). El pedazo que le quedaba
  era en promedio $0{,}20\,n$, y la mediana de las medianas gastó en él $1{,}9\,n$ de media.
  El híbrido promedió $3{,}71\,n$, un 10 % más que quickselect.

El umbral es una perilla. Con un presupuesto mayor, el peor caso empeora, $(p + 1)n + c\,n$,
pero el cambio se vuelve raro:

| presupuesto | corridas que cambian | comparaciones / $n$, media | máximo |
|---:|---:|---:|---:|
| $4n$ | 24,9 % | 3,71 | 12,59 |
| $5n$ | 6,4 % | 3,47 | 11,03 |
| $6n$ | 1,2 % | 3,40 | 10,03 |

Con $6n$ el híbrido cuesta en promedio casi lo mismo que quickselect, y su peor caso
sigue siendo lineal.

## (c) Al azar, ordenada, todas iguales

Comparaciones por elemento con $n = 10^5$, buscando la mediana. Quickselect y el híbrido
son la media de 30 corridas; la mediana de las medianas es determinista.

| entrada | quickselect | mediana de las medianas | híbrido | cambios del híbrido |
|---|---:|---:|---:|---:|
| al azar | 3,52 | 9,85 | 3,32 | 6 de 30 |
| ordenada | 3,42 | 7,47 | 3,46 | 5 de 30 |
| todas iguales | 1,00 | 3,50 | 1,00 | 0 de 30 |

![Barras de comparaciones por elemento para quickselect, la mediana de las medianas y el híbrido en las tres entradas: la mediana de las medianas es siempre la más cara; con todas las claves iguales quickselect y el híbrido hacen exactamente una comparación por elemento.](codigo/figuras/ej09_entradas.svg)

- **Al azar y ordenada cuestan lo mismo a quickselect y al híbrido.** El pivote es
  un elemento uniforme y el costo de cada vuelta depende solo de los rangos de los
  pivotes, no de dónde están en el arreglo. Las diferencias de la tabla (3,52 contra 3,42)
  son ruido: con desviación $0{,}97$ por corrida, la media de 30 corridas tiene un error
  típico de $0{,}18$. Por lo mismo, el híbrido salió más barato que quickselect en la
  primera fila: las dos columnas usan monedas distintas.
- **La mediana de las medianas sí ve el orden.** Con la entrada ordenada, cada grupo de 5
  ya está ordenado y la inserción lo confirma con 4 comparaciones. Al azar, ordenar el
  grupo cuesta más.
- **Todas iguales.** Quickselect elige un pivote igual a todos. La cubeta de los iguales
  tiene los $n$ elementos, $k$ cae en ella y devuelve el pivote: exactamente $n - 1$
  comparaciones. La mediana de las medianas hace 4 comparaciones por grupo (0,8 por
  elemento), 2 por elemento al repartir (no es menor, sí es igual) y la misma cuenta
  sobre las $n/5$ medianas: $T(n) = 2{,}8\,n + T(n/5)$, es decir,
  $2{,}8\,n / (1 - 1/5) = 3{,}5\,n$, como se midió.
- **Tiempos.** Quickselect tarda unos 0,035 s por corrida y la mediana de las medianas
  unos 0,14 s: 4 veces más, cuando las comparaciones dicen 2,8. Los segundos incluyen
  construir listas, las llamadas recursivas y el ruido de la máquina; el conteo no.

### La hipótesis que hay que revisar

El teorema de las $8n$ comparaciones esperadas del capítulo 8 está enunciado para "toda
entrada de $n$ elementos **distintos**". La demostración usa esa hipótesis en un solo
lugar: el lema de que al menos $m/2$ de los pivotes son **centrales**, es decir, dejan a
cada lado (menores y mayores) a lo sumo $3m/4$ elementos. Las notas dicen que "el caso con
repetidos solo achica los lados". Con tres cubetas eso se puede demostrar.

> **Lema (con repetidos).** Si $A$ tiene $m$ elementos, con repetidos o no, al menos $m/2$ de sus posiciones dan un pivote central para la partición en tres cubetas.

*Demostración.* Ordenemos $A$ como $z_0 \le z_1 \le \dots \le z_{m-1}$, y sea $z_r$ el pivote,
en la posición $r$ del orden. Los menores que $z_r$ están todos antes de la posición $r$,
así que son a lo sumo $r$. Los mayores están todos después, así que son a lo sumo
$m - 1 - r$. Con elementos distintos son exactamente $r$ y $m - 1 - r$, y las notas
cuentan al menos $m/2$ rangos $r$ con $r \le 3m/4$ y $m - 1 - r \le 3m/4$. Con repetidos,
esas mismas posiciones dejan lados aún más chicos, así que siguen siendo centrales.
$\square$

El resto de la demostración no usa la hipótesis. Así que **el teorema de las $8n$ vale
para toda entrada**, y la fila "todas iguales" es el caso extremo: todo pivote deja los dos
lados vacíos.

**El error plantado: la partición en dos.** El lema depende de que los iguales tengan su
cubeta. La variante del capítulo 8, §6, que manda los iguales con los mayores
(`ronda_dos` en el script), no la tiene. Con todas las claves iguales, cualquier pivote
deja $m - 1$ elementos en "mayores o iguales": **ningún** pivote es central, y el lema es
falso. Cada vuelta quita solo el pivote y baja $k$ en uno, así que el costo es exactamente
$\sum_{j=0}^{k} (n - 1 - j) \approx 3n^2/8$ para la mediana, sea cual sea la moneda.

| $n$ | quickselect en dos partes / $n$ | híbrido en dos partes / $n$ |
|---:|---:|---:|
| 1 000 | 374,8 | 8,46 |
| 2 000 | 749,8 | 8,48 |
| 100 000 | 37 499,8 | 8,50 |

El híbrido con la partición en dos sigue siendo lineal, porque el teorema 1 no usó ni el
azar ni las claves distintas: gasta $4n$ en vueltas inútiles y la mediana de las medianas,
que tiene su cubeta de iguales, termina con $3{,}5\,n$ más. (La cifra de $n = 10^5$ para
quickselect sale de la fórmula, comprobada con `assert` para $n \le 2\,000$.) Una batería de
pruebas con elementos distintos, como la de (a), no distingue las dos particiones.

## Casos de prueba

[`codigo/ej09_quickselect.py`](codigo/ej09_quickselect.py) comprueba con `assert`:

1. **Contra `sorted`:** 3000 instancias al azar con muchos, pocos o ningún repetido, para
   quickselect con tres y con dos partes, la mediana de las medianas y el híbrido con
   presupuestos $0$, $n$ y $4n$ (con presupuesto 0 todo lo hace la mediana de las
   medianas) y con pivotes de adversario.
2. **El teorema 1:** en esas instancias, la parte rápida del híbrido nunca llega a
   $(p + 1)\,n$.
3. **Numpy contra la referencia:** en 500 entradas, `quickselect_np` y `hibrido_np` dan la
   misma respuesta y el mismo número de comparaciones que las versiones en Python puro con
   la misma semilla.
4. **El costo exacto con claves iguales:** $n - 1$ con tres partes y
   $\sum_{j=0}^{k} (n - 1 - j)$ con dos, para varios $n$ y $k$.
5. **Todas las respuestas** de los experimentos se comparan con la respuesta correcta.

Salida del script (tarda unos 5 minutos):

```
pruebas: todas pasan (3000 instancias con repetidos contra sorted, numpy = referencia en 500 casos, costo exacto con claves iguales)

(a) 10 000 corridas, n = 10^5, mediana (37 s)
    comparaciones / n: media 3,377, desviación 0,971, mínimo 1,52, máximo 7,96 = 2,36 veces la media
       t   fracción con C >= t·media  Markov 1/t
     1,1                      0,3267       0,909
     1,2                      0,2302       0,833
     1,3                      0,1495       0,769
     1,5                      0,0578       0,667
     2,0                      0,0032       0,500
     3,0                      0,0000       0,333
    fracción con C >= 4n: 0,2427

(b) híbrido, 10 000 corridas con n = 10^5: cambia a la mediana de las medianas en 24,9 %
    pedazo que queda al cambiar: media 0,1956 n, máximo 0,8125 n
    lo que gasta la mediana de las medianas ahí: media 1,9047 n, máximo 8,0069 n
    comparaciones / n del híbrido: media 3,714, máximo 12,59
    con presupuesto 5n (2000 corridas): cambia en 6,4 %, comparaciones / n: media 3,467, máximo 11,03
    con presupuesto 6n (2000 corridas): cambia en 1,2 %, comparaciones / n: media 3,400, máximo 10,03

    con pivotes de adversario (siempre el extremo más lejano):
       n  quickselect / n  híbrido / n  rápida / n  mediana de medianas / n  pedazo
     250            124,5        13,22        4,94                     8,28     245
     500            249,5        13,71        4,97                     8,74     495
    1000            499,5        14,12        4,99                     9,13     995
    2000            999,5        14,18        4,99                     9,19    1995
    4000           1999,5        14,46        5,00                     9,46    3995
    8000           3999,5        13,69        5,00                     8,69    7995

(c) comparaciones / n con n = 10^5 (quickselect e híbrido: media de 30 corridas)
       entrada  quickselect  mediana de medianas  híbrido  cambios
       al azar         3,52                 9,85     3,32     6/30
      ordenada         3,42                 7,47     3,46     5/30
 todas iguales         1,00                 3,50     1,00     0/30
    segundos por corrida:
       al azar        0,035                0,141    0,034
      ordenada        0,023                0,073    0,024
 todas iguales        0,005                0,027    0,005

La variante en dos partes (iguales con los mayores), todas las claves iguales:
       n  quickselect dos / n  híbrido dos / n
    1000                374,8             8,46
    2000                749,8             8,48
  100000              37499,8             8,50

(datos para las figuras en figuras/ej09_datos.json)
```

Para reproducir los resultados y las figuras (el segundo script lee los datos que deja el
primero):

```bash
python3 codigo/ej09_quickselect.py
python3 codigo/ej09_figuras.py
```

## Conclusión

| Pregunta | Respuesta |
|:---|:---|
| (a) cola contra Markov | $\Pr[C \ge 2 \cdot \text{media}] = 0{,}32$ %, frente al 50 % que permite Markov |
| (b) peor caso del híbrido | a lo sumo $5n + c\,n$, sin usar azar ni claves distintas |
| (b) esperado del híbrido | $\mathbb E[C] + \Pr[C \ge 4n]\, c\,n = O(n)$; medido $3{,}71\,n$ |
| (c) entrada ordenada | igual que al azar para quickselect; más barata para la mediana de medianas |
| (c) todas iguales | $n - 1$ con tres cubetas; $3n^2/8$ con dos, salvo en el híbrido |
| hipótesis a revisar | "elementos distintos" en el lema de los pivotes centrales |

Markov es una garantía que solo usa la media, y por eso es tan débil frente a una
distribución concreta. El híbrido compra un peor caso lineal con un 10 % del costo
promedio, y menos si se sube el umbral. La hipótesis "elementos distintos" de la
demostración no hacía falta para la partición en tres, y era esencial para la partición en
dos: la demostración dice qué entradas hay que probar.
