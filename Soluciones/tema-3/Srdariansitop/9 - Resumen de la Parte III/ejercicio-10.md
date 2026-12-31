# Pregunta 10: 

[modelar] Un laboratorio de cómputo tiene cuatro servidores iguales y recibe cada noche unos 200 trabajos con su duración estimada. (a) Hay que repartirlos para que el último termine lo antes posible. (b) Algunas noches hay más trabajo del que cabe en 8 horas por servidor, y se aceptan los trabajos que más beneficio dan sin pasarse; supón primero un solo servidor. (c) Un técnico recorre cada mañana los 12 locales donde están los equipos, con los tiempos de caminata entre ellos, y vuelve al inicio. Para cada parte, di qué problema de la Parte III es, qué algoritmo usarías (exacto, con razón o un esquema), qué garantía y qué tiempo tiene, y qué cambia si en lugar de 4 servidores fueran 200, o si en lugar de 12 locales fueran 120. (11, 21, 22, 23)

---

Los números de esta solución salen de una instancia sintética, generada por `extra 10/generate.py`. Tiene 200 trabajos de 2 a 20 minutos, que suman 2310 minutos y el más largo dura 20. Sus valores van de 1 a 100, y los locales son puntos al azar con distancia euclídea. Sirven para ver los órdenes de magnitud. Las garantías vienen de los teoremas.

## (a) Repartir 200 trabajos en 4 servidores

**El problema.** Es el makespan, o balanceo de carga, con $m = 4$ máquinas idénticas (capítulo 21, §6–7). Es NP-duro ya con $m = 2$, donde es PARTICIÓN.

**Qué usaría: LPT**, que ordena de mayor a menor y aplica la regla de Graham.

- *Garantía:* $L \le (4/3 - 1/(3m))\,\mathrm{OPT} = \tfrac{5}{4}\,\mathrm{OPT}$ con $m = 4$ (teorema 4 del capítulo 21).
- *Tiempo:* $O(n\log n + nm)$, instantáneo con $n = 200$.
- *Además,* da una certificación *a posteriori*. La cota inferior $\max(\lceil T/m\rceil, t_{\max})$ vale para cualquier reparto. En la instancia, LPT da 578 minutos y la cota es $\lceil 2310/4\rceil = 578$, así que esa solución es **óptima**, y se sabe sin resolver el problema exacto. Con muchos trabajos chicos frente a la carga media, este caso es el habitual. La regla del capítulo 21 lo explica: si la última tarea pasa de $\mathrm{OPT}/3$, LPT no se equivoca, y aquí $t_{\max} = 20$ es apenas el 3 % de la carga.

**Si hiciera falta una garantía mejor:**

- El PTAS `ptas_carga` del capítulo 23 (teorema 7) da $1 + (1-1/m)\varepsilon$ en $O(n\log n + k\,m^k)$, con $k = m(\lceil 1/\varepsilon\rceil - 1)$. Con $m = 4$ y $\varepsilon = 1/4$, $k = 12$ y $m^k \approx 10^{7.2}$, que todavía es factible. Con $\varepsilon = 1/10$, $k = 36$ y $m^k \approx 10^{21.7}$, que ya no lo es.
- La tabla exacta, pseudopolinomial para $m$ fijo (capítulo 23, §8), guarda $O(T^{m-1})$ cargas: $2310^3 \approx 1.2\cdot 10^{10}$ entradas, demasiado.

LPT, con la verificación contra la cota, es la elección práctica.

**Con 200 servidores.** Ahora $m$ ya no es una constante chica, y el makespan con $m$ en la entrada es **fuertemente NP-duro** (teorema 4 del capítulo 23). No hay FPTAS ni tabla pseudopolinomial, si P ≠ NP, y el PTAS es impracticable: con 200 trabajos, $k = 200$ y $m^k \approx 10^{460}$. Pero esta instancia concreta se vuelve trivial. Con $n = 200 \le m = 200$, cada trabajo va a su propio servidor, y el makespan es $t_{\max} = 20$, que también es una cota inferior: es óptimo. LPT lo encuentra solo, porque las primeras $m$ tareas van a máquinas vacías. En general, con $m$ grande pero $n \gg m$, LPT sigue siendo el algoritmo, con garantía $4/3 - 1/(3m) \to 4/3$. La dureza fuerte no dice que una instancia particular sea difícil: dice que no hay un esquema rápido con $\varepsilon$ arbitrario para todas.

## (b) Aceptar los trabajos más rentables en 8 horas

**El problema, con un servidor.** Es la **mochila 0-1** (capítulo 19, §11; capítulo 23, §2). Los pesos son las duraciones, los valores son los beneficios, y la capacidad es $W = 480$ minutos. Es NP-completa, pero **no** fuertemente: tiene tabla pseudopolinomial.

**Qué usaría: la tabla exacta por capacidad,** en $O(nW)$.

