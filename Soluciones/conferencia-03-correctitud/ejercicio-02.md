# Ejercicio 2 - Misra-Gries


> **Misra-Gries.** Generaliza Boyer-Moore para encontrar todos los elementos que
> aparecen más de $n/k$ veces, usando $k - 1$ pares candidato-contador. Enuncia el
> invariante, demuéstralo y di cuántas pasadas hacen falta.

## La idea

En Boyer-Moore se tachan parejas de elementos distintos. Aquí se tachan **grupos de
$k$ elementos distintos**. Si un elemento $m$ aparece más de $n/k$ veces y tacho un
grupo de $k$ distintos, a lo sumo una de las copias tachadas es de $m$, así que $m$
sigue apareciendo más de $(n - k)/k$ veces en lo que queda. Lo que sobrevive al final
son copias de a lo sumo $k - 1$ elementos distintos, y todo elemento frecuente tiene
que estar entre ellos.

Para $k = 2$ es exactamente Boyer-Moore: un par candidato-contador, y se tachan
parejas.

## El algoritmo

Se guardan $k - 1$ pares (candidato, contador). Un par con contador 0 está libre. Para
cada elemento $x$:

1. Si $x$ es el candidato de un par con contador positivo, ese contador sube.
2. Si no, y hay un par libre, $x$ pasa a ser su candidato con contador 1.
3. Si no, todos los contadores bajan en 1: $x$ se cancela con una copia de cada
   candidato.

Después, una segunda pasada cuenta cada candidato con contador positivo y se queda con
los que aparecen más de $n/k$ veces.

```python
def misra_gries(A, k):
    cand = [None] * (k - 1)      # k - 1 pares candidato-contador
    c = [0] * (k - 1)
    for x in A:
        j = next((j for j in range(k - 1) if c[j] > 0 and cand[j] == x), None)
        if j is not None:                 # x ya es candidato
            c[j] += 1
        elif 0 in c:                      # hay un lugar libre
            j = c.index(0)
            cand[j], c[j] = x, 1
        else:                             # x se cancela con una copia de cada candidato
            for j in range(k - 1):
                c[j] -= 1
    vivos = [cand[j] for j in range(k - 1) if c[j] > 0]
    return [x for x in vivos if k * A.count(x) > len(A)]   # segunda pasada
```

Como en la conferencia, los elementos solo se comparan por igualdad.

## El invariante

Después de procesar el prefijo $A[1..i]$:

> los candidatos con contador positivo son distintos entre sí, y el prefijo se puede
> partir en grupos de $k$ elementos distintos más, para cada par $j$, $c_j$ copias de
> su candidato.

*Inicialización.* Antes de empezar, el prefijo es vacío y todos los contadores son 0:
cero grupos y ninguna copia. No hay candidatos vivos, así que la primera parte vale
trivialmente.

*Mantenimiento.* Supongamos que vale para $A[1..i]$ y procesamos $x = A[i+1]$. Un caso
por rama:

- **Rama 1**, $x$ es el candidato vivo del par $j$. La partición nueva es la misma con
  una copia más de ese candidato, y $c_j$ sube en 1. Los candidatos vivos no cambian.
- **Rama 2**, $x$ no es ningún candidato vivo y el par $j$ está libre. La partición
  nueva es la misma más una copia de $x$, que es lo que dice $c_j = 1$. Como $x$ no era
  candidato vivo, los vivos siguen siendo distintos.
- **Rama 3**, $x$ no es ningún candidato vivo y no hay pares libres. Entonces hay
  exactamente $k - 1$ candidatos vivos, distintos entre sí por el invariante, y
  distintos de $x$. Juntando $x$ con una copia de cada uno se forma un grupo de $k$
  elementos distintos. Cada par se queda con una copia menos, que es lo que hace el
  algoritmo al bajar todos los contadores. Un par que queda en 0 deja de estar vivo, y
  quitar vivos no rompe la distinción.

*Conclusión.* Al terminar, $A$ entero se parte en $g$ grupos de $k$ distintos más
$\sum_j c_j$ copias de los candidatos, con $n = kg + \sum_j c_j$, así que $g \le n/k$.
Sea $m$ un elemento que aparece más de $n/k$ veces, y supongamos que no es candidato
vivo al final. Entonces todas sus copias están en los grupos, a lo sumo una por grupo
porque los elementos de un grupo son distintos. En total aparece a lo sumo
$g \le n/k$ veces. Contradicción. $\square$

El teorema es: **todo elemento que aparece más de $n/k$ veces es un candidato vivo**.
Igual que en Boyer-Moore, tiene la forma "si es frecuente, es candidato", y la
recíproca es falsa.

## Cuántas pasadas

**Dos**, y la segunda no sobra por la misma razón que en la sección 5. Un candidato
vivo puede no ser frecuente. Con $k = 3$ y la entrada `A B C D`: `A` y `B` ocupan los
dos pares, `C` los cancela a los dos, y `D` entra con contador 1. `D` aparece una vez,
y $1 \le 4/3$, así que no es frecuente. Sin la segunda pasada el algoritmo devolvería
`D`.

La segunda pasada cuenta a lo sumo $k - 1$ candidatos. Por el teorema, los
frecuentes están todos entre ellos, así que contar y filtrar da exactamente la
respuesta.

Comprobé el invariante ejecutándolo como en la sección 4 (para la partición en grupos
uso que un multiconjunto de tamaño $kg$ se parte en $g$ grupos de $k$ distintos si y
solo si ningún elemento aparece más de $g$ veces: se ordena y se reparte la posición
$t$ al grupo $t \bmod g$), y el algoritmo completo contra un oráculo que cuenta todo:

```python
import random
from collections import Counter

def oraculo(A, k):
    return {x for x, v in Counter(A).items() if k * v > len(A)}

random.seed(4)
malos = 0
for _ in range(20_000):
    k = random.randint(2, 6)
    A = [random.choice("ABCDEFG") for _ in range(random.randint(1, 20))]
    malos += set(misra_gries(A, k)) != oraculo(A, k)
print("fallos contra el oráculo:", malos, "de 20000")
```

```
fallos contra el oráculo: 0 de 20000
```

La versión vigilada del invariante pasó sin fallos en 22 696 prefijos.

## Costo

Memoria $O(k)$: los $k - 1$ pares. En tiempo, buscar si $x$ es candidato cuesta
$k - 1$ comparaciones de igualdad, y la rama 3 toca los $k - 1$ contadores, así que
cada elemento cuesta $O(k)$ y la primera pasada $O(nk)$. La segunda pasada cuenta
$k - 1$ candidatos sobre el arreglo, otra vez $O(nk)$.

La rama 3 en realidad es barata en conjunto, y es un argumento de la conferencia 4: cada
vez que se ejecuta baja $k - 1$ contadores, y en total los contadores no pueden bajar
más de lo que subieron, que es a lo sumo $n$. Así que la rama 3 se ejecuta a lo sumo
$n / (k-1)$ veces y cuesta $O(n)$ en total. Lo que deja el costo en $O(nk)$ es buscar
si $x$ ya es candidato, que en esta implementación son $k - 1$ comparaciones de
igualdad por elemento.
