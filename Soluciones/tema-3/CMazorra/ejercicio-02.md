# Ejercicio 2. Una fórmula de 3-SAT en tres reducciones

> **[traza]** (capítulos 17, 18 y 19) Sea
> $\varphi=(x_1\lor x_2\lor\lnot x_3)\land(\lnot x_1\lor x_2\lor x_3)$.
> Construye las tres instancias: el grafo de conjunto independiente del
> capítulo 18, §2, el grafo de 3-coloración del capítulo 18, §8, y la tabla
> de suma de subconjuntos del capítulo 19, §8. Da el tamaño de cada una.
> Para la asignación $x_1=x_3=$ falso, $x_2=$ verdadero, escribe la solución
> que le corresponde en cada instancia: el independiente, el coloreo y el
> subconjunto con sus holguras. ¿En cuál de las tres instancias hay más de
> una solución para esa misma asignación?

## Resumen

El grafo de conjunto independiente tiene 6 vértices y 8 aristas, con tamaño
pedido 2. El de 3-coloración tiene 21 vértices y 36 aristas. La tabla de suma
de subconjuntos tiene 10 números en 5 columnas y meta $11144$. La asignación
dada admite 4 independientes, 8 coloreos con la paleta fija y un único
subconjunto que suma la meta.

[Capítulo 17. 3-SAT (§10)](../../../Lectures/2026/17-cook-levin/notas.md) ·
[Capítulo 18. Reducciones a grafos (§§2 y 6–8)](../../../Lectures/2026/18-reducciones-grafos/notas.md) ·
[Capítulo 19. Reducciones a números (§§8–9)](../../../Lectures/2026/19-reducciones-numeros/notas.md)

## 1. Conjunto independiente

Sean $C_1$ y $C_2$ las cláusulas en el orden dado. Ambas tienen tres
literales sobre variables distintas, como pide el capítulo 17, §10.
Con la asignación $(F,T,F)$, sus literales tienen valores $(F,T,T)$ y
$(T,T,F)$, respectivamente.

Siguiendo el capítulo 18, §2, denotamos por $v_{ji}$ la aparición en la
posición $i$ de la cláusula $C_j$, con $j$ e $i$ contados desde 1.
Formamos los triángulos $(v_{11},v_{12},v_{13})$ y
$(v_{21},v_{22},v_{23})$. Entre triángulos agregamos las aristas
$v_{11}v_{21}$, por $x_1$ y $\lnot x_1$, y $v_{13}v_{23}$, por
$\lnot x_3$ y $x_3$. Así quedan **6 vértices y 8 aristas**.
El tamaño pedido es $k=2$.

Un testigo es $\{v_{12},v_{22}\}$. Los dos vértices representan $x_2$
en cláusulas distintas y pueden elegirse juntos. En general, podemos
tomar cualquiera de $\{v_{12},v_{13}\}$ y cualquiera de
$\{v_{21},v_{22}\}$. Son $2\cdot2=4$ independientes compatibles con
la asignación, pues toda arista entre cláusulas une literales opuestos
y dos literales verdaderos no pueden ser opuestos.

## 2. 3-coloración

Usamos la paleta $T,F,B$ y un triángulo $(x_i,\lnot x_i,B)$ por variable.
Para cada cláusula ponemos una copia del gadget de los capítulos 18,
§§7–8. En cada copia hay dos triángulos $(p_1,q_1,r_1)$ y
$(p_2,q_2,r_2)$. Conectamos $p_1$ al primer literal, $q_1$ al segundo,
$p_2$ a $r_1$, $q_2$ al tercer literal y $r_2$ a $F$ y $B$.
La paleta y los vértices de literales se comparten entre las copias.
Hay $3+2\cdot3+6\cdot2=\mathbf{21}$ vértices y
$3+3\cdot3+12\cdot2=\mathbf{36}$ aristas.

Fijamos el color de cada vértice de la paleta al color de su nombre.
Los vértices $x_1,x_2,x_3$ reciben $F,T,F$ y sus opuestos reciben
$T,F,T$. Un coloreo de los vértices que faltan es el siguiente.

| Cláusula | Entradas $(a,b,c)$ | $p_1$ | $q_1$ | $r_1$ | $p_2$ | $q_2$ | $r_2$ |
|---|---|---|---|---|---|---|---|
| $C_1$ | $(F,T,T)$ | $B$ | $F$ | $T$ | $F$ | $B$ | $T$ |
| $C_2$ | $(T,T,F)$ | $F$ | $B$ | $T$ | $F$ | $B$ | $T$ |

