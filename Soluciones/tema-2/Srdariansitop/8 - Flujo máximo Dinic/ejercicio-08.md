# Pregunta 8: 

**[modelar]** El proyecto $i$ da una ganancia $p_i$, que puede ser negativa, y algunos proyectos exigen otros. Se busca un conjunto cerrado por prerrequisitos de ganancia máxima. Plantéalo como un corte mínimo, demuestra que los cortes de capacidad finita son los conjuntos cerrados, e implementa la reducción con el `dinic` del capítulo contra la enumeración de los $2^n$ conjuntos para $n \le 12$.

---

## Modelo

Hay $n$ proyectos con ganancias $p_1, \dots, p_n$ enteras (positivas o negativas) y una relación de prerrequisitos: "$i$ exige $j$". Un conjunto $A$ de proyectos es **cerrado** si para todo $i \in A$ que exige $j$, también $j \in A$. Se busca un $A$ cerrado que maximice $p(A) = \sum_{i \in A} p_i$. El conjunto vacío es cerrado, así que el óptimo es al menos 0. La relación puede tener ciclos (dos proyectos que se exigen mutuamente): entonces van juntos o no va ninguno.

Sea $P = \sum_{p_i > 0} p_i$, la ganancia de todos los proyectos rentables, que es una cota superior de cualquier $p(A)$.

## Plantearlo como un corte mínimo

La red $N$ tiene un vértice por proyecto más $s$ y $t$, y las aristas:

- $s \to i$ con capacidad $p_i$ si $p_i > 0$;
- $i \to t$ con capacidad $-p_i$ si $p_i < 0$;
- $i \to j$ con capacidad $\infty$ si $i$ exige $j$.

A cada corte $(S, T)$ le corresponde el conjunto $A = S \setminus \{s\}$, y al revés, a cada $A$ el corte $(\{s\} \cup A,\ \text{resto})$. La idea: estar del lado de $s$ es "hacer el proyecto". Un proyecto rentable que no se hace corta su arista $s \to i$ y se pierde $p_i$; uno con pérdida que se hace corta su arista $i \to t$ y se paga $-p_i$; y un prerrequisito violado corta una arista infinita.

## Los cortes de capacidad finita son los conjuntos cerrados

**Lema.** Sea $A$ un conjunto de proyectos y $(S, T) = (\{s\} \cup A, \text{resto})$. Entonces:

1. $c(S, T) < \infty$ si y solo si $A$ es cerrado;
2. si $A$ es cerrado, $c(S, T) = P - p(A)$.

*Demostración.* Las aristas que van de $S$ a $T$ son de tres tipos:

- $s \to i$ con $i \notin A$ (y $p_i > 0$), que aportan $\sum_{i \notin A,\ p_i > 0} p_i$;
- $i \to t$ con $i \in A$ (y $p_i < 0$), que aportan $\sum_{i \in A,\ p_i < 0} (-p_i)$;
- $i \to j$ con $i \in A$, $j \notin A$ e "$i$ exige $j$", que aportan $\infty$ cada una.

Las aristas $s \to i$ con $i \in A$ y las $i \to t$ con $i \notin A$ no cruzan (sus dos extremos están del mismo lado), y las de $T$ a $S$ no cuentan.

1. Hay una arista del tercer tipo si y solo si algún $i \in A$ exige un $j \notin A$, es decir, si y solo si $A$ no es cerrado. Sin ellas, la capacidad es una suma finita.
2. Si $A$ es cerrado,
$$c(S, T) = \sum_{\substack{i \notin A\\ p_i > 0}} p_i + \sum_{\substack{i \in A\\ p_i < 0}} (-p_i) = \Bigl(P - \sum_{\substack{i \in A\\ p_i > 0}} p_i\Bigr) - \sum_{\substack{i \in A\\ p_i < 0}} p_i = P - p(A). \qquad \square$$

**Teorema.** La ganancia máxima de un conjunto cerrado es $P - c_{\min}$, donde $c_{\min}$ es la capacidad del corte mínimo de $N$, y el lado de $s$ de cualquier corte mínimo, sin $s$, es un conjunto cerrado óptimo.

*Demostración.* El corte con $A = \emptyset$ tiene capacidad $P < \infty$, así que $c_{\min}$ es finito y todo corte mínimo es finito, o sea que viene de un conjunto cerrado (Lema, parte 1). Por la parte 2, sobre los cerrados, minimizar $c(S, T) = P - p(A)$ es lo mismo que maximizar $p(A)$, y los no cerrados tienen capacidad infinita y no compiten. $\blacksquare$

