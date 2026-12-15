# Ejercicio 3: de Monte Carlo a Las Vegas con un verificador

## Enunciado

**[demostración]** (capítulos 8, 13 y 15) Un algoritmo Monte Carlo $M$ corre en
tiempo $T$ y devuelve un objeto (un corte, un producto, una asignación), que es
correcto con probabilidad al menos $p > 0$ para toda entrada. Un verificador
determinista decide en tiempo $T'$ si un objeto es correcto. (a) Construye con los
dos un algoritmo Las Vegas y demuestra que su tiempo esperado es a lo sumo
$(T + T')/p$ para toda entrada. ¿Qué tienen que cumplir las corridas de $M$?
(b) ¿Por qué no se puede aplicar a Freivalds? (c) Aplícalo a la contracción de
Karger con el verificador "calcula el corte mínimo global con $n - 1$ flujos
máximos y compara" del capítulo 15, §8. ¿Cuánto cuesta, y por qué no tiene sentido?
(d) El ejercicio 7 del capítulo 8 va en la otra dirección. Si aplicas (a) al
algoritmo que construye ese ejercicio, ¿qué obtienes?

## Respuesta corta

- **(a)** Se repite $M$ **con monedas nuevas** hasta que el verificador acepte. La
  respuesta siempre es correcta, porque solo se devuelve lo que el verificador aceptó. El
  número de intentos $N$ cumple $\Pr[N \ge i] \le (1-p)^{i-1}$, así que $\mathbb E[N] \le 1/p$.
  Cada intento cuesta a lo sumo $T + T'$, y el tiempo esperado es a lo sumo $(T+T')/p$.
- **Lo que tienen que cumplir las corridas:**
  - cada corrida usa monedas independientes de las anteriores, y $M$ no guarda memoria
    entre corridas;
  - la cota $p$ vale para **toda** entrada, porque se repite siempre la misma;
  - el verificador es exacto: no acepta objetos malos ni rechaza buenos.

  Si se reutilizan las monedas, con probabilidad $1 - p$ el ciclo no termina nunca.
- **(b)** Freivalds no devuelve un objeto que se pueda comprobar barato. Su "no" ya es
  siempre cierto. Su "sí" no trae testigo, y comprobarlo de forma determinista es decidir
  si $AB = C$, que es el problema original: no se conoce nada mejor que calcular $AB$. El
  envoltorio costaría más que multiplicar una vez y comparar.
- **(c)** Con $T = O(m \log^* n)$, $T' = O(m^2)$ y $p \ge 2/(n(n-1))$, el tiempo esperado es
  $O(n^2 m^2)$. No tiene sentido porque **el verificador ya resuelve el problema**. Los
  flujos dan $\lambda$ y además un corte mínimo, en $O(m^2)$, y el envoltorio multiplica ese
  costo por hasta $n(n-1)/2$.
- **(d)** El ejercicio 7 corta un Las Vegas de tiempo esperado $T$ en $2T$ y responde "no
  sé" si no terminó. Su error se ve a simple vista, así que el verificador es "¿no dijo no
  sé?" y cuesta $O(1)$. Con (a) se recupera un **Las Vegas**, con cota $4T$. Contando bien
  el costo de las corridas cortadas, la cota es $2T$. La ida y vuelta solo pierde una
  constante.

## Modelo

- Hay una entrada $x$, que elige un adversario que conoce el código. Las monedas $r$ las
  tira el algoritmo después.
- $M(x, r)$ devuelve un objeto en a lo sumo $T$ operaciones, para toda $x$ y todo $r$.
- La garantía de $M$ es $\min_x \Pr_r[M(x, r) \text{ es correcto}] \ge p$. Primero se fija la entrada,
  después se promedia sobre las monedas.
- $V(x, y)$ es determinista, cuesta a lo sumo $T'$, y acepta si y solo si $y$ es una
  respuesta correcta para $x$.
- Un algoritmo **Las Vegas** siempre responde bien. Su tiempo es aleatorio, y su costo
  esperado es $\max_x \mathbb E_r[\text{tiempo}]$.
- En el código el costo se cuenta en operaciones elementales: aristas visitadas en Karger,
  arcos examinados en los flujos y comparaciones en quickselect.

## (a) El algoritmo Las Vegas

```python
def las_vegas(M, V, x):
    while True:
        y = M(x)          # monedas nuevas en cada vuelta
        if V(x, y):
            return y
```

