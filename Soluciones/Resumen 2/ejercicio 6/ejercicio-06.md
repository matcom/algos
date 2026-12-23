# Ejercicio 6 · Tareas con duraciones: cuándo el matroide se rompe

**[cambio de hipótesis]** · capítulos 9 (§5) y 10 (§3, §6, §8) · Resumen de la Parte II

> En las tareas con plazos del capítulo 10, §8, todas duran 1. Ahora la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$, y un conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una a tiempo.
> (a) Con el teorema del retraso máximo del capítulo 9, da un oráculo de costo $O(n \log n)$ que decida si un conjunto es factible.
> (b) Demuestra que los conjuntos factibles ya no forman un matroide, con una instancia de tres tareas.
> (c) Construye con el Teorema 2 del capítulo 10 los pesos que hacen fallar al goloso en tu instancia, y comprueba que falla.
> (d) Si todas las tareas duran lo mismo, $t_i = t$, ¿se recupera el matroide? Demuéstralo o da un contraejemplo.

Todo lo que se afirma abajo está ejecutado: el código está en [`ejercicio_06.py`](ejercicio_06.py), las figuras las dibuja [`ejercicio_06_figuras.py`](ejercicio_06_figuras.py) y los 26 casos de prueba están en [`test_ejercicio_06.py`](test_ejercicio_06.py). La §7 dice qué prueba respalda cada cifra.

## Respuestas

| parte | respuesta |
|---|---|
| (a) | Se ordena $S$ por plazo creciente y se simula: $S$ es factible si y solo si nadie termina tarde. Es correcto porque ese orden minimiza el retraso máximo $L$ (capítulo 9), y $S$ es factible exactamente cuando el mínimo de $L$ vale 0. Costo: una ordenación y una pasada, $O(n \log n)$. |
| (b) | $t = (2, 1, 1)$, $d = (2, 2, 2)$. Con $A = \{1\}$ y $B = \{2, 3\}$ ambos son factibles, $\lvert A \rvert < \lvert B \rvert$, pero ni $A \cup \{2\}$ ni $A \cup \{3\}$ lo son: **(I3) falla**. Tres tareas es el mínimo posible. |
| (c) | $a = 1$, $b = 2$, $c = 0$ dan los pesos $w = (3, 2, 2)$. El goloso toma $\{1\}$ con peso 3 y el óptimo es $\{2, 3\}$ con peso 4. Falla con cualquier desempate. |
| (d) | **Sí**, se recupera. Con $t_i = t$ la tarea en la posición $p$ termina en $pt$, así que cabe si y solo si $p \le \lfloor d_i / t \rfloor$: es el caso unitario con plazos $d'_i = \lfloor d_i/t \rfloor$, y se repite la demostración del Lema 4 (admitiendo plazos 0). |

---

## 0. El modelo, y qué cambia respecto del capítulo 10

En el capítulo 10, §8, cada tarea ocupa una casilla y el conjunto $S$ es factible si $N_\tau(S) \le \tau$ para todo $\tau$ (hay a lo sumo $\tau$ tareas de plazo $\le \tau$). Ahora la tarea $i$ **ocupa $t_i$ unidades de tiempo**. Dos observaciones de notación:

- "Una tras otra" desde el instante 0 y sin huecos es exactamente el modelo del capítulo 9: las tareas en un orden dado terminan en $f_i = $ (suma de las duraciones hasta $i$), el retraso es $\ell_i = \max(0, f_i - d_i)$ y $L = \max_i \ell_i$. Una tarea llega a tiempo si y solo si $\ell_i = 0$.
- Una tarea con $t_i > d_i$ no cabe ni sola. Es un *lazo* del sistema: no está en ningún conjunto factible. Eso no es un problema: la definición de matroide no lo prohíbe.

Para aplicar el Teorema 2 hay que saber que lo que se estudia es un **sistema de independencia**, es decir, que cumple (I1) y (I2). Esto se mantiene con duraciones:

- **(I1)** El conjunto vacío es factible (no hay nada que terminar tarde).
- **(I2)** Si $S$ es factible y $A \subseteq S$, se hacen las tareas de $A$ en el orden que tenían en un horario factible de $S$. Quitar tareas solo adelanta a las que quedan, así que cada una termina no más tarde que antes.

