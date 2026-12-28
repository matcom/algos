# Ejercicio 2 - ¿Está ordenado?


> Demuestra que decidir si un arreglo está ordenado requiere $n - 1$ comparaciones.

El algoritmo obvio compara cada posición con la siguiente: $a_1$ con $a_2$, $a_2$ con
$a_3$, …, $a_{n-1}$ con $a_n$. Son $n - 1$ comparaciones. Hay que ver que ningún
algoritmo de comparaciones puede hacerlo con menos, en el peor caso.

## Por qué la información no sirve

La respuesta es "sí" o "no": dos salidas. El argumento de información da
$\lceil \log_2 2 \rceil = 1$ comparación, que no dice nada. Como con el máximo en la
sección 4, el costo no está en elegir la respuesta sino en justificarla: para decir
"sí, está ordenado" hay que haber visto todos los pares de vecinos.

## El adversario

El adversario contesta todo como si el arreglo estuviera ordenado:
$a_1 < a_2 < \dots < a_n$, con valores distintos. Supongamos que un algoritmo termina
sin haber comparado las posiciones $i$ e $i + 1$ para algún $i$.

- En la entrada ordenada, la respuesta correcta es "sí".
- Construyo otra entrada intercambiando los valores de las posiciones $i$ e $i + 1$.
  Ahora $a_i > a_{i+1}$, así que **no** está ordenada, y la respuesta correcta es "no".
- Todas las comparaciones que hizo el algoritmo dan la misma respuesta en las dos
  entradas. Una comparación entre dos posiciones que no son ni $i$ ni $i+1$ no ve el
  cambio. Una entre $i$ (o $i+1$) y una posición $j$ distinta de las dos tampoco:
  los valores de $i$ y de $i + 1$ son consecutivos en el orden de los valores, no hay
  ningún otro valor entre ellos, así que $a_j$ está por encima de los dos o por debajo
  de los dos, y la respuesta no cambia. La única comparación que vería el cambio es la
  de $i$ con $i + 1$, que el algoritmo no hizo.

Las dos entradas recorren el mismo camino del árbol de decisión y reciben la misma
respuesta, pero las respuestas correctas son distintas. El algoritmo se equivoca en una
de las dos. Así que un algoritmo correcto tiene que comparar **cada uno** de los
$n - 1$ pares de posiciones vecinas $(i, i + 1)$, y por tanto hace al menos $n - 1$
comparaciones. $\square$

## Comentarios

- La cota es exacta: el algoritmo obvio hace $n - 1$ y no se puede menos.
- La demostración es casi la misma que la de mezclar en la sección 6: una entrada "en
  cadena" donde cada par de vecinos es indispensable, y un intercambio de vecinos que
  ninguna otra comparación detecta. Allí la cadena era la intercalada perfecta y tenía
  $2n - 1$ eslabones; aquí es el propio arreglo ordenado y tiene $n - 1$.
- Lo que importa no es que el algoritmo compare $n - 1$ veces, sino **cuáles**
  compara: tiene que comparar exactamente los pares vecinos en el orden de la entrada
  ordenada. Un algoritmo que hace $n - 1$ comparaciones pero se salta un par vecino (por
  ejemplo, compara $a_1$ con $a_3$ en lugar de $a_2$ con $a_3$) también se equivoca, y
  el mismo intercambio lo atrapa. Es la idea de la sección 8: la cota mínima dice dónde
  está el error.
