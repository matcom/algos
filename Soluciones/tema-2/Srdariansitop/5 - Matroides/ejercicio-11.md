# Pregunta 11: 

**[implementar y medir]** El oráculo `cabe` de la §8 cuesta $O(n)$ por consulta, y el goloso de tareas cuesta $O(n^2)$. Implementa otra versión: cada tarea aceptada se coloca en la casilla libre más tardía que no pase su plazo, y se rechaza si no hay ninguna; encuentra esa casilla con un union-find sobre las casillas. Demuestra que acepta las mismas tareas que `tareas`, y compara los tiempos de las dos para $n = 10^3, 10^4, 10^5$ con plazos y penalizaciones al azar. La versión cuadrática tardaría casi una hora con $n = 10^5$: mídela hasta $10^4$ y extrapola.

---

## Modelo

Hay $n$ tareas unitarias con plazos $d_i \in \{1, \dots, n\}$ y penalizaciones $w_i \ge 0$ (§8). La máquina tiene $n$ **casillas** de tiempo, $1, \dots, n$, y la casilla $s$ va del instante $s - 1$ al $s$. Una tarea en la casilla $s$ llega a tiempo si $s \le d_i$.

**Costo de la versión del capítulo.** `tareas` llama a `goloso` con el oráculo `cabe`. Para cada una de las $n$ tareas, el goloso arma la lista `S + [e]` y `cabe` recorre esa lista y los $n$ instantes, así que cada consulta cuesta $\Theta(n)$ y el total es $\Theta(n^2)$, más el ordenamiento.

## La versión con union-find

Se recorren las tareas por penalización decreciente, igual que en el goloso. Cada tarea $i$ busca **la casilla libre más tardía $s \le d_i$**: si existe, la tarea se coloca ahí, y si no, se rechaza.

**El union-find.** Cada casilla $s \in \{0, 1, \dots, n\}$ tiene un padre. La casilla $0$ es ficticia y significa "no hay casilla libre". Se mantiene el invariante:

> la raíz de $s$ es la casilla libre más tardía $\le s$, o 0 si no hay ninguna.

- Al principio todas las casillas están libres y cada una es su propia raíz.
- Para la tarea $i$ se calcula $s = \mathrm{raíz}(d_i)$. Si $s = 0$, se rechaza.
- Si no, se coloca en $s$ y se une $s$ con $s - 1$ (padre$[s] = s - 1$). Desde entonces, toda búsqueda que llegue a $s$ sigue hacia la izquierda, hasta la casilla libre más tardía $\le s - 1$, y el invariante se conserva.

```python
def tareas_uf(d, w):
    n = len(d)
    padre = list(range(n + 1))

    def raiz(s):                          # con compresión de caminos, iterativa
        r = s
        while padre[r] != r:
            r = padre[r]
        while padre[s] != r:
            padre[s], s = r, padre[s]
        return r

    casilla = [0] * (n + 1)               # casilla[s] = tarea en la casilla s (+1), 0 libre
    rechazadas = []
    for i in sorted(range(n), key=lambda i: -w[i]):
        s = raiz(d[i])
        if s == 0:
            rechazadas.append(i)
        else:
            casilla[s] = i + 1
            padre[s] = s - 1
    orden = [casilla[s] - 1 for s in range(1, n + 1) if casilla[s]]
    return orden, rechazadas
```

El horario es directamente el de las casillas, todas a tiempo, y las rechazadas van después.

**Costo.** Ordenar cuesta $O(n \log n)$. Después hay $n$ búsquedas y a lo sumo $n$ uniones. Con compresión de caminos, sin unión por rango (porque la unión tiene que ir siempre hacia $s - 1$), el costo total de esas operaciones es $O(n \log n)$. El resultado se cita, no se demuestra aquí; en la práctica se comporta casi como lineal. En total, $O(n \log n)$ contra $\Theta(n^2)$.

En la instancia de la §8 ($d = (4, 2, 2, 1, 3, 2)$), las casillas 1 a 4 quedan con las tareas 3, 2, 5 y 1, y se rechazan la 4 y la 6, igual que en `tareas`.

## Acepta las mismas tareas que `tareas`

Las dos versiones examinan las tareas en el mismo orden (el mismo `sorted` por $-w$, que es estable). Basta ver que, en cada paso, toman la misma decisión. Por inducción, supongamos que hasta ahora aceptaron el mismo conjunto $A$, y sea $x$ la tarea examinada. `tareas` acepta $x$ si y solo si $A \cup \{x\}$ cabe, es decir, si $N_t(A \cup \{x\}) \le t$ para todo $t$ (Lema 3). Hay que demostrar:

**Lema.** Con las tareas de $A$ colocadas en casillas por la regla de la casilla libre más tardía, existe una casilla libre $s \le d_x$ si y solo si $A \cup \{x\}$ cabe.

*Demostración.*

($\Rightarrow$) Si existe, se coloca $x$ ahí. Todas las tareas de $A \cup \{x\}$ ocupan casillas distintas que no pasan su plazo: es un horario a tiempo, y por el Lema 3 $A \cup \{x\}$ cabe.

($\Leftarrow$, contrarrecíproco) Supongamos que las casillas $1, \dots, d_x$ están todas ocupadas. Sea $s \ge d_x$ el mayor índice tal que las casillas $1, \dots, s$ están todas ocupadas. Entonces $s = n$, o la casilla $s + 1$ está libre.

