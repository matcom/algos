# Ejercicio 6: Tareas con duraciones: se pierde el matroide

> **Enunciado.** **[cambio de hipótesis]** (capítulos 9 y 10) En las tareas con plazos del capítulo 10, §8, todas duran 1. Ahora la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$, y un conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una a tiempo. (a) Con el teorema del retraso máximo del capítulo 9, da un oráculo de costo $O(n \log n)$ que decida si un conjunto es factible. (b) Demuestra que los conjuntos factibles ya no forman un matroide, con una instancia de tres tareas. (c) Construye con el Teorema 2 del capítulo 10 los pesos que hacen fallar al goloso en tu instancia, y comprueba que falla. (d) Si todas las tareas duran lo mismo, $t_i = t$, ¿se recupera el matroide? Demuéstralo o da un contraejemplo.

## 1. Modelo

Una máquina, que empieza en el instante 0. Un conjunto $S$ de tareas es **factible** si hay un orden de $S$ en que, atendidas una tras otra sin huecos, cada tarea $i$ termina en un instante $f_i \le d_i$. Es el modelo del capítulo 9, §2 restringido a $S$; dejar la máquina ociosa no ayuda nunca (capítulo 9, ejercicio 3). Como en el capítulo 10, §8, cada tarea tiene una penalización $w_i \ge 0$ que se paga si llega tarde, y minimizar lo que se paga es **maximizar el peso de un conjunto factible**: las factibles van primero, a tiempo, y las demás después, en cualquier orden.

Para hablar de cargas, sea
$$C_\tau(S) = \sum_{i \in S,\ d_i \le \tau} t_i,$$
el trabajo de $S$ que vence a más tardar en $\tau$. Con $t_i = 1$ es el $N_\tau(S)$ del capítulo 10.

## 2. (a) El oráculo

```
factible(S):
    ordenar S por plazo creciente (el plazo más cercano primero)
    fin ← 0
    para cada i en ese orden:
        fin ← fin + t_i
        si fin > d_i: devolver "no"
    devolver "sí"
```

**Correctitud.** El retraso máximo de un orden es $L = \max_i \max(0, f_i - d_i) \ge 0$, y un orden deja a todas a tiempo exactamente cuando $L = 0$. Entonces
$$S \text{ factible} \iff \min_{\text{órdenes de } S} L = 0 \iff L(\text{plazo más cercano}) = 0,$$
la segunda equivalencia por el teorema del capítulo 9, §5: el plazo más cercano **minimiza** el retraso máximo. El código calcula los $f_i$ de ese orden y mira si alguno pasa de su plazo.

**Costo.** Ordenar $|S| \le n$ tareas, $O(n \log n)$, más una pasada de $O(n)$: $O(n \log n)$ por consulta.

**La misma condición en forma de conteo**, que generaliza el Lema 3 del capítulo 10:
$$S \text{ es factible} \iff C_\tau(S) \le \tau \ \text{ para todo } \tau.$$
Si hay un orden a tiempo, las tareas que vencen a más tardar en $\tau$ se hacen enteras dentro de $[0, \tau]$ sin superponerse, y su duración total cabe ahí. Al revés, en el orden por plazo, la tarea en la posición $k$, con plazo $d$, termina en la suma de las duraciones de las $k$ primeras, que vencen todas a más tardar en $d$: $f \le C_d(S) \le d$. Basta mirar $\tau$ en los plazos de $S$, y la prueba compara las tres versiones (fuerza bruta sobre todos los órdenes, EDF y la condición de carga) en todos los subconjuntos de 3 000 instancias.

**Sistema de independencia.** El vacío es factible. Y si $S$ es factible y $S' \subseteq S$, el mismo orden restringido a $S'$, sin huecos, hace terminar a cada tarea de $S'$ a lo sumo cuando terminaba antes: $S'$ es factible. Lo que puede fallar es (I3).

## 3. (b) Tres tareas que rompen (I3)

| tarea | duración $t_i$ | plazo $d_i$ |
|---|---|---|
| 1 | 2 | 2 |
| 2 | 1 | 2 |
| 3 | 1 | 2 |

