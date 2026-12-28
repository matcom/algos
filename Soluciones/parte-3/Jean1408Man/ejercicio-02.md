# Ejercicio 2: una fórmula, tres instancias

## Enunciado

Sea $\varphi = (x_1 \lor x_2 \lor \lnot x_3) \land (\lnot x_1 \lor x_2 \lor x_3)$. Construye las tres instancias: el grafo de conjunto independiente del capítulo 18, §2, el grafo de 3-coloración del capítulo 18, §8, y la tabla de suma de subconjuntos del capítulo 19, §8. Da el tamaño de cada una. Para la asignación $x_1 = x_3 = $ falso, $x_2 = $ verdadero, escribe la solución que le corresponde en cada instancia: el independiente, el coloreo y el subconjunto con sus holguras. ¿En cuál de las tres instancias hay más de una solución para esa misma asignación? (17, 18, 19)

## Respuesta corta

| Instancia | Tamaño | Solución para $x_1 = x_3 = $ falso, $x_2 = $ verdadero | Soluciones para esa asignación |
|:---|:---|:---|---:|
| Conjunto independiente | 6 vértices, 8 aristas, $k = 2$ | $x_2$ de la cláusula 1 y $x_2$ de la cláusula 2 (una de cuatro) | 4 |
| 3-coloración | 21 vértices, 36 aristas | literales coloreados según la asignación, más los 6 vértices internos de cada cláusula | 8 con la paleta fija |
| Suma de subconjuntos | 10 números de 5 dígitos, meta 11144 | $z_1, y_2, z_3, h_1, h_2$ | 1 |

**Hay más de una solución en las dos instancias de grafos**, el conjunto independiente (4) y la coloración (8). La suma de subconjuntos tiene exactamente una: las holguras son únicas.

## La fórmula y la asignación

Escribimos $x_i$ como $i$ y $\lnot x_i$ como $-i$: $\varphi = [1, 2, -3], [-1, 2, 3]$. Tiene $n = 3$ variables y $m = 2$ cláusulas, cada una con tres literales sobre variables distintas, como pide el capítulo 17.

La asignación $x_1 = $ falso, $x_2 = $ verdadero, $x_3 = $ falso la cumple. En cada cláusula hay dos literales verdaderos:

- cláusula 1, $(x_1 \lor x_2 \lor \lnot x_3)$: $x_1$ es falso, $x_2$ y $\lnot x_3$ son verdaderos;
- cláusula 2, $(\lnot x_1 \lor x_2 \lor x_3)$: $\lnot x_1$ y $x_2$ son verdaderos, $x_3$ es falso.

Escribimos $t_j$ para la cantidad de literales verdaderos de la cláusula $j$. Aquí $t_1 = t_2 = 2$. Esto es lo que decide cuántas soluciones aparecen en cada instancia. El script prueba las 8 asignaciones: 6 cumplen $\varphi$ (la fórmula solo falla con $x = (F, F, V)$ y con $x = (V, F, F)$).

El código de las tres construcciones, que reproduce el de los capítulos, está en [`codigo/ej02_tres_instancias.py`](codigo/ej02_tres_instancias.py).

## 1. El grafo de conjunto independiente

**Construcción.** Un vértice $(j, i)$ por cada aparición $i$ de la cláusula $j$, un triángulo por cláusula, y una arista entre apariciones de cláusulas distintas cuando sus literales son opuestos. Se pide un independiente de tamaño $k = m = 2$.

**Tamaño.** $3m = 6$ vértices. Los triángulos aportan $3m = 6$ aristas. Los literales opuestos entre cláusulas distintas son solo dos pares: $x_1$ con $\lnot x_1$ y $\lnot x_3$ con $x_3$. El literal $x_2$ aparece sin negar en las dos cláusulas, y no genera arista. En total hay **8 aristas**.

![El grafo de conjunto independiente de phi. Dos triángulos, uno por cláusula, con vértices x1, x2, no x3 y no x1, x2, x3. Dos aristas rojas discontinuas unen x1 con no x1 y no x3 con x3. Los dos vértices x2 están resaltados.](codigo/figuras/ej02_independiente.svg)

