# Ejercicio 12 — Gale-Shapley con listas incompletas

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★★ · usa la conferencia 3*

## Enunciado

(Leído de la imagen de la página 4 del PDF, para no equivocar ningún símbolo.)

> Gale-Shapley con listas incompletas: cada proponente lista solo a algunos receptores, y prefiere quedarse solo antes que con uno que no listó. Adapta el algoritmo, su potencial y la definición de pareja bloqueante. ¿Sigue siendo estable el resultado? Demuéstralo. (C3)

## Respuesta

**Sí, el resultado sigue siendo estable**, siempre que la definición de estabilidad se adapte como se indica abajo. Lo que cambia y lo que no:

| | listas completas (conferencia 3) | listas incompletas (este ejercicio) |
|---|---|---|
| emparejamiento | perfecto: $n$ parejas | parcial: cada agente tiene a lo sumo una pareja, y puede quedar **solo** |
| pareja aceptable | todas | $(a,b)$ con $b$ en la lista de $a$ **y** $a$ en la lista de $b$ |
| pareja bloqueante $(a,b)$ | no emparejados; $a$ prefiere $b$ a su pareja; $b$ prefiere $a$ a la suya | $(a,b)$ **aceptable**; no emparejados; $a$ prefiere $b$ a su situación (**estar solo es peor que cualquier pareja aceptable**); $b$ prefiere $a$ a su situación |
| estable | sin parejas bloqueantes | **individualmente racional** (toda pareja de $M$ es aceptable) **y** sin parejas bloqueantes |
| algoritmo | mientras haya un proponente libre, propone | mientras haya un proponente libre **al que le queden receptores por proponer**, propone; el receptor rechaza a quien no lista; quien agota su lista queda solo |
| potencial $\Phi$ | pares $(a,b)$ sin proponer: empieza en $n^2$ | pares $(a,b)$ con $b$ en la lista de $a$ sin proponer: empieza en $\ell=\sum_a\lvert L_a\rvert$ |
| terminación | $\le n^2$ propuestas | $\le \ell$ propuestas |
| ¿termina con perfecto? | sí (argumento de la sección 7 de la conferencia 3) | **no**: puede quedar gente sola, y eso no es un error |

La demostración de estabilidad es la de la conferencia 3 (por contradicción, usando que la pareja de un receptor solo mejora) con **un caso nuevo**: el proponente que termina solo. Además se conservan la optimalidad para quien propone y la independencia del orden de ejecución, y se obtiene una consecuencia nueva: un proponente queda solo **si y solo si** no tiene ninguna pareja válida.

Todo está comprobado con código: 40 pruebas, 5 mutantes del algoritmo que las pruebas detectan, y 1 instancia trabajada a mano (sección 3).

---

## 0. Modelo y notación

- $n$ proponentes y $m$ receptores ($m$ puede ser distinto de $n$; el enunciado usa $n=m$).
- Cada proponente $a$ tiene una lista estricta $L_a$ de receptores, de mejor a peor, que **no** tiene que incluirlos a todos. Cada receptor $b$ tiene una lista estricta $L_b$ de proponentes.
- El enunciado dice que **los proponentes** listan solo a algunos receptores. Los receptores conservan sus listas completas (como en la conferencia). Resuelvo el caso **general** en que *las dos partes* pueden tener listas incompletas, porque cuesta lo mismo y contiene al del enunciado como caso particular (receptores completos).
- Un par $(a,b)$ es **aceptable** si $b\in L_a$ y $a\in L_b$. Con receptores completos, $(a,b)$ es aceptable exactamente cuando $a$ lista a $b$.
- Un **emparejamiento** $M$ es un conjunto de pares donde cada agente aparece a lo sumo una vez. Escribo $M(a)=b$ si $a$ está con $b$ y $M(a)=\bot$ si $a$ queda solo; igual para receptores.
- Convención de preferencias: **estar solo es peor que cualquier pareja aceptable.** Es la traducción literal de "prefiere quedarse solo antes que con uno que no listó": quedarse solo es mejor que lo no listado, y peor que lo listado.
- $\ell=\sum_a\lvert L_a\rvert$ es la suma de los largos de las listas de los proponentes. Es una parte del tamaño de la entrada.

