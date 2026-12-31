# Pregunta 10: 

**[modelar] ★** Hay $n$ clases, cada una un intervalo de tiempo, y se quieren repartir en el mínimo de aulas sin que dos clases de una misma aula se solapen. La **profundidad** de la instancia es el mayor número de intervalos que contienen a un mismo instante. Demuestra que ningún reparto usa menos aulas que la profundidad. Diseña un goloso que use exactamente esa cantidad, demuéstralo e impleméntalo en $O(n \log n)$.

---

## Modelo

Cada clase es un intervalo semiabierto $I_i = [s_i, f_i)$ con $s_i < f_i$, como en el ejercicio 6: una clase que termina en el instante 10 y otra que empieza en 10 pueden ir en la misma aula. Dos clases **chocan** si sus intervalos se cortan, es decir, si $s_i < f_j$ y $s_j < f_i$. Un **reparto** asigna a cada clase un aula de modo que dos clases de la misma aula no choquen; se busca el mínimo número de aulas.

En términos de grafos: los vértices son las clases y hay una arista entre dos clases que chocan (el *grafo de intervalos*). Un reparto es una coloración propia, y el mínimo de aulas es el número cromático. La **profundidad**

$$D = \max_{x} \#\{\, i : s_i \le x < f_i \,\}$$

es el mayor número de clases en curso en un mismo instante. Como el número de clases en curso solo cambia en los extremos de los intervalos, el máximo se alcanza en algún $s_i$, y se calcula con un barrido: ordenar los $2n$ extremos, sumar 1 en cada inicio y restar 1 en cada fin, procesando los fines antes que los inicios en un mismo instante (por ser semiabiertos). Cuesta $O(n \log n)$.

## Ningún reparto usa menos aulas que la profundidad

**Lema 1.** Todo reparto usa al menos $D$ aulas.

*Demostración.* Sea $x$ un instante con $D$ clases en curso. Dos cualesquiera de ellas, $i$ y $j$, cumplen $s_i \le x < f_j$ y $s_j \le x < f_i$, así que $s_i < f_j$ y $s_j < f_i$: chocan. Entonces las $D$ clases van en aulas distintas dos a dos, y el reparto tiene al menos $D$ aulas. $\square$

**Observación (la profundidad es el mayor clique).** Las $D$ clases del lema forman un clique en el grafo de intervalos. Al revés, todo conjunto de clases que chocan dos a dos tiene un instante común: si $x = \max s_i$ sobre el conjunto y $s_k = x$, para cada clase $j$ del conjunto vale $s_j \le x$ y, como $j$ choca con $k$ (o es $k$), $x = s_k < f_j$. Así que $D$ es exactamente el tamaño del mayor clique. El lema dice que el número cromático es al menos el clique máximo, que vale en cualquier grafo; lo particular de los intervalos es que el goloso alcanza esa cota.

## Diseña un goloso que use exactamente esa cantidad

**Idea.** Recorrer las clases por **instante de inicio**. A cada una se le da un aula que ya esté libre en su inicio; solo si todas las aulas abiertas están ocupadas en ese instante se abre una nueva. Para saber rápido si hay un aula libre, se guardan las aulas en un montículo de mínimos ordenado por el fin de su última clase.

```
repartir(I):
    ordenar las clases por s_i
    H ← montículo vacío de pares (fin de la última clase, aula)
    aulas ← 0
    para cada clase i en ese orden:
        si H no está vacío y min(H).fin ≤ s_i:      # hay un aula libre en s_i
            (_, a) ← extraer el mínimo de H
        si no:                                       # todas ocupadas: aula nueva
            a ← aulas; aulas ← aulas + 1
        aula[i] ← a
        insertar (f_i, a) en H
    devolver aula, aulas
```

**Invariante.** Después de procesar cada clase, $H$ tiene exactamente un par por aula abierta, con el fin de la última clase asignada a esa aula. Vale al principio (sin aulas) y cada iteración lo conserva: si se reusa el aula $a$, se saca su par y se pone el nuevo; si se abre una, se agrega su par.

