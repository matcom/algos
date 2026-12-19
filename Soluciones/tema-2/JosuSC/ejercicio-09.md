# Ejercicio 9: La distribución de quickselect y un híbrido con peor caso lineal

> **Enunciado.** **[implementar y medir]** (capítulos 6 y 8) (a) Corre quickselect 10 000 veces sobre una misma entrada de $n = 10^5$ elementos distintos buscando la mediana, y dibuja la distribución del número de comparaciones dividido entre $n$. Compara la fracción de corridas que pasan de $t$ veces la media con lo que permite Markov (capítulo 8, §7), para varios $t$. (b) Diseña un híbrido: quickselect que, si ya gastó $4n$ comparaciones, sigue con la mediana de las medianas del capítulo 6 sobre el pedazo que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también. (c) Mide el híbrido y los dos algoritmos originales con entradas al azar, ordenadas y con todas las claves iguales. ¿Qué hipótesis del capítulo 8 hace falta revisar en el último caso?

El código es `pruebas/prueba_ejercicio_09.py` (biblioteca estándar; unos 3 minutos, casi todo las 10 000 corridas). Usa, sin cambios, el `quickselect` del capítulo 8, §8 y el `seleccionar` (mediana de las medianas) del capítulo 6, §9, con sus conteos: quickselect cobra $m - 1$ comparaciones por partición de un subarreglo de $m$ elementos, y `seleccionar` cuenta cada comparación de la inserción en los grupos y del reparto. Todos los números de este documento salen de una corrida de ese archivo.

## 1. (a) 10 000 corridas sobre la misma entrada

La entrada es una permutación fija de $10^5$ enteros distintos (`random.Random(2026).sample(...)`), se busca la mediana ($k = 49\,999$), y lo único que cambia de una corrida a otra son las monedas de quickselect. Las 10 000 corridas devolvieron la mediana correcta.

| estadística de $C/n$ | valor |
|---|---|
| media | $3{,}3954$ |
| esperanza exacta (fórmula de abajo) | $3{,}3854$ |
| desviación estándar | $0{,}9857$ |
| mínimo | $1{,}509$ |
| mediana | $3{,}269$ |
| percentiles 90, 99 y 99,9 | $4{,}75$; $6{,}11$; $7{,}32$ |
| máximo | $9{,}281$ |

![Distribución de C/n](Ilustraciones/ejercicio-09-distribucion.png)

**La media coincide con la exacta.** La esperanza de quickselect para el $q$-ésimo menor ($q$ desde 1) con este conteo tiene forma cerrada, la del análisis de Knuth del algoritmo FIND de Hoare ("Mathematical analysis of algorithms", congreso IFIP, 1971):
$$\mathbb E[C_{n,q}] = 2\Big[(n+1)H_n - (n + 3 - q)\,H_{n+1-q} - (q + 2)\,H_q + n + 3\Big].$$
La prueba no la toma de memoria: la compara, en aritmética exacta, con la recurrencia
$$E(m, k) = (m - 1) + \frac1m\Big(\sum_{r > k} E(r, k) + \sum_{r < k} E(m - 1 - r,\ k - r - 1)\Big), \qquad E(1, 0) = 0,$$
para todos los $m \le 40$ y todos los $k$ ($r$ es el rango del pivote, uniforme en el subarreglo). Con $n = 10^5$ y la mediana da $3{,}3854\,n$, y tiende a $2(1 + \ln 2)\,n \approx 3{,}3863\,n$. La media medida está a una desviación del error estándar ($0{,}0099$).

**La distribución no depende de la entrada.** Con claves distintas, el pivote al azar tiene un rango uniforme en el subarreglo, y el subarreglo siguiente solo depende de ese rango. El costo es una función de la sucesión de rangos, la "cadena de rangos" de la recurrencia de arriba, que no mira los datos. La prueba lo comprueba de dos maneras: con la entrada ordenada, el índice del pivote **es** su rango, y quickselect y la cadena dan la misma cuenta con la misma semilla (200 casos); y 10 000 corridas de la cadena dan media $3{,}3843$ y distancia de Kolmogorov-Smirnov $0{,}010$ con las 10 000 corridas reales. Es la garantía del capítulo 8, §1 llevada al extremo: el adversario puede elegir cualquier entrada de claves distintas, y la distribución del costo es la misma.

