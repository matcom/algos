# Ejercicio 3. De Monte Carlo a Las Vegas con un verificador exacto

> **[demostración]** (capítulos 8, 13 y 15) Un algoritmo Monte Carlo $M$ corre en
> tiempo $T$ y devuelve un objeto (un corte, un producto, una asignación), que es
> correcto con probabilidad al menos $p > 0$ para toda entrada. Un verificador
> determinista decide en tiempo $T'$ si un objeto es correcto.
> (a) Construye con los dos un algoritmo Las Vegas y demuestra que su tiempo esperado
> es a lo sumo $(T + T')/p$ para toda entrada. ¿Qué tienen que cumplir las corridas de $M$?
> (b) ¿Por qué no se puede aplicar a Freivalds?
> (c) Aplícalo a la contracción de Karger con el verificador "calcula el corte mínimo
> global con $n - 1$ flujos máximos y compara" del capítulo 15, §8. ¿Cuánto cuesta,
> y por qué no tiene sentido?
> (d) El ejercicio 7 del capítulo 8 va en la otra dirección. Si aplicas (a) al
> algoritmo que construye ese ejercicio, ¿qué obtienes?

## Resumen

Se repite $M$ con monedas nuevas y se devuelve el primer objeto aceptado por el
verificador exacto. El número esperado de intentos es a lo sumo $1/p$. Freivalds
ya da un testigo para «no», pero un «sí» requeriría certificar la igualdad matricial.
En Karger, el verificador de flujos puede entregar directamente un corte mínimo.
Aplicar la construcción al ejercicio 7 del capítulo 8 convierte «no sé» en un
reinicio y vuelve a dar un algoritmo Las Vegas.

[Capítulo 8. Algoritmos Las Vegas](../../../Lectures/2026/08-las-vegas/notas.md) ·
[Capítulo 13. Flujo máximo con Dinic](../../../Lectures/2026/13-dinic/notas.md) ·
[Capítulo 15. Algoritmos Monte Carlo](../../../Lectures/2026/15-monte-carlo/notas.md)

## 1. Repetir hasta verificar

Para una entrada fija $x$, arrancamos $M(x)$ con monedas nuevas, verificamos su
salida y la devolvemos si el verificador la acepta. Si la rechaza, volvemos a
empezar. El verificador acepta exactamente los objetos correctos, así que toda
salida del algoritmo es correcta.

Sea $N$ el número de intentos hasta aceptar. Si las corridas son independientes, con
probabilidad de acierto $q_x\ge p$, para todo $k\ge0$ vale

$$\Pr(N>k)=(1-q_x)^k\le(1-p)^k.$$

La cota tiende a cero y da terminación con probabilidad uno. Sumando las colas,

$$\mathbb E[N]=\sum_{k\ge0}\Pr(N>k)\le \frac1p,\qquad
\mathbb E[\text{tiempo}]\le (T+T')\mathbb E[N]\le\frac{T+T'}p.$$

Las corridas deben preservar la garantía de acierto en la entrada original aun
después de los rechazos previos. Reiniciar el estado y usar monedas frescas e
independientes basta. La hipótesis más general para la desigualdad de las colas es
que el éxito en cada siguiente intento, condicionado a los fallos anteriores,
tenga probabilidad al menos $p$. Reutilizar la misma semilla y el mismo estado
inicial repite el primer resultado y puede hacer que el bucle nunca termine, como
en la discusión sobre independencia del capítulo 15, §6.

## 2. Qué se puede certificar en Freivalds

En el capítulo 15, §§3 y 7, la prueba compara $A(Br)$ y $Cr$. Si difieren, el vector
$r$ certifica que $AB\ne C$. Si son iguales, el vector solo certifica la igualdad
de esas evaluaciones. Sobre una instancia falsa con $r$ en el núcleo de $AB-C$,
ese «sí» sería un resultado incorrecto. Un bucle que solo se detuviera al encontrar
un testigo de «no» respondería bien cuando $AB\ne C$, pero no terminaría nunca cuando
$AB=C$.

Por eso Freivalds por sí solo carece del verificador exacto de la parte (a). Para
validar un «sí» se tendría que certificar $AB=C$. Se podría multiplicar exactamente
y comparar las matrices, con lo que la construcción sería formalmente aplicable,
pero esa operación ya resuelve el problema de decisión. Además, con el método escolar
cuesta $n^3$ multiplicaciones, frente a las $3n^2$ de una ronda. Repetir la prueba con
monedas nuevas reduce el error de aceptar una falsedad sin certificar un «sí».

## 3. Aplicación a la contracción de Karger

Sean $n\ge2$ y $m$ el número de vértices y aristas del multigrafo conexo. La
contracción del capítulo 15, §§9–10, devuelve una partición en dos lados no vacíos.
La probabilidad de obtener un corte mínimo global es al menos $2/(n(n-1))$. Con la
implementación que baraja las aristas y usa union-find, el costo por corrida
acotado en el capítulo 15, §11, es $T=O(m\log^* n)$.

El verificador comprueba la partición, cuenta las aristas que cruzan y compara el
valor con $\lambda(G)$. Para calcularlo fija una fuente $s$ y toma el mínimo de los
$n-1$ valores de flujo máximo $s$-$t$. Por flujo máximo–corte mínimo (capítulo 13,
§6), cada valor es el mínimo entre los cortes que separan a $s$ de $t$. Un corte
mínimo global separa a $s$ de algún $t$, lo que prueba que el mínimo de esos valores
es $\lambda(G)$.

Con una fuente de grado mínimo $\delta$, el Ford–Fulkerson del capítulo 13, §4,
hace a lo sumo $\delta$ aumentos unitarios por destino en esta red de aristas con
capacidad uno. Son $O(m)$ operaciones por búsqueda y $n\delta\le2m$. Como en el
capítulo 15, §8, el costo de todos los flujos es $O(n\delta m)\subseteq O(m^2)$, y
contar las aristas de la partición cuesta $O(m)$. Si se recalcula todo en cada
intento, la cota esperada resultante es

$$O\!\left(n^2(m\log^* n+n\delta m)\right),$$

y, en particular, $O(n^2(m\log^* n+m^2))$. Se puede calcular $\lambda(G)$ una sola
vez y reutilizarlo, lo que mejora la cota a $O(n\delta m+n^2m\log^* n)$. Aun así,
el flujo que da el menor valor ya entrega un corte óptimo: basta tomar los vértices
alcanzables desde $s$ en su residual final. Devolver ese corte tras calcular los
flujos evita pagar por las contracciones.

## 4. Volver desde el ejercicio 7 del capítulo 8

Sea $X$ el tiempo de la corrida Las Vegas original, con $\mathbb E[X]\le T$. Por
Markov, cortar una corrida tras $2T$ unidades de tiempo deja probabilidad de
«no sé» a lo sumo $1/2$. Si la corrida termina a tiempo, su respuesta es correcta.
El algoritmo truncado lleva implícita la verificación: aceptar una respuesta
terminada y rechazar «no sé», en tiempo constante si se adjunta un indicador de
estado a la salida.

Aplicar (a) reinicia el Las Vegas original cada vez que se agota el tiempo. Se
esperan a lo sumo dos intentos y, usando el peor tiempo por intento, a lo sumo
$4T$ de cómputo, más la comprobación del indicador. También se puede usar la cota
$\mathbb E[\min(X,2T)]\le T$ por intento. Como llegar a un intento depende solo de
los anteriores, su costo esperado, condicionado a que se ejecute, es el de una
corrida fresca. Sumando esos costos, la cota de cómputo mejora a $2T$.

Si se toma como intento el bloque de $k$ corridas del ejercicio 7, la cota directa
para el cómputo es $2kT/(1-2^{-k})$. Si el bloque se detiene al obtener la primera
respuesta, agrupar de $k$ en $k$ produce la misma secuencia de reinicios hasta el
primer éxito. Se recupera la garantía Las Vegas, aunque la distribución del
tiempo puede cambiar con respecto al algoritmo original.

La ida y vuelta no mejora la cota del tiempo esperado: se parte de $T$ y se garantiza
$2T$. Lo que mejora es la garantía sobre la cola. Tras $k$ intentos, es decir, $2kT$
unidades de cómputo, la probabilidad de no haber terminado es a lo sumo $2^{-k}$,
mientras que Markov aplicado al algoritmo original solo da $1/(2k)$.

## 5. Verificación numérica

El cuaderno [`ejercicio-03.ipynb`](ejercicio-03.ipynb) comprueba un falso «sí» de
Freivalds y un ejemplo de truncamiento con probabilidades exactas. Para Karger
enumera los órdenes de las cuatro aristas de un triángulo con un vértice colgante.
Doce de los 24 órdenes dan un corte mínimo, de modo que la probabilidad es $1/2$,
frente a la garantía $1/6$. El mínimo global se comprueba tanto por enumeración de
cortes como por los tres flujos máximos desde el vértice colgante. Ejecuta las celdas
con Python 3 y `matplotlib` para reproducir los resultados y la figura.

![Figura 1](ejercicio-03.png)

*Figura 1. Probabilidad de seguir sin un corte mínimo después de varios intentos
en el ejemplo. Se compara la probabilidad exacta con monedas nuevas, la garantía
general de Karger y el caso de reutilizar la primera baraja.*

## 6. Conclusiones

Un verificador exacto permite devolver solo respuestas correctas. La probabilidad
condicional de acierto controla cuánto se espera hasta verificar una, y el costo
del verificador determina si el procedimiento aporta una ventaja.
