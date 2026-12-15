# Ejercicio 7: el goloso para el conjunto independiente en un árbol

## Enunciado

**[entrada que rompe]** (capítulos 10 y 11) Para el conjunto independiente de peso
máximo en un árbol se propone el goloso "toma el vértice de mayor peso, borra a sus
vecinos y repite". (a) En un camino de tres vértices, encuentra los conjuntos $A$ y
$B$ donde falla (I3), construye los pesos del Teorema 2 del capítulo 10, y compara
lo que da el goloso con lo que da la recurrencia del capítulo 11, §3. (b) Construye
una familia de árboles donde el goloso obtiene una fracción del óptimo tan chica como
se quiera. (c) Las estrellas no atraparon el error plantado del capítulo 11, §5.
¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?

## Respuesta corta

- **(a)** En el camino $a - b - c$ el único par que rompe (I3) es $A = \{b\}$, $B = \{a, c\}$. Los
  pesos del Teorema 2 son $w(b) = 3$ y $w(a) = w(c) = 2$. El goloso toma $b$ y termina con peso 3.
  La recurrencia $\text{tom}/\text{no}$ da 4, con $\{a, c\}$.
- **(b)** La estrella de $k$ hojas de peso 1 con el centro de peso 2. El goloso toma el centro y
  obtiene 2; el óptimo son las hojas, con peso $k$. La razón $2/k$ tiende a 0.
- **Lo que hace falta para eso:** grado grande. Demostramos que el goloso siempre obtiene al
  menos $1/\Delta$ del óptimo, con $\Delta$ el grado máximo. En un camino nunca baja de la mitad.
  Toda familia con razón tendiendo a 0 necesita grado no acotado, y la estrella es la más simple.
- **(c)** Sí, las estrellas lo atrapan: son justamente la familia de (b), y con pesos al azar de
  1 a 9 lo hacen fallar en el 16,4 % de los casos. El error plantado del capítulo 11 olvida un
  caso que solo existe en profundidad (dejar fuera a un vértice **y** a su hijo). El goloso
  olvida uno que existe en anchura (un vértice pesado que bloquea a muchos vecinos livianos). La
  estrella tiene toda la anchura y nada de profundidad.

## Modelo

- **Entrada:** un árbol de $n$ vértices con pesos $w(v) \ge 0$.
- **Independiente:** un conjunto de vértices sin dos vecinos. Queremos el de mayor peso total.
- **El sistema de independencia:** $E$ son los vértices e $\mathcal I$ los conjuntos
  independientes. Cumple (I1), porque $\emptyset$ no tiene vecinos, y (I2), porque quitar
  vértices no crea vecinos.
- **El goloso es el de siempre.** "Toma el vértice vivo de mayor peso y borra a sus vecinos"
  es lo mismo que recorrer los vértices de mayor a menor peso y agregar cada uno si no tiene un
  vecino ya elegido. Un vértice borrado es exactamente uno que, al llegarle el turno, ya tiene un
  vecino elegido. Así que es el goloso del capítulo 10 sobre $(E, \mathcal I)$, y el Teorema 2
  se le aplica tal cual.

La implementación, con la recurrencia exacta y la fuerza bruta, está en
[`codigo/ej07_goloso_arbol.py`](codigo/ej07_goloso_arbol.py).

## (a) El camino de tres vértices

Los independientes del camino $a - b - c$ son
$$\mathcal I = \{\emptyset, \{a\}, \{b\}, \{c\}, \{a, c\}\}.$$

**Dónde falla (I3).** Hace falta $|A| < |B|$, y el único independiente de tamaño 2 es
$B = \{a, c\}$. Con $A = \{a\}$ o $A = \{c\}$ se puede agregar el otro extremo, y con $A = \emptyset$
cualquiera. Con $A = \{b\}$, en cambio, $B \setminus A = \{a, c\}$, y ni $\{a, b\}$ ni $\{b, c\}$ son
independientes. **El único par es $A = \{b\}$, $B = \{a, c\}$** (el script lo confirma enumerando
todos los pares).

**Los pesos del Teorema 2.** Con $a = |A| = 1$, el Teorema 2 pone peso $a + 2 = 3$ en $A$, peso
$a + 1 = 2$ en $B \setminus A$ y 0 en el resto, que aquí no hay:
$$w(a) = 2, \qquad w(b) = 3, \qquad w(c) = 2.$$

**Lo que da el goloso.** Toma $b$, el más pesado, y borra a sus vecinos $a$ y $c$. No queda
nada: **peso 3**.

