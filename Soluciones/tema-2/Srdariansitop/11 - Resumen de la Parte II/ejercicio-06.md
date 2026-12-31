# Pregunta 6: 

**[cambio de hipótesis]** (capítulos 9 y 10) En las tareas con plazos del capítulo 10, §8, todas duran 1. Ahora la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$, y un conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una a tiempo. (a) Con el teorema del retraso máximo del capítulo 9, da un oráculo de costo $O(n \log n)$ que decida si un conjunto es factible. (b) Demuestra que los conjuntos factibles ya no forman un matroide, con una instancia de tres tareas. (c) Construye con el Teorema 2 del capítulo 10 los pesos que hacen fallar al goloso en tu instancia, y comprueba que falla. (d) Si todas las tareas duran lo mismo, $t_i = t$, ¿se recupera el matroide? Demuéstralo o da un contraejemplo.

---

**Modelo.** La tarea $i$ tiene duración entera $t_i \ge 1$ y plazo $d_i$. Una máquina atiende las tareas de un conjunto $S$ de a una, sin interrupciones, desde el instante 0, y puede dejar huecos. $S$ es **factible** si hay un orden (y unos instantes de inicio) en que cada tarea de $S$ termina en un instante $\le d_i$. Como en el capítulo 9, el retraso de una tarea es $\max(0, \text{fin} - d_i)$, y $L$ es el mayor retraso del orden.

## (a) Un oráculo de costo $O(n \log n)$

```
factible(S):
    fin ← 0
    para i en S ordenadas por plazo d_i creciente:     (plazo más cercano)
        fin ← fin + t_i
        si fin > d_i: devolver "no"
    devolver "sí"
```

**Lema 1.** $S$ es factible si y solo si el orden por plazo más cercano, sin huecos, termina cada tarea a tiempo.

*Demostración.*

1. (⇐) Ese orden es un orden en que todas llegan a tiempo.
2. (⇒) Sea un orden con huecos en que todas llegan a tiempo. Si se quitan los huecos (cada tarea empieza cuando termina la anterior), ninguna tarea termina más tarde, así que todas siguen a tiempo. Ese orden sin huecos tiene retraso máximo $L = 0$.
3. Por el teorema del retraso máximo del capítulo 9 (§5), el plazo más cercano minimiza el retraso máximo entre los órdenes sin huecos. Su $L$ es a lo sumo 0, y como los retrasos no son negativos, es 0: todas sus tareas llegan a tiempo. $\square$

**Costo.** Ordenar las $|S| \le n$ tareas cuesta $O(n \log n)$ y recorrerlas $O(n)$: en total $O(n \log n)$. El script compara el oráculo con probar todos los órdenes en 3 000 conjuntos al azar (de 0 a 6 tareas) y no encuentra diferencias.

## (b) Los conjuntos factibles no forman un matroide

**Sí es un sistema de independencia.** (I1): $\varnothing$ es factible. (I2): si $S$ es factible y $T \subseteq S$, se toma el orden de $S$ que llega a tiempo, se borran las tareas de $S \setminus T$ y se quitan los huecos; cada tarea de $T$ termina igual o antes, así que $T$ es factible.

**(I3) falla con tres tareas.**

| tarea | $t_i$ | $d_i$ |
|---|---|---|
| $a$ | 2 | 2 |
| $b$ | 1 | 1 |
| $c$ | 1 | 2 |

- $A = \{a\}$ es factible: $a$ termina en 2.
- $B = \{b, c\}$ es factible: $b$ termina en 1 y $c$ en 2.
- $A \cup \{b\}$ no es factible: las dos duran $3$ en total, así que la última termina en 3 o más, y los dos plazos son $\le 2$.
- $A \cup \{c\}$ no es factible por lo mismo: duran 3 en total y los plazos son 2.

Entonces $|A| = 1 < 2 = |B|$ y ninguna tarea de $B \setminus A$ agranda a $A$: (I3) falla. Los factibles son exactamente $\varnothing$, $\{a\}$, $\{b\}$, $\{c\}$ y $\{b, c\}$, como lo confirma el script recorriendo los 8 subconjuntos.

Tres es el mínimo. Con dos tareas, un par $|A| < |B|$ es $A = \varnothing$ y $|B| \ge 1$, que se extiende con cualquier tarea de $B$ por (I2), o $|A| = 1$ y $B$ el conjunto de las dos tareas, y entonces $A \cup (B \setminus A) = B$ es factible. El script tampoco encuentra fallas con dos tareas.

Lo que rompe el intercambio es que $a$ cuenta como **un** elemento pero ocupa **dos** unidades de tiempo: $A$ es más chico que $B$ en elementos, pero no en tiempo ocupado.

## (c) Los pesos del Teorema 2 hacen fallar al goloso

La demostración del Teorema 2 del capítulo 10 toma el par $A$, $B$ donde falla (I3) y pone peso $|A| + 2$ a los elementos de $A$, $|A| + 1$ a los de $B \setminus A$ y 0 al resto. Aquí $|A| = 1$:

$$w(a) = 3, \qquad w(b) = w(c) = 2.$$