---

## 1. Las definiciones adaptadas

**Definición (racionalidad individual).** $M$ es *individualmente racional* si toda pareja $(a,M(a))$ es aceptable: $M(a)\in L_a$ y $a\in L_{M(a)}$. Es la cláusula "prefiere quedarse solo antes que con uno que no listó", escrita para los dos lados.

**Definición (pareja bloqueante).** $(a,b)$ *bloquea* a $M$ si se cumplen las cuatro condiciones:

1. $(a,b)$ es aceptable;
2. $M(a)\neq b$;
3. $a$ prefiere a $b$ a su situación en $M$: $M(a)=\bot$, o $b$ está antes que $M(a)$ en $L_a$;
4. $b$ prefiere a $a$ a su situación en $M$: $M(b)=\bot$, o $a$ está antes que $M(b)$ en $L_b$.

**Definición (estable).** $M$ es *estable* si es individualmente racional y no tiene parejas bloqueantes.

(Implementación: `pares_bloqueantes`, `es_individualmente_racional` y `es_estable` en `ej12_gale_shapley.py`; el comentario de cada cláusula está al lado de la línea que la comprueba.)

### 1.1 Por qué hacen falta las cuatro cláusulas

Cada cláusula está para evitar un problema concreto, y hay una prueba que lo demuestra.

| se omite… | qué se rompe | caso mínimo |
|---|---|---|
| "estar solo es peor que cualquier pareja aceptable" (cláusulas 3 y 4 con $\bot$) | el emparejamiento **vacío** siempre es estable | $a_0$ lista a $b_0$ y $b_0$ lista a $a_0$; $M=\emptyset$. Sin la cláusula, nadie bloquea. Con ella, $(a_0,b_0)$ bloquea |
| racionalidad individual | se puede emparejar a alguien con quien no se lista | $a_0$ no lista a nadie, $b_0$ lista a $a_0$; $M=\{(a_0,b_0)\}$ no tiene parejas bloqueantes, pero $a_0$ prefiere estar solo |
| aceptabilidad (cláusula 1) | un par que no se acepta mutuamente "bloquea" y no hay forma de evitarlo | $a_0$ lista a $b_0$ pero $b_0$ no lista a $a_0$; dejarlos solos es lo único razonable |

Las pruebas `test_definicion_ingenua_que_ignora_solos_declara_estable_al_vacio` y `test_definicion_sin_racionalidad_permite_emparejar_a_quien_no_se_lista` implementan las dos primeras definiciones **mal adaptadas** (`pares_bloqueantes_ignorando_solos`, `es_estable_sin_racionalidad`) y comprueban que fallan: en 200 instancias al azar de $5\times5$, la primera declara estable al emparejamiento vacío en el 100 % de los casos (más de 150 de las 200 veces el vacío tenía en realidad alguna pareja bloqueante). Es el mismo tipo de lección de las conferencias 2 a 5: la definición que *parece* correcta pasa los casos fáciles y falla en uno específico.

---

## 2. El algoritmo adaptado

```
Entrada: listas L_a (proponentes) y L_b (receptores), de cualquier largo.
siguiente[a] = 0 para todo a;  pareja[b] = ⊥ para todo b
cola = { a : L_a no vacía }                  # proponentes libres con algo por proponer

mientras cola no esté vacía:
    a = algún elemento de cola, que se quita           # no determinista
    b = L_a[ siguiente[a] ];  siguiente[a] += 1        # el mejor al que aún no propuso
    si a ∉ L_b:                  rechazado = a         # a es inaceptable para b
    sino si pareja[b] = ⊥:       pareja[b] = a;  rechazado = ⊥
    sino si b prefiere a a pareja[b]:
                                 rechazado = pareja[b];  pareja[b] = a
    sino:                        rechazado = a
    si rechazado ≠ ⊥ y siguiente[rechazado] < |L_rechazado|:
        cola += rechazado                              # le quedan receptores: sigue libre
    # si no le quedan, queda solo para siempre y no vuelve a la cola
devolver M = { (pareja[b], b) }
```

