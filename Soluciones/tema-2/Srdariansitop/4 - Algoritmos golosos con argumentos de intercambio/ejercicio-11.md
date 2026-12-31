# Pregunta 11: 

**[implementar y medir]** Implementa Belady en $O(m \log k)$ para $m$ pedidos, con el próximo pedido de cada posición precalculado y la caché en un montículo con cambio de clave. Compara sus fallos con los de `simular` con `belady` y mide los tiempos de los dos para $m = 10^3, 10^4, 10^5$.

---

## Modelo

El de las §6 y §7: caché de capacidad $k$, inicialmente vacía, y una sucesión de pedidos $x_0, \dots, x_{m-1}$ (indexada desde 0, como en el código). En un fallo con la caché llena, Belady desaloja el elemento cuyo próximo pedido está más lejos, o uno que no se vuelve a pedir.

**Por qué el código del capítulo es lento.** En cada fallo, `belady` llama a `proximo` para cada uno de los $k$ elementos de la caché, y `proximo` recorre la sucesión hacia adelante hasta encontrar el elemento, o hasta el final si no se vuelve a pedir. Un fallo cuesta $O(k \cdot m)$ en el peor caso, y la simulación completa $O(k\,m^2)$: es lo que pasa si ningún elemento se repite. Además, `simular` guarda una copia de la caché después de cada pedido, lo que suma $O(mk)$.

## El próximo pedido de cada posición, precalculado

Sea $\mathrm{sig}[t]$ la menor posición $s > t$ con $x_s = x_t$, o $m$ si no hay ninguna ($m$ hace de "nunca", porque es mayor que cualquier posición). Se calcula con una sola pasada de derecha a izquierda y un diccionario con la última posición vista de cada elemento:

```python
def siguientes(seq):
    m = len(seq)
    sig, visto = [m] * m, {}
    for t in range(m - 1, -1, -1):
        sig[t] = visto.get(seq[t], m)
        visto[seq[t]] = t
    return sig
```

Al procesar la posición $t$, `visto[x_t]` es la menor posición mayor que $t$ con el mismo elemento, porque se recorre de derecha a izquierda y se sobrescribe con cada aparición. Cuesta $O(m)$ (en esperanza, por el diccionario) y $O(m)$ de memoria. En la sucesión `abcadabcdabe` de la §7, numerando desde 1, $\mathrm{sig} = (4, 7, 8, 6, 9, 10, 11, \infty, \infty, \infty, \infty, \infty)$.

## La caché en un montículo con cambio de clave

La caché se guarda en un **montículo binario de máximos indexado**: un arreglo con los pares (clave, elemento) que cumple la propiedad de montículo, y un diccionario `pos` con el índice de cada elemento en el arreglo. Con `pos`, la pertenencia a la caché cuesta $O(1)$, y se puede cambiar la clave de un elemento cualquiera y restaurar la propiedad subiéndolo o bajándolo, en $O(\log k)$. Extraer el máximo e insertar también cuestan $O(\log k)$.

La clave del elemento $y$ es $(\text{próximo pedido de } y, -y)$. La segunda componente solo desempata entre elementos que no se vuelven a pedir (dos elementos distintos nunca tienen el mismo próximo pedido finito, porque en cada posición se pide uno solo), y lo hace como `max(sorted(cache), ...)` del capítulo, que se queda con el menor. Así la versión rápida desaloja **exactamente** lo mismo que la del capítulo, y no solo hace los mismos fallos.

```
belady_rapido(seq, k):
    sig ← siguientes(seq);  H ← montículo indexado vacío;  fallos ← 0
    para t = 0, …, m−1, con x = seq[t]:
        si x ∈ H:                     # acierto
            cambiar_clave(H, x, (sig[t], −x))
        si no:                        # fallo
            fallos ← fallos + 1
            si |H| = k: extraer_max(H)          # el de próximo pedido más lejano
            insertar(H, x, (sig[t], −x))
    devolver fallos
```

**Invariante.** Después de procesar el pedido $t$, para cada $y$ en la caché, su clave es el próximo pedido de $y$ posterior a $t$ (o $m$ si no hay).