**Solución para la asignación.** Hay que elegir, en cada cláusula, **una** aparición de un literal verdadero. Con $t_1 = t_2 = 2$ hay dos opciones por cláusula:

- cláusula 1: $x_2$ o $\lnot x_3$;
- cláusula 2: $\lnot x_1$ o $x_2$.

Ninguna combinación tiene una arista de conflicto: las dos aristas rojas unen un literal con su opuesto, y todos los elegidos son verdaderos con la asignación, así que no hay dos opuestos entre ellos. Una de las cuatro soluciones es $\{x_2$ de la cláusula 1, $x_2$ de la cláusula 2$\}$, la resaltada en la figura. Las otras tres son $\{x_2, \lnot x_1\}$, $\{\lnot x_3, x_2\}$ y $\{\lnot x_3, \lnot x_1\}$.

**Cuántas hay.** Para una asignación que cumple, las soluciones que la leen son $\prod_j t_j$. Aquí $2 \cdot 2 = 4$, y el script las enumera. En total el grafo tiene 7 independientes de tamaño 2, y algunos sirven para varias asignaciones (por ejemplo $\{x_2, x_2\}$ lee 4 de las 6 asignaciones que cumplen).

## 2. El grafo de 3-coloración

**Construcción.** Un triángulo de paleta $T, F, B$. Para cada variable, un triángulo $x_i, \lnot x_i, B$. Para cada cláusula, un gadget de 6 vértices internos y 12 aristas, conectado a los tres vértices de sus literales y a $F$ y $B$.

**Tamaño.** $3 + 2n + 6m = 3 + 6 + 12 = $ **21 vértices** y $3 + 3n + 12m = 3 + 9 + 24 = $ **36 aristas**. El script comprueba que el grafo construido tiene esas cantidades.

![El grafo de 3-coloración de phi, con el triángulo de la paleta T, F, B a la izquierda, los seis vértices de literales en el centro y los dos gadgets de cláusula a la derecha. Los vértices están coloreados con el coloreo que lee la asignación.](codigo/figuras/ej02_coloracion.svg)

**Solución para la asignación.** Los literales toman el color de su valor: $x_1$ falso es del color de $F$, y $\lnot x_1$ del de $T$, y así con los demás.

| Literal | $x_1$ | $\lnot x_1$ | $x_2$ | $\lnot x_2$ | $x_3$ | $\lnot x_3$ |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| Color | $F$ | $T$ | $T$ | $F$ | $F$ | $T$ |

La cláusula 1 recibe los colores $(a, b, c) = (F, T, T)$ y la cláusula 2 recibe $(T, T, F)$. Un coloreo de los vértices internos, el primero que encuentra la enumeración, es:

| Cláusula | $p_1$ | $q_1$ | $r_1$ | $p_2$ | $q_2$ | $r_2$ |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | $T$ | $F$ | $B$ | $F$ | $B$ | $T$ |
| 2 | $F$ | $B$ | $T$ | $F$ | $B$ | $T$ |

En las dos cláusulas la salida $r_2$ es $T$, distinto de $F$ y de $B$, que son sus vecinos de la paleta: eso es lo que exige el lema 5 del libro.

**Cuántas hay.** Con la paleta fija y los literales fijos por la asignación, las dos cláusulas se colorean de manera independiente, porque sus vértices internos solo comparten con la otra cláusula los vértices de paleta y de literales, que están fijos. La enumeración de los $3^6 = 729$ coloreos internos da:

| Cláusula | Colores de $(a, b, c)$ | Coloreos internos |
|:---|:---|---:|
| 1 | $(F, T, T)$ | 4 |
| 2 | $(T, T, F)$ | 2 |

Entonces hay $4 \cdot 2 = $ **8** coloreos que leen la asignación. Un conteo por retroceso sobre el grafo completo de 21 vértices da el mismo 8. Si no se fija cuál color es $T$, $F$ y $B$, hay $3! = 6$ maneras de nombrar la paleta y el total es $6 \cdot 8 = 48$. Las 48 se agrupan en las mismas 8 soluciones, que solo difieren en cómo se llaman los colores.

