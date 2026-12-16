# Ejercicio 2: Dos golosos para el árbol binario de búsqueda óptimo

> **Enunciado:** Para el árbol binario de búsqueda óptimo se proponen dos golosos que eligen la raíz y siguen por recursión en cada lado: (i) la clave más buscada; (ii) la clave que deja más liviano el más pesado de sus dos subárboles. (a) Para cada regla, encuentra frecuencias distintas entre sí, y sin empates en la regla (ii), donde no da el óptimo, y calcula los dos costos con la recurrencia. (b) Intenta para la regla (i) un argumento de intercambio: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso no se puede escribir?


## 1. Enunciado preciso del problema

**Qué es la entrada.** Las claves ordenadas $1 < 2 < \dots < n$ y sus frecuencias $f_1, \dots, f_n$.

**Qué es la salida.** Un árbol binario de búsqueda que minimice $\sum_k f_k (p_k + 1)$, donde $p_k$ es la profundidad de la clave $k$.

Uso la notación del capítulo 12, §2: $c(i,j)$ es el costo óptimo con las claves $i+1, \dots, j$, $w(i,j) = f_{i+1} + \dots + f_j$, y

$$c(i,i) = 0, \qquad c(i,j) = w(i,j) + \min_{i < k \le j} \bigl( c(i,k-1) + c(k,j) \bigr).$$

## 2. Observación clave

Las dos reglas deciden la raíz sin conocer el costo de los subárboles que resultan. Con tres claves ya hay margen para que esa decisión salga mal, así que busqué los contraejemplos enumerando frecuencias pequeñas.

## 3. Procedimiento

### (a.i) La clave más buscada: $f = (2, 3, 4)$

Intervalos cortos: $c(0,1) = 2$, $c(1,2) = 3$, $c(2,3) = 4$.

$$c(0,2) = 5 + \min(0 + 3,\; 2 + 0) = 7$$
$$c(1,3) = 7 + \min(0 + 4,\; 3 + 0) = 10$$
$$c(0,3) = 9 + \min(\underbrace{0 + 10}_{k=1},\; \underbrace{2 + 4}_{k=2},\; \underbrace{7 + 0}_{k=3}) = 15$$

El óptimo cuesta **15**, con raíz 2.

El goloso toma como raíz la clave 3 (frecuencia 4). A la izquierda quedan las claves 1 y 2, donde elige la 2. Su costo es

$$9 + \bigl[5 + c(0,1)\bigr] = 9 + 7 = 16 > 15.$$

### (a.ii) Equilibrar los pesos: $f = (4, 2, 5)$

Para cada raíz posible calculo $\max(w(0,k-1), w(k,3))$:

| raíz $k$ | izquierda | derecha | máximo |
|---|---|---|---|
| 1 | 0 | 7 | 7 |
| 2 | 4 | 5 | 5 |
| 3 | 6 | 0 | 6 |

El mínimo es único, así que la regla elige la clave 2. Las dos hojas quedan determinadas y el costo es $11 + 4 + 5 = 20$.

Con la recurrencia: $c(0,1) = 4$, $c(1,2) = 2$, $c(2,3) = 5$,

$$c(0,2) = 6 + \min(2, 4) = 8, \qquad c(1,3) = 7 + \min(5, 2) = 9,$$
$$c(0,3) = 11 + \min(\underbrace{0 + 9}_{k=1},\; \underbrace{4 + 5}_{k=2},\; \underbrace{8 + 0}_{k=3}) = 19.$$

El óptimo cuesta **19**, con raíz 3, y el goloso paga **20**.

### (b) Dónde se rompe el intercambio

El argumento que uno querría escribir, imitando al capítulo 9, §5, es: "tomo un árbol óptimo cuya raíz no sea la clave más buscada, intercambio las dos claves y el costo no sube".

**Primer intento: intercambiar las etiquetas.** El paso que no se puede escribir es "el resultado es una solución factible". En el retraso máximo, cambiar dos tareas vecinas produce otro orden válido. En un árbol de búsqueda, cambiar dos claves de nodo rompe la propiedad de orden. Con $f = (2,3,4)$, poner la clave 3 en la raíz y la 2 como su hijo derecho no es un árbol de búsqueda.

**Segundo intento: subir la clave con rotaciones.** La rotación sí conserva el orden. Sea $x$ hijo de $y$, sean $U$ el subárbol externo de $x$ (el que sube un nivel) y $V$ el subárbol externo de $y$ (el que baja un nivel); el subárbol intermedio no cambia de profundidad. Al rotar para que $x$ quede arriba, el costo cambia en

$$\Delta = f_y + w(V) - f_x - w(U).$$

Para concluir $\Delta \le 0$ necesito $f_x + w(U) \ge f_y + w(V)$. De la hipótesis solo tengo $f_x \ge f_y$; sobre $w(U)$ y $w(V)$ no sé nada. La rotación mueve subárboles enteros, y sus pesos entran en la cuenta.

En el contraejemplo, el óptimo tiene raíz $y = 2$ e hijo derecho $x = 3$. Allí $w(U) = 0$ y $w(V) = f_1 = 2$, de modo que $\Delta = 3 + 2 - 4 - 0 = +1$: el costo pasa de 15 a 16.

## Interpretación

La regla (i) mira solo la clave que sube y la regla (ii) solo los pesos totales de los lados. Ninguna ve lo que cuesta organizar por dentro cada subárbol. El problema necesita comparar todas las raíces con los costos óptimos de los lados, que es lo que hace la programación dinámica. Knuth permite recortar las raíces que se prueban, pero no elegir una sola a ciegas.
