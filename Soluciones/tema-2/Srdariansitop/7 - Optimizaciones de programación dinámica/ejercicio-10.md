# Pregunta 10: 

**[cambio de hipótesis] ★** La distancia de edición con costos arbitrarios cobra $\delta(x)$ por borrar $x$, $\iota(y)$ por insertar $y$ y $\sigma(x, y)$ por sustituir. ¿Sigue valiendo Hirschberg? Reescribe el Lema 3 para este problema, demuéstralo y di qué propiedad de los costos usa. ¿Y si el costo de un hueco de largo $\ell$ fuera $\ell^2$ en lugar de proporcional a $\ell$?

---

## Modelo

$X = x_1 \cdots x_n$, $Y = y_1 \cdots y_m$. Una **alineación** es un camino en la rejilla de $(0, 0)$ a $(n, m)$ con tres clases de paso:

- abajo, de $(i-1, j)$ a $(i, j)$: borrar $x_i$, cuesta $\delta(x_i)$;
- derecha, de $(i, j-1)$ a $(i, j)$: insertar $y_j$, cuesta $\iota(y_j)$;
- diagonal, de $(i-1, j-1)$ a $(i, j)$: sustituir $x_i$ por $y_j$, cuesta $\sigma(x_i, y_j)$.

El costo de una alineación es la suma de los costos de sus pasos, y $E(X, Y)$ es el mínimo sobre todas las alineaciones. Los costos son números reales cualesquiera: pueden ser negativos, $\sigma$ no tiene por qué ser simétrica, y $\sigma(x, x)$ no tiene por qué ser 0. Como hay finitas alineaciones, el mínimo existe siempre. (Si la distancia se definiera como el mínimo sobre sucesiones arbitrarias de operaciones, con costos negativos podría no estar acotada; con alineaciones no pasa, y es lo que calcula la DP.)

La DP de la §8 con mínimos es

$$E(i, 0) = \sum_{l \le i} \delta(x_l), \quad E(0, j) = \sum_{l \le j} \iota(y_l), \quad E(i, j) = \min\bigl(E(i-1, j) + \delta(x_i),\ E(i, j-1) + \iota(y_j),\ E(i-1, j-1) + \sigma(x_i, y_j)\bigr).$$

## ¿Sigue valiendo Hirschberg?

**Sí**, con los mismos cortes y cambiando tres cosas:

1. *Mínimo en lugar de máximo.* Con $h = \lfloor n/2 \rfloor$, $F_k = E(X_{<h}, Y_{<k})$ es la fila $h$ de la DP hacia adelante, y $B_k = E(X_{\ge h}, Y_{\ge k})$ la misma DP sobre las dos cadenas al revés. El corte es un $k$ que **minimiza** $F_k + B_k$.
2. *Las filas iniciales no son ceros.* La fila 0 de la DP hacia adelante es $\sum_{l \le t} \iota(y_l)$, y la de la DP hacia atrás es la suma de los $\iota$ del sufijo. Cada fila nueva empieza con el costo de borrar.
3. *Los casos base.* Si el pedazo de $X$ es vacío, se insertan todas las letras del pedazo de $Y$; si el de $Y$ es vacío, se borran todas las del de $X$. Si a $X$ le queda una letra $x$ y el pedazo de $Y$ es $y_{j_0+1} \cdots y_{j_1}$, una alineación o borra $x$ e inserta todo, con costo $\delta(x) + \sum \iota$, o sustituye $x$ por algún $y_j$ e inserta las demás, con costo $\sigma(x, y_j) + \sum_{l \ne j} \iota(y_l)$. Se elige la más barata de esas $j_1 - j_0 + 1$ opciones, en tiempo lineal en el pedazo.

