# Ejercicio 5: detección de ciclos con dos punteros (algoritmo de Floyd)

## Enunciado

★★ Detección de ciclos en una lista enlazada con dos punteros que avanzan a velocidades 1
y 2 (algoritmo de Floyd). Demuestra que se encuentran si y solo si hay un ciclo, con un
invariante, y que termina, con un potencial. Da el costo. (C3)

## Respuesta corta

- **Algoritmo:** un puntero `lento` avanza un nodo por iteración y un puntero `rapido`
  avanza dos. Si `rapido` llega al final de la lista, no hay ciclo. Si los dos punteros
  apuntan al mismo nodo, hay ciclo.
- **Invariante:** después de $i$ iteraciones, `lento` $= x_i$ y `rapido` $= x_{2i}$, donde
  $x_k$ es el nodo al que se llega desde la cabeza siguiendo $k$ punteros.
- **Si y solo si:** si se encuentran, el mismo nodo aparece en las posiciones $i$ y $2i$ de
  la lista, así que la lista se repite: hay ciclo. Si hay ciclo, el potencial obliga a que
  se encuentren.
- **Potencial:** con cola de $\mu$ nodos y ciclo de $\lambda$ nodos, $\Phi$ vale
  $(\mu - i) + \lambda$ mientras `lento` está en la cola, y después la distancia de `rapido`
  a `lento` a lo largo del ciclo. Baja al menos 1 por iteración, y vale 0 justo cuando se
  encuentran.
- **Costo:** a lo sumo $\mu + \lambda = n$ iteraciones con ciclo, y exactamente
  $\lfloor n/2 \rfloor$ sin ciclo. Cada iteración es $O(1)$, así que el tiempo es $O(n)$ y
  la memoria extra $O(1)$.

## Modelo

- Una lista enlazada es un conjunto finito de $n$ nodos. Cada nodo tiene un campo `sig` que
  apunta a otro nodo o vale `None`. Se recibe un puntero a la cabeza.
- **Operaciones permitidas:** seguir un puntero, comparar si un puntero es `None` y comparar
  si dos punteros son el mismo nodo. Cada una cuesta $O(1)$.
- **Memoria:** $O(1)$ punteros extra. No se pueden marcar los nodos ni guardarlos en un
  conjunto, porque eso resolvería el problema con memoria $O(n)$.

Escribimos $x_0$ para la cabeza y $x_{k+1}$ para el nodo al que apunta $x_k$, mientras no
sea `None`. Decimos que la lista **tiene un ciclo** si algún nodo aparece dos veces en la
sucesión $x_0, x_1, x_2, \dots$

### La forma de una lista con ciclo

> **Lema 1 (forma de rho).** Si la lista tiene un ciclo, existen $\mu \ge 0$ y $\lambda \ge 1$, con $\mu + \lambda = n$, tales que $x_0, \dots, x_{\mu+\lambda-1}$ son distintos y $x_{k+\lambda} = x_k$ para todo $k \ge \mu$. En consecuencia, para $i \ne j$, $x_i = x_j$ si y solo si $i, j \ge \mu$ y $i \equiv j \pmod \lambda$.

*Demostración.* Sea $x_j$ el primer nodo que repite uno anterior, $x_j = x_i$ con $i < j$.
Tomamos $\mu = i$ y $\lambda = j - i$. Los nodos $x_0, \dots, x_{j-1}$ son distintos por la
elección de $j$. Como cada nodo tiene un solo `sig`, desde $x_j = x_\mu$ la sucesión repite
lo que hizo desde $x_\mu$, y por eso $x_{k+\lambda} = x_k$ para $k \ge \mu$. Los nodos
$x_0, \dots, x_{j-1}$ son todos los que se alcanzan, así que $n = \mu + \lambda$ si contamos
solo los nodos alcanzables. Para la consecuencia: los nodos de la cola ($k < \mu$) aparecen
una sola vez, y en el ciclo la posición solo depende de $k \bmod \lambda$. $\square$

Si la lista no tiene ciclo, $x_0, \dots, x_{n-1}$ son distintos y $x_{n-1}$ apunta a `None`.

## Algoritmo

```python
def floyd(cabeza):
    lento = rapido = cabeza
    while rapido is not None and rapido.sig is not None:
        lento, rapido = lento.sig, rapido.sig.sig
        if lento is rapido:
            return True        # hay ciclo
    return False               # no hay ciclo
```

