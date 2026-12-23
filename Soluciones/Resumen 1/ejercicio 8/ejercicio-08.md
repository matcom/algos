# Ejercicio 8 — El elemento que aparece más de $n/3$ veces

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★ · usa la conferencia 3*

## Enunciado

> El elemento que aparece más de $n/3$ veces. Generaliza Boyer-Moore con dos candidatos, enuncia el invariante reforzado y demuéstralo. Después escribe la versión que devuelve los candidatos con contador positivo sin verificarlos, y busca un generador de pruebas que no la atrape. Cuidado: el análogo del generador binario de la conferencia 3 sí la atrapa. (C3)

(Releído como imagen en el PDF: el enunciado es exactamente este.)

## Respuesta en pocas líneas

| Pregunta | Respuesta |
|---|---|
| **Algoritmo** | Dos candidatos con dos contadores. Si el elemento coincide con uno, se suma; si no y hay un contador en 0, el elemento ocupa ese lugar; si no, se resta 1 a *los dos* (el elemento y los dos candidatos son tres valores distintos que se cancelan). Después, una segunda pasada que cuenta los candidatos. |
| **Invariante reforzado** | El prefijo procesado se parte en $k_1$ copias de $c_1$, $k_2$ copias de $c_2$ y $t$ **ternas de elementos distintos entre sí**; además $c_1 \ne c_2$. |
| **Teorema** | Si un elemento aparece más de $n/3$ veces, es uno de los candidatos con contador positivo. |
| **Costo** | Tiempo $O(n)$ (a lo sumo $4n$ comparaciones por igualdad), memoria $O(1)$. Hay que leer al menos $n-\lfloor n/3\rfloor$ posiciones, así que es óptimo salvo una constante. |
| **El atajo** (devolver los candidatos con contador $>0$) | **Es incorrecto.** El contraejemplo más chico es `A A B` ($n=3$): devuelve $\{A,B\}$ y sólo $A$ es pesado. Nunca omite un pesado; sólo da falsos positivos. |
| **Generador que no lo atrapa** | **"Dos pesados plantados"**: arreglos con exactamente dos elementos que superan $n/3$. Con ellos el atajo es correcto *siempre* (se demuestra), a cualquier tamaño. |
| **El binario** | Sí lo atrapa con $n\le15$ (34,4 % de fallos), como avisa el enunciado, pero con $n=999$ ya no (0 %). Sección 6.3. |

Todo lo anterior está demostrado en el texto y comprobado con 37 pruebas ejecutables, algunas exhaustivas sobre cientos de miles de arreglos. Código, figuras y pruebas están en esta carpeta; al final hay una tabla con los archivos.

---

## 0. El problema, con su contrato

Como en la conferencia 3, primero la especificación.

**Pesados.** Dado un arreglo $A$ de $n$ elementos que **sólo se pueden comparar por igualdad** (no hay orden, y hashear no es gratis), devolver el conjunto de elementos que aparecen *más de* $n/3$ veces. Para trabajar con enteros: $v$ es **pesado** si $3\cdot\#v > n$.

- **Precondición:** ninguna (cualquier arreglo, incluso vacío).
- **Postcondición:** la salida es exactamente el conjunto de pesados.
- **Restricción de recursos:** tiempo $O(n)$ y memoria extra $O(1)$ (un número constante de variables, no depende de $n$).

**Cuántos pesados puede haber.** A lo sumo **dos**: tres pesados sumarían más de $3\cdot n/3 = n$ posiciones. Con $n\le 2$ todo elemento presente es pesado (porque $3\cdot 1 > 2$). Esto es lo que hace especial al caso $k=3$: la salida tiene un tamaño máximo fijo y por eso bastan *dos* candidatos.

Las soluciones que salen primero no llegan, igual que en el caso de la mayoría:

- Contar cada elemento con comparaciones: $O(n^2)$.
- Ordenar: no hay orden.
- Tabla hash de cuentas: memoria $\Theta(n)$ en el peor caso.

---

## 1. Cómo se le ocurre a uno: cancelar ternas

