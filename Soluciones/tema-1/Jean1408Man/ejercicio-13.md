# Ejercicio 13: splay tree con acceso secuencial

## Enunciado

★★ En un splay tree que empieza como un camino de $n$ nodos se accede a las claves
$1, \dots, n$ en orden. Acota el costo total con el lema de acceso y la cuenta de la sección 5
de la conferencia 4, y compáralo con lo que mide la sección 6. ¿Es ajustada la cota? (C4)

## Respuesta corta

- **Con el lema de acceso:** cada acceso cuesta a lo sumo $3 \log_2 n + 1$ amortizado, y el
  potencial inicial del camino es $\log_2 n!$. El total es a lo sumo
  $$n\,(3 \log_2 n + 1) + \log_2 n! = O(n \log n).$$
- **Lo que se mide (sección 6):** unas 4,4 rotaciones por acceso, constante en $n$. Desde el
  camino, el total de una ronda es $4n$ a $4{,}4\,n$ para $n$ entre 100 y $10^5$.
- **No es ajustada.** El costo real es $\Theta(n)$: al menos $n$ (cada acceso cuesta al menos 1) y,
  por el teorema del acceso secuencial de Tarjan (1985), $O(n)$. La cota del lema se pasa por un
  factor $\Theta(\log n)$: para $n = 10^5$ da $6{,}6 \cdot 10^6$ contra $4{,}4 \cdot 10^5$ reales.
- **Dónde está la pérdida.** Demostramos que después de la ronda el árbol **vuelve a ser el
  camino**. Entonces $\Phi_{\text{final}} = \Phi_0$, la suma de los costos amortizados es igual a la
  suma de los costos reales, y toda la pérdida está en el lema: cada clave accedida es la menor
  de las que faltan, tiene un subárbol chico y rango casi 0, y el lema le cobra casi
  $3 \log_2 n + 1$ a cada acceso.

## Modelo y algoritmo

- **El árbol inicial** es el de la conferencia: $n$ en la raíz y cada clave hija izquierda de la
  siguiente, así que la clave 1 está a profundidad $n - 1$.
- **Un acceso** baja hasta la clave y le hace **splay**, subiéndola a la raíz con pasos zig,
  zig-zig (primero se rota el padre) y zig-zag.
- **Costo de un acceso:** el número de rotaciones, o 1 si la clave ya está en la raíz.
- **Potencial:** $\Phi = \sum_x r(x)$, con $r(x) = \log_2 s(x)$ y $s(x)$ el tamaño del subárbol de $x$.

El código, con las rotaciones de la conferencia y tamaños de subárbol para calcular el potencial,
está en [`codigo/ej13_splay.py`](codigo/ej13_splay.py).

## La cota con el lema de acceso

> **Lema de acceso (Sleator y Tarjan).** El costo amortizado de un splay de $x$ en un árbol con raíz $t$ es a lo sumo $3\,(r(t) - r(x)) + 1$.

Con $r(t) = \log_2 n$ y $r(x) \ge 0$, cada acceso tiene costo amortizado a lo sumo $3\log_2 n + 1$.
Sumando $\hat c_i = c_i + \Phi_i - \Phi_{i-1}$ sobre los $n$ accesos:

$$
\sum_{i=1}^{n} c_i = \sum_{i=1}^{n} \hat c_i + \Phi_0 - \Phi_n \le n\,(3 \log_2 n + 1) + \Phi_0 .
$$

Usamos $\Phi_n \ge 0$, porque todos los rangos son $\ge 0$. El camino tiene subárboles de tamaños
$1, 2, \dots, n$, así que $\Phi_0 = \sum_{k=1}^{n} \log_2 k = \log_2 n!$. Por tanto

$$
\text{costo total} \;\le\; n\,(3 \log_2 n + 1) + \log_2 n! \;\le\; 4\,n \log_2 n + n = O(n \log n).
$$

## Lo que se mide

| $n$ | costo real | real / $n$ | cota del lema | cota / real |
|---:|---:|---:|---:|---:|
| 100 | 416 | 4,16 | 2 618 | 6,3 |
| 1 000 | 4 374 | 4,37 | 39 427 | 9,0 |
| 10 000 | 44 112 | 4,41 | 527 090 | 11,9 |
| 100 000 | 441 426 | 4,41 | 6 599 596 | 15,0 |