**Markov contra lo medido.** Con $X = C$ y $\mathbb E[X]$ estimada por la media:

| $t$ | $\Pr[C \ge t \cdot \text{media}]$ medida | Markov, $1/t$ | Markov dividido entre lo medido |
|---|---|---|---|
| 1,1 | 0,3273 | 0,9091 | 2,8 |
| 1,25 | 0,1898 | 0,8000 | 4,2 |
| 1,5 | 0,0590 | 0,6667 | 11 |
| 1,75 | 0,0139 | 0,5714 | 41 |
| 2 | 0,0020 | 0,5000 | 250 |
| 2,5 | 0,0002 | 0,4000 | 2 000 |
| 3 | 0 (de 10 000) | 0,3333 | — |

Markov se cumple siempre (la prueba lo verifica) y es cada vez más flojo: con $t = 2$ permite el 50 % y pasó el 0,2 %. Es lo que dice el capítulo 8, §7: Markov solo usa la media, y la cola real es mucho más delgada. La cola cae muy rápido: entre $t = 1{,}25$ y $t = 2$, cada cuarto de media más divide la fracción entre 3 y 7, y ninguna corrida llegó a $3 \times$ la media ($10{,}19\,n$).

**Dos umbrales que importan para (b).** El 24,85 % de las corridas pasa de $4n$ y el 6,9 % de $5n$; solo 3 de 10 000 pasan de $8n$, la cota de la esperanza del capítulo 8, §9. Una cota de la **esperanza** no es una cota de cada corrida: tres corridas la superaron.

## 2. (b) El híbrido

```python
def hibrido(A, k, cuenta, rng=random):
    n, gastado = len(A), 0
    while True:
        if gastado >= 4 * n:                       # ya gastó 4n: cambia de algoritmo
            c = [0]
            r = seleccionar(A, k, c)                # mediana de las medianas, capítulo 6
            cuenta[0] += gastado + c[0]
            return r
        x = rng.choice(A)                          # una vuelta de quickselect
        gastado += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            cuenta[0] += gastado
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]
```

**Correctitud.** Cada vuelta conserva el invariante de quickselect: el $k$-ésimo del pedazo actual es el elemento buscado (capítulo 8, §8). Si se cambia de algoritmo, `seleccionar` devuelve el $k$-ésimo del pedazo (capítulo 6, §9). El híbrido siempre responde bien: es Las Vegas. La prueba lo compara con `sorted` en 2 000 instancias con repetidos, con monedas al azar y con dos adversarios.

**Peor caso $O(n)$, para toda entrada y toda sucesión de monedas.**

*Demostración.* Sea $n$ el tamaño inicial. La parte de quickselect revisa `gastado` antes de cada vuelta, así que toda vuelta empieza con `gastado` $< 4n$; cada vuelta suma $m - 1 < n$, porque el pedazo nunca tiene más de $n$ elementos. Entonces, en todo momento, la parte de quickselect lleva
$$\text{gastado} < 4n + n = 5n.$$
Si hay cambio, la mediana de las medianas corre sobre un pedazo de $n' \le n$ elementos, y el capítulo 6, §10 demuestra $T(n') \le c\,n'$ para una constante $c$ (allí, $c = 20a$, con $a$ el trabajo lineal por elemento). En total,
$$C_{\text{híbrido}} < 5n + c\,n' \le (5 + c)\,n = O(n). \qquad \square$$

El paso que sostiene todo es que la revisión se haga **antes** de cada vuelta, con el contador acumulado: así la parte de quickselect no puede pasar de $5n$ por más malas que sean las monedas. Y que la mediana de las medianas sea lineal en el **peor** caso, sin azar: ninguna moneda puede romperla.

**Costo esperado $O(n)$, para toda entrada.**

*Demostración.* Acoplemos el híbrido con un quickselect completo que use **las mismas monedas**. Hasta el cambio, los dos hacen exactamente las mismas vueltas, así que la parte de quickselect del híbrido es un prefijo de la corrida completa: $\text{gastado} \le C_{QS}$ en cada ejecución. Por el teorema del capítulo 8, §9, $\mathbb E[C_{QS}] \le 8n$ (o $4n$ con el ejercicio 3 de ese capítulo). La parte de la mediana de las medianas cuesta a lo sumo $c\,n$ si hay cambio y 0 si no. Por linealidad,
$$\mathbb E[C_{\text{híbrido}}] \le \mathbb E[C_{QS}] + c\,n \cdot \Pr[\text{cambio}] \le 8n + c\,n = O(n). \qquad \square$$
El cambio solo ocurre si el quickselect completo gasta al menos $4n$ antes de terminar, así que $\Pr[\text{cambio}] \le \Pr[C_{QS} \ge 4n]$, que medido es $0{,}25$.

