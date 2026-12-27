# Ejercicio 2: dos reglas golosas para el árbol binario de búsqueda óptimo

> 2. **[entrada que rompe]** (capítulos 9 y 12) Para el árbol binario de búsqueda óptimo
>    del capítulo 12, §2, se proponen dos golosos que eligen la raíz y siguen por
>    recursión en cada lado: (i) la clave más buscada; (ii) la clave que deja más liviano
>    el más pesado de sus dos subárboles. (a) Para cada regla, encuentra frecuencias distintas
>    entre sí, y sin empates en la regla (ii), donde no da el óptimo, y calcula los dos costos con la recurrencia de la §2.
>    (b) Intenta para la regla (i) un argumento de intercambio como el del capítulo 9,
>    §5: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso no
>    se puede escribir?

**Código:** [`ejercicio-02.py`](ejercicio-02.py). Enumera ternas de frecuencias
distintas de $1$ a $5$ y descarta las que producen un empate en cualquier
llamada de la regla (ii).

**Resultado.** Con frecuencias $(2,3,4)$, la regla (i) cuesta $16$ y el óptimo
$15$. Con $(4,2,5)$, la regla (ii) cuesta $20$ y el óptimo $19$.

**Intuición.** Subir una clave puede hundir otras. Y dos subárboles del mismo
peso pueden costar distinto: si uno tiene una sola clave, todas sus búsquedas
terminan en la primera comparación; si tiene dos, algunas necesitan otra.

## (a) Probar las tres raíces

Las frecuencias están en el orden de las claves $1<2<3$. Cada búsqueda paga
una comparación en la raíz. Si $w(i,j)$ suma las frecuencias de las claves
$i+1,\dots,j$, el capítulo 12, §2, da

$$
c(i,i)=0,\qquad
c(i,j)=w(i,j)+\min_{i<k\le j}\bigl(c(i,k-1)+c(k,j)\bigr).
$$

Fijar la raíz determina las claves de cada lado y podemos optimizar los dos
lados por separado. Para dos frecuencias $x,y$ el costo es
$x+y+\min(x,y)$: la menos frecuente queda un nivel más abajo. Ambas reglas
eligen ahí la más frecuente, pues así también queda el hijo más liviano.
Por tanto, con tres claves basta calcular el costo de cada raíz con sus
subárboles óptimos. La columna «peso mayor» es el máximo de las dos sumas
de frecuencias que deja esa raíz.

| Frecuencias | Raíz | Peso mayor | Costo con esa raíz |
|---|---:|---:|---:|
| $(2,3,4)$ | 1 | 7 | $9+(3+4+3)=19$ |
| | 2 | 4 | $9+2+4=15$ |
| | 3 | 5 | $9+(2+3+2)=16$ |
| $(4,2,5)$ | 1 | 7 | $11+(2+5+2)=20$ |
| | 2 | 5 | $11+4+5=20$ |
| | 3 | 6 | $11+(4+2+2)=19$ |

**Regla (i).** En la primera terna elige la clave $3$. La regla (ii) elige
la $2$, que alcanza el mínimo.

**Regla (ii).** En la segunda terna vuelve a elegir la clave $2$. El peso
mayor baja de $6$ a $5$ respecto a la raíz $3$, pero el costo sube en uno.
Aquí la regla (i) elige la raíz óptima, la $3$. En ambas ternas el mínimo
de la columna de pesos es único y a la regla (ii) solo le quedan dos hojas.

El programa guarda el óptimo de cada intervalo. Para $n$ claves hay
$O(n^2)$ intervalos y en cada uno sumar las frecuencias y probar todas las
raíces cuesta $O(n)$ en total: tiempo $O(n^3)$ y espacio $O(n^2)$.

## (b) Dónde falla el intercambio

En el primer óptimo, la raíz es $2$ y sus hijos son $1$ y $3$. Si solo
intercambiamos las claves $2$ y $3$, ahorramos $4-3=1$ comparación en total,
pero ahora $2$ queda a la derecha de $3$. El árbol deja de ser de búsqueda.

Podemos subir $3$ con una rotación a la izquierda. Se conserva el orden,
pero $1$ baja junto con $2$. La variación del costo es

$$
-4+3+2=1.
$$

En el capítulo 9, §5, las demás tareas conservan sus tiempos de terminación
al intercambiar dos vecinas. Aquí no podemos afirmar que las demás claves
conserven sus profundidades. De hecho, la tabla prueba que **ningún árbol de
búsqueda con raíz $3$ mantiene el costo óptimo** de la primera terna.
