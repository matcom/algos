# Ejercicio 10: ordenar con pocos valores

## Enunciado

> **Ordenar con pocos valores** (capítulos 1 y 5). Cambia la hipótesis del
> teorema de ordenamiento: la entrada tiene $n$ elementos que toman solo $k$ valores
> distintos, cada uno exactamente $n/k$ veces, y los valores no se conocen de
> antemano. Demuestra que todo algoritmo que solo hace preguntas $a_i < a_j$, de dos
> respuestas, necesita al menos
> $n \log_2 k - 1{,}443\  n$ comparaciones en el peor caso, usando la cota de
> $\log_2 n!$ del capítulo 5, §3. Da un algoritmo de comparaciones que ordene en
> $O(n \log k)$. ¿Contradice esto el teorema del capítulo 5, §3? Compara la
> hipótesis que cambiaste aquí con la que usa el ordenamiento por conteo del
> capítulo 5, §9.

## Algoritmo

Se mantiene una lista ordenada de grupos, uno por cada valor distinto visto. Cada elemento busca su grupo con búsqueda binaria usando solo `<`, y una pregunta más decide si es igual o si hay que crear un grupo nuevo. El algoritmo no conoce los valores ni $k$. La tabla mide las comparaciones de `ordenar`. La variante `ordenar_avl` evita desplazar grupos con cada inserción.

Código: [ejercicio_10.py](codigo/ejercicio_10.py).

## Comprobación

Salida de `python codigo/ejercicio_10.py`:

```text
n = 4096, n log2 n = 49152
     k   medido  cota del enunciado  medido/n  log2 k
     2    12284               -1815      3.00       1
     4    14329                2281      3.50       2
    16    20961               10473      5.12       4
    64    28673               18665      7.00       6
   256    36399               26857      8.89       8
  1024    43158               35049     10.54      10
  4096    47609               43241     11.62      12
```

![Comparaciones por elemento, medidas y según la cota del enunciado, con n = 4096.](figuras/ejercicio-10.png)

## Demostraciones y análisis

### Hojas necesarias y cota del enunciado

Supongamos $1\le k\le n$, $k\mid n$ y $m=n/k$. Fijamos $k$ valores distintos desconocidos para el algoritmo. Cada uno aparece $m$ veces. Las $m!$ permutaciones internas de cada clase no cambian la entrada. Hay $N=n!/(m!)^k$ patrones de posiciones. En el modelo de ordenamiento por comparaciones, cada hoja fija una permutación de los elementos de entrada. Sus primeras $m$ posiciones deben contener exactamente los índices de la menor clase, las siguientes $m$ los de la segunda y así sucesivamente. La misma permutación no ordena dos patrones distintos. Como cada pregunta $a_i<a_j$ tiene dos respuestas, la altura $h$ satisface

```math
\begin{aligned}
h&\ge\lceil\log_2 N\rceil\ge\log_2(n!)-k\log_2(m!)\\
 &\ge n\log_2 n-1{,}443\ n-km\log_2 m\\
 &=n\log_2 k-1{,}443\ n.
\end{aligned}
```

Se usó $m!\le m^m$. La otra desigualdad se obtiene de $\sum_{i=1}^n\ln i\ge\int_1^n\ln x\ dx=n\ln n-n+1$ y $\log_2 e<1{,}443$.

**Incluso para $k=2$.** Si la fórmula pedida sale negativa, aún se puede probar una cota útil. Formemos $m$ bloques de $k$ posiciones, cada uno con una permutación de los $k$ valores. Así $N\ge(k!)^m$. Como $i(k+1-i)\ge k$ para $1\le i\le k$, al multiplicar se obtiene $(k!)^2\ge k^k$. Luego $h\ge(n/2)\log_2 k$.

### Correctitud y costo

Tras cada prefijo, los grupos están en orden estricto por representante y contienen, sin pérdidas, todas las copias vistas de cada valor. Inicialmente no hay grupos. Para un valor $x$, la búsqueda binaria localiza el primer representante $v$ que no es menor que $x$. Si existe y tampoco $x<v$, ambos son iguales. Se añade $x$ al grupo. En otro caso se crea uno en el hueco encontrado. Ambos pasos conservan el invariante y concatenar los grupos al final ordena la entrada.

Con $g\le k$ grupos, la búsqueda reduce el intervalo a la mitad en cada paso. Hace como máximo $\lceil\log_2(g+1)\rceil$ preguntas y la igualdad requiere a lo sumo una adicional. Esto da $O(n\log(k+1))$ comparaciones y $O(n)$ espacio. Para $k\ge2$ el orden óptimo es $\Theta(n\log k)$.

La lista medida puede desplazar $O(k^2)$ referencias en total. La variante `ordenar_avl` guarda un grupo por nodo de un árbol equilibrado. Cada nivel requiere a lo sumo dos preguntas. Las rotaciones preservan el orden y la altura es $O(\log(k+1))$, pues el mínimo de nodos por altura satisface $N_h=1+N_{h-1}+N_{h-2}$. El recorrido en orden cuesta $\Theta(n)$. Así se obtiene también tiempo $O(n\log(k+1))$.

### Hipótesis y caso límite

**¿Contradice esto el teorema de ordenamiento?** No. El peor caso de ese teorema usa $n$ claves distintas, con $n!$ órdenes posibles. Aquí la entrada solo admite $n!/(m!)^k$ patrones, así que hay menos casos que distinguir. Con $k=n$ se recupera la cota $\Omega(n\log n)$, y con $k$ constante basta $O(n)$. El ordenamiento por conteo cambia otra cosa: el modelo, porque usa los valores como índices.

Si se promete $k=1$, basta devolver la entrada sin comparar. Si se desconoce $k$, la lista hace $2(n-1)$ preguntas en ese caso. El teorema general permite $k=n$, que recupera $n!$ patrones. El conteo, en cambio, usa el valor como índice en un rango entero conocido, operación ajena a este modelo.
