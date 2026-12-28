# Ejercicio 3 - Boyer-Moore con dos símbolos


> Demuestra que con un alfabeto de dos símbolos el contador final de Boyer-Moore es la
> diferencia entre las dos cuentas, y deduce que el atajo de la sección 5 nunca se
> equivoca en ese caso.

Llamo `A` y `B` a los dos símbolos, y $n_A$, $n_B$ a cuántas veces aparece cada uno en
el arreglo, con $n_A + n_B = n$. La afirmación precisa es que el contador final vale
$c = |n_A - n_B|$, y que si $c > 0$ el candidato es el símbolo que más aparece.

## El contador es la diferencia

Uso el invariante de la sección 4 tal cual. Al terminar, el arreglo se parte en
parejas de elementos distintos más $c$ copias del candidato.

Con dos símbolos, una pareja de elementos distintos solo puede ser `A`–`B`. Así que si
hay $t$ parejas, aportan $t$ copias de `A` y $t$ de `B`. Las $c$ copias sueltas son
todas del candidato. Si el candidato es `A`:

$$n_A = t + c, \qquad n_B = t, \qquad \text{y entonces} \qquad c = n_A - n_B.$$

Si es `B`, igual con los papeles cambiados: $c = n_B - n_A$. Como $c \ge 0$, en los dos
casos $c = |n_A - n_B|$, y cuando $c > 0$ el candidato es el que tiene más copias.
$\square$

El argumento vale también para cada prefijo, no solo al final, porque el invariante
vale en cada paso.

## El atajo nunca se equivoca

El atajo devuelve el candidato si $c > 0$ y "no hay mayoría" si $c = 0$. Comparo con la
respuesta correcta en los dos casos.

- **Si $c = 0$:** $n_A = n_B = n/2$. Ningún símbolo aparece más de $n/2$ veces, así
  que no hay mayoría. El atajo responde "no hay mayoría". Bien.
- **Si $c > 0$:** digamos que el candidato es `A`, así que $n_A - n_B = c > 0$, o sea
  $n_A > n_B$. Como $n_A + n_B = n$, eso es lo mismo que $n_A > n/2$: `A` es mayoría.
  El atajo devuelve `A`. Bien.

En los dos casos el atajo coincide con la respuesta correcta. $\square$

## Dónde se usó que hay dos símbolos

En un solo lugar, pero es decisivo: "más que el otro" es lo mismo que "más que la
mitad" solo cuando hay dos. Con tres símbolos, en `A B C` el contador final es 1 con
candidato `C`, y `C` aparece una vez de tres. Ser el que sobrevive a la cancelación no
dice nada sobre la mitad.

Es lo que dice la sección 5 de la conferencia: una batería de pruebas binaria no puede
atrapar el atajo, porque sobre alfabetos binarios el atajo es correcto. Lo comprobé
sobre todas las cadenas binarias de largo 1 a 16:

```python
from itertools import product

def primera_pasada(A):
    candidato, c = None, 0
    for x in A:
        if c == 0:
            candidato, c = x, 1
        elif x == candidato:
            c += 1
        else:
            c -= 1
    return candidato, c

def mayoria_atajo(A):
    candidato, c = primera_pasada(A)
    return candidato if c > 0 else None

def oraculo(A):
    for x in set(A):
        if 2 * A.count(x) > len(A):
            return x
    return None

casos = 0
for n in range(1, 17):
    for A in product("AB", repeat=n):
        candidato, c = primera_pasada(A)
        assert c == abs(A.count("A") - A.count("B"))
        assert mayoria_atajo(A) == oraculo(A)
        casos += 1
print("comprobado en las", casos, "cadenas binarias de largo 1 a 16")
```

```
comprobado en las 131070 cadenas binarias de largo 1 a 16
```

Son $2^1 + 2^2 + \dots + 2^{16} = 2^{17} - 2 = 131\,070$ cadenas, todas.