El costo por acceso se estabiliza alrededor de 4,4, mientras que la cota por acceso crece como
$3 \log_2 n$. El cociente entre los dos crece como $\log n$.

![Rotaciones por acceso en función de n, en escala logarítmica: la cota del lema crece como 3 log₂ n, el lema evaluado con los rangos reales también crece, y el costo real se queda en 4,4.](codigo/figuras/ej13_costos.svg)

La sección 6 mide lo mismo, pero promediando tres rondas de accesos $1, \dots, n$. Obtiene las
mismas cifras, y no por casualidad: la proposición siguiente demuestra que después de cada ronda
el árbol vuelve a ser el camino, así que las tres rondas son idénticas.

## El árbol vuelve a ser el camino

> **Proposición.** Después de acceder a $k$ (con $1 \le k \le n$), la raíz es $k$, y las claves $1, \dots, k-1$ forman un camino colgando a su izquierda: $k - 1$ es hijo izquierdo de $k$, $k - 2$ de $k - 1$, y así hasta $1$, ninguno con hijo derecho. En particular, después de acceder a $n$ el árbol es otra vez el camino inicial.

*Demostración.* Por inducción en $k$. Llamemos $T$ al subárbol con las claves que faltan, que es
el subárbol derecho de la raíz (antes del primer acceso, $T$ es el árbol entero).

**El nodo accedido es el mínimo de $T$**, así que se llega a él bajando siempre a la izquierda
dentro de $T$. Por eso, mientras el splay sube dentro de $T$, el nodo y su padre son siempre
hijos izquierdos: todos los pasos son **zig-zig**, y no tocan nada fuera de $T$.

- **Caso $k = 1$:** $T$ es todo el árbol, y el splay termina con un zig-zig o con un zig en la raíz.
  En los dos casos $1$ queda en la raíz y, como es el mínimo, no tiene hijo izquierdo. El camino
  de las claves menores es vacío.
- **Caso $k > 1$:** por hipótesis la raíz es $k - 1$, con el camino $k-2, \dots, 1$ a su izquierda, y
  $T$ a su derecha. El último paso del splay involucra a $k - 1$: o $k$ es la raíz de $T$ y se hace
  un **zig**, o $k$ es hijo izquierdo de la raíz de $T$ y se hace un **zig-zag**, porque la arista
  de arriba va a la derecha y la de abajo a la izquierda. En los dos casos $k$ sube a la raíz,
  $k - 1$ queda como su hijo izquierdo **conservando su subárbol izquierdo**, que es el camino, y
  recibe como hijo derecho el subárbol izquierdo que tenía $k$, que está vacío porque $k$ era el
  mínimo de $T$. Así que $k - 1$ queda sin hijo derecho, y el camino se alarga en uno.

Con $k = n$, $T$ queda vacío, $n$ es la raíz y $1, \dots, n-1$ cuelgan en camino a su izquierda: el
árbol inicial. $\square$

![El camino inicial con n = 8 y el árbol después de acceder a 1, 2 y 3. La clave accedida queda en la raíz y las anteriores forman un camino a su izquierda; las que faltan forman un árbol cada vez más bajo a la derecha.](codigo/figuras/ej13_arboles.svg)

**Consecuencia para la cuenta.** Como el árbol final es el inicial, $\Phi_n = \Phi_0$, y

$$
\sum_{i=1}^{n} c_i = \sum_{i=1}^{n} \hat c_i .
$$

El término $\Phi_0 = \log_2 n!$ que la cuenta de la sección 5 paga aparte **se devuelve entero** al
final. Así que la diferencia entre la cota y el costo real no viene del potencial inicial, sino de
acotar cada $\hat c_i$ por el lema.

## ¿Es ajustada? No, y por qué

**Cota mínima trivial:** cada acceso cuesta al menos 1, y el primero cuesta exactamente $n - 1$, así
que el total es al menos $2n - 2$. **Cota superior verdadera:** el **teorema del acceso secuencial**
(Tarjan, 1985) dice que acceder a las $n$ claves en orden simétrico cuesta $O(n)$ en total, para
cualquier árbol inicial. No lo demostramos: la demostración es bastante más larga que la del lema
de acceso. Las mediciones son consistentes con él: el total es menor que $4{,}5\,n$ para todos los
$n$ medidos. El costo real es $\Theta(n)$, y la cota $O(n \log n)$ del lema **no es ajustada**: se pasa
por un factor $\Theta(\log n)$.