(`test_siempre_sistema_de_independencia` lo verifica en 600 instancias de hasta 7 tareas.) Lo que se rompe es **(I3)**, el intercambio, y la §2 muestra dónde.

## 1. (a) El oráculo

**Teorema (capítulo 9).** Atender las tareas por plazo creciente minimiza el retraso máximo $L$ entre todos los órdenes.

**Consecuencia.** $S$ es factible $\iff$ existe un orden con $L = 0$ $\iff$ el mínimo de $L$ vale 0 $\iff$ el orden por plazo tiene $L = 0$. La segunda equivalencia es la definición (todos llegan a tiempo); la tercera es el teorema, porque el orden por plazo alcanza el mínimo.

```python
def oraculo(S, t, d):                       # costo O(n log n)
    orden = sorted(S, key=lambda i: d[i])   # el plazo más cercano primero
    fin = 0
    for i in orden:
        fin += t[i]
        if fin > d[i]:                       # alguien termina tarde: L > 0
            return False
    return True
```

El costo es el de ordenar $\lvert S \rvert \le n$ tareas más una pasada de $O(n)$: $O(n \log n)$. Si las tareas ya vienen ordenadas por plazo una vez para todo el problema, cada consulta se reduce a filtrar y recorrer, $O(n)$, y el goloso completo cuesta $O(n \log n + n \cdot n) = O(n^2)$ en lugar de $O(n^2 \log n)$. Los empates de plazo no importan (Lema 1 del capítulo 9): cualquier desempate da el mismo $L$.

**Traza.** Con $t = (4, 2, 3, 1)$ y $d = (9, 3, 7, 10)$, el orden por plazo es $2, 3, 1, 4$:

| posición | tarea | dura | termina | plazo | ¿a tiempo? |
|---:|---:|---:|---:|---:|:---:|
| 1 | 2 | 2 | 2 | 3 | sí |
| 2 | 3 | 3 | 5 | 7 | sí |
| 3 | 1 | 4 | 9 | 9 | sí |
| 4 | 4 | 1 | 10 | 10 | sí |

$L = 0$: el conjunto es factible, y justo (las dos últimas terminan en su plazo exacto). Si se aprieta el plazo de la tarea 4 a $d_4 = 9$, el orden por plazo ($2, 3, 1, 4$ o $2, 3, 4, 1$, que empatan) da terminaciones $2, 5, 9, 10$ o $2, 5, 6, 10$, y en los dos casos $L = 1$. Como el teorema asegura que ninguno de los 24 órdenes es mejor, el conjunto no es factible. (Se comprueba mirando los 24: el mínimo es 1.)

**Una forma equivalente, que generaliza el Lema 3.** Sea $D_\tau(S) = \sum_{i \in S,\ d_i \le \tau} t_i$ la duración total de las tareas que vencen a más tardar en $\tau$. Entonces

$$S \text{ factible} \iff D_\tau(S) \le \tau \quad \text{para todo } \tau.$$

($\Rightarrow$) En un horario factible, esas tareas terminan antes de $\tau$ y no se solapan, así que ocupan $D_\tau(S)$ unidades dentro de $[0, \tau]$. ($\Leftarrow$) En el orden por plazo, la tarea en la posición $p$, con plazo $\delta$, termina en la suma de las duraciones de las $p$ primeras, todas con plazo $\le \delta$: termina en $\le D_\delta(S) \le \delta$. Con $t_i = 1$ es el $N_\tau(S) \le \tau$ del capítulo 10.

**¿Se puede acortar la comprobación?** No con atajos. Mirar solo el último plazo ($\sum t_i \le \max d_i$) deja pasar conjuntos infactibles; ordenar por duración en lugar de plazo falla con la tarea corta de plazo 100 y la larga de plazo 10 (el contraejemplo del capítulo 9, §3). Las dos variantes se plantaron como errores en la §7 y las pruebas las detectan.

## 2. (b) El matroide se rompe

### 2.1 La instancia

$$t = (2, 1, 1), \qquad d = (2, 2, 2).$$

Los ocho subconjuntos, con el oráculo (todas las tareas vencen en 2, así que se trata de que la suma de duraciones sea $\le 2$):

