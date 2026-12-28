# Ejercicio 10: tres situaciones del laboratorio

## Enunciado

Un laboratorio de cómputo tiene cuatro servidores iguales y recibe cada noche unos 200 trabajos con su duración estimada. (a) Hay que repartirlos para que el último termine lo antes posible. (b) Algunas noches hay más trabajo del que cabe en 8 horas por servidor, y se aceptan los trabajos que más beneficio dan sin pasarse; supón primero un solo servidor. (c) Un técnico recorre cada mañana los 12 locales donde están los equipos, con los tiempos de caminata entre ellos, y vuelve al inicio. Para cada parte, di qué problema de la Parte III es, qué algoritmo usarías (exacto, con razón o un esquema), qué garantía y qué tiempo tiene, y qué cambia si en lugar de 4 servidores fueran 200, o si en lugar de 12 locales fueran 120. (11, 21, 22, 23)

## Respuesta corta

| Parte | Problema | Algoritmo | Garantía y tiempo | Si crece el tamaño |
|:---|:---|:---|:---|:---|
| (a) 4 servidores, 200 trabajos | makespan con $m$ fijo | **LPT**, más la cota $\max(t_{\max}, T/m)$ | $5/4$ del óptimo, $O(n \log n)$; óptimo certificado en casi la mitad de las noches simuladas | con 200 servidores el problema es el de $m$ libre: fuertemente NP-duro, sin FPTAS; LPT sigue valiendo ($4/3 - 1/600$) |
| (b) 1 servidor, 8 horas | mochila 0-1 | **tabla por pesos**, exacta | óptimo, $O(nW)$ = 96 200 celdas | el FPTAS solo gana cuando $W > n^2/\varepsilon$; con varios servidores el problema es fuertemente NP-duro |
| (c) 12 locales | viajante métrico | **Held-Karp**, exacto | óptimo, $O(2^n n^2)$: 0,01 s | con 120 locales, **Christofides**: $3/2$, $O(n^3)$; no hay PTAS si P ≠ NP |

## (a) Repartir 200 trabajos en 4 servidores

**El problema.** Es el **makespan con $m$ máquinas**, aquí con $m = 4$ fijo (capítulo 21, §5; capítulo 23, §8 y §10). Es NP-duro: con $m = 2$ es PARTICIÓN. Con $m$ fijo no es fuertemente NP-duro (tiene tabla pseudopolinomial y FPTAS, Sahni, 1976), pero la tabla guarda las cargas de las $m - 1$ primeras máquinas, tiene $O(T^{m-1})$ entradas, y con $T$ del orden de 17 000 minutos y $m = 4$ no sirve.

**Qué usaría: LPT.** Ordena los trabajos de mayor a menor y manda cada uno al servidor menos cargado (capítulo 21, §6). Con una cola de prioridad cuesta $O(n \log n)$.

> **Garantía** (teorema 4 del capítulo 21, Graham, 1969). El makespan de LPT es a lo sumo $(4/3 - 1/(3m))\,\mathrm{OPT}$, que para $m = 4$ es $5/4\,\mathrm{OPT}$.

La garantía es **justa**: con $m = 4$ y los 9 trabajos $7, 7, 6, 6, 5, 5, 4, 4, 4$, LPT termina en 15 y el óptimo es 12, razón exacta $1{,}25$.

**Cómo saber si LPT acertó.** El capítulo 21 da dos cotas inferiores del óptimo: el trabajo más largo $t_{\max}$ y el promedio $T/m$. Con la cota $\max(t_{\max}, \lceil T/m \rceil)$, si LPT la alcanza, **es el óptimo**, y se sabe sin buscar nada más. El script simula 1000 noches con 200 trabajos de 5 a 180 minutos: LPT alcanza la cota, y por tanto es óptimo, en 483 noches, y en las demás queda a lo sumo a $0{,}085\,\%$ de ella (peor razón 1,00085). Graham, que no ordena, queda más lejos: en la noche de ejemplo da 4360 minutos contra 4352 de LPT.

**El PTAS para $m$ fijo** (capítulo 23, §10, Graham) da $1 + (1 - 1/m)\varepsilon$ probando $m^k$ asignaciones de las $k = m(\lceil 1/\varepsilon \rceil - 1)$ tareas más largas:

