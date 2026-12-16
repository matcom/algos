# Ejercicio 9: Quickselect, la cola de su costo y un híbrido

> **Enunciado:** (a) Corre quickselect 10 000 veces sobre una misma entrada de $n = 10^5$ elementos distintos buscando la mediana y dibuja la distribución de comparaciones$/n$. Compara la fracción de corridas que pasan de $t$ veces la media con lo que permite Markov. (b) Diseña un híbrido: quickselect que, si ya gastó $4n$ comparaciones, sigue con la mediana de las medianas sobre el pedazo que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también. (c) Mide el híbrido y los dos originales con entradas al azar, ordenadas y con todas las claves iguales. ¿Qué hipótesis del capítulo 8 hace falta revisar en el último caso?


## 1. Enunciado preciso del problema

**Qué es la entrada.** Un arreglo de $n$ elementos y un índice $k$ (aquí $k = n/2$).

**Qué es la salida.** El elemento que quedaría en la posición $k$ al ordenar.

**Cómo cuento.** En quickselect sigo al capítulo 8: $m - 1$ comparaciones por vuelta sobre un pedazo de tamaño $m$. En la mediana de las medianas sigo al capítulo 6 y cuento cada comparación entre elementos.

## 2. Observación clave

Quickselect es rápido casi siempre pero tiene peor caso cuadrático. La mediana de las medianas es lineal siempre pero con constante mayor. Si se le pone a quickselect un presupuesto, se paga la constante grande solo en las corridas que salen mal.

## 3. Implementación

El código compara primero los tres algoritmos con `sorted` en 3000 instancias con repetidos. En (a) uso NumPy únicamente para partir más rápido; las comparaciones se cuentan igual.

