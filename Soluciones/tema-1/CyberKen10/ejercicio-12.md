# Ejercicio 12: buscar un pico, el ciclo completo

## Enunciado

> **El ciclo completo** (capítulos 2 a 5). Este es el formato de la pregunta larga
> del examen final. Un sensor guarda $n$ lecturas $A[1..n]$, y se busca un pico: una
> posición $i$ con $A[i] \ge A[i-1]$ y $A[i] \ge A[i+1]$, tomando $A[0] = A[n+1] = -\infty$. Recorre las cinco preguntas del capítulo 2: demuestra que siempre existe
> un pico, da un algoritmo de $O(\log n)$ consultas al arreglo, demuestra su
> correctitud con un invariante y su terminación con un potencial, y demuestra una
> cota mínima de $\Omega(\log n)$ consultas con un adversario. ¿Coinciden el
> algoritmo y la cota? (Pista para el adversario: las consultas devuelven valores,
> no respuestas sí o no, así que el árbol del capítulo 5 no se aplica tal cual.
> Mantén un intervalo tal que las respuestas dadas fuera de él crezcan hacia él,
> para que ningún pico pueda estar fuera, y contesta cada consulta de modo que
> sobreviva el pedazo más largo.)

## Algoritmo

Búsqueda binaria sobre un intervalo $[lo, hi]$. Se consultan $A[mid]$ y $A[mid+1]$, y se sigue por el lado del mayor. Se cuentan las consultas a posiciones distintas del arreglo.

Código: [ejercicio_12.py](codigo/ejercicio_12.py).

## Comprobación

Salida de `python codigo/ejercicio_12.py`:

```text
exhaustivo, n de 1 a 7 con valores repetidos: 21844 casos correctos

        n  peor nº de consultas medido
        1                            0
        2                            2
        4                            3
       16                            7
      100                           13
     1000                           19
    10000                           26
  1000000                           39
invariante: comprobado en 95228 estados
potencial: comprobado en 95228 estados
```

## Demostraciones y análisis

### Problema y existencia

Dado $A[1..n]$ con $n\ge1$, una consulta revela el valor de una posición. Se cuentan las posiciones distintas leídas. Buscamos cualquier $i$ con $A[i]\ge A[i-1]$ y $A[i]\ge A[i+1]$, usando $A[0]=A[n+1]=-\infty$. Existe al menos un pico porque toda posición que alcanza el máximo global domina a sus dos vecinos, incluso si hay empates.

### Algoritmo e invariante

Se empieza con $[lo,hi]=[1,n]$. Mientras $lo<hi$, se toma $j=\lfloor(lo+hi)/2\rfloor$ y se consultan $A[j]$ y $A[j+1]$. El invariante de los bordes es

```math
1\le lo\le hi\le n,\qquad A[lo]\ge A[lo-1],\qquad A[hi]\ge A[hi+1].
```

Un máximo del intervalo es un pico del arreglo. Si está en un extremo, la desigualdad correspondiente controla al vecino exterior.

**Inicialización.** Los dos centinelas garantizan las desigualdades en $[1,n]$.

**Mantenimiento.** Si $A[j]<A[j+1]$, hacemos $lo=j+1$. El nuevo borde izquierdo domina a su vecino exterior y el derecho se conserva. Si $A[j]\ge A[j+1]$, hacemos $hi=j$. El nuevo borde derecho cumple la condición y el izquierdo no cambia. El empate se incluye en este segundo caso.

**Conclusión.** Cuando $lo=hi$, las dos desigualdades se refieren a una sola posición. Esa posición es un pico y se devuelve sin otra consulta.

### Terminación y costo

La distancia $\Phi=hi-lo$ empieza en $n-1$ y cada vuelta la reduce a lo sumo a $\lfloor\Phi/2\rfloor$. Se llega a cero en a lo sumo $\lceil\log_2 n\rceil$ vueltas. El número de posiciones leídas es a lo sumo $\min(n,2\lceil\log_2 n\rceil)$. Para $n=1$ se devuelve $1$ sin consultar. El algoritmo usa $O(1)$ espacio, aparte del registro de medición.

### Adversario que responde con valores

Para cada posible pico $p$ consideremos un arreglo $A_p$ definido por $A_p[i]=i$ si $i\le p$ y $A_p[i]=-i$ si $i>p$. Crece estrictamente hasta $p$ y luego decrece estrictamente, así que tiene pico único en $p$.

El adversario empieza con todos los índices posibles en $[a,b]=[1,n]$. Ante una consulta en $j$, responder $j$ conserva los candidatos $p\ge j$ y responder $-j$ conserva los $p<j$. De las dos partes de $[a,b]$, conserva la que contiene más candidatos. En empate elige cualquiera. Fuera del intervalo la respuesta está forzada. Las respuestas repetidas son coherentes porque todos los candidatos restantes las satisfacen.

Tras $q$ posiciones distintas quedan al menos $\lceil n/2^q\rceil$ candidatos. Si quedan dos, ambos arreglos concuerdan con las consultas pero sus únicos picos difieren. Ninguna respuesta sirve para los dos. Se necesitan al menos $\lceil\log_2 n\rceil$ consultas en el peor caso. La cota y el algoritmo coinciden salvo un factor de dos. La complejidad óptima es $\Theta(\log n)$ para $n\ge2$.