| conjunto | duración total | ¿factible? |
|---|---:|:---:|
| $\varnothing$ | 0 | sí |
| $\{1\}$ | 2 | sí |
| $\{2\}$, $\{3\}$ | 1 | sí |
| $\{2, 3\}$ | 2 | sí |
| $\{1, 2\}$, $\{1, 3\}$ | 3 | **no** |
| $\{1, 2, 3\}$ | 4 | **no** |

![Los cuatro conjuntos que importan, en el tiempo](ejercicio-06-fig-horarios.png)

*Figura 1. $A = \{1\}$ y $B = \{2, 3\}$ llenan el intervalo $[0, 2]$ exactamente. Agregar a $A$ cualquier tarea de $B$ obliga a terminar en 3 y pasa del plazo (zona rayada).*

### 2.2 (I3) falla

Tomo $A = \{1\}$ y $B = \{2, 3\}$. Ambos son factibles y $\lvert A \rvert = 1 < 2 = \lvert B \rvert$. Los únicos elementos de $B \setminus A$ son 2 y 3, y

$$A \cup \{2\} = \{1, 2\} \notin \mathcal I, \qquad A \cup \{3\} = \{1, 3\} \notin \mathcal I.$$

No hay $e \in B \setminus A$ con $A \cup \{e\} \in \mathcal I$: **(I3) no se cumple y la familia no es un matroide.** $\square$

![Los ocho subconjuntos](ejercicio-06-fig-conjuntos.png)

*Figura 2. Verde: factible; rojo: no. Las aristas son "agregar una tarea". Desde $A$ las dos aristas hacia arriba (rojas, discontinuas) salen del conjunto factible; $B$ queda del otro lado.*

**Consecuencia útil.** $\{1\}$ es un independiente maximal (no se le puede agregar nada) y $\{2, 3\}$ también, pero tienen distinto tamaño. En un matroide todas las bases tienen el mismo tamaño; aquí hay una base de tamaño 1 y otra de tamaño 2. (Esto es el ejercicio 3 del capítulo 10; arriba se probó (I3) directamente, que es la definición, sin apoyarse en él.)

### 2.3 Por qué falla: (I3) cuenta tareas y el plazo gasta tiempo

$\lvert B \rvert > \lvert A \rvert$ dice que $B$ tiene *más tareas*, pero la tarea 1 dura 2 y llena ella sola lo que ocupan las dos tareas de $B$: $D_2(A) = 2 = D_2(B)$. $B$ no tiene "más espacio" que $A$ para ceder. En el caso unitario las dos medidas coinciden (cada tarea gasta 1), y por eso el Lema 4 funciona.

**Dónde se rompe la demostración del Lema 4.** La demostración elige $k$ como el mayor valor con $N_k(B) \le N_k(A)$ y una tarea $x \in B \setminus A$ con plazo $> k$; luego usa que agregar $x$ sube cada $N_\tau$ en 1 y que $N_\tau(A) < N_\tau(B)$ deja *un hueco entero* para eso. Aplicada a esta instancia da $k = 1$ y $x \in \{2, 3\}$, y con tareas unitarias $A \cup \{x\}$ sí cabría ($N_2 = 2 \le 2$). Pero con duraciones, agregar $x$ sube $D_\tau$ en $t_x$ y el hueco $D_\tau(B) - D_\tau(A)$ no tiene por qué ser $\ge t_x$: aquí es $0$ (`test_b_el_paso_del_lema_4_que_se_rompe`).

### 2.4 Tres tareas es el mínimo

Con una o dos tareas **siempre** es matroide. Una violación de (I3) necesita $\lvert A \rvert < \lvert B \rvert$. Si $A = \varnothing$, cualquier $e \in B$ sirve, porque $\{e\} \subseteq B$ es factible por (I2). Si $\lvert A \rvert = 1$ y $\lvert B \rvert = 2$ con solo dos tareas en total, $B$ es todo el universo y para $e \in B \setminus A$ se tiene $A \cup \{e\} = B \in \mathcal I$. Así que la violación necesita $\lvert A \cup B \rvert \ge 3$. (`test_b_tres_es_el_minimo` lo comprueba por barrido para $t \in \{1..6\}$, $d \in \{1..8\}$.)

### 2.5 Con plazo común es la mochila

Si todas las tareas vencen en $D$, "factible" es $\sum t_i \le D$: la **mochila**. La instancia de arriba es una mochila de capacidad 2 con objetos de peso $(2, 1, 1)$. Que el matroide falle aquí no es una rareza del problema con plazos: es lo mismo que le pasa al goloso en la mochila de siempre.