La implementación completa, con las pruebas, está en
[`codigo/ej05_floyd.py`](codigo/ej05_floyd.py). La figura muestra una lista con $\mu = 3$
y $\lambda = 5$, y dónde está cada puntero en cada iteración:

![Una lista con cola de 3 nodos y ciclo de 5. A la derecha, la posición de lento y rápido en cada iteración: se encuentran en x5 en la iteración 5.](codigo/figuras/ej05_rho.svg)

## El invariante

> **Invariante $I$.** Al llegar a la guarda del `while` después de $i$ iteraciones: `lento` $= x_i$, `rapido` $= x_{2i}$, y no hubo encuentro antes, es decir, $x_j \ne x_{2j}$ para todo $1 \le j \le i$.

**Inicialización.** Con $i = 0$, los dos punteros son la cabeza $x_0$, y la condición sobre
los encuentros anteriores es vacía.

**Mantenimiento.** Supongamos $I$ para $i$, y que la guarda se cumple. La guarda dice que
$x_{2i}$ no es `None` y que $x_{2i}$ apunta a un nodo, así que $x_{2i+1}$ existe. Entonces:

- `lento.sig` es $x_{i+1}$;
- `rapido.sig.sig` es $x_{2i+2}$, que existe o es `None`, pero en ningún caso se lee un
  campo de `None`.

Después de la asignación, `lento` $= x_{i+1}$ y `rapido` $= x_{2(i+1)}$. Si son el mismo
nodo, la función devuelve `True`. Si no, $x_{i+1} \ne x_{2(i+1)}$, y la condición sobre
encuentros anteriores vale también para $i + 1$.

**Conclusión.** Hay dos maneras de salir.

1. **Devuelve `True` en la iteración $i \ge 1$.** Entonces $x_i = x_{2i}$ con $i \ne 2i$:
   un nodo aparece dos veces, y la lista tiene un ciclo.
2. **Devuelve `False` porque falló la guarda.** Entonces $x_{2i}$ es `None` o apunta a
   `None`: la lista termina, y no tiene ciclo.

Así que **las dos respuestas son correctas cuando se dan**. Falta ver que el algoritmo
siempre da una: que termina, y que si hay ciclo termina por la vía 1. Eso es el potencial.

## Terminación: el potencial

### Sin ciclo

Si la lista no tiene ciclo y tiene $n$ nodos, `rapido` $= x_{2i}$ existe y apunta a un nodo
exactamente cuando $2i + 1 \le n - 1$. Tomamos

$$
\Phi_i = n - 2i.
$$

Cada iteración baja $\Phi$ en 2, y la guarda falla cuando $\Phi_i \le 1$. Por tanto el
algoritmo hace exactamente $\lfloor n/2 \rfloor$ iteraciones y devuelve `False` (no puede
devolver `True` antes, por la conclusión del invariante).

Hay **dos formas** de que falle la guarda, según la paridad de $n$:

- si $n$ es par, después de $n/2$ iteraciones `rapido` $= x_n$, que es `None`;
- si $n$ es impar, después de $(n-1)/2$ iteraciones `rapido` $= x_{n-1}$, que apunta a `None`.

Por eso la guarda necesita las dos condiciones. Más abajo se ve qué pasa si falta una.

### Con ciclo

Si hay ciclo, todos los $x_k$ existen y la guarda nunca falla, así que **la única forma de
salir es encontrarse**. Hay que demostrar que se encuentran.

Por el lema 1, para $i \ge 1$ se tiene $i \ne 2i$, y entonces

$$
x_i = x_{2i} \iff i \ge \mu \ \text{ y } \ \lambda \mid i.
$$

Cuando `lento` está en el ciclo ($i \ge \mu$), sea $d_i$ la cantidad de pasos que le faltan a
`rapido` para llegar a `lento` siguiendo el ciclo. Como `rapido` $= x_{2i}$ y `lento` $= x_i$,
$d_i$ es el menor $s \ge 0$ con $2i + s \equiv i \pmod \lambda$, es decir,
$d_i = (-i) \bmod \lambda$. Definimos

$$
\Phi_i = \begin{cases} (\mu - i) + \lambda & \text{si } i < \mu \text{ o } i = 0, \\ d_i = (-i) \bmod \lambda & \text{si } i \ge \mu \text{ e } i \ge 1. \end{cases}
$$

> **Lema 2.** $\Phi_i \ge 0$, $\Phi_{i+1} \le \Phi_i - 1$ en cada iteración que no termina, y para $i \ge 1$, $\Phi_i = 0$ si y solo si los punteros se encuentran en la iteración $i$.

