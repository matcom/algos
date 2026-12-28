# Ejercicio 5 - El receptor recibe su peor pareja válida


> Demuestra que Gale-Shapley le da a cada receptor su **peor** pareja válida.

## Qué hay que demostrar

Igual que en la sección 9, un proponente $a$ es **pareja válida** de un receptor $b$ si
existe algún emparejamiento estable donde están juntos. Sea $M$ el resultado de
Gale-Shapley y $M(b)$ la pareja de $b$ en $M$. Hay que ver dos cosas:

1. $M(b)$ es pareja válida de $b$.
2. Para cualquier otra pareja válida $a'$ de $b$, el receptor $b$ prefiere $a'$ a
   $M(b)$.

La primera es inmediata: por el teorema de la sección 8, $M$ es estable, y en $M$ están
juntos $b$ y $M(b)$.

## La demostración

Uso el teorema de la sección 9: en $M$, cada proponente está con $\text{mejor}(a)$, su
pareja válida favorita.

Por contradicción. Sea $a = M(b)$, y supongamos que $b$ tiene una pareja válida $a'$
que le gusta **menos** que $a$, o sea, $b$ prefiere $a$ a $a'$. Como $a'$ es válida,
existe un emparejamiento estable $M'$ con $(a', b) \in M'$. En $M'$, el proponente $a$
está con algún receptor $b' \ne b$ (porque $b$ está con $a'$).

Miro a $a$:

- $b' = M'(a)$ es pareja válida de $a$, porque $M'$ es estable.
- $b = M(a) = \text{mejor}(a)$ es la pareja válida que $a$ prefiere entre todas.
- Como $b' \ne b$, el proponente $a$ prefiere $b$ a $b'$.

Miro a $b$: por hipótesis, $b$ prefiere $a$ a $a' = M'(b)$.

Entonces, en $M'$, el par $(a, b)$ no está emparejado, $a$ prefiere $b$ a su pareja
$b'$, y $b$ prefiere $a$ a su pareja $a'$. Es una pareja bloqueante de $M'$, que era
estable. Contradicción. $\square$

Así que todo emparejamiento estable le da a $b$ alguien que le gusta al menos tanto
como $M(b)$. Dicho al revés, $M$ es el emparejamiento estable que peor trata a todos
los receptores a la vez.

## Lo que hay detrás

La demostración no usa nada del algoritmo directamente. Usa solo dos cosas: que el
resultado es estable, y que a cada proponente le da su mejor pareja válida. O sea, lo
que realmente se demostró es un lema más general:

> En cualquier emparejamiento estable donde todos los proponentes tienen su mejor
> pareja válida, todos los receptores tienen la peor.

La intuición: lo que es bueno para un lado es malo para el otro, porque si un
receptor pudiera estar mejor en otro emparejamiento estable, el proponente que
"perdería" formaría con él una pareja bloqueante.

## Comprobación

Con 300 instancias aleatorias de $5 \times 5$, enumerando todos los emparejamientos
estables por fuerza bruta (las funciones son las de la conferencia):

```python
import random
# gale_shapley, instancia, todos_estables: las de la conferencia 3

rng = random.Random(12)
peor = varios = 0
for _ in range(300):
    pref_a, pref_b = instancia(5, rng)
    M, _ = gale_shapley(pref_a, pref_b)
    pareja_de_b = {b: a for a, b in enumerate(M)}
    estables = todos_estables(pref_a, pref_b)
    varios += len(estables) > 1
    peor += all(
        pref_b[b].index(pareja_de_b[b]) ==
        max(pref_b[b].index(E.index(b)) for E in estables)
        for b in range(5))
print("receptores con su peor pareja válida:", peor, "de 300")
print("instancias con más de un emparejamiento estable:", varios)
```

```
receptores con su peor pareja válida: 300 de 300
instancias con más de un emparejamiento estable: 141
```

La segunda línea importa: en las instancias con un solo emparejamiento estable, "el
mejor" y "el peor" coinciden y la prueba no dice nada. Que casi la mitad tenga más de
uno es lo que hace que la comprobación tenga contenido.
