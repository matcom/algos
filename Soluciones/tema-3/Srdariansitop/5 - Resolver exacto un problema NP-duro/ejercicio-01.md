# Pregunta 1: 

[traza] Corre a mano `mochila_bb` sobre pesos $(8, 8, 2, 6, 10)$, valores $(9, 8, 14, 15, 6)$ y $W = 17$. Dibuja el árbol con lo ganado y la cota de cada nodo, marca los podados y di cuántos nodos visita. Comprueba tu respuesta con el código.

---

## Preparación: el orden por densidad y la cota

**Convenciones.** Llamo $o_1, \dots, o_5$ a los objetos en el orden del enunciado. `mochila_bb` (§2 y §3) los reordena por densidad $v/p$ decreciente, recorre el árbol de decisiones probando primero "tomar" (solo si el objeto cabe) y después "no tomar", y en cada nodo calcula

$$c = \text{ganado} + \text{cota}(i, \text{cap}),$$

donde $\text{cota}(i, \text{cap})$ es el valor de la mochila fraccionaria con los objetos que quedan: mete enteros los que caben, en orden, y del primero que no cabe toma la fracción $\text{cap}/p_j$. Cada llamada cuenta como un nodo visitado. Un nodo interno se poda si $c \le \text{mejor}$, después de actualizar $\text{mejor}$ con lo ganado en ese nodo.

| objeto | $p$ | $v$ | $v/p$ |
|---|---|---|---|
| $o_3$ | 2 | 14 | 7 |
| $o_4$ | 6 | 15 | 2.5 |
| $o_1$ | 8 | 9 | 1.125 |
| $o_2$ | 8 | 8 | 1 |
| $o_5$ | 10 | 6 | 0.6 |

El árbol decide los objetos en el orden $o_3, o_4, o_1, o_2, o_5$.

**La cota de la raíz.** Con capacidad 17 caben $o_3$ (queda 15), $o_4$ (queda 9) y $o_1$ (queda 1). $o_2$ no cabe, y se toma $1/8$ de él:

$$c = 14 + 15 + 9 + 8 \cdot \tfrac{1}{8} = 39.$$

## La traza

"g" es lo ganado y "cap" la capacidad que queda. La columna "mejor" es el valor de $\text{mejor}$ después de actualizarlo en ese nodo, que es con el que se compara $c$.

| nodo | decisión | cap | g | cota $c$ | mejor | ¿se poda? |
|---|---|---|---|---|---|---|
| #1 | raíz | 17 | 0 | $0 + 39 = 39$ | 0 | no |
| #2 | toma $o_3$ | 15 | 14 | $14 + 15 + 9 + 1 = 39$ | 14 | no |
| #3 | toma $o_4$ | 9 | 29 | $29 + 9 + 1 = 39$ | 29 | no |
| #4 | toma $o_1$ | 1 | 38 | $38 + 8 \cdot \frac18 = 39$ | 38 | no ($39 > 38$) |
| #5 | no toma $o_2$ (no cabe) | 1 | 38 | $38 + 6 \cdot \frac1{10} = 38.6$ | 38 | no ($38.6 > 38$) |
| #6 | no toma $o_5$ (no cabe) | 1 | 38 | hoja: $38$ | 38 | hoja |
| #7 | no toma $o_1$ | 9 | 29 | $29 + 8 + 6 \cdot \frac1{10} = 37.6$ | 38 | **sí** ($37.6 \le 38$) |
| #8 | no toma $o_4$ | 15 | 14 | $14 + 9 + 8 \cdot \frac78 = 30$ | 38 | **sí** ($30 \le 38$) |
| #9 | no toma $o_3$ | 17 | 0 | $15 + 9 + 8 \cdot \frac38 = 27$ | 38 | **sí** ($27 \le 38$) |

Paso a paso:

1. La rama izquierda toma $o_3$, $o_4$ y $o_1$ (nodos #2, #3, #4) y llega a $g = 38$ con capacidad 1. En esos nodos la cota no baja de 39, porque el goloso fraccionario hace exactamente esas mismas elecciones.
2. En #4, $o_2$ (peso 8) no cabe, así que solo se abre "no tomar" (#5). La cota baja a 38.6 porque la fracción ya no es de $o_2$ sino de $o_5$, que es menos denso. Como $38.6 > 38$, #5 no se poda.
3. En #5, $o_5$ (peso 10) tampoco cabe, y se abre "no tomar" (#6), una hoja con $g = 38$.
4. Al volver a #3 se abre "no tomar $o_1$" (#7). Su cota $37.6$ ya no alcanza a $38$, y se poda.
5. Lo mismo pasa con "no tomar $o_4$" (#8, cota 30) y "no tomar $o_3$" (#9, cota 27).

**Resultado.** `mochila_bb` devuelve $38$, con los objetos $\{o_1, o_3, o_4\}$ (peso $8 + 2 + 6 = 16 \le 17$), y visita **9 nodos**: 6 en el camino de la izquierda, incluida la hoja, y 3 podados. Ninguna rama "tomar" se queda sin abrir por poda: las tres podas son ramas "no tomar".

## Comprobación con el código

`extra 01/generate.py` implementa `mochila_bb` como en la §2 y la §3 y registra cada nodo. Su salida (`salida.txt`) reproduce la tabla de arriba fila por fila: `mejor = 38`, `nodos visitados = 9`, `podados = 3`. La fuerza bruta sobre los $2^5 = 32$ subconjuntos da el mismo óptimo 38 con los objetos $\{o_1, o_3, o_4\}$, y la misma función sin poda (`podar=False`) visita 44 nodos.

**Conclusión.** El óptimo es 38 ($o_1$, $o_3$ y $o_4$) y `mochila_bb` lo encuentra visitando 9 nodos, frente a los 44 de la búsqueda sin poda. La cota de la raíz (39) supera al óptimo en solo 1, y por eso las tres ramas "no tomar" de los primeros niveles se podan en cuanto se conoce el 38.

## Código

**`fig1_arbol_bb.png` (la traza).** El árbol completo que recorre `mochila_bb`. Cada caja lleva el número de visita, lo ganado (g) y la cota (c). El borde azul marca los nodos abiertos, el rojo los podados y el gris la hoja. El camino en verde lleva desde la raíz hasta el primer nodo donde se alcanza el 38. A la izquierda se indica qué objeto se decide en cada nivel.

**`fig2_traza_bb.gif` (la traza, animación).** Un fotograma por nodo, en el orden de visita. El nodo actual tiene el borde naranja, y el título da su ganado, su cota y el valor de mejor, y dice si se poda.