- **Afirmación: toda tarea $y$ colocada en una casilla $\le s$ tiene $d_y \le s$.** Si $s = n$ es inmediato, porque los plazos son a lo sumo $n$. Si no, supongamos $d_y \ge s + 1$. Las casillas nunca se liberan, así que la casilla $s + 1$, libre ahora, también estaba libre cuando se colocó $y$. Como $s + 1 \le d_y$, la casilla libre más tardía $\le d_y$ era al menos $s + 1$, y $y$ no habría ido a una casilla $\le s$. Es una contradicción.
- Entonces las $s$ tareas de las casillas $1, \dots, s$ tienen plazo $\le s$: $N_s(A) \ge s$. Como $d_x \le s$, $N_s(A \cup \{x\}) \ge s + 1 > s$, y por el Lema 3 $A \cup \{x\}$ no cabe. $\square$

Con el lema, las dos versiones aceptan o rechazan $x$ a la vez, y por inducción aceptan exactamente las mismas tareas. Por el Teorema 1, ese conjunto tiene penalización mínima.

El lema dice más que "hay lugar antes del plazo", que es justamente el atajo equivocado de la §9. La diferencia está en **cómo** se colocan las tareas: el atajo cuenta tareas con plazo $\le d_x$, en cambio aquí las casillas son reales. La regla "lo más tarde posible" garantiza que una tarea con plazo largo nunca ocupa una casilla temprana mientras haya una más tardía disponible. En el ejercicio 5, con la tarea 7 (plazo 2), las casillas 1 a 4 están llenas con tareas de plazo $\le 4$. La versión con union-find la rechaza, igual que `cabe`, que detecta $N_4 = 5 > 4$ (figura 3).

## Comparación de tiempos

Plazos uniformes en $\{1, \dots, n\}$ y penalizaciones uniformes en $\{1, \dots, 10^9\}$, con semilla fija. Se toma el mejor de varias corridas para los tiempos cortos, y una sola corrida para los largos. Los tiempos son de la máquina donde se corrió el script; los tiempos cambian de una corrida a otra, y la tabla cita los de `salida.txt`.

| $n$ | capítulo (`goloso` + `cabe`) | union-find | razón |
|---|---|---|---|
| $10^3$ | 0,085 s | 0,0006 s | 136 |
| $3 \cdot 10^3$ | 0,860 s | — | — |
| $10^4$ | 10,130 s | 0,0072 s | 1403 |
| $10^5$ | ≈ 1013 s ≈ 17 min (extrapolado) | 0,109 s | ≈ 9290 |
| $10^6$ | — | 1,961 s | — |

**Extrapolación.** La versión del capítulo crece como $n^2$. De $3 \cdot 10^3$ a $10^4$ el tiempo se multiplica por $10{,}130 / 0{,}860 \approx 11{,}8$, cerca de $(10/3)^2 \approx 11{,}1$. De $10^3$ a $10^4$ se multiplica por 119, un poco más que 100, probablemente porque con listas grandes la memoria pesa más. Ajustando $c\, n^2$ al punto $n = 10^4$, $c \approx 1{,}01 \cdot 10^{-7}$ s, y para $n = 10^5$ da unos 1013 s, unos 17 minutos en esta máquina. El enunciado habla de casi una hora: el orden de magnitud depende de la máquina, pero no el exponente. Como el crecimiento observado es algo mayor que $n^2$, la extrapolación es más bien optimista.

**La versión con union-find** multiplica su tiempo por entre 11 y 18 veces cada vez que $n$ se multiplica por 10. Es un poco más que lineal, como corresponde a $O(n \log n)$ más los efectos de memoria. Con $n = 10^6$ tarda menos de 2 segundos. Con $n = 10^5$ acepta 99768 tareas.

**Conclusión.** Colocar cada tarea aceptada en la casilla libre más tardía antes de su plazo, encontrada con un union-find que salta las casillas ocupadas, decide exactamente lo mismo que el oráculo `cabe`. Si no hay casilla libre, el bloque de casillas llenas que la contiene solo tiene tareas con plazo dentro del bloque, y la nueva tarea lo desborda. El algoritmo baja de $\Theta(n^2)$ a $O(n \log n)$. Con $n = 10^5$, son 0,1 s contra unos 17 minutos extrapolados.

## Código

`extra 11/generate.py` copia `goloso`, `cabe`, `tareas` y `penalizacion_minima` del capítulo, y define `tareas_uf`. Comprueba con `assert`:
- que las dos versiones rechazan las mismas tareas en 500 instancias chicas, donde además coincide con la fuerza bruta;
- lo mismo en 200 instancias con $n$ hasta 400;
- que el horario de `tareas_uf` tiene todas las tareas a tiempo.

Después mide las dos versiones con `time.perf_counter`. La salida queda en `salida.txt`.

**`fig1_union_find.gif` (La versión con union-find).** La instancia de la §8 paso a paso: en cada cuadro, la tarea examinada, la raíz de su plazo y la casilla donde cae. Las flechas son los padres del union-find, que apuntan desde cada casilla ocupada hacia la izquierda. La tarea 4 (plazo 1) se rechaza porque la raíz de 1 es 0.

**`fig2_tiempos.png` (Comparación de tiempos).** Los tiempos medidos en escala log-log: la versión del capítulo hasta $10^4$, su extrapolación $c\,n^2$ hasta $10^5$, y la versión con union-find hasta $10^6$. Las pendientes son 2 y casi 1.

**`fig3_bloque_lleno.png` (Acepta las mismas tareas).** La instancia del ejercicio 5 justo antes de la tarea 7: el bloque lleno de casillas 1 a 4 tiene solo tareas con plazo $\le 4$, así que la tarea 7, de plazo 2, lo desborda. Ilustra el paso ($\Leftarrow$) del lema.