## Demuéstralo

**Lema 2 (el reparto es válido).** Dos clases de la misma aula no chocan.

*Demostración.* Las clases de un aula se le asignan en orden de inicio, y cada una solo se asigna si el fin de la anterior del aula, que es el par del aula en $H$ por el invariante, es $\le$ su inicio. Entonces, en cada aula, las clases $c_1, c_2, \dots$ en orden de asignación cumplen $f_{c_q} \le s_{c_{q+1}}$, y como $s_{c_{q+1}} < f_{c_{q+1}}$, también $f_{c_1} \le f_{c_2} \le \dots$. Para $p < q$, $f_{c_p} \le f_{c_{q-1}} \le s_{c_q}$, así que $c_p$ y $c_q$ no chocan. $\square$

**Lema 3 (el goloso usa a lo sumo $D$ aulas).** Si el goloso abre el aula número $d$ al procesar la clase $j$, entonces hay $d$ clases en curso en el instante $s_j$; por lo tanto $d \le D$.

*Demostración.*
1. El goloso abre un aula nueva solo si $H$ está vacío o $\min(H).\text{fin} > s_j$. Por el invariante, eso dice que cada una de las $d - 1$ aulas abiertas tiene una última clase $c$ con $f_c > s_j$.
2. Esa clase $c$ se procesó antes que $j$, así que $s_c \le s_j$ (el recorrido es por inicio).
3. Entonces $s_c \le s_j < f_c$: cada una de esas $d - 1$ clases está en curso en $s_j$. Son distintas, porque están en aulas distintas.
4. La clase $j$ también está en curso en $s_j$, y es distinta de las anteriores (todavía no tenía aula).
5. Hay $d$ clases en curso en $s_j$, y por la definición de profundidad, $d \le D$. $\square$

**Teorema.** El goloso devuelve un reparto válido con exactamente $D$ aulas, que es el mínimo.

**Demostración.** Por el Lema 2 el reparto es válido. Si el goloso abre $k$ aulas, el Lema 3 aplicado a la apertura de la última da $k \le D$, y el Lema 1, aplicado a este reparto, da $k \ge D$. Entonces $k = D$, y ningún reparto puede usar menos (Lema 1). Con $n = 0$ el goloso abre 0 aulas y $D = 0$. $\blacksquare$

**Qué se usó y qué no.**
- **El orden por inicio es esencial**: es el paso 2 del Lema 3. Con otro orden el mismo goloso puede usar más aulas. El script encuentra $\{[8,10), [10,13), [3,6), [2,8), [6,12)\}$, de profundidad 2: recorriendo **por fin** y poniendo cada clase en la primera aula donde no choca, $[3,6)$ va al aula 1, $[2,8)$ al aula 2, $[8,10)$ al aula 1, y $[6,12)$ choca con $[8,10)$ en el aula 1 y con $[2,8)$ en el aula 2, así que abre una tercera. Recorriendo por inicio salen 2.
- **Qué aula libre se elige no importa**: el Lema 3 solo mira si hay alguna. El montículo da la que se liberó antes, pero cualquiera serviría; el montículo está para saber en $O(\log n)$ si hay alguna libre.
- **Los intervalos semiabiertos** importan en la condición $\min(H).\text{fin} \le s_i$ y en el barrido (fines antes que inicios). Con intervalos cerrados habría que usar $<$ en los dos lugares, y el teorema vale igual.

**Ejemplo.** Las 12 clases de la figura 1 tienen profundidad 3: en el instante 1 están en curso $[0,3)$, $[1,5)$ y $[1,2)$. El goloso usa 3 aulas:

| Aula | Clases |
|---|---|
| 1 | $[0,3)$, $[3,6)$, $[6,8)$, $[8,11)$ |
| 2 | $[1,5)$, $[5,9)$, $[9,12)$ |
| 3 | $[1,2)$, $[2,4)$, $[4,7)$, $[7,10)$, $[10,13)$ |

y la fuerza bruta confirma que no se puede con 2. Las aulas 2 y 3 se abren en el instante 1, cuando llegan $[1,5)$ y $[1,2)$ con las aulas abiertas ocupadas; a partir de ahí siempre hay alguna libre.