Que una cláusula tenga 4 coloreos y la otra 2 no es casualidad: la cantidad depende de **cuáles** literales son verdaderos y en qué posición, no solo de cuántos. Aquí las dos cláusulas tienen dos literales verdaderos, y aun así los patrones $(F, T, T)$ y $(T, T, F)$ dejan 4 y 2 coloreos.

## 3. La tabla de suma de subconjuntos

**Construcción.** Cinco columnas, tres de variables y dos de cláusulas, en base 10. Por variable, dos números $y_i$ (literal $x_i$) y $z_i$ (literal $\lnot x_i$); por cláusula, dos holguras $g_j$ (con un 1) y $h_j$ (con un 2). La meta tiene un 1 en cada columna de variable y un 4 en cada columna de cláusula.

**Tamaño.** $2n + 2m = $ **10 números** de $n + m = $ **5 dígitos**, y la meta $T = 11144$.

| Número | $x_1$ | $x_2$ | $x_3$ | $C_1$ | $C_2$ | Valor |
|:---|:---:|:---:|:---:|:---:|:---:|---:|
| $y_1$ | 1 | 0 | 0 | 1 | 0 | 10010 |
| $z_1$ | 1 | 0 | 0 | 0 | 1 | 10001 |
| $y_2$ | 0 | 1 | 0 | 1 | 1 | 1011 |
| $z_2$ | 0 | 1 | 0 | 0 | 0 | 1000 |
| $y_3$ | 0 | 0 | 1 | 0 | 1 | 101 |
| $z_3$ | 0 | 0 | 1 | 1 | 0 | 110 |
| $g_1$ | 0 | 0 | 0 | 1 | 0 | 10 |
| $h_1$ | 0 | 0 | 0 | 2 | 0 | 20 |
| $g_2$ | 0 | 0 | 0 | 0 | 1 | 1 |
| $h_2$ | 0 | 0 | 0 | 0 | 2 | 2 |
| **Meta** | 1 | 1 | 1 | 4 | 4 | **11144** |

**Solución para la asignación.** La asignación elige $z_1$ (porque $x_1$ es falso), $y_2$ (porque $x_2$ es verdadero) y $z_3$ (porque $x_3$ es falso). Esos tres números suman $1, 1, 1$ en las columnas de variable, y en las de cláusula suman:

- columna $C_1$: $z_1$ aporta 0, $y_2$ aporta 1, $z_3$ aporta 1, así que $t_1 = 2$;
- columna $C_2$: $z_1$ aporta 1, $y_2$ aporta 1, $z_3$ aporta 0, así que $t_2 = 2$.

Falta $4 - t_j = 2$ en cada columna de cláusula. El 2 es la holgura $h_j$ sola: ni $g_j$ (que da 1) ni $g_j + h_j$ (que da 3) sirven. Así que se agregan $h_1$ y $h_2$.

El subconjunto es $\{z_1, y_2, z_3, h_1, h_2\}$ y suma $10001 + 1011 + 110 + 20 + 2 = 11144 = T$.

**Cuántas hay.** Hay **una sola**. Las holguras $g_j, h_j$ valen 1 y 2, y las sumas posibles de subconjuntos de $\{1, 2\}$ son 0, 1, 2 y 3: cada valor de $4 - t_j \in \{1, 2, 3\}$ se escribe de una única manera. La suma no tiene acarreos, así que cada columna se resuelve por separado y la elección de holguras queda determinada. El script cuenta los subconjuntos que suman $T$: son 6, uno por cada asignación que cumple $\varphi$, y para la asignación dada hay exactamente uno.

## ¿En cuál hay más de una solución para esa misma asignación?

**En el conjunto independiente (4) y en la 3-coloración (8, o 48 si la paleta no está fija).** No en la suma de subconjuntos (1).

La razón de cada una es distinta:

- **Independiente:** el conjunto elige **un** testigo por cláusula, y una cláusula con dos literales verdaderos tiene dos testigos posibles. El conteo es $\prod_j t_j = 2 \cdot 2 = 4$. La reducción no elige cuál testigo, solo exige uno.
- **Coloración:** los vértices internos del gadget tienen margen. El gadget solo garantiza (lema 4) que con entradas $F, F$ la salida sea $F$ y que, si alguna entrada es $T$, **pueda** ser $T$. No obliga a que calcule la función: con entradas $T$ y $F$ la salida puede ser $F$ o $B$. Por eso hay varios coloreos del interior, 4 en la cláusula 1 y 2 en la 2.
- **Suma de subconjuntos:** la tabla reduce cada restricción a **una igualdad de dígitos**, y las holguras con valores 1 y 2 forman un sistema que determina qué se necesita. La reducción es una biyección entre asignaciones que cumplen y subconjuntos que suman $T$ (6 y 6), y el libro lo deja como ejercicio 5 del capítulo 19.