```python
import random, time
import numpy as np

def ordenar_grupo(G, cuenta):                  # inserción (capítulo 6, §9)
    G = list(G)
    for i in range(1, len(G)):
        j = i
        while j > 0:
            cuenta[0] += 1
            if G[j] >= G[j - 1]:
                break
            G[j], G[j - 1] = G[j - 1], G[j]
            j -= 1
    return G

def mom(A, k, cuenta):                         # mediana de las medianas
    if len(A) <= 5:
        return ordenar_grupo(A, cuenta)[k]
    medianas = []
    for i in range(0, len(A), 5):
        G = ordenar_grupo(A[i:i + 5], cuenta)
        medianas.append(G[(len(G) - 1) // 2])
    x = mom(medianas, (len(medianas) - 1) // 2, cuenta)
    menores, iguales, mayores = [], [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            (iguales if a == x else mayores).append(a)
    if k < len(menores):
        return mom(menores, k, cuenta)
    if k < len(menores) + len(iguales):
        return x
    return mom(mayores, k - len(menores) - len(iguales), cuenta)

def hibrido(A, k, cuenta, rng, tope=4):
    """Quickselect; si ya gastó tope*n, termina con mom. tope=None: nunca."""
    n, gastado = len(A), 0
    while True:
        if tope is not None and gastado >= tope * n:
            cuenta[1] += 1                     # hubo cambio
            return mom(A, k, cuenta)
        x = rng.choice(A)
        cuenta[0] += len(A) - 1
        gastado += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]

rng = random.Random(5)
for _ in range(3000):                          # oráculo: sorted
    n = rng.randint(1, 200)
    A = [rng.randrange(rng.choice([3, 20, 10**6])) for _ in range(n)]
    k = rng.randrange(n)
    esperado = sorted(A)[k]
    for tope in (None, 4, 0):
        assert hibrido(A, k, [0, 0], rng, tope) == esperado
    assert mom(A, k, [0]) == esperado
print("3000 instancias: correctas")

# (a) 10 000 corridas sobre la misma entrada (numpy solo para partir más rápido)
n = 100_000
base = np.array(random.Random(9).sample(range(10 * n), n))
rng = random.Random(2026)
mediana = np.sort(base)[n // 2]

def corrida(A, k):
    c, pasa = 0, False
    while True:
        if c >= 4 * n:
            pasa = True                        # aquí cambiaría el híbrido
        x = A[rng.randrange(len(A))]
        c += len(A) - 1
        menores = A[A < x]
        if k < len(menores):
            A = menores
        elif k == len(menores):
            return x, c, pasa
        else:
            k -= len(menores) + 1
            A = A[A > x]

C, cambios = [], 0
for _ in range(10_000):
    v, c, pasa = corrida(base, n // 2)
    assert v == mediana
    C.append(c / n)
    cambios += pasa
C = np.array(C)
m = C.mean()
print(f"media={m:.3f} mediana={np.median(C):.3f} desv={C.std():.3f} "
      f"min={C.min():.2f} max={C.max():.2f}")
h, b = np.histogram(C, bins=np.arange(1.5, 8.01, 0.5))
for a, z, v in zip(b, b[1:], h):
    print(f"{a:.1f}-{z:.1f} {v:5d} " + "#" * round(v / 50))
print(">=8:", (C >= 8).sum())
for t in (1.1, 1.25, 1.5, 1.75, 2.0, 2.5):
    print(f"t={t} medido={(C >= t * m).mean():.4f} markov={1 / t:.3f}")
print("fracción >= 4n:", (C >= 4).mean(), " el híbrido cambiaría:", cambios / 10_000)

# (c)
entradas = {"al azar": base.tolist(), "ordenada": list(range(n)), "iguales": [7] * n}
for nombre, A in entradas.items():
    esperado = sorted(A)[n // 2]
    for alg in ("quickselect", "med. de medianas", "híbrido"):
        rng = random.Random(77)
        R = 5 if alg == "med. de medianas" else 20
        total, maximo, seg, sw = 0, 0, 0.0, 0
        for _ in range(R):
            c = [0, 0]
            t0 = time.perf_counter()
            if alg == "med. de medianas":
                v = mom(A, n // 2, c)
            else:
                v = hibrido(A, n // 2, c, rng, None if alg == "quickselect" else 4)
            seg += time.perf_counter() - t0
            assert v == esperado
            total += c[0]
            maximo = max(maximo, c[0])
            sw += c[1]
        print(f"{nombre:9} {alg:17} media={total/R/n:.2f} max={maximo/n:.2f} "
              f"ms={1000*seg/R:.1f} cambios={sw}/{R}")

# partición en dos con los iguales a un lado (error del capítulo 8, §6)
def dos_vias(A, k, rng, tope=None):
    n, gastado = len(A), 0
    while True:
        if tope is not None and gastado >= tope * n:
            c = [0]
            mom(A, k, c)
            return gastado, c[0]
        p = rng.randrange(len(A))
        x, resto = A[p], A[:p] + A[p + 1:]
        gastado += len(resto)
        menores = [a for a in resto if a < x]
        if k < len(menores):
            A = menores
        elif k == len(menores):
            return gastado, 0
        else:
            k -= len(menores) + 1
            A = [a for a in resto if a >= x]

print("dos vías, 2000 iguales:", dos_vias([7] * 2000, 1000, random.Random(1)))
print("dos vías + tope 4n:    ", dos_vias([7] * 2000, 1000, random.Random(1), 4))
```

## 4. Resultados

### (a) Distribución del costo

Media $3{,}383\,n$, mediana $3{,}269\,n$, desviación $0{,}978\,n$, mínimo $1{,}51\,n$, máximo $8{,}47\,n$. El valor asintótico esperado para buscar la mediana es $(2 + 2\ln 2)\,n \approx 3{,}386\,n$, así que la medición cuadra.

Cada `#` representa unas 50 corridas:

```text
comparaciones/n  corridas
1.5-2.0            535  ###########
2.0-2.5           1396  ############################
2.5-3.0           1943  #######################################
3.0-3.5           2009  ########################################
3.5-4.0           1678  ##################################
4.0-4.5           1123  ######################
4.5-5.0            667  #############
5.0-5.5            357  #######
5.5-6.0            181  ####
6.0-6.5             62  #
6.5-7.0             33  #
7.0-7.5             10
7.5-8.0              4
>= 8                 2
```

La distribución es asimétrica, con cola hacia la derecha.

| $t$ | fracción medida con $C \ge t\,\bar C$ | Markov $1/t$ |
|---|---|---|
| 1,1 | 0,3315 | 0,909 |
| 1,25 | 0,1855 | 0,800 |
| 1,5 | 0,0584 | 0,667 |
| 1,75 | 0,0134 | 0,571 |
| 2,0 | 0,0025 | 0,500 |
| 2,5 | 0,0001 | 0,400 |