### 2.6 ¿Es raro?

No. Se enumeraron **todas** las instancias de hasta 5 tareas con $t \in \{1, 2, 3\}$ y $d \in \{1, \dots, 6\}$ (como multiconjuntos de pares $(t, d)$, porque ser matroide no depende del orden de las tareas): 33 648 instancias. De las 32 265 con duraciones distintas, **11 017 (34,1 %)** no son matroide. Siempre son sistemas de independencia (0 excepciones).

| $n$ | duraciones iguales | duraciones distintas |
|---:|---:|---:|
| 1 | 0 de 18 | (no hay) |
| 2 | 0 de 63 | 0 de 108 |
| 3 | 0 de 168 | **36 de 972** (3,7 %) |
| 4 | 0 de 378 | **1 015 de 5 607** (18,1 %) |
| 5 | 0 de 756 | **9 966 de 25 578** (39,0 %) |

La primera aparece con $n = 3$ (por ejemplo $t = (1, 1, 2)$, $d = (1, 2, 2)$, con $A = \{3\}$, $B = \{1, 2\}$), y la columna de duraciones iguales se queda en cero. Esa columna es la (d).

![Fracción de instancias que no son matroide](ejercicio-06-fig-barrido.png)

*Figura 3. Fracción de instancias que no son matroide, por número de tareas, con duraciones iguales (verde, siempre 0) y distintas (rojo).*

## 3. (c) Los pesos del Teorema 2

**Teorema 2 (capítulo 10, §6).** Si $(E, \mathcal I)$ no es matroide, existen $A, B \in \mathcal I$ con $\lvert A \rvert < \lvert B \rvert$ y sin extensión de $A$ dentro de $B$. Con $a = \lvert A \rvert$, los pesos $w = a + 2$ en $A$, $w = a + 1$ en $B \setminus A$ y $w = 0$ fuera hacen que el goloso no encuentre el óptimo. Se aplica a mi instancia con $a = 1$, $b = 2$, $c = \lvert A \cap B \rvert = 0$:

$$w_1 = 1 + 2 = 3, \qquad w_2 = w_3 = 1 + 1 = 2.$$

**El goloso, paso a paso.** Se recorren las tareas de mayor a menor peso y se agrega la que deja el conjunto factible:

| paso | tarea | peso | candidato | ¿factible? | conjunto |
|---:|---:|---:|---|:---:|---|
| 1 | 1 | 3 | $\{1\}$ | sí | $\{1\}$ |
| 2 | 2 | 2 | $\{1, 2\}$ | no ($D_2 = 3 > 2$) | $\{1\}$ |
| 3 | 3 | 2 | $\{1, 3\}$ | no | $\{1\}$ |

El goloso devuelve $\{1\}$ con peso **3**.

**El óptimo.** Los cinco conjuntos factibles pesan $\varnothing$: 0; $\{1\}$: 3; $\{2\}$: 2; $\{3\}$: 2; $\{2, 3\}$: **4**. El óptimo es $\{2, 3\}$ con peso 4: el goloso se queda en el 75 %. La cuenta del teorema lo anticipa:

$$w(B) - a(a + 2) = 4 - 3 = 1 \;\ge\; c + 1 = 1,$$

se cumple con igualdad: es la brecha mínima que garantiza el teorema.

**En el lenguaje de las tareas.** Si los pesos son *penalizaciones* por terminar tarde, el goloso conserva la tarea 1 a tiempo y deja tarde a las otras dos: paga $2 + 2 = 4$. Lo mejor es hacer primero las dos cortas y dejar la 1 al final: paga $3$.

**No depende del desempate.** El goloso falla con cada uno de los $3! = 6$ órdenes de prioridad para los empates de peso (`test_c_falla_con_todos_los_desempates`). Es lo que cuenta: el Teorema 2 no usa desempates, y no debería hacerlo.

**La versión rota, para ver por qué importa el $+2$ contra el $+1$.** Con pesos iguales $(1, 1, 1)$ el goloso falla si los empates favorecen a la tarea 1 (toma $\{1\}$, peso 1, óptimo 2) y **acierta** si favorecen a las cortas (toma $\{2, 3\}$, peso 2). Un contraejemplo que depende del desempate no es un contraejemplo.