La idea de Boyer-Moore era cancelar **parejas de elementos distintos**: tachar dos elementos distintos no cambia quién es mayoría. Aquí la versión análoga es cancelar **ternas de elementos distintos entre sí**.

**Afirmación.** Si de $A$ se quitan tres elementos distintos entre sí, todo pesado de $A$ sigue siendo pesado en lo que queda.

*Demostración.* Sea $v$ con $m$ apariciones, $3m>n$. En la terna hay, a lo sumo, una copia de $v$ (los tres son distintos). Si la terna no contiene a $v$, quedan $m$ copias entre $n-3$ elementos y $3m > n > n-3$. Si contiene a $v$, quedan $m-1$ copias entre $n-3$ elementos, y $3(m-1) = 3m-3 > n-3$. $\square$

Entonces se pueden seguir quitando ternas de distintos hasta que ya no se pueda, y lo que sobreviva tiene **a lo sumo dos valores distintos** (si hubiera tres, sería otra terna). Si había pesados, están entre esos dos valores. El algoritmo hace lo mismo sin guardar lo tachado: recuerda sólo *cuáles* son los dos valores sobrevivientes y *cuántas copias* quedan de cada uno.

Hazlo a mano con `A B C A B D A B C A B`: se tachan $\{A,B,C\}$, $\{A,B,D\}$ y $\{A,B,C\}$; sobreviven `A` y `B` (una copia de cada una), y en efecto cada una aparece 4 veces de 11, y $3\cdot 4 = 12 > 11$.

---

## 2. El algoritmo de dos candidatos

Dos candidatos y dos contadores, una sola pasada, y después una segunda pasada que verifica.

```python
def dos_candidatos(A):
    c1, k1, c2, k2 = S1, 0, S2, 0        # S1 y S2: centinelas distintos entre sí y de todo elemento
    for x in A:
        if x == c1:   k1 += 1            # una copia más de c1
        elif x == c2: k2 += 1            # una copia más de c2
        elif k1 == 0: c1, k1 = x, 1      # lugar libre: x pasa a ser candidato
        elif k2 == 0: c2, k2 = x, 1
        else:         k1 -= 1; k2 -= 1   # x, c1 y c2 son tres distintos: se cancelan
    return c1, k1, c2, k2

def pesados(A):
    n = len(A)
    c1, k1, c2, k2 = dos_candidatos(A)
    candidatos = [c for c, k in ((c1, k1), (c2, k2)) if k > 0]
    return [c for c in candidatos if 3 * A.count(c) > n]      # segunda pasada: verificar
```

(La implementación real, con contadores de comparaciones y trazas, está en `ej08_pesados.py`; `A.count` se reemplaza ahí por un ciclo explícito para contar las comparaciones por igualdad.)

Dos detalles de la implementación que importan para la demostración:

- **Un contador en 0 significa que ese candidato "no existe"**: su valor es basura de un paso anterior. Si el elemento actual coincide con esa basura, igual se incrementa (da lo mismo que haberlo elegido como candidato nuevo, y así sólo hay un caso en el código).
- **Los centinelas** hacen que $c_1\neq c_2$ valga desde el primer paso sin tratar el inicio como un caso especial.

![Traza de la primera pasada](ej08_fig1_traza.png)

*Figura 1. (a) `A B C A B D A B C A B`: tres ternas canceladas y las copias sobrevivientes. Cada caja tiene el color de la terna en que se canceló. (b) `A B C D B`: sólo `B` es pesado, pero `D` sobrevive con contador 1.*

La figura 1 deja ver algo que va a importar en la sección 5: en (a) los dos pesados terminan con contador **1**, y en (b) el falso positivo `D` también termina con contador **1**. El contador no distingue.

---

## 3. El invariante reforzado

### 3.1 El primer intento no es inductivo

