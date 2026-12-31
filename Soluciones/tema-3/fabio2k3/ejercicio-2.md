# Solución Ejercicio 2

TEnemos:

G = (x1 V x2 V ﹁x3) Ʌ (﹁x1 V x2 V x3)

Definimos:

C1 = (x1 V x2 V ﹁x3)
C2 = (﹁x1 V x2 V x3)

Tenemos n = 3 varaibles y m = 2 cláusulas

=> x1 = F, x2 = T, x3 = F

Por ende:

C1 = F V T V T = T
C2 = T V T V F = T

## Inciso A

Construcción:
-------------

- Tres vértices por cláusula, uno por cada aparición de un literal.
- Los tres vértices de cada cláusula forman un triángulo.
- Se agrega una arista entre apariciones de cláusulas distintias cuando sus literales son opuestos.
- Se busca un conjunto independiente de tamaño m = 2

Construimos el grafo:
----------------------

Para C1: 

V1 = {(1, x1), (1, x2), (1, ﹁x3)}

y para C2: 

V2 = {(2, ﹁x1), (2, x2), (2, x3)}

Las aristas internas son los dos triángulos, las aristas de conflito son: 

((1, x1), (2, ﹁x1)) 

((1, ﹁x3), (2, x3))


Por lo tanto el tamaño de la instancia es: |V| = 3*m = 6

|E| = 3*m + 2 = 8

El tamaño solicitado del conjunto independiente es: k = m = 2

Los literales verdaderos son:

- En C1: x2, ﹁x3
- En C2: ﹁x1, x2

Podemos seleccionar un literal verdadero de cada cláusula, por ejemplo: S = {(1, x2), (2, ﹁x1)}

Es independeinte porque no existe ninguna arista entre esos dos vértices.

Esta asignación permite cuatro conjuntos independientes de tamaño 2:

S1 = {(1, x2), (2, ﹁x1)}
S2 = {(1, x2), (2, x2)}
S3 = {(1, ﹁x3), (2, ﹁x1)}
S4 = {(1, ﹁x3), (2, x2)}

Los 4 representas ejemplos válidos de la misma asignación

## Inciso B

La contrucción utiliza:

- Un triángulo de paleta con vértice T, F, B.
- Dos vértices por variable, xi y ﹁xi conectados entre sí y ambos conectados a B.
- UN gadget de cláusula por cada cláusula, con 6 vértices internos y 12 aristas

El tamaño de la instancia es:

|V| = 3 + 2n + 6m
|V| = 3 + 2(3) + 6(2)
|V| = 21

el número de aristas es 

=> |E| = 3 + 3n + 12m
   |E| = 3 + 3(3) + 12(2)
   |E| = 36

Coloreo  correspondiente a la asignación

Primero, fijamos los colores de la paleta:

| Vértice | Color |
| :--- | :--- |
| T | T |
| F | F |
| B | B |

Los vértices de las variables quedan:

| Literal | Color |
| :--- | :--- |
| x1 | F |
| ﹁x1 | T |
| x2 | T |
| ﹁x2 | F |
| x3 | F |
| ﹁x3 | T |

Ahora coloreamos los dos gadgets de cláusula. Para el gadger, utilizamos los vértices internos p1, q1, r1, p2, q2, r2

Cláusula C1 = (x1 V x2 V ﹁x3)

Sus entredas tienen colores => (a, b, c) = (F, T, T)

UN coloreo válido de sus vértices internos es:

| Vértice | Color |
| :--- | :--- |
| p1 | T |
| q1 | F |
| r1 | B |
| p2 | F |
| q2 | B |
| r2 | T |

Cláusula C2 = (﹁x1 V x2 V x3)

Sus entradas tienen colores => (a, b, c) = (T, T, F)

Un coloreo válido de sus vértices internos es:

| Vértice | Color |
| :--- | :--- |
| p1 | F |
| q1 | B |
| r1 | T |
| p2 | F |
| q2 | B |
| r2 | T |

