# Pregunta 4: 

**[implementar y medir]** Hay $n$ montones de piedras en fila. Mezclar dos montones vecinos cuesta la suma de los dos, y se quiere mezclarlos todos en uno con costo mínimo. Escribe la DP sobre intervalos, implementa la versión cúbica y la de Knuth, compáralas en instancias al azar y mide las evaluaciones para $n = 10, \dots, 160$. La recurrencia es $c(i, j) = w(i, j) + \min_{i<k<j} (c(i, k) + c(k, j))$, con el corte compartido. ¿Qué cambia en los Lemas 1 y 2?

---

## Modelo

Hay $n$ montones en fila con $a_1, \dots, a_n \ge 0$ piedras. Como en la §2, numeramos las **fronteras** $0, 1, \dots, n$: el montón $t$ ocupa el tramo entre las fronteras $t-1$ y $t$, y el intervalo $[i, j]$ son los montones $i+1, \dots, j$. Sean $P_t = a_1 + \dots + a_t$ las sumas de prefijos y $w(i, j) = P_j - P_i$ las piedras de $[i, j]$.

Mezclar dos montones vecinos de tamaños $x$ e $y$ deja uno de tamaño $x + y$ y cuesta $x + y$. Llamamos $c(i, j)$ al costo mínimo de dejar los montones de $[i, j]$ en uno solo. La respuesta es $c(0, n)$.

## La DP sobre intervalos

**Recurrencia.**

$$c(i, i+1) = 0, \qquad c(i, j) = w(i, j) + \min_{i < k < j} \bigl( c(i, k) + c(k, j) \bigr) \quad (j - i \ge 2).$$

**Por qué es correcta.**

1. *La última mezcla.* Si $j - i \ge 2$, hay al menos una mezcla, y la última une dos montones vecinos que cubren $[i, j]$: uno es la mezcla de $[i, k]$ y el otro la de $[k, j]$, para alguna frontera $i < k < j$. Esa última mezcla cuesta $w(i, k) + w(k, j) = w(i, j)$, **sea cual sea $k$**.
2. *Independencia.* Ninguna mezcla anterior cruza la frontera $k$, porque entonces no quedarían dos montones separados en $k$ al final. Así que las mezclas anteriores se reparten en las de $[i, k]$ y las de $[k, j]$, y sus costos se suman.
3. *Subestructura óptima.* Fijado $k$, el costo total es $w(i, j)$ más el de mezclar $[i, k]$ más el de mezclar $[k, j]$. Si alguna de las dos partes no fuera óptima, se podría cambiar por una más barata sin tocar el resto. Luego, con el mejor $k$, el costo es $w(i, j) + c(i, k) + c(k, j)$, y $c(i, j)$ es el mínimo sobre $k$.

A diferencia del árbol de búsqueda, el corte $k$ es **compartido**: la frontera $k$ es el final del intervalo izquierdo y el principio del derecho, y los dos subproblemas son $c(i, k)$ y $c(k, j)$, no $c(i, k-1)$ y $c(k, j)$. Llamamos $K(i, j)$ al **mayor** corte óptimo.

**Ejemplo a mano.** Montones $(3, 1, 4, 2)$, con $P = (0, 3, 4, 8, 10)$.

| celda | $w$ | candidatos $c(i,k) + c(k,j)$ | $c$ | $K$ |
|---|---|---|---|---|
| $[0,2]$ | 4 | $k{=}1$: $0+0$ | 4 | 1 |
| $[1,3]$ | 5 | $k{=}2$: $0+0$ | 5 | 2 |
| $[2,4]$ | 6 | $k{=}3$: $0+0$ | 6 | 3 |
| $[0,3]$ | 8 | $k{=}1$: $0+5 = 5$; $k{=}2$: $4+0 = 4$ | 12 | 2 |
| $[1,4]$ | 7 | $k{=}2$: $0+6 = 6$; $k{=}3$: $5+0 = 5$ | 12 | 3 |
| $[0,4]$ | 10 | $k{=}1$: $0+12$; $k{=}2$: $4+6 = 10$; $k{=}3$: $12+0$ | 20 | 2 |

