# Ejercicio 12: Gale-Shapley con listas incompletas

## Enunciado

★★★ Gale-Shapley con listas incompletas: cada proponente lista solo a algunos receptores, y
prefiere quedarse solo antes que con uno que no listó. Adapta el algoritmo, su potencial y la
definición de pareja bloqueante. ¿Sigue siendo estable el resultado? Demuéstralo. (C3)

## Respuesta corta

- **Algoritmo:** igual que antes, pero un proponente solo le propone a los receptores de su
  lista. Si la agota, **se queda solo** y no vuelve a proponer. Un receptor nunca acepta a
  alguien que no listó, en el caso general en que los receptores también tienen listas
  incompletas.
- **Emparejamiento:** ya no es perfecto. Puede haber proponentes y receptores solos.
- **Estabilidad adaptada:** un emparejamiento es estable si
  1. **nadie está con alguien que no listó** (si no, preferiría quedarse solo), y
  2. no hay una **pareja bloqueante**: un par $(a, b)$ que se listan mutuamente, no están juntos,
     y en el que **cada uno está solo o prefiere al otro** antes que a su pareja.
  La novedad es el "está solo": una persona sola prefiere a cualquiera que listó antes que
  seguir sola.
- **Potencial:** $\Phi$ = cantidad de pares $(a, b)$ con $b$ en la lista de $a$ a los que $a$
  todavía no les propuso. Empieza en $L = \sum_a |L_a|$, el largo total de las listas, en lugar de
  $n^2$. Para contar también las vueltas en que un proponente descubre que agotó su lista, se usa
  $\Psi = \Phi + (\text{proponentes en la cola de libres})$, que baja al menos 1 por vuelta.
- **Sí, es estable.** La demostración es la del caso completo, con un caso más: si el proponente
  de una pareja bloqueante está solo, entonces agotó su lista, así que también le propuso a ese
  receptor.
- **La adaptación perezosa falla:** completar las listas con los no listados al final, correr el
  algoritmo clásico y borrar las parejas inaceptables da emparejamientos inestables. El
  contraejemplo más chico tiene 2 proponentes y 1 receptor.

## Modelo

- **Proponentes** $a_1, \dots, a_p$ y **receptores** $b_1, \dots, b_r$. No hace falta que haya tantos
  de un lado como del otro.
- Cada proponente $a$ tiene una **lista estricta** $L_a$ con **algunos** receptores. Los que no
  están en $L_a$ son inaceptables: $a$ prefiere quedarse solo.
- En el enunciado los receptores tienen listas estrictas **completas**. Todo lo que sigue vale
  también si sus listas son incompletas, que es el caso general, y el código acepta los dos.
- Un par $(a, b)$ es **aceptable** si cada uno está en la lista del otro. Con listas completas de
  receptores, eso es simplemente $b \in L_a$.
- Un **emparejamiento** $M$ es un conjunto de pares en el que cada agente aparece a lo sumo una
  vez. $M(a)$ es la pareja de $a$, o "solo".

**Preferencias con la opción de quedarse solo.** Para un agente $x$, "prefiere $y$ a su
situación" significa: $y$ está en la lista de $x$, y $x$ está solo o $y$ aparece antes que $M(x)$
en su lista.

> **Definición (estable).** $M$ es **estable** si (1) todo par de $M$ es aceptable, y (2) no existe una **pareja bloqueante**: un par aceptable $(a, b) \notin M$ tal que $a$ está solo o prefiere $b$ a $M(a)$, y $b$ está solo o prefiere $a$ a $M(b)$.

La condición (1) es una "pareja bloqueante de un solo agente": alguien emparejado con quien no
listó preferiría romper y quedarse solo.

## El algoritmo adaptado

```python
def gale_shapley(pref_a, pref_b):
    rango = [{a: k for k, a in enumerate(pref_b[b])} for b in range(len(pref_b))]
    siguiente = [0] * len(pref_a)
    pareja_de_b = [None] * len(pref_b)
    libres = deque(range(len(pref_a)))
    while libres:
        a = libres.popleft()
        if siguiente[a] == len(pref_a[a]):     # agotó su lista: se queda solo
            continue
        b = pref_a[a][siguiente[a]]
        siguiente[a] += 1
        if a not in rango[b]:                  # b no listó a a
            libres.append(a)
        elif pareja_de_b[b] is None:           # b está libre y acepta
            pareja_de_b[b] = a
        elif rango[b][a] < rango[b][pareja_de_b[b]]:
            libres.append(pareja_de_b[b])      # b cambia de pareja
            pareja_de_b[b] = a
        else:
            libres.append(a)                   # b rechaza
    return {a: b for b, a in enumerate(pareja_de_b) if a is not None}
```

