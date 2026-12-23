# Ejercicio 5 — Detección de ciclos con dos punteros (algoritmo de Floyd)

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★ · usa la conferencia 3*

## Enunciado

> Detección de ciclos en una lista enlazada con dos punteros que avanzan a velocidades 1 y 2 (algoritmo de Floyd). Demuestra que se encuentran si y solo si hay un ciclo, con un invariante, y que termina, con un potencial. Da el costo. (C3)

(Transcrito de la página 4 de `resumen.pdf`, leída como imagen a 220 ppp y recortada alrededor del ejercicio para no perder ningún símbolo.)

## Respuesta

| Qué se pide | Respuesta |
|---|---|
| **Algoritmo** | tortuga $t$ (1 nodo por vuelta) y liebre $h$ (2 nodos por vuelta); se declara ciclo cuando $t$ y $h$ son **el mismo nodo** (identidad, no igualdad de valores); se declara "sin ciclo" cuando la liebre se sale de la lista |
| **Invariante** | tras $k$ vueltas, $t = w_k$ y $h = w_{2k}$, donde $w_0, w_1, \dots$ es el recorrido desde la cabeza, y no hubo encuentro en las vueltas anteriores |
| **Se encuentran ⇔ hay ciclo** | con $\mu$ nodos de cola y un ciclo de $\lambda$ nodos se encuentran **exactamente** en la vuelta $k^* = \lambda \cdot \max(1, \lceil \mu/\lambda \rceil)$, en el nodo $\mu + ((-\mu) \bmod \lambda)$; sin ciclo nunca |
| **Potencial** | con ciclo, $\Phi = k^* - k$ (baja 1 por vuelta, hasta 0); sin ciclo, $\Phi = n - 2k$ (baja 2 por vuelta) |
| **Costo** | sin ciclo: $\lfloor n/2 \rfloor$ vueltas y $3\lfloor n/2 \rfloor + (n \bmod 2)$ desreferencias. Con ciclo: $k^*$ vueltas y exactamente $3k^*$ desreferencias, con $k^* \le n$ (igualdad solo en la lista circular). **Tiempo $\Theta(n)$, memoria $O(1)$** |
| **Cota mínima** | cualquier algoritmo necesita $\ge n$ desreferencias en el peor caso de las listas sin ciclo de $n$ nodos; Floyd usa $\approx 1{,}5n$ en esas listas |

Qué añade este documento a la respuesta mínima:

1. **Una caracterización exacta**, no solo "se encuentran": cuándo (vuelta $k^*$) y dónde (el nodo del ciclo a distancia $(-\mu) \bmod \lambda$ de la entrada). Se demuestra con un lema sobre la forma de $\rho$ de la lista, y la simulación lo confirma en las 861 estructuras de hasta 40 nodos.
2. **El costo exacto en desreferencias** del puntero `sig`, que es la operación del modelo, medido con un contador dentro del propio nodo.
3. **Una demostración que no usa que la velocidad sea exactamente 2** (sección 7): vale para cualquier par de velocidades $a < b$. Se verifica con la simulación.
4. **Dos errores clásicos con puntos ciegos**: comparar *valores* en vez de *nodos* (solo se ve con valores repetidos), y no mirar el siguiente de la liebre (solo se rompe con listas sin ciclo de largo impar).

Todo el código, las figuras y las pruebas están en esta carpeta.

---

## 0. Especificación y modelo

**Entrada.** Una lista enlazada con un número finito de nodos. Cada nodo tiene un puntero `sig` que apunta a otro nodo o es `None`. La cabeza puede ser `None` (lista vacía). **La lista puede tener ciclos** (un nodo puede ser el `sig` de uno que está más adelante).

**Recorrido.** $w_0 = $ cabeza, $w_{i+1} = \text{sig}(w_i)$, mientras no sea `None`. El recorrido es o **finito** (llega a `None`) o **infinito**.

**Definición.** La lista *tiene un ciclo* si su recorrido desde la cabeza es infinito.

**Postcondición.** `floyd(cabeza)` devuelve `True` si y solo si la lista tiene un ciclo.