El costo óptimo es 20: mezclar $3+1$ (cuesta 4), $4+2$ (cuesta 6) y $4+6$ (cuesta 10). La fuerza bruta, que prueba todos los órdenes de mezcla, da también 20.

## Implementación: la versión cúbica y la de Knuth

Las dos siguen el código de la §2 y la §4, con el corte compartido. La cúbica prueba todos los cortes $i < k < j$. La de Knuth llena aparte las celdas de largo 2 (un solo corte, $k = i + 1$) y en las de largo $\ge 3$ recorre la franja $[K(i, j-1),\, K(i+1, j)]$.

```python
def piedras_cubica(a):
    n, pre = len(a), prefijos(a)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    evaluaciones = 0
    for d in range(2, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(i + 1, j):                  # el corte k es compartido
                evaluaciones += 1
                v = c[i][k] + c[k][j]
                if mejor is None or v <= mejor:        # <= se queda con el mayor corte
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K, evaluaciones

def piedras_knuth(a):
    n, pre = len(a), prefijos(a)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    evaluaciones = 0
    for i in range(n - 1):                             # largo 2: un solo corte, aparte
        c[i][i + 2], K[i][i + 2] = a[i] + a[i + 1], i + 1
    for d in range(3, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(K[i][j - 1], K[i + 1][j] + 1):      # la franja
                evaluaciones += 1
                v = c[i][k] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K, evaluaciones
```

**Costo.** La cúbica hace exactamente

$$\sum_{d=2}^{n} (d-1)(n-d+1) = \binom{n+1}{3} = \frac{(n-1)\,n\,(n+1)}{6}$$

evaluaciones: cada una es un trío de fronteras $i < k < j$ de $\{0, \dots, n\}$. Para Knuth, la suma telescópica de la §4 se repite sobre cada diagonal de largo $d \ge 3$:

$$\sum_{i=0}^{n-d} \bigl(K(i+1, i+d) - K(i, i+d-1) + 1\bigr) = K(n-d+1, n) - K(0, d-1) + (n-d+1) \le (n-1) - 1 + (n-d+1),$$

porque ahora los cortes están entre 1 y $n-1$. Sumando $2n - 1 - d$ para $d = 3, \dots, n$ queda la cota

$$\sum_{d=3}^{n} (2n - 1 - d) = \frac{(n-2)(3n-5)}{2} = O(n^2).$$

La memoria es $O(n^2)$ en las dos, por las tablas.

## Comparación en instancias al azar

- **Contra la fuerza bruta.** La cúbica coincide con la enumeración de todos los órdenes de mezcla en las 320 instancias probadas ($n = 1, \dots, 8$, montones de 1 a 9).
- **Knuth contra la cúbica.** En 3000 instancias al azar con $n$ entre 3 y 12 y montones de 0 a 4 (con muchos empates, y con montones vacíos), Knuth da el mismo costo en las 3000.

## Mediciones para $n = 10, \dots, 160$

Montones al azar entre 1 y 100 (semilla 4):

| $n$ | cúbica | Knuth | cota $(n-2)(3n-5)/2$ | Knuth$/n^2$ |
|---|---|---|---|---|
| 10 | 165 | 60 | 100 | 0,60 |
| 14 | 455 | 155 | 222 | 0,79 |
| 20 | 1 330 | 320 | 495 | 0,80 |
| 28 | 3 654 | 654 | 1 027 | 0,83 |
| 40 | 10 660 | 1 480 | 2 185 | 0,93 |
| 56 | 29 260 | 2 969 | 4 401 | 0,95 |
| 80 | 85 320 | 6 270 | 9 165 | 0,98 |
| 113 | 240 464 | 12 484 | 18 537 | 0,98 |
| 160 | 682 640 | 25 015 | 37 525 | 0,98 |