**Lo que da la recurrencia.** Enraizamos en $a$, así que $b$ es hijo de $a$ y $c$ es hijo de $b$.
La recurrencia es
$$\text{tom}(v) = w(v) + \sum_{c} \text{no}(c), \qquad \text{no}(v) = \sum_{c} \max\big(\text{tom}(c), \text{no}(c)\big).$$
De la hoja hacia la raíz:

| vértice | $w$ | $\text{tom}$ | $\text{no}$ |
|:---:|:---:|:---:|:---:|
| $c$ (hoja) | 2 | 2 | 0 |
| $b$ | 3 | $3 + 0 = 3$ | $\max(2, 0) = 2$ |
| $a$ (raíz) | 2 | $2 + 2 = 4$ | $\max(3, 2) = 3$ |

La respuesta es $\max(4, 3) = $ **4**, con el conjunto $\{a, c\}$. La cuenta del Teorema 2 lo
predecía: $w(B) - a(a + 2) = |A \cap B| + 1 = 1$, o sea, el goloso pierde 1.

![Izquierda: el camino con pesos 2, 3, 2; el goloso toma el 3 y el óptimo los dos 2. Derecha: una estrella de 6 hojas de peso 1 con centro de peso 2; el goloso toma el centro y el óptimo las seis hojas.](codigo/figuras/ej07_contraejemplos.svg)

## (b) Una familia donde la razón tiende a cero

> **Proposición 1.** En la estrella $S_k$, con $k \ge 2$ hojas de peso 1 y el centro de peso 2, el goloso obtiene 2 y el óptimo es $k$. La razón $2/k$ tiende a 0.

*Demostración.* El centro es el único vértice más pesado, así que el goloso lo toma primero.
Sus vecinos son todas las hojas, que se borran, y no queda nada: peso 2. Las $k$ hojas no son
vecinas entre sí, así que forman un independiente de peso $k$. Ninguno pesa más: un
independiente que contiene al centro no contiene hojas y pesa 2, y uno sin el centro pesa a lo
sumo $k$. Como $k \ge 2$, el óptimo es $k$. $\square$

Para una fracción menor que $\varepsilon$ basta $k > 2/\varepsilon$. Con el centro de peso $1 + \delta$
la razón es $(1 + \delta)/k$, que se acerca a $1/k$.

### Por qué tiene que ser una estrella: la cota $1/\Delta$

¿Hacía falta un vértice de grado grande? Sí.

> **Proposición 2.** En un árbol (de hecho, en cualquier grafo) con pesos no negativos y grado máximo $\Delta \ge 1$, el goloso obtiene al menos $1/\Delta$ del óptimo: $\text{OPT} \le \Delta \cdot w(\text{goloso})$.

*Demostración.* Sea $O$ un independiente óptimo y $G$ lo que toma el goloso. A cada $u \in O$
le asignamos un vértice de $G$:

- si $u \in G$, se le asigna a sí mismo;
- si no, $u$ fue borrado cuando el goloso tomó un vecino $v$. En ese momento $u$ estaba vivo y
  el goloso eligió al más pesado de los vivos, así que $w(u) \le w(v)$. Se le asigna $v$.

Ahora miramos cuánto peso recibe cada $v \in G$. Si $v \in O$, ningún vecino de $v$ está en $O$,
porque $O$ es independiente, así que solo recibe a sí mismo: $w(v)$. Si $v \notin O$, recibe a lo
sumo a sus $\deg(v) \le \Delta$ vecinos, cada uno de peso $\le w(v)$: a lo sumo $\Delta\, w(v)$.
Sumando sobre $v \in G$, $w(O) \le \Delta \cdot w(G)$. $\square$

La cota es ajustada: la estrella con centro $1 + \delta$ tiene $\Delta = k$ y razón $(1 + \delta)/k$.
Y dice dónde buscar. **En un camino ($\Delta = 2$) el goloso siempre obtiene al menos la mitad.**
El camino $8 - 9 - 8$ da $9/16 = 0{,}5625$, cerca de $1/2$, y en 20 000 caminos al azar la peor
razón medida es $0{,}667$. Una familia con razón tendiendo a 0 necesita grado no acotado.

![Razón goloso/óptimo en escala logarítmica para la estrella de k hojas: la recta roja 2/k queda siempre por encima de la recta punteada 1/k, la cota de la Proposición 2.](codigo/figuras/ej07_razon.svg)

## (c) ¿Lo atrapan las estrellas?

**Sí.** La familia de (b) son estrellas. Con pesos al azar de 1 a 9 en estrellas de 10 vértices,
el goloso falla en el 16,4 % de los casos: cada vez que el centro es el más pesado pero las
hojas suman más. El error plantado del capítulo 11 no falla en ninguna.

