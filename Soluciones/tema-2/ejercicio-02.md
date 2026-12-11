# Ejercicio 02: dos golosos para el árbol binario de búsqueda óptimo

Conferencias 9 (golosos) y 12 (programación dinámica). Implementación: `ejercicio-02.py`, que contiene las comprobaciones numéricas citadas aquí y genera las figuras (`python3 ejercicio-02.py`).

---

## 1. Enunciado

Para el árbol binario de búsqueda óptimo de la conferencia 12, §2, se proponen dos golosos que eligen la raíz y siguen por recursión en cada lado:

- **(i)** la clave más buscada;
- **(ii)** la clave que deja más liviano el más pesado de sus dos subárboles.

**(a)** Para cada regla, encontrar frecuencias distintas entre sí, y sin empates en la regla (ii), con las que no se obtiene el óptimo, y calcular los dos costos con la recurrencia de la §2.

**(b)** Intentar para la regla (i) un argumento de intercambio como el de la conferencia 9, §5: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso no se puede escribir?

---

## 2. Idea

**El problema.** Hay $n$ claves ordenadas $1 < 2 < \dots < n$, y la clave $k$ se busca $f_k$ veces. Buscar una clave a profundidad $p$ cuesta $p + 1$ comparaciones (la raíz tiene profundidad 0). Se quiere el árbol binario de búsqueda (ABB) que minimice $\sum_k f_k (p_k + 1)$.

**La solución exacta** es la DP de la conferencia 12. Sea $c(i, j)$ el costo mínimo de un árbol con las claves $i+1, \dots, j$ y $w(i, j) = f_{i+1} + \dots + f_j$:
$$c(i, i) = 0, \qquad c(i, j) = w(i, j) + \min_{i < k \le j} \bigl( c(i, k-1) + c(k, j) \bigr).$$
Prueba **todas** las raíces posibles y cuesta $\Theta(n^3)$.

**Por qué tientan los golosos.** La conferencia 9 enseña a decidir una vez y no volver atrás. Aquí lo natural sería decidir solo la raíz y dejar que la recursión se ocupe del resto. Hay dos criterios intuitivos:

- **(i)** La raíz es la clave más barata de alcanzar (1 comparación), así que debería ir ahí la que más se busca.
- **(ii)** Cada comparación en la raíz elimina uno de los dos lados, y conviene que el lado más pesado sea lo más liviano posible. Es la idea del "buen árbol equilibrado", pero equilibrado por *peso* y no por cantidad de claves.

**Qué se pide.** Es un ejercicio de tipo "entrada que rompe": hay que encontrar instancias donde cada regla falla, y entender por qué la técnica que funcionó en la conferencia 9 (intercambio) no sirve aquí. La conferencia 9 deja claro que un ejemplo que falla no necesita demostración, mientras que un goloso correcto sí.

---

## 3. Algoritmos

### 3.1 El oráculo

El código implementa la DP de la conferencia 12 (`abb_optimo`) y, como segundo oráculo, enumera **todos** los ABB con las claves dadas (`arboles`, el número de Catalan: 429 para 7 claves) calculando el costo por definición (`costo`). Contrastados en 140 instancias aleatorias de hasta 7 claves, coinciden siempre.

### 3.2 Los golosos

```
goloso(i, j, regla):                     # claves i+1 .. j
    si i = j: devolver árbol vacío
    k ← raíz según la regla:
        (i)  k = argmax f_k                      (i < k ≤ j)
        (ii) k = argmin max( w(i, k-1), w(k, j) )
    devolver  k( goloso(i, k-1), goloso(k, j) )
```

Para calcular el **costo** de lo que construye un goloso, se usa la recurrencia de la §2 **sin el mínimo**:
$$c_g(i, j) = w(i, j) + c_g(i, k-1) + c_g(k, j), \qquad k = \text{raíz elegida por la regla}.$$
Es la misma cuenta, solo que en lugar de probar todas las raíces se usa la que dicta la regla. El código comprueba que esta cuenta coincide con el costo calculado por profundidades.

La regla (ii) se aplica sobre pesos (sumas de frecuencias), que se obtienen en $O(1)$ con sumas de prefijo: $w(i, j) = \text{pre}[j] - \text{pre}[i]$.

---

## 4. Apartado (a): las dos reglas fallan

### 4.1 Regla (i) con $f = (2, 3, 4)$

Las frecuencias son distintas entre sí, de modo que la regla (i) no tiene empates. La clave más buscada es la 3 ($f = 4$).