**Comprobado en todas las instancias pequeñas.** Para cada una de las 1 051 instancias con $n \le 4$ que no son matroide (de las enumeradas arriba), se toma el primer par $(A, B)$ que viola (I3) y se prueba el goloso contra **todos** los $n!$ desempates:

| pesos | falla con todos los desempates | falla con alguno |
|---|---:|---:|
| Teorema 2 | **1 051 de 1 051** | 1 051 |
| rotos (el mismo peso en $A$ y $B$) | 0 | 1 051 |

Con los pesos rotos siempre existe un desempate que salva al goloso; con los del teorema, nunca (`test_c_teorema2_en_todas_las_instancias_pequenas`).

## 4. (d) Duraciones iguales

**Respuesta: sí, se recupera el matroide.**

**Idea.** Si todas duran $t$, en un horario sin huecos la tarea que va en la posición $p$ termina exactamente en $pt$. Entonces no importa *qué* tareas se hagan sino *cuántas* antes de cada plazo: se cuentan casillas de largo $t$.

### 4.1 Reducción al caso unitario

Sea $S$ un conjunto y pongamos sus tareas por plazo creciente. La del lugar $p$ termina en $pt$ y llega a tiempo si y solo si

$$pt \le d_i \iff p \le \frac{d_i}{t} \iff p \le \left\lfloor \frac{d_i}{t} \right\rfloor =: d'_i,$$

donde el último paso usa que $p$ es entero. Es decir: **$S$ es factible con duraciones $t$ y plazos $d_i$ si y solo si lo es el problema unitario con plazos $d'_i = \lfloor d_i / t \rfloor$**, que cuentan cuántas casillas completas caben antes del plazo.

![Casillas](ejercicio-06-fig-casillas.png)

*Figura 4. Con $t = 3$: las casillas completas (verde) que caben antes de cada plazo son $d'$; lo que sobra (rayado) no alcanza para una tarea. El plazo 7 da $d' = 2$, no 3: la tercera tarea terminaría en 9. Por eso es piso y no techo.*

Los plazos $d'_i$ pueden valer 0 (cuando $d_i < t$): esa tarea es un lazo. En el unitario, la condición de factibilidad es

$$N'_\tau(S) \le \tau \quad \text{para todo } \tau \ge 0, \qquad N'_\tau(S) = \#\{i \in S : d'_i \le \tau\}.$$

Se justifica igual que la forma de la §1: ($\Rightarrow$) las tareas con $d' \le \tau$ son las primeras $N$ en el orden por plazo, y la última de ellas está en la posición $N \le d' \le \tau$; ($\Leftarrow$) la de la posición $p$ y plazo $\delta$ tiene $p$ tareas de plazo $\le \delta$ por delante, y $p \le N'_\delta \le \delta$. Para $\tau = 0$ la condición dice $N'_0(S) = 0$: ninguna tarea de plazo 0.

(`test_d_reduccion_a_casillas` verifica la equivalencia en todos los subconjuntos de 1 500 instancias; `test_d_piso_y_no_techo` fija el caso del dibujo.)

### 4.2 Es un matroide

**(I1)** y **(I2)** ya se vieron en la §0. **(I3).** Sean $A, B$ factibles con $\lvert A \rvert < \lvert B \rvert$ y sea $M = \max_{i \in A \cup B} d'_i$. Como $A$ y $B$ son factibles, $N'_0(A) = N'_0(B) = 0$, y para $\tau \ge M$ vale $N'_\tau(A) = \lvert A \rvert < \lvert B \rvert = N'_\tau(B)$.