Igual que en la sección 4 de la conferencia 3, la frase que uno quiere al final aplicada a cada prefijo es: "si el prefijo procesado tiene pesados, son candidatos". Es verdadera, pero no se puede demostrar por inducción tal cual. Supón que vale para el prefijo de largo $i$ y se procesa $x=A[i+1]$. Si el prefijo de largo $i$ **no** tiene pesados, la hipótesis no dice nada sobre el estado, y sin embargo el de largo $i+1$ puede tener un pesado. Por ejemplo, `B C A` no tiene pesados, y cancela las tres letras dejando los dos contadores en 0; al llegar una `A` más aparece el pesado `A`. Para saber que `A` queda como candidato hay que saber *qué estado dejaron las cancelaciones*, y eso es lo que la hipótesis débil no recuerda.

### 3.2 El invariante

Hay que decir algo más fuerte sobre el estado, la idea de cancelación de la sección 1 escrita como afirmación:

> **Invariante $\mathrm{Inv}(i)$.** Después de procesar $A[1..i]$, el multiconjunto $A[1..i]$ se puede partir en
> - $k_1$ copias de $c_1$,
> - $k_2$ copias de $c_2$,
> - y $t$ **ternas**, cada una formada por tres elementos distintos entre sí,
>
> y además $c_1 \ne c_2$.

(Con $k_1=0$ no hay copias de $c_1$, y análogamente con $k_2$.) Los números cuadran: $i = k_1 + k_2 + 3t$.

### 3.3 Demostración

**Inicialización ($i=0$).** Prefijo vacío, $k_1=k_2=0$, $t=0$: la partición es vacía. Los centinelas cumplen $c_1\neq c_2$.

**Mantenimiento.** Suponiendo $\mathrm{Inv}(i)$, se procesa $x = A[i+1]$. Hay cinco casos, uno por rama del `if`:

1. **$x = c_1$.** Se hace $k_1 \gets k_1+1$. La partición vieja más una copia más de $c_1$ (que vale $x$) es la nueva partición. Si $k_1$ era 0 y $c_1$ era basura, ahora hay una copia de $x$ y antes había cero: igual. $c_1$ y $c_2$ no cambian.
2. **$x\ne c_1$, $x = c_2$.** Simétrico: $k_2 \gets k_2+1$.
3. **$x\neq c_1$, $x\ne c_2$, $k_1=0$.** El algoritmo hace $c_1\gets x$, $k_1\gets 1$. Como antes había *cero* copias de $c_1$, la partición nueva es la vieja más una copia de $x$. Además $c_1=x\ne c_2$, así que se conserva $c_1\neq c_2$.
4. **$x\neq c_1$, $x\neq c_2$, $k_1>0$, $k_2=0$.** Simétrico: $c_2 \gets x$, $k_2\gets 1$, con $c_2=x\neq c_1$.
5. **$x\ne c_1$, $x\neq c_2$, $k_1>0$, $k_2>0$.** El algoritmo resta 1 a ambos contadores. Aquí están $x$, $c_1$ y $c_2$: $x\ne c_1$, $x\ne c_2$ por la condición del caso, y $c_1\neq c_2$ por el invariante. **Son tres elementos distintos**, y se pueden sacar una copia de $c_1$ y una de $c_2$ de la partición vieja (hay al menos una de cada una porque $k_1,k_2>0$). Juntas con $x$ forman una terna nueva: $t\gets t+1$. Los contadores bajan exactamente en 1, que es lo que hace el algoritmo. $c_1$ y $c_2$ no cambian.

En los cinco casos $c_1\ne c_2$ se conserva: los candidatos sólo cambian en los casos 3 y 4, y ahí el nuevo valor es distinto del otro candidato.

**Conclusión (el teorema).** Al terminar, $n = k_1+k_2+3t$.

> **Teorema 1.** Si $v$ es pesado en $A$, entonces $v = c_1$ con $k_1>0$ o $v = c_2$ con $k_2>0$.

*Demostración.* Sea $m$ las apariciones de $v$, con $3m>n$. Supongamos que $v$ no es un candidato con contador positivo. Entonces ninguna de las copias de la partición es de $v$, así que $v$ aparece sólo dentro de las ternas, y **a lo sumo una vez por terna** (los tres elementos de una terna son distintos). Luego $m\le t$. Pero $3t\le n-k_1-k_2\le n$, es decir $t\le n/3$. Entonces $m\le n/3$, que contradice $3m>n$. $\square$