Los **tres cambios** respecto del programa de la conferencia 3:

1. La cola inicial solo tiene a los proponentes con lista **no vacía** (los de lista vacía nacen solteros).
2. El receptor **rechaza** a quien no está en su lista (con receptores completos este caso nunca ocurre).
3. Un proponente rechazado **solo vuelve a la cola si le quedan receptores por proponer**; si no, se queda solo para siempre. En la versión completa esto no hacía falta porque se demostraba que nadie se quedaba sin receptores.

Con listas completas el programa hace exactamente lo mismo que el del PDF: una prueba (`test_con_listas_completas_reproduce_el_programa_del_pdf`) compara los dos en 300 instancias al azar con las cuatro estrategias de orden y coinciden en el emparejamiento **y en el número de propuestas**. Otra reproduce las dos instancias que trae el PDF: la de $4\times4$ (resultado $a_1b_4,\ a_2b_1,\ a_3b_2,\ a_4b_3$ en 8 propuestas) y la de $3\times3$ con tres emparejamientos estables.

La implementación guarda el rango de cada receptor en un diccionario (`rango[b][a]` ausente significa "$a$ no está en la lista de $b$"), de modo que comparar dos pretendientes es $O(1)$ como en la conferencia.

### 2.1 Una instancia a mano

Cinco proponentes y cuatro receptores. Los receptores tienen listas completas; los proponentes, no:

![La instancia del ejemplo](ej12_fig1_instancia.png)

*Figura 1. Gris: pares que algún proponente lista (el número es su lugar en la lista de ese proponente). Azul: el emparejamiento que devuelve el algoritmo. Rojo: quien queda solo.*

Con la estrategia de cola, la ejecución completa (la salida de `python3 ej12_gale_shapley.py`):

| paso | proponente | receptor | tenía | pasa a tener | qué ocurre | $\Phi$ |
|---|---|---|---|---|---|---|
| — | | | | | | 9 |
| 1 | $a_1$ | $b_1$ | — | $a_1$ | $b_1$ libre: acepta | 8 |
| 2 | $a_2$ | $b_1$ | $a_1$ | $a_2$ | $b_1$ prefiere $a_2$; $a_1$ queda libre | 7 |
| 3 | $a_3$ | $b_1$ | $a_2$ | $a_2$ | $b_1$ prefiere $a_2$: rechaza a $a_3$, **cuya lista (solo $b_1$) se agotó: queda solo** | 6 |
| 4 | $a_4$ | $b_3$ | — | $a_4$ | acepta | 5 |
| 5 | $a_5$ | $b_3$ | $a_4$ | $a_4$ | $b_3$ prefiere $a_4$: rechaza a $a_5$, **que queda solo** | 4 |
| 6 | $a_1$ | $b_2$ | — | $a_1$ | $b_2$ libre: acepta | 3 |

Resultado: $a_1b_2,\ a_2b_1,\ a_4b_3$; **$a_3$ y $a_5$ quedan solos, y $b_4$ queda sola.** Son 6 propuestas, de un máximo de $\ell=9$.

**Comprobación de estabilidad a mano**, pareja por pareja:

- $a_3$ solo: lista a $b_1$, que tiene a $a_2\succ a_3$. No bloquea.
- $a_5$ solo: lista a $b_3$, que tiene a $a_4\succ a_5$. No bloquea.
- $b_4$ sola: solo $a_4$ la lista, pero $a_4$ prefiere a $b_3$ (su primera opción). No bloquea.
- $a_1$ con $b_2$ (su segunda opción): prefiere $b_1$, pero $b_1$ tiene a $a_2\succ a_1$. No bloquea.
- $a_2$ y $a_4$ están con su primera opción.

Es estable, y la fuerza bruta confirma que es el **único** emparejamiento estable de la instancia (`todos_estables` devuelve exactamente uno).

---

## 3. Terminación: el potencial adaptado

