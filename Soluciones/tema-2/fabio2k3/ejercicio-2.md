# Solución ejercicio 2

Utilizaremos la recurrencia del árbol binario de búsqueda óptimo

c(i,j) = w(i,j) + min( c(i, k - 1) + c(k, j) ),  con i < k <= j

donde:
- c(i,j): costo mínimo del árbol que contiene las claves i + 1, ..., j
- w(i,j) = f(i+1) + ... + f(j): suma de sus frecuencias
- c(i,i) = 0 para el árbol vacío
- el costo de un árbol es la suma de f * profundidad, con la raíz en profundidad 1

## Inciso A
### Encontrar frecuencias para las que cada regla no obtiene el óptimo

Regla 1: elegir la clave más buscada.
--------

Consideremos las siguientes frecuencias: f = (1, 2, 3, 4, 5)

Todas son distintas, por lo que no existen empates.

Aplicando la regla golosa, elegimos en cada subárbol la clave con mayor frecuencia:

Raíz: clave 5
Subárbol izquierdo (claves 1..4): clave 4
Su subárbol izquierdo (claves 1..3): clave 3
Su subárbol izquierdo (claves 1..2): clave 2
Finalmente: clave 1

Así obtenemos un árbol degenerado (una cadena).

Costo del árbol goloso mediante la recurrencia (en cada paso la raíz es la última clave):

cg(0,1) = w(0,1) = 1
cg(0,2) = w(0,2) + cg(0,1) = 3 + 1 = 4
cg(0,3) = w(0,3) + cg(0,2) = 6 + 4 = 10
cg(0,4) = w(0,4) + cg(0,3) = 10 + 10 = 20
cg(0,5) = w(0,5) + cg(0,4) = 15 + 20 = 35

Por lo tanto Cg = 35

Costo del árbol óptimo: probamos cada clave como raíz con c(0,5) = 15 + c(0,k-1) + c(k,5):

Raíz 1: 15 + 0 + c(1,5) = 15 + 0 + 26 = 41
Raíz 2: 15 + c(0,1) + c(2,5) = 15 + 1 + 20 = 36
Raíz 3: 15 + c(0,2) + c(3,5) = 15 + 4 + 13 = 32
Raíz 4: 15 + c(0,3) + c(4,5) = 15 + 10 + 5 = 30
Raíz 5: 15 + c(0,4) + 0 = 15 + 18 + 0 = 33

El mínimo es con la clave 4 como raíz, con el subárbol izquierdo {1,2,3} (c(0,3) = 10) y el derecho {5} (c(4,5) = 5)

por lo tanto Coptimo = 30

 -------
|35 > 30|
 -------

La regla de elegir siempre la clave más buscada no garantiza obtener el árbol óptimo.

Regla 2: elegir la clave que deja más liviano el más pesado de sus dos subárboles
-------

Consideremos las frecuencias: f = (4, 2, 5)

Todas son distintas. Para elegir la raíz, calculamos el máximo entre la suma de las frecuencias del subárbol izquierdo y del derecho (el peso total es 11):

Raíz candidata     Peso izquierdo     Peso derecho     Máximo
-------------------------------------------------------------
1                  0                  7                7
2                  4                  5                5
3                  6                  0                6

El mínimo de los máximos es 5, y solo lo alcanza la clave 2, así que no hay empates. La regla elige la clave 2 como raíz, con la clave 1 como hijo izquierdo y la clave 3 como hijo derecho (los dos subárboles tienen una sola clave, no hay nada más que elegir)

Costo del árbol goloso mediante la recurrencia:

cg(0,3) = w(0,3) + c(0,1) + c(2,3) = 11 + 4 + 5 = 20

=> Cg = 20

Costo del árbol óptimo: probamos cada clave como raíz con c(0,3) = 11 + c(0,k-1) + c(k,3):

Raíz 1: 11 + 0 + c(1,3) = 11 + 0 + 9 = 20
Raíz 2: 11 + c(0,1) + c(2,3) = 11 + 4 + 5 = 20
Raíz 3: 11 + c(0,2) + 0 = 11 + 8 + 0 = 19

donde c(1,3) = 7 + min(5, 2) = 9 y c(0,2) = 6 + min(2, 4) = 8

El óptimo es la clave 3 como raíz, con la clave 1 como raíz de su subárbol izquierdo y la clave 2 como hijo derecho de la clave 1

por ende Coptimo = 19

-----------
| 20 > 19 |
-----------

La segunda regla golosa tampoco garantiza obtener el árbol óptimo

## Inciso B
### Intentar un argumento de intercambio para la regla (i)

Supongamos que tenemos un árbol binario de búsqueda óptimo T cuya raíz es una clave r, y que existe otra clave x ≠ r con la mayor frecuencia de búsqueda.

Queremos construir un árbol T' con x en la raíz y cuyo costo no sea mayor que el de T. En un argumento de intercambio se transforma una solución óptima en otra que conserva la factibilidad y cuyo costo no aumenta.

Primer problema: intercambiar directamente las etiquetas de r y x no garantiza que el árbol siga siendo un árbol binario de búsqueda válido, porque las claves menores que la raíz deben estar en el subárbol izquierdo y las mayores en el derecho. La única forma de subir x conservando el orden es con rotaciones.

Segundo problema (el paso que no se puede escribir): el costo no baja. Si x es hijo izquierdo de su padre p, con subárboles A y B, y C es el subárbol derecho de p, al rotar x sobre p:
- x y todo A suben un nivel
- p y todo C bajan un nivel
- B se queda igual

El cambio de costo es:

costo(T') - costo(T) = - f(x) - w(A) + f(p) + w(C)

Sabemos que f(x) >= f(p), pero w(C) puede ser mucho mayor que w(A), así que no se puede demostrar que el costo no aumenta. Y no es un defecto del argumento: la regla es falsa, como muestra el ejemplo f = (1, 2, 3, 4, 5). La clave más buscada es la 5, pero el mejor árbol con la clave 5 en la raíz cuesta 33, mayor que el óptimo 30.

Por lo tanto no se puede escribir el paso "el costo de T' es a lo sumo el de T", y sin ese paso el argumento de intercambio no funciona.