**Terminación.** El ciclo recorre una lista finita: una vuelta por elemento. (No hace falta un potencial más sofisticado.)

### 3.4 El invariante se puede ejecutar

Como en la sección 4 de la conferencia 3, antes de demostrarlo conviene comprobarlo. Para decidir si un multiconjunto se parte en ternas de distintos hace falta un lema, que es la versión para tres del que la conferencia enuncia para parejas:

> **Lema.** Un multiconjunto $S$ se parte en grupos de $k$ elementos distintos si y sólo si $|S|$ es múltiplo de $k$ y ningún elemento ocupa más de $|S|/k$ lugares.

*Demostración.* ($\Rightarrow$) Con $t = |S|/k$ grupos, cada uno contiene a lo sumo una copia de cada elemento, así que ningún elemento tiene más de $t$ copias. ($\Leftarrow$) Se escribe $S$ con los iguales juntos y se envía la posición $i$ al grupo $i \bmod t$. Cada grupo recibe exactamente $k$ posiciones (cada resto aparece $k$ veces entre las $kt$ posiciones). Las copias de un mismo elemento ocupan posiciones consecutivas, a lo sumo $t$ de ellas, y posiciones consecutivas caen en grupos distintos módulo $t$: nadie repite un elemento. $\square$

(Con $k=2$ es el emparejamiento "posición $i$ con posición $i + n/2$" de la conferencia.)

Con el lema, `primera_pasada_vigilada` comprueba en **cada paso** de la ejecución que, al quitar las $k_1$ y $k_2$ copias, lo que queda se parte en ternas, y que $c_1\neq c_2$. Las pruebas la corren sobre:

| espacio | arreglos | resultado |
|---|---|---|
| 3 símbolos, largo $\le 9$ (exhaustivo) | 29 524 | sin fallos |
| 4 símbolos, largo $\le 7$ (exhaustivo) | 21 845 | sin fallos |
| 5 símbolos, largo $\le 6$ (exhaustivo) | 19 531 | sin fallos |
| 300 arreglos al azar, largo 20 a 80, 2 a 8 símbolos | 300 | sin fallos |

Además hay una prueba que comprueba que el `assert` *detecta* un invariante falso (alterando un contador), para que el verde no sea de adorno. Y el lema mismo se contrastó contra una búsqueda de particiones a fuerza bruta sobre todas las multiplicidades pequeñas (para $k=2,3,4$), y la construcción cíclica se probó sobre miles de multiconjuntos aleatorios.

---

## 4. Costo, óptimo y la generalización a $n/k$

### 4.1 Costo

- **Primera pasada:** a lo sumo 2 comparaciones por igualdad por elemento (contra $c_1$ y contra $c_2$). **Segunda pasada:** a lo sumo 2 más. Total $\le 4n$ comparaciones: $O(n)$.
- **Memoria:** cuatro variables ($c_1,k_1,c_2,k_2$) más los dos contadores de la verificación. $O(1)$ palabras.
- **Pasadas:** dos. La segunda es necesaria *para este algoritmo* porque el teorema 1 es de una sola dirección: dice "si es pesado, es candidato". La sección 5 muestra qué pasa si se la omite.

Las pruebas comprueban $\le 2n$ y $\le 4n$ sobre 500 arreglos aleatorios cada una.

### 4.2 Cota mínima: hay que leer casi todo

**Teorema 2.** Todo algoritmo determinista que decide cuáles son los pesados de $A$ (con $n\ge3$) lee al menos $n-\lfloor n/3\rfloor$ posiciones.

