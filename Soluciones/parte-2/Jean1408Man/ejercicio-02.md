# Ejercicio 2: dos golosos para el árbol binario de búsqueda óptimo

## Enunciado

**[entrada que rompe]** (capítulos 9 y 12) Para el árbol binario de búsqueda óptimo
del capítulo 12, §2, se proponen dos golosos que eligen la raíz y siguen por
recursión en cada lado: (i) la clave más buscada; (ii) la clave que deja más liviano
el más pesado de sus dos subárboles. (a) Para cada regla, encuentra frecuencias distintas
entre sí, y sin empates en la regla (ii), donde no da el óptimo, y calcula los dos costos con la recurrencia de la §2.
(b) Intenta para la regla (i) un argumento de intercambio como el del capítulo 9,
§5: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso no
se puede escribir?

## Respuesta corta

- **Regla (i), la más buscada arriba:** falla con $f = (2, 3, 4)$. El goloso arma el camino
  $3 \to 2 \to 1$, de costo 16. El óptimo pone la raíz en 2 y cuesta 15.
- **Regla (ii), equilibrar el peso:** falla con $f = (4, 2, 5)$. El goloso pone la raíz en 2
  (deja pesos 4 y 5) y cuesta 20. El óptimo pone la raíz en 3 y cuesta 19.
- Los dos son los contraejemplos **más chicos**: con dos claves los dos golosos aciertan siempre,
  y una búsqueda exhaustiva sobre tres claves da estos dos como los de frecuencias menores.
- **El intercambio no se puede escribir** porque cambiar la raíz de un árbol de búsqueda no
  mueve solo dos claves. Intercambiar las etiquetas rompe el orden del árbol. Subir la clave
  con rotaciones baja un subárbol entero, y el cambio de costo es
  $f_p + w(C) - f_m - w(A)$: la hipótesis $f_m \ge f_p$ no controla $w(C)$. En $f = (2, 3, 4)$ la
  rotación sube el costo de 15 a 16.
- **Qué tan mal pueden ir:** la regla (i) puede ser $\Theta(n / \log n)$ veces peor que el
  óptimo (frecuencias casi iguales y crecientes). La regla (ii) queda cerca en todo lo medido
  (peor cociente 1,31), pero no es exacta.

## Modelo

- **Entrada:** $n$ claves $1 < 2 < \dots < n$ con frecuencias $f_1, \dots, f_n$.
- **Costo de un árbol:** buscar una clave a profundidad $p$ (la raíz tiene profundidad 0) cuesta
  $p + 1$ comparaciones, y el costo del árbol es $\sum_k f_k (p_k + 1)$.
- **La recurrencia de la programación dinámica.** Con $w(i, j) = f_{i+1} + \dots + f_j$ y
  $c(i, i) = 0$,
  $$c(i, j) = w(i, j) + \min_{i < k \le j} \bigl( c(i, k-1) + c(k, j) \bigr).$$
  El óptimo es $c(0, n)$.
- **El costo de un goloso.** Un goloso elige la raíz $k$ con su regla, sin mirar costos, y sigue
  en los dos lados. Su costo cumple la misma recurrencia **sin el mínimo**:
  $$g(i, j) = w(i, j) + g(i, k-1) + g(k, j), \qquad k = \text{la raíz que elige la regla}.$$
  Al colgar los dos subárboles de la raíz, cada clave del intervalo paga una comparación más.
- **Las reglas.** (i) $k$ maximiza $f_k$. (ii) $k$ minimiza $\max\bigl(w(i, k-1), w(k, j)\bigr)$.

El código está en [`codigo/ej02_abb_goloso.py`](codigo/ej02_abb_goloso.py). Comprueba que la
programación dinámica coincide con la enumeración de todos los árboles, que los dos golosos
devuelven árboles de búsqueda válidos y que $g$ coincide con la definición $\sum f_k (p_k + 1)$.

## (a) Las entradas que rompen

### Con dos claves no fallan