**Con monedas adversarias.** Para ver el peor caso hay que ponerse en el lugar de un adversario que **elige las monedas**: el pivote es siempre el máximo del pedazo. Quickselect borra un elemento por vuelta y hace $(n-1) + (n-2) + \dots + \lfloor (n-1)/2 \rfloor \approx 3n^2/8$ comparaciones; el híbrido gasta un poco más de $4n$, cambia y termina con la mediana de las medianas:

| $n$ | quickselect, adversario | híbrido, adversario | cambió con un pedazo de |
|---|---|---|---|
| 1 000 | $375{,}2\,n$ | $14{,}06\,n$ | 995 |
| 2 000 | $750{,}2\,n$ | $14{,}30\,n$ | 1 995 |
| 4 000 | $1\,500{,}2\,n$ | $14{,}48\,n$ | 3 995 |

Quickselect crece como $0{,}375\,n^2$; el híbrido se queda en unas $14\,n$: $4n$ y poco de quickselect más unas $9{,}5$ comparaciones por elemento de la mediana de las medianas, en línea con lo que midió el capítulo 6, §10 (siempre por debajo de 10 por elemento). La prueba verifica en cada caso que la parte de quickselect quedó entre $4n$ y $5n$ y que la otra no pasó de $20$ por elemento del pedazo.

Esta idea tiene nombre: *introselect*, de D. R. Musser, "Introspective sorting and selection algorithms" (*Software: Practice and Experience*, 1997), que hace lo mismo con quicksort y heapsort en el `sort` de muchas bibliotecas.

## 3. (c) Al azar, ordenada y todas iguales

$n = 10^5$, la mediana; quickselect y el híbrido con 100 corridas cada uno (con las mismas monedas), la mediana de las medianas una vez porque es determinista. Comparaciones por elemento:

| entrada | algoritmo | media | máximo | ms por corrida | corridas que cambian |
|---|---|---|---|---|---|
| al azar | quickselect | 3,560 | 6,614 | 18,9 | — |
| al azar | mediana de medianas | 9,974 | 9,974 | 120,5 | — |
| al azar | híbrido | 3,822 | 10,282 | 25,2 | 26 % |
| ordenada | quickselect | 3,299 | 6,356 | 18,9 | — |
| ordenada | mediana de medianas | 7,473 | 7,473 | 78,8 | — |
| ordenada | híbrido | 3,551 | 8,495 | 20,1 | 23 % |
| todas iguales | quickselect | 1,000 | 1,000 | 3,5 | — |
| todas iguales | mediana de medianas | 3,500 | 3,500 | 19,2 | — |
| todas iguales | híbrido | 1,000 | 1,000 | 3,9 | 0 % |

**Al azar y ordenada.** Para quickselect son la misma distribución (sección 1): $3{,}56$ y $3{,}30$ difieren por ruido de 100 corridas (el error estándar es $0{,}1$). La mediana de las medianas sí distingue: es determinista y la inserción en grupos ya ordenados cuesta menos ($7{,}47$ contra $9{,}97$). El híbrido paga su seguro: cambia en una de cada cuatro corridas, porque $4n$ está cerca de la media ($3{,}39\,n$), y en esas corridas la mediana de las medianas cobra unas $9{,}5$ comparaciones por elemento sobre un pedazo que mide en promedio $0{,}21\,n$. Resultado: $0{,}26\,n$ más que quickselect en promedio, y un máximo de $10{,}3\,n$. A cambio, ninguna sucesión de monedas lo lleva a $n^2$. Un umbral de $6n$ cambiaría en el 1,3 % de las corridas, con un peor caso de $7n + cn$: el umbral elige entre costo esperado y constante del peor caso.

**Todas iguales.** Quickselect elige un pivote, lo compara con los otros $n - 1$, encuentra que todos van a la cubeta de los iguales, que contiene al $k$-ésimo, y termina: **exactamente $n - 1$ comparaciones**, la mejor entrada posible. El híbrido no llega a cambiar. La mediana de las medianas también lo resuelve en una partición, más el costo del pivote: $3{,}5$ por elemento.