**Modelo y costo.** Los nodos solo se pueden seguir (`sig`) y comparar por identidad (`is`). El costo cuenta **desreferencias de `sig`**: cada `x.sig` suma 1 (en el código, la propiedad `sig` de `Nodo` incrementa un contador). Es el modelo de punteros, análogo al modelo de comparaciones de la conferencia 5.

---

## 1. La forma de la lista: el lema de $\rho$

Sea $n$ el número de nodos que se alcanzan desde la cabeza.

**Lema 1 (forma de $\rho$).** Si el recorrido es infinito, existen únicos $\mu \ge 0$ y $\lambda \ge 1$ tales que $w_0, \dots, w_{\mu+\lambda-1}$ son nodos distintos y $w_{i+\lambda} = w_i$ para todo $i \ge \mu$. Además, para $a \ne b$:

$$w_a = w_b \;\iff\; a \ge \mu,\ b \ge \mu \ \text{ y }\ \lambda \mid (a - b).$$

Si el recorrido es finito, los nodos $w_0, \dots, w_{n-1}$ son todos distintos y $w_a = w_b \iff a = b$.

*Demostración.* **Finito:** si $w_a = w_b$ con $a < b$, por determinismo $w_{b+s} = w_{a+s}$ para todo $s$ y el recorrido sería infinito, contradicción. **Infinito:** hay un número finito de nodos, así que por el palomar algún nodo se repite. Sea $j$ el menor índice con $w_j = w_i$ para algún $i < j$; entonces $w_0, \dots, w_{j-1}$ son distintos (por minimalidad de $j$). Pongo $\mu = i$ y $\lambda = j - i$. Por determinismo $w_{j+s} = w_{i+s}$ para todo $s \ge 0$, es decir $w_{x+\lambda} = w_x$ para $x \ge \mu$. Para la equivalencia: ($\Leftarrow$) es la periodicidad. ($\Rightarrow$) Sea $w_a = w_b$ con $a < b$. Si $a \ge \mu$, reduzco ambos módulo $\lambda$ al intervalo $[\mu, \mu + \lambda)$, que tiene $\lambda$ nodos distintos: los restos deben coincidir, luego $\lambda \mid (b - a)$. Si $a < \mu$, reduzco $b$ a $b' \in [\mu, \mu+\lambda)$ con $w_{b'} = w_b = w_a$; como $w_0..w_{\mu+\lambda-1}$ son distintos, $b' = a$, pero $b' \ge \mu > a$: contradicción. $\blacksquare$

Con $\mu$ nodos de **cola** y $\lambda$ nodos de **ciclo**, $n = \mu + \lambda$. La lista circular es el caso $\mu = 0$. La figura 1 muestra $\mu = 3$, $\lambda = 5$.

(Las pruebas verifican este lema por fuerza bruta: para toda estructura de hasta 12 nodos y todos los pares $(i, j)$ con $i, j < 60$, y que `recorrido(mu, lam, i)` coincide con seguir los punteros de la lista construida.)

---

## 2. El algoritmo y su invariante

```python
def floyd(cabeza):
    t = h = cabeza
    k = 0
    while True:
        if h is None:    return False          # la liebre se salió
        h1 = h.sig                              # desreferencia 1
        if h1 is None:   return False          # ... o está en el último nodo
        h = h1.sig                              # desreferencia 2  (la liebre avanza 2)
        t = t.sig                               # desreferencia 3  (la tortuga avanza 1)
        k += 1
        if t is h:       return True            # identidad de nodos, NO igualdad de valores
```

### 2.1 Invariante

Después de $k$ vueltas completas sin haber devuelto todavía:

$$\boxed{\; I(k):\quad t = w_k \;\;\wedge\;\; h = w_{2k} \;\;\wedge\;\; \forall j \in [1, k]:\ w_j \ne w_{2j} \;}$$

$I(k)$ describe la configuración **en la cabeza del `while`, después de $k$ vueltas completas que no devolvieron nada**; "$h = w_{2k}$" incluye el caso $h = \texttt{None}$ cuando el recorrido tiene menos de $2k + 1$ nodos. En palabras: la tortuga está $k$ nodos adelante de la cabeza, la liebre $2k$, y en ninguna de las vueltas hechas estuvieron en el mismo nodo.

### 2.2 Demostración (los tres pasos de la conferencia 3)

