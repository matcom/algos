# Pregunta 8: 

**Implementar y medir.** Implementa FIFO (§9) con la cola y la arista actual, y compruébala contra el oráculo de la §4. Mídela contra `dinic` y `mayor_etiqueta` en la familia embudo y en redes al azar, en operaciones y tiempo. ¿Dónde se separan FIFO y mayor etiqueta, y qué le pasa a FIFO con el relabel global?

---

## La implementación

`fifo` está en `extra 08/generate.py`, sobre la misma `Red` del capítulo, y sigue la §9 al pie de la letra:

- **Cola de activos.** Un vértice entra a la cola cuando recibe exceso y no estaba ya (una bandera `en_cola` lo evita); $s$ y $t$ no entran nunca.
- **Arista actual.** Cada vértice guarda `actual[u]`, un índice en su lista, que solo avanza cuando la arista no es admisible y vuelve a 0 al reetiquetar. El lema de la arista actual (§9) garantiza que, cuando llega al final, reetiquetar es legal.
- **Descarga.** Se saca $u$ de la cola y se empuja por la arista actual mientras tenga exceso. Si la lista se acaba, se reetiqueta $u$, se lo pone **al final** de la cola con el exceso que le quede, y la descarga termina. Así cada descarga hace a lo sumo un no saturante.
- **Pasadas.** Para medirlas, el código recuerda cuántos vértices quedan de la pasada actual: la pasada $i + 1$ son los que estaban en la cola cuando terminó la $i$.
- **Relabel global (opcional).** Con `global_cada=1`, cada $V$ reetiquetados recalcula las alturas con las dos búsquedas en anchura hacia atrás del `relabel_global` de la §10, sin bajar ninguna altura.

```python
while cola:
    u = cola.popleft(); en_cola[u] = False
    while e[u] > 0:
        if actual[u] == len(ady[u]):                       # sin admisibles: reetiquetar
            h[u] = 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0)
            actual[u] = 0
            encolar(u)                                     # al final de la cola
            break
        k = ady[u][actual[u]]
        if cap[k] > 0 and h[u] == h[dst[k]] + 1:
            empujar(u, k, min(e[u], cap[k]))               # encola a dst[k] si se activa
        else:
            actual[u] += 1
```

**Comprobación contra el oráculo.** En 800 redes al azar de 2 a 8 vértices, `fifo` con y sin relabel global da lo mismo que el corte mínimo por fuerza bruta de la §4. En todas, las pasadas quedan por debajo de $4V^2$ y los no saturantes por debajo de $4V^3$, como dice el teorema de la §9.

## Las mediciones

Comparamos seis métodos: `dinic`, `mayor_etiqueta` sin heurísticas, con relabel global (`m. e. + global`), con relabel global y gap (`m. e. + heur.`, como en la §11), y `fifo` sin y con relabel global. Para cada tamaño se generan 3 redes, cada método corre 3 veces sobre cada una y se toma el mejor tiempo, y la tabla da el promedio de las 3 redes. Todos los métodos dan el mismo flujo en todas las redes. Las operaciones (reetiquetados más empujes) son deterministas; los tiempos cambian de una corrida a otra con la carga de la máquina, y los que citamos son los de la corrida guardada en `salida.txt`.

**Embudo** (la familia de la §11: $s$ inyecta mucho más de lo que cabe hacia $t$), con $V = 300$ y $E \approx 1\,272$:

| método | ms | operaciones | op./$V$ | no saturantes | pasadas |
|---|---|---|---|---|---|
| Dinic | 3.3 | | | | |
| mayor etiqueta | 420.6 | 130 782 | 435.9 | 63 245 | |
| m. e. + global | 30.8 | 9 854 | 32.8 | 4 977 | |
| m. e. + heur. | 15.3 | 3 768 | 12.6 | 1 923 | |
| FIFO | 356.9 | 133 447 | 444.8 | 33 927 | 737 |
| FIFO + global | 4.4 | 1 805 | 6.0 | 750 | 60 |

**Al azar**, con $E = 4V$ y capacidades de 1 a 100, $V = 300$:

| método | ms | operaciones | op./$V$ | no saturantes | pasadas |
|---|---|---|---|---|---|
| Dinic | 3.5 | | | | |
| mayor etiqueta | 410.5 | 165 321 | 551.1 | 78 144 | |
| m. e. + global | 2.8 | 853 | 2.8 | 439 | |
| m. e. + heur. | 2.4 | 648 | 2.2 | 339 | |
| FIFO | 356.0 | 165 197 | 550.7 | 75 698 | 8 728 |
| FIFO + global | 2.6 | 810 | 2.7 | 413 | 104 |

Los tamaños $V = 50, 100, 200$ están en `salida.txt` y en las figuras. En el embudo, sin heurísticas, las operaciones crecen como $V^2$ (entre $1.45\,V^2$ y $1.62\,V^2$ para los dos métodos). En las redes al azar el número de operaciones depende mucho de la red: es de $0.64\,V^2$ con $V = 200$ y de $1.84\,V^2$ con $V = 300$, según cuánto exceso tenga que volver a $s$.