| árboles de 10 vértices, pesos 1..9 | goloso | recurrencia con error |
|:---|---:|---:|
| estrellas | 16,4 % | 0,0 % |
| caminos | 31,1 % | 52,9 % |
| al azar | 37,5 % | 67,9 % |

**Por qué la respuesta es distinta.** Cada error olvida un caso, y una batería solo lo atrapa
si contiene entradas donde ese caso es necesario.

- **El error plantado** escribe $\text{no}(v) = \sum_c \text{tom}(c)$: si no toma $v$, toma a todos
  sus hijos. Olvida que el óptimo puede dejar fuera a un vértice **y** a su hijo, para tomar algo
  más abajo. Eso necesita profundidad: al menos tres niveles. En una estrella las únicas opciones
  que valen la pena son el centro solo o todas las hojas, porque dejar fuera al centro y a una
  hoja nunca ayuda (la hoja se puede agregar sin conflicto). La variante con error compara
  justamente esas dos opciones, así que en una estrella acierta siempre.
- **El goloso** olvida que varios vecinos livianos pueden sumar más que un vértice pesado. Eso
  necesita **grado**, no profundidad: es el par de (a) con $|B|$ tan grande como se quiera,
  $A = \{\text{centro}\}$ y $B = \{\text{hojas}\}$. La estrella es la entrada que maximiza el grado,
  y por la Proposición 2 es en grado donde el goloso pierde.

Dicho de otro modo: la estrella es el árbol más ancho y menos profundo. Atrapa los errores que
viven en la anchura y deja pasar los que viven en la profundidad. Los caminos son lo contrario
(grado 2, máxima profundidad): atrapan el error plantado más que el goloso, que en un camino
nunca baja de la mitad.

## Casos de prueba

[`codigo/ej07_goloso_arbol.py`](codigo/ej07_goloso_arbol.py) comprueba con `assert`, sobre 3000
árboles al azar (formas al azar, caminos y estrellas, de hasta 12 vértices, pesos de 1 a 9):

1. **La recurrencia** coincide con la fuerza bruta sobre los $2^n$ subconjuntos.
2. **El goloso** devuelve un independiente y cumple $w(G) \le \text{OPT} \le \Delta \cdot w(G)$, la
   Proposición 2.
3. **La familia:** para $k = 2, \dots, 199$, el goloso da 2 y el óptimo $k$.

Salida del script:

```
pruebas: todas pasan (dp = fuerza bruta; goloso <= óptimo <= Delta * goloso)

independientes del camino a - b - c: ['a', 'ac', 'b', 'c', '∅']
pares (A, B) con |A| < |B| donde falla (I3): [('b', 'ac')]
pesos del Teorema 2: {'a': 2, 'b': 3, 'c': 2}
goloso toma ['b']: peso 3
recurrencia (raíz en a): tom = [4, 3, 2], no = [3, 2, 0], óptimo = 4

Familia: estrella con k hojas de peso 1 y centro de peso 2
     k  goloso  óptimo    razón  1/Delta
     2       2       2   1,0000   0,5000
     4       2       4   0,5000   0,2500
     8       2       8   0,2500   0,1250
    16       2      16   0,1250   0,0625
    64       2      64   0,0312   0,0156
   256       2     256   0,0078   0,0039
  1024       2    1024   0,0020   0,0010

caminos (Delta = 2): peor razón en 20000 caminos al azar de 10 vértices: 0,667
  camino 8 - 9 - 8: goloso 9, óptimo 16, razón 0,562

Porcentaje de fallos, 2000 árboles de 10 vértices con pesos 1..9:
    forma   goloso  dp con error
 estrella    16,4 %         0,0 %
   camino    31,1 %        52,9 %
     azar    37,5 %        67,9 %
```

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej07_goloso_arbol.py
python3 codigo/ej07_figuras.py
```

## Conclusión

Los independientes de un árbol forman un sistema de independencia que no es matroide, y el
camino de tres vértices basta para verlo: $A = \{b\}$ no se puede agrandar con nada de
$B = \{a, c\}$. Los pesos del Teorema 2 (3 en el centro, 2 en los extremos) hacen que el goloso
obtenga 3 donde la recurrencia obtiene 4. Las estrellas llevan la pérdida tan lejos como se
quiera, razón $2/k$, y no hay otra manera: el goloso siempre obtiene al menos $1/\Delta$ del
óptimo. Por eso las estrellas lo atrapan y no atrapan al error plantado del capítulo 11. Cada
error vive en una forma distinta del árbol (este en la anchura, aquel en la profundidad), y una
batería de pruebas solo ve los errores que viven en las formas que contiene.