**Goloso.** Raíz 3. A la izquierda quedan las claves $\{1, 2\}$ con frecuencias $(2, 3)$; la más buscada es la 2, que es la raíz de ese subárbol, y la 1 queda como su hijo izquierdo. Árbol: $3(2(1, \cdot), \cdot)$.
$$c_g(0, 3) = w(0,3) + c_g(0,2) + c_g(3,3) = 9 + c_g(0,2) + 0.$$
$$c_g(0, 2) = w(0, 2) + c_g(0, 1) + c_g(2, 2) = 5 + 2 + 0 = 7 \;\Rightarrow\; c_g(0, 3) = 9 + 7 = \mathbf{16}.$$

**Óptimo (DP).** Tabla de $c(i, j)$:

| $c(i,j)$ | $j = 1$ | $j = 2$ | $j = 3$ |
|---|---|---|---|
| $i = 0$ | 2 | 7 | **15** |
| $i = 1$ | | 3 | 10 |
| $i = 2$ | | | 4 |

En $c(0, 3)$ las raíces dan: $k = 1$: $c(1,3) = 10$; $k = 2$: $c(0,1) + c(2,3) = 2 + 4 = 6$; $k = 3$: $c(0,2) = 7$. El mínimo es 6, con raíz 2: $c(0,3) = 9 + 6 = \mathbf{15}$, árbol $2(1, 3)$.

La enumeración completa de los 5 árboles lo confirma:

| Árbol | Costo |
|---|---|
| $2(1, 3)$ | **15** |
| $3(2(1,\cdot),\cdot)$ (el goloso) | 16 |
| $3(1(\cdot,2),\cdot)$ | 17 |
| $1(\cdot,3(2,\cdot))$ | 19 |
| $1(\cdot,2(\cdot,3))$ | 20 |

![Regla (i)](ejercicio-02-fig1.png)

**Qué pasó.** Subir la clave 3 a la raíz ahorra una comparación por cada búsqueda de 3 (cuatro unidades), pero obliga a bajar un nivel a **todo** lo que queda a su izquierda (las claves 1 y 2, con peso $2 + 3 = 5$). La regla (i) mira solo $f_k$ y no el peso de lo que arrastra.

### 4.2 Regla (ii) con $f = (4, 2, 5)$

Candidatos a raíz, con los pesos de cada lado:

| $k$ | $w(\text{izq})$ | $w(\text{der})$ | máximo |
|---|---|---|---|
| 1 | 0 | 7 | 7 |
| 2 | 4 | 5 | **5** |
| 3 | 6 | 0 | 6 |

El mínimo, 5, es único (no hay empate), así que la regla elige la raíz 2, que es justamente la clave menos buscada. Árbol $2(1, 3)$:
$$c_g(0, 3) = w(0, 3) + c_g(0,1) + c_g(2,3) = 11 + 4 + 5 = \mathbf{20}.$$

**Óptimo (DP).** Tabla de $c(i, j)$:

| $c(i,j)$ | $j = 1$ | $j = 2$ | $j = 3$ |
|---|---|---|---|
| $i = 0$ | 4 | 8 | **19** |
| $i = 1$ | | 2 | 9 |
| $i = 2$ | | | 5 |

En $c(0, 3)$: $k = 1$: $c(1,3) = 9$; $k = 2$: $c(0,1) + c(2,3) = 9$; $k = 3$: $c(0,2) = 8$. El mínimo es 8 con raíz 3: $c(0,3) = 11 + 8 = \mathbf{19}$, árbol $3(1(\cdot, 2), \cdot)$.

![Regla (ii)](ejercicio-02-fig2.png)

**Qué pasó.** La regla (ii) solo mira los *pesos de los lados* e ignora el costo del propio nodo raíz: pone en la raíz la clave menos buscada, que paga una comparación por cada búsqueda, mientras que las dos claves buscadas quedan a profundidad 1. El equilibrio de pesos no tiene en cuenta que el peso de la raíz también cuenta.

### 4.3 ¿Fallan a menudo? Instancias al azar

Se generaron 3 000 instancias por cada $n$, con frecuencias distintas entre sí, y se descartaron las que tienen empate en la regla (ii). Ninguna regla baja del óptimo (el código lo comprueba); lo que mide la tabla es cuánto se aleja.

| $n$ | regla (i) falla | regla (ii) falla | peor cociente (i) | peor cociente (ii) |
|---|---|---|---|---|
| 3 | 24,0 % | 7,8 % | 1,192 | 1,294 |
| 4 | 43,6 % | 14,5 % | 1,231 | 1,274 |
| 5 | 57,0 % | 21,7 % | 1,341 | 1,314 |
| 6 | 67,1 % | 33,2 % | 1,399 | 1,248 |
| 7 | 76,1 % | 38,6 % | 1,480 | 1,279 |
| 8 | 81,0 % | 48,6 % | 1,496 | 1,271 |

(cociente = costo del goloso / costo óptimo, tomando el peor de las instancias de cada fila.) La regla (i) falla más y empeora al crecer $n$; la (ii) falla menos, pero puede costar casi un 30 % más en algunos casos.

