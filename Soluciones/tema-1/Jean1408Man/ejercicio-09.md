# Ejercicio 9: una mezcla "optimizada" que ahorra una comparación

## Enunciado

★★ Una mezcla "optimizada" de dos listas ordenadas de largo $n$ deja de comparar cuando a la
primera lista le queda un solo elemento, y lo pone al final. Cuenta cuántas comparaciones hace
en el peor caso. Sin probarla, usa la sección 6 de la conferencia 5 para decidir si es correcta,
y construye con el adversario la entrada en la que falla. (C5)

## Respuesta corta

- **Peor caso:** $2n - 2$ comparaciones (para $n \ge 1$). La mezcla clásica hace $2n - 1$.
- **Veredicto sin probarla:** toda mezcla correcta necesita $2n - 1$ comparaciones en el peor
  caso. La optimizada nunca hace más de $2n - 2$, así que **no es correcta**: alguna entrada la
  hace fallar.
- **La entrada que falla,** construida con el adversario, es la intercalada
  $a_1 < b_1 < a_2 < b_2 < \dots < a_n < b_n$, por ejemplo $A = [1, 3, \dots, 2n-1]$ y
  $B = [2, 4, \dots, 2n]$. La optimizada nunca compara $a_n$ con nada, y lo pone después de $b_n$.
- **Cuándo falla exactamente:** con valores distintos, falla si y solo si $a_n < b_n$. Con
  entradas al azar eso pasa en la mitad de los casos.

## Modelo

- **Entrada:** dos listas ordenadas $A = (a_1, \dots, a_n)$ y $B = (b_1, \dots, b_n)$.
- **Salida:** los $2n$ elementos ordenados.
- **Costo:** comparaciones entre un elemento de $A$ y uno de $B$. Mover elementos a la salida es
  gratis. Para la cota mínima basta considerar entradas con valores distintos.

## Los dos algoritmos

```python
def mezcla(A, B):                       # la clásica
    i = j = 0
    salida = []
    while i < len(A) and j < len(B):
        if B[j] < A[i]:
            salida.append(B[j]); j += 1
        else:
            salida.append(A[i]); i += 1
    return salida + A[i:] + B[j:]

def mezcla_optimizada(A, B):
    i = j = 0
    salida = []
    while len(A) - i > 1 and j < len(B):   # para cuando a A le queda uno
        if B[j] < A[i]:
            salida.append(B[j]); j += 1
        else:
            salida.append(A[i]); i += 1
    if j == len(B):
        return salida + A[i:]               # B se acabó: lo que queda de A, en orden
    return salida + B[j:] + A[i:]           # el último de A va al final, sin comparar
```

Las dos versiones están en [`codigo/ej09_mezcla.py`](codigo/ej09_mezcla.py).

## Cuántas comparaciones hace en el peor caso

> **Proposición 1.** La mezcla optimizada hace a lo sumo $2n - 2$ comparaciones, y para $n \ge 2$ hay entradas en las que hace exactamente $2n - 2$. Con $n = 1$ no hace ninguna.

*Demostración.* Sea $\Phi = (n - 1 - i) + (n - j)$: cuántos elementos le quedan a $A$ sin contar
el último, más cuántos le quedan a $B$.

- Al empezar, $\Phi = 2n - 1$.
- Cada comparación saca un elemento a la salida y sube $i$ o $j$: $\Phi$ baja exactamente 1.
- Antes de cada comparación, la guarda exige $n - i \ge 2$ y $j < n$, es decir,
  $n - 1 - i \ge 1$ y $n - j \ge 1$. Por tanto $\Phi \ge 2$.

Antes de la comparación número $c$, $\Phi = 2n - 1 - (c - 1) \ge 2$, así que $c \le 2n - 2$.

Para ver que se alcanza, tomemos $b_1 < a_1 < b_2 < a_2 < \dots < b_n < a_n$, por ejemplo
$A = [1, 3, 5, 7]$ y $B = [0, 2, 4, 6]$. Las comparaciones sacan $b_1, a_1, b_2, a_2, \dots$ y la
guarda falla recién después de sacar $a_{n-1}$, con $i = n - 1$ y $j = n - 1$. Son $2n - 2$
comparaciones, una por cada elemento que salió. $\square$

**La observación clave:** dentro del ciclo $i \le n - 2$, así que **$a_n$ nunca se compara con
nada**. La optimizada ahorra justo las comparaciones que involucran a $a_n$.

## ¿Es correcta? La cota mínima de la mezcla

