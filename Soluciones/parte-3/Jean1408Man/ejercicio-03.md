# Ejercicio 3: un independiente a partir del cubrimiento por emparejamiento

## Enunciado

El algoritmo siguiente busca un conjunto independiente grande: calcula un vertex cover $C$ con `cubrimiento_emparejamiento` y devuelve $V - C$. (a) Demuestra que devuelve un conjunto independiente. (b) Da una familia de grafos, uno para cada $n$ par, donde devuelve el conjunto vacío y el máximo tiene $n/2$ vértices; concluye que no tiene razón constante. (c) Demuestra que si el cubrimiento mínimo de $G$ tiene a lo sumo $n/3$ vértices, el conjunto que devuelve tiene al menos la mitad de los vértices de uno máximo. (d) El teorema 6 del capítulo 16 usa la misma relación entre los dos problemas. Explica qué conserva esa reducción y qué no, y por qué eso no contradice que la reducción sea correcta. (16, 21)

## Respuesta corta

- **(a)** $C$ cubre todas las aristas, así que $V - C$ no contiene los dos extremos de ninguna: es independiente (lema 5).
- **(b)** En $n/2$ aristas disjuntas el emparejamiento maximal toma todos los vértices y el algoritmo devuelve $\emptyset$, mientras que el máximo tiene $n/2$. Lo mismo pasa en un camino con las aristas en orden. Una razón $|S|/\alpha$ de 0 no tiene ninguna constante que la acote, así que el algoritmo no tiene razón constante.
- **(c)** Con $\tau$ el tamaño del cubrimiento mínimo, $|S| \ge n - 2\tau$ y $\alpha = n - \tau$. La desigualdad $n - 2\tau \ge \tfrac12 (n - \tau)$ equivale a $\tau \le n/3$. La cota es **ajustada**: para cada $\tau$ donde $(n - 2\tau)/(n - \tau)$ es positiva, algún grafo de hasta 6 vértices la alcanza.
- **(d)** La reducción conserva el **sí o no** de cada instancia, porque $(G, k) \mapsto (G, n - k)$ preserva exactamente los óptimos. No conserva la **razón de aproximación**: restar de $n$ convierte un error multiplicativo sobre $\tau$ en uno multiplicativo sobre $n - \tau$ con una constante muy distinta.

## El algoritmo

```python
def independiente_por_cubrimiento(n, aristas):
    C, M = cubrimiento_emparejamiento(aristas)     # recorre las aristas, toma los dos extremos
    return set(range(n)) - C
```

Escribimos $\tau$ para el tamaño de un vertex cover mínimo y $\alpha$ para el de un independiente máximo. Por el lema 5 del capítulo 16, $\alpha = n - \tau$: los independientes son exactamente los complementos de los cubrimientos.

El código está en [`codigo/ej03_independiente.py`](codigo/ej03_independiente.py).

## (a) Devuelve un independiente

> **Proposición 1.** $S = V - C$ es un conjunto independiente.

*Demostración.* El teorema 2 del capítulo 21 dice que `cubrimiento_emparejamiento` devuelve un vertex cover $C$: toda arista tiene al menos un extremo en $C$. Entonces ninguna arista tiene los dos extremos en $V - C$, que es la definición de independiente. (Es el sentido "si $C$ es un vertex cover, $V - C$ es independiente" del lema 5.) $\square$

Como comprobación, el script corre el algoritmo en 3000 grafos al azar con $n \le 12$ y orden aleatorio de las aristas, y verifica que $S$ es independiente en todos.

## (b) No tiene razón constante

> **Proposición 2.** Para cada $n$ par existe un grafo de $n$ vértices en el que el algoritmo devuelve $\emptyset$ y $\alpha = n/2$.

*Construcción.* El grafo $G_n$ tiene $n/2$ aristas **disjuntas**: $(0,1), (2,3), \dots, (n-2, n-1)$. Es un emparejamiento perfecto.

*Demostración.* Cada arista está descubierta cuando el algoritmo llega a ella, porque ninguna comparte extremos con otra. Entonces toma sus dos extremos, y al final $C = V$ y $S = \emptyset$. Por otro lado, un extremo de cada arista forma un independiente de tamaño $n/2$, y no puede haber más: cada arista aporta a lo sumo un vértice a un independiente. Entonces $\alpha(G_n) = n/2$. $\square$

![Cuatro aristas disjuntas con ocho vértices. A la izquierda, todos los vértices están en rojo, que es el cubrimiento que devuelve el emparejamiento maximal: el complemento es vacío. A la derecha, un vértice por arista en naranja, que es un independiente máximo de tamaño 4.](codigo/figuras/ej03_familia.svg)