### 4.4 La regla (i) puede ser arbitrariamente mala

Si las frecuencias crecen despacio, por ejemplo $f_k = 1000 + k$ (todas distintas), la clave más buscada es siempre la última del intervalo, y la regla (i) construye un **camino**, de costo
$$\sum_{k=1}^{n} f_k\,(n - k + 1) \ge 1000 \cdot \frac{n(n+1)}{2}.$$
Un árbol equilibrado cuesta a lo sumo $(1000 + n)\, n\, (\lfloor \log_2 n \rfloor + 1)$. El cociente crece como $n / \log n$ y no está acotado. Valores medidos:

| $n$ | goloso (i) | óptimo | cociente |
|---|---|---|---|
| 7 | 28 084 | 17 068 | 1,65 |
| 15 | 120 680 | 49 392 | 2,44 |
| 31 | 501 456 | 131 064 | 3,83 |
| 63 | 2 059 680 | 331 272 | 6,22 |

En esa misma familia, la regla (ii) con $n = 63$ da 331 272, es decir, coincide con el óptimo.

### 4.5 Animación

La siguiente animación muestra la regla (i) construyendo el árbol para $f = (10, 11, \dots, 16)$: en cada paso se marca el intervalo en el que se decide (barras azules), la clave más buscada que se elige (naranja) y cómo se va armando el camino. El último fotograma lo compara con el árbol óptimo (costo 336 frente a 221).

![Animación de la regla (i)](ejercicio-02-animacion.gif)

---

## 5. Apartado (b): el intercambio que no se puede escribir

### 5.1 El esquema de la conferencia 9

Una demostración por intercambio (conferencia 9, §5) toma un óptimo cualquiera y lo va transformando en la solución del goloso, sin empeorarlo. En la planificación de tareas funcionaba por tres razones:

1. **La solución intercambiada sigue siendo factible**: cualquier permutación de las tareas es un horario válido.
2. **El intercambio no mueve a nadie más**: las tareas vecinas $i, j$ ocupan el mismo intervalo en cualquier orden, así que las demás terminan donde terminaban.
3. **La desigualdad usa la hipótesis** ($d_i > d_j$) en el único sitio donde hace falta.

### 5.2 El intento para la regla (i)

Sea $T$ un ABB óptimo con raíz $r$, y sea $m$ la clave más buscada, $f_m \ge f_r$, a profundidad $p_m \ge 1$. Se quiere probar que existe un óptimo con raíz $m$.

**Cálculo.** Si se intercambiaran las dos claves (la raíz pasa a ser $m$ y $r$ ocupa el lugar de $m$), solo cambiarían los costos de esas dos claves:
$$\Delta = \bigl[f_m \cdot 1 + f_r (p_m + 1)\bigr] - \bigl[f_r \cdot 1 + f_m (p_m + 1)\bigr] = (f_r - f_m)\, p_m \le 0.$$
El cálculo es correcto y usa la hipótesis $f_m \ge f_r$ donde hace falta, igual que en la conferencia 9. **El paso que no se puede escribir es que el resultado sea un ABB.**

### 5.3 Primer obstáculo: el árbol resultante no es un ABB

En la planificación cualquier orden es factible; aquí la forma de las soluciones está fijada por el **orden de las claves**: el recorrido en orden de un ABB tiene que dar $1, 2, \dots, n$. Si se cambian las etiquetas de la raíz $r$ y de $m$, el recorrido en orden deja de estar ordenado (salvo que $r = m$).

En el ejemplo $f = (2, 3, 4)$, el óptimo es $T = 2(1, 3)$ y la clave más buscada es la 3. Cambiando las etiquetas de la raíz y de la 3 se obtiene $3(1, 2)$, de recorrido en orden $(1, 3, 2)$. El cálculo anterior predice $\Delta = (3 - 4) \cdot 1 = -1$, es decir, costo $14$. Pero ningún ABB de 3 claves cuesta menos que 15 (enumeración completa): ese árbol de costo 14 **no existe**. El "ahorro" del cálculo es ficticio.

### 5.4 Segundo obstáculo: lo legal mueve subárboles enteros