```python
def hirschberg_edicion(X, Y, C, i0=0, i1=None, j0=0, j1=None, salida=None):
    if i1 is None:
        i1, j1, salida = len(X), len(Y), []
    if i0 == i1:
        salida.extend(("I", Y[j]) for j in range(j0, j1))
    elif j0 == j1:
        salida.extend(("B", X[i]) for i in range(i0, i1))
    elif i1 - i0 == 1:
        ...                                    # borrar x, o sustituirlo por el mejor y_j
    else:
        h = (i0 + i1) // 2
        F = fila_adelante(X, Y, i0, h, j0, j1, C)
        B = fila_atras(X, Y, h, i1, j0, j1, C)
        t = min(range(j1 - j0 + 1), key=lambda t: F[t] + B[t])
        hirschberg_edicion(X, Y, C, i0, h, j0, j0 + t, salida)
        hirschberg_edicion(X, Y, C, h, i1, j0 + t, j1, salida)
    return salida
```

La cuenta de celdas del Lema 4 no cambia (cada celda cuesta $O(1)$ y el caso de una letra recorre su pedazo una vez), así que el tiempo sigue siendo a lo sumo $G(n)\, m = O(nm)$, y la memoria $O(n + m)$.

## El Lema 3 para la distancia de edición

**Lema 3′.** $E(X, Y) = \min_{0 \le k \le m} \bigl( F_k + B_k \bigr)$, con $F_k = E(X_{<h}, Y_{<k})$ y $B_k = E(X_{\ge h}, Y_{\ge k})$.

**Demostración.**

($\le$) Fijemos $k$. Sea $A_1$ una alineación óptima de $X_{<h}$ con $Y_{<k}$, que es un camino de $(0, 0)$ a $(h, k)$, y $A_2$ una óptima de $X_{\ge h}$ con $Y_{\ge k}$, que es un camino de $(h, k)$ a $(n, m)$. Pegados forman un camino de $(0, 0)$ a $(n, m)$, es decir, una alineación de $X$ con $Y$. Su costo es la suma de los costos de sus pasos, que es $\mathrm{costo}(A_1) + \mathrm{costo}(A_2) = F_k + B_k$. Luego $E(X, Y) \le F_k + B_k$ para todo $k$, y también para el mínimo.

($\ge$) Sea $A$ una alineación óptima. La coordenada de fila del camino empieza en 0, termina en $n$ y sube de a lo sumo 1 en cada paso, así que el camino pasa por la fila $h$. Sea $(h, k)$ el **primer** punto del camino en esa fila. El tramo de $(0, 0)$ a $(h, k)$ usa exactamente las filas $0, \dots, h$ y las columnas $0, \dots, k$: es una alineación de $X_{<h}$ con $Y_{<k}$, y cuesta al menos $F_k$. El tramo de $(h, k)$ a $(n, m)$ es una alineación de $X_{\ge h}$ con $Y_{\ge k}$, y cuesta al menos $B_k$. Como el costo de $A$ es la suma de los de sus pasos, $E(X, Y) = \mathrm{costo}(A) \ge F_k + B_k \ge \min_k (F_k + B_k)$. $\square$

Si el camino recorre un tramo horizontal sobre la fila $h$, cualquier punto de ese tramo serviría como corte; tomamos el primero para fijar uno, y como en la §9, el código puede elegir cualquier $k$ que realice el mínimo.

**Ejemplo con números.** $X = \text{PERRO}$, $Y = \text{PERA}$, borrar una vocal cuesta 2 y una consonante 3, insertar cuesta 1, y sustituir cuesta 0 si las letras son iguales, 1 si son dos vocales distintas y 4 en los demás casos. Con $h = 2$:

| $t$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| $F_t = E(\text{PE}, Y_{<t})$ | 5 | 2 | 0 | 1 | 2 |
| $B_t = E(\text{RRO}, Y_{\ge t})$ | 6 | 5 | 4 | 7 | 8 |
| $F_t + B_t$ | 11 | 7 | **4** | 8 | 10 |