*Demostración (adversario).* Tomo $m=\lfloor n/3\rfloor$ copias de un valor `A` y los otros $n-m$ lugares con valores distintos entre sí y de `A`. Ahí `A` tiene $m\le n/3$ apariciones y cada otro valor tiene 1, y $3\cdot1>n$ es falso para $n\ge3$: **no hay pesados**. Si el algoritmo termina sin haber leído una posición $p$ con valor distinto de `A`, cambio $A[p]$ por `A`: ahora `A` tiene $m+1>n/3$ apariciones y **es** pesado. El algoritmo vio lo mismo en las dos entradas (nunca miró $p$), así que da la misma respuesta, y no puede ser correcta en las dos. Por tanto lee las $n-m$ posiciones sin `A`. $\square$

Entonces $4n$ comparaciones contra una cota de $\approx 2n/3$ lecturas: óptimo salvo una constante. (La prueba `test_el_adversario_de_la_cota_inferior` construye este par de arreglos para cada $n$ de 3 a 39 y cada posición $p$, y comprueba que el pesado aparece exactamente al cambiar $A[p]$.)

### 4.3 Generalización: más de $n/k$ con $k-1$ candidatos (Misra-Gries)

La demostración no usa nada de $k=3$ salvo "tres" y "dos". Con $k-1$ pares (candidato, contador):

- **Algoritmo:** si $x$ coincide con un candidato, se suma; si no y hay un contador en 0, $x$ ocupa ese lugar; si no, se resta 1 a **todos** los $k-1$ contadores ($x$ más los $k-1$ candidatos son $k$ valores distintos, y se cancelan).
- **Invariante:** el prefijo se parte en copias de los candidatos y grupos de $k$ elementos distintos.
- **Teorema:** todo elemento con más de $n/k$ apariciones es un candidato con contador positivo (si no lo fuera, aparecería sólo en grupos, a lo sumo una vez por grupo: $m\le t\le n/k$).
- **Corolario:** hay a lo sumo $k-1$ pesados.
- **Pasadas:** dos. **Tiempo:** $O(nk)$ con sólo igualdad. **Memoria:** $O(k)$.

Para $k=2$ es Boyer-Moore: la prueba `test_k2_es_boyer_moore` compara, sobre 29 524 arreglos, `misra_gries(A, 2)` con el código de la conferencia 3. Para $k=3$ coincide paso a paso con la versión de dos variables. El invariante general se comprobó para $k=2,\dots,6$, y `pesados_k` contra el oráculo (1500 arreglos al azar entre los cinco valores de $k$).

---

## 5. El atajo: devolver los candidatos con contador positivo

```python
def sin_verificar(A):
    c1, k1, c2, k2 = dos_candidatos(A)
    return [c for c, k in ((c1, k1), (c2, k2)) if k > 0]       # sin la segunda pasada
```

Es el análogo exacto del atajo de la sección 5 de la conferencia 3 (`return candidato if c > 0`). Y falla por la misma razón.

### 5.1 Qué es verdad y qué es falso

- **Verdad (la mitad buena):** por el teorema 1, todo pesado está en la salida. **El atajo nunca omite un pesado** (falsos negativos: 0, comprobado exhaustivamente).
- **Falso (la recíproca):** que un candidato con contador positivo sea pesado.

Contraejemplos (cada uno comprobado en `test_contraejemplos_minimos`):

| arreglo | $n$ | pesados de verdad | atajo |
|---|---|---|---|
| `A A B` | 3 | $\{A\}$ | $\{A, B\}$ |
| `A B C D` | 4 | $\varnothing$ | $\{D\}$ |
| `A B C D B` | 5 | $\{B\}$ | $\{D, B\}$ |
| `A B C D E` | 5 | $\varnothing$ | $\{D, E\}$ |
| `A A A A B` | 5 | $\{A\}$ | $\{A, B\}$ |

`A A B` es el más chico posible: con $n\le2$ el atajo es siempre correcto (todo elemento presente es pesado), y las pruebas lo comprueban con 4 símbolos; con $n=3$ y tres símbolos hay exactamente 18 arreglos erróneos (un símbolo repetido dos veces y otro distinto).

