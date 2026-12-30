# Ejercicio 6: la mediana de dos arreglos

## Enunciado

> ★ **La mediana de dos arreglos** (capítulos 2, 3 y 5). Dados dos arreglos
> ordenados de largo $n$, se busca el $n$-ésimo menor de los $2n$ elementos. Diseña un
> algoritmo de $O(\log n)$ comparaciones, demuestra su correctitud con un invariante
> y su terminación con un potencial, y da la cota de información. ¿Coinciden el
> algoritmo y la cota, salvo constantes?

## Algoritmo

Entre los $n$ menores hay $i$ elementos de $A$ y $n - i$ de $B$. El algoritmo busca ese $i$ con búsqueda binaria en $[0, n]$, comparando $A[i]$ con $B[n-1-i]$ (índices desde 0). Al terminar, la respuesta es el mayor entre el último que sale de $A$ y el último que sale de $B$.

Código: [ejercicio_06.py](codigo/ejercicio_06.py).

## Comprobación

Salida de `python codigo/ejercicio_06.py`:

```text
todos los intercalados con n de 1 a 7: 4706 casos correctos
20000 casos al azar con repetidos, todos correctos

       n  peor medido
       1            1
       2            3
       4            4
       8            5
      10            5
     100            8
    1000           11
   10000           15
  100000           18
invariante: comprobado en 94018 estados
potencial: comprobado en 94018 estados
```

## Demostraciones y análisis

### Elegir el corte entre los dos prefijos

Usamos índices desde cero y $n\ge1$. Para $0\le i<n$ definimos $P(i)$ como $A[i]\ge B[n-1-i]$ y fijamos $P(n)$ verdadero. Al crecer $i$, el término de $A$ no disminuye y el de $B$ no aumenta. Por tanto, los valores de $P$ forman un prefijo de falsos, posiblemente vacío, seguido de verdaderos.

Sea $i^*$ el primer índice verdadero. El invariante es $lo\le i^*\le hi$. Equivalentemente, si $lo>0$ se cumple $\neg P(lo-1)$ y, si $hi<n$, se cumple $P(hi)$.

**Inicialización.** El intervalo $[0,n]$ contiene el corte por la definición de $P(n)$.

**Mantenimiento.** Sea $i=\lfloor(lo+hi)/2\rfloor$. Si $A[i]<B[n-1-i]$, $P(i)$ es falso y todo índice hasta $i$ queda descartado. Hacemos $lo=i+1$. En caso contrario, incluso en empate, $P(i)$ es verdadero y hacemos $hi=i$. Las dos ramas conservan $i^*$.

**Conclusión.** Al terminar, $lo=hi=i^*$. Escribimos $i=i^*$ y $j=n-i$. La falsedad de $P(i-1)$ cuando $i>0$ y la verdad de $P(i)$ cuando $i<n$ dan

```math
A[i-1]<B[j]\quad(i>0),\qquad B[j-1]\le A[i]\quad(j>0).
```

Los prefijos de longitudes $i$ y $j$ reúnen $n$ elementos y ninguno excede a un elemento excluido. Su máximo es el $n$-ésimo menor. Si ambos son no vacíos, se devuelve $\max(A[i-1],B[j-1])$. Para $i=0$ se devuelve $B[n-1]$ y para $i=n$, $A[n-1]$. La desigualdad no estricta permite repartir empates.

### Terminación y comparaciones

La distancia $\Phi=hi-lo$ empieza en $n$ y pasa a lo sumo a $\lfloor\Phi/2\rfloor$. Hay a lo sumo $\lceil\log_2(n+1)\rceil$ vueltas, cada una con una comparación, y como máximo otra al final. Para $n=1$ basta una. Para $n\ge2$ el máximo del código es $\lceil\log_2(n+1)\rceil+1$. Se alcanza con corte $1$, pues la búsqueda conserva la mitad izquierda hasta $[0,1]$ y termina en un corte interior. Basta tomar $A[0]=0$, el resto de $A$ mayor que $n$ y $B=[1,\ldots,n]$. El espacio auxiliar es $O(1)$.

### Cota de información

Con claves distintas, cualquiera de las $2n$ posiciones puede aportar la respuesta. Para que sea $A[r]$, colocamos antes sus $r$ predecesores y los primeros $n-1-r$ elementos de $B$. Después situamos $A[r]$ y completamos ambos arreglos en orden. El argumento es simétrico para $B$. Una hoja debe identificar la posición que devuelve. Por tanto, hacen falta $\lceil\log_2(2n)\rceil$ comparaciones binarias en el peor caso. La cota superior difiere en a lo sumo una comparación. El orden óptimo es $\Theta(\log n)$ para $n\ge2$.