La operación que sí conserva la propiedad de búsqueda y sube $m$ es la **rotación**. Para $m$ hijo derecho de la raíz (con $L$ el subárbol izquierdo de $r$, $M$ y $R'$ los de $m$):
$$(r,\ L,\ (m, M, R')) \;\longrightarrow\; (m,\ (r, L, M),\ R').$$
Ahora $m$ sube un nivel (ahorra $f_m$ y también $w(R')$, porque $R'$ sube con él), pero $r$ y todo $L$ bajan un nivel. La variación exacta es
$$\Delta_{\text{rot}} = \bigl(f_r + w(L)\bigr) - \bigl(f_m + w(R')\bigr).$$
El código comprueba esta fórmula en 187 árboles aleatorios. **Ninguna hipótesis sobre $f_m$ y $f_r$ implica $\Delta_{\text{rot}} \le 0$**, porque entran los pesos $w(L)$ y $w(R')$, que no tienen relación con $f_m \ge f_r$. En el paso 2 del esquema, el intercambio de la conferencia 9 no movía a nadie más; la rotación mueve a todo un subárbol.

En el ejemplo, $\Delta_{\text{rot}} = (3 + 2) - (4 + 0) = +1$: el costo pasa de 15 a 16 (el árbol que construye el goloso).

![El intercambio que no se puede escribir](ejercicio-02-fig3.png)

### 5.5 La afirmación es falsa, no solo la demostración

El obstáculo no es una falta de ingenio: la afirmación "existe un ABB óptimo con la raíz en la clave más buscada" es falsa. Con $f = (2, 3, 4)$ el único óptimo tiene raíz 2. Y no es una rareza: en 190 de 400 instancias aleatorias (de 3 a 7 claves, frecuencias distintas) ningún árbol óptimo tiene la raíz en la clave más buscada; un ejemplo es $f = (14, 26, 2, 30, 32, 36, 25)$.

### 5.6 Conclusión del apartado

El intercambio funciona cuando (1) toda permutación es factible y (2) el cambio es local. En el ABB óptimo la estructura de las soluciones es rígida (el orden de las claves es fijo) y la raíz influye en el costo de **todos** sus descendientes a través de su peso. El óptimo de un intervalo depende de los pesos de los subintervalos y no solo de las frecuencias individuales, y por eso la recurrencia de la conferencia 12 prueba todas las raíces en lugar de decidir una sola.

---

## 6. Complejidad

| Algoritmo | Tiempo | Observaciones |
|---|---|---|
| DP exacta | $\Theta(n^3)$ | $n(n+1)(n+2)/6$ evaluaciones (conferencia 12); con la optimización de Knuth, $O(n^2)$ |
| Goloso (i), directo | $O(n^2)$ | Buscar el máximo en cada intervalo cuesta $O(n)$; el peor caso es el camino de §4.4 |
| Goloso (i), mejorado | $O(n)$ | El árbol construido es el árbol cartesiano de $f$ (con montículo de máximos), que se arma con una pila |
| Goloso (ii), directo | $O(n^2)$ | Probar todos los $k$ en cada intervalo |
| Goloso (ii), mejorado | $O(n \log n)$ | Con frecuencias positivas, $w(i, k-1)$ crece y $w(k, j)$ decrece con $k$, así que el máximo de los dos baja y luego sube. El mínimo está en el primer $k$ con $\text{pre}[k-1] + \text{pre}[k] \ge \text{pre}[i] + \text{pre}[j]$ o en el anterior, y se halla por búsqueda binaria. El código lo comprueba en 2 914 instancias |
| Memoria | $O(n)$ para los golosos | La DP necesita la tabla de $\Theta(n^2)$ |

**Calidad.** Los golosos son más rápidos que la DP pero no dan el óptimo: la regla (i) puede estar tan lejos como se quiera (§4.4) y la regla (ii) falla en instancias de 3 claves. La diferencia de costo en tiempo no compensa la pérdida de exactitud mientras se necesite el árbol óptimo.

---

## 7. Resumen

- El ABB óptimo se resuelve exactamente con la DP de la conferencia 12, que prueba todas las raíces: $\Theta(n^3)$.
- **Regla (i)** con $f = (2, 3, 4)$: el goloso da $3(2(1,\cdot),\cdot)$ con costo 16; el óptimo es $2(1, 3)$ con costo 15.
- **Regla (ii)** con $f = (4, 2, 5)$ (el mínimo 5 es único): el goloso da $2(1, 3)$ con costo 20; el óptimo es $3(1(\cdot, 2), \cdot)$ con costo 19.
- La regla (i) puede construir un camino cuyo costo es $\Omega(n / \log n)$ veces el óptimo, por ejemplo con $f_k = 1000 + k$.
- **Apartado (b):** el cálculo de intercambio $\Delta = (f_r - f_m)\, p_m \le 0$ se puede escribir, pero el árbol resultante no es un ABB (el recorrido en orden deja de estar ordenado). Lo legal es la rotación, que mueve subárboles enteros y cuyo cambio de costo, $(f_r + w(L)) - (f_m + w(R'))$, no tiene signo fijo. La afirmación misma es falsa: existen instancias en que ningún óptimo tiene la raíz en la clave más buscada.
- Complejidad: DP $\Theta(n^3)$; goloso (i) $O(n)$ con árbol cartesiano; goloso (ii) $O(n \log n)$ con búsqueda binaria; ninguno es exacto.