Con claves 1 y 2 hay dos árboles. El de raíz $k$ cuesta $f_k + 2 f_{\text{otra}}$, así que el
óptimo pone arriba la más buscada. La regla (i) hace eso por definición. La regla (ii) con raíz 1
deja pesos $0$ y $f_2$, y con raíz 2 deja $f_1$ y $0$: elige la raíz 1 si $f_2 < f_1$, es decir,
también la más buscada. Los contraejemplos necesitan al menos tres claves.

### Regla (i): $f = (2, 3, 4)$

La tabla $c(i, j)$ de la programación dinámica:

| $c(i, j)$ | $j = 0$ | $j = 1$ | $j = 2$ | $j = 3$ |
|---:|---:|---:|---:|---:|
| $i = 0$ | 0 | 2 | 7 | 15 |
| $i = 1$ | | 0 | 3 | 10 |
| $i = 2$ | | | 0 | 4 |
| $i = 3$ | | | | 0 |

$c(0, 3) = w(0, 3) + \min\{c(0,0) + c(1,3),\ c(0,1) + c(2,3),\ c(0,2) + c(3,3)\} = 9 + \min\{10, 6, 7\} = 15$,
con raíz 2.

**El goloso** elige la raíz 3 ($f_3 = 4$). En el lado izquierdo, claves 1 y 2, elige la 2
($f_2 = 3$), y la 1 queda debajo:
$$g(0, 3) = w(0, 3) + g(0, 2) + g(3, 3) = 9 + \bigl(w(0, 2) + g(0, 1) + g(2, 2)\bigr) + 0 = 9 + (5 + 2 + 0) = 16.$$

Es $16 > 15$. La clave 3 es la más buscada, pero subirla obliga a poner las otras dos en fila, y
la suma $2 + 3 = 5$ de las de abajo pesa más que lo que gana la 3.

### Regla (ii): $f = (4, 2, 5)$

Ahora el peso total es 11 y la regla mira, para cada raíz, el más pesado de los dos lados:

| raíz $k$ | $w$ izquierdo | $w$ derecho | máximo |
|---:|---:|---:|---:|
| 1 | 0 | 7 | 7 |
| 2 | 4 | 5 | **5** |
| 3 | 6 | 0 | 6 |

No hay empate: elige la raíz 2, y en cada lado queda una sola clave.
$$g(0, 3) = w(0, 3) + g(0, 1) + g(2, 3) = 11 + 4 + 5 = 20.$$

La tabla $c(i, j)$:

| $c(i, j)$ | $j = 0$ | $j = 1$ | $j = 2$ | $j = 3$ |
|---:|---:|---:|---:|---:|
| $i = 0$ | 0 | 4 | 8 | 19 |
| $i = 1$ | | 0 | 2 | 9 |
| $i = 2$ | | | 0 | 5 |
| $i = 3$ | | | | 0 |

$c(0, 3) = 11 + \min\{0 + 9,\ 4 + 5,\ 8 + 0\} = 11 + 8 = 19$, con raíz 3 y la clave 1 encima de la 2.
Es $20 > 19$. La regla equilibra los **pesos**, pero la raíz 2 es la clave menos buscada: la
pone donde más se paga y baja a las dos que más se buscan. La raíz 3 deja un lado más pesado
(6 contra 5), pero a cambio sube la clave de frecuencia 5.

![Los dos contraejemplos. Arriba, regla (i) con frecuencias 2, 3, 4: el goloso arma el camino 3, 2, 1 con costo 16 y el óptimo tiene raíz 2 con costo 15. Abajo, regla (ii) con frecuencias 4, 2, 5: el goloso pone la raíz 2 con costo 20 y el óptimo tiene raíz 3 con costo 19.](codigo/figuras/ej02_contraejemplos.svg)

### Son los más chicos

El script recorre todas las frecuencias distintas en $\{1, \dots, M\}$ para $n = 1, 2, 3, \dots$ y
$M$ creciente, descarta las que tienen empates en la regla (ii) y se queda con la de menor suma.
Para las dos reglas, el primer fallo aparece con $n = 3$: con $M = 4$ para la regla (i) y con
$M = 5$ para la regla (ii).