*Demostración.*

- **No negativo:** los dos casos son $\ge 0$.
- **Baja:**
  - Mientras `lento` está en la cola ($i + 1 < \mu$), $\Phi$ baja exactamente 1.
  - Al entrar al ciclo, $\Phi$ pasa de $\Phi_{\mu-1} = 1 + \lambda$ a $\Phi_\mu = d_\mu \le \lambda - 1$: baja al menos 2. (Si $\mu = 0$, pasa de $\Phi_0 = \lambda$ a $\Phi_1 = \lambda - 1$.)
  - Dentro del ciclo, `rapido` se acerca a `lento` un nodo por iteración, porque avanza 2 y `lento` avanza 1: si $d_i \ge 1$, entonces $d_{i+1} = (-i-1) \bmod \lambda = d_i - 1$.
- **Cero:** para $i \ge 1$, $\Phi_i = 0$ solo es posible en el segundo caso, y $d_i = 0$ significa $\lambda \mid i$ con $i \ge \mu$, que es exactamente la condición de encuentro. $\square$

Como $\Phi$ es un entero que empieza en $\Phi_0 = \mu + \lambda$ y baja al menos 1 por
iteración sin volverse negativo, en a lo sumo $\mu + \lambda$ iteraciones llega a 0, y en
ese momento los punteros se encuentran. Juntando todo:

> **Teorema.** Los punteros se encuentran si y solo si la lista tiene un ciclo. El algoritmo siempre termina: con ciclo, en exactamente el menor múltiplo de $\lambda$ que es $\ge \max(\mu, 1)$, que es a lo sumo $\mu + \lambda = n$; sin ciclo, en $\lfloor n/2 \rfloor$ iteraciones.

El número exacto sale de la condición de encuentro: la primera $i \ge 1$ con $i \ge \mu$ y
$\lambda \mid i$. La traza de la figura es el caso $\mu = 3$, $\lambda = 5$, donde el
potencial vale $8, 7, 6, 2, 1, 0$. Entre $i = 2$ y $i = 3$ `lento` entra al ciclo y el
potencial cae de 6 a 2.

![Iteraciones de Floyd en función del largo de la cola μ, con ciclo de largo 10. Los puntos forman una escalera entre la recta μ y la recta μ + λ.](codigo/figuras/ej05_iteraciones.svg)

## Costo

- **Por iteración:** dos comparaciones con `None`, tres movimientos de puntero y una
  comparación de identidad. Es $O(1)$.
- **Iteraciones:** a lo sumo $\mu + \lambda = n$ con ciclo y $\lfloor n/2 \rfloor$ sin ciclo.
- **Total:** tiempo $O(n)$ y memoria extra $O(1)$, dos punteros.

Contando movimientos de puntero, son $3 \cdot (\text{iteraciones}) \le 3n$.

**No se puede hacer en $o(n)$.** Un algoritmo que no siguió el puntero de algún nodo
alcanzable no sabe si ese puntero va a `None` o vuelve a la cabeza, y esas dos listas tienen
respuestas distintas. En una lista sin ciclo, mirar el puntero de $x_{n-1}$ obliga a llegar a
$x_{n-1}$, y eso cuesta $n - 1$ movimientos. Así que la cota es $\Theta(n)$.

## Extensión: dónde empieza el ciclo y cuánto mide

Después del encuentro se pueden calcular $\mu$ y $\lambda$ con $O(1)$ memoria extra.

1. Poner un puntero `p` en la cabeza y dejar `lento` en el punto de encuentro. Avanzar los
   dos de a uno hasta que coincidan. Se encuentran en $x_\mu$ después de $\mu$ pasos.
2. Desde $x_\mu$, dar la vuelta al ciclo contando los pasos hasta volver: son $\lambda$.

*Por qué funciona el paso 1.* El encuentro fue en la iteración $i$ con $\lambda \mid i$ e
$i \ge \mu$. Después de $s$ pasos, `p` $= x_s$ y `lento` $= x_{i+s}$.

- Para $s = \mu$: como $\lambda \mid i$, el lema 1 da $x_{i+\mu} = x_\mu$.
- Para $s < \mu$: $x_s$ está en la cola, y los nodos de la cola aparecen una sola vez, así
  que $x_s \ne x_{i+s}$.

Por tanto la primera coincidencia es en $s = \mu$, en el nodo $x_\mu$, que es donde empieza el
ciclo. El script lo comprueba para todos los $\mu, \lambda < 40$ y para 300 listas de hasta
6000 nodos.

