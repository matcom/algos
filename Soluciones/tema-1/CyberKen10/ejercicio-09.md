# Ejercicio 9: una mezcla que ahorra una comparación

## Enunciado

> **Una mezcla que ahorra una comparación** (capítulos 3 y 5). Una mezcla
> "optimizada" de dos listas ordenadas $A$ y $B$ de largo $n$ deja de comparar en
> cuanto a $A$ le queda un solo elemento: pone el resto de $B$ en la salida y después
> ese último elemento de $A$. Si $B$ se acaba antes, vuelca lo que queda de $A$.
> Cuenta cuántas comparaciones hace en el peor caso. Sin correrla, usa el capítulo 5,
> §6, para decidir si es correcta. Después caracteriza exactamente las entradas sobre
> las que falla, di qué fracción de las entradas son, y compara con el torneo del
> capítulo 5, §8: ¿cuál de los dos errores atrapan las pruebas aleatorias, y por qué?

## Algoritmo

Es la mezcla normal con otra condición de parada: el ciclo sigue mientras a $A$ le quede más de un elemento. Después pone el resto de $B$ y al final lo que queda de $A$.

Código: [ejercicio_09.py](codigo/ejercicio_09.py).

## Comprobación

Salida de `python codigo/ejercicio_09.py`:

```text
todas las entradas con n = 2
    A = [0, 1]  B = [2, 3]  salida = [0, 2, 3, 1]  FALLA
    A = [0, 2]  B = [1, 3]  salida = [0, 1, 3, 2]  FALLA
    A = [0, 3]  B = [1, 2]  salida = [0, 1, 2, 3]  bien
    A = [1, 2]  B = [0, 3]  salida = [0, 1, 3, 2]  FALLA
    A = [1, 3]  B = [0, 2]  salida = [0, 1, 2, 3]  bien
    A = [2, 3]  B = [0, 1]  salida = [0, 1, 2, 3]  bien

exhaustivo
  n  entradas  peor normal  peor optimizada   fallos       %
  1         2            1                0        1   50.0%
  2         6            3                2        3   50.0%
  3        20            5                4       10   50.0%
  4        70            7                6       35   50.0%
  5       252            9                8      126   50.0%
  6       924           11               10      462   50.0%
  7      3432           13               12     1716   50.0%
  8     12870           15               14     6435   50.0%

4000 pruebas al azar por fila: % de fallos de cada atajo
  tamaño  mezcla optimizada  torneo con atajo
       8             49.75%            13.80%
      64             48.70%             1.82%
    1024             49.23%             0.05%
```

## Demostraciones y análisis

### Cuántas comparaciones se ahorran

Cada comparación escribe el menor de los dos primeros elementos disponibles. Por inducción, la parte escrita es un prefijo correcto de la mezcla y las listas pendientes siguen ordenadas. Su longitud total baja en uno por vuelta. Para que comience una vuelta deben quedar al menos dos elementos de $A$ y uno de $B$. Por tanto, tras la última comparación quedan al menos dos de los $2n$ elementos.

El atajo hace a lo sumo $2n-2$ comparaciones y alcanza esa cantidad. Basta que el orden de procedencia sea $B^{n-1}A^nB$, donde los exponentes indican repeticiones. Consume primero $n-1$ elementos de $B$ y después $n-1$ de $A$. Para $n=1$ hace cero comparaciones. El tiempo de escribir la salida es $\Theta(n)$ y esta ocupa $2n$ posiciones.

### Por qué sabemos que falla antes de probarlo

Consideremos claves distintas que en la salida correcta alternan $A_1,B_1,A_2,B_2,\ldots,A_n,B_n$. Cada par consecutivo pertenece a listas distintas. Si algún par consecutivo no se comparó, intercambiar sus valores conserva el orden interno de cada lista y todas las respuestas obtenidas. Sin embargo, la mezcla correcta exige invertir esas dos posiciones de procedencia.

Por tanto, todo algoritmo de mezcla correcto por comparaciones debe comparar los $2n-1$ pares vecinos en esa entrada. La mezcla normal alcanza ese máximo porque se detiene cuando se vacía una lista. El máximo del atajo queda una comparación por debajo del mínimo necesario.

### Caracterización exacta

Sean $a=\max A$ y $b=\max B$. **El atajo falla si y solo si $a<b$.**

- Si $a<b$, el máximo $b$ no puede salir mientras quede un elemento de $A$ menor que él. Al parar queda $a$ en $A$ y $b$ en $B$. El volcado escribe $b$ antes que $a$ y crea una inversión.
- Si $a\ge b$, agotar $B$ primero permite copiar el resto ordenado de $A$. Si se detiene con un único $a$, todos los elementos pendientes de $B$ son a lo sumo $a$. Copiarlos antes de $a$ es correcto. Esto cubre también el empate si solo se pide orden no decreciente.

### Frecuencia de los errores

Con $2n$ valores distintos y repartos equiprobables hay $\binom{2n}{n}$ entradas. Fallan las que dejan el máximo global en $B$. Se pueden elegir los $n$ elementos de $A$ de $\binom{2n-1}{n}$ maneras. El cociente es $1/2$, como en los tres fallos de seis para $n=2$.

En el torneo del código, con $n\ge4$ potencia de dos, el atajo omite al rival de la primera ronda del campeón. Solo falla si ese rival era el segundo mayor. Para una permutación uniforme ocupa una de $n-1$ posiciones posibles y solo una provoca el fallo. La probabilidad es $1/(n-1)$. Con $q$ pruebas independientes la probabilidad de detectar el error es $1-(1-p)^q$. Para la mezcla $p=1/2$ siempre, mientras que para el torneo disminuye al crecer $n$.
