# Ejercicio 5: buscar en una matriz ordenada

## Enunciado

> **Buscar en una matriz ordenada** (capítulos 3 y 5). Una matriz $n \times n$ tiene
> filas y columnas ordenadas de forma creciente. Diseña un algoritmo que decida si
> contiene un valor $x$ (sin devolver su posición) con $O(n)$ comparaciones, y demuestra su correctitud con un
> invariante y su terminación con un potencial. Calcula la cota de información y
> demuestra con un adversario que hacen falta $\Omega(n)$ comparaciones. ¿Por qué la
> información no alcanza aquí, en el sentido del capítulo 5, §4?

## Algoritmo

La búsqueda empieza en la esquina superior derecha. Si la celda es mayor que $x$, se descarta su columna. Si es menor, se descarta su fila. Se cuenta como una comparación cada consulta de $x$ contra una celda, con respuesta menor, igual o mayor.

Código: [ejercicio_05.py](codigo/ejercicio_05.py).

## Comprobación

Salida de `python codigo/ejercicio_05.py`:

```text
    n      n²  peor medido
    1       1            1
    2       4            3
    3       9            5
    5      25            9
   10     100           19
   30     900           59
  100   10000          199
respuesta igual a la de recorrer toda la matriz, en todos los casos
invariante: comprobado en 76847 estados
potencial: comprobado en 76847 estados
```

## Demostraciones y análisis

### Rectángulo de búsqueda

Usamos índices desde cero. Una consulta compara $x$ con una celda y responde menor, igual o mayor. Al iniciar cada vuelta, **toda aparición de $x$** está en las filas $i,\ldots,n-1$ y las columnas $0,\ldots,j$.

**Inicialización.** Con $i=0$ y $j=n-1$ el rectángulo es la matriz completa.

**Mantenimiento.** Consultamos la esquina superior derecha $M[i,j]$. Si es mayor que $x$, todas las celdas de esa columna que siguen en el rectángulo son al menos tan grandes. Descartamos la columna con $j\gets j-1$. Si es menor, toda la parte activa de su fila es menor que $x$ y hacemos $i\gets i+1$. Ninguno de los descartes elimina una solución. Si hay igualdad, la respuesta es afirmativa.

**Conclusión.** Si $i=n$ o $j=-1$, el rectángulo está vacío. Por el invariante, $x$ no apareció en ninguna celda. El razonamiento permite valores repetidos.

### Terminación y costo

Tomamos $\Phi=(n-i)+(j+1)$, la suma de filas y columnas activas. Empieza en $2n$ y baja exactamente una unidad por descarte. Mientras se pueda consultar una celda, ambas dimensiones son positivas y $\Phi\ge2$. Antes de la última consulta puede haber a lo sumo $2n-2$ descartes. Por ello se hacen como máximo $2n-1$ consultas y se usan $O(1)$ palabras. Si $n=0$, el costo en consultas es cero.

### Cota mínima exacta

Para $n\ge1$ solo hay dos salidas, sí y no. La cota de información es $\lceil\log_3 2\rceil=1$ consulta. Para demostrar que una respuesta negativa puede exigir mucho más trabajo, fijamos $x=0$ y respondemos como en la matriz

```math
M[i,j]=2(i+j-n+1)-1.
```

Cada paso a la derecha o hacia abajo suma dos. Todos los valores son impares, así que la respuesta correcta es negativa. La antidiagonal $i+j=n-1$ contiene $n$ valores $-1$ y la siguiente, $i+j=n$, contiene $n-1$ valores $1$.

Si el algoritmo deja sin consultar una de esas $2n-1$ celdas, podemos cambiar **solo esa celda** por cero. Sus vecinos anteriores siguen siendo menores y los posteriores mayores. La matriz conserva el orden estricto y todas las respuestas observadas, pero ahora contiene $x$. El algoritmo daría la misma respuesta para dos entradas que exigen respuestas distintas.

Por tanto, cualquier algoritmo exacto de este modelo necesita al menos $2n-1$ consultas en el peor caso. La búsqueda en escalera es óptima. Para $n=100$ se obtienen las $199$ consultas de la tabla. Contar las salidas no refleja cuántas celdas hay que descartar para certificar la ausencia.
