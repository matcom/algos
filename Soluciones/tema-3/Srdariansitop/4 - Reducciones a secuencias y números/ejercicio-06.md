# Pregunta 6: 

PARTICIÓN pregunta si unos enteros positivos se pueden repartir en dos grupos de igual suma. Demuestra que es NP-completo con una reducción desde suma de subconjuntos que agrega un número. Después, EMPAQUETAMIENTO (versión de decisión) pregunta si unos objetos de tamaños $s_1, \dots, s_m$ caben en $q$ cajas de capacidad $C$. Demuestra que es NP-completo desde partición.

---

**Notación.** Una instancia de SUMA-DE-SUBCONJUNTOS es una lista de enteros positivos $a_1, \dots, a_r$ y una meta $T \ge 0$, con $S = \sum_i a_i$. PARTICIÓN recibe enteros positivos y pregunta si se pueden repartir en dos grupos de igual suma. Los dos problemas están en NP: el certificado es el subconjunto, o uno de los dos grupos, y se comprueba sumando.

## PARTICIÓN es NP-completo

**La reducción.** Dada $(a_1, \dots, a_r; T)$:

1. Si $T > S$, la respuesta es "no", y se devuelve una instancia "no" fija de partición, $\{1, 2\}$, que suma 3, un número impar.
2. Si $S = 2T$, se devuelven los mismos números: un subconjunto suma $T = S/2$ si y solo si hay partición.
3. Si no, se agrega **un** número, $x = |S - 2T| > 0$.

El cálculo es lineal en el tamaño de la entrada, y $x \le S$ tiene a lo sumo los bits de $S$.

**Teorema 1.** Hay $A \subseteq \{1, \dots, r\}$ con $\sum_{i \in A} a_i = T$ si y solo si $a_1, \dots, a_r, x$ tiene una partición.

*Demostración.* Hay dos casos, según el signo de $S - 2T$. Una partición de números que suman $S + x$ tiene dos grupos de suma $(S + x)/2$.

*Caso $x = S - 2T$ (es decir, $T < S/2$).* La suma total es $2S - 2T$, y cada grupo debe sumar $S - T$.

- (⇒) Si $A$ suma $T$, el grupo $A \cup \{x\}$ suma $T + S - 2T = S - T$, y el resto suma $S - T$.
- (⇐) En una partición, el grupo que contiene a $x$ suma $S - T$, así que sus otros números, todos originales, suman $S - T - x = T$.

*Caso $x = 2T - S$ (es decir, $S/2 < T \le S$).* La suma total es $2T$, y cada grupo debe sumar $T$.

- (⇒) Si $A$ suma $T$, su complemento suma $S - T$, y con $x$ llega a $S - T + 2T - S = T$. Los grupos son $A$ y $\bar A \cup \{x\}$.
- (⇐) El grupo que **no** contiene a $x$ tiene solo números originales y suma $T$. $\blacksquare$

Como SUMA-DE-SUBCONJUNTOS es NP-completo (teorema 5), PARTICIÓN también lo es.

**Ejemplo.** Números $3, 5, 7, 8, 9$, con $T = 12$ y $S = 32$. Se agrega $x = 32 - 24 = 8$. El subconjunto $\{3, 9\}$ suma 12, y da los grupos $\{3, 9, 8\}$ y $\{5, 7, 8\}$, de suma 20 cada uno. Con $T = 26 > S/2$ se agrega $x = 52 - 32 = 20$. Ningún subconjunto suma 26, y la instancia de partición, que suma 52, tampoco tiene partición.

## EMPAQUETAMIENTO es NP-completo

EMPAQUETAMIENTO recibe tamaños $s_1, \dots, s_m$, un número de cajas $q$ y una capacidad $C$, y pregunta si los objetos se pueden repartir en $q$ cajas sin que ninguna pase de $C$. Está en NP: el certificado dice en qué caja va cada objeto, y se comprueban las $q$ cargas.

**La reducción.** Dados $a_1, \dots, a_r$ con suma $S$:

- si $S$ es impar, no hay partición, y se devuelve la instancia "no" fija con un objeto de tamaño 2, una caja y capacidad 1;
- si $S$ es par, se devuelven los tamaños $s_i = a_i$, $q = 2$ cajas y capacidad $C = S/2$.

**Teorema 2.** Con $S$ par, los $a_i$ tienen una partición si y solo si caben en 2 cajas de capacidad $S/2$.

*Demostración.*

- (⇒) Cada grupo de la partición suma $S/2$ y va en una caja.
- (⇐) Las dos cajas tienen cargas $c_1, c_2 \le S/2$ con $c_1 + c_2 = S$, así que $c_1 = c_2 = S/2$, y el contenido de las cajas es una partición. $\blacksquare$

Así que EMPAQUETAMIENTO es NP-completo, ya con solo dos cajas.

**Comprobación.**

- *SUMA → PARTICIÓN.* Se probaron 400 instancias al azar, con 215 "sí" y 185 "no", que cubren los cuatro casos: $T > S$ (62), $S = 2T$ (9), $x = S - 2T$ (159) y $x = 2T - S$ (170). En todas, la respuesta coincide con la fuerza bruta.
- *PARTICIÓN → EMPAQUETAMIENTO.* Se probaron 300 instancias, con 79 "sí" y 221 "no". En todas, la respuesta coincide.

**Conclusión.** Agregar $x = |S - 2T|$ convierte "un subconjunto suma $T$" en "hay dos grupos de igual suma": el grupo que lleva a $x$, o el que no lo lleva, tiene que ser el subconjunto buscado. Dos cajas de capacidad $S/2$ obligan a llenarlas exactamente, así que empaquetar es partir. Las dos reducciones son lineales, y PARTICIÓN y EMPAQUETAMIENTO son NP-completos.

## Código

`extra 06/generate.py` implementa las dos reducciones con sus casos borde y las compara con fuerza bruta en instancias al azar. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_particion.png` (PARTICIÓN es NP-completo).** El ejemplo: el subconjunto $\{3, 9\}$ en azul junto con $x = 8$, frente al resto, y cada grupo suma 20.

**`fig2_comprobacion.png` (EMPAQUETAMIENTO es NP-completo).** Las instancias de las dos reducciones, "sí" y "no", con 0 fallos.
