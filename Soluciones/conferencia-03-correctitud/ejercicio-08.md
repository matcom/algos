# Ejercicio 8 - Un receptor que miente


> Un receptor miente sobre sus preferencias. Construye una instancia de $3 \times 3$ en
> la que, con Gale-Shapley, consigue una pareja mejor que diciendo la verdad.

## Cómo buscarla

Por el ejercicio 5, diciendo la verdad cada receptor termina con su **peor** pareja
válida. Así que un receptor solo puede ganar algo si la instancia tiene más de un
emparejamiento estable: tiene que haber una pareja válida mejor para él, que el
algoritmo no le da. La idea de la mentira es **rechazar a alguien que en realidad
aceptaría**, para que ese proponente siga proponiendo y desate una cadena de rechazos
que termine con alguien mejor tocando a su puerta.

## La instancia

Proponentes $a_1, a_2, a_3$ y receptores $b_1, b_2, b_3$, con preferencias verdaderas:

| proponente | preferencias | | receptor | preferencias |
|---|---|---|---|---|
| $a_1$ | $b_1 > b_2 > b_3$ | | $b_1$ | $a_2 > a_1 > a_3$ |
| $a_2$ | $b_2 > b_1 > b_3$ | | $b_2$ | $a_1 > a_2 > a_3$ |
| $a_3$ | $b_1 > b_2 > b_3$ | | $b_3$ | $a_1 > a_2 > a_3$ |

El que miente es $b_1$. Su favorito es $a_2$.

**Diciendo la verdad** (con la cola de la conferencia):

1. $a_1$ le propone a $b_1$, que está libre y acepta.
2. $a_2$ le propone a $b_2$, que acepta.
3. $a_3$ le propone a $b_1$. $b_1$ prefiere $a_1$ a $a_3$, rechaza a $a_3$.
4. $a_3$ le propone a $b_2$. $b_2$ prefiere $a_2$, rechaza a $a_3$.
5. $a_3$ le propone a $b_3$, que acepta.

Resultado: $a_1$–$b_1$, $a_2$–$b_2$, $a_3$–$b_3$. El receptor $b_1$ termina con
$a_1$, su segundo.

**Mintiendo**, $b_1$ declara $a_2 > a_3 > a_1$: pone a $a_1$ último.

1. $a_1$ le propone a $b_1$, que acepta (está libre).
2. $a_2$ le propone a $b_2$, que acepta.
3. $a_3$ le propone a $b_1$. Según la lista declarada, $b_1$ prefiere $a_3$ a $a_1$:
   se queda con $a_3$ y **suelta a $a_1$**.
4. $a_1$ le propone a $b_2$. $b_2$ prefiere $a_1$ a $a_2$: se queda con $a_1$ y suelta
   a $a_2$.
5. $a_2$ le propone a $b_1$, su segunda opción. $b_1$ prefiere $a_2$ a $a_3$: se queda
   con $a_2$ y suelta a $a_3$.
6. $a_3$ le propone a $b_2$, que prefiere $a_1$. Rechazado.
7. $a_3$ le propone a $b_3$, que acepta.

Resultado: $a_1$–$b_2$, $a_2$–$b_1$, $a_3$–$b_3$. El receptor $b_1$ termina con $a_2$,
**su favorito de verdad**. La mentira le sirvió.

La cadena es la que buscábamos. Al soltar a $a_1$, $b_1$ lo manda a $b_2$, que lo
prefiere a $a_2$; eso libera a $a_2$, que vuelve a $b_1$. Fíjate que $b_1$ usa a $a_3$
como "pareja de paso": lo acepta un rato solo para tener una excusa para soltar a
$a_1$.

## Lo comprobé con el código de la conferencia

```python
# gale_shapley, pares_bloqueantes, todos_estables: las de la conferencia 3
pref_a = [[0, 1, 2],    # a1: b1 > b2 > b3
          [1, 0, 2],    # a2: b2 > b1 > b3
          [0, 1, 2]]    # a3: b1 > b2 > b3
verdad = [[1, 0, 2],    # b1: a2 > a1 > a3
          [0, 1, 2],    # b2: a1 > a2 > a3
          [0, 1, 2]]    # b3: a1 > a2 > a3
mentira = [[1, 2, 0]] + verdad[1:]   # b1 dice: a2 > a3 > a1

for nombre, pref_b in [("verdad", verdad), ("mentira de b1", mentira)]:
    M, k = gale_shapley(pref_a, pref_b)
    print(nombre + ":", ", ".join(f"a{a+1}-b{b+1}" for a, b in enumerate(M)),
          f"({k} propuestas)")
    print("   bloqueantes según las preferencias verdaderas:",
          pares_bloqueantes(M, pref_a, verdad))
print("estables con las verdaderas:",
      [", ".join(f"a{a+1}-b{b+1}" for a, b in enumerate(M))
       for M in todos_estables(pref_a, verdad)])
```

```
verdad: a1-b1, a2-b2, a3-b3 (5 propuestas)
   bloqueantes según las preferencias verdaderas: []
mentira de b1: a1-b2, a2-b1, a3-b3 (7 propuestas)
   bloqueantes según las preferencias verdaderas: []
estables con las verdaderas: ['a1-b1, a2-b2, a3-b3', 'a1-b2, a2-b1, a3-b3']
```

Con las estrategias de pila y al azar el resultado es el mismo en los dos casos, como
tiene que ser por el teorema de la sección 9.

## Lo que muestra

- La instancia verdadera tiene **dos** emparejamientos estables. Gale-Shapley da el
  primero, el mejor para los proponentes. La mentira de $b_1$ hace que el algoritmo
  devuelva el segundo, que es el mejor para los receptores. Y ese segundo sigue siendo
  estable con las preferencias verdaderas: nadie puede quejarse de que $b_1$ haya
  mentido mirando el resultado.
- $b_2$ también sale ganando sin haber mentido: pasa de $a_2$ a $a_1$, su favorito.
  Los que pierden son $a_1$ y $a_2$, que bajan a su segunda opción.
- La asimetría con el teorema de Dubins y Freedman se puede intuir, aunque esto no es
  una demostración: al proponente, Gale-Shapley ya le da lo mejor que puede tener en
  un emparejamiento estable, y al receptor le da lo peor, así que al receptor le queda
  margen para ganar. Es otra cara de lo que dice la conferencia: el algoritmo no es
  neutral, y decidir quién propone es decidir quién puede ganar mintiendo.