**El camino también lo rompe.** Si el grafo es el camino $0 - 1 - \dots - (n-1)$ y las aristas llegan en el orden $(0,1), (1,2), (2,3), \dots$, el algoritmo toma $\{0,1\}$, salta $(1,2)$, toma $\{2,3\}$, y así hasta tomar todos los vértices con $n$ par. De nuevo $S = \emptyset$ y $\alpha = n/2$. Esta familia es conexa, así que el error no depende de que el grafo se parta en pedazos. El orden importa: con el orden $(1,2), (3,4), \dots$ el camino de 6 vértices da $S = \{0, 5\}$.

**Conclusión.** Si el algoritmo tuviera razón $\rho$, es decir $|S| \ge \alpha/\rho$ para algún $\rho$ constante, en $G_n$ pasaría $0 \ge (n/2)/\rho > 0$, absurdo para todo $\rho$. El script lo verifica con $n = 2, 4, \dots, 20$ en las dos familias, con $\alpha$ por fuerza bruta hasta $n = 16$.

## (c) Con $\tau \le n/3$ hay razón $1/2$

> **Proposición 3.** Si $\tau \le n/3$, entonces $|S| \ge \tfrac12 \alpha$.

*Demostración.* El cubrimiento que devuelve el algoritmo cumple $|C| = 2|M|$ con $M$ un emparejamiento, y por el lema 1 del capítulo 21 $|M| \le \tau$. Entonces $|C| \le 2\tau$, y
$$|S| = n - |C| \ge n - 2\tau.$$
Por el lema 5, $\alpha = n - \tau$. La desigualdad que se quiere, $n - 2\tau \ge \tfrac12 (n - \tau)$, se reescribe multiplicando por 2: $2n - 4\tau \ge n - \tau$, es decir $n \ge 3\tau$. Eso es la hipótesis. $\square$

La demostración da más que lo pedido: para **todo** $\tau$,
$$\frac{|S|}{\alpha} \ge \frac{n - 2\tau}{n - \tau} = 1 - \frac{\tau}{n - \tau}.$$
La razón es 1 si $\tau = 0$, vale $1/2$ en $\tau = n/3$ y se hace 0 en $\tau = n/2$. Más allá de $n/2$ la cota no dice nada, y la familia de (b) está justo ahí: $\tau(G_n) = n/2$.

**La cota es ajustada.** Dos maneras de verlo:

- *Un ejemplo con $\tau = n/3$.* Los $k$ caminos de 3 vértices $a - b - c$ tienen $n = 3k$, $\tau = k$ y $\alpha = 2k$. Con cada arista $(a,b)$ antes que $(b,c)$, el algoritmo toma $\{a, b\}$ en cada uno y devuelve solo los $c$: $|S| = k = \alpha/2$.
- *Todos los grafos de hasta 6 vértices.* El script recorre los 32 768 grafos de 6 vértices (y los de menos) y, para cada uno, toma el **peor** emparejamiento maximal posible, que es el que puede producir alguna orden de las aristas. En cada valor de $\tau$ el peor caso medido coincide con $(n - 2\tau)/(n - \tau)$ cuando la cota es positiva.

![El cociente S sobre alfa en el peor caso frente a tau sobre n. La curva azul es la cota demostrada, que baja de 1 en tau igual a 0 hasta 0 en tau igual a n medios, y pasa por un medio en tau igual a n tercios. Los puntos naranjas (n igual a 6) y verdes (n igual a 5) están sobre la curva.](codigo/figuras/ej03_razon.svg)

Un grafo donde la cota se alcanza **siempre**, para cualquier $\tau$, es cualquier grafo bipartito: por König, $\tau$ es igual al tamaño del emparejamiento máximo, y un emparejamiento máximo es maximal, así que existe un orden de aristas con $|C| = 2\tau$.

## (d) Qué conserva la reducción y qué no

El teorema 6 del capítulo 16 reduce CONJUNTO-INDEPENDIENTE a VERTEX-COVER con $(G, k) \mapsto (G, n - k)$. La relación que usa es la misma de este ejercicio: $S$ es independiente si y solo si $V - S$ es cubrimiento.

**Lo que conserva.** El **sí o no** de cada instancia, y con él los valores óptimos exactos: $\alpha(G) = n - \tau(G)$. Con eso, un algoritmo exacto para uno da uno exacto para el otro, y la reducción preserva la pertenencia a P, la NP-completitud y la parametrización.