**El algoritmo.** Construir $N$ ($n + 2$ vértices, a lo sumo $n$ aristas de $s$ o a $t$ más una por prerrequisito), correr `dinic` de $s$ a $t$, y leer el corte de la residual final: los alcanzables desde $s$ (§6). La ganancia es $P$ menos el valor del flujo. Con $m$ prerrequisitos, $O((n+2)^2 (n + m))$, contra $O(2^n (n + m))$ de la enumeración. Las aristas infinitas no molestan a Dinic: todo camino de $s$ a $t$ empieza por una arista $s \to i$ finita, así que cada empuje es finito.

**Ejemplo.** Seis proyectos, con $A = +10$, $B = +7$, $C = -4$, $D = -6$, $E = +3$, $F = -5$; $A$ exige $C$ y $D$, $B$ exige $D$, y $E$ exige $F$. Entonces $P = 10 + 7 + 3 = 20$. Dinic encuentra un corte mínimo de capacidad 13: cruzan $s \to E$ (3), $C \to t$ (4) y $D \to t$ (6). El lado de $s$ es $\{A, B, C, D\}$, con ganancia $10 + 7 - 4 - 6 = 7 = 20 - 13$. Hay 24 conjuntos cerrados entre los 64; los mejores son:

| conjunto cerrado | ganancia | capacidad del corte |
|---|---|---|
| $\{A, B, C, D\}$ | 7 | 13 |
| $\{A, B, C, D, E, F\}$ | 5 | 15 |
| $\{A, B, C, D, F\}$ | 2 | 18 |
| $\{B, D\}$ | 1 | 19 |
| $\emptyset$ | 0 | 20 |

En cada fila, ganancia + capacidad = 20 = $P$. $E$ no conviene: da 3 pero exige $F$, que cuesta 5. $A$ y $B$ juntos sí: pagan $D$ una sola vez.

**Comprobación.** El script revisa el lema por enumeración: en 200 instancias al azar con hasta 8 proyectos, recorre los 11 882 cortes posibles y comprueba que la capacidad es finita exactamente cuando el conjunto es cerrado, y que entonces vale $P - p(A)$. Después compara la reducción con la enumeración de los $2^n$ conjuntos en 480 instancias al azar (40 por cada $n = 1, \dots, 12$, con ganancias entre $-10$ y $10$ y prerrequisitos al azar, ciclos incluidos): la ganancia coincide en las 480, y el lado de $s$ que devuelve Dinic es cerrado y tiene esa ganancia. En la corrida de `salida.txt`, con $n = 12$ la enumeración tarda unas 20 veces más que el corte, y su tiempo se duplica con cada proyecto más.

**Conclusión.** Hacer un proyecto es ponerlo del lado de $s$. Los proyectos rentables que no se hacen y los costosos que sí se hacen cuestan lo que dicen sus aristas, y los prerrequisitos violados cuestan infinito. Así los cortes finitos son los conjuntos cerrados, su capacidad es $P - p(A)$, y el corte mínimo, que Dinic encuentra en tiempo polinomial, da el conjunto cerrado de ganancia máxima.

## Código

`extra 08/generate.py` implementa la reducción con el `dinic` del capítulo y la enumeración de los $2^n$ conjuntos con máscaras de bits. La salida está en `salida.txt`.

**`fig1_red_de_proyectos.png` (el modelo).** La red del ejemplo: proyectos rentables en verde, unidos a $s$ con su ganancia; proyectos con pérdida en rojo, unidos a $t$ con su costo; y prerrequisitos como aristas grises punteadas de capacidad $\infty$.

**`fig2_corte_y_conjunto.png` (el corte mínimo).** El lado de $s$ del corte de la residual final, sombreado: $\{A, B, C, D\}$. En naranja, las tres aristas que cruzan el corte, de capacidad total 13, y en el título la cuenta $20 - 13 = 7$. Ninguna arista punteada sale de la zona sombreada, porque el conjunto es cerrado.

**`fig3_comprobacion.png` (comprobación experimental).** A la izquierda, la ganancia por corte mínimo contra la ganancia por enumeración en las 480 instancias: todos los puntos están en la diagonal. A la derecha, el tiempo medio de cada método según $n$, en escala logarítmica: la enumeración crece como $2^n$ y el corte casi no cambia. Respalda la demostración, pero no la sustituye.