**Potencial.** $\Phi$ = el número de pares $(a,b)$ con $b\in L_a$ a los que $a$ todavía **no** les propuso:
$$\Phi=\sum_a\big(\lvert L_a\rvert-\texttt{siguiente}[a]\big),\qquad \Phi_{\text{inicial}}=\ell .$$

(En la conferencia $\Phi$ contaba *todos* los pares $(a,b)$ sin proponer, y empezaba en $n^2$; ahora cuenta solo los que están en la lista de $a$, y $\ell\le nm$.)

**Invariante $Q$ (la cola).** En todo momento, un proponente está en **exactamente uno** de tres estados: *comprometido* (es `pareja[b]` para algún $b$), *libre con receptores pendientes* (está en la cola), o *solo para siempre* (su lista se agotó). Se demuestra por inducción sobre las vueltas: al inicio los de lista no vacía están en la cola y los de lista vacía están solos; en cada vuelta el proponente $a$ sale de la cola, y al terminar la vuelta $a$ está comprometido, o fue rechazado (y entonces vuelve a la cola o queda solo, según le queden receptores), y el único otro proponente cuyo estado puede cambiar es el que $b$ rechaza al cambiar de pareja, con la misma regla.

**Teorema 1 (terminación).** El algoritmo termina, después de a lo sumo $\ell$ vueltas.

*Demostración.* Cada vuelta elimina de la cola a un proponente $a$ con $\texttt{siguiente}[a]<\lvert L_a\rvert$ (por $Q$, está en la cola solo si le quedan receptores), le hace una propuesta y avanza $\texttt{siguiente}[a]$ en exactamente $1$. Por tanto $\Phi$ **baja exactamente $1$ por vuelta**. Como $\Phi\ge0$ siempre (porque $\texttt{siguiente}[a]\le\lvert L_a\rvert$), no puede haber más de $\Phi_{\text{inicial}}=\ell$ vueltas. $\square$

**Lo que ya no hace falta, y lo que se agrega.**

- En la conferencia, el potencial terminaba el trabajo a medias: había que demostrar, aparte, que *ningún proponente se queda sin receptores* (el argumento de "los $n$ receptores comprometidos"). **Ese resultado ahora es falso**, y no hace falta: quien agota su lista queda solo, y está bien.
- En su lugar, la terminación deja una **postcondición** que se usa en la sección 5: al terminar, *todo proponente que queda solo le propuso a todos los receptores de su lista*. Es inmediata: un proponente sale de la cola para siempre solo cuando $\texttt{siguiente}[a]=\lvert L_a\rvert$.
- La cota baja de $n^2$ a $\ell$, que es del orden del **tamaño de la entrada**. Con las estructuras de la conferencia (un `siguiente[a]` por proponente y los rangos de cada receptor), el tiempo es $O(\ell+\sum_b\lvert L_b\rvert)$: **lineal en el tamaño de la entrada**, que es lo que dice la conferencia que pasa con las listas completas ($n^2$ es entonces el tamaño de la entrada).

![El potencial baja 1 por vuelta; las propuestas no pasan de ℓ](ej12_fig2_potencial.png)

*Figura 2. Izquierda: $\Phi$ en una ejecución real (40 × 40, $p=0{,}3$): empieza en $\ell=465$, baja una unidad por vuelta durante 137 vueltas y termina en $328\ge0$ (las listas de quienes ya tenían pareja no se recorren enteras). Derecha: propuestas contra $\ell$ en 300 instancias al azar y en la familia de listas idénticas: siempre por debajo de la diagonal.*

**Comprobado con el programa.** El modo `vigilar=True` recalcula $\Phi$ desde el estado en cada vuelta (con un `assert` de que baja exactamente $1$ y no es negativo) y comprueba los invariantes de la sección siguiente. Se corrió sobre 800 instancias × 4 estrategias de orden (3 200 ejecuciones); además, `test_baja_exactamente_uno_por_vuelta` verifica en 300 instancias que el historial de $\Phi$ es $\ell,\ell-1,\dots,\ell-k$ con $k$ las propuestas, y `test_propuestas_a_lo_sumo_la_suma_de_las_listas` que $k\le\ell$ en 600 instancias × 4 órdenes.