### Qué tan mal pueden ir

Con frecuencias $f_k = n^2 + k$, todas casi iguales y crecientes, la regla (i) siempre elige la
clave de más a la derecha y arma un camino. El camino cuesta al menos $n^2 \cdot n(n+1)/2$,
mientras que un árbol equilibrado cuesta a lo sumo $(n^2 + n) \cdot n (\log_2 n + 1)$. El cociente
es al menos $n / (2(\log_2 n + 1))$, y crece sin límite. La regla (ii), en cambio, da el óptimo en
esa familia, y en instancias al azar se queda dentro de un 31 % (ver la salida más abajo). No
demostramos ninguna garantía para ella. El ejercicio solo pide ver que no es exacta.

## (b) El intercambio que no se puede escribir

El argumento del capítulo 9 sería así. Sea $T$ un árbol óptimo y $m$ la clave más buscada. Si
$m$ no es la raíz $r$, se "intercambian" $m$ y $r$. Como $f_m \ge f_r$, el costo no sube, y el
árbol nuevo también es óptimo con $m$ en la raíz. Repitiendo en los subárboles, el goloso sería
óptimo. El contraejemplo $(2, 3, 4)$ ya dice que alguno de los pasos es falso. Hay dos formas de
leer "intercambiar", y cada una falla en un paso distinto.

**1. Intercambiar las etiquetas.** El costo baja en $(f_m - f_r)(p_m - 0) \ge 0$. Pero el resultado
**no es un árbol de búsqueda**: en un árbol de búsqueda la raíz es mayor que todo su subárbol
izquierdo y menor que todo el derecho, y $m$ estaba en uno de los dos lados. En el óptimo de
$(2, 3, 4)$, que es $2(1, 3)$, cambiar 2 por 3 da $3(1, 2)$, con el 2 a la derecha del 3. El paso que
falta es "el árbol nuevo es una solución".

**2. Subir $m$ con rotaciones.** Una rotación sí conserva el orden. Pero mueve más de dos claves.
Si $m$ es hijo derecho de $p$, con subárboles $B$ (izquierdo) y $A$ (derecho), y $C$ es el subárbol
izquierdo de $p$, después de rotar suben un nivel $m$ y todo $A$, bajan un nivel $p$ y todo $C$, y
$B$ no se mueve. El cambio de costo es exactamente
$$\Delta = f_p + w(C) - f_m - w(A).$$
La hipótesis $f_m \ge f_p$ solo controla dos de los cuatro términos. El paso que no se puede
escribir es $\Delta \le 0$, porque $w(C)$ puede ser mucho mayor que $w(A)$. En el óptimo de $(2, 3, 4)$,
subir el 3 da $\Delta = 3 + 2 - 4 - 0 = +1$: el costo pasa de 15 a 16, que es el árbol del goloso.

![Una rotación que sube m: suben m y su subárbol exterior A, bajan p y su otro subárbol C, y B no se mueve. El cambio de costo es f_p + w(C) − f_m − w(A).](codigo/figuras/ej02_rotacion.svg)

**Por qué en el capítulo 9 sí funcionaba.** El Lema 3 intercambia dos tareas **vecinas**, y la
pareja ocupa el mismo intervalo antes y después: las demás tareas no se mueven, y la desigualdad
solo compara las dos que cambian. En un árbol de búsqueda no hay un intercambio así. Cambiar la
raíz siempre reparte de otra forma las claves entre los dos lados, y lo que se mueve es un
subárbol entero, con un peso que la regla (i) no mira. Es el mismo motivo por el que el problema
necesita la programación dinámica: la decisión de la raíz depende de los pesos de los dos lados,
no solo de una frecuencia.

## Casos de prueba

[`codigo/ej02_abb_goloso.py`](codigo/ej02_abb_goloso.py) comprueba con `assert`:

1. **La programación dinámica es exacta:** coincide con el mínimo sobre todos los árboles para
   $n \le 7$ (hasta 429 árboles por instancia), en 420 instancias.
2. **Los golosos devuelven árboles de búsqueda** de las claves $1..n$, y su costo por la
   recurrencia $g$ coincide con la definición y nunca baja del óptimo.
3. **Con dos claves los dos golosos son óptimos**, para todos los pares de frecuencias distintas
   menores que 20.
4. **Los contraejemplos más chicos**, por búsqueda exhaustiva, y la cuenta de la rotación.

Salida del script:

```
pruebas: todas pasan (DP = enumeración; golosos dan ABB válidos con costo = definición)

regla (i): contraejemplo más chico f = [2, 3, 4]
  goloso: 3(2(1, ·), ·)  costo 16
  óptimo: 2(1, 3)  costo c(0, 3) = 15
  tabla c(i, j):
      0    2    7   15
      .    0    3   10
      .    .    0    4
      .    .    .    0

regla (ii): contraejemplo más chico f = [4, 2, 5]
  goloso: 2(1, 3)  costo 20
  óptimo: 3(1(·, 2), ·)  costo c(0, 3) = 19
  tabla c(i, j):
      0    4    8   19
      .    0    2    9
      .    .    0    5
      .    .    .    0
  pesos max(w izq, w der) en la raíz: {1: 7, 2: 5, 3: 6}

intercambio en f = [2, 3, 4]: subir la más buscada (3) a la raíz del óptimo
  óptimo 2(1, 3) costo 15; tras la rotación 3(2(1, ·), ·) costo 16
  cambio = f_padre + w(otro subárbol del padre) - f_m - w(subárbol exterior de m) = 3 + 2 - 4 - 0 = 1

fracción de instancias al azar (frecuencias distintas 1..999) donde falla, y peor cociente:
  n  falla (i)  peor (i)  falla (ii)  peor (ii)
  3      25.9%     1.199        8.4%      1.306
  4      43.0%     1.244       13.0%      1.279
  6      66.9%     1.423       33.1%      1.279
  8      82.2%     1.534       48.6%      1.256
 12      95.0%     1.618       67.3%      1.216

familia f_k = n² + k (casi iguales): la regla (i) arma un camino
    n   goloso (i)       óptimo  cociente  goloso (ii)
    8         2424         1433      1.69        1.000
   16        35632        14270      2.50        1.000
   32       546656       140439      3.89        1.000
   64      8565440      1354088      6.33        1.000
  128    135624064     12780361     10.61        1.000
```

En la notación de árboles, $k(\text{izq}, \text{der})$ es la raíz $k$ con sus dos subárboles, y `·` es
un subárbol vacío. Las dos reglas fallan cada vez más seguido al crecer $n$: con 12 claves, la
regla (i) falla en el 95 % de las instancias y la (ii) en el 67 %. La columna de la familia muestra
el cociente de la regla (i) creciendo como $n / \log n$.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej02_abb_goloso.py
python3 codigo/ej02_figuras.py
```

## Conclusión

| | Regla (i): la más buscada | Regla (ii): equilibrar pesos |
|:---|:---|:---|
| Contraejemplo más chico | $f = (2, 3, 4)$ | $f = (4, 2, 5)$ |
| Costo del goloso | 16 | 20 |
| Costo óptimo $c(0, 3)$ | 15 | 19 |
| Peor cociente | $\Theta(n / \log n)$ | 1,31 en lo medido |

Ninguna de las dos reglas es exacta, porque la raíz buena depende a la vez de su frecuencia y
del peso de los dos lados. El argumento de intercambio falla justo ahí. Cambiar las etiquetas
rompe el árbol de búsqueda. Rotar conserva el árbol, pero mueve subárboles enteros, y el cambio
de costo $f_p + w(C) - f_m - w(A)$ no tiene signo. Por eso este problema se resuelve con la
programación dinámica de la §2 y no con un goloso.
