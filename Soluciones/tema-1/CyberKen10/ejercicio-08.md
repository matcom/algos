# Ejercicio 8: splay sobre las claves en orden

## Enunciado

> **Splay sobre las claves en orden** (capítulos 1 y 4). Empezando desde el camino
> del capítulo 4, §6, se accede una vez a las claves $1, \dots, n$ en orden con
> splay. Calcula la cota que da el lema de acceso para el total, con el $\Phi_0$ del
> camino incluido, como en el capítulo 4, §5. Implementa el experimento para
> $n = 100, 200, 400, 800$, mide el total de rotaciones y el potencial al principio y
> al final, y compara con la cota en una gráfica log-log. ¿Es ajustada la cota para
> esta secuencia? ¿Cuánto del total paga el primer acceso? ¿Qué parte de la cuenta
> del lema es la que sobra?

## Algoritmo

Se construye el camino del capítulo 4, con $n$ en la raíz, y se hace splay de $1, 2, \dots, n$. El costo es el número de rotaciones. El potencial es $\Phi = \sum_x \log_2 s(x)$. La columna `cota` evalúa la fórmula general del capítulo 4, §5, con $m = n$: $n(3\log_2 n + 1) + \Phi_0$.

Código: [ejercicio_08.py](codigo/ejercicio_08.py).

## Comprobación

Salida de `python codigo/ejercicio_08.py --rangos`:

```text
    n   total  total/n  1er acceso  % del total  Φ inicial   Φ final      cota  cota/total
  100     416     4.16          99        23.8%      524.8     524.8      2618        6.29
  200     840     4.20         199        23.7%     1245.4    1245.4      6032        7.18
  400    1732     4.33         399        23.0%     2886.1    2886.1     13659        7.89
  800    3490     4.36         799        22.9%     6567.1    6567.1     30512        8.74

    n   rangos nulos    suma de rangos   cota sin descartar términos
  100             51            217.18                         1441.63
  200            101            515.42                         3240.07
  400            201           1187.13                         7211.23
  800            401           2678.81                        15908.83
```

![Rotaciones medidas y cota del capítulo 4, en escala log-log.](figuras/ejercicio-08.png)

## Demostraciones y análisis

### Árbol inicial y cota del lema de acceso

Sea $s(v)$ el número de nodos del subárbol de $v$. Su rango es $r(v)=\log_2 s(v)$ y $\Phi=\sum_v r(v)$. En el camino inicial, la clave $j$ tiene subárbol de tamaño $j$. Así, $\Phi_0=\sum_{j=1}^n\log_2 j=\log_2(n!)$.

Cada rotación conserva el recorrido en orden. Un paso simple reduce la profundidad de la clave en uno y uno doble la reduce en dos. El proceso termina con la clave en la raíz y el árbol sigue siendo de búsqueda. Sea $r_i$ el rango de la clave $i$ **antes** de acceder a ella y $c_i$ su número de rotaciones. El lema de acceso da

```math
c_i+\Phi_i-\Phi_{i-1}\le 1+3(\log_2 n-r_i).
```

Al sumar los $n$ accesos, con $R=\sum_i c_i$, obtenemos

```math
R\le n(1+3\log_2 n)-3\sum_{i=1}^n r_i+\Phi_0-\Phi_n.
```

Puesto que los rangos y el potencial son no negativos, la cota general de la gráfica es $B(n)=n(1+3\log_2 n)+\log_2(n!)=\Theta(n\log n)$.

### Qué términos se pierden

Tras acceder a $i$, la raíz es $i$ y, a su izquierda, quedan $i-1,i-2,\ldots,1$ en un camino. Para $i=1$ la izquierda está vacía. El sucesor $i+1$ es el mínimo del subárbol derecho. Su camino baja primero a la derecha y luego solo a la izquierda. Los pasos internos no tocan el camino anterior. El último paso, simple o doble, deja a $i$ como hijo izquierdo de $i+1$ y conserva el resto del camino. Por inducción, al terminar se recupera el árbol inicial.

Por ello $\Phi_n=\Phi_0$. Descartar $-\Phi_n$ agrega innecesariamente $\log_2(n!)$. También se pierde $3\sum_i r_i$ al reemplazar cada $r_i$ por cero. La clave siguiente no tiene hijo izquierdo antes del acceso, pero sí puede tener hijo derecho. En realidad $r_i=\log_2(1+s(\mathrm{der}(i)))$, tomando $s(\varnothing)=0$. Para $n=800$ se midieron 401 rangos nulos y $\sum_i r_i\approx2678{,}81$. Mantener los dos términos baja la cota de $30\ 512$ a $15\ 908{,}83$, aún por encima de las $3490$ rotaciones reales.

### Primer acceso, mediciones y orden real

La clave $1$ parte a profundidad $n-1$, así que requiere exactamente $n-1$ rotaciones. Cada clave posterior difiere de la raíz y cuesta al menos una. Luego $R\ge2n-2$. En las cuatro mediciones $R/n$ pasó de $4{,}16$ a $4{,}36$ y $B/R$ de $6{,}29$ a $8{,}74$. La fracción $(1-1/n)/(R/n)$ se mantuvo entre el $22{,}9$ % y el $23{,}8$ %.

Los datos sugieren crecimiento lineal. La garantía la aporta el [teorema de acceso secuencial de Tarjan (1985)](https://doi.org/10.1007/BF02579253), que da $O(n)$ para recorrer las claves en orden con splay desde cualquier árbol inicial. Con la cota inferior anterior, $R=\Theta(n)$. La cota general queda holgada. El árbol ocupa $\Theta(n)$ espacio y cada rotación usa $O(1)$ espacio auxiliar.
