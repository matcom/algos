# Ejercicio 5 - La memoria no supera al tiempo


> Demuestra que un algoritmo que corre $T(n)$ pasos en el modelo RAM usa $O(T(n))$
> celdas de memoria además de la entrada.

Primero hay que fijar qué se cuenta. Como en la sección 6, la memoria es el número de
celdas **distintas** que el algoritmo toca (lee o escribe) fuera de las que ocupa la
entrada.

**Paso 1: cada instrucción toca un número constante de celdas.** Repasando las
instrucciones de la sección 4:

- leer o escribir una celda directamente toca 1 celda;
- leer o escribir con la dirección guardada en otra celda toca 2: la que guarda la
  dirección y la apuntada;
- sumar, restar, multiplicar, dividir o comparar toca a lo sumo 3: los dos operandos y
  el resultado;
- un salto, con o sin condición, toca a lo sumo 2 (las celdas que mira para decidir).

Sea $k$ el máximo de esos números, que no depende de $n$ ($k = 3$ con esta lista). El
programa mismo tiene un número fijo de instrucciones, así que cualquier constante que
use el programa también es fija.

**Paso 2: contar.** En una ejecución de $T(n)$ pasos se ejecutan $T(n)$ instrucciones,
y cada una toca a lo sumo $k$ celdas. Las celdas que se tocan en toda la ejecución son
la unión de esos conjuntos, así que hay a lo sumo $k \cdot T(n)$ celdas distintas.
Quitando las de la entrada, la memoria extra es a lo sumo $k\,T(n) = O(T(n))$.
$\square$

Una celda que el algoritmo nunca toca no cuenta, y eso es razonable: si nunca se lee
ni se escribe, el algoritmo no la usa para nada.

## Un detalle: celdas usadas no es lo mismo que direcciones usadas

La demostración cuenta celdas, no la dirección más alta. Las dos cosas son distintas
porque una RAM puede calcular direcciones enormes con pocas instrucciones. Por
ejemplo, este programa duplica un número $T$ veces y escribe en esa dirección:

```
x = 1
repetir T veces: x = x + x
M[x] = 1
```

Hace $O(T)$ pasos y toca $O(T)$ celdas, pero escribe en la dirección $2^T$. Si uno
implementa esa memoria con un arreglo de verdad, necesita $2^T$ posiciones. El
teorema sigue siendo cierto, pero para que sea útil en la práctica la simulación tiene
que guardar solo las celdas tocadas, por ejemplo en una tabla hash de pares
(dirección, valor). Así la memoria real queda en $O(T)$, a cambio de que cada acceso
cueste $O(1)$ esperado en vez de $O(1)$ seguro.

El recíproco no vale, y es lo que dice la sección 6. Un algoritmo puede tardar mucho
con poca memoria: un ciclo que cuenta hasta $2^n$ con un solo contador hace $2^n$ pasos
y usa una celda.