---

## 4. Invariantes

Tres hechos de una línea, como en la conferencia (leer el código). Los dos primeros son los de allí; el tercero es nuevo.

- **(I1) Los receptores solo mejoran.** Una vez que un receptor $b$ tiene pareja, nunca vuelve a estar libre, y su pareja solo cambia por otra que $b$ prefiere. *Prueba:* `pareja[b]` solo se modifica en la rama "$b$ prefiere a $a$ a su pareja actual", y se reemplaza por $a$; nunca se pone en $\bot$.
- **(I2) Los proponentes solo empeoran.** Cada proponente propone en orden estrictamente decreciente de preferencia, sin repetir. *Prueba:* `siguiente[a]` solo crece, de uno en uno.
- **(I3) Toda pareja que se forma es aceptable.** *Prueba:* $a$ solo le propone a receptores de $L_a$ (por cómo se elige $b$), y $b$ solo acepta a quien está en $L_b$ (primera rama del `si`).

---

## 5. Estabilidad

**Teorema 2.** El emparejamiento $M$ que devuelve el algoritmo es estable, para cualquier orden de ejecución.

*Demostración.* Hay que ver tres cosas.

**(a) $M$ es un emparejamiento.** Cada receptor tiene un solo `pareja[b]`, así que aparece una vez. Cada proponente aparece a lo sumo una vez por el invariante $Q$: está en exactamente uno de los tres estados, y solo el estado "comprometido" lo pone en `pareja`.

**(b) $M$ es individualmente racional.** Por (I3), cada pareja de $M$ es aceptable.

**(c) $M$ no tiene parejas bloqueantes.** Por contradicción. Supongamos que $(a,b)$ bloquea a $M$. Por las cláusulas 1 y 2: $b\in L_a$, $a\in L_b$ y $M(a)\neq b$. Mostramos que **$a$ le propuso a $b$ en algún momento**:

- *Caso 1: $M(a)=b'$ y $a$ prefiere $b$ a $b'$* (cláusula 3). Como $a$ propone en orden decreciente (I2) y terminó comprometido con $b'$, le propuso a $b$ **antes** que a $b'$.
- *Caso 2: $M(a)=\bot$* (cláusula 3). Por la postcondición de la sección 3, $a$ le propuso a **todos** los receptores de su lista, en particular a $b$. **(Este es el caso nuevo.)**

En ambos casos $a$ le propuso a $b$, y como $a\in L_b$, $b$ no lo rechazó por inaceptable. Entonces $b$ lo aceptó, o lo rechazó en el momento por tener una pareja mejor; pero $M(a)\ne b$, así que $a$ no terminó con $b$, y por tanto en algún momento (en esa propuesta o más tarde) $b$ rechazó a $a$ a cambio de alguien que prefiere. Desde ese instante, $b$ tiene pareja, y por (I1) su pareja solo mejora, así que **$M(b)\neq\bot$ y $b$ prefiere a $M(b)$ a $a$**. Eso contradice la cláusula 4. $\square$

![La demostración en un dibujo](ej12_fig4_demostracion.png)

*Figura 4. La demostración de (c). En los dos casos, $a$ le propuso a $b$ y $b$ lo rechazó; por (I1) la pareja final de $b$ es mejor que $a$, así que $(a,b)$ no puede bloquear.*

**Corolario (existencia).** Toda instancia con listas estrictas, completas o no, tiene al menos un emparejamiento estable. Como en la conferencia, el algoritmo es la demostración (constructiva).

**Qué parte de la demostración original usa listas completas, y qué la reemplaza.** La demostración de la conferencia (sección 8) no usaba nunca que las listas fueran completas, salvo en un punto: asumía implícitamente que $a$ siempre termina comprometido. El único paso que hay que agregar es el caso 2, que se apoya en la postcondición. Todo lo demás (por contradicción, I1, I2) se transporta sin cambios.

### 5.1 Comprobación con el programa