**Correctitud.** Solo se devuelve un $y$ con $V(x, y)$ verdadero. Como $V$ es exacto, $y$ es
correcto. Nunca hay respuesta equivocada: el azar solo decide cuánto se tarda.

> **Lema.** Sea $N$ el número de vueltas. Para toda entrada $x$ y todo $i \ge 1$, $\Pr[N \ge i] \le (1-p)^{i-1}$.

*Demostración.* Por inducción en $i$. Para $i = 1$ es $\Pr[N \ge 1] = 1$. Sea $F_j$ el evento "la
vuelta $j$ devuelve un objeto incorrecto". Entonces $N \ge i + 1$ es $F_1 \cap \dots \cap F_i$, y
$$\Pr[N \ge i+1] = \Pr[F_1 \cap \dots \cap F_{i-1}] \cdot \Pr[F_i \mid F_1 \cap \dots \cap F_{i-1}].$$
El evento $F_1 \cap \dots \cap F_{i-1}$ depende solo de la entrada, que es fija, y de las monedas de
las vueltas anteriores. La vuelta $i$ usa monedas independientes de esas. Entonces la
probabilidad condicional es la incondicional, $\Pr[F_i] \le 1 - p$, porque la garantía de $M$
vale para esta $x$. Con la hipótesis de inducción queda $\Pr[N \ge i+1] \le (1-p)^i$. $\square$