La sección 6 de la conferencia 5 demuestra que mezclar necesita $2n - 1$ comparaciones. La
repetimos, porque la misma demostración construye la entrada que buscamos.

> **Teorema (cota mínima de la mezcla).** Todo algoritmo de comparaciones que mezcla dos listas ordenadas de largo $n$ hace al menos $2n - 1$ comparaciones en el peor caso.

*Demostración (adversario).* El adversario contesta como si la entrada fuera la **intercalada**

$$
a_1 < b_1 < a_2 < b_2 < \dots < a_n < b_n.
$$

Esa cadena tiene $2n - 1$ pares de **vecinos**, y cada par tiene un elemento de cada lista.
Supongamos que el algoritmo termina sin haber comparado un par de vecinos, $x < y$.
Intercambiamos los valores de $x$ e $y$.

- **Las listas siguen ordenadas:** $x$ e $y$ son de listas distintas y no hay ningún valor entre
  ellos, así que cada uno sigue en su lugar respecto de su propia lista.
- **Todas las comparaciones hechas dan lo mismo:** ninguna compara $x$ con $y$, y el orden de $x$
  y de $y$ respecto de cualquier otro elemento no cambia.
- **La salida correcta cambia:** antes $x$ iba antes que $y$, y ahora va después.

El algoritmo hace lo mismo en las dos entradas y da la misma salida, así que se equivoca en una.
Por tanto un algoritmo correcto compara los $2n - 1$ pares de vecinos. $\square$

> **Corolario.** La mezcla optimizada no es correcta.

*Demostración.* Por la proposición 1 hace a lo sumo $2n - 2 < 2n - 1$ comparaciones en
**todas** las entradas. Si fuera correcta, el teorema diría que en alguna hace al menos $2n - 1$.
$\square$

Este razonamiento no ejecuta la mezcla ni una vez: **una cota mínima sirve para detectar
errores**. Un algoritmo que dice resolver un problema con menos comparaciones que su cota mínima
está mal, sin importar lo convincente que parezca.

## La entrada en la que falla, construida con el adversario

La demostración del teorema da la receta: correr el algoritmo sobre la intercalada, ver qué par
de vecinos no comparó, e intercambiarlo. La figura muestra el caso $n = 5$.

![La entrada intercalada con n = 5, con los pares de vecinos que la mezcla optimizada compara (arcos negros) y los dos que no compara (arcos rojos). Abajo, la salida de la mezcla optimizada pone b5 antes de a5, y la salida correcta.](codigo/figuras/ej09_intercalada.svg)

Sobre la intercalada, la optimizada compara $b_1$ con $a_1$, $b_1$ con $a_2$, $b_2$ con $a_2$, …,
y la guarda falla cuando le queda a $A$ solo $a_n$. Hizo $2n - 3$ comparaciones. Los pares de
vecinos que no comparó son $(b_{n-1}, a_n)$ y $(a_n, b_n)$, los dos que tocan a $a_n$.

Las dos entradas del adversario son:

- **la intercalada misma**, $a_n < b_n$, por ejemplo $A = [1, 3, 5]$ y $B = [2, 4, 6]$. La salida
  es $1, 2, 3, 4, 6, 5$: **incorrecta**, porque $a_n = 5$ queda después de $b_n = 6$;
- **la intercalada con $a_n$ y $b_n$ intercambiados**, $A = [1, 3, 6]$ y $B = [2, 4, 5]$. Da las
  mismas respuestas a todas las comparaciones y la misma salida, $1, 2, 3, 4, 5, 6$, que ahora sí es
  correcta.

El contraejemplo más chico es $n = 2$: $A = [1, 3]$ y $B = [2, 4]$. Se compara 2 con 1, sale el 1,
a $A$ le queda el 3, y la salida es $1, 2, 4, 3$. Con $n = 1$ falla todavía más fácil: no compara
nada y devuelve $b_1, a_1$, que está mal si $a_1 < b_1$.

## Cuándo falla exactamente

> **Proposición 2.** Con valores distintos y $n \ge 1$, la mezcla optimizada es correcta si y solo si $a_n > b_n$.

*Demostración.* Antes de los dos `return`, todo lo que salió está ordenado y es menor que todo lo
que queda, por el mismo invariante de la mezcla clásica.

- **Si $a_n < b_n$:** $B$ no puede vaciarse dentro del ciclo, porque sacar $b_n$ exigiría
  $b_n < A[i] \le a_n$. Entonces el ciclo termina con $a_n$ solo en $A$ y $b_n$ todavía en $B$, y
  el segundo `return` pone $a_n$ después de $b_n$: incorrecta.