La cola real es mucho más delgada. Markov solo usa la media y tiene que valer para cualquier variable no negativa.

### (b) El híbrido es lineal

**Peor caso.** Antes de empezar cada vuelta de quickselect se comprueba que lo gastado sea menor que $4n$. La última vuelta que se ejecuta agrega a lo sumo $n - 1$, así que la parte de quickselect cuesta menos de $5n$, con cualquier moneda.

Si hay cambio, la mediana de las medianas recibe un pedazo de tamaño $m \le n$, con el índice $k$ ya ajustado. Por el capítulo 6, §10, cuesta a lo sumo $cm \le cn$ con $c = 20a$, donde $a$ es la constante del trabajo lineal de cada nivel. En total,

$$C_{\text{híbrido}}(n) < 5n + cn = O(n). \qquad \square$$

**Costo esperado.** El peor caso ya es $O(n)$ para toda elección de monedas, y la esperanza no puede superar al máximo: $\mathbb{E}[C_{\text{híbrido}}] = O(n)$. $\square$

Se puede decir algo más fino. Con las mismas monedas, la parte de quickselect es un prefijo de la corrida pura, así que

$$\mathbb{E}[C_{\text{híbrido}}] \le \mathbb{E}[C_{QS}] + cn \cdot \Pr[C_{QS} \ge 4n].$$

Markov no ayuda a acotar esa probabilidad: con la cota $8n$ da un valor mayor que 1. Medida en las 10 000 corridas, $\Pr[C_{QS} \ge 4n] = 0{,}244$, y el híbrido habría cambiado en el 24,4 % de ellas. El umbral $4n$ está apenas por encima de la media, así que el cambio no es un evento raro.

### (c) Tres tipos de entrada, $n = 10^5$

20 corridas para quickselect y el híbrido, 5 para la mediana de las medianas.

| entrada | algoritmo | media$/n$ | máximo$/n$ | ms | cambios |
|---|---|---|---|---|---|
| al azar | quickselect | 3,22 | 6,24 | 12,0 | - |
| al azar | mediana de medianas | 9,94 | 9,94 | 95,8 | - |
| al azar | híbrido | 3,55 | 7,99 | 16,1 | 7/20 |
| ordenada | quickselect | 3,58 | 6,34 | 11,0 | - |
| ordenada | mediana de medianas | 7,47 | 7,47 | 53,7 | - |
| ordenada | híbrido | 3,68 | 7,57 | 13,3 | 4/20 |
| iguales | quickselect | 1,00 | 1,00 | 3,0 | - |
| iguales | mediana de medianas | 3,50 | 3,50 | 22,1 | - |
| iguales | híbrido | 1,00 | 1,00 | 3,0 | 0/20 |

Con entradas ordenadas quickselect no sufre, porque el pivote es al azar.

**La hipótesis que hay que revisar.** El teorema del $8n$ se demuestra suponiendo **elementos distintos**. Con todas las claves iguales no hay pivote "central" en el sentido del lema, y el resultado depende de cómo se trate a los iguales. Con las tres partes (menores, iguales, mayores) la primera vuelta ya devuelve la respuesta. El 1,00 de la tabla sigue la convención de una comparación por elemento; el código en Python compara dos veces cada uno (`<` y `==`), lo que no cambia el orden.

Si en cambio los iguales se mandan a un lado, como en el error plantado del capítulo 8, §6, el costo se vuelve cuadrático. Lo probé con 2000 claves iguales:

| variante | comparaciones |
|---|---|
| dos vías, sin presupuesto | 1 500 499 |
| dos vías, con presupuesto $4n$ | 9 985 + 6 974 = 16 959 |

El presupuesto rescata incluso a la partición defectuosa, porque la mediana de las medianas tiene su propia cubeta de iguales.

## Interpretación

El híbrido cuesta en promedio un poco más que quickselect (entre 3 y 10 % más comparaciones con entradas de claves distintas en esta muestra) y a cambio tiene garantía de peor caso. Es una muestra de 20 corridas, así que las diferencias pequeñas entre medias no hay que leerlas al detalle. La garantía, en cambio, no depende de la muestra.