| $\varepsilon$ | $k$ | asignaciones $m^k$ | garantía |
|:---|---:|---:|---:|
| 1/2 | 4 | $2{,}6 \cdot 10^2$ | 1,375 |
| 1/3 | 8 | $6{,}6 \cdot 10^4$ | 1,250 |
| 1/4 | 12 | $1{,}7 \cdot 10^7$ | 1,188 |
| 1/10 | 36 | $4{,}7 \cdot 10^{21}$ | 1,075 |

Con $\varepsilon = 1/3$ promete lo mismo que LPT (1,25), y le cuesta 66 000 asignaciones. Para mejorar la garantía hay que pagar $10^7$ o más. Con 200 trabajos y datos que LPT casi siempre resuelve exacto, no compensa.

**Qué cambia con 200 servidores.**
- **El problema.** Con $m$ parte de la entrada es el makespan con $m$ **libre**, fuertemente NP-duro (teorema 4 del capítulo 23: desde 3-PARTICIÓN). Por el corolario 6, **no hay FPTAS** si P ≠ NP.
- **El PTAS de $m$ fijo deja de servir:** con $m = 200$ y $\varepsilon = 1/2$ son $200^{200} = 10^{460}$ asignaciones. Existe un PTAS para $m$ libre (Hochbaum y Shmoys, 1987), de tiempo $O((n/\varepsilon)^{1/\varepsilon^2})$, que tampoco es práctico.
- **LPT sigue igual:** su garantía es $4/3 - 1/600 \approx 1{,}3317$, que casi no cambia con $m$. Con 5000 trabajos y 200 servidores, el script da LPT 2298 contra una cota de 2297 (razón 1,0004) en 0,001 s.
- **Con 200 trabajos y 200 servidores no hay nada que repartir:** cada trabajo va a su servidor, el óptimo es el trabajo más largo, y LPT lo alcanza (179 en la simulación). El problema difícil es el de muchos más trabajos que servidores.

## (b) Los trabajos que más beneficio dan en 8 horas

**El problema.** Cada trabajo $i$ dura $p_i$ minutos y da beneficio $v_i$, el servidor aguanta $W = 480$ minutos: es la **mochila 0-1** (capítulo 19, §11; capítulo 20, §2). Es NP-duro, pero **no** fuertemente: tiene una tabla pseudopolinomial, y por el teorema 3 del capítulo 23 no puede ser fuertemente NP-duro si P ≠ NP.

**Qué usaría: la tabla exacta por pesos** (`mochila_dp`, capítulo 20, §2). Guarda el mejor beneficio para cada capacidad $c \le W$ y cuesta $O(nW)$. Con $n = 200$ y $W = 480$ son 96 200 celdas: el script la resuelve en 2 milisegundos, con el óptimo (beneficio 1526 con 18 trabajos que ocupan 476 minutos), comprobada contra la fuerza bruta en 300 instancias chicas. **No hace falta ninguna aproximación.**

**Por qué no el FPTAS.** El FPTAS del capítulo 23 (§3–§5) corre en $O(n^3/\varepsilon)$ sin importar $W$, y garantiza $(1 - \varepsilon)\,\mathrm{OPT}$. Aquí es peor: con $\varepsilon = 1/10$ su tabla tiene 42 millones de celdas contra las 96 200 de la exacta, y con $\varepsilon = 1/100$ son 422 millones. La razón es la del ejercicio 7: el FPTAS infla los valores cuando son menores que $n/\varepsilon$. Comparando $nW$ con $n^3/\varepsilon$, **la exacta gana mientras $W < n^2/\varepsilon$**, que es $4 \cdot 10^5$ con $\varepsilon = 1/10$. Aun con los tiempos en segundos ($W = 28\,800$) está por debajo: 5,76 millones de celdas, 0,15 s, el mismo valor 1526.