Todas con el verificador por fuerza bruta (`es_estable`, que prueba **todos** los pares), implementado sin mirar al algoritmo:

- `test_2000_instancias_aleatorias_todos_los_ordenes`: 2 000 instancias × 4 estrategias de orden = **8 000 ejecuciones**, con $n,m\le9$, densidades de $0$ a $1$, y receptores completos o no: en todas el resultado es un emparejamiento válido, individualmente racional y **sin una sola pareja bloqueante**.
- `test_solo_el_caso_del_enunciado_receptores_completos`: 800 instancias en las que solo los proponentes tienen listas incompletas (el caso literal del enunciado).
- `test_el_resultado_esta_entre_los_estables_que_enumera_la_fuerza_bruta`: la salida pertenece a la lista que da la enumeración completa de emparejamientos aceptables.
- `test_siempre_existe_un_estable` y `test_el_resultado_no_depende_del_orden`: el corolario, y que las cuatro estrategias (cola, pila, y dos semillas al azar) dan el mismo emparejamiento en 500 instancias.
- `test_el_emparejamiento_vacio_casi_nunca_es_estable`: en 400 instancias, el vacío es estable exactamente cuando **no existe ninguna pareja aceptable**.
- `test_postcondicion_quien_queda_solo_agoto_su_lista`: en 500 instancias, todo proponente que queda solo tiene, para cada receptor aceptable de su lista, a ese receptor comprometido con alguien que prefiere.

### 5.2 ¿Las pruebas atrapan algo?

Pasaron todas a la primera, y eso por sí solo no prueba nada (conferencia 2). Para saber si las pruebas muerden, **rompí el algoritmo a propósito de cinco maneras** y corrí las 40 pruebas sobre cada variante:

| mutante | resultado |
|---|---|
| el receptor acepta a quien no lista | falla: 2 fallos y 9 errores |
| el receptor prefiere al **peor** | falla: 14 fallos |
| el receptor nunca cambia de pareja | falla: 13 fallos |
| el rechazado vuelve a la cola aunque haya agotado su lista | falla: 15 errores |
| el proponente propone en orden **inverso** | falla: 13 fallos |

Las cinco variantes son detectadas.

---

## 6. Qué se pierde y qué se conserva

### 6.1 Se pierde: el emparejamiento perfecto

Con listas completas siempre hay $n$ parejas. Ahora no. El caso mínimo: dos proponentes que listan solo a $b_0$, que prefiere a $a_1$:

```
pref_a = [[0], [0]]      pref_b = [[1, 0]]      →   M = [None, 0]   (a₀ solo, a₁ con b₀)
```

Ningún emparejamiento tiene dos parejas (hay un solo receptor), y el que devuelve el algoritmo es estable. **Un "emparejamiento estable y perfecto" puede no existir, y exigirlo sería pedir algo imposible.**

### 6.2 Se conserva: optimalidad para el que propone

**Definición.** $b$ es *pareja válida* de $a$ si existe un emparejamiento estable en el que están juntos. Si $a$ tiene alguna, $b^*(a)$ es la que más prefiere.

**Teorema 3.** En toda ejecución, cada proponente $a$ que tiene alguna pareja válida termina con $b^*(a)$. Cada proponente sin parejas válidas termina solo.

*Demostración.* Como en la sección 9 de la conferencia 3, por el primer fallo. Veamos que **ningún proponente es rechazado nunca por una pareja válida.** Supongamos que sí, y tomemos el **primer** rechazo de ese tipo en el tiempo: $b$ rechaza a $a$, y $b$ es pareja válida de $a$ por un estable $M'$. Hay dos formas de que $b$ rechace a $a$:

- *$a\notin L_b$.* Entonces $(a,b)$ no es aceptable y no puede estar en un emparejamiento individualmente racional $M'$: $b$ no es pareja válida. Imposible.
- *$b$ prefiere a otro $a'$* (por llegada de $a'$, o porque ya lo tenía). Todos los receptores que $a'$ prefiere a $b$ lo rechazaron **antes** (propone en orden, I2), y por ser éste el primer rechazo por una pareja válida, ninguno de ellos es pareja válida de $a'$. En $M'$, $a'$ está con una pareja válida suya o solo; esa pareja no es $b$ (porque $M'(a)=b$) ni está antes que $b$ en $L_{a'}$. Así que **$a'$ prefiere a $b$ a su situación en $M'$** (aunque esté solo). Y $b$ prefiere a $a'$ a $a=M'(b)$. Además $(a',b)$ es aceptable. Luego $(a',b)$ **bloquea a $M'$**, que era estable. Contradicción.

Entonces, si $a$ tiene parejas válidas, nunca es rechazado por $b^*(a)$; propone en orden decreciente, así que llega a $b^*(a)$ y se queda con él (ninguna otra cosa lo puede soltar, porque soltarlo es un rechazo). No termina con alguien mejor que $b^*(a)$, porque $M$ es estable (teorema 2) y eso lo haría pareja válida mejor. Si $a$ no tiene parejas válidas, no puede terminar comprometido: la pareja de un estable es válida por definición. $\square$

**Consecuencia nueva.** *Un proponente queda solo en Gale-Shapley si y solo si queda solo en todos los emparejamientos estables.* Se comprueba por enumeración (`test_quedar_solo_equivale_a_no_tener_pareja_valida`, 400 instancias), igual que el teorema 3 (`test_cada_proponente_recibe_su_mejor_pareja_valida`, 400 instancias) y que ningún proponente prefiere otro estable (300 instancias).

### 6.3 Un resultado conocido que solo verifico

Existe un teorema conocido (el *teorema de los hospitales rurales*, Roth 1986) que dice algo más fuerte: **todos** los emparejamientos estables de una instancia dejan solos a los mismos agentes, de los dos lados. No lo demuestro (queda fuera de lo que usa este ejercicio), pero lo comprobé por enumeración en 400 instancias: el conjunto de proponentes emparejados y el de receptores emparejados es el mismo en todos los estables.

---

## 7. Mediciones

Contando propuestas, no segundos. Para $n=200$ proponentes y $200$ receptores (receptores completos, proponentes que listan a cada receptor con probabilidad $p$), promediando 12 instancias por fila (`python3 ej12_experimentos.py`):

| $p$ | largo medio de la lista | proponentes emparejados | propuestas / $\ell$ |
|---|---|---|---|
| 0,01 | 2,0 | 68,8 % | 0,593 |
| 0,03 | 6,0 | 90,0 % | 0,389 |
| 0,08 | 16,0 | 98,4 % | 0,248 |
| 0,20 | 40,0 | 100,0 % | 0,130 |
| 1,00 | 200,0 | 100,0 % | 0,028 |

![Densidad de las listas](ej12_fig3_densidad.png)

*Figura 3. Izquierda: con listas muy cortas una parte importante de los proponentes se queda sola; con listas de $\sim40$ receptores (un 20 % de los receptores) ya está todo emparejado. Derecha: la fracción de la cota $\ell$ que realmente se usa baja con la densidad. Como $n=m$, la fracción de receptores emparejados es la de proponentes.*

- **La cota $\ell$ no se alcanza en instancias al azar** (en 300 instancias de $60\times60$ el cociente máximo fue $0{,}573$), igual que en la conferencia 3 (sección 8) las propuestas medidas con listas aleatorias estaban muy por debajo de $n^2$. La cota es de peor caso. En la familia en que todos los proponentes tienen la misma lista y todos los receptores prefieren por índice, las propuestas son exactamente $n(n+1)/2$ (la mitad de $\ell=n^2$ más $n/2$): la diagonal punteada de la figura 2 se acerca a la mitad pero no la toca.
- Con $p$ muy chico, listas de 2 receptores en promedio dejan solo a un 31 % de los proponentes. Con 40 receptores en la lista, a nadie.

---

## 8. Casos de prueba