Cada triángulo usa los tres colores. Además, $p_1,q_1,p_2,q_2$ tienen
colores distintos de sus entradas respectivas y $r_2=T$ difiere de
sus dos vecinos en la paleta.

Para contar los coloreos, fijamos $r_2=T$ como exige el gadget. En $C_1$,
si $r_1=T$ hay una forma de colorear el primer triángulo y dos para el
segundo. Si $r_1=F$ o $r_1=B$, hay una forma para cada triángulo en
cada caso. En efecto, $p_1$ evita $F$, $q_1$ evita $T$ y, en el segundo
triángulo, los colores $F,B$ de $p_2,q_2$ solo pueden intercambiarse
cuando ambos evitan $T$. Así salen $2+1+1=4$ coloreos de $C_1$.
En $C_2$, las dos entradas $T,T$ fuerzan $r_1=T$ y dejan dos órdenes
para $p_1,q_1$. Las entradas $T,F$ del segundo triángulo fuerzan
$(p_2,q_2)=(F,B)$ para obtener $r_2=T$. Hay 2 coloreos de $C_2$.
Con los vértices compartidos ya fijados, las elecciones son independientes
y dan $4\cdot2=8$ coloreos. La cuenta usa los nombres de la paleta y
cuenta solo las diferencias que persisten al fijarlos.

## 3. Suma de subconjuntos

Usamos las columnas $x_1,x_2,x_3,C_1,C_2$ del capítulo 19, §8. Cada fila
$y_i$ representa elegir $x_i$ verdadero, y cada $z_i$, elegirlo falso.
Las filas $g_j,h_j$ aportan 1 y 2, respectivamente, en la columna de $C_j$.
La instancia tiene **10 números**, cada uno representado en **5 columnas**,
además de la meta $11144$.

| Fila | $x_1$ | $x_2$ | $x_3$ | $C_1$ | $C_2$ | Número | Elegida |
|---|---:|---:|---:|---:|---:|---:|:---:|
| $y_1$ | 1 | 0 | 0 | 1 | 0 | 10010 | |
| $z_1$ | 1 | 0 | 0 | 0 | 1 | 10001 | sí |
| $y_2$ | 0 | 1 | 0 | 1 | 1 | 01011 | sí |
| $z_2$ | 0 | 1 | 0 | 0 | 0 | 01000 | |
| $y_3$ | 0 | 0 | 1 | 0 | 1 | 00101 | |
| $z_3$ | 0 | 0 | 1 | 1 | 0 | 00110 | sí |
| $g_1$ | 0 | 0 | 0 | 1 | 0 | 00010 | |
| $h_1$ | 0 | 0 | 0 | 2 | 0 | 00020 | sí |
| $g_2$ | 0 | 0 | 0 | 0 | 1 | 00001 | |
| $h_2$ | 0 | 0 | 0 | 0 | 2 | 00002 | sí |
| Meta | 1 | 1 | 1 | 4 | 4 | 11144 | |

La asignación fija $\{z_1,y_2,z_3\}$, que suma $11122$. Cada cláusula
tiene dos literales verdaderos y necesita 2 de holgura, así que se agrega
$h_1$ y $h_2$. El subconjunto $\{z_1,y_2,z_3,h_1,h_2\}$ suma $11144$.
En cualquier subconjunto, cada columna de variable suma a lo sumo 2 y
cada columna de cláusula a lo sumo 6. Por tanto, no hay acarreos y las
holguras se determinan columna por columna. En cada cláusula, elegir
solo $h_j$ es la única forma de sumar 2 con las holguras 1 y 2.

## 4. Verificación numérica

El cuaderno [ejercicio-02.ipynb](ejercicio-02.ipynb) ejecuta las
construcciones de los capítulos 18 y 19 y enumera los testigos compatibles
con la asignación. Ejecuta sus celdas con Python 3 y `matplotlib` para
reproducir las cuentas y la figura.

![Figura 1. Testigos de las tres reducciones](ejercicio-02.png)

*Figura 1. El independiente marcado contiene las dos apariciones de $x_2$.
El coloreo usa la paleta fija. La tabla marca las filas que suman la meta.*

## 5. Conclusiones

Hay más de una solución compatible en **conjunto independiente** y en
**3-coloración**. En el primer grafo se puede escoger cuál literal
verdadero certifica cada cláusula. En el segundo se pueden cambiar
colores internos de los gadgets con los literales y la paleta fijos.
En suma de subconjuntos, la asignación determina las filas de variables
y el aporte que falta en cada columna determina sus holguras. Esto vale para
toda asignación que cumpla la fórmula: a cada cláusula le faltan $1$, $2$ o $3$, y
cada uno de esos valores se forma de una sola manera con las holguras $1$ y $2$.