1. Sea $k$ el **mayor** $\tau \in \{0, \dots, M\}$ con $N'_\tau(B) \le N'_\tau(A)$. Existe (sirve $\tau = 0$) y $k < M$. Para todo $\tau$ con $k < \tau \le M$ se tiene $N'_\tau(A) < N'_\tau(B)$.
2. En $k$ hay $\lvert B \rvert - N'_k(B)$ tareas de $B$ con plazo $> k$ y $\lvert A \rvert - N'_k(A)$ de $A$. Como $N'_k(B) \le N'_k(A)$ y $\lvert B \rvert > \lvert A \rvert$, hay **más** tareas de $B$ con plazo $> k$ que de $A$. Entonces alguna $x \in B \setminus A$ tiene $d'_x > k$.
3. Veamos que $A \cup \{x\}$ es factible, es decir $N'_\tau(A \cup \{x\}) \le \tau$ para todo $\tau$:
   - Si $\tau \le k$: $d'_x > k \ge \tau$, así que $x$ no cuenta, y $N'_\tau(A \cup \{x\}) = N'_\tau(A) \le \tau$.
   - Si $k < \tau \le M$: $N'_\tau(A) < N'_\tau(B)$, es decir $N'_\tau(A) + 1 \le N'_\tau(B) \le \tau$, y agregar $x$ suma a lo más 1.
   - Si $\tau > M$: $N'_\tau(A \cup \{x\}) = \lvert A \rvert + 1 \le \lvert B \rvert = N'_M(B) \le M < \tau$.

Con $x \in B \setminus A$ y $A \cup \{x\} \in \mathcal I$, vale (I3). **Con $t_i = t$ la familia es un matroide.** $\square$

La demostración **se ejecuta**: para todos los pares $A, B$ de factibles con $\lvert A \rvert < \lvert B \rvert$ en 400 instancias al azar, el $k$ y la $x$ de arriba cumplen $x \in B \setminus A$, $d'_x > k$ y $A \cup \{x\}$ factible con las duraciones reales (`test_d_la_demostracion_se_ejecuta`). Y en el barrido exhaustivo de la §2.6, la columna de duraciones iguales tiene **cero** excepciones en 1 383 instancias.

### 4.3 Lo que esto dice del paso que se rompía

El paso 2 compara *cantidades* de tareas (por eso necesita $\lvert B \rvert > \lvert A \rvert$) y el 3 usa que agregar una tarea consume *exactamente una unidad* de hueco. Con duraciones iguales las dos cosas son una sola: consumir tiempo es consumir casillas. Con $t = 1$ es el Lema 4 del capítulo 10 tal cual (`test_d_t_igual_a_1_es_el_lema_3_del_capitulo_10`); con $t > 1$ es el mismo lema, con los plazos comprimidos.

### 4.4 La igualdad no es necesaria

Es suficiente, no necesaria: con $t = (1, 2, 3)$ y $d = (6, 6, 6)$ las duraciones son distintas, pero todo subconjunto cabe (total 6 $\le$ 6), así que $\mathcal I$ es el conjunto de todos los subconjuntos, que es matroide (`test_d_igualdad_no_es_necesaria`). Tampoco sobrevive "casi iguales": $t = (1, 1, 2)$ ya falla (§2.6). La pregunta del ejercicio era si la hipótesis *alcanza*, y alcanza.

## 5. ¿Y ahora qué? Programación dinámica

Cuando el matroide falla, el goloso deja de ser correcto, pero el oráculo de (a) sigue ordenando el problema: un conjunto es factible si y solo si lo es **en el orden por plazo**. Eso permite una programación dinámica exacta que recorre las tareas por plazo creciente y guarda el mejor peso para cada tiempo total ocupado:

```python
def mejor_peso_dp(t, d, w):
    mejor = {0: 0}                                  # tiempo ocupado -> mejor peso
    for i in sorted(range(len(t)), key=lambda i: d[i]):
        nuevo = dict(mejor)
        for ocupado, valor in mejor.items():
            f = ocupado + t[i]                      # si agrego i, termina en f
            if f <= d[i] and nuevo.get(f, -1) < valor + w[i]:
                nuevo[f] = valor + w[i]
        mejor = nuevo
    return max(mejor.values())
```

Los estados son tiempos totales $\le \max_i d_i$, así que cuesta $O(n \cdot \min(\sum t_i, \max_i d_i))$, **pseudopolinomial** (como la mochila, que es el caso de plazo común). En la instancia de (b) con los pesos de (c) devuelve 4, el óptimo. Coincide con la fuerza bruta en 600 instancias al azar de hasta 7 tareas (`test_c_dp_es_exacta`).

## 6. Las hipótesis y lo que rompe cada una