**El goloso** (capítulo 10, §1) recorre de mayor a menor peso y agrega lo que deja el conjunto factible, preguntando al oráculo de (a):

1. $a$ (peso 3): $\{a\}$ es factible, se toma.
2. $b$ (peso 2): $\{a, b\}$ en orden de plazo es $b, a$; $b$ termina en 1 y $a$ en 3 $> 2$. No se toma.
3. $c$ (peso 2): $\{a, c\}$ en orden de plazo es $a, c$; $a$ termina en 2 y $c$ en 3 $> 2$. No se toma.

Devuelve $\{a\}$, de peso 3. Pero $\{b, c\}$ es factible y pesa 4: **el goloso falla**. Es la cuenta general de la demostración: el goloso toma todo $A$ antes que nada, rechaza cada elemento de $B \setminus A$ y lo demás pesa 0, así que obtiene $|A|(|A| + 2)$, mientras que $B$ pesa al menos $|B|(|A| + 1) \ge (|A| + 1)^2 > |A|(|A| + 2)$. Con $|A| = 1$: 3 contra 4.

## (d) Con duraciones iguales se recupera el matroide

**Sí.** Si $t_i = t$ para todo $i$, los conjuntos factibles son los independientes de un matroide.

**Lema 2.** Si todas las tareas duran $t$, $S$ es factible si y solo si es factible como conjunto de tareas **unitarias** con plazos $d'_i = \lfloor d_i / t \rfloor$.

*Demostración.* Por el Lema 1, en los dos problemas basta mirar órdenes sin huecos (para las unitarias, el Lema 1 con $t = 1$). En un orden sin huecos, la tarea en la posición $m$ (contando desde 1) termina en $m t$ en el problema original y en $m$ en el unitario. Como $m$ es entero,

$$m t \le d_i \iff m \le d_i / t \iff m \le \lfloor d_i / t \rfloor = d'_i.$$

Entonces un mismo orden llega a tiempo en un problema si y solo si llega a tiempo en el otro, y hay un orden que sirve en uno si y solo si lo hay en el otro. $\square$

**Teorema.** Con $t_i = t$, la familia de conjuntos factibles es un matroide.

*Demostración.* Por el Lema 2, es la familia de conjuntos factibles de las tareas unitarias con plazos $d'_i$. Las tareas con $d'_i \ge 1$ son las del capítulo 10, §8, y por su Lema 4 sus conjuntos factibles son los independientes de un matroide. Una tarea con $d'_i \le 0$ (es decir, $d_i < t$) no está en ningún conjunto factible, porque termina en $t$ o más tarde; agregar elementos que no están en ningún independiente deja la familia igual, y (I1), (I2) e (I3) se siguen cumpliendo. $\blacksquare$

Equivalentemente, por el Lema 3 del capítulo 10, $S$ es factible si y solo si $N_k(S) \le k$ para todo $k$, donde $N_k(S)$ cuenta las tareas de $S$ con $\lfloor d_i / t \rfloor \le k$. Con duraciones iguales el tiempo está partido en casillas fijas $[0, t), [t, 2t), \dots$, y cada tarea ocupa exactamente una: es el problema unitario con otra unidad de tiempo. En (b), en cambio, la tarea $a$ ocupaba dos casillas.

**Medido.** En 1 500 instancias al azar de 2 a 6 tareas, (I3) falla en 118 cuando las duraciones son distintas (de 1 a 4) y en ninguna cuando son iguales. La condición $N_k(S) \le k$ con plazos $\lfloor d_i / t \rfloor$ coincide con el oráculo en 3 000 conjuntos al azar, incluidos plazos menores que $t$.

**Conclusión.** Ordenar por plazo y comprobar que todas llegan a tiempo decide la factibilidad en $O(n \log n)$, por el teorema del retraso máximo. Con duraciones distintas los factibles no son un matroide: $a = (2, 2)$, $b = (1, 1)$, $c = (1, 2)$ rompen (I3), y con los pesos del Teorema 2, $(3, 2, 2)$, el goloso toma $\{a\}$ (peso 3) en lugar de $\{b, c\}$ (peso 4). Con duraciones iguales a $t$ el problema es el unitario con plazos $\lfloor d_i / t \rfloor$, y el matroide vuelve.

## Código

`extra 06/generate.py` implementa el oráculo, la comprobación por todos los órdenes, la familia de factibles por fuerza bruta, la búsqueda de un par donde falla (I3) y el goloso del capítulo 10. La salida está en `salida.txt`. Las pruebas al azar respaldan las demostraciones, pero no las sustituyen.

**`fig1_tres_tareas.png` (b y c).** Los diagramas de tiempo, en orden de plazo, de $B = \{b, c\}$ y de $A = \{a\}$ (factibles), y de $A \cup \{b\}$ y $A \cup \{c\}$, donde la última tarea termina en 3 y llega tarde (rojo). Arriba, los pesos del Teorema 2 y lo que eligen el goloso y el óptimo.

**`fig2_duraciones_iguales.png` (d).** La fracción de instancias al azar en las que (I3) falla: 118 de 1 500 con duraciones distintas y 0 de 1 500 con duraciones iguales.
