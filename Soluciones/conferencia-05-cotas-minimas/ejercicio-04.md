# Ejercicio 4 - Mediana de 5 con 6 comparaciones


> Da un algoritmo que encuentre la mediana de 5 elementos con 6 comparaciones. (Que
> con 5 no alcanza también es cierto, pero la demostración es un análisis de casos
> largo.)

La mediana de 5 elementos distintos es el tercero menor, o sea, el que tiene
exactamente dos por encima y dos por debajo. La observación que hace todo funcionar:

> **Si un elemento tiene al menos 3 elementos por encima, no es la mediana**, y se
> puede descartar. Lo mismo si tiene 3 por debajo.

Y al descartar uno que tiene 3 por encima, la mediana de los 5 pasa a ser el
**segundo menor** de los 4 que quedan. Si el descartado era el menor de todos, la
mediana (tercera de 5) es la segunda de los 4 restantes. Si era el segundo menor, el
menor de todos sigue entre los 4, y la mediana sigue siendo la segunda de ellos.

## El algoritmo

Llamo $a, b, c, d, e$ a los cinco elementos.

1. Comparo $a$ con $b$. Renombrando, $a < b$.
2. Comparo $c$ con $d$. Renombrando, $c < d$.
3. Comparo los dos perdedores, $a$ con $c$. Renombrando los pares, $a < c$. Ahora
   $a < b$, $a < c < d$: $a$ tiene tres por encima. **Lo descarto**, y busco el segundo
   menor de $\{b, c, d, e\}$, sabiendo que $c < d$.
4. $b$ se quedó sin pareja. Comparo $b$ con $e$. Renombrando, $b < e$. Ahora tengo dos
   pares, $b < e$ y $c < d$.
5. Comparo los dos menores, $b$ con $c$.
   - Si $b < c$: $b$ es menor que $c$, $d$ y $e$, así que es el menor de los cuatro.
     El segundo menor es el menor de $\{c, d, e\}$, y como $c < d$, es el menor de $c$
     y $e$.
   - Si $c < b$: $c$ es menor que $b$, $d$ y $e$ (porque $b < e$). El segundo menor es
     el menor de $b$ y $d$ (porque $b < e$).
6. Una comparación más entre los dos candidatos del paso 5 da la mediana.

Total: 6 comparaciones, en todos los casos.

La idea se repite dos veces: comparar dos pares y después sus perdedores deja al
perdedor de los perdedores con tres por encima. La primera vez se usa para descartar
uno de los 5; la segunda, dentro de los 4 que quedan, para encontrar al menor y
reducir el problema a dos candidatos.

## Comprobación

Lo escribí trabajando con posiciones, para que los renombres sean intercambios de
variables, y lo corrí sobre las 120 permutaciones:

```python
from itertools import permutations

def mediana_de_5(v):
    comps = 0
    def menor(i, j):
        nonlocal comps
        comps += 1
        return v[i] < v[j]
    a, b, c, d, e = range(5)
    if menor(b, a): a, b = b, a            # 1: a < b
    if menor(d, c): c, d = d, c            # 2: c < d
    if menor(c, a):                        # 3: el menor de los perdedores queda en a
        a, b, c, d = c, d, a, b            #    a < b, a < c < d: se descarta a
    if menor(e, b): b, e = e, b            # 4: b < e
    if menor(b, c):                        # 5: b es el menor de los cuatro
        return v[c] if menor(c, e) else v[e], comps     # 6
    else:                                  #    c es el menor de los cuatro
        return v[b] if menor(b, d) else v[d], comps     # 6

peor = 0
for P in permutations(range(5)):
    m, k = mediana_de_5(list(P))
    assert m == 2
    peor = max(peor, k)
print("correcta en las 120 permutaciones; comparaciones en el peor caso:", peor)
```

```
correcta en las 120 permutaciones; comparaciones en el peor caso: 6
```

## Qué dicen las cotas fáciles

La información da poco: hay 5 salidas posibles (cuál de las cinco posiciones es la
mediana), así que $\lceil \log_2 5 \rceil = 3$. Un adversario simple da 4: el grafo
cuyos vértices son los elementos y cuyas aristas son las comparaciones hechas tiene que
ser conexo al terminar. Si un grupo de elementos no estuviera conectado con la mediana,
el adversario podría mover el grupo entero por encima de todo o por debajo de todo sin
contradecir ninguna respuesta, y en alguno de los dos casos cambiaría cuántos quedan
por debajo de la mediana. Un grafo conexo de 5 vértices tiene al menos 4 aristas. Las
dos cotas se quedan lejos de 6. Que 6 es exacto es lo que dice el enunciado, y no lo
demuestro aquí.

Ordenar los 5 costaría al menos $\lceil \log_2 120 \rceil = 7$ comparaciones, así que
buscar la mediana directamente ahorra al menos una.