La columna cúbica es exactamente $(n-1)n(n+1)/6$. Entre $n = 10$ y $n = 160$ la pendiente en escala logarítmica es 3,00 para la cúbica y 2,18 para Knuth; la de Knuth baja hacia 2 porque Knuth$/n^2$ todavía crece en los tamaños pequeños y se estabiliza cerca de 0,98, como en la §4 con el árbol de búsqueda. Knuth queda siempre bajo la cota, en torno a dos tercios de ella. Para $n = 160$ hace 27 veces menos evaluaciones que la cúbica.

## ¿Qué cambia en los Lemas 1 y 2?

**Lo que no cambia, y es lo importante.** Lo que se suma al elegir el corte es $w(i, j)$, que no depende de $k$ (punto 1 de la recurrencia). Es el "paso delicado" de la §6, el que falla en la cadena de matrices de la §7, donde se suma $d_i d_k d_j$. La cadena de matrices tiene exactamente la misma forma de corte compartido que los montones; la diferencia está solo en ese término. Además $w$ cumple la desigualdad del cuadrilátero con igualdad ($w(a,c) + w(b,d)$ y $w(a,d) + w(b,c)$ cuentan las mismas piedras) y es monótona por inclusión porque $a_t \ge 0$.

**Un cambio de variable lleva al caso del capítulo.** Para $0 \le a \le b \le n-1$ definimos

$$C(a, b) = c(a, b+1), \qquad W(a, b) = w(a, b+1).$$

Entonces $C(a, a) = c(a, a+1) = 0$, y para $a < b$, como $c(a, k) = C(a, k-1)$, $c(k, b+1) = C(k, b)$ y la condición $a < k < b+1$ es $a < k \le b$,

$$C(a, b) = W(a, b) + \min_{a < k \le b} \bigl( C(a, k-1) + C(k, b) \bigr),$$

que es la recurrencia de la §2 con $n - 1$ "claves". El corte $k$ de $c(a, b+1)$ es la raíz $k$ de $C(a, b)$, así que $K_C(a, b) = K(a, b+1)$. $W$ cumple la desigualdad del cuadrilátero y la monotonía, porque son las de $w$ con los índices corridos. (El valor $W(a, a) = a_{a+1}$ no es 0, a diferencia de $w(i, i)$ en el capítulo, pero la demostración del Lema 1 solo usa $w$ en intervalos que tienen raíz, $a < b$.)

**Lema 1′.** Para $a \le b < c \le d$ (fronteras de $0$ a $n$),

$$c(a, c) + c(b, d) \;\le\; c(a, d) + c(b, c).$$

*Demostración.* El Lema 1 aplicado a $C$ y $W$ da $C(a, c-1) + C(b, d-1) \le C(a, d-1) + C(b, c-1)$ para $a \le b \le c-1 \le d-1$, que es lo mismo que el enunciado. $\square$

**Lema 2′.** Para $j - i \ge 3$, $K(i, j-1) \le K(i, j) \le K(i+1, j)$.

*Demostración.* El Lema 2 aplicado a $C$, con $b - a \ge 2$, da $K_C(a, b-1) \le K_C(a, b) \le K_C(a+1, b)$; con $i = a$ y $j = b + 1$ es el enunciado. $\square$