| hipótesis | entrada que la rompe | qué pasa | prueba |
|---|---|---|---|
| El oráculo ordena por **plazo** | ordenar por duración | tarea corta de plazo 100 y larga de plazo 10: dice "no" siendo factible | `test_a_ordenar_por_duracion_no_sirve` |
| El oráculo mira **todas** las desigualdades | mirar solo $\sum t \le \max d$ | acepta conjuntos infactibles | el segundo error plantado de la §7 |
| Duraciones iguales | $t = (2, 1, 1)$ | (I3) falla: más tareas no es más tiempo | `test_b_I3_falla` |
| Plazo en **piso** | techo en lugar de piso | $d = 7$, $t = 3$ aceptaría 3 tareas, que terminan en 9 | `test_d_piso_y_no_techo` |
| Pesos $a + 2$ contra $a + 1$ | el mismo peso en $A$ y en $B$ | el goloso acierta con un desempate favorable | `test_c_pesos_rotos_dependen_del_desempate` |
| (I3) mira $B \setminus A$ | mirar todo $B$ | $e \in A \cap B$ da $A \cup \{e\} = A$ factible y esconde la violación | el quinto error plantado de la §7 |

## 7. Casos de prueba y cómo correrlos

```
python ejercicio_06.py            # el informe con todas las cuentas de arriba
python ejercicio_06_figuras.py    # regenera las cuatro figuras
python test_ejercicio_06.py       # 26 pruebas, sin dependencias (unos 8 s)
pytest test_ejercicio_06.py       # las mismas, con pytest
```

| parte | pruebas | qué respaldan |
|---|---|---|
| (a) | `test_a_traza_del_oraculo`, `test_a_oraculo_contra_la_definicion`, `test_a_demanda_equivale`, `test_a_casos_borde`, `test_a_los_empates_de_plazo_no_importan`, `test_a_ordenar_por_duracion_no_sirve`, `test_a_costo_n_log_n_en_la_practica` | la traza; el oráculo contra "existe un orden" (todos los subconjuntos de 700 instancias); la forma $D_\tau \le \tau$; el vacío y las tareas solas; los empates; una consulta con 200 000 tareas |
| sistema | `test_siempre_sistema_de_independencia` | (I1) e (I2) siempre |
| (b) | `test_b_la_familia`, `test_b_I3_falla`, `test_b_por_que_falla`, `test_b_con_duraciones_unitarias_la_misma_d_es_matroide`, `test_b_tres_es_el_minimo`, `test_b_el_paso_del_lema_4_que_se_rompe` | los 5 conjuntos factibles; la violación única; $D_2(A) = D_2(B)$; el control con $t = 1$; tres tareas es el mínimo; el paso del Lema 4 que falla |
| (c) | `test_c_pesos_y_goloso`, `test_c_falla_con_todos_los_desempates`, `test_c_pesos_rotos_dependen_del_desempate`, `test_c_en_penalizaciones`, `test_c_dp_es_exacta`, `test_c_teorema2_en_todas_las_instancias_pequenas` | los pesos $(3, 2, 2)$, el goloso, los 6 desempates, la versión rota, penalizaciones 4 contra 3, la DP, las 1 051 instancias |
| (d) | `test_d_reduccion_a_casillas`, `test_d_matroide_exhaustivo`, `test_d_la_demostracion_se_ejecuta`, `test_d_t_igual_a_1_es_el_lema_3_del_capitulo_10`, `test_d_igualdad_no_es_necesaria`, `test_d_piso_y_no_techo` | la reducción; los conteos exactos de la tabla de la §2.6; la demostración ejecutada; el caso $t = 1$; la suficiencia no necesaria; piso |

**¿Las pruebas detectan errores?** Cada uno de estos cinco errores se plantó en una copia del código y se contó cuántas pruebas fallan:

| error plantado | pruebas que fallan |
|---|---:|
| el oráculo ordena por duración en lugar de plazo | 10 de 26 |
| el oráculo solo mira $\sum t \le \max d$ | 5 de 26 |
| la reducción usa techo en lugar de piso | 3 de 26 |
| los pesos del Teorema 2 usan $a + 1$ en $A$ (en vez de $a + 2$) | 3 de 26 |
| (I3) mira todo $B$ en vez de $B \setminus A$ | 2 de 26 |

Los cinco se atrapan.

<details>
<summary>Salida de <code>python ejercicio_06.py</code></summary>

