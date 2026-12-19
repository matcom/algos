# Ejercicio-03: de Monte Carlo a Las Vegas con un verificador {#ejercicio-03}

## Enunciado {#ejercicio-03-enunciado}

Demostración:  Un algoritmo Monte Carlo $M$ corre en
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

El código está en ejercicio-03.py. 

## 1. La idea 
Un Monte Carlo tiene el tiempo fijo y la respuesta puede estar mal. Un Las Vegas tiene
la respuesta siempre bien y el tiempo es aleatorio. Para pasar de uno a otro hace falta
poder **comprobar** la respuesta: si el verificador dice que el objeto está mal, se
tira y se vuelve a correr $M$ con monedas nuevas, y si dice que está bien, se devuelve.

```
LAS-VEGAS(x):
    repetir:
        o <- M(x)              # monedas nuevas en cada vuelta
        si VERIFICAR(x, o):
            devolver o
```

Lo único aleatorio es cuántas vueltas da el bucle, y eso es una geometría: cada vuelta
acierta con probabilidad al menos $p$, así que en promedio se necesitan a lo sumo $1/p$
vueltas, y cada vuelta cuesta $T + T'$. De ahí sale la cota $(T + T')/p$.

La parte (a) pide además qué hay que exigirle a las corridas. La respuesta corta es que
tienen que ser **independientes**: monedas nuevas cada vez. El error plantado del
capítulo 15, §6 (la misma moneda $k$ veces) es el que rompe esto, y lo reproducimos en
la §7 de este documento.

## 2. (a) Correctitud y tiempo esperado 
Fijamos una entrada $x$ cualquiera. Los cuantificadores van como en el capítulo 8, §1:
primero la entrada (la peor), después las monedas.

**Hipótesis sobre $M$ y el verificador.**

1. $M$ termina en tiempo a lo sumo $T$ para toda entrada y toda sucesión de monedas.
2. En cada corrida, el objeto es correcto con probabilidad al menos $p > 0$,
   **condicionada a lo que pasó en las corridas anteriores**. Esto es lo que se obtiene
   si cada corrida usa monedas nuevas e independientes de las anteriores.
3. El verificador es determinista, cuesta a lo sumo $T'$ y decide bien: acepta un objeto
   si y solo si es correcto. No tiene error ninguno.