**Inicialización** ($k = 0$). $t = h = $ cabeza $= w_0 = w_{2\cdot0}$; el cuantificador sobre $j \in [1, 0]$ es vacío ✓.

**Mantenimiento.** Supongamos $I(k)$ y que la vuelta se ejecuta, o sea $h \ne$ `None` y $h1 = \text{sig}(h) \ne$ `None`. Entonces $h = w_{2k}$, $h1 = w_{2k+1}$ y la nueva $h = \text{sig}(h1) = w_{2k+2}$ (o `None`). La tortuga pasa a $\text{sig}(w_k) = w_{k+1}$ (existe, porque $w_{2k+1}$ existe y $k + 1 \le 2k + 1$). Con $k' = k + 1$ queda $t = w_{k'}$ y $h = w_{2k'}$. Si la vuelta devuelve `True` (porque `t is h`), el algoritmo sale: ver la conclusión. Si no, es porque $t \ne h$, es decir $w_{k'} \ne w_{2k'}$ (cuando $h$ es `None` no hay nada que comparar), y eso extiende el cuantificador de $j \in [1, k]$ a $j \in [1, k']$: vale $I(k')$ ✓.

**Conclusión** (las dos salidas):

- **Sale con `False`** en la cabeza del `while` porque $h = $ `None` o $h1 = $ `None`: por $I(k)$, $w_{2k}$ o $w_{2k+1}$ no existe, así que el recorrido es **finito**: no hay ciclo ✓.
- **Sale con `True`** en la vuelta $k \ge 1$: $t$ es $h$, o sea $w_k = w_{2k}$ con $k \ne 2k$. Por el lema 1, en una lista sin ciclo todos los $w_i$ son distintos, así que esto solo puede pasar si **hay ciclo** ✓. $\blacksquare$

Esto es la **correctitud parcial**: *si* el algoritmo termina, la respuesta es correcta. La terminación (sección 4) y que no se queda sin detectar un ciclo (sección 3) completan la correctitud total.

### 2.3 El invariante, ejecutado

`gancho_invariante(mu, lam)` se llama en cada vuelta de `floyd` y comprueba $t = w_k$, $h = w_{2k}$, que `t is h` es verdad exactamente cuando $w_k = w_{2k}$ con $k \ge 1$, y que después del encuentro el algoritmo no sigue. Las pruebas lo corren en:

- las **120 estructuras** $(\mu, \lambda)$ con $\mu + \lambda \le 14$, con y sin ciclo y la lista vacía incluida;
- 300 estructuras grandes al azar ($\mu, \lambda < 200$);
- y comprueban que el verificador **atrapa** un algoritmo con liebre a velocidad 3, y otro que declara el encuentro en la configuración inicial.

---

## 3. Se encuentran si y solo si hay ciclo

**Teorema 1.** `floyd` devuelve `True` si y solo si la lista tiene un ciclo. Cuando lo tiene (con $\mu$ y $\lambda$ del lema 1), devuelve `True` en la vuelta

$$\boxed{\;k^* = \lambda \cdot \max\!\big(1,\ \lceil \mu / \lambda \rceil\big)\;}$$

con $t = h = $ el nodo del ciclo a distancia $(-\mu) \bmod \lambda$ de la entrada (el nodo número $\mu + ((-\mu) \bmod \lambda)$ en el orden del recorrido).

*Demostración.*

**($\Leftarrow$, con ciclo devuelve `True`).** Con ciclo, el recorrido es infinito: $h$ y $h1$ nunca son `None` y el algoritmo nunca sale con `False`. Por $I(k)$, en la vuelta $k \ge 1$ compara $w_k$ con $w_{2k}$. Por el lema 1,

$$w_k = w_{2k} \iff k \ge \mu \ \text{y}\ \lambda \mid (2k - k) = k .$$

El menor $k \ge 1$ que cumple las dos condiciones es el menor múltiplo de $\lambda$ que es $\ge \max(\mu, 1)$: es $k^* = \lambda \cdot \max(1, \lceil \mu/\lambda \rceil)$. Antes de $k^*$ ninguna vuelta tiene encuentro, y en $k^*$ sí: devuelve `True`. El nodo es $w_{k^*}$, y como $k^* \ge \mu$ está en el ciclo, en la posición $\mu + ((k^* - \mu) \bmod \lambda) = \mu + ((-\mu) \bmod \lambda)$.

**($\Rightarrow$, si devuelve `True`, hay ciclo).** Es la conclusión del invariante (sección 2.2).

**Sin ciclo devuelve `False`.** Con $n$ nodos, la liebre se sale después de $\lfloor n/2 \rfloor$ vueltas (sección 4) y por la conclusión del invariante devuelve `False`. $\blacksquare$

**Por qué $k^*$ es lo que es: intuición de persecución.** Mientras $k < \mu$, la tortuga todavía está en la cola; cuando $k \ge \mu$ ya está en el ciclo, y la liebre (que entró antes) va por delante de ella dentro del ciclo. La liebre avanza 2 y la tortuga 1: **se acerca 1 nodo por vuelta**. Dentro del ciclo, la liebre está *detrás* de la tortuga a $(-k) \bmod \lambda$ pasos; cuando eso llega a 0, están en el mismo nodo.

![Forma de ρ con la tortuga y la liebre](ej05_fig1_rho.png)

*Figura 1. $\mu = 3$, $\lambda = 5$. T = tortuga (círculo azul), H = liebre (cuadrado naranja). Se encuentran en la vuelta $k^* = 5\cdot\lceil 3/5 \rceil = 5$, en el nodo 5, que está a distancia $(-3) \bmod 5 = 2$ de la entrada (nodo 3). Las posiciones salen de $w_k$ y $w_{2k}$: por ejemplo $w_6 = 3 + (3 \bmod 5) = 6$ y $w_8 = 3 + (5 \bmod 5) = 3$.*

**Verificación.** Ocho estructuras corriendo el algoritmo de verdad (`python3 ej05_floyd.py`; el programa hace `assert` de cada fila contra las fórmulas):

| $\mu$ | $\lambda$ | $n$ | $k^*$ medido | nodo del encuentro | desreferencias |
|---|---|---|---|---|---|
| 0 | 1 | 1 | 1 | 0 | 3 |
| 0 | 5 | 5 | 5 | 0 | 15 |
| 1 | 4 | 5 | 4 | 4 | 12 |
| 3 | 5 | 8 | 5 | 5 | 15 |
| 5 | 3 | 8 | 6 | 6 | 18 |
| 8 | 4 | 12 | 8 | 8 | 24 |
| 7 | 7 | 14 | 7 | 7 | 21 |
| 2 | 9 | 11 | 9 | 9 | 27 |

Las pruebas lo comprueban sin excepción en **todas las 861 estructuras** con $\mu + \lambda \le 40$ (tanto el valor de `ciclo` como el oráculo de nodos visitados), la vuelta del encuentro $k^*$, el nodo del encuentro, y que esa vuelta es *la primera* con $w_k = w_{2k}$ (calculada por fuerza bruta sobre `recorrido` para estructuras de hasta 25 nodos). Además, 400 estructuras grandes al azar ($\mu, \lambda < 2000$).

![k* como función de μ](ej05_fig2_encuentro.png)

*Figura 2. Izquierda: la vuelta del encuentro es un escalón: el menor múltiplo de $\lambda$ que es $\ge \mu$ (puntos = simulación; punteada = $n = \mu + \lambda$). Derecha: $k^*/n$ para todas las estructuras con $\mu \le 30$ y $\lambda \le 30$. Vale exactamente 1 solo con $\mu = 0$; con cola larga y ciclo corto se acerca a 1 sin llegar ($k^* \ge \mu$ pero $k^* \le n - 1$).*

---

## 4. Terminación: dos potenciales

El ciclo `while` termina porque hay una cantidad entera $\ge 0$ que baja en cada vuelta (conferencia 3, sección 1).

**Sin ciclo.** $\Phi_k = n - 2k$: la liebre está en la posición $2k$ y quedan $n - 2k$ nodos desde ella (contándola). Baja exactamente 2 por vuelta. La vuelta $k+1$ solo se ejecuta si existen $w_{2k}$ y $w_{2k+1}$, es decir $n - 2k \ge 2$; al terminar, $\Phi \in \{0, 1\}$. El ciclo se ejecuta $\lfloor n/2 \rfloor$ veces.

**Con ciclo.** $\Phi_k = k^* - k$. Baja exactamente 1 por vuelta, es $\ge 0$ mientras no se pasa de $k^*$, y llega a 0 en el encuentro (la vuelta que devuelve `True`). El teorema 1 garantiza que ninguna vuelta anterior termina.

**Los dos pasos de $\Phi$ con ciclo** (que son la intuición de persecución):

$$\Phi_k \;=\; \underbrace{(\mu - k)^+}_{\text{falta para que la tortuga entre al ciclo}} \;+\; \underbrace{\big((-\max(k, \mu)) \bmod \lambda\big)}_{\text{lo que falta para que la liebre la alcance}}$$

(válido para todo $k \ge 0$ si $\mu \ge 1$, y para $k \ge 1$ si $\mu = 0$: en $k = 0$ las dos están en el mismo nodo, pero eso no cuenta como encuentro, y por eso la lista circular da $k^* = \lambda$ y no 0). La primera fase baja 1 por vuelta hasta que la tortuga llega a la entrada; la segunda también, hasta que se juntan.

**Cota del número de vueltas.** $k^* = \lambda\lceil\mu/\lambda\rceil < \mu + \lambda$ si $\mu \ge 1$, y $k^* = \lambda = n$ si $\mu = 0$. O sea $k^* \le n$, con igualdad **solo** en la lista circular, y $k^* \le n - 1$ en cualquier otro caso (figura 2, derecha).

Las pruebas verifican: que la secuencia de $\Phi$ con ciclo es exactamente $k^*, k^* - 1, \dots, 1, 0$ en las estructuras de hasta 30 nodos; que sin ciclo baja 2 por vuelta y toda vuelta ejecutada empezó con $\Phi \ge 2$; la descomposición en las dos fases; y la cota $k^* \le n$ con igualdad sii $\mu = 0$.

---

## 5. El costo

### 5.1 Desreferencias exactas

Cada vuelta hace **3 desreferencias**: `h.sig`, `h1.sig` y `t.sig` (la liebre avanza 2 y la tortuga 1), una comparación de identidad y dos pruebas de `None`.

| caso | vueltas | desreferencias |
|---|---|---|
| con ciclo ($\mu$, $\lambda$) | $k^* = \lambda\max(1,\lceil\mu/\lambda\rceil)$ | $\mathbf{3k^*}$ |
| sin ciclo, $n$ par | $n/2$ | $3n/2$ |
| sin ciclo, $n$ impar | $(n-1)/2$ | $3(n-1)/2 + 1$ (la última lectura es `h.sig` $=$ `None`) |

En una sola fórmula, sin ciclo: $3\lfloor n/2 \rfloor + (n \bmod 2)$. Con $n = 0, 1, 2, \dots, 8$ la simulación da $0, 1, 3, 4, 6, 7, 9, 10, 12$ (y $0, 0, 1, 1, 2, 2, 3, 3, 4$ vueltas).

**Peor caso con $n$ nodos.** Es la **lista circular** ($\mu = 0$): $3n$ desreferencias. Cualquier lista con cola cuesta a lo sumo $3(n-1)$, y se alcanza (con $\mu = n - 1$ y $\lambda = 1$). Las listas sin ciclo cuestan $\approx 1{,}5n$. Las pruebas comprueban las tres afirmaciones para todo $n \le 40$ y todas las formas $(\mu, \lambda)$ con ese $n$.

![Costo exacto y memoria](ej05_fig3_costo.png)

*Figura 3. Izquierda: desreferencias medidas contra $n$. Derecha: memoria extra del algoritmo contra la solución con conjunto de visitados.*

### 5.2 Tiempo y memoria

**Tiempo $\Theta(n)$**: entre $\approx 1{,}5n$ y $3n$ desreferencias según el caso. **Memoria extra $O(1)$**: dos punteros ($t$, $h$), uno temporal ($h1$) y un contador. Contra el algoritmo "recordar los nodos visitados" (que da el mismo tiempo pero memoria $\Theta(n)$):

| algoritmo | tiempo | memoria extra |
|---|---|---|
| conjunto de nodos visitados (el oráculo de las pruebas) | $\Theta(n)$ | $\Theta(n)$ |
| Floyd (tortuga y liebre) | $\Theta(n)$ | $\boldsymbol{O(1)}$ |

Una prueba mide la memoria con `tracemalloc` sobre una lista de 20 000 nodos: Floyd pica por debajo de 3000 bytes (las variables locales y el diccionario del resultado) y el oráculo por encima de 100 000, más de 50 veces más.

### 5.3 ¿Se puede hacer mejor? (cota mínima)

En el modelo de punteros, lo único que se puede hacer con un nodo es seguir su `sig` y compararlo por identidad con otros. Un puntero a $w_i$ solo se obtiene desreferenciando $w_{i-1}$.

**Teorema 2.** Todo algoritmo correcto hace al menos $n$ desreferencias en el peor caso de las listas sin ciclo de $n$ nodos.

*Demostración (adversario).* Supongamos que un algoritmo hace menos de $n$ desreferencias sobre la lista sin ciclo $L_1 = v_0 \to v_1 \to \dots \to v_{n-1} \to$ `None`. Como $v_i$ se alcanza solo después de $i$ desreferencias, nunca llegó a leer `v_{n-1}.sig`. Considero $L_2$, la **lista circular** con los mismos nodos y `v_{n-1}.sig = v_0`. Las dos listas son **indistinguibles** para ese algoritmo: todas las desreferencias que hizo dieron los mismos nodos (distintos entre sí), y todas las comparaciones de identidad dieron lo mismo. Responde igual en las dos y se equivoca en una. $\blacksquare$

Floyd hace $\approx 1{,}5n$ en las listas sin ciclo: a factor $1{,}5$ de la cota. En el peor caso general (la lista circular) hace $3n$, a factor 3. (No trato de achicar esa constante; el ejercicio pide el costo, no un algoritmo óptimo.)

---

## 6. Dos errores plausibles y qué ven las pruebas

Como en todos los ejercicios del tema: *una batería que no prueba la entrada que la demostración nombra pasa en verde sobre un algoritmo incorrecto.*

### Error 1: comparar valores en vez de nodos

```python
if h is not None and t.valor == h.valor:     # en lugar de  t is h
    return True
```

Da **falsos positivos** en listas sin ciclo con valores repetidos. La primera comparación es entre $w_1$ y $w_2$, así que el contraejemplo mínimo es una lista de **3 nodos** con $v_1 = v_2$: $[0, 1, 1]$ (la lista $[7, 5, 7]$, con $v_0 = v_2$, **no** lo rompe: $w_0$ nunca se compara con $w_2$). Ninguna lista de largo $\le 2$ lo rompe, porque la liebre se sale antes de comparar.

**Conteo exhaustivo.** Listas *sin ciclo* de $n$ nodos con valores en $\{0, 1\}$ en las que da "hay ciclo" (las pruebas lo verifican):

| $n$ | 0, 1, 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| fallan | 0 | 4 de 8 | 8 de 16 | 24 de 32 | 48 de 64 | 112 de 128 | 224 de 256 |

Con $n = 8$ falla el 87,5 %. **Y el punto ciego**: con valores *todos distintos*, `t.valor == h.valor` equivale a `t is h` y el error es invisible. En listas de 20 nodos sin ciclo, con valores tomados al azar de $\{0, \dots, k-1\}$:

| $k$ (valores distintos del generador) | 1 | 2 | 3 | 5 | 10 | 30 | 100 | $10^3$ | $10^6$ | todos distintos |
|---|---|---|---|---|---|---|---|---|---|---|
| % de listas con falso positivo | 100 | 99,9 | 97,5 | 85,2 | 60,0 | 26,9 | 8,2 | 1,0 | **0** | **0** |

Y sobre las listas *con* ciclo la variante da `True` siempre, que es la respuesta correcta (nunca sale con `False`; con repetidos puede declarar el encuentro antes de tiempo, pero la respuesta es la misma; una prueba lo verifica con 1000 estructuras al azar). Una batería con valores tomados de un rango grande o directamente el índice del nodo, que es lo que más gente escribe, pasa en verde.

### Error 2: no mirar el siguiente de la liebre

```python
while h is not None:
    h = h.sig.sig        # AttributeError si h.sig es None
    t = t.sig
    if t is h: return True
```

Funciona mientras la liebre caiga justo en `None`. Con una lista **sin ciclo de largo impar** la liebre queda en el último nodo y `h.sig.sig` pide el `sig` de `None`. Se rompe **exactamente** con $n$ impar (probado para $n = 0, \dots, 51$), y con las listas con ciclo nunca. Una batería de listas de largo par, o solo con listas con ciclo, pasa en verde.

![Qué ven las pruebas](ej05_fig4_errores.png)

*Figura 4. Izquierda: el error de comparar valores desaparece al aumentar el rango de valores del generador. Derecha: el error de no chequear el siguiente de la liebre aparece exactamente en las listas sin ciclo de largo impar.*

**Cómo atrapa esto la demostración.** El invariante dice "$t = w_k$ y $h = w_{2k}$ y $w_j \ne w_{2j}$": habla de **nodos**, no de valores; y la conclusión del invariante enumera las dos salidas de `False`: "$w_{2k}$ **o** $w_{2k+1}$ no existe". La segunda disyunción es la que el error 2 omite. Leer el invariante es leer la lista de casos que hay que probar (conferencia 3, sección 5): valores repetidos, y largo impar.

---

## 7. ¿Por qué 1 y 2? (una generalización)

La demostración del teorema 1 usa solo que la ecuación $k \equiv 2k \pmod\lambda$, con $k \ge \mu$, tiene solución. Si la tortuga avanza $a$ nodos por vuelta y la liebre $b > a$:

$$\text{se encuentran en la vuelta } k^*_{a,b} = \min\{\,k \ge 1 : a k \ge \mu \ \text{ y }\ \lambda \mid (b - a)k \,\},$$

que siempre existe (cualquier múltiplo grande de $\lambda$ sirve). **El algoritmo funciona con cualquier par de velocidades**; lo que cambia es el costo. El algoritmo solo compara al final de cada vuelta, y por eso no importa que una liebre rápida "se salte" a la tortuga en el medio de una vuelta: igual se encuentran después en alguna vuelta completa.

Ejemplo: con $\mu = 0$ y $\lambda = 6$ (ciclo de 6 nodos), la velocidad $(1, 2)$ se encuentra en la vuelta 6 y la $(1, 3)$ en la vuelta 3 (porque $2k \equiv 0 \pmod 6$ ya para $k = 3$). Las pruebas verifican, para $1 \le a < b \le 5$ y todas las estructuras de hasta 12 nodos, que **la fórmula $k^*_{a,b}$ es exacta**, y que sin ciclo siempre responde `False` (en una prueba aparte, para $1 \le a < b \le 6$ y todas las estructuras de hasta 14 nodos).

(Las velocidades 1 y 2 son las que dan una persecución "continua": la liebre se acerca exactamente 1 nodo por vuelta y nunca se salta a la tortuga. Es la idea que hace fácil de entender el algoritmo, pero no es lo que lo hace correcto.)

---

## 8. Casos de prueba

`ej05_test.py` tiene **38 pruebas** (`python3 -m unittest ej05_test -v`, unos 1,2 segundos, solo librería estándar). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestEstructura` | 4 | la lista construida tiene la forma de $\rho$; el oráculo de visitados; `recorrido` coincide con seguir los punteros; **lema 1** por fuerza bruta (toda estructura de hasta 12 nodos, $i, j < 60$) |
| `TestInvariante` | 4 | el invariante en cada vuelta de las 120 estructuras de hasta 14 nodos; en 300 estructuras grandes; el verificador atrapa una liebre de velocidad 3; atrapa declarar el encuentro en $k = 0$ |
| `TestCorrectitud` | 7 | **se encuentran ⇔ hay ciclo** en las 861 estructuras de hasta 40 nodos, contra el oráculo; 400 estructuras grandes al azar; $k^*$ exacto; $k^*$ es la *primera* vuelta con $w_k = w_{2k}$; el nodo del encuentro; sin ciclo nunca hay falso positivo; ejemplos a mano |
| `TestTerminacion` | 5 | $\Phi = k^* - k$ baja exactamente 1 y llega a 0; la descomposición en dos fases; $\Phi = n - 2k$ baja 2 y toda vuelta empieza con $\Phi \ge 2$; $k^* \le n$ con igualdad sii $\mu = 0$; ninguna estructura de hasta 60 nodos hace más de $n$ vueltas |
| `TestCosto` | 6 | desreferencias exactas sin ciclo y con ciclo; peor caso con $n$ nodos es $3n$ (circular) y con cola $3(n-1)$; sin ciclo entre $n$ y $1{,}5n$; caminar hasta el final cuesta $n$; memoria con `tracemalloc` |
| `TestErrores` | 8 | comparar por valor es indistinguible del correcto con valores distintos; con ciclo siempre dice `True`; conteo exhaustivo $\{0,1\}$ de largo $\le 8$; contraejemplo mínimo; la tasa de detección cae al subir el rango de valores; "sin chequeo" se rompe exactamente con largo impar; nunca con ciclo; una batería de largo par o con ciclo no lo ve |
| `TestVelocidades` | 4 | con $(1, 2)$ coincide con Floyd; se encuentran ⇔ hay ciclo para cualquier par con $1 \le a < b \le 6$; $k^*_{a,b}$ exacto; $(1, 3)$ se encuentra antes que $(1, 2)$ en un ciclo de 6 |

Dos comprobaciones fallaron al escribirlas, por **errores míos y no del código**: elegí mal el contraejemplo mínimo del error 1 (puse $[7, 5, 7]$ con $v_0 = v_2$, que no lo rompe, porque la primera comparación es entre $w_1$ y $w_2$; el correcto es $[0, 1, 1]$), y el verificador del invariante no contemplaba la lista vacía ($t = $ `None`). Es lo mismo que enseña el ejercicio: la primera comparación del algoritmo es entre $w_1$ y $w_2$, no entre $w_0$ y $w_2$.

---

## 9. Qué se lleva de este ejercicio

1. **El invariante habla de nodos y de posiciones**, no de valores: $t = w_k$, $h = w_{2k}$. Con él, "devuelve `True`" implica $w_k = w_{2k}$ con $k \ne 2k$, y eso solo ocurre si el recorrido se repite (hay ciclo).
2. **Se encuentran exactamente en la vuelta $k^* = \lambda\max(1,\lceil\mu/\lambda\rceil)$**, y el potencial $k^* - k$ (o $n - 2k$ sin ciclo) da la terminación y la cuenta de vueltas.
3. **El costo es exacto:** $3k^*$ desreferencias con ciclo y $3\lfloor n/2 \rfloor + (n \bmod 2)$ sin él; tiempo $\Theta(n)$ y memoria $O(1)$ (el conjunto de visitados da memoria $\Theta(n)$). Ninguna solución baja de $n$ desreferencias en las listas sin ciclo.
4. **La velocidad 2 no es esencial para la correctitud**; lo es la forma de la ecuación $(b - a)k \equiv 0 \pmod\lambda$.
5. **Cada error tiene su punto ciego**: valores repetidos (comparar valores) y largo impar (siguiente de la liebre).

---

## Archivos de esta carpeta

| archivo | contenido |
|---|---|
| `ejercicio-05.md` | este documento |
| `ej05_floyd.py` | `Nodo` (con contador de desreferencias), `construir(mu, lam)`, `floyd` con gancho de invariante, `gancho_invariante`, el oráculo de visitados, las fórmulas ($k^*$, nodo, costos, potenciales), las variantes incorrectas y la generalización a velocidades. `python3 ej05_floyd.py` imprime las tablas de las secciones 3 y 5 |
| `ej05_test.py` | las 38 pruebas. `python3 -m unittest ej05_test -v` |
| `ej05_figuras.py` | genera las cuatro figuras (`python3 ej05_figuras.py`; necesita `matplotlib` y `numpy`) |
| `ej05_fig1_rho.png` | figura 1: la forma de $\rho$ con tortuga y liebre vuelta a vuelta |
| `ej05_fig2_encuentro.png` | figura 2: $k^*$ como función de $\mu$, y mapa de $k^*/n$ |
| `ej05_fig3_costo.png` | figura 3: desreferencias y memoria |
| `ej05_fig4_errores.png` | figura 4: qué ven las pruebas |