**El contador no distingue.** Un candidato con $k_i>n/3$ sí está certificado como pesado (porque $k_i\le \#c_i$, comprobado en las pruebas), pero un contador chico no dice nada: en la figura 1(a) los dos pesados terminan con $k=1$, y en 1(b) el falso positivo `D` también tiene $k=1$. Sin la segunda pasada, ese $k=1$ es ambiguo.

### 5.2 Cuándo el atajo es correcto

**Teorema 3.** El atajo es correcto en $A$ si y sólo si todos los candidatos con contador positivo son pesados. En particular, **si $A$ tiene exactamente dos pesados, el atajo es correcto**.

*Demostración.* La primera frase es el teorema 1 (pesados $\subseteq$ candidatos vivos) leído al revés: la salida es los candidatos vivos, que contienen a los pesados, así que son iguales sii no sobra ninguno. Si hay exactamente dos pesados, los candidatos vivos son a lo sumo dos y contienen a esos dos, luego son exactamente los dos pesados. $\square$

Con 0 o 1 pesados, en cambio, el atajo puede dejar un candidato vivo que no pesa (`A A B`, `A B C D`).

Esto se comprobó **exhaustivamente**, enumerando todos los arreglos de largo 1 a 9 sobre 4 símbolos (349 524 arreglos) y clasificándolos por número de pesados:

| pesados | arreglos | atajo se equivoca | fracción |
|---|---|---|---|
| 0 | 103 968 | 39 240 | 37,7 % |
| 1 | 212 484 | 159 504 | 75,1 % |
| **2** | **33 072** | **0** | **0 %** |

Y, sobre 3 símbolos y largo $\le 11$ (265 719 arreglos): con 2 pesados, 129 600 arreglos y 0 errores. Falsos negativos en todo el recorrido: 0.

![Clasificación exhaustiva](ej08_fig3_exhaustivo.png)

*Figura 3. El atajo según cuántos pesados tiene el arreglo. Con dos pesados nunca falla; con uno falla en tres de cada cuatro arreglos.*

---

## 6. El generador de pruebas que no lo atrapa

### 6.1 El patrón de la conferencia 3

En la sección 5 de la conferencia 3 hay dos generadores que no atrapan el atajo: **mayoría plantada** (todos los arreglos tienen mayoría, y sobre ellos el atajo es correcto por la mitad buena del argumento) y **binario** (con dos símbolos el contador es la diferencia entre las cuentas). La lección que dejó es: *leer la hipótesis de un teorema es leer la lista de casos que hay que probar*. El teorema decía "**si hay** mayoría"; lo que no cubre esa hipótesis es el caso **sin** mayoría, que es donde el atajo se equivoca.

### 6.2 El análogo aquí: dos pesados plantados

El teorema 1 dice "si es pesado, entonces es candidato". La mitad que el atajo necesita (que sea correcto) es la recíproca: *si es candidato vivo, entonces es pesado*. El teorema 3 dice exactamente cuándo esa recíproca no se necesita: cuando hay **dos** pesados, porque hay sólo dos lugares y los ocupan ellos. El generador análogo a la "mayoría plantada" es entonces:

> **Dos pesados plantados:** elegir dos valores distintos, ponerle a cada uno $\lfloor n/3\rfloor+1$ copias, rellenar con valores al azar y mezclar.

Todos sus arreglos tienen **exactamente** dos pesados (no puede haber más de dos), así que el teorema 3 garantiza que el atajo acierta *siempre*. Una batería de pruebas armada con este generador pasa en verde sobre el algoritmo incorrecto, a cualquier tamaño.

(El generador análogo a "mayoría plantada" *sin* el "dos" es **un pesado plantado**, y ése sí atrapa el atajo: el segundo lugar queda libre para un valor cualquiera del relleno. Por eso no basta con "plantar": hay que plantar el número máximo de pesados.)

### 6.3 Por qué el binario sí lo atrapa (y deja de hacerlo con $n$ grande)

El enunciado avisa que el análogo del generador binario *sí* atrapa el atajo. La razón es que el binario de la conferencia 3 se escondía por una propiedad particular de $k=2$ (con dos símbolos, el contador es la diferencia entre cuentas), y aquí esa propiedad no existe:

- Con **dos** símbolos, el caso 5 del algoritmo (restar a los dos contadores) nunca ocurre, porque exige $x$, $c_1$ y $c_2$ **tres** valores distintos. Los contadores son entonces **cuentas exactas**, y el atajo devuelve **todos los símbolos que aparecen**.
- El atajo falla entonces cuando algún símbolo presente tiene $\le n/3$ apariciones: `A A B` ($n=3$), `A A A A B` ($n=5$).

Con $n\le 15$ y símbolos al azar eso ocurre en un 34 % de los arreglos. Pero esto **depende del tamaño**: con $n=999$, cada símbolo aparece unas 500 veces, a más de 10 desviaciones estándar de $n/3 = 333$, y el atajo acierta siempre. El generador binario atrapa el atajo sólo mientras $n$ es chico.

### 6.4 Medición

Sigo el formato de la tabla de la conferencia 3: para cada generador, el porcentaje de arreglos en que el atajo da una salida distinta del oráculo que cuenta todo. Dos regímenes: $n$ al azar entre 1 y 15 (4000 arreglos por generador), y $n=999$ (300 arreglos). Alfabeto `ABCDE` salvo donde se indica.

| generador | atajo, $n\in[1,15]$ | atajo, $n=999$ | con segunda pasada |
|---|---|---|---|
| **dos pesados plantados** | **0,0 %** | **0,0 %** | 0,0 % |
| un pesado plantado | 47,4 % | 68,7 % | 0,0 % |
| binario (`AB`) | 34,4 % | **0,0 %** | 0,0 % |
| 3 símbolos | 35,5 % | 50,0 % | 0,0 % |
| 5 símbolos | 49,8 % | 66,3 % | 0,0 % |

![Fallos por generador](ej08_fig2_generadores.png)

*Figura 2. Sólo "dos pesados plantados" es invisible para el atajo a cualquier tamaño. El binario lo atrapa con $n$ chico y deja de hacerlo con $n$ grande.*

Conclusiones de la tabla:

1. **Sólo "dos pesados plantados" es invisible a todos los tamaños**, y no es casualidad: es el teorema 3.
2. El algoritmo **con** segunda pasada pasa los cinco generadores sin un solo fallo (y también la comparación exhaustiva de la sección 3.4).
3. El binario es el caso instructivo: *el mismo generador* atrapa el atajo con $n\le15$ y no lo atrapa con $n=999$. Una batería de pruebas que sólo use arreglos grandes y binarios daría el atajo por bueno.

### 6.5 Qué probar entonces

La hipótesis del teorema 1 es "$v$ es pesado". Lo que *no* cubre es "$v$ es candidato pero no pesado", que sólo ocurre en arreglos con **menos de dos pesados**. Un buen conjunto de pruebas tiene que generar arreglos con 0 y con 1 pesado de manera deliberada: `un pesado plantado` y los aleatorios sin plantar lo hacen; `dos pesados plantados` no. La enumeración exhaustiva de la sección 5.2 hace lo mismo sin tener que elegir.

---

## 7. Casos de prueba

`ej08_test.py` tiene **37 pruebas** (`python3 -m unittest ej08_test -v`, unos 8 segundos, sin dependencias). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestLemaDeLaParticion` | 4 | la condición del lema contra una búsqueda de particiones a fuerza bruta ($k=3$ con 4 símbolos y multiplicidades 0 a 4; $k=2$ y $k=4$ también); la construcción cíclica produce grupos de $k$ elementos distintos sobre miles de multiconjuntos aleatorios; casos a mano |
| `TestInvarianteReforzado` | 6 | el invariante en cada paso, exhaustivo (3, 4 y 5 símbolos) y en arreglos largos al azar; $c_1\ne c_2$ siempre; el `assert` detecta un invariante alterado |
| `TestTeorema` | 6 | pesados $\subseteq$ candidatos (exhaustivo, 4 símbolos, largo $\le9$); la versión con verificación $=$ oráculo (exhaustiva y en arreglos de hasta 400 elementos con los 5 generadores); a lo sumo dos pesados; el certificado $k_i\le\#c_i$; casos a mano ($n=0,1,2,3,4$ y el de 11 elementos) |
| `TestGeneralizacion` | 4 | $k=3$ coincide paso a paso con la versión de dos variables; $k=2$ es Boyer-Moore; el invariante general para $k=2..6$; `pesados_k` contra el oráculo, y a lo sumo $k-1$ pesados |
| `TestElAtajo` | 7 | los contraejemplos de la tabla de 5.1; sin contraejemplos con $n\le2$; el más chico tiene $n=3$ (y son exactamente 18 con 3 símbolos); **cero falsos negativos**; **cero errores con dos pesados** (3, 4 y 5 símbolos); sí hay errores con 0 y con 1 pesado; la tabla exhaustiva de 5.2 con sus 6 números exactos |
| `TestGeneradoresDePruebas` | 7 | dos pesados plantados: 0 fallos en $n\in[1,15]$, $n\in[4,60]$ y $n=999$; un pesado plantado, binario ($n$ chico), 3 y 5 símbolos: atrapan; binario con $n=999$: no atrapa; el algoritmo con verificación pasa todos; el generador cumple lo que promete (tamaño $n$ y exactamente dos pesados) |
| `TestCostoYCotaInferior` | 3 | $\le 2n$ y $\le 4n$ comparaciones; el adversario del teorema 2 para $n=3..39$ y cada posición |

Un error de las pruebas mismas, que vale la pena contar porque ilustra la lección de la conferencia: yo había escrito (y supuesto) que el contraejemplo más chico del atajo era `A B C D`, con $n=4$. La prueba exhaustiva lo desmintió de inmediato: `A A B` ya falla con $n=3$ (el candidato `B` tiene contador 1 y $3\cdot1>3$ es falso). La demostración no se equivocaba, pero mi intuición sobre dónde estaba el caso mínimo sí.

---

## 8. Qué se lleva de este ejercicio

1. **Cancelar ternas es la generalización natural de cancelar parejas.** El invariante se enuncia casi igual: el prefijo es copias de los candidatos más grupos de $k$ distintos; el teorema, la misma cuenta ($m\le t\le n/k$). Todo $k$ sale de la misma demostración.
2. **Un invariante inductivo es más fuerte que la frase que se quiere al final.** La conclusión "si hay pesados, son candidatos" no se puede demostrar sola; se demuestra desde la partición.
3. **La segunda pasada no sobra, y las pruebas no la echan de menos.** El teorema es de una sola dirección. El atajo parece funcionar porque da la respuesta correcta con $\ge2$ pesados, y esa es justo una familia de pruebas fácil de escribir.
4. **El generador que esconde el error sale de leer el teorema.** "Dos pesados" no es un truco: es el caso donde la recíproca que falta es innecesaria, y por eso el teorema 3 lo demuestra invisible. Quien no lee la demostración, o prueba con aleatorios y arreglos grandes, no tiene cómo saberlo.
5. **Un generador puede atrapar o no según el tamaño.** El binario cae con $n\le15$ y no con $n=999$. "Probé con arreglos grandes" y "probé con arreglos aleatorios" son dos afirmaciones que se pueden dar por buenas sin que prueben nada.

---

## Archivos de esta carpeta

| archivo | contenido |
|---|---|
| `ejercicio-08.md` | este documento |
| `ej08_pesados.py` | el algoritmo de dos candidatos, la versión con verificación, el atajo, el lema de la partición y su construcción, el invariante vigilado, la generalización Misra-Gries, los generadores y la enumeración exhaustiva. `python3 ej08_pesados.py` imprime los ejemplos de la sección 5.1 |
| `ej08_test.py` | las 37 pruebas. `python3 -m unittest ej08_test -v` |
| `ej08_figuras.py` | genera las tres figuras (`python3 ej08_figuras.py`; necesita `matplotlib`) |
| `ej08_fig1_traza.png` | figura 1 |
| `ej08_fig2_generadores.png` | figura 2 |
| `ej08_fig3_exhaustivo.png` | figura 3 |