Los dos gadgets respetan sus 12 aristas y las conexiones con los literales y la paleta. Por tanto, tenemos un 3-coloreo válido de los 21 vértices.

## Inciso C

La construcción utiliza:
- Dos números por variable yi y zi
- Dos números de holgura por cláusula gi y hj
- Una columna por variable y una por cláusula
- Meta 1 en cada columna de variable y meta 4 en cada columna de clásula

Por tanto tenemos: 2n + 3m = 2(3) + 2(2) = 10 NÚMEROS   

Cada número tiene: n + m = 3 + 2 = 5 dígitos

La meta tiene los dígitos T = 11144

Construcción de la tabla
-------------------------

Las columnas representas (x1, x2, x3,C1, C2)

| Número | x1 | x2 | x3 | C1 | C2 | Valor decimal |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| y1 | 1 | 0 | 0 | 1 | 0 | 10100 |
| z1 | 1 | 0 | 0 | 0 | 1 | 10001 |
| y2 | 0 | 1 | 0 | 1 | 1 | 01011 |
| z2 | 0 | 1 | 0 | 0 | 0 | 01000 |
| y3 | 0 | 0 | 1 | 0 | 1 | 00101 |
| z3 | 0 | 0 | 1 | 1 | 0 | 00110 |
| g1 | 0 | 0 | 0 | 1 | 0 | 00010 |
| h1 | 0 | 0 | 0 | 2 | 0 | 00020 |
| g2 | 0 | 0 | 0 | 0 | 1 | 00001 |
| h2 | 0 | 0 | 0 | 0 | 2 | 00002 |
| Meta | 1 | 1 | 1 | 4 | 4 | 11144 |

Solución correspondiente a la asignación

La regla de selección es:
- Si xi es verdadero, seleccionamos yi.
- Si xi es Falso, seleccionamos zi

Como: X1 = F, x2 = T, x3 = F

=> seleccionamos: {z1, y2, z3}

Ahora calculamos las columnas de las cláusulas:

- Para C1

t1 = 0 + 1 + 1 = 2

- Para C2 

t2 = 1 + 1 + 0 = 2

Como ambas suman 2, seleccionamos h_1 y h_2, que aportan 2 unidades cada una.

Por tanto el subconjunto solución es: S = {z1, y2, z3, h1, h2}

Chequeamos la suma => 10001 + 1011 + 110 + 20 + 2 = 11144

Por tanto T = 11144

Las holguras son:
-----------------

| Cláusula | Suma de literales tj | Holgura seleccionada | Total |
| :--- | :--- | :--- | :--- |
| C1 | 2 | h1 = 2 | 4 |
| C2 | 2 | h2 = 2 | 4 |

Comparación final
------------------

| Instancia | Tamaño | Solución para la asignación |
| :--- | :--- | :--- |
| Conjunto independiente | 6 vértices, 8 aristas | Independiente de tamaño 2 |
| 3-coloración | 21 vértices, 36 aristas | Coloreo de 21 vértices |
| Suma de subconjuntos | 10 números de 5 dígitos | Subconjunto de 5 números |


¿En cuál de las tres instancias hay más de una solución para esa misma asignación?
-----------------------------------------------------------------------------------

Hay más de una solución en las instancias de conjunto independiente y 3-coloración.

- Conjunto independiente: existen cuatro maneras de elegir un literal verdadero de cada cláusula, manteniendo la independencia.

- 3-coloración: los gadgets permiten distintos coloreos internos para las mismas entradas. En nuestra asignación, el primer gadget admite 4 coloreos internos y el segundo admite 2. Por tanto, existen 4*2=8 combinaciones de coloreos internos para los literales y la paleta fijados.

- Suma de subconjuntos: la solución es única para esta asignación. Las columnas de variables obligan a elegir exactamente un número entre yi, zi, y las columnas de cláusulas, al tener tj = 2, obligan a seleccionar hj.

Por lo tanto la respuesta es: conjnuto independiente y 3-coloración