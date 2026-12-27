# Ejercicio 2: el torneo, paso a paso

## Enunciado

> **El torneo, paso a paso** (capítulos 3 y 5). Traza el torneo del capítulo 5, §7,
> sobre 31, 8, 57, 22, 40, 13, 65, 9. Escribe cada ronda, cuenta las comparaciones de
> las dos fases y compáralas con $n + \lceil \log_2 n \rceil - 2$. Enuncia el
> invariante que vale al final de cada ronda de la primera fase y explica por qué
> garantiza que el segundo mayor está entre los rivales directos del máximo.

## Algoritmo

Los elementos juegan por parejas y el ganador pasa a la ronda siguiente. Cada jugador guarda la lista de los rivales a los que venció. En la segunda fase se busca el mayor entre los rivales directos del máximo.

Código: [ejercicio_02.py](codigo/ejercicio_02.py).

## Comprobación

Salida de `python codigo/ejercicio_02.py`:

```text
entrada: [31, 8, 57, 22, 40, 13, 65, 9]
ronda 1: 31-8, 57-22, 40-13, 65-9   (comparaciones: 4)
    sigue 31, venció a [8]
    sigue 57, venció a [22]
    sigue 40, venció a [13]
    sigue 65, venció a [9]
ronda 2: 31-57, 40-65   (comparaciones: 2)
    sigue 57, venció a [22, 31]
    sigue 65, venció a [9, 40]
ronda 3: 57-65   (comparaciones: 1)
    sigue 65, venció a [9, 40, 57]
máximo 65, sus rivales directos [9, 40, 57], segundo 57
fase 1: 7, fase 2: 2, total: 9; fórmula: 9

    n  peor medido  fórmula
    2            1        1
    3            3        3
    5            6        6
    8            9        9
   13           15       15
   64           68       68
  100          105      105
 1000         1008     1008
invariante: se cumple en 6500 rondas
```

## Demostraciones y análisis

### Rondas e invariante

Se suponen $n\ge2$ claves distintas. Tras $r$ rondas, cada bloque consecutivo de $2^r$ entradas, salvo quizá el último más corto, conserva a su máximo como único jugador vivo. Su lista contiene exactamente a quienes derrotó en persona, en orden de ronda. Cada eliminado tiene una cadena de derrotas que termina en el ganador de su bloque.

**Inicialización.** Cada bloque tiene un solo elemento. Su jugador es el máximo, no tiene derrotas ni rivales anotados.

**Mantenimiento.** Al enfrentar los máximos de dos bloques vecinos, el mayor es el máximo de la unión. Se agrega a su lista el perdedor de ese partido. Los rivales anteriores del perdedor son derrotas indirectas y permanecen en el historial de rondas. Si sobra un jugador, su bloque pasa intacto, sin añadir comparaciones ni rivales.

**Conclusión.** El número de vivos pasa de $v$ a $\lceil v/2\rceil$ y disminuye si $v>1$. Al final hay un único bloque. El segundo mayor solo pudo perder ante el máximo. Por eso basta hallar el mayor de la lista del campeón.

**Traza.** Avanzan $31,57,40,65$ tras cuatro partidos, después $57,65$ tras dos y por último $65$ tras uno. Sus rivales fueron $9,40,57$. Comparar $9$ con $40$ y luego $40$ con $57$ da el segundo mayor, $57$. Se hicieron $4+2+1+2=9$ comparaciones.

### Costo y optimalidad

Cada partido elimina a uno. La primera fase cuesta $n-1$ comparaciones. Si el máximo jugó $d$ veces, la segunda cuesta $d-1$. Hay $\lceil\log_2 n\rceil$ rondas y el jugador de la primera posición puede ganarlas todas. Por tanto, el peor caso exacto es

```math
(n-1)+\lceil\log_2 n\rceil-1=n+\lceil\log_2 n\rceil-2.
```

**Adversario.** Cada invicto empieza con peso $1$. Entre invictos gana el de mayor peso y suma ambos pesos. Si empatan, se elige cualquiera. Un invicto siempre vence a un eliminado. Entre eliminados se favorece a quien perdió por primera vez más tarde. Estas respuestas son coherentes con un orden total que coloca primero a los invictos y luego a los eliminados en orden inverso de su primera derrota.

Hacen falta $n-1$ primeras derrotas, pues dos invictos aún podrían ser el máximo. En una victoria el peso del ganador a lo sumo se duplica. Para llegar a peso $n$, el campeón tuvo que eliminar al menos a $\lceil\log_2 n\rceil$ invictos. Cada uno todavía puede ser segundo mientras solo haya perdido ante el campeón. Para descartar a todos menos uno hacen falta otras $\lceil\log_2 n\rceil-1$ derrotas, distintas de las primeras. Se alcanza así la cota mínima exacta. El historial de rondas ocupa $O(n)$ espacio, pues los tamaños de las rondas decrecen geométricamente.