```
== (a) Un ejemplo de traza del oráculo: t = (4, 2, 3, 1), d = (9, 3, 7, 10) ==
orden por plazo: [2, 3, 1, 4]  terminan en [2, 5, 9, 10]  plazos [3, 7, 9, 10]  L = 0  factible: True

== (b) La instancia de tres tareas: t = (2, 1, 1), d = (2, 2, 2) ==
conjuntos factibles: ∅, {1}, {2}, {3}, {2, 3}
no factibles:        {1, 2}, {1, 3}, {1, 2, 3}
bases (maximales):   {1}, {2, 3}
(I1), (I2): True   matroide: False
(I3) falla con A = {1}, B = {2, 3}
duración total por plazo 2:  D_2(A) = 2  D_2(B) = 2

== (c) Los pesos del Teorema 2 y el goloso ==
pesos: [3, 2, 2]
goloso toma {1} peso 3 ; óptimo 4 con {2, 3}
pesos rotos (1, 1, 1), empates por índice creciente: goloso toma {1} peso 1; óptimo 2
pesos rotos (1, 1, 1), empates por índice decreciente: goloso toma {2, 3} peso 2; óptimo 2
pesos del Teorema 2 (3, 2, 2), empates por índice creciente: goloso toma {1} peso 3
pesos del Teorema 2 (3, 2, 2), empates por índice decreciente: goloso toma {1} peso 3
DP: 4

== Barrido: instancias de a lo sumo 5 tareas, t en {1,2,3}, d en {1..6} ==
 n  duraciones  instancias  no matroides  no son sistema
 1     iguales          18             0               0
 2   distintas         108             0               0
 2     iguales          63             0               0
 3   distintas         972            36               0
 3     iguales         168             0               0
 4   distintas        5607          1015               0
 4     iguales         378             0               0
 5   distintas       25578          9966               0
 5     iguales         756             0               0
primera instancia que no es matroide con n = 3 : t = [1, 1, 2] d = [1, 2, 2]
primera instancia que no es matroide con n = 4 : t = [1, 1, 1, 2] d = [1, 1, 2, 2]
primera instancia que no es matroide con n = 5 : t = [1, 1, 1, 1, 2] d = [1, 1, 1, 2, 2]
Teorema 2 contra todos los desempates (n <= 4):
  no_matroides         1051
  t2_falla_siempre     1051
  t2_falla_alguna      1051
  rotos_falla_siempre  0
  rotos_falla_alguna   1051
  rotos_nunca          0
```

</details>

<details>
<summary>Salida de <code>python test_ejercicio_06.py</code></summary>

```
ok    test_a_casos_borde
ok    test_a_costo_n_log_n_en_la_practica
ok    test_a_demanda_equivale
ok    test_a_los_empates_de_plazo_no_importan
ok    test_a_oraculo_contra_la_definicion
ok    test_a_ordenar_por_duracion_no_sirve
ok    test_a_traza_del_oraculo
ok    test_b_I3_falla
ok    test_b_con_duraciones_unitarias_la_misma_d_es_matroide
ok    test_b_el_paso_del_lema_4_que_se_rompe
ok    test_b_la_familia
ok    test_b_por_que_falla
ok    test_b_tres_es_el_minimo
ok    test_c_dp_es_exacta
ok    test_c_en_penalizaciones
ok    test_c_falla_con_todos_los_desempates
ok    test_c_pesos_rotos_dependen_del_desempate
ok    test_c_pesos_y_goloso
ok    test_c_teorema2_en_todas_las_instancias_pequenas
ok    test_d_igualdad_no_es_necesaria
ok    test_d_la_demostracion_se_ejecuta
ok    test_d_matroide_exhaustivo
ok    test_d_piso_y_no_techo
ok    test_d_reduccion_a_casillas
ok    test_d_t_igual_a_1_es_el_lema_3_del_capitulo_10
ok    test_siempre_sistema_de_independencia

26 de 26 pruebas pasan
```

</details>

## 8. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-06.md` | este documento |
| `ejercicio_06.py` | el oráculo, la familia factible, (I1) a (I3), el goloso, los pesos del Teorema 2, la reducción, la DP, los barridos |
| `test_ejercicio_06.py` | los 26 casos de prueba |
| `ejercicio_06_figuras.py` | genera las figuras |
| `ejercicio-06-fig-horarios.png` | Figura 1 |
| `ejercicio-06-fig-conjuntos.png` | Figura 2 |
| `ejercicio-06-fig-barrido.png` | Figura 3 |
| `ejercicio-06-fig-casillas.png` | Figura 4 |