El mínimo es 4 en $k = 2$, igual a $E(\text{PERRO}, \text{PERA}) = 4$ de la tabla completa ($F$ es su fila 2). Hirschberg devuelve: P→P, E→E, borrar R, R→R, O→A, con costo $0 + 0 + 3 + 0 + 1 = 4$.

## ¿Qué propiedad de los costos usa?

Solo la **aditividad**: el costo de una alineación es la suma de los costos de sus pasos, y el costo de cada paso depende solo de ese paso (de las letras que borra, inserta o sustituye), no de los pasos vecinos. Es lo que dice la §12: "el valor de un camino es la suma de sus dos mitades". Se usa en los dos sentidos del Lema 3′ (al pegar dos tramos y al cortar uno) y también para calcular $B$ con la DP al revés, porque un paso cuesta lo mismo recorrido en cualquier dirección.

**No se usa** que los costos sean no negativos, que cumplan la desigualdad triangular, que $\sigma$ sea simétrica ni que $\sigma(x, x) = 0$. El script lo comprueba con 3000 instancias al azar (cadenas de hasta 9 letras sobre $\{\text{A}, \text{B}, \text{C}\}$, y $\delta$, $\iota$, $\sigma$ independientes entre $-3$ y $6$, con $\sigma$ no simétrica): el Lema 3′ vale en las 3000, y Hirschberg devuelve una alineación válida de costo igual a $E(X, Y)$ en las 3000.

Un costo de hueco proporcional al largo, $\alpha \ell$, es aditivo: es lo mismo que $\delta(x) = \alpha$ por cada letra borrada. Para él Hirschberg vale sin cambios.

## ¿Y si un hueco de largo $\ell$ costara $\ell^2$?

Un **hueco** es una corrida maximal de pasos consecutivos de la misma clase, borrados o inserciones, y cuesta $\ell^2$ si tiene $\ell$ pasos. Las sustituciones siguen costando $\sigma$ (en el script, 0 si las letras son iguales y 3 si no).

**El costo deja de ser aditivo.** Un hueco de largo $u + v$ cuesta $(u + v)^2 = u^2 + v^2 + 2uv$, más que sus dos pedazos por separado. Partido en la fila $h$, un hueco vertical que tenga $u$ pasos arriba y $v$ abajo hace que el costo del camino sea el de sus dos tramos **más** $2uv$.

**Lo que sobrevive.** El sentido ($\ge$) se conserva como desigualdad: al cortar una alineación óptima en su primer punto de la fila $h$, los dos tramos cuestan juntos a lo sumo lo mismo, porque partir un hueco solo baja el costo. Así que $\min_k (F_k + B_k) \le E(X, Y)$.

**Lo que se rompe.** El sentido ($\le$) falla: al pegar dos alineaciones óptimas de las mitades, si la de arriba termina borrando y la de abajo empieza borrando, los dos huecos se funden en uno y el costo real sube en $2uv$. Entonces $F_k + B_k$ ya no es el costo de ninguna alineación, y el mínimo puede quedar estrictamente por debajo de $E$.

**Contraejemplos.**

- El más chico: $X = \text{AB}$, $Y$ vacío. Hay que borrar las dos letras, un hueco de largo 2: $E = 4$. Con $h = 1$, $F_0 + B_0 = E(\text{A}, \varnothing) + E(\text{B}, \varnothing) = 1 + 1 = 2 < 4$.
- Con $Y$ no vacío: $X = \text{AAA}$, $Y = \text{B}$. La óptima es borrar A, sustituir A por B y borrar A: $1 + 3 + 1 = 5$. Con $h = 1$, $F = (1, 2)$ y $B = (3, 4)$, y el mínimo es $F_0 + B_0 = 4 < 5$. La mitad de arriba borra la primera A (costo 1), y la de abajo borra A, inserta B y borra A (costo $1 + 1 + 1 = 3$, dos huecos de largo 1 separados por la inserción). Pegadas, los dos primeros borrados forman un hueco de largo 2 y el costo real es $4 + 1 + 1 = 6$ (figura 3). Aplicado tal cual, Hirschberg sigue recursivamente esos cortes y devuelve una alineación (borrar las tres A e insertar B) que cuesta $9 + 1 = 10$, el doble del óptimo.