- Aquí son $200 \cdot 480 = 96\,000$ celdas, y se resuelve en 0.018 s. El óptimo vale 5088 y acepta 72 trabajos. La tabla por valores del capítulo 23, de $O(n\sum v_i)$, da el mismo óptimo con $2\,073\,000$ celdas.
- *Garantía:* exacta.
- *Por qué basta:* la capacidad se mide en minutos y vale 480, un número **pequeño**. El tiempo es pseudopolinomial, pero con estos números es tiempo real.
- *El FPTAS* (teoremas 1 y 2 del capítulo 23: valor $\ge (1-\varepsilon)\,\mathrm{OPT}$ en $O(n^3/\varepsilon)$) también acierta aquí con $\varepsilon = 1/10$, pero tarda 5 s, más que la tabla exacta. Solo convendría si las duraciones se midieran con resolución fina, por ejemplo en milisegundos, $W = 2.88\cdot 10^7$, y los beneficios también fueran números enormes. Entonces ninguna de las dos tablas exactas sería viable, y el FPTAS sí, porque su tiempo no depende de los números.

**Con 4 servidores**, cada uno con 8 horas. Es la mochila múltiple, que la Parte III no trata. Una heurística razonable es llenar los servidores uno tras otro con la tabla exacta, sobre los trabajos que quedan. Es cómoda y rápida, pero sin una garantía demostrada en el curso.

**Con 200 servidores.** La capacidad total es $200 \cdot 480 = 96\,000$ minutos, contra 2310 de trabajo: caben todos los trabajos, y no hay nada que elegir. El problema pasa a ser solo repartir, que es el de (a), y con $n \le m$ es trivial.

## (c) El recorrido del técnico por 12 locales

**El problema.** Es el TSP, y como los tiempos de caminata cumplen la desigualdad triangular, porque ir directo nunca es más lento que dar un rodeo, es el **TSP métrico** (capítulo 22). Para el TSP general no hay razón constante, si P ≠ NP (teorema 1 del capítulo 22). El métrico sí la tiene.

**Qué usaría con 12 locales: el exacto, Held-Karp** (capítulo 11, §9; capítulo 22).

- *Tiempo:* $O(2^n n^2)$, que con $n = 12$ son $2^{11}\cdot 11^2 = 247\,808$ pasos, unos 0.02 s.
- *Garantía:* exacta.
- No tiene sentido aproximar. En las 5 instancias de prueba, el doble árbol (capítulo 22, §4, con garantía 2) quedó hasta un 34.1 % por encima del óptimo, y Christofides (garantía $3/2$) tampoco ganaría al exacto.

**Con 120 locales.** Held-Karp pediría $2^{119}\cdot 119^2 \approx 9.4\cdot10^{39}$ pasos: imposible. Ya no hay exacto razonable en el peor caso, porque el problema es NP-duro. Se pasa a uno con razón:

- **Christofides** (capítulo 22): razón $3/2$, en tiempo $O(n^3)$, que lo domina el emparejamiento perfecto de costo mínimo.
- O, más simple, el **doble árbol**: razón 2, en $O(n^2)$ con Prim.

En la instancia de 120 locales, el árbol mínimo pesa 217.9, que es una cota inferior del óptimo, y el doble árbol da 333.7: a lo sumo $1.531\,\mathrm{OPT}$, certificado contra esa cota. Un PTAS existe para el caso euclídeo del plano (Arora, Mitchell), pero no para el métrico general: por debajo de $123/122$ es NP-duro (capítulo 22). Si los tiempos de caminata no fueran métricos, por ejemplo con calles de un solo sentido o tiempos asimétricos, nada de esto aplicaría tal cual, y habría que tomar la clausura por caminos más cortos y aceptar que el técnico repita locales, como en el ejercicio 6.

## Resumen

| parte | problema | con los números del enunciado | si crece |
|---|---|---|---|
| (a) | makespan, $m = 4$ | LPT, razón $5/4$, $O(n\log n)$; aquí óptimo, certificado por $\lceil T/m\rceil$ | $m = 200$: fuertemente NP-duro, sin FPTAS; LPT con $\le 4/3$; con $n \le m$, trivial |
| (b) | mochila 0-1, un servidor | tabla exacta $O(nW)$, $W = 480$: exacta, instantánea | números grandes: FPTAS $O(n^3/\varepsilon)$; 4 servidores: mochila múltiple; 200: caben todos |
| (c) | TSP métrico, 12 locales | Held-Karp $O(2^n n^2)$: exacto, 0.02 s | 120: Christofides $3/2$ en $O(n^3)$, o doble árbol 2 en $O(n^2)$ |

**Conclusión.** Las tres partes son makespan, mochila y TSP métrico. Con los tamaños del enunciado, las tres se resuelven de forma exacta o con certificado. El makespan con LPT llega al óptimo, certificado por la cota $\lceil T/m\rceil$. La mochila tiene capacidad chica, y la tabla $O(nW)$ basta. El TSP con 12 locales se resuelve exacto con Held-Karp. Lo que cambia al crecer es qué teorema manda:

- con 200 servidores, el makespan pasa a ser fuertemente NP-duro y el PTAS se vuelve impracticable, aunque esta instancia concreta queda trivial;
- con números finos, la mochila pide el FPTAS;
- con 120 locales, el exacto exponencial cede a Christofides o al doble árbol, con razones $3/2$ y $2$.

Las medidas son de una instancia sintética: ilustran las decisiones, pero las garantías vienen de los teoremas.

## Código

**`fig1_tecnico.png` (el recorrido del técnico).** El recorrido del doble árbol en una instancia de 12 locales, comparado con el óptimo de Held-Karp, y en la de 120 locales, comparado con el peso del árbol mínimo. El inicio está marcado en naranja.