- $A = \{1\}$ es factible: la tarea 1 termina en 2.
- $B = \{2, 3\}$ es factible: terminan en 1 y en 2.
- $|A| = 1 < 2 = |B|$, pero $A \cup \{2\}$ y $A \cup \{3\}$ duran 3 en total y todas vencen en 2: $C_2 = 3 > 2$, la que vaya última llega tarde.

Ningún elemento de $B \setminus A$ agranda a $A$: **no es un matroide**.

**El paso del Lema 4 del capítulo 10 que se rompe.** Aquella demostración tomaba el mayor $k$ con $N_k(B) \le N_k(A)$, un $x \in B \setminus A$ con plazo mayor que $k$, y usaba que "al agregar $x$, $N_t$ sube en 1 para todo $t \ge d_x$", mientras que para $t > k$ había hueco: $N_t(A) < N_t(B)$, es decir, $N_t(A) + 1 \le N_t(B)$. Con duraciones, lo que se agrega es $t_x$, y el hueco en la carga puede ser menor que $t_x$, o directamente cero: aquí $C_2(A) = C_2(B) = 2$. **(I3) compara cantidades de tareas, y la factibilidad mide trabajo.** $B$ tiene más tareas que $A$ y la misma carga.

![Las tres tareas](Ilustraciones/ejercicio-06-tres-tareas.png)

## 4. (c) Los pesos del Teorema 2

Con $A = \{1\}$, $B = \{2, 3\}$: $a = |A| = 1$ y $c = |A \cap B| = 0$. El Teorema 2 del capítulo 10 pone peso $a + 2$ a los elementos de $A$, $a + 1$ a los de $B \setminus A$ y 0 al resto:
$$w_1 = 3, \qquad w_2 = w_3 = 2.$$

**El goloso** recorre por peso decreciente y consulta el oráculo de (a):

| paso | tarea | peso | conjunto propuesto | oráculo | conjunto |
|---|---|---|---|---|---|
| 1 | 1 | 3 | $\{1\}$ | sí (termina en 2) | $\{1\}$ |
| 2 | 2 | 2 | $\{1, 2\}$ | no ($C_2 = 3$) | $\{1\}$ |
| 3 | 3 | 2 | $\{1, 3\}$ | no ($C_2 = 3$) | $\{1\}$ |

Peso del goloso: **3**. El conjunto $\{2, 3\}$ es factible y pesa **4**. En penalizaciones: el goloso paga $2 + 2 = 4$ y el óptimo paga 3. Falla, y por lo que garantiza el teorema: $w(B) - a(a + 2) = 4 - 3 = 1 = c + 1$.

**Lo que esto dice del problema.** Si todos los plazos son iguales a $D$, por la condición de carga un conjunto es factible si y solo si $\sum_{i \in S} t_i \le D$: es **la mochila** con capacidad $D$, tamaños $t_i$ y valores $w_i$. La instancia de (b) es exactamente eso, con $D = 2$. El capítulo 19 demuestra que la mochila es NP-completa, así que con duraciones arbitrarias no se espera ningún algoritmo polinomial para este problema, goloso o no (es el *job sequencing* de la lista de Karp de 1972). La pérdida del matroide no es un accidente de esta instancia.

## 5. (d) Con duraciones iguales, el matroide vuelve

**Sí.** Supongamos $t_i = t$ para todas. En el orden por plazo, la tarea en la posición $k$ (contando desde 1) termina en $k\,t$, y llega a tiempo si y solo si
$$k\,t \le d_i \iff k \le \left\lfloor \frac{d_i}{t} \right\rfloor =: D_i,$$
porque $k$ es entero. Así que $S$ es factible con duración $t$ y plazos $d_i$ si y solo si es factible como conjunto de **tareas unitarias** con plazos $D_i$: es el mismo sistema de independencia, el de tareas unitarias del capítulo 10, §8, que el Lema 4 de ese capítulo demuestra que es un matroide. $\square$

Dos detalles de la reducción, para que el Lema 4 se aplique tal cual:

- Si $d_i < t$, entonces $D_i = 0$: la tarea no llega a tiempo nunca, sola ni acompañada. La condición del Lema 3, "$N_k(S) \le k$ para todo $k$", se lee desde $k = 0$, y $N_0(S) \le 0$ dice exactamente que $S$ no contiene ninguna de esas tareas. En el Lema 4, el $k$ elegido existe porque $N_0(A) = N_0(B) = 0$ para dos conjuntos factibles.
- Un $D_i$ mayor que $n$ se baja a $n$, como en el capítulo 10, §8.

**Por qué ahora sí funciona el paso que en (b) se rompía.** Las cargas son múltiplos de $t$: $C_\tau(S) = t \cdot N_\tau(S)$. Si $N_\tau(A) < N_\tau(B)$, el hueco en la carga es de al menos $t$, exactamente lo que agrega una tarea más. La demostración del capítulo 10 necesitaba que **lo que se agrega quepa en el hueco que se garantiza**, y con duraciones iguales una tarea mide justo una unidad de hueco.

Por el Teorema 1 del capítulo 10, el goloso con el oráculo de (a) (o con el conteo $N_k \le k$ sobre los $D_i$, en $O(n)$ por consulta) minimiza la penalización.

**Comprobado**: en 3 000 instancias al azar con duraciones iguales (incluidos plazos $d_i < t$), la familia de factibles es un matroide, coincide con la de las tareas unitarias con plazos $\lfloor d_i / t \rfloor$, y el goloso da el óptimo de la fuerza bruta. Con las mismas instancias y duraciones al azar, 48 de las 3 000 dejan de ser matroide.

## 6. Comprobación con código

`pruebas/prueba_ejercicio_06.py` (biblioteca estándar, 1 s):

| Comprobación | Resultado |
|---|---|
| (a) EDF contra todos los órdenes y contra la condición de carga | iguales en todos los subconjuntos de 3 000 instancias |
| (I1) e (I2) | se cumplen |
| (b) $t = (2, 1, 1)$, $d = (2, 2, 2)$ | (I3) falla con $A = \{1\}$, $B = \{2, 3\}$; el comprobador de axiomas dice "no matroide" |
| (b) el paso roto | $C_2(A) = C_2(B) = 2$ y $C_2(A \cup \{2\}) = 3$ |
| (c) pesos $(3, 2, 2)$ | goloso 3, óptimo 4; $w(B) - a(a+2) = 1 = c + 1$ |
| (d) duraciones iguales | matroide en 3 000 instancias, igual al de unitarias con $D_i = \lfloor d_i/t \rfloor$; goloso óptimo |
| extra: plazos iguales | factible $\iff \sum t_i \le D$ (mochila) en 500 instancias |

## 7. Resumen

| Pregunta | Respuesta |
|---|---|
| (a) | Ordenar $S$ por plazo y mirar que nadie llegue tarde: correcto porque el plazo más cercano minimiza el retraso máximo (capítulo 9, §5), y $L = 0$ si y solo si todas llegan a tiempo. $O(n \log n)$. Equivale a $C_\tau(S) \le \tau$ para todo $\tau$. |
| (b) | $t = (2, 1, 1)$, $d = (2, 2, 2)$: $A = \{1\}$, $B = \{2, 3\}$. Agregar cualquiera de $B$ a $A$ da carga 3 antes de 2. El Lema 4 se rompe porque lo que se agrega ($t_x$) no cabe en el hueco garantizado. |
| (c) | $w = (3, 2, 2)$: el goloso toma la tarea 1 (peso 3) y rechaza las otras; el óptimo $\{2, 3\}$ pesa 4. |
| (d) | Sí: con $t_i = t$, factible con plazos $d_i$ $\iff$ factible como unitarias con plazos $\lfloor d_i / t \rfloor$, que es el matroide del capítulo 10, §8. |
| La regla | El intercambio necesita que un elemento nuevo quepa en el hueco que (I3) garantiza. Con duraciones distintas el problema contiene a la mochila. |