**Qué cambiaría.** Si el tiempo se midiera con una precisión tan fina que $W$ pasara de unos $4 \cdot 10^5$, el FPTAS ganaría en tiempo y garantizaría la razón que se le pida. Y si en lugar de un servidor hubiera $m$ de 8 horas cada uno, el problema ya no es la mochila: es una **mochila múltiple**, y es fuertemente NP-duro, porque contiene 3-PARTICIÓN (trabajos con $p_i = v_i = a_i$, $q$ servidores de capacidad $B$, y beneficio total $qB$ si y solo si hay 3-partición). Su beneficio entero está acotado por $n \cdot v_{\max}$, así que por el corolario 6 **no tiene FPTAS** si P ≠ NP, y la tabla de $m$ mochilas ya no es pseudopolinomial en $m$. Ese caso no lo cubre el libro.

## (c) El recorrido del técnico

**El problema.** Visitar $n = 12$ locales y volver al inicio, con los tiempos de caminata como distancias: el **viajante** (capítulo 22). Si los tiempos son simétricos y cumplen la desigualdad triangular (lo que pasa si son tiempos de los caminos más cortos), es el **viajante métrico**. Si no la cumplen, hay un arreglo: como el técnico puede pasar por un local sin parar, el mejor paseo cerrado que visita todos se calcula con las distancias de caminos más cortos $d^*$, y el ejercicio 6 demuestra que ahí Christofides conserva su razón $3/2$.

**Qué usaría con 12 locales: Held-Karp, exacto** (capítulo 11, §9; capítulo 22, §1). Cuesta $O(2^n n^2)$, que para $n = 12$ son unas 300 000 operaciones, y tarda 0,01 s en Python.

| $n$ | 8 | 10 | 12 | 14 | 16 |
|:---|---:|---:|---:|---:|---:|
| segundos | 0,000 | 0,002 | 0,010 | 0,055 | 0,279 |

Con 12 locales no tiene sentido aproximar. Para ver lo que se perdería, el script compara contra el óptimo en 60 instancias al azar de 8 a 12 locales en el plano: el doble árbol (razón 2, capítulo 22, §4) sale en promedio 16,5 % sobre el óptimo, y en el peor caso 41,7 %. Christofides (razón $3/2$, §7) sale 5,5 % en promedio y 16,5 % en el peor caso. Las garantías se cumplen, y la práctica es mucho mejor que ellas.

**Con 120 locales.**
- **El exacto desaparece:** $2^{119} \cdot 120^2 \approx 10^{40}$ operaciones, y a $10^9$ por segundo son $3 \cdot 10^{23}$ años.
- **Christofides** con el emparejamiento de Edmonds (capítulo 22, §7) cuesta $O(n^3)$, unas $1{,}7 \cdot 10^6$ operaciones, y garantiza $3/2$ (teorema del capítulo 22, §8). La DP sobre subconjuntos que usa el capítulo para el emparejamiento solo sirve hasta unos 20 vértices de grado impar: con 120 locales habría alrededor de la mitad, unos 60, y $2^{60}$ no se puede.
- **No hay esquema.** Si P ≠ NP, el viajante métrico no tiene PTAS: la imposibilidad publicada es $123/122$ (capítulo 22, §9; mapa del capítulo 23, §12), así que no se puede acercar a 1 tanto como se quiera. Se puede mejorar un poco la razón $3/2$ (Karlin, Klein y Oveis Gharan, citado en el capítulo 22), no llevarla a 1.
- **Lo que sí hace la práctica** (fuera del libro) es partir del recorrido de Christofides y mejorarlo con búsquedas locales, y usar la cota de la relajación lineal (capítulo 22, §10) para saber qué tan lejos del óptimo se está. Si los locales están en el plano, además, hay esquemas de aproximación específicos del plano (Arora, 1998), que tampoco estudiamos.

## Casos de prueba

[`codigo/ej10_modelos.py`](codigo/ej10_modelos.py) comprueba con `assert`:

1. **(a)** en 300 instancias chicas, LPT $\le (4/3 - 1/(3m))\,\mathrm{OPT}$ y Graham $\le (2 - 1/m)\,\mathrm{OPT}$ contra la fuerza bruta; la instancia ajustada da 15 contra 12; LPT $\ge$ la cota inferior en las 1000 noches; con 200 servidores y 200 trabajos, LPT es igual al trabajo más largo.
2. **(b)** la tabla por pesos contra la fuerza bruta (valor y conjunto) en 300 instancias; el mismo valor óptimo con los tiempos en minutos y en segundos.
3. **(c)** en 60 instancias, el doble árbol cumple $\le 2\,\mathrm{OPT}$ y Christofides $\le 3/2\,\mathrm{OPT}$, con el óptimo de Held-Karp.