- **Si $a_n > b_n$:** si $B$ se vacía, el primer `return` agrega lo que queda de $A$, que es lo
  correcto. Si no, a $A$ le queda solo $a_n$, y todo lo que queda en $B$ es $\le b_n < a_n$, así
  que poner $a_n$ al final es correcto. $\square$

Por eso con entradas al azar falla en la mitad de los casos (el script mide 49,2 %), y un banco
de pruebas lo encontraría enseguida. Lo que agrega el argumento de la cota mínima es que no hace
falta probar: **se sabe que está mal antes de correrlo**, y el adversario dice cuál es la entrada.

Hay algo que vale la pena notar: el peor caso de comparaciones de la optimizada
($b_1 < a_1 < \dots < b_n < a_n$) es una entrada en la que **acierta**, porque ahí $a_n > b_n$. La
entrada en la que falla es la intercalada que empieza por $A$, donde hace $2n - 3$. Contar
comparaciones y buscar el error son preguntas distintas, y la cota mínima conecta las dos.

## Casos de prueba

[`codigo/ej09_mezcla.py`](codigo/ej09_mezcla.py) comprueba con `assert`, sobre **todas** las
entradas con valores $0, \dots, 2n-1$ repartidos en dos listas de largo $n$, para $n \le 9$
($\binom{18}{9} = 48\,620$ entradas en el caso más grande):

1. La mezcla clásica siempre es correcta y su peor caso es exactamente $2n - 1$.
2. El peor caso de la optimizada es exactamente $2n - 2$ (0 con $n = 1$).
3. La optimizada falla **exactamente** en las entradas con $a_n < b_n$ (proposición 2).
4. Para la entrada del adversario, las dos entradas (intercalada e intercambiada) dan las mismas
   respuestas a todas las comparaciones, y solo una de las salidas es correcta.

Salida del script:

```
  n  peor caso clásica  peor caso optimizada  cota mínima 2n - 1
  1                  1                     0                   1
  2                  3                     2                   3
  3                  5                     4                   5
  4                  7                     6                   7
  5                  9                     8                   9
  6                 11                    10                  11
  7                 13                    12                  13
  8                 15                    14                  15
  9                 17                    16                  17

n = 2: A = [0, 2], B = [1, 3]
   comparaciones (b, a) -> ¿b < a?: [(1, 0, False)]
   optimizada: [0, 1, 3, 2]   correcta: [0, 1, 2, 3]
   intercambiando a_n y b_n: A = [0, 3], B = [1, 2]
   mismas respuestas: True; optimizada: [0, 1, 2, 3]   correcta: [0, 1, 2, 3]
n = 4: A = [0, 2, 4, 6], B = [1, 3, 5, 7]
   comparaciones (b, a) -> ¿b < a?: [(1, 0, False), (1, 2, True), (3, 2, False), (3, 4, True), (5, 4, False)]
   optimizada: [0, 1, 2, 3, 4, 5, 7, 6]   correcta: [0, 1, 2, 3, 4, 5, 6, 7]
   intercambiando a_n y b_n: A = [0, 2, 4, 7], B = [1, 3, 5, 6]
   mismas respuestas: True; optimizada: [0, 1, 2, 3, 4, 5, 6, 7]   correcta: [0, 1, 2, 3, 4, 5, 6, 7]

entradas al azar (valores distintos, n <= 30): falla en el 49.2%
```

Para reproducir los resultados y la figura:

```bash
python3 codigo/ej09_mezcla.py
python3 codigo/ej09_figuras.py
```

## Conclusión

- **Peor caso:** $2n - 2$ comparaciones. El potencial "elementos de $A$ sin contar el último más
  elementos de $B$" empieza en $2n - 1$, baja 1 por comparación y es al menos 2 antes de cada una.
- **Veredicto sin probarla:** mezclar exige $2n - 1$ comparaciones, así que una mezcla que nunca
  hace más de $2n - 2$ no puede ser correcta.
- **La entrada del adversario:** la intercalada $a_1 < b_1 < \dots < a_n < b_n$. La optimizada
  nunca compara $a_n$, y sobre esa entrada lo pone después de $b_n$. Intercambiar $a_n$ y $b_n$ da
  una entrada con las mismas respuestas en la que acierta, y por eso no puede acertar en las dos.
- **Exactamente:** falla si y solo si $a_n < b_n$, la mitad de las entradas al azar.