**Qué significa esto.** Las tres reducciones son correctas porque preservan la **existencia** de solución: $\varphi$ es satisfacible si y solo si la instancia tiene una. Ninguna promete preservar el **número** de soluciones, y de hecho solo la de suma lo hace. Una reducción que preserva el conteo se llama parsimoniosa, y la de suma lo es en este caso.

## Casos de prueba

[`codigo/ej02_tres_instancias.py`](codigo/ej02_tres_instancias.py) comprueba con `assert`:

1. que la asignación cumple $\varphi$ con $t_1 = t_2 = 2$;
2. que el grafo de coloración tiene $3 + 2n + 6m$ vértices y $3 + 3n + 12m$ aristas (el del independiente se cuenta e imprime: 6 y 8);
3. que para **cada una de las 8 asignaciones**, la instancia de coloración con paleta y literales fijos tiene coloreo si y solo si la asignación cumple $\varphi$, y que cada independiente de tamaño 2 lee alguna asignación que cumple, y toda asignación que cumple tiene alguno;
4. que el número de coloreos que leen la asignación, contado por retroceso sobre el grafo de 21 vértices, es el producto 4 · 2;
5. que el subconjunto elegido suma exactamente $T$, y que el número de subconjuntos que suman $T$ es igual al de asignaciones que cumplen (6).

Salida del script:

```
asignación x1 = F, x2 = V, x3 = F; literales verdaderos por cláusula: [2, 2]
asignaciones que cumplen phi: 6 de 8

[independiente] 6 vértices, 8 aristas (6 de triángulos, 2 de conflicto), k = 2
  aristas de conflicto: [((0, 0), (1, 0)), ((0, 2), (1, 2))]
  independientes de tamaño 2: 7; los que leen la asignación dada: 4
    [(1, 2), (2, -1)]
    [(1, 2), (2, 2)]
    [(1, -3), (2, -1)]
    [(1, -3), (2, 2)]

[3-coloración] 21 vértices, 36 aristas (fórmula del libro: 21 y 36)
  colores de los literales: {1: 'F', -1: 'T', 2: 'T', -2: 'F', 3: 'F', -3: 'T'}
  cláusula 1: literales (F, T, T) -> 4 coloreos de los 6 vértices internos
  cláusula 2: literales (T, T, F) -> 2 coloreos de los 6 vértices internos
  coloreos que extienden la asignación (paleta fija): 8 = 4 x 2
  con la paleta sin fijar, multiplicar por 3! = 48

[suma] 10 números de 5 dígitos, meta 11144 (dígitos [1, 1, 1, 4, 4])
  subconjuntos que suman T: 6 (asignaciones que cumplen: 6)
  columnas de cláusula con la asignación: [2, 2]; elegidas: ['z1', 'y2', 'z3', 'h1', 'h2']
  suma de las elegidas: 11144; subconjuntos que leen esta asignación: 1
```

(La salida completa también lista los 10 números y la tabla por asignación.)

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej02_tres_instancias.py
python3 codigo/ej02_figuras.py
```

## Conclusión

Para $\varphi$ las tres reducciones producen un grafo de 6 vértices y 8 aristas con $k = 2$, un grafo de 21 vértices y 36 aristas, y 10 números de 5 dígitos con meta 11144. La asignación $x_1 = x_3 = $ falso, $x_2 = $ verdadero se lee como un independiente $\{x_2, x_2\}$, un coloreo con los literales $F, T, T, F, F, T$ y un subconjunto $\{z_1, y_2, z_3, h_1, h_2\}$. Hay más de una solución para esa asignación en el grafo de independiente (4) y en el de coloración (8); en la suma hay una sola, porque las holguras 1 y 2 completan cada columna de una única manera.