Los cambios respecto del clásico son tres: el proponente que agotó su lista sale de la cola en
lugar de causar un error, el receptor rechaza a quien no listó, y el resultado es un conjunto de
pares y no una permutación. La implementación completa, que deja elegir el orden (cola, pila o al
azar), está en [`codigo/ej12_gale_shapley.py`](codigo/ej12_gale_shapley.py).

![Una instancia con 4 proponentes de listas incompletas y 3 receptores con listas completas. El resultado empareja a1 con b2, a2 con b1 y a4 con b3; a3 queda solo.](codigo/figuras/ej12_ejemplo.svg)

## Invariantes

Los tres se ven leyendo el código.

1. **Un receptor, una vez emparejado, sigue emparejado, y su pareja solo mejora.** Solo cambia de
   pareja por alguien que prefiere.
2. **Un proponente propone en el orden de su lista**, así que sus parejas solo empeoran, y si
   termina solo es porque le propuso a toda su lista.
3. **Todo par del emparejamiento es aceptable.** Un proponente solo le propone a receptores de su
   lista, y un receptor solo acepta a proponentes de la suya.

## Terminación: el potencial adaptado

Sea $\Phi$ la cantidad de pares $(a, b)$ con $b \in L_a$ tales que $a$ todavía no le propuso a $b$.
Al empezar, $\Phi = L = \sum_a |L_a|$. Cada propuesta lo baja en 1, porque `siguiente[a]` solo avanza.
Así que hay **a lo sumo $L$ propuestas**, que es a lo sumo $p \cdot r$, y puede ser mucho menos.

Pero ahora hay vueltas del ciclo sin propuesta: las de un proponente que descubre que agotó su
lista. Para contar todas las vueltas se usa

$$
\Psi = \Phi + |\text{libres}|.
$$

- **Vuelta sin propuesta:** el proponente sale de la cola y no vuelve. $\Phi$ queda igual y
  $|\text{libres}|$ baja 1.
- **Vuelta con propuesta:** $\Phi$ baja 1. El proponente sale de la cola, y vuelve a entrar él, o
  la pareja anterior del receptor, o nadie. $|\text{libres}|$ baja 1 o queda igual.

En los dos casos $\Psi$ baja al menos 1, y $\Psi \ge 0$. Al empezar, $\Psi = L + p$. Por tanto **el
ciclo da a lo sumo $L + p$ vueltas**, y el algoritmo cuesta $O(L + p + r)$ contando la preparación
de los rangos (con listas incompletas de receptores, $O(L + \sum_b |L_b| + p + r)$).

El argumento del caso completo que garantizaba "termina con un emparejamiento perfecto" ya no
vale, y no tiene que valer: un proponente puede agotar su lista, y entonces queda solo.

## Estabilidad

> **Teorema.** Para cualquier orden de ejecución, el emparejamiento $M$ que devuelve el algoritmo adaptado es estable.

*Demostración.* La condición (1) es el invariante 3. Para la (2), supongamos que $(a, b)$ es una
pareja bloqueante: es aceptable, no está en $M$, $a$ está solo o prefiere $b$ a $M(a)$, y $b$ está
solo o prefiere $a$ a $M(b)$.

**Primero: $a$ le propuso a $b$.** Hay dos casos.

- Si $a$ está emparejado y prefiere $b$ a $M(a)$, entonces $b$ está antes que $M(a)$ en $L_a$, y
  como $a$ propone en orden (invariante 2), le propuso a $b$ antes que a $M(a)$.
- Si $a$ está solo, por el invariante 2 le propuso a toda su lista, y $b \in L_a$.

**Segundo: $b$ terminó con alguien que prefiere a $a$.** Cuando $a$ le propuso, como $a$ está en la
lista de $b$, $b$ lo aceptó o lo rechazó por alguien que prefería. Como $(a, b) \notin M$, en algún
momento $b$ dejó a $a$ o lo rechazó, siempre por alguien que prefería. Desde entonces $b$ está
emparejado y su pareja solo mejora (invariante 1). Así que al final $b$ no está solo y prefiere
$M(b)$ a $a$.

Esto contradice que $b$ esté solo o prefiera $a$ a $M(b)$. $\square$

**Corolario.** Toda instancia con listas incompletas tiene un emparejamiento estable, y el
algoritmo lo encuentra en $O(L + p + r)$.

La diferencia con el caso completo es el caso "$a$ está solo". Ahí la demostración usa que estar
solo significa haber agotado la lista, que es exactamente lo que hace el código. **Si un
proponente pudiera quedarse solo sin haberle propuesto a toda su lista, el teorema fallaría.**

## Dos propiedades que se conservan

El script las comprueba en todas sus instancias, comparando con **todos** los emparejamientos
estables calculados por fuerza bruta. Son resultados conocidos que no demostramos aquí.