*Demostración.* Sea $u \le t$ la última posición hasta $t$ en que se pidió $y$. En el pedido $u$ la clave de $y$ se fijó en $\mathrm{sig}[u]$, porque tanto en un acierto como en un fallo el elemento pedido recibe la clave $\mathrm{sig}[u]$, y no cambió después, porque $y$ no se volvió a pedir en $(u, t]$. Por la definición de $\mathrm{sig}$ no hay ninguna aparición de $y$ en $(u, \mathrm{sig}[u])$, y como no la hay en $(u, t]$, $\mathrm{sig}[u] > t$. Entonces $\mathrm{sig}[u]$ es el primer pedido de $y$ después de $t$. $\square$

**Correctitud.** En un fallo en el pedido $t$, las claves de la caché son, por el invariante aplicado en $t - 1$, los próximos pedidos posteriores a $t - 1$, y como el elemento pedido $x_t$ no está en la caché, coinciden con los posteriores a $t$. La raíz del montículo es el de próximo pedido más lejano, con el mismo desempate que el capítulo. Entonces `belady_rapido` toma las mismas decisiones que `simular(seq, k, belady)`, pedido por pedido. Como Belady es óptimo (teorema de la §9), también hace el mínimo de fallos.

**Costo.** Precalcular $\mathrm{sig}$ cuesta $O(m)$. Cada pedido hace una operación de pertenencia en $O(1)$ y, o bien un cambio de clave, o bien a lo sumo una extracción y una inserción, todas en $O(\log k)$, porque el montículo nunca tiene más de $k$ elementos. En total, **$O(m \log k)$** en tiempo y $O(m + k)$ en espacio.

## Compara sus fallos con los de simular con belady

- En la sucesión `abcadabcdabe` con $k = 3$, las dos versiones hacen 7 fallos, como en la §7.
- En 2000 instancias al azar con $k \le 5$ y hasta 14 pedidos, el script comprueba con `assert`:
  - que la caché después de **cada** pedido es la misma que la de `simular(seq, k, belady)`;
  - que los fallos coinciden con los del oráculo `fallos_optimos`;
  - que después de cada pedido el arreglo cumple la propiedad de montículo y `pos` es consistente;
  - que la clave de cada elemento es su próximo pedido, calculado por fuerza bruta (el invariante).
- En las mediciones de abajo, las dos versiones dan el mismo número de fallos en todos los casos en que se corrió la del capítulo (también con `assert`).

## Mide los tiempos de los dos para m = 10³, 10⁴, 10⁵

Se usaron tres cargas de pedidos, porque el costo del código del capítulo depende de cuán lejos están los próximos pedidos:

- **uniforme**: $k = 8$, 16 elementos equiprobables. Los próximos pedidos están cerca (a unas 16 posiciones), así que `proximo` termina rápido.
- **zipf**: $k = 32$, 2000 elementos, con probabilidad proporcional a $1/\text{rango}$. Hay unos pocos elementos muy pedidos y muchos raros que vuelven lejos o nunca, como en las trazas reales de memoria.
- **distintos**: $k = 4$, ningún elemento se repite. Es el peor caso del capítulo, porque cada fallo recorre la sucesión hasta el final para los $k$ candidatos.

Los tiempos están en segundos (el mejor de 3 corridas para $m \le 10^4$, y una corrida para $10^5$) y son los de la corrida guardada en `salida.txt`. Cambian un poco de una corrida a otra.

| carga | $k$ | $m$ | fallos | capítulo | montículo indexado | aceleración |
|---|---|---|---|---|---|---|
| uniforme | 8 | 1 000 | 245 | 0,0023 | 0,0015 | 1,6× |
| uniforme | 8 | 10 000 | 2 503 | 0,0266 | 0,0157 | 1,7× |
| uniforme | 8 | 100 000 | 25 003 | 0,3133 | 0,1586 | 2,0× |
| zipf | 32 | 1 000 | 486 | 0,0739 | 0,0026 | 29× |
| zipf | 32 | 10 000 | 4 542 | 1,0348 | 0,0288 | 36× |
| zipf | 32 | 100 000 | 44 850 | 13,7122 | 0,2585 | 53× |
| distintos | 4 | 1 000 | 1 000 | 0,0781 | 0,0017 | 45× |
| distintos | 4 | 10 000 | 10 000 | 8,6953 | 0,0184 | 472× |
| distintos | 4 | 100 000 | 100 000 | no se corrió | 0,2237 | — |