## El error plantado: la guarda incompleta

Es tentador escribir la guarda solo como `while rapido.sig is not None`, pensando que si
`rapido.sig` existe, el siguiente paso también es seguro.

```python
while rapido.sig is not None:          # falta: rapido is not None
    lento, rapido = lento.sig, rapido.sig.sig
```

La demostración de terminación sin ciclo dice exactamente dónde falla: cuando $n$ es par,
`rapido` llega a $x_n$, que es `None`, y la guarda lee `None.sig`. Cuando $n$ es impar,
`rapido` se para en $x_{n-1}$ y todo funciona. Con ciclo, `rapido` nunca es `None`. Los
contraejemplos más chicos son la lista vacía y la lista de dos nodos `a -> b -> None`.

Esto se ve en las pruebas según cómo se generen las listas:

![Porcentaje de listas que atrapan la guarda incompleta, según el generador. Las listas con ciclo y las listas sin ciclo de largo impar nunca lo atrapan.](codigo/figuras/ej05_fallos.svg)

```
Error plantado (guarda sin 'rapido is not None'): % de listas que lo atrapan
                       generador  correcta  con error
               siempre con ciclo      0.0%       0.0%
              sin ciclo, n impar      0.0%       0.0%
            sin ciclo, n al azar      0.0%      50.4%
 con o sin ciclo (mitad y mitad)      0.0%      25.5%
```

Un banco de pruebas que solo construye listas con ciclo, porque "eso es lo que se quiere
detectar", nunca encuentra el error. El teorema tiene dos direcciones, y la dirección "sin
ciclo, termina y dice que no" es la que exige probar listas sin ciclo de los dos largos.

## Casos de prueba

[`codigo/ej05_floyd.py`](codigo/ej05_floyd.py) comprueba con `assert`:

1. **Todos los casos chicos:** para cada $\mu < 40$ y $\lambda < 40$ (con $\lambda = 0$ para
   "sin ciclo"), el algoritmo dice "hay ciclo" si y solo si $\lambda > 0$.
2. **Invariante y potencial vigilados:** en cada iteración se comprueba que `lento` $= x_i$,
   `rapido` $= x_{2i}$, que $\Phi$ baja al menos 1 y que hay encuentro exactamente cuando
   $i \ge \mu$ y $\lambda \mid i$.
3. **Número exacto de iteraciones:** el menor múltiplo de $\lambda$ que es $\ge \max(\mu, 1)$
   con ciclo, y $\lfloor n/2 \rfloor$ sin ciclo.
4. **Extensión:** las fases 2 y 3 devuelven $(\mu, \lambda)$.
5. **Listas grandes:** 300 listas con $\mu, \lambda \le 3000$ al azar.
6. **Error plantado:** la tabla de arriba.

Traza y tabla de iteraciones:

```
Traza con mu = 3, lam = 5 (posición = índice del nodo)
  i  lento  rápido  Phi
  0      0       0    8
  1      1       2    7
  2      2       4    6
  3      3       6    2
  4      4       3    1
  5      5       5    0
encuentro en la iteración 5; inicio y largo del ciclo: (3, 5)

   mu   lam  iteraciones  mu + lam
    0     1            1         1
    0    10           10        10
   10     0            5        10
   11     0            5        11
    7     3            9        10
    9     3            9        12
    1   100          100       101
  100     1          100       101
  500   500          500      1000
 1000     0          500      1000
```

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej05_floyd.py
python3 codigo/ej05_figuras.py
```

## Conclusión

- **Invariante:** `lento` $= x_i$ y `rapido` $= x_{2i}$. Un encuentro es un nodo repetido en
  las posiciones $i \ne 2i$, así que encontrarse implica ciclo; y sin ciclo, la guarda falla
  y la respuesta "no" es correcta.
- **Potencial:** $(\mu - i) + \lambda$ en la cola, y la distancia de `rapido` a `lento` en el
  ciclo. Baja al menos 1 por iteración porque la diferencia de velocidades es 1, y llega a 0
  exactamente en el encuentro. Por eso con ciclo siempre se encuentran.
- **Costo:** a lo sumo $n$ iteraciones de costo $O(1)$: tiempo $\Theta(n)$ y memoria $O(1)$.
- **Lo que la demostración pide probar:** listas sin ciclo de largo par e impar, porque son los
  dos casos en que falla la guarda. Una guarda incompleta solo se rompe con las de largo par.