Para ver dónde se mueve cada cosa, la desigualdad $(*)$ de la §6 se obtiene ahora así: con $i + 1 < k < k' < j$ (los dos cortes válidos en $[i, j]$ y en $[i+1, j]$), el Lema 1′ sobre $i \le i+1 < k \le k'$ da $c(i, k) + c(i+1, k') \le c(i, k') + c(i+1, k)$, y sumando $w(i, j) + w(i+1, j) + c(k, j) + c(k', j)$ a los dos lados queda $c_k(i, j) + c_{k'}(i+1, j) \le c_{k'}(i, j) + c_k(i+1, j)$, con $c_k(i, j) = w(i, j) + c(i, k) + c(k, j)$. El resto de la contradicción es la del capítulo.

**Resumen de los cambios.**

1. *Los índices.* El caso base pasa del árbol vacío $c(i, i) = 0$ al montón solo $c(i, i+1) = 0$, y el subproblema izquierdo pasa de $c(i, k-1)$ a $c(i, k)$. Por eso la desigualdad del cuadrilátero se aplica a $(i, i+1, k, k')$ y no a $(i, i+1, k-1, k'-1)$.
2. *El Lema 1* se enuncia para $a \le b < c \le d$: el intervalo de dentro tiene al menos un montón. El caso en que Yao usa la monotonía de $w$ (el de dentro vacío, $b = c$) corresponde aquí a $c = b + 1$, el de dentro con un solo montón, que cuesta 0.
3. *El Lema 2* vale para $j - i \ge 3$, no $\ge 2$: un corte tiene que estar estrictamente dentro, $i < k < j$, y las celdas de largo 2 tienen un solo corte. Por eso Knuth llena aparte las celdas de largo 2, como el capítulo llena las de largo 1.
4. *Las cuentas.* Los cortes están entre 1 y $n - 1$, y la cota de la suma telescópica pasa a $(n-2)(3n-5)/2$.

**Una observación extra.** Si se define $c(b, b) = 0$, la desigualdad también vale con $b = c$: dice $c(a, b) + c(b, d) \le c(a, d)$ (mezclar $[a, d]$ cuesta al menos lo que mezclar sus dos partes por separado). Se demuestra restringiendo un orden óptimo de $[a, d]$ a los montones de $[a, b]$: cada mezcla de $[a, d]$ se convierte en una mezcla de $[a, b]$ que cuesta a lo sumo lo mismo (o desaparece), y lo mismo con $[b, d]$; las dos restricciones juntas suman a lo sumo $c(a, d)$, porque cada piedra de cada mezcla cae en una sola de las dos. El script lo comprueba en las 3000 instancias, pero Knuth no lo necesita.

**Conclusión.** La mezcla de montones es una DP sobre intervalos con corte compartido, $c(i, j) = w(i, j) + \min_{i<k<j}(c(i,k) + c(k,j))$. Knuth vale porque lo que se suma, $w(i, j)$, no depende del corte, y con el cambio de variable $C(a, b) = c(a, b+1)$ es exactamente el problema del capítulo. Los Lemas 1 y 2 se conservan corridos en un índice: el cuadrilátero para $b < c$ y la monotonía del corte para $j - i \ge 3$. Las mediciones confirman la teoría: la cúbica crece con pendiente 3 y Knuth como $0{,}98\,n^2$.

## Código

`extra 04/generate.py` implementa `piedras_cubica`, `piedras_knuth` y la fuerza bruta, hace las comparaciones y las mediciones, y comprueba los Lemas 1′ y 2′ en 3000 instancias. La salida está en `salida.txt`.

**`fig1_ejemplo_mezcla.png` (el problema).** El orden óptimo para los montones $(3, 1, 4, 1, 5, 9, 2, 6)$, de costo 88, dibujado sobre las fronteras $0, \dots, 8$. Cada caja naranja es un montón de la entrada y cada caja azul es una mezcla, con su tamaño, que es lo que cuesta; las azules suman 88.

**`fig2_evaluaciones.png` (Mediciones).** A la izquierda, las evaluaciones de las dos versiones y la cota de Knuth en escala logarítmica, para $n = 10, \dots, 160$. A la derecha, Knuth dividido por $n^2$ (se estabiliza cerca de 0,98) y por la cota (en torno a 0,67).

**`fig3_tabla_cortes.png` (Lema 2′).** La tabla del mayor corte óptimo para 10 montones al azar, con la franja de Knuth debajo de cada celda de largo $\ge 3$. Filas y columnas no bajan, y las celdas de largo 2 (grises) tienen el único corte $i + 1$.

**`fig4_comprobaciones.png` (comprobación experimental).** En cuántas instancias valen el cuadrilátero con $b < c$, el cuadrilátero con $b = c$, la monotonía del corte, la igualdad Knuth = cúbica y la igualdad cúbica = fuerza bruta: en todas. Respalda los lemas, pero no los sustituye.
