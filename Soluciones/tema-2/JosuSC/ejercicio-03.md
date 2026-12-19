# Ejercicio 3: De Monte Carlo a Las Vegas con un verificador

> **Enunciado.** **[demostración]** (capítulos 8, 13 y 15) Un algoritmo Monte Carlo $M$ corre en tiempo $T$ y devuelve un objeto (un corte, un producto, una asignación), que es correcto con probabilidad al menos $p > 0$ para toda entrada. Un verificador determinista decide en tiempo $T'$ si un objeto es correcto. (a) Construye con los dos un algoritmo Las Vegas y demuestra que su tiempo esperado es a lo sumo $(T + T')/p$ para toda entrada. ¿Qué tienen que cumplir las corridas de $M$? (b) ¿Por qué no se puede aplicar a Freivalds? (c) Aplícalo a la contracción de Karger con el verificador "calcula el corte mínimo global con $n - 1$ flujos máximos y compara" del capítulo 15, §8. ¿Cuánto cuesta, y por qué no tiene sentido? (d) El ejercicio 7 del capítulo 8 va en la otra dirección. Si aplicas (a) al algoritmo que construye ese ejercicio, ¿qué obtienes?

## 1. Las definiciones, con los cuantificadores en orden

Con $x$ la entrada y $r$ las monedas:

- $M$ es **Monte Carlo** con tiempo $T$ y éxito $p$: para **toda** entrada $x$ y **toda** sucesión de monedas, $M$ termina en a lo sumo $T$ pasos, y $\min_x \Pr_r[M(x, r) \text{ es correcto}] \ge p$ (capítulo 15, §1).
- $V$ es un **verificador exacto**: determinista, con tiempo a lo sumo $T'$, y $V(x, o) = \text{sí}$ **si y solo si** $o$ es un objeto correcto para $x$.
- Un algoritmo es **Las Vegas** con tiempo esperado $S$ si siempre responde bien y $\max_x \mathbb E_r[\text{tiempo}(x, r)] \le S$ (capítulo 8, §1): la peor entrada, el promedio sobre las monedas.

## 2. (a) El algoritmo Las Vegas

```
LV(x):
    repetir:
        o ← M(x) con monedas nuevas, independientes de todas las anteriores
        si V(x, o): devolver o
```

**Siempre responde bien.** Solo devuelve un $o$ que $V$ aceptó, y $V$ acepta exactamente los objetos correctos.

**Teorema.** Si las corridas de $M$ usan monedas nuevas e independientes, para toda entrada $x$ el tiempo esperado de `LV` es a lo sumo $(T + T')/p$, y `LV` termina con probabilidad 1.

*Demostración.* Fijemos la entrada $x$; el adversario la elige antes de que se tire ninguna moneda. Sea $N$ el número de vueltas y $E_i$ el evento "la corrida $i$ devuelve un objeto correcto". La corrida $i$ usa monedas independientes de las de las corridas $1, \dots, i-1$, así que condicionar a lo que pasó antes no cambia su distribución, y la garantía de $M$ para esta $x$ da
$$\Pr\big[E_i \mid \overline{E_1} \cap \dots \cap \overline{E_{i-1}}\big] = \Pr[E_i] \ge p.$$
Hay una vuelta $i$ si y solo si las $i - 1$ anteriores fallaron. Encadenando probabilidades condicionales,
$$\Pr[N \ge i] = \prod_{j=1}^{i-1} \Pr\big[\overline{E_j} \mid \overline{E_1} \cap \dots \cap \overline{E_{j-1}}\big] \le (1 - p)^{i-1}.$$
Como $N$ toma valores enteros positivos, $N = \sum_{i \ge 1} [N \ge i]$, y por linealidad de la esperanza (capítulo 8, §1, que no pide independencia):
$$\mathbb E[N] = \sum_{i \ge 1} \Pr[N \ge i] \le \sum_{i \ge 1} (1 - p)^{i-1} = \frac{1}{p}.$$
Cada vuelta cuesta a lo sumo $T + T'$, sea cual sea la moneda, así que el tiempo total es a lo sumo $(T + T')\,N$ en cada ejecución, y
$$\mathbb E[\text{tiempo}] \le (T + T')\,\mathbb E[N] \le \frac{T + T'}{p}.$$
Como $x$ era cualquiera, vale el máximo sobre entradas. Y $\Pr[N > i] \le (1 - p)^i \to 0$: termina con probabilidad 1. $\square$