**Cuántas veces pasa.** Entre todas las cadenas sobre $\{\text{A}, \text{B}\}$ con $|X| = 2, \dots, 5$ y $|Y| = 0, \dots, 4$ (1860 pares), $\min_k (F_k + B_k) < E$ en 204, y nunca es mayor, como dice la desigualdad que sobrevive. Entre los 52 contraejemplos con $|X| \le 4$ y $|Y| \le 3$, Hirschberg aplicado tal cual devuelve una alineación que no es óptima en 16. (Los valores de $E$ con huecos $\ell^2$ salen de una DP exacta que cierra cada hueco entero, comprobada contra la enumeración de todos los caminos en 300 pares.)

**Comentario.** Para que el corte funcionara habría que saber, en la columna $k$, cuántos borrados consecutivos llegan a la fila $h$ desde arriba y cuántos siguen hacia abajo, porque la corrección $2uv$ depende de los dos. Eso ya no es un número por columna, y la idea de guardar solo dos filas no alcanza tal como está. Incluso la tabla completa necesita más que la recurrencia de tres términos: hay que cerrar cada hueco entero, probando todos sus largos.

**Conclusión.** Con costos arbitrarios $\delta$, $\iota$ y $\sigma$, Hirschberg sigue valiendo con mínimos y casos base adaptados, porque el Lema 3′, $E(X, Y) = \min_k (F_k + B_k)$, solo usa que el costo de una alineación es la suma de los costos de sus pasos; no usa el signo, la simetría ni la desigualdad triangular. Con huecos de costo $\ell^2$ esa aditividad se pierde: un hueco partido en $u + v$ cuesta $2uv$ menos, el lema queda reducido a $\min_k (F_k + B_k) \le E$, y hay entradas (como AB contra la cadena vacía, o AAA contra B) en que la desigualdad es estricta y Hirschberg devuelve una alineación peor que la óptima.

## Código

`extra 10/generate.py` implementa la DP de edición con costos arbitrarios, las filas hacia adelante y hacia atrás, el Lema 3′ y Hirschberg con reconstrucción de la alineación, y los prueba con costos al azar. Para huecos $\ell^2$ implementa la DP exacta y la enumeración de caminos, recorre todas las cadenas pequeñas buscando $\min_k (F_k + B_k) < E$, y aplica Hirschberg tal cual a los contraejemplos. La salida está en `salida.txt`.

**`fig1_lema3_edicion.png` (el Lema 3′).** La alineación óptima de PERRO con PERA que devuelve Hirschberg, como camino en la rejilla: el tramo azul alinea las mitades de arriba, el naranja las de abajo, y el punto verde es el corte $(h, k) = (2, 2)$. A la derecha, $F$, $B$ y $F + B$, cuyo mínimo, 4, es $E$.

**`fig2_comprobaciones.png` (comprobación experimental).** Fracción de instancias en que vale cada afirmación: el Lema 3′ y la optimalidad de Hirschberg con costos aditivos al azar (3000 de 3000 cada una, en verde), y $\min_k (F_k + B_k) = E$ con huecos $\ell^2$ (1656 de 1860, en rojo). Respalda las demostraciones, pero no las sustituye.

**`fig3_contraejemplo_cuadratico.png` (huecos $\ell^2$).** $X = \text{AAA}$, $Y = \text{B}$. A la izquierda, las dos mitades óptimas pegadas en $k = 0$: cuestan $1 + 3 = 4$ por separado, pero los dos borrados en rojo forman un solo hueco de largo 2 y el costo real es 6. En el centro, una alineación óptima, de costo 5. A la derecha, la tabla de $F_k$, $B_k$ y $F_k + B_k$, cuyo mínimo, 4, queda por debajo de $E = 5$.
