# Ejercicio 1. Cuatro métodos sobre el ciclo de cinco vértices

> **[traza]** (capítulos 16, 20, 21 y 22) Sea $C_5$ el ciclo de vértices
> $0,1,2,3,4$ con aristas $(0,1),(1,2),(2,3),(3,4),(0,4)$, en ese orden.
> (a) Corre `cubrimiento_emparejamiento` del capítulo 21, §3.
> (b) Corre `cover_k` del capítulo 20, §8 con $k=2$ y con $k=3$, y dibuja
> los dos árboles con su número de nodos.
> (c) Encuentra el óptimo de la relajación lineal del capítulo 22, §10 y
> demuestra que lo es, y aplica el redondeo del teorema 7 del capítulo 22.
> (d) Con el lema 5 del capítulo 16, da un conjunto independiente máximo.
> Escribe en una tabla el tamaño que devuelve cada método, el óptimo y la
> razón. ¿Cuál de los métodos con garantía 2 queda más cerca de su garantía
> en esta entrada, y por qué?

## Resumen

El cubrimiento mínimo tiene tamaño $3$ y su complemento es un independiente
máximo de tamaño $2$. La búsqueda con presupuesto rechaza $k=2$ en 7 nodos
y acepta $k=3$ en 5. El emparejamiento devuelve 4 vértices y el redondeo
del óptimo fraccionario $5/2$ devuelve 5, con razones $4/3$ y $5/3$.

[Enunciado en el resumen de la Parte III](../../../Lectures/2026/resumen-parte-3/notas.md)

## 1. Cubrimiento por emparejamiento

`cubrimiento_emparejamiento` toma $(0,1)$ y agrega $0$ y $1$ al cubrimiento.
Salta $(1,2)$ porque $1$ ya está incluido. Toma $(2,3)$ y agrega $2$ y $3$.
Finalmente salta $(3,4)$ y $(0,4)$ porque ya están cubiertas por $3$ y $0$,
respectivamente. Devuelve el emparejamiento $M=\{(0,1),(2,3)\}$ y el
cubrimiento $C=\{0,1,2,3\}$, de tamaño $4$.

[Conferencia 21, §3. Emparejamiento maximal](../../../Lectures/2026/21-aproximacion/notas.md)

## 2. Búsqueda con presupuesto

En cada llamada, `cover_k` toma la primera arista pendiente y prueba sus
extremos en el orden en que aparecen. Al elegir un vértice elimina todas
sus aristas y resta uno al presupuesto. El árbol registra las llamadas
ejecutadas, incluida la raíz.

Con $k=2$ hay **7 nodos**. Las cuatro hojas corresponden a elegir
$(0,1)$, $(0,2)$, $(1,2)$ y $(1,3)$ como secuencias de vértices. Todas
agotan el presupuesto con alguna arista pendiente. En ese orden quedan
sin cubrir $(2,3)$ y $(3,4)$, solo $(3,4)$, $(3,4)$ y $(0,4)$, y solo
$(0,4)$. La respuesta es `False`.

Con $k=3$ hay **5 nodos**. Tras elegir $0$ y luego $1$, la llamada prueba
$2$ y falla porque todavía queda $(3,4)$. Al probar $3$ se cubren las
dos aristas pendientes, $(2,3)$ y $(3,4)$. La respuesta es `True` y se
propaga hasta la raíz. La rama que empieza por $1$ queda sin visitar.
La secuencia exitosa da el cubrimiento $\{0,1,3\}$. Las dos consultas
juntas prueban que el tamaño mínimo es $3$.

[Conferencia 20, §8. El árbol de profundidad $k$](../../../Lectures/2026/20-exactos/notas.md)

## 3. Relajación lineal y redondeo

Con pesos unitarios, se minimiza $\sum_{v\in V}x_v$ sujeto a
$0\le x_v\le1$ y a $x_u+x_v\ge1$ para toda arista $(u,v)$. Cada vértice
aparece en dos restricciones de arista. Al sumar las cinco se obtiene

$$2\sum_{v\in V}x_v\ge5.$$

El vector con las cinco componentes iguales a $1/2$ es factible y alcanza
la cota, así que el óptimo de la relajación es $5/2$. Además, en cualquier
óptimo las cinco restricciones de arista deben ser igualdades. A lo largo
del ciclo los valores alternan entre $x_0$ y $1-x_0$. Como el ciclo tiene
longitud impar, se fuerza $x_0=1/2$ y el óptimo fraccionario es único.

El teorema 7 incluye cada vértice con $x_v\ge1/2$. El redondeo devuelve
$V$, un cubrimiento de tamaño $5$.

[Conferencia 22, §§10–12. Relajación lineal, simplex y redondeo](../../../Lectures/2026/22-tsp-lp/notas.md)

## 4. Independiente máximo y comparación

Por el lema 5, el complemento de un cubrimiento mínimo es un conjunto
independiente máximo. Con el cubrimiento $\{0,1,3\}$ sale $\{2,4\}$,
de tamaño $2$. Si hubiera un independiente de tamaño mayor, su complemento
sería un cubrimiento de tamaño menor que $3$.

[Conferencia 16, §10, lema 5. Complemento de un conjunto independiente](../../../Lectures/2026/16-p-np/notas.md)

| Método | Salida | Tamaño o valor | Óptimo correspondiente | Razón observada |
|---|---|---:|---:|---:|
| Emparejamiento | $\{0,1,2,3\}$ | $4$ | $3$ | $4/3$ |
| `cover_k` con $k=2$ | `False` | — | $3$ | — |
| `cover_k` con $k=3$ | `True`, con testigo $\{0,1,3\}$ | $3$ | $3$ | $1$ |
| Relajación lineal | $(1/2,1/2,1/2,1/2,1/2)$ | $5/2$ | $5/2$ (fraccionario) | — |
| Redondeo | $V$ | $5$ | $3$ | $5/3$ |
| Independiente máximo | $\{2,4\}$ | $2$ | $2$ | $1$ |

Para los cubrimientos factibles, la razón es el tamaño dividido por el
óptimo entero. La relajación aporta una cota de $5/2$ para ese óptimo.

## 5. Verificación numérica

El cuaderno [ejercicio-01.ipynb](ejercicio-01.ipynb) ejecuta el código de los
capítulos, comprueba los óptimos enteros por enumeración y genera la figura.
Ejecuta sus celdas con Python 3 y `matplotlib` para reproducir los resultados.

![Figura 1. Árboles de llamadas para k=2 y k=3](ejercicio-01.png)

*Figura 1. Árboles de llamadas de `cover_k`. Cada línea lleva el vértice
elegido. Cada nodo muestra el presupuesto restante y la primera arista
pendiente, si queda alguna.*

## 6. Conclusiones

Entre los dos métodos con garantía $2$, el redondeo queda más cerca de
$2$ porque todos los vértices están justo en el umbral y los incluye a
todos. En esta entrada, cada método devuelve exactamente el doble de su
cota: $4=2\cdot2$ y $5=2\cdot\frac52$. Por eso la mejor cota da aquí la peor
salida: $5/2$ está más cerca del óptimo $3$ que $|M|=2$, y su doble queda
más cerca de $2\cdot3=6$.