**Teorema.** Con esas hipótesis, `LAS-VEGAS` devuelve siempre un objeto correcto, termina
con probabilidad 1, y su tiempo esperado es a lo sumo $(T + T')/p$ para toda entrada.

*Demostración.* **Correctitud.** El algoritmo solo devuelve $o$ cuando
`VERIFICAR(x, o)` dice que sí, y por la hipótesis 3 eso significa que $o$ es correcto.
No hay probabilidad de error: la respuesta, si sale, está bien.

**Número de vueltas.** Sea $N$ el número de vueltas. El evento $\{N \ge i\}$ ocurre
solo si las primeras $i - 1$ corridas fallaron. Por la hipótesis 2, dado que las
anteriores fallaron, la siguiente falla con probabilidad a lo sumo $1 - p$, y
encadenando,
$$\Pr[N \ge i] \le (1 - p)^{i-1}.$$
En particular $\Pr[N > k] \le (1-p)^k \to 0$, así que el algoritmo termina con
probabilidad 1. Y como $N$ toma valores enteros positivos,
$$\mathbb{E}[N] = \sum_{i \ge 1} \Pr[N \ge i] \le \sum_{i \ge 1} (1-p)^{i-1} = \frac1p.$$

**Tiempo.** Cada vuelta cuesta a lo sumo $T + T'$ (una corrida de $M$ más una
verificación), así que el costo total es a lo sumo $(T + T')\,N$ y
$$\mathbb{E}[\text{tiempo}] \le (T + T')\,\mathbb{E}[N] \le \frac{T + T'}{p}.$$
Nada de esto usó cómo es la entrada, solo que la cota $p$ vale para ella, así que vale
para toda entrada. $\square$

**¿Qué tienen que cumplir las corridas de $M$?** Dos cosas.

- **Monedas nuevas.** Cada corrida sortea sus propias monedas, independientes de las de
  las anteriores. Basta con lo que usa la demostración: que la probabilidad de acertar
  siga siendo $\ge p$ aun sabiendo que las anteriores fallaron.
- **La cota $p$ para la entrada fija.** No es un promedio sobre entradas: es el mínimo
  sobre entradas del éxito de una corrida, igual que el $\delta$ del capítulo 15, §1.

Si se reusa la semilla, la segunda corrida es idéntica a la primera. Si la primera
falló, todas fallan, el bucle no termina nunca, y la cota $(T+T')/p$ es falsa. No es un
detalle de implementación: la demostración entera se cae en la desigualdad
$\Pr[N \ge i] \le (1-p)^{i-1}$.

## 3. (b) Por qué no se puede aplicar a Freivalds 
Freivalds responde "sí" o "no" a la pregunta $AB \overset{?}{=} C$. Su $M$ corre en
$T = 3n^2$ multiplicaciones por ronda, y se equivoca solo diciendo "sí" cuando
$AB \ne C$, con probabilidad a lo sumo $1/2$ (capítulo 15, §4).

Para armar el Las Vegas necesitamos un verificador de **la respuesta de Freivalds**.
Pero "la respuesta es correcta" significa "dijo $AB = C$ y es verdad, o dijo
$AB \ne C$ y es verdad", y eso es decidir si $AB = C$, que es el problema original.

Fíjate en la asimetría que ya vimos en el capítulo 15, §7:

- Una respuesta **"no"** viene con un testigo, el vector $r$ con $A(Br) \ne Cr$, y
  cualquiera lo comprueba en $O(n^2)$. Esas respuestas se verifican barato.
- Una respuesta **"sí"** no viene con nada. Para saber que es verdad hay que calcular
  $AB$ y compararlo con $C$, que son $n^3$ multiplicaciones con el algoritmo de la
  escuela (o $O(n^\omega)$ con multiplicación rápida), y el capítulo 15, §1, dice que no
  se conoce una comprobación determinista más barata.

Entonces $T' \ge$ lo que cuesta calcular $AB$, y el Las Vegas cuesta
$(3n^2 + T')/p \ge T'$. Ya habíamos pagado el costo de resolver el problema solo para
verificar. Si de todas formas se calcula $AB$, no hace falta Freivalds.

El programa lo mide con $AB = C$ (donde $p = 1$ y basta una vuelta). Las columnas
cuentan multiplicaciones escalares:

| $n$ | una ronda ($3n^2$) | verificador ($n^3$) | Las Vegas | calcular $AB$ |
|----:|-------------------:|--------------------:|----------:|--------------:|
| 10  | 300                | 1 000               | 1 300     | 1 000         |
| 20  | 1 200              | 8 000               | 9 200     | 8 000         |
| 40  | 4 800              | 64 000              | 68 800    | 64 000        |

El Las Vegas es siempre más caro que calcular el producto directamente. La ventaja de
Freivalds era justamente quedarse con el error para no pagar $n^3$; recuperar la
certeza obliga a pagarlo de vuelta.

## 4. (c) Karger con el verificador de flujos 

**Los ingredientes.**

- $M$ es una corrida de la contracción de Karger (capítulo 15, §9). Baraja las $m$
  aristas y hace a lo sumo $m$ operaciones de union-find, así que
  $T = O(m \log^* n)$ (capítulo 4, §8).
- Devuelve un corte mínimo con probabilidad $p \ge 2/(n(n-1)) = 1/\binom n2$ (capítulo
  15, §10).
- El verificador recibe el corte $C$ devuelto. Comprueba que quitar $C$ desconecta el
  grafo (esto es $O(n + m)$) y calcula $\lambda(G)$ con $n - 1$ flujos máximos desde un
  vértice $s$ de grado mínimo $\delta$, y compara $|C| = \lambda(G)$. Cada flujo vale a
  lo sumo $\delta$, así que Ford-Fulkerson hace a lo sumo $\delta$ aumentos de costo
  $O(m)$, y los $n - 1$ flujos cuestan $O(n \delta m) = O(m^2)$, porque
  $n\delta \le 2m$ (capítulo 15, §8). Entonces $T' = O(m^2)$.

El verificador decide bien: un objeto es "correcto" si es un corte de valor $\lambda(G)$,
y eso es exactamente lo que comprueba. Es determinista. Se cumplen las tres hipótesis de
la §2, y el Teorema da
$$\mathbb{E}[\text{tiempo}] \le \binom n2 \big(O(m \log^* n) + O(m^2)\big) = O(n^2 m^2),$$
porque $m \log^* n = O(m^2)$ (el grafo es conexo, así que $m \ge n - 1$ y
$\log^* n \le m$).

**Por qué no tiene sentido.** El verificador ya resuelve el problema. Para comprobar
que $C$ es mínimo calcula $\lambda(G)$, y con los mismos $n - 1$ flujos se obtiene el
corte (el corte $s$-$t$ mínimo de la residual) en $O(m^2)$. Entonces:

- Basta con correr el verificador una vez y devolver su corte, sin tirar ninguna
  moneda: $O(m^2)$ determinista.
- El Las Vegas cuesta $O(n^2 m^2)$, es decir, un factor $\binom n2$ **más** que eso.
  Paga el verificador completo en cada vuelta, y encima en promedio $1/p$ vueltas.
- Aunque se calculara $\lambda$ una sola vez (no depende del candidato) y se guardara,
  el costo seguiría siendo $O(m^2) + \binom n2\, O(m \log^* n)$, más que $O(m^2)$.

La regla general es: el Monte Carlo → Las Vegas solo sirve cuando **verificar es mucho
más barato que resolver**. Con un ordenamiento, por ejemplo, comprobar que una lista
está ordenada cuesta $O(n)$ y ordenar cuesta $O(n \log n)$. Aquí es al revés: el
verificador cuesta lo mismo que la mejor solución que conocemos sin azar.

La corrida del programa confirma que siempre sale un corte mínimo, y que el número de
vueltas queda muy por debajo de la cota $\binom n2$ (que es pesimista, como se vio en
el capítulo 15, §10), promediando 300 corridas del Las Vegas por grafo:

| grafo       | $n$ | $m$ | $\lambda$ | cota $1/p = \binom n2$ | vueltas medias | máximo |
|-------------|----:|----:|----------:|-----------------------:|---------------:|-------:|
| dos $K_4$   | 8   | 14  | 2         | 28                     | 4,7            | 23     |
| ciclo doble | 10  | 18  | 2         | 45                     | 7,9            | 50     |
| dos cliques | 12  | 31  | 1         | 66                     | 1,9            | 7      |

En ningún caso salió un corte que no fuera mínimo, que es lo que tiene que pasar: el
verificador solo deja salir los correctos. (El máximo de 50 vueltas en el ciclo doble
pasa de la cota 45 porque la cota es sobre el **promedio**, no sobre cada corrida.)

## 5. (d) El ejercicio 7 del capítulo 8, de ida y vuelta 

El ejercicio 7 parte de un Las Vegas $L$ con tiempo esperado a lo sumo $T$ para toda
entrada y construye $M'$: correr $L$ y cortarlo a $2T$ pasos, respondiendo "no sé" si
no terminó.

**Qué es $M'$.** Su tiempo es a lo sumo $2T$ siempre. Por la desigualdad de Markov
(capítulo 8, §3), $\Pr[\text{tiempo de } L \ge 2T] \le \mathbb{E}[\text{tiempo}]/(2T)
\le 1/2$. Entonces $M'$ responde bien con probabilidad al menos $p = 1/2$. Y como $L$
nunca se equivoca, $M'$ tampoco: o da la respuesta correcta o dice "no sé".

**Aplicar (a).** El tiempo de $M'$ es $2T$, su éxito $p = 1/2$, y el verificador es
trivial: el objeto es correcto si y solo si no es "no sé", así que $T' = O(1)$. Por el
Teorema,
$$\mathbb{E}[\text{tiempo}] \le \frac{2T + O(1)}{1/2} = 4T + O(1).$$

**Qué se obtiene.** Un Las Vegas con tiempo esperado $O(T)$: otra vez lo que teníamos,
con una constante peor (4 en lugar de 1). Dar la vuelta no gana nada. Es lo que se
espera si las dos nociones son equivalentes salvo constantes cuando hay un verificador:
Las Vegas ⇒ Monte Carlo cortando (Markov), y Monte Carlo ⇒ Las Vegas repitiendo y
verificando. Y para que la segunda vuelta valga, las repeticiones tienen que ser con
monedas nuevas, igual que pedía el ejercicio 7 en su segunda parte.

El programa lo mide con un Las Vegas que sortea posiciones de un arreglo con $n = 100$
posiciones y $k = 10$ unos hasta encontrar un 1 (tiempo esperado $T = n/k = 10$ pasos):

| algoritmo                      | pasos esperados | comentario                          |
|--------------------------------|----------------:|-------------------------------------|
| Las Vegas original             | 9,91            | $T = 10$                            |
| Monte Carlo cortado a $2T = 20$ | 8,71           | falla con probabilidad 0,123 ($\le$ 0,5 de Markov) |
| (a) sobre el Monte Carlo       | 11,13           | cota $4T + 2 = 42$                  |

Medimos 11,13 y no 9,91: es un poco peor que el original, como decía el análisis, y
muy por debajo de la cota, porque Markov es débil (la cola real de este algoritmo es
una geométrica y falla solo 12 % de las veces, no 50 %).

## 6. Complejidad temporal y espacial 

**Tiempo, caso general.** Ya demostrado en la §2: $\mathbb{E}[\text{tiempo}] \le
(T + T')/p$ para toda entrada, con $\mathbb{E}[N] \le 1/p$ vueltas. Es un tiempo
esperado; en el peor caso el algoritmo no tiene cota (puede dar muchas vueltas con
probabilidad pequeña, $\Pr[N > k] \le (1-p)^k$). La cola decae exponencialmente: para
tener probabilidad $\ge 1 - \varepsilon$ de haber terminado bastan $\frac1p \ln
\frac1\varepsilon$ vueltas, usando $1 - x \le e^{-x}$ como en el capítulo 15, §11.

**Tiempo, los casos del ejercicio.**

| caso | $T$ | $T'$ | $p$ | tiempo esperado de (a) |
|------|-----|------|-----|------------------------|
| Freivalds, $AB = C$ | $3n^2$ | $n^3$ | $1$ | $3n^2 + n^3 = \Omega(n^3)$ |
| Karger + flujos | $O(m \log^* n)$ | $O(m^2)$ | $\ge 1/\binom n2$ | $O(n^2 m^2)$ |
| ejercicio 7 de cap. 8 | $2T$ | $O(1)$ | $\ge 1/2$ | $4T + O(1)$ |

**Espacio.** El espacio **no** se multiplica por el número de vueltas. Cada vuelta
descarta el objeto anterior antes de empezar la siguiente, así que el espacio del Las
Vegas es el máximo entre el de $M$ y el del verificador, más el objeto que se guarda:
$$S = \max(S_M,\, S_{V}) + O(|\text{objeto}|).$$
En el caso de Karger, una corrida usa el arreglo barajado de aristas ($O(m)$) y los
arreglos `padre` y `rango` del union-find ($O(n)$). El verificador construye la red
residual con $2m$ arcos ($O(n + m)$) y la reinicia en cada uno de los $n - 1$ flujos,
sin tenerlas todas a la vez. El corte devuelto tiene a lo sumo $m$ aristas. Total:
$$S = O(n + m).$$
Las monedas no se guardan: el generador avanza y no hay que recordar las de las vueltas
anteriores.



## Resumen

- Con un Monte Carlo $M$ (tiempo $T$, éxito $\ge p$) y un verificador determinista
  (tiempo $T'$), repetir $M$ con monedas **nuevas** hasta que el verificador acepte da
  un Las Vegas que siempre responde bien y cuesta a lo sumo $(T + T')/p$ en esperanza.
- La demostración usa $\Pr[N \ge i] \le (1-p)^{i-1}$ y $\mathbb{E}[N] \le 1/p$. Pide
  independencia: acertar con probabilidad $\ge p$ aun sabiendo que las anteriores fallaron.
- **Freivalds:** el verificador de un "sí" es calcular $AB$, $\Omega(n^3)$, más que todo
  el problema que Freivalds quería abaratar.
- **Karger + $n - 1$ flujos:** $O(n^2 m^2)$ esperado. El verificador ya calcula el
  corte mínimo en $O(m^2)$, así que el azar sobra y el Las Vegas es $\binom n2$ veces
  peor.
- **Ejercicio 7 de cap. 8 + (a):** $L$ cortado a $2T$ y verificado con $T' = O(1)$ da
  $4T + O(1)$. Se vuelve a un Las Vegas de tiempo $O(T)$ con peor constante.
- Espacio: $\max(S_M, S_V)$ más el objeto, no multiplicado por las vueltas. Para Karger,
  $O(n + m)$.