## Impleméntalo en O(n log n)

La implementación de `extra 10/generate.py` es la del pseudocódigo, con `heapq`:

```python
def repartir(I):
    orden = sorted(range(len(I)), key=lambda i: I[i][0])
    aula, libres, total = [None] * len(I), [], 0
    for i in orden:
        s, f = I[i]
        if libres and libres[0][0] <= s:
            _, a = heapq.heappop(libres)
        else:
            a, total = total, total + 1
        aula[i] = a
        heapq.heappush(libres, (f, a))
    return aula, total
```

**Costo.** Ordenar cuesta $O(n \log n)$. Cada clase hace a lo sumo una extracción y exactamente una inserción en un montículo de a lo sumo $D \le n$ elementos, $O(\log n)$ cada una. En total $O(n \log n)$ en tiempo (de hecho $O(n \log n + n \log D)$) y $O(n)$ en espacio.

**Comprobación.** En 3000 instancias al azar de hasta 9 clases, el script verifica con `assert` que el reparto es válido y que el número de aulas es igual a la profundidad y al mínimo por fuerza bruta (backtracking). Para medir el tiempo usa instancias al azar de hasta un millón de clases; en la corrida guardada en `salida.txt`:

| $n$ | segundos | aulas | profundidad |
|---|---|---|---|
| 1 000 | 0,001 | 67 | 67 |
| 10 000 | 0,007 | 81 | 81 |
| 100 000 | 0,096 | 81 | 81 |
| 300 000 | 0,338 | 81 | 81 |
| 1 000 000 | 1,291 | 84 | 84 |

Los tiempos cambian un poco de una corrida a otra, y con $n = 1000$ son demasiado chicos para medirlos bien. En el tramo grande crecen como $n \log n$ (figura 5): de $10^5$ a $10^6$ clases el tiempo se multiplica por algo más de 13, un poco más que el factor 10 de $n$.

**Conclusión.** En un instante con $D$ clases en curso, esas $D$ clases chocan dos a dos y necesitan $D$ aulas distintas, así que nadie usa menos. El goloso que recorre por inicio y abre un aula solo cuando todas están ocupadas no usa más: cuando abre la $d$-ésima, las últimas clases de las otras $d - 1$ aulas y la clase nueva están en curso en el mismo instante, así que $d \le D$. Con un montículo de fines, cuesta $O(n \log n)$.

## Código

`extra 10/generate.py` implementa `profundidad` (barrido), `repartir` (el goloso con montículo), un oráculo de mínimo de aulas por backtracking y el goloso de "primera aula libre" con un orden cualquiera para el contraejemplo; además mide el tiempo. La salida queda en `salida.txt`.

**`fig1_instancia_y_reparto.png` (el problema y el reparto).** Las 12 clases del ejemplo, ordenadas por inicio y coloreadas por aula. La línea roja marca el instante 1, donde están en curso 3 clases: la profundidad.

**`fig2_goloso_paso_a_paso.gif` (animación paso a paso).** El goloso asigna las clases en orden de inicio, una por fotograma; la línea roja marca el inicio de la clase actual, y el título dice si fue a un aula libre o si abrió una nueva porque todas estaban ocupadas, con el número de aulas abiertas.

**`fig3_demostracion.png` (Lema 3).** El esquema de la cota superior: cuando la clase $j$ abre el aula $d$, la última clase de cada aula ocupada cumple $s \le s_j < f$, así que junto con $j$ hay $d$ clases en curso en $s_j$.

**`fig4_el_orden_importa.png` (qué se usó).** El contraejemplo de profundidad 2: recorriendo por fin, la primera aula libre termina usando 3 aulas; recorriendo por inicio, 2.

**`fig5_tiempo.png` (Impleméntalo en O(n log n)).** El tiempo medido de `repartir` en escala log-log, contra $c \cdot n \log_2 n$ ajustada en el punto más grande. Respalda el análisis de costo, pero no lo sustituye.