`ej12_test.py` tiene **40 pruebas** (`python3 -m unittest ej12_test -v`, 1,3 segundos, sin dependencias). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestDefiniciones` | 9 | pareja bloqueante clásica; receptor soltero que bloquea; proponente soltero que bloquea; el par inaceptable **no** bloquea; el receptor que prefiere a su pareja no bloquea; racionalidad individual; emparejamientos inválidos; las dos definiciones mal adaptadas fallan |
| `TestAlgoritmoAMano` | 11 | la instancia del documento con su traza paso a paso; listas vacías; sin proponentes y sin receptores; el caso sin emparejamiento perfecto; receptora que no lista al proponente; $n\ne m$; las instancias $4\times4$ y $3\times3$ **del PDF**; reproducción exacta del programa del PDF con listas completas (300 instancias); instancias mal formadas |
| `TestPotencial` | 6 | vigilado en 3 200 ejecuciones; $\Phi$ baja exactamente 1; propuestas $\le\ell$ (600 × 4); la cota se alcanza en un caso y sobra en otro; listas idénticas con $n=1..24$; postcondición de los solitarios |
| `TestEstabilidad` | 7 | 8 000 ejecuciones; caso del enunciado (receptores completos); pertenece a los estables de la fuerza bruta; existencia; independencia del orden; el vacío; el verificador coincide con la enumeración sobre **todos** los emparejamientos de 120 instancias |
| `TestOptimalidad` | 4 | mejor pareja válida; solo $\Leftrightarrow$ sin parejas válidas; ningún proponente prefiere otro estable; mismos agentes emparejados en todos los estables |
| `TestGeneradores` | 3 | densidades extremas; las instancias generadas son válidas; $\Phi_{\text{inicial}}=\ell$ |

La fuerza bruta (`todos_los_emparejamientos`) enumera todos los emparejamientos formados por parejas aceptables y se usa como oráculo con $n,m\le5$, como en la conferencia 2; las pruebas más pesadas (8 000 ejecuciones) usan solo el verificador de estabilidad.

---

## 9. Qué se lleva de este ejercicio

1. **Adaptar un algoritmo exige adaptar la definición de correcto.** El mismo emparejamiento deja de ser "perfecto" y hay que decir qué significa estable cuando alguien puede quedar solo: racionalidad individual **y** pareja bloqueante con "solo" como lo peor. Dos de las tres tentaciones (ignorar a los solitarios; no exigir racionalidad) dan definiciones que el emparejamiento vacío, o uno absurdo, satisfacen.
2. **El potencial cambia de $n^2$ a $\ell$** y deja de cargar con la mitad del trabajo: ya no hay que demostrar que todos terminan emparejados, porque ya no es cierto.
3. **La demostración de estabilidad se transporta casi sin cambios.** Lo único nuevo es un caso (el proponente que termina solo), que se resuelve con una postcondición de la terminación. Es la lección de la conferencia 3 en acción: el invariante (I1) y "el primer fallo" son las herramientas, y no dependen de que las listas sean completas.
4. **Se conserva lo importante** (existencia, independencia del orden, optimalidad para quien propone) **y se gana algo**: quedar solo es una propiedad del problema, no del algoritmo.
5. **Las pruebas pasaron a la primera, así que hice que fallaran.** Cinco mutantes del algoritmo, cinco detectados: la forma de saber que un conjunto de pruebas no es decorativo.

---

## Archivos de esta carpeta (ejercicio 12)

| archivo | contenido |
|---|---|
| `ejercicio-12.md` | este documento |
| `ej12_gale_shapley.py` | el algoritmo adaptado (con modo `vigilar`), las definiciones, la fuerza bruta, las dos definiciones mal adaptadas, y el programa del PDF. `python3 ej12_gale_shapley.py` imprime la traza de la sección 2.1 |
| `ej12_experimentos.py` | las mediciones de la sección 7 (`python3 ej12_experimentos.py`, unos 3 s) |
| `ej12_test.py` | las 40 pruebas |
| `ej12_figuras.py` | genera las cuatro figuras (necesita `matplotlib`) |
| `ej12_fig1_instancia.png`, `ej12_fig2_potencial.png`, `ej12_fig3_densidad.png`, `ej12_fig4_demostracion.png` | figuras 1 a 4 |
