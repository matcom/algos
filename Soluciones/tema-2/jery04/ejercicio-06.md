# Ejercicio 6: Tareas con plazos cuando las duraciones no son unitarias

> **Enunciado:** La tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$; un conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una a tiempo. (a) Con el teorema del retraso máximo, da un oráculo de costo $O(n \log n)$. (b) Demuestra con tres tareas que los conjuntos factibles ya no forman un matroide. (c) Construye con el Teorema 2 los pesos que hacen fallar al goloso y compruébalo. (d) Si todas duran $t_i = t$, ¿se recupera el matroide?


## 1. Enunciado preciso del problema

**Qué es la entrada.** Tareas con duración $t_i$, plazo $d_i$ y penalización $w_i \ge 0$; una sola máquina que empieza en el instante 0.

**Qué es la salida.** Un conjunto factible de penalización total máxima (equivale a minimizar lo que se paga por las tareas que quedan fuera).

## 2. Observación clave

Un conjunto $S$ es factible exactamente cuando su retraso máximo óptimo es 0. Ese óptimo lo conocemos: lo alcanza el orden por plazo más cercano (capítulo 9, §5).

## 3. Procedimiento

### (a) El oráculo

```text
factible(S):
    ordenar S por plazo creciente
    reloj ← 0
    para cada i en ese orden:
        reloj ← reloj + t_i
        si reloj > d_i: devolver falso
    devolver verdadero
```

**Correctitud.** El teorema del capítulo 9 dice que este orden minimiza $L = \max_i \ell_i$. Si en él $L = 0$, es un horario donde todas llegan a tiempo. Si $L > 0$, ningún orden puede tener $L = 0$.

**Costo.** $O(n \log n)$ por ordenar más $O(n)$ por recorrer.

### (b) No es un matroide

(I1) y (I2) se cumplen: quitar tareas solo adelanta a las que quedan. Para romper (I3):

| tarea | $t_i$ | $d_i$ |
|---|---|---|
| 1 | 2 | 2 |
| 2 | 1 | 1 |
| 3 | 1 | 2 |

Sean $A = \{1\}$ y $B = \{2, 3\}$.

- $A$ es factible: la tarea 1 termina en $2 \le 2$.
- $B$ es factible: la 2 termina en $1 \le 1$ y la 3 en $2 \le 2$.
- $A \cup \{2\}$ no lo es: en orden $2, 1$ la tarea 1 termina en $3 > 2$.
- $A \cup \{3\}$ no lo es: las dos vencen en 2 y suman 3 unidades.

Con $|A| < |B|$, ningún elemento de $B$ se puede agregar a $A$. Falla (I3).

### (c) Los pesos que rompen al goloso

Con $a = |A| = 1$, el Teorema 2 asigna $a + 2 = 3$ a los elementos de $A$ y $a + 1 = 2$ a los de $B \setminus A$:

$$w_1 = 3, \qquad w_2 = w_3 = 2.$$

**Traza del goloso.** Examina la tarea 1 y la acepta. Examina la 2: $\{1, 2\}$ no es factible, la rechaza. Examina la 3: $\{1,3\}$ tampoco. Termina con $\{1\}$.

| | conjunto | peso a tiempo | penalización pagada |
|---|---|---|---|
| goloso | $\{1\}$ | 3 | 4 |
| óptimo | $\{2, 3\}$ | 4 | 3 |

El goloso falla, como predice el teorema.

### (d) Duraciones iguales: sí hay matroide

Sea $t_i = t$ para todas. En el orden por plazo creciente, la tarea en la posición $k$ termina en $kt$, y

$$kt \le d \iff k \le \left\lfloor \frac{d}{t} \right\rfloor.$$

Defino $d'_i = \lfloor d_i / t \rfloor$. Entonces $S$ es factible con duraciones $t$ y plazos $d_i$ si y solo si $S$ es factible con duraciones 1 y plazos $d'_i$: la condición que comprueba el oráculo es la misma posición por posición.

Los conjuntos factibles de tareas unitarias forman un matroide (capítulo 10, Lema 4). Las dos familias son idénticas, así que la original también es un matroide.

Queda un caso de borde: si $d_i < t$, entonces $d'_i = 0$ y la tarea no entra en ningún conjunto factible. Un elemento así no afecta a los axiomas, porque nunca pertenece a $A$ ni a $B$. Para las demás vale el Lema 4. $\square$

Por el Teorema 1, con duraciones iguales el goloso por penalización es óptimo para todo $w \ge 0$.

## Interpretación

La demostración del Lema 4 usa que al agregar una tarea cada conteo $N_t$ sube a lo sumo en 1. Con duraciones distintas, una tarea puede ocupar el lugar de dos, y el intercambio deja de estar garantizado. El oráculo sigue siendo barato y exacto; lo que se pierde es la estructura que hacía correcto al goloso. Tener un buen oráculo no basta.