## ¿Dónde se separan FIFO y mayor etiqueta?

**Sin heurísticas, casi en ningún lado en el total.** Con $V = 300$, FIFO hace 1.02 veces las operaciones de mayor etiqueta en el embudo y 1.00 en las redes al azar, y los tiempos van parejos (FIFO es un poco más rápido en esta corrida, 357 contra 421 ms en el embudo). Lo que cuesta en los dos es lo mismo: subir el exceso sobrante por encima de $V$ escalón a escalón para devolverlo a $s$, el vaivén de la §11. Los reetiquetados son casi iguales (57 836 en mayor etiqueta, 60 669 en FIFO, promedio de los 3 embudos con $V = 300$).

**Se separan en el reparto de los empujes.** En el embudo, FIFO hace **la mitad de no saturantes** que mayor etiqueta (33 927 contra 63 245, cociente 0.54) y **cuatro veces más saturantes** (38 850 contra 9 701). Mayor etiqueta trabaja siempre arriba: el exceso que baja desde el vértice más alto se acumula en pocos vértices y se reparte en muchos empujes chicos. FIFO avanza por todo el frente a la vez, y sus descargas suelen vaciar aristas enteras. En las redes al azar la diferencia es menor (cociente 0.97 en no saturantes).

**No se separan donde lo dice la teoría.** La cota de peor caso de mayor etiqueta, $O(V^2\sqrt{E})$, es mejor que la de FIFO, $O(V^3)$. En estas familias ninguno de los dos se acerca a su cota (los no saturantes quedan en milésimas de $4V^3$), y la ventaja teórica no aparece.

## ¿Qué le pasa a FIFO con el relabel global?

**Se derrumba el número de operaciones.** En el embudo con $V = 300$, FIFO pasa de 133 447 operaciones a 1 805 (el **1.4 %**), y las pasadas de 737 a 60. En las redes al azar, de 165 197 a 810 (el **0.5 %**). El relabel global pone de una vez a cada vértice sin camino a $t$ a la altura $V + d_s(v)$, que es adonde lo iba a llevar el vaivén. Con 2 relabels globales por red le alcanza, contra 13 de mayor etiqueta.

**Le gana a mayor etiqueta con la misma heurística.** En el embudo, FIFO con relabel global hace 0.18 veces las operaciones de mayor etiqueta con relabel global, e incluso 0.48 veces las de mayor etiqueta con relabel global **y gap**. En las redes al azar quedan parejos (0.95 contra `m. e. + global`, 1.25 contra `m. e. + heur.`). No tenemos una demostración de por qué FIFO aprovecha mejor el relabel global en el embudo. Una explicación plausible: mayor etiqueta descarga primero a los vértices más altos, que tras un relabel global son justo los que no llegan a $t$, y gasta reetiquetados en ellos antes de llevar a $t$ el exceso que sí cabe; FIFO atiende a todo el frente por orden de llegada.

**Y casi alcanza a Dinic en tiempo.** En el embudo, FIFO con relabel global tarda 4.4 ms contra 3.3 de Dinic; en las redes al azar, 2.6 contra 3.5. Como dice la §11, en Python y con estas familias el resultado no es concluyente: los tiempos cambian con la máquina, y cada relabel global es una búsqueda en anchura completa. Las operaciones son la parte robusta.

**Conclusión.** FIFO con cola y arista actual coincide con el oráculo en las 800 redes de prueba. Sin heurísticas, FIFO y mayor etiqueta hacen casi las mismas operaciones, unas $1.5\,V^2$ en el embudo, casi todas para devolver exceso a $s$; se separan solo en el reparto (FIFO, la mitad de no saturantes y cuatro veces más saturantes). Con el relabel global, FIFO baja al 1.4 % de sus operaciones en el embudo y al 0.5 % al azar, supera a mayor etiqueta con las mismas heurísticas en el embudo y queda cerca de Dinic en tiempo.

## Código

`extra 08/generate.py` contiene `fifo` y usa sin cambios `dinic`, `mayor_etiqueta` y `embudo` del capítulo. La salida, con las tablas completas para $V = 50, 100, 200, 300$, está en `salida.txt`.

**`fig1_operaciones.png` (operaciones).** Operaciones$/V^2$ de los cinco métodos de push-relabel, en el embudo y al azar, en escala logarítmica. Las curvas de FIFO y mayor etiqueta sin heurísticas están casi encima una de otra; las de relabel global, uno o dos órdenes de magnitud más abajo, con FIFO más abajo en el embudo.

**`fig2_tiempos.png` (tiempo).** El tiempo (el mejor de tres, promediado sobre 3 redes) de los seis métodos, en ejes logarítmicos. Depende de la máquina: sirve para comparar formas, no valores.

**`fig3_reparto.png` (el reparto).** En el embudo con $V = 300$, las operaciones de cada método separadas en reetiquetados, saturantes y no saturantes. Se ve que FIFO y mayor etiqueta suman casi lo mismo con repartos distintos.