**Comparación con la teoría.**
- **La versión rápida crece linealmente en $m$** en las tres cargas: multiplicar $m$ por 10 multiplica el tiempo por entre 9 y 12. Con $k$ fijo, $O(m \log k)$ es lineal en $m$. En la carga zipf se midió además hasta un millón de pedidos: 0,868 s con $3 \cdot 10^5$ y 3,022 s con $10^6$, de nuevo proporcional a $m$.
- **La del capítulo en "distintos" es cuadrática**: de $10^3$ a $10^4$ el tiempo se multiplica por 111, cerca del factor 100 de $O(k\,m^2)$. Con $m = 10^5$ tardaría unas 100 veces más que con $10^4$, unos 15 minutos, y por eso no se corrió.
- **En zipf**, la del capítulo crece más rápido que lineal (por 14 y por 13 en cada década), porque los elementos raros obligan a `proximo` a recorrer tramos largos. La ventaja de la versión rápida crece con $m$: de 29× a 53×.
- **En uniforme** la ganancia es solo de 2×. Allí `proximo` termina en unas 16 posiciones, así que el costo del capítulo es $O(m \cdot k \cdot 16)$, también lineal en $m$, y la diferencia es solo de constantes. El precálculo solo gana mucho cuando los próximos pedidos están lejos.

**Una observación honesta sobre las constantes.** El script mide también una tercera versión: `heapq` con **borrado perezoso**, sin cambio de clave. En cada pedido mete una entrada nueva y deja las viejas en el montículo, y las descarta cuando salen a la raíz. Su cota es $O(m \log m)$, porque el montículo puede llegar a tener $m$ entradas, peor que $O(m \log k)$. Aun así, en esta máquina fue entre 1,4 y 3,7 veces más rápida que el montículo indexado (0,1105 s contra 0,2585 s en zipf con $m = 10^5$), porque `heapq` está escrito en C y el montículo indexado en Python puro. En Python la constante pesa más que la diferencia entre $\log k$ y $\log m$. El enunciado pide el montículo con cambio de clave, y ese es el que cumple la cota; la variante perezosa queda como comparación.

**Conclusión.** Precalculando $\mathrm{sig}$ en $O(m)$ y guardando la caché en un montículo de máximos indexado por elemento, con clave igual al próximo pedido, Belady cuesta $O(\log k)$ por pedido: un cambio de clave en cada acierto, y una extracción de la raíz más una inserción en cada fallo. Hace exactamente los mismos desalojos que `simular` con `belady`. La del capítulo es $O(k\,m^2)$ en el peor caso, y medida es hasta 472 veces más lenta con $m = 10^4$; la rápida procesa $10^5$ pedidos en una fracción de segundo en las tres cargas.

## Código

`extra 11/generate.py` contiene `siguientes`, la clase `MonticuloIndexado` (insertar, extraer el máximo y cambiar la clave, con `pos`), `belady_rapido`, la variante perezosa con `heapq`, y las funciones del capítulo copiadas sin cambios (`proximo`, `belady`, `simular`, `fallos`, `fallos_optimos`). Hace las comprobaciones y las mediciones descritas arriba. La salida queda en `salida.txt`, y la corrida completa tarda cerca de un minuto, casi todo en la versión del capítulo.

**`fig1_monticulo_paso_a_paso.gif` (animación paso a paso).** La versión rápida sobre la sucesión `abcadabcdabe` con $k = 3$. Arriba están los pedidos (rojo si son fallo, verde si son acierto) con su $\mathrm{sig}$, y un recuadro marca el pedido actual. Abajo está el montículo como árbol: cada nodo muestra el elemento y su próximo pedido, y la raíz, en naranja, es el próximo en salir. En el pedido 5 sale la raíz $c$, el mismo desalojo que hace Belady en la figura 46 del capítulo.

**`fig2_tiempos.png` (Mide los tiempos).** Los tiempos de las tres versiones en escala log-log, uno por carga. En "distintos" la recta del capítulo tiene pendiente 2 y las otras pendiente 1. En zipf, la línea punteada extiende la versión rápida hasta $10^6$ pedidos. Respalda el análisis de costo, pero no lo sustituye.

**`fig3_aceleracion.png` (Mide los tiempos).** El cociente entre el tiempo del capítulo y el del montículo indexado en cada caso medido, en escala logarítmica: unas 2 veces en uniforme, entre 29 y 53 en zipf, y hasta 472 en "distintos".