- **Óptimo para los proponentes:** cada proponente obtiene la mejor pareja que tiene en algún
  emparejamiento estable, o queda solo solo si queda solo en todos.
- **Los mismos agentes están emparejados en todos los estables** (el "teorema de los hospitales
  rurales", Roth 1986). En particular, un proponente que queda solo con el algoritmo queda solo en
  todo emparejamiento estable: no es culpa del orden de ejecución.

## El error plantado: la adaptación perezosa

Parece natural reducir al caso conocido: completar cada lista agregando al final los receptores
no listados, correr el Gale-Shapley clásico y después **borrar** las parejas inaceptables. No es
correcto. El contraejemplo más chico, encontrado probando todas las instancias por tamaño
creciente, tiene 2 proponentes y 1 receptor:

- $a_1$ no lista a nadie; $a_2$ lista a $b_1$;
- $b_1$ prefiere $a_1$ a $a_2$.

![A la izquierda, con las listas completadas, el algoritmo clásico empareja a1 con b1. A la derecha, al borrar ese par inaceptable, a2 y b1 quedan solos y forman una pareja bloqueante.](codigo/figuras/ej12_perezosa.svg)

Con las listas completadas, $a_1$ le propone a $b_1$ y $b_1$, que lo prefiere, se queda con él.
Al borrar ese par, $a_2$ y $b_1$ quedan solos, $a_2$ listó a $b_1$ y $b_1$ acepta a $a_2$: son una
pareja bloqueante. El algoritmo adaptado nunca le hace proponer a $a_1$, y $b_1$ termina con $a_2$.

**Dónde falla la demostración.** Borrar un par libera a un receptor, y eso rompe el invariante 1:
"un receptor emparejado sigue emparejado". La demostración de estabilidad depende de ese
invariante en el paso "desde entonces $b$ está emparejado". Con 4000 instancias al azar de
$4 \times 4$ (proponentes con listas al azar, receptores completos), la adaptación perezosa da un
emparejamiento inestable en el 26,5 % de los casos.

## Casos de prueba

[`codigo/ej12_gale_shapley.py`](codigo/ej12_gale_shapley.py) comprueba con `assert`, en 3000
instancias de hasta $6 \times 6$, con receptores de lista completa o incompleta y listas de
proponentes de densidad 0,2 a 1, y con los tres órdenes de ejecución:

1. **Estabilidad:** el resultado no tiene parejas bloqueantes ni pares inaceptables, según la
   definición adaptada.
2. **El potencial:** el número de propuestas es a lo sumo $L$.
3. **Óptimo para los proponentes**, comparando con todos los estables (fuerza bruta).
4. **Existencia y mismos agentes emparejados:** toda instancia tiene al menos un estable, y todos
   emparejan a los mismos proponentes y receptores.
5. **La adaptación perezosa:** el contraejemplo mínimo y su tasa de fallos.

Salida del script:

```
Instancia de ejemplo (receptores con listas completas)
  a1: b1 > b2
  a2: b1
  a3: b2 > b3
  a4: b3
  b1: a2 > a1 > a3 > a4
  b2: a1 > a3 > a2 > a4
  b3: a4 > a3 > a1 > a2
  resultado: [('a1', 'b2'), ('a2', 'b1'), ('a4', 'b3')], solos: ['a3']; 6 propuestas (cota L = 6)

adaptación perezosa (completar, correr el clásico, borrar): inestable en el 26.5% de 4000 instancias de 4 x 4
contraejemplo mínimo:
  a1: (nadie)
  a2: b1
  b1: a1 > a2
  perezosa: []; bloqueantes: [('a2', 'b1')]
  adaptada:  [('a2', 'b1')]; bloqueantes: []
```

En el ejemplo, $a_3$ queda solo: le propuso a $b_2$, que prefiere a $a_1$, y a $b_3$, que prefiere
a $a_4$, y no listó a $b_1$. No es una pareja bloqueante con nadie.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej12_gale_shapley.py
python3 codigo/ej12_figuras.py
```

## Conclusión

- **Algoritmo:** cada proponente recorre solo su lista y, si la agota, se queda solo. Los
  receptores rechazan a quien no listaron.
- **Pareja bloqueante adaptada:** un par aceptable en el que cada uno está solo o prefiere al otro.
  Además, nadie puede estar con alguien que no listó.
- **Potencial:** pares listados todavía no propuestos, $L$ en lugar de $n^2$. Sumándole los libres
  en la cola, baja al menos 1 por vuelta: a lo sumo $L + p$ vueltas.
- **Estable:** sí. La demostración del caso completo sirve con un caso más: un proponente solo
  agotó su lista, así que le propuso a todos los receptores que listó.
- **Lo que no funciona:** completar las listas, correr el clásico y borrar lo inaceptable. Borrar
  libera receptores y rompe el invariante en el que se apoya la demostración.