Salida del script:

```
(a) makespan, m = 4 servidores
    300 instancias chicas: LPT <= (4/3 - 1/3m) OPT y Graham <= (2 - 1/m) OPT
    instancia ajustada [7, 7, 6, 6, 5, 5, 4, 4, 4]: LPT 15, óptimo 12, razón 1.2500, cota 1.2500
    1000 noches de 200 trabajos (5 a 180 min): LPT igual a la cota inferior en 483 (óptimo certificado); peor razón LPT/cota 1.00085; garantía 1.2500
    una noche: T/m = 4351.5 min, Graham en el orden dado 4360, LPT 4352
    PTAS con m fijo (m^k asignaciones, k = m(q-1), q = ceil(1/eps)):
      eps = 1/2: k = 4, m^k = 2.6e+02, garantía 1.375
      eps = 1/3: k = 8, m^k = 6.6e+04, garantía 1.250
      eps = 1/4: k = 12, m^k = 1.7e+07, garantía 1.188
      eps = 1/10: k = 36, m^k = 4.7e+21, garantía 1.075
    con m = 200:
      200 trabajos: óptimo = mayor duración = 179, LPT 179
      5000 trabajos: cota 2297, LPT 2298 (razón 1.0004) en 0.001 s; garantía 1.3317
      PTAS con m fijo y eps = 1/2: m^k = 200^200 = 10^460 asignaciones

(b) un servidor, 8 horas = 480 minutos: mochila 0-1
    300 instancias chicas: la tabla por pesos coincide con la fuerza bruta (valor y conjunto)
    200 trabajos, W = 480: valor 1526, 18 trabajos, 476 min, 96200 celdas, 0.002 s
    FPTAS con eps = 1/10: tabla de 42,252,200 celdas (la exacta: 96,200)
    FPTAS con eps = 1/100: tabla de 422,520,200 celdas (la exacta: 96,200)
    mismos trabajos en segundos (W = 28800): valor 1526 (igual: True), 5,760,200 celdas, 0.15 s

(c) el técnico y los locales: viajante métrico
    60 instancias de 8 a 12 locales en el plano: razón sobre el óptimo exacto
      doble árbol:  promedio 1.165, peor 1.417  (garantía 2)
      Christofides: promedio 1.055, peor 1.165  (garantía 1,5)
    Held-Karp, tiempo y operaciones 2^(n-1) n^2 (n = número de locales):
      n =   8:    0.000 s          8,192 operaciones
      n =  10:    0.002 s         51,200 operaciones
      n =  12:    0.010 s        294,912 operaciones
      n =  14:    0.055 s      1,605,632 operaciones
      n =  16:    0.279 s      8,388,608 operaciones
      n = 120: 9.57e+39 operaciones; a 10^9 por segundo, 3.0e+23 años
      Christofides con Edmonds: O(n^3) = 1,728,000 operaciones
```

Para reproducir los resultados:

```bash
python3 codigo/ej10_modelos.py
```

## Conclusión

Cada parte es un problema de la Parte III con un tamaño que decide el algoritmo. Repartir 200 trabajos en 4 servidores es el makespan con $m$ fijo: LPT garantiza $5/4$ en $O(n \log n)$ y la cota $\max(t_{\max}, T/m)$ certifica el óptimo en casi la mitad de las noches; con 200 servidores es fuertemente NP-duro y LPT sigue dando $4/3 - 1/(3m)$. Elegir trabajos en 8 horas es una mochila con $W$ pequeño: la tabla exacta de $O(nW)$ basta, y el FPTAS solo gana cuando $W > n^2/\varepsilon$. El recorrido de 12 locales se resuelve exacto con Held-Karp, y con 120 ya no hay más que $3/2$ con Christofides, sin esquema posible si P ≠ NP.