**La hipótesis que hay que revisar: "elementos distintos".** El capítulo 8, §9 la usa explícitamente ("Suponemos elementos distintos (el caso con repetidos solo achica los lados)"): el lema de los pivotes centrales habla del **rango** $r$ del pivote, que con repetidos no está definido, y toda la sección 1 de este ejercicio (la cadena de rangos, la fórmula exacta, que la distribución no dependa de la entrada) también lo supone. Con todas iguales la distribución cambia por completo: es un punto, $n - 1$.

¿Se rompe el teorema? No, **gracias a la cubeta de iguales**. Ordenemos los $m$ elementos del pedazo desempatando como sea, y llamemos **posición** al lugar de cada uno en ese orden. Un pivote al azar está en una posición uniforme $r$, y como los empatados con él no cuentan como menores ni como mayores, hay a lo sumo $r$ menores estrictos y a lo sumo $m - 1 - r$ mayores estrictos. Si la posición es central en el sentido del capítulo 8, §9, los dos lados estrictos tienen a lo sumo $3m/4$ elementos, y el lema ("al menos $m/2$ centrales") vale con posiciones en vez de rangos. El argumento de fases sigue palabra por palabra: **quickselect con partición en tres hace a lo sumo $8n$ comparaciones esperadas también con repetidos**. Era lo que el capítulo decía entre paréntesis, ahora demostrado.

Lo que sí se rompe es la variante del error plantado del capítulo 8, §6, con partición en dos (menores a un lado, **mayores o iguales** al otro). Con todas las claves iguales, cada vuelta solo saca al pivote, y para la mediana de $n = 2\,000$ claves iguales hace $1\,499\,500$ comparaciones, $0{,}375\,n^2$, contra $1\,999$ de la partición en tres. Es el mismo fenómeno que el capítulo 8, §6 midió para quicksort: la hipótesis "distintos" de la demostración señalaba la entrada que la batería de permutaciones nunca prueba.

## 4. Comprobación con código

| Comprobación | Resultado |
|---|---|
| fórmula exacta contra la recurrencia, $m \le 40$, todos los $k$ | iguales en aritmética exacta |
| quickselect con entrada ordenada contra la cadena de rangos | misma cuenta en 200 casos |
| (a) 10 000 corridas, $n = 10^5$ | todas correctas; media $3{,}3954$ contra $3{,}3854$ exacta |
| (a) Markov | se cumple para todo $t$ de la tabla |
| (a) cadena de rangos contra corridas reales | media $3{,}3843$; distancia KS $0{,}010$ |
| (b) híbrido contra `sorted`, con repetidos | 2 000 instancias × 3 fuentes de monedas |
| (b) adversario | quickselect $= \sum_{j=q}^{n-1} j$; híbrido con parte de quickselect en $[4n, 5n)$ y la otra $\le 20$ por elemento |
| (c) todas iguales | quickselect: exactamente $n - 1$; partición en dos: $0{,}375\,n^2$ |

## 5. Resumen

| Pregunta | Respuesta |
|---|---|
| (a) | Media $3{,}395\,n$ (exacta $3{,}385\,n$), desviación $0{,}99\,n$, máximo $9{,}28\,n$. La cola real es mucho más delgada que Markov: $0{,}2$ % contra 50 % en $t = 2$. Con claves distintas la distribución no depende de la entrada. |
| (b) | Quickselect hasta $4n$ y después la mediana de las medianas. Peor caso $< 5n + cn$ porque se revisa antes de cada vuelta y la mediana de las medianas es lineal sin azar; esperado $\le 8n + cn$ acoplando con un quickselect completo. Con monedas adversarias: $14\,n$ contra $0{,}375\,n^2$. |
| (c) | Al azar y ordenada: quickselect $\approx 3{,}4\,n$, mediana de las medianas $7{,}5$–$10\,n$, híbrido $\approx 3{,}6$–$3{,}8\,n$ (cambia en una de cada cuatro). Todas iguales: $n - 1$ para quickselect y el híbrido. |
| La hipótesis | "Elementos distintos" (capítulo 8, §9). Con la partición en tres el teorema sigue valiendo, cambiando rango por posición; con la partición en dos, todas iguales es cuadrático. |