De paso sale una **cola exponencial**: $\Pr\big[\text{tiempo} > i\,(T + T')\big] \le \Pr[N > i] \le (1 - p)^i$.

**Qué tienen que cumplir las corridas de $M$**, cada una con el paso de la demostración que la usa:

1. **Monedas nuevas e independientes en cada corrida.** Es lo que da la igualdad $\Pr[E_i \mid \text{fallaron las anteriores}] = \Pr[E_i]$. Si `LV` reusa las monedas, todas las corridas devuelven el mismo objeto, y si el primero está mal **el ciclo no termina nunca**: pasa con probabilidad $1 - p$. Es el error plantado del capítulo 15, §6, ahora convertido en un cuelgue. La prueba lo mide: con $p = 0{,}3$ y la misma semilla en cada vuelta, 2 765 de 4 000 ejecuciones no terminan en 50 vueltas ($1 - p = 0{,}7$); con monedas nuevas, ninguna.
2. **La garantía $\ge p$ para toda entrada.** La demostración la usa para la $x$ fija; una garantía "en promedio sobre entradas" no alcanza, porque el adversario elige la $x$ donde $M$ casi nunca acierta.
3. **Que la corrida no dependa de los resultados anteriores** más allá de las monedas nuevas (no hay "aprendizaje" que cambie la distribución). Si dependiera, el condicionamiento de arriba no se podría quitar.
4. **El verificador tiene que ser exacto.** Si acepta un objeto incorrecto, `LV` puede responder mal y deja de ser Las Vegas; si rechaza uno correcto, el éxito por vuelta baja de $p$. Es la misma advertencia del capítulo 10, §9 sobre los oráculos: tienen que responder **exactamente** la propiedad.

La prueba también mide la parte cuantitativa: con un $M$ de éxito exactamente $p$, la media de vueltas es $1/p$ y $\Pr[N > i]$ sigue a $(1 - p)^i$ para $p = 0{,}5$, $0{,}2$ y $0{,}05$.

![El ciclo Las Vegas](Ilustraciones/ejercicio-03-ciclo-las-vegas.png)

## 3. (b) Por qué no se aplica a Freivalds

Freivalds (capítulo 15, §3) no devuelve un objeto: responde "sí" o "no" a la pregunta $AB = C$. Su error es de un solo lado, y las dos respuestas se comportan muy distinto frente a un verificador:

- **Un "no" trae un objeto verificable**: el vector $r$ con $A(Br) \ne Cr$. Cualquiera lo comprueba con $3n^2$ multiplicaciones (la prueba lo hace con $n = 12$: 432 multiplicaciones). Para las respuestas "no", el esquema de (a) funcionaría.
- **Un "sí" no trae nada.** Si $AB = C$, **ningún** $r$ distingue (la prueba lo verifica con los $2^6$ vectores de una instancia de $6 \times 6$), así que no hay objeto que devolver ni que comprobar. Lo que habría que verificar es el enunciado "$AB = C$", y no se conoce una comprobación sin azar más barata que la propia prueba de Freivalds (capítulo 15, §1 y §7). La única comprobación determinista a mano es calcular $AB$: $n^3$ multiplicaciones con el algoritmo escolar.

Por eso las dos maneras de forzar el esquema fracasan:

- Con $V$ = "acepta solo testigos $r$ válidos", en las entradas con $AB = C$ la probabilidad de devolver un objeto aceptado es **0**. La hipótesis "$\ge p > 0$ para toda entrada" falla, y `LV` no termina nunca justo en el caso en que la respuesta es "sí".
- Con $V$ = "calcula $AB$ y compara", $T' = \Theta(n^3)$, y `LV` cuesta al menos eso por vuelta. Pero calcular $AB$ y comparar ya resuelve el problema sin azar: Freivalds desaparece del algoritmo.

La frase del capítulo 15, §7 lo resume: un "no" trae un testigo y un "sí" no trae nada. El esquema de (a) necesita que **toda** respuesta correcta tenga un certificado barato.

## 4. (c) Karger con el verificador de flujos

**Las piezas.**

- $M$: una corrida de la contracción (capítulo 15, §9). Baraja las $m$ aristas, hace a lo sumo $m$ operaciones de union-find y una pasada final: $T = O(m \log^* n)$ (capítulo 15, §11). Siempre devuelve un corte, y devuelve un corte **mínimo** con probabilidad $p \ge 2/(n(n-1))$: el teorema del capítulo 15, §10 lo da para un corte mínimo fijado, y devolver alguno es al menos igual de probable.
- $V$: fija un vértice $s$ de grado mínimo $\delta$, calcula los $n - 1$ flujos máximos $s$-$t$ con Ford-Fulkerson, se queda con el menor, que es $\lambda(G)$ por Max-Flow Min-Cut (capítulo 13, §6), y acepta si el corte tiene $\lambda$ aristas. Cada flujo vale a lo sumo $\delta$ y cada aumento cuesta $O(m)$: $T' = O(n\,\delta\,m) = O(m^2)$, porque $n\delta \le 2m$ (capítulo 15, §8).

**El costo.** Por (a),
$$\mathbb E[\text{tiempo}] \le \frac{T + T'}{p} \le \big(O(m \log^* n) + O(m^2)\big)\cdot\frac{n(n-1)}{2} = O(n^2 m^2).$$

**Por qué no tiene sentido.** El verificador, en su **primera** llamada, ya resolvió el problema: calcula $\lambda(G)$, y la red residual del flujo que lo alcanza da además un corte mínimo, los alcanzables desde $s$ (capítulo 13, §6). Todo en $O(m^2)$ y sin azar. El algoritmo Las Vegas paga hasta $n(n-1)/2$ veces ese mismo trabajo para llegar a una respuesta que tenía desde la primera vuelta. Ni siquiera arreglándolo (calcular $\lambda$ una vez y después comparar cada corte en $O(m)$) mejora: queda $O(m^2 + n^2 m \log^* n)$, que sigue siendo más que el $O(m^2)$ del verificador solo.

La conversión de (a) sirve cuando **verificar es mucho más barato que resolver**, $T' \ll$ el mejor algoritmo determinista. Aquí verificar **es** resolver.

**Medido** (`prueba_ejercicio_03.py`, 400 repeticiones por grafo, costos en aristas examinadas):

| grafo | $n$ | $\lambda$ | vueltas medias | cota $n(n-1)/2$ | $V$ solo | `LV` completo |
|---|---|---|---|---|---|---|
| dos $K_4$ unidos por 2 aristas | 8 | 2 | 4,70 | 28 | 486 | 2 416 (5,0 veces) |
| ciclo de 8 | 8 | 2 | 1,00 | 28 | 276 | 292 (1,1 veces) |
| dos $K_5$ unidos por un puente | 10 | 1 | 2,02 | 45 | 698 | 1 495 (2,1 veces) |

`LV` devolvió un corte mínimo en todas las repeticiones, y siempre costó más que el verificador solo. El ciclo es instructivo: la contracción de un ciclo es otro ciclo, y al final quedan dos vértices unidos por exactamente 2 aristas, así que **toda** corrida devuelve un corte mínimo y $N = 1$. La cota $2/(n(n-1))$ habla de un corte **fijado**; la probabilidad de devolver **alguno** puede ser mucho mayor, y es la que cuenta en (a).

## 5. (d) Ida y vuelta: Las Vegas → Monte Carlo → Las Vegas

**El ejercicio 7 del capítulo 8.** Sea $L$ un algoritmo Las Vegas con tiempo esperado a lo sumo $T$ para toda entrada, y $X$ su tiempo con la entrada $x$. El algoritmo $L_{2T}$ corre $L$ durante a lo sumo $2T$ pasos: si termina, devuelve su respuesta, que es correcta; si no, dice "no sé". Por Markov (capítulo 8, §7), $\Pr[X > 2T] \le \mathbb E[X]/(2T) \le 1/2$. Así que $L_{2T}$ es Monte Carlo: tiempo $2T$ siempre, respuesta correcta con probabilidad al menos $1/2$. Su error es **anunciado**: cuando falla, lo dice.

**Aplicar (a).** El objeto que devuelve $L_{2T}$ es la respuesta o "no sé", y el verificador es trivial: $V(x, o)$ = "¿$o$ es distinto de 'no sé'?", con $T' = O(1)$. Es exacto, porque toda respuesta de $L_{2T}$ es correcta ($L$ es Las Vegas). Con $p = 1/2$:
$$\mathbb E[\text{tiempo}] \le \frac{2T + O(1)}{1/2} = 4T + O(1).$$

**Lo que se obtiene es otra vez un Las Vegas para el mismo problema**, con el mismo orden de tiempo esperado que $L$: es $L$ **con reinicios**, que corta cada corrida en $2T$ y empieza de nuevo con monedas nuevas. La ida y vuelta solo pierde una constante.

**La cuenta fina da $2T$, no $4T$.** La cota de (a) cobra a cada vuelta su peor caso, $2T$. Pero una vuelta cuesta $Y = \min(X, 2T)$, y $\mathbb E[Y] \le \mathbb E[X] \le T$. Las $Y_i$ de las vueltas son independientes e idénticas, y $N$ (la primera vuelta con $X_i \le 2T$) se decide mirando solo las vueltas ya hechas, así que vale la identidad de Wald, $\mathbb E\big[\sum_{i \le N} Y_i\big] = \mathbb E[N]\,\mathbb E[Y]$, y con $\mathbb E[N] = 1/\Pr[X \le 2T] \le 2$:
$$\mathbb E[\text{tiempo}] = \frac{\mathbb E[\min(X, 2T)]}{\Pr[X \le 2T]} \le \frac{T}{1/2} = 2T.$$
Y $2T$ no se puede mejorar en general: si $X = 0$ con probabilidad $\tfrac12 + \varepsilon$ y $X = T/(\tfrac12 - \varepsilon)$ con probabilidad $\tfrac12 - \varepsilon$, entonces $\mathbb E[X] = T$ y el tiempo esperado con reinicios es $2T\,(\tfrac12 - \varepsilon)/(\tfrac12 + \varepsilon) \to 2T$. La prueba lo mide: $1{,}32\,T$, $1{,}92\,T$ y $1{,}98\,T$ con $\varepsilon = 0{,}1$, $0{,}01$ y $0{,}001$, contra $1{,}33\,T$, $1{,}92\,T$ y $1{,}99\,T$ de la fórmula.

**Lo que se gana: la cola.** De $L$ solo se sabía la media, y Markov da una cola débil, $\Pr[X \ge tT] \le 1/t$. Con reinicios, si el tiempo pasa de $2kT$ es que las $k$ primeras vueltas fallaron:
$$\Pr[\text{tiempo} > 2kT] \le 2^{-k}.$$
El mismo tiempo esperado, salvo una constante, con una cola exponencial. Con quicksort aleatorio la cola ya era delgada y no se nota (con $n = 200$, $T = 1\,563$ comparaciones, ninguna de 20 000 corridas pasó de $2T$, y el total con reinicios fue $1{,}003\,T$); con la distribución de dos puntos, la cola medida respeta $2^{-k}$. La idea de cortar y reiniciar un Las Vegas cuando no se conoce su distribución la estudiaron Luby, Sinclair y Zuckerman, "Optimal speedup of Las Vegas algorithms" (*Information Processing Letters*, 1993).

**La comparación con (b).** La vuelta funciona porque el error de $L_{2T}$ se **anuncia** ("no sé"): verificarlo cuesta $O(1)$. El error de Freivalds es **silencioso**: un "sí" falso se ve igual que uno verdadero. Monte Carlo se convierte en Las Vegas exactamente cuando el fallo se puede detectar barato.

![La ida y la vuelta](Ilustraciones/ejercicio-03-ida-y-vuelta.png)

## 6. Comprobación con código

`pruebas/prueba_ejercicio_03.py` (biblioteca estándar, unos 10 s):

| Comprobación | Resultado |
|---|---|
| (a) $\mathbb E[N]$ y $\Pr[N > i]$ con éxito exacto $p \in \{0{,}5;\ 0{,}2;\ 0{,}05\}$ | $1/p$ y $(1-p)^i$, dentro del ruido |
| (a) la misma moneda en cada vuelta, $p = 0{,}3$ | 2 765 de 4 000 no terminan |
| (b) testigo de Freivalds | se comprueba con $3n^2 = 432$ multiplicaciones; recalcular cuesta $n^3 = 1\,728$ |
| (b) si $AB = C$ | ningún $r \in \{0,1\}^6$ distingue: no hay objeto |
| (c) Karger + flujos | siempre un corte mínimo; vueltas medias por debajo de $n(n-1)/2$; más caro que $V$ solo |
| (d) quicksort, cortar en $2T$ y reiniciar | responde siempre antes de $2T$; total medio $1{,}003\,T$ |
| (d) distribución de dos puntos | tiende a $2T$, nunca $4T$; cola $\le 2^{-k}$ |

## 7. Resumen

| Pregunta | Respuesta |
|---|---|
| (a) Construcción | Repetir $M$ con monedas nuevas hasta que $V$ acepte. Siempre correcta; $\mathbb E[N] = \sum_i \Pr[N \ge i] \le \sum_i (1-p)^{i-1} = 1/p$, y $\mathbb E[\text{tiempo}] \le (T + T')/p$ para toda entrada. |
| (a) Condiciones | Monedas nuevas e independientes (si no, cuelgue con probabilidad $1 - p$), garantía $\ge p$ para toda entrada, corridas que no dependan de las anteriores, verificador exacto. |
| (b) Freivalds | Un "sí" no trae objeto: si $AB = C$ no hay testigo, y verificar el "sí" sin azar es calcular $AB$. |
| (c) Karger + flujos | $O(n^2 m^2)$ esperado. No tiene sentido: el verificador ya calcula $\lambda$ y un corte mínimo en $O(m^2)$. Verificar aquí es resolver. |
| (d) Ida y vuelta | Se recupera un Las Vegas con tiempo esperado $\le 4T$ por (a), y $\le 2T$ con Wald (ajustado), más una cola exponencial $\Pr[\text{tiempo} > 2kT] \le 2^{-k}$. Funciona porque el error de $L_{2T}$ se anuncia. |