**Lo que no conserva.** La **calidad de las soluciones aproximadas.** Una solución $C$ con $|C| \le \rho\,\tau$ no dice nada de la forma $|V - C| \ge \alpha/\rho'$, porque
$$|V - C| = n - |C| \ge n - \rho\tau, \qquad \alpha = n - \tau.$$
El error de $C$ se mide sobre $\tau$, que puede ser mucho más chico que $n$, y el de $V - C$ se mide sobre $\alpha = n - \tau$. Cuando $\tau$ está cerca de $n/2$, un cubrimiento con razón 2 puede ser **todos** los vértices y su complemento queda vacío. Eso es la familia de (b): aquí $\tau = n/2$, $|C| = n = 2\tau$ (razón exactamente 2), y aun así $|S| = 0$ frente a $\alpha = n/2$.

En resumen, pasar de minimizar $|C|$ a maximizar $n - |C|$ cambia el número sobre el que se mide el error relativo, y el nuevo número puede ser mucho menor que el anterior, o incluso cero.

**Por qué no hay contradicción.** Una reducción de Karp entre problemas de decisión solo promete esto: $(G, k)$ es de sí si y solo si $(G, n - k)$ lo es. Eso es cierto, y las dos direcciones están demostradas en el capítulo 16. Ninguna parte de la definición de reducción pide preservar la razón de aproximación, y es bien sabido que no la preserva: vertex cover tiene una 2-aproximación y, en cambio, para conjunto independiente se sabe (Håstad, 1999, con la mejora de Zuckerman, 2007) que no admite aproximación $n^{1-\varepsilon}$ si P $\ne$ NP. Para ver una reducción que sí preserva aproximaciones habría que pedir más: una pareja de funciones, una para las instancias y otra para las soluciones, con cotas sobre cómo se transforma el error. La resta $n - k$ no las cumple.

Esto también explica por qué (c) necesita la hipótesis $\tau \le n/3$: es exactamente la región donde $n - 2\tau$ sigue siendo una fracción apreciable de $n - \tau$.

## Casos de prueba

[`codigo/ej03_independiente.py`](codigo/ej03_independiente.py) comprueba con `assert`:

1. **(a)** 3000 grafos al azar, $n \le 12$, con orden aleatorio: $S$ siempre independiente.
2. **(b)** las dos familias para $n = 2, 4, \dots, 20$: $S = \emptyset$ y $\alpha = n/2$ (por fuerza bruta hasta $n = 16$).
3. **(c)** todos los grafos con $n \le 6$ (32 768 con $n = 6$), usando el peor emparejamiento maximal de cada uno: si $3\tau \le n$ entonces $2|S| \ge \alpha$, y siempre $|S| \ge n - 2\tau$. Además 400 grafos al azar con $7 \le n \le 11$.
4. el caso ajustado, con $k$ caminos de 3 vértices para $k = 1, \dots, 5$.

Salida del script:

```
(a) 3000 grafos al azar con n <= 12 y orden al azar: siempre independiente

(b) familias donde devuelve el vacío
   n             emparejamiento                     camino
   2            S = 0, alfa = 1            S = 0, alfa = 1
   4            S = 0, alfa = 2            S = 0, alfa = 2
   ...
  20           S = 0, alfa = 10           S = 0, alfa = 10

(c) todos los grafos con n <= 6; peor caso = emparejamiento maximal de mayor tamaño
 n  tau  grafos  peor |S|/alfa  cota (n-2tau)/(n-tau)
 3    1       6          0.500                  0.500  <- tau <= n/3
 4    1      22          0.667                  0.667  <- tau <= n/3
 5    1      65          0.750                  0.750  <- tau <= n/3
 5    2     570          0.333                  0.333
 6    1     171          0.800                  0.800  <- tau <= n/3
 6    2    4970          0.500                  0.500  <- tau <= n/3
 6    3   21837          0.000                  0.000
 ...
400 grafos al azar con 7 <= n <= 11: con tau <= n/3, |S| >= alfa/2 (cuando aplica)
k copias de un camino de 3 vértices (n = 3k, tau = k = n/3): |S| = k, alfa = 2k, razón 1/2
```

(La salida completa trae todas las filas de la tabla; aquí se omiten algunas.)

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej03_independiente.py
python3 codigo/ej03_figuras.py
```

## Conclusión

El algoritmo siempre devuelve un independiente, pero su calidad depende del tamaño del cubrimiento mínimo: con $\tau \le n/3$ obtiene al menos la mitad del máximo, y la cota $(n - 2\tau)/(n - \tau)$ es exacta para el peor orden de las aristas; con $\tau$ cerca de $n/2$ puede devolver el vacío y no tiene ninguna razón constante. La reducción del teorema 6 es correcta porque preserva el sí o no de cada instancia, no porque preserve la calidad de las soluciones aproximadas.