**Dónde pierde el lema.** El lema le cobra a un acceso $3\,(r(t) - r(x)) + 1$, donde $r(x)$ es el
rango del nodo **antes** del splay. Por la proposición, el nodo accedido es el mínimo de $T$: su
subárbol es solo lo que cuelga a su derecha, que suele ser muy poco. Su rango es casi 0, y el lema
le cobra casi $3 \log_2 n + 1$. Pero el costo amortizado verdadero, $c_i + \Delta \Phi_i$, es en promedio
$4{,}4$, porque los accesos caros (el primero cuesta $n - 1$) bajan mucho el potencial y los baratos
lo suben poco. La curva naranja de la figura evalúa el lema con los rangos reales: queda
por debajo de la cota pero crece igual que ella, como $\log n$.

**La lección.** El lema de acceso es una cota de **peor caso por acceso**, válida para cualquier
secuencia. Una secuencia con estructura, como la secuencial, puede costar mucho menos. Hacen falta
otros argumentos (con otros pesos en el potencial, o una cuenta específica como la de Tarjan) para
demostrarlo. La sección 6 usa esta misma secuencia en el otro sentido: con **subir a la raíz**
cuesta $\Theta(n^2)$, porque el árbol sigue siendo un camino y cada acceso baja hasta el fondo. El
splay, en cambio, deja la parte que falta cada vez más baja, como muestra la figura.

## Casos de prueba

[`codigo/ej13_splay.py`](codigo/ej13_splay.py) comprueba con `assert`:

1. **La proposición:** para cada $n < 150$, después de cada acceso $k$ la raíz es $k$ y
   $1, \dots, k - 1$ cuelgan en camino a su izquierda. Al final el árbol es el camino y
   $\Phi_n = \Phi_0$.
2. **El lema de acceso**, en cada acceso para $n < 120$:
   $c_i + \Phi_i - \Phi_{i-1} \le 3(\log_2 n - r(x)) + 1$, con el potencial calculado sobre el árbol.
3. **La cota total** $n(3\log_2 n + 1) + \log_2 n!$ se cumple, y el total real es a lo sumo $5n$.
4. **El primer acceso** cuesta $n - 1$.
5. **Subir a la raíz** sobre la misma secuencia cuesta exactamente $n(n-1)/2 + (n - 1)$.
6. **El árbol sigue siendo de búsqueda** y los tamaños de subárbol son correctos.

Salida del script:

```
      n  costo real  real / n  lema con rangos reales  cota n(3 log n + 1) + log n!  subir a la raíz
     10          28     2.800                     108                           131               54
    100         416     4.160                   1,966                         2,618            5,049
   1000       4,374     4.374                  29,019                        39,427          500,499
  10000      44,112     4.411                     nan                       527,090       50,004,999
 100000     441,426     4.414                     nan                     6,599,596    5,000,049,999

Costo de los primeros accesos desde el camino (n = 1000):
   [999, 500, 251, 125, 65, 32, 18, 9, 7, 3, 3, 1, 7, 3, 3, 1]

Varias rondas (como la sección 6): costo por acceso
     n  ronda 1  ronda 2  ronda 3
   100     4.16     4.16     4.16
   200     4.20     4.20     4.20
   400     4.33     4.33     4.33
   800     4.36     4.36     4.36
```

El lema con los rangos reales solo se calcula hasta $n = 1000$, porque recalcular el potencial en
cada acceso cuesta $O(n)$. Los primeros accesos muestran el efecto del splay: cada uno cuesta
aproximadamente la mitad del anterior, porque el splay reduce a la mitad la profundidad de los
nodos del camino recorrido.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej13_splay.py
python3 codigo/ej13_figuras.py
```

## Conclusión

- **Cota del lema:** $n(3\log_2 n + 1) + \log_2 n! = O(n \log n)$.
- **Costo real:** alrededor de $4{,}4\,n$, es decir $\Theta(n)$. La sección 6 mide lo mismo, y sus tres
  rondas son idénticas porque el árbol vuelve a ser el camino después de cada una.
- **No es ajustada:** se pasa por un factor $\Theta(\log n)$. Como $\Phi_n = \Phi_0$, la pérdida no está
  en el potencial inicial sino en el lema, que le cobra casi $3\log_2 n$ a cada acceso porque cada
  clave accedida tiene un subárbol chico. El $O(n)$ verdadero es el teorema del acceso secuencial.