> **Teorema.** Para toda entrada, el algoritmo responde bien, termina con probabilidad 1 y su tiempo esperado es a lo sumo $(T + T')/p$.

*Demostración.* $N$ toma valores enteros positivos, así que
$$\mathbb E[N] = \sum_{i \ge 1} \Pr[N \ge i] \le \sum_{i \ge 1} (1-p)^{i-1} = \frac1p.$$
Cada vuelta cuesta a lo sumo $T + T'$, sean cuales sean las monedas. El tiempo total es a lo
sumo $(T + T')\,N$, y su esperanza es a lo sumo $(T + T')/p$. Termina con probabilidad 1
porque $\Pr[N = \infty] \le \lim_i (1-p)^{i} = 0$. $\square$

La cola también queda acotada: $\Pr[N > k] \le (1-p)^k \le e^{-pk}$. Con $k = \lceil \ln(1/\delta)/p \rceil$
vueltas, la probabilidad de no haber terminado es a lo sumo $\delta$. El peor caso, en cambio,
no está acotado: hay sucesiones de monedas, de probabilidad total cero, con las que no
termina nunca. Eso es lo que separa un Las Vegas de un Monte Carlo.

**Qué tienen que cumplir las corridas de $M$.** La demostración usó cuatro cosas.

1. **Monedas nuevas.** La vuelta $i$ es independiente de las anteriores. Basta algo más
   débil: que, sabiendo que las anteriores fallaron, la vuelta $i$ acierte con probabilidad
   al menos $p$. Para eso $M$ tampoco puede guardar estado entre corridas.
2. **La garantía es para toda entrada.** El envoltorio repite **la misma** $x$. Si $M$
   acertara con probabilidad $p$ solo en promedio sobre las entradas, en una entrada mala
   podría acertar con probabilidad 0, y el ciclo no terminaría.
3. **Cada corrida cuesta a lo sumo $T$.** Si solo se sabe que el costo esperado de una
   corrida es a lo sumo $T$, la cota sigue valiendo, con la cuenta del inciso (d).
4. **El verificador es exacto.** Si aceptara un objeto malo, el algoritmo dejaría de ser
   correcto. Si rechazara uno bueno, la probabilidad de terminar en cada vuelta podría
   bajar de $p$.

**El error plantado: reutilizar las monedas.** Una versión "optimizada" fija la semilla una
vez y corre $M$ con la misma semilla en cada vuelta. Entonces todas las vueltas devuelven el
mismo objeto. Si el primero es malo, el ciclo no termina nunca, y eso pasa con probabilidad
$1 - p$. Sobre dos $K_4$ unidos por dos puentes, el script corta a los 1000 intentos. La
versión plantada no termina en el 78,0 % de los casos, y $1 - p$ medido es 77,4 %. Es la
misma condición que el error plantado de Freivalds con el mismo vector, en una forma más
violenta: allí el error se quedaba en $1/2$, aquí el tiempo esperado es infinito.

![Histograma del número de intentos del envoltorio sobre dos K4 unidos por dos puentes, en 20000 corridas, con la geométrica de parámetro 1 sobre la media superpuesta: las barras siguen la curva.](codigo/figuras/ej03_intentos.svg)

La figura muestra que $N$ es exactamente geométrico, como dice el lema: con éxito
$p \approx 0{,}214$ en cada intento, la media es $4{,}67 \approx 1/p$. La cota $1/p$ con el $p$ del
teorema de Karger, $2/(n(n-1)) = 1/28$, da 28: es correcta pero holgada, porque en este grafo
una corrida acierta unas seis veces más seguido de lo que garantiza el teorema.

## (b) Por qué no se aplica a Freivalds

Freivalds decide si $AB = C$. Su "objeto" es una respuesta, "sí" o "no", y el error es de un
solo lado.

- Si dice **"no"**, encontró un vector $r$ con $A(Br) \ne Cr$. Ese $r$ es un testigo que se
  comprueba en $O(n^2)$. Pero el "no" de Freivalds ya es siempre cierto: no hace falta
  verificarlo.
- Si dice **"sí"**, no trae nada. Un verificador determinista del "sí" tiene que decidir si
  $AB = C$, que es el problema original. No se conoce una forma determinista más barata que
  calcular $AB$: $n^3$ multiplicaciones con el algoritmo escolar, o $O(n^{\omega})$ con los
  rápidos.

Entonces $T'$ es al menos el costo de resolver el problema sin azar, y la cota de (a) es
$(3n^2 + T')/(1/2) \ge 2T'$. Es peor que multiplicar una vez y comparar. Además, en las
entradas con $AB = C$ Freivalds dice "sí" siempre, y el envoltorio paga $T'$ entero en cada
una de ellas. La razón de fondo: (a) necesita que la respuesta sea **más fácil de comprobar
que de calcular**, y el "sí" de Freivalds no lo es.

## (c) Karger con el verificador por flujos

**Las piezas.**

- **$M$:** una corrida de la contracción con union-find. Baraja las $m$ aristas, las recorre
  saltando lazos y hace una pasada final para leer el corte. Son $O(m)$ operaciones más las
  de union-find, en total $T = O(m \log^* n)$. Devuelve siempre un corte, que es mínimo con
  probabilidad $p \ge 2/(n(n-1))$ para todo multigrafo conexo.
- **$V$:** calcula $\lambda(G)$ con $n - 1$ flujos máximos desde un vértice $s$ de grado mínimo
  $\delta$ y compara con el valor del corte. Cada flujo vale a lo sumo $\delta$, así que
  Ford-Fulkerson hace a lo sumo $\delta$ aumentos de costo $O(m)$. En total,
  $O(n \delta m) = O(m^2)$, porque $n\delta \le 2m$. Es determinista y exacto, por Max-Flow
  Min-Cut.

**El costo.** Por (a), el tiempo esperado es a lo sumo
$$\frac{T + T'}{p} \le \frac{n(n-1)}{2}\,\big(O(m \log^* n) + O(m^2)\big) = O(n^2 m^2).$$

**Por qué no tiene sentido.** El verificador ya resolvió el problema. El menor de los $n - 1$
flujos da $\lambda$. En la red residual de ese flujo, los vértices alcanzables desde $s$
forman un corte $s$-$t$ mínimo, que es un corte mínimo global. Así que **una sola llamada al
verificador**, $O(m^2)$, ya entrega la respuesta que el envoltorio busca. El envoltorio la
paga hasta $n(n-1)/2$ veces en esperanza, además de las corridas de Karger.

Se puede arreglar a medias: $\lambda$ no depende del corte candidato, así que se calcula una
sola vez y cada verificación es contar aristas, $O(m)$. El costo baja a
$O(m^2) + O(n^2 m \log^* n)$, que sigue siendo **al menos** el de los flujos solos. Karger
repetido solo tiene sentido como Monte Carlo, con su error de un lado, o con las mejoras de
Karger y Stein. No lo tiene como Las Vegas con este verificador.

Las mediciones, en operaciones elementales (promedios de 2000 corridas del envoltorio):

| grafo | $n$ | $m$ | $\lambda$ | $T'$ | $p$ medida | intentos | costo medio | cota $(T+T')/p$ | $\lambda$ una vez |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dos $K_4$ + 2 puentes | 8 | 14 | 2 | 243 | 0,226 | 4,64 | 1 305 | 7 980 | 420 |
| dos $K_5$ + 1 puente | 10 | 21 | 1 | 349 | 0,485 | 2,07 | 836 | 18 540 | 462 |
| dos $K_6$ + 3 puentes | 12 | 33 | 3 | 1 096 | 0,189 | 5,23 | 6 177 | 78 870 | 1 537 |
| multigrafo al azar | 10 | 34 | 5 | 843 | 0,350 | 2,77 | 2 574 | 42 525 | 1 080 |
| multigrafo al azar | 12 | 41 | 2 | 311 | 0,390 | 2,63 | 1 085 | 28 644 | 577 |

La cota se cumple siempre, con $T = 3m$ y $p = 2/(n(n-1))$, y los intentos medios coinciden
con $1/p$ medida. Pero la columna que importa es $T'$: un solo cálculo con flujos cuesta
menos que el envoltorio en todos los grafos, incluso cuando $\lambda$ se calcula una sola vez.

![Barras en escala logarítmica para cinco grafos: la cota del envoltorio, su costo medido verificando en cada intento, su costo con lambda calculado una vez, y el costo de un solo cálculo con flujos, que es la barra más baja en todos.](codigo/figuras/ej03_costos.svg)

## (d) La otra dirección: el ejercicio 7 del capítulo 8

**Lo que construye el ejercicio 7.** Sea $A$ un Las Vegas con tiempo esperado a lo sumo $T$
para toda entrada, y sea $X$ su tiempo en una corrida. El algoritmo $A_{2T}$ corre $A$ durante
a lo sumo $2T$ pasos. Si $A$ terminó, devuelve su respuesta, que es correcta. Si no, devuelve
"no sé". Por Markov, $\Pr[X > 2T] \le \Pr[X \ge 2T] \le 1/2$, así que $A_{2T}$ responde con probabilidad
al menos $1/2$. Es un Monte Carlo de tiempo $2T$ cuyo único error posible es "no sé".

**Aplicar (a).** El objeto que devuelve $A_{2T}$ es correcto si y solo si no es "no sé", porque
cuando responde, responde bien. El verificador "¿es distinto de no sé?" es determinista,
exacto y cuesta $T' = O(1)$. Con $p = 1/2$, (a) da un algoritmo **Las Vegas** con tiempo esperado
a lo sumo
$$\frac{2T + O(1)}{1/2} = 4T + O(1).$$
Es decir, se vuelve al punto de partida, un Las Vegas para el mismo problema, con una cota
cuatro veces peor que la original.

**La cota fina es $2T$.** La cuenta de (a) cobra $2T$ a cada corrida cortada, pero una
corrida de $A_{2T}$ cuesta $\min(X, 2T)$, que en esperanza es a lo sumo $\mathbb E[X] \le T$. Sea $q \ge 1/2$
la probabilidad de que una corrida termine a tiempo. La corrida $i$ ocurre con probabilidad
$(1-q)^{i-1}$, y ese evento depende solo de las monedas anteriores, así que el costo de la
corrida $i$ no se ve afectado:
$$\mathbb E[\text{total}] = \sum_{i \ge 1} (1-q)^{i-1}\, \mathbb E[\min(X, 2T)] \le \frac{T}{q} \le 2T.$$
Cortando en $cT$ con $c > 1$, Markov da $q \ge 1 - 1/c$, y la cota es $T/(1 - 1/c)$, que tiende a $T$
cuando $c$ crece. La ida y vuelta Las Vegas → Monte Carlo → Las Vegas solo pierde una
constante. Esta dirección funciona tan bien porque el error del Monte Carlo de ese
ejercicio **se detecta solo**: el verificador es gratis. En (b) y (c) el problema era
justamente el verificador.

**Medición.** Quickselect de la mediana con $n = 2000$. Para que el corte se note, se corta en
$c$ veces la media medida $T$, no en la cota garantizada de $8n$. Con $c = 2$ el corte casi nunca
actúa.

| $c$ | $T/n$ | $q$ medida | intentos | total$/n$ | $cT/q$ (inciso a) | $T/q$ (cota fina) |
|---:|---:|---:|---:|---:|---:|---:|
| 0,6 | 3,36 | 0,057 | 16,87 | 30,82 | 35,36 | 58,93 |
| 0,8 | 3,36 | 0,266 | 3,85 | 9,23 | 10,11 | 12,64 |
| 1,0 | 3,39 | 0,551 | 1,80 | 5,22 | 6,14 | 6,14 |
| 1,5 | 3,35 | 0,945 | 1,06 | 3,50 | 5,32 | 3,54 |
| 2,0 | 3,34 | 0,998 | 1,00 | 3,35 | 6,69 | 3,35 |

El costo medido nunca pasa de las dos cotas. Con $c \ge 1$ la cota fina es la buena, y con
$c = 2$ el Las Vegas recuperado cuesta lo mismo que el original. Las dos cotas valen para
cualquier $q > 0$. Lo que usa Markov es la garantía $q \ge 1 - 1/c$, y esa pide $c > 1$. Por debajo
de $c = 1$ no hay garantía de que $q$ sea positiva, y las mediciones con $c = 0{,}6$ y $0{,}8$
muestran que entonces el corte hace daño de verdad: casi 31 comparaciones por elemento
contra 3,4.

## Casos de prueba

[`codigo/ej03_las_vegas.py`](codigo/ej03_las_vegas.py) comprueba con `assert`:

1. **Correctitud del envoltorio:** en 200 multigrafos al azar de 4 a 8 vértices, el corte
   devuelto tiene siempre el valor de la fuerza bruta, y los flujos dan ese mismo $\lambda$.
2. **El lema:** con un $M$ sintético que acierta con probabilidad exactamente $p$
   ($p = 0{,}5$, $0{,}1$ y $0{,}02$, 20 000 corridas cada uno), la media de $N$ es $1/p$ y
   $\Pr[N > i]$ es $(1-p)^i$ para $i = 2, 5, 10$.
3. **El teorema con Karger:** en los cinco grafos, el costo medio no pasa de $(T + T')/p$ y los
   intentos medios coinciden con $1/p$ medida.
4. **El error plantado** y **el inciso (d):** quickselect recuperado devuelve siempre la
   mediana correcta y su costo no pasa de $cT/q$.

Salida del script:

```
pruebas: todas pasan (200 multigrafos; E[N] y la cola geométrica con p = 0,5, 0,1, 0,02)

Karger + verificador por flujos (2000 corridas del envoltorio por grafo)
grafo                 n   m  λ    T    T′  p cota p medida intentos 1/p med costo medio  (T+T′)/p λ una vez
dos K4 + 2 puentes    8  14  2   42   243  0.0357    0.226     4.64    4.43        1305      7980       420
dos K5 + 1 puente    10  21  1   63   349  0.0222    0.485     2.07    2.06         836     18540       462
dos K6 + 3 puentes   12  33  3   99  1096  0.0152    0.189     5.23    5.29        6177     78870      1537
multigrafo n = 10    10  34  5  102   843  0.0222    0.350     2.77    2.86        2574     42525      1080
multigrafo n = 12    12  41  2  123   311  0.0152    0.390     2.63    2.56        1085     28644       577

error plantado (mismas monedas en cada intento), dos K4 + 2 puentes:
  no termina en 1000 intentos en 0.780 de los casos; 1 - p medida = 0.774

Inciso (d): quickselect de la mediana, n = 2000, cortado en factor·T y vuelto a Las Vegas
 factor    T/n       q  intentos  total/n  factor·T/q    T/q
    0.6   3.36   0.057     16.87    30.82       35.36  58.93
    0.8   3.36   0.266      3.85     9.23       10.11  12.64
    1.0   3.39   0.551      1.80     5.22        6.14   6.14
    1.5   3.35   0.945      1.06     3.50        5.32   3.54
    2.0   3.34   0.998      1.00     3.35        6.69   3.35
```

Para reproducir los resultados y las figuras (el script tarda alrededor de un minuto):

```bash
python3 codigo/ej03_las_vegas.py
python3 codigo/ej03_figuras.py
```

## Conclusión

| Inciso | Respuesta |
|:---|:---|
| (a) | repetir $M$ con monedas nuevas hasta que $V$ acepte; $\mathbb E[N] \le 1/p$ y tiempo esperado $\le (T+T')/p$ |
| Condiciones | monedas independientes, garantía para toda entrada, verificador exacto |
| (b) | el "sí" de Freivalds no tiene testigo; verificarlo es calcular $AB$ |
| (c) | $O(n^2 m^2)$ esperado; absurdo, porque el verificador ya calcula un corte mínimo en $O(m^2)$ |
| (d) | se recupera un Las Vegas con cota $4T$, o $2T$ contando bien |

Convertir un Monte Carlo en Las Vegas cuesta un factor $1/p$, y solo vale la pena si
**comprobar es mucho más barato que resolver**. En Freivalds no se sabe comprobar el "sí". En
Karger, el comprobador es un algoritmo completo para el problema. En el ejercicio 7 el error
es "no sé", se comprueba gratis, y la ida y vuelta solo cuesta una constante.
