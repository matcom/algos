# Ejercicio 6: tareas con duraciones y plazos

## Enunciado

**[cambio de hipótesis]** (capítulos 9 y 10) En las tareas con plazos del capítulo 10,
§8, todas duran 1. Ahora la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$, y un
conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una
a tiempo. (a) Con el teorema del retraso máximo del capítulo 9, da un oráculo de
costo $O(n \log n)$ que decida si un conjunto es factible. (b) Demuestra que los
conjuntos factibles ya no forman un matroide, con una instancia de tres tareas.
(c) Construye con el Teorema 2 del capítulo 10 los pesos que hacen fallar al goloso
en tu instancia, y comprueba que falla. (d) Si todas las tareas duran lo mismo,
$t_i = t$, ¿se recupera el matroide? Demuéstralo o da un contraejemplo.

## Respuesta corta

- **(a) Oráculo:** ordenar el conjunto por plazo y comprobar que cada tarea termine a tiempo.
  Es correcto porque el plazo más cercano minimiza el retraso máximo: si algún orden no tiene
  retrasos, ese tampoco. Cuesta $O(n \log n)$.
- **(b) No es matroide:** con $x$ ($t = 1$, $d = 1$), $y$ ($t = 1$, $d = 2$) y $z$ ($t = 2$, $d = 2$),
  los conjuntos $A = \{z\}$ y $B = \{x, y\}$ son factibles, pero ni $A \cup \{x\}$ ni $A \cup \{y\}$
  lo son: duran 3 y el plazo mayor es 2. Tres tareas es lo mínimo: con dos, el intercambio
  siempre se cumple.
- **(c) Pesos:** $w(z) = 3$, $w(x) = w(y) = 2$. El goloso toma $z$ y rechaza $x$ e $y$: obtiene
  peso 3 (paga 4 de penalización). El óptimo es $\{x, y\}$, con peso 4 (paga 3).
- **(d) Sí, se recupera.** Con duraciones iguales a $t$, el plazo más cercano termina la $k$-ésima
  tarea en $kt$, así que un conjunto es factible si y solo si lo es con tareas unitarias y plazos
  $\lfloor d_i / t \rfloor$. Es el problema de tareas unitarias, que es un matroide.
- **Comprobado:** el oráculo coincide con la fuerza bruta en 3000 instancias. El contraejemplo y
  los pesos salen de una búsqueda exhaustiva. El caso (d) se verificó en las 26 122 instancias con
  $n \le 4$ y $t \le 3$.

## Modelo

- **Entrada:** $n$ tareas; la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$.
- **Horario:** una sola máquina empieza en el instante 0 y atiende las tareas de un conjunto
  $S$ una tras otra, sin interrumpirlas. Si el orden es $i_1, \dots, i_k$, la tarea $i_j$ termina
  en $f_{i_j} = t_{i_1} + \dots + t_{i_j}$.
- **Factible:** $S$ es factible si hay un orden en que $f_i \le d_i$ para toda $i \in S$.
- **Pesos:** cada tarea tiene penalización $w_i \ge 0$, que se paga si no se atiende a tiempo.
  Como en el caso unitario, minimizar lo que se paga es lo mismo que maximizar el peso de un
  conjunto factible: el conjunto factible se atiende primero, y las demás tareas después.

Esa familia de conjuntos es un **sistema de independencia**: el vacío es factible, y quitar una
tarea de un horario a tiempo deja a las demás terminando igual o antes. La pregunta es si cumple
el **intercambio (I3)**: si $A$ y $B$ son factibles con $|A| < |B|$, hay $e \in B \setminus A$ con
$A \cup \{e\}$ factible.

## (a) El oráculo

```python
def factible(S, t, d):
    fin = 0
    for i in sorted(S, key=lambda i: d[i]):     # plazo más cercano primero
        fin += t[i]
        if fin > d[i]:
            return False
    return True
```

> **Teorema (plazo más cercano).** Para tareas con duraciones $t_i$ y plazos $d_i$, el orden por plazo no decreciente minimiza el retraso máximo $L = \max_i \max(0, f_i - d_i)$.

Es el teorema del capítulo 9, demostrado por intercambio de tareas vecinas invertidas, y no
depende de que las duraciones sean iguales.

> **Proposición.** `factible(S)` devuelve verdadero si y solo si $S$ es factible.

*Demostración.* $S$ es factible si y solo si algún orden de $S$ tiene $L = 0$, es decir, si el
menor $L$ posible es 0. Por el teorema, el menor $L$ es el del plazo más cercano. Así que $S$ es
factible si y solo si en ese orden ninguna tarea termina tarde, que es lo que comprueba el ciclo.
$\square$

**Costo.** Ordenar cuesta $O(|S| \log |S|)$ y el recorrido $O(|S|)$: en total $O(n \log n)$ por
consulta. Dentro del goloso, que consulta $n$ veces, son $O(n^2 \log n)$. Se puede bajar a $O(n^2)$
insertando cada tarea nueva en la lista ya ordenada, pero no hace falta para el ejercicio.

El orden importa: el oráculo con error plantado, que ordena por duración, rechaza el conjunto
$\{1, 2\}$ con $t = (1, 2)$ y $d = (3, 2)$. La más corta primero termina la tarea 2 en el instante 3,
tarde. El plazo más cercano atiende la 2 en $[0, 2)$ y la 1 en $[2, 3)$: las dos a tiempo.

## (b) Ya no es un matroide

Tres tareas:

| tarea | duración $t$ | plazo $d$ |
|:---:|:---:|:---:|
| $x$ | 1 | 1 |
| $y$ | 1 | 2 |
| $z$ | 2 | 2 |

- $A = \{z\}$ es factible: $z$ ocupa $[0, 2)$ y su plazo es 2.
- $B = \{x, y\}$ es factible: $x$ en $[0, 1)$, $y$ en $[1, 2)$.
- $A \cup \{x\}$ no es factible: las dos tareas duran 3 en total, así que la segunda termina en
  3, después de su plazo, que es a lo sumo 2.
- $A \cup \{y\}$ no es factible, por la misma razón.

Así que $|A| = 1 < 2 = |B|$ y ningún elemento de $B \setminus A = \{x, y\}$ se puede agregar a
$A$: falla (I3). $\square$

![Cuatro horarios dibujados sobre una línea de tiempo con la línea del plazo 2. A, que es solo z de duración 2, y B, que son x e y de duración 1, terminan a tiempo. A con x y A con y terminan en 3, con z en rojo, tarde.](codigo/figuras/ej06_contraejemplo.svg)

**Qué cambió.** En el caso unitario cada tarea ocupa una casilla, y un conjunto cabe si hay
casillas suficientes antes de cada plazo. El intercambio funciona porque cualquier tarea de $B$
con plazo tardío ocupa **una** casilla, igual que cualquier otra. Con duraciones, una tarea larga
($z$) puede ocupar el lugar de dos cortas ($x$ e $y$). $A$ es una base con un elemento y $B$ una
base con dos: las bases ya no miden lo mismo.

**Por qué hacen falta tres tareas.** Si $|A| < |B| \le 2$, o $A = \emptyset$, y entonces cualquier
elemento de $B$ sirve (por herencia, es factible solo); o $|A| = 1$ y $|B| = 2$, y como solo hay dos tareas, $A \subseteq B$,
y entonces el otro elemento de $B$ sirve porque $A \cup \{e\} = B$. Con dos tareas, (I3) siempre se
cumple. El script lo comprueba para todas las instancias de dos tareas con $t \le 4$, $d \le 8$.

**Qué tan común es.** Entre las $4^6 = 4096$ instancias de tres tareas con $t, d \in \{1, \dots, 4\}$,
297 no son matroide, y la de números más chicos es la de arriba. Con cuatro tareas al azar
($t \in \{1, 2, 3\}$, $d \in \{1, \dots, 12\}$) solo un 2,2 % falla. Un banco de pruebas al azar
encuentra el problema, pero no en cada corrida: por eso conviene buscarlo exhaustivamente.

## (c) Los pesos que rompen el goloso

El goloso recorre las tareas de mayor a menor peso y agrega cada una si el conjunto sigue siendo
factible.

> **Teorema 2 (Rado-Edmonds, recíproco).** Si $A, B$ son independientes con $|A| < |B|$ y $A \cup \{e\}$ no es independiente para ningún $e \in B \setminus A$, con $w = a + 2$ en $A$, $w = a + 1$ en $B \setminus A$ y $w = 0$ en el resto, donde $a = |A|$, el goloso no da un independiente de peso máximo.

Con $A = \{z\}$ y $B = \{x, y\}$, $a = 1$:
$$w(z) = 3, \qquad w(x) = w(y) = 2.$$

- **Goloso:** examina primero $z$ (peso 3) y lo toma, porque $\{z\}$ es factible. Después
  examina $x$ e $y$, y rechaza los dos, porque $\{z, x\}$ y $\{z, y\}$ no son factibles. Termina
  con $\{z\}$, de peso 3. Penalización pagada: $w(x) + w(y) = 4$.
- **Óptimo:** $\{x, y\}$, de peso 4. Penalización pagada: $w(z) = 3$.

El goloso falla. El script lo comprueba en esta instancia y en las 297 instancias no matroide de
tres tareas de la búsqueda: en todas, los pesos del Teorema 2 lo hacen fallar.

## (d) Con duraciones iguales, sí es un matroide

Supongamos $t_i = t$ para toda $i$.

> **Proposición.** $S$ es factible con duraciones $t$ y plazos $d_i$ si y solo si $S$ es factible con duraciones 1 y plazos $d'_i = \lfloor d_i / t \rfloor$.

*Demostración.* Por (a), basta mirar el orden por plazo, que es el mismo en los dos problemas
porque $d \mapsto \lfloor d/t \rfloor$ no decrece. Sea $S$ en ese orden. La tarea en la posición
$k$ termina en $kt$ con duraciones $t$, y en $k$ con duraciones 1. Como $k$ es entero,
$$kt \le d_i \iff k \le d_i / t \iff k \le \lfloor d_i / t \rfloor = d'_i.$$
Así que cada tarea llega a tiempo en un problema si y solo si llega a tiempo en el otro. (Si los
plazos repetidos de $d'$ desempatan distinto, no importa: por el teorema del plazo más cercano,
todos los órdenes por plazo dan el mismo retraso máximo.) $\square$

![Tres tareas de duración 3 con plazos 4, 8 y 10, en orden. Terminan en 3, 6 y 9, que son múltiplos de 3. Cada plazo vale lo mismo que el múltiplo de 3 inmediatamente inferior: 4 vale como 3, 8 como 6 y 10 como 9.](codigo/figuras/ej06_iguales.svg)

> **Corolario.** Con duraciones iguales, los conjuntos factibles son los independientes de un matroide, y el goloso con este oráculo minimiza la penalización.

*Demostración.* Por la proposición, la familia de factibles es la del problema de tareas
unitarias con plazos $d'_i$, que es un matroide (Lema 4 del capítulo 10). Hay dos detalles que el
caso unitario suponía:

- **Plazos $d'_i > n$:** se bajan a $n$ sin cambiar nada, porque con $n$ tareas unitarias todo
  termina a más tardar en $n$.
- **Plazos $d'_i = 0$** (es decir, $d_i < t$): esa tarea no cabe en ningún conjunto factible, ni
  sola. Es un *lazo*. Quitarla de $E$ no cambia la familia de independientes, y las demás forman
  el matroide del caso unitario. Agregar un elemento que no está en ningún independiente no rompe
  (I1), (I2) ni (I3), porque los independientes son los mismos.

Por el Teorema 1 (Rado-Edmonds), el goloso es óptimo sobre un matroide para todo peso $w \ge 0$.
$\square$

En términos del Lema 3 del capítulo 10: $S$ es factible si y solo si para todo $k$, las tareas de
$S$ con plazo menor que $(k+1)t$ son a lo sumo $k$. La duración común solo reescala el tiempo. En
(b), en cambio, la tarea larga $z$ cuenta como **una** tarea pero ocupa **dos** unidades, y ningún
reescalado arregla eso.

El script comprueba la proposición y el corolario en **todas** las instancias con $n \le 4$,
$t \le 3$ y plazos $d_i \in \{1, \dots, nt\}$, en total 26 122: la familia de factibles coincide con
la del problema unitario con plazos $\lfloor d_i/t \rfloor$, y cumple (I1), (I2) y (I3).

## Casos de prueba

[`codigo/ej06_plazos.py`](codigo/ej06_plazos.py) comprueba con `assert`:

1. **El oráculo** coincide con la fuerza bruta sobre todas las permutaciones, para todos los
   subconjuntos de 3000 instancias al azar con $n \le 6$.
2. **Dos tareas siempre forman un matroide** ($t \le 4$, $d \le 8$, todas las instancias).
3. **El Teorema 2** hace fallar al goloso en cada una de las 297 instancias no matroide de tres
   tareas con $t, d \le 4$.
4. **Duraciones iguales:** factibilidad igual a la del problema unitario con plazos
   $\lfloor d/t \rfloor$, y matroide, en las 26 122 instancias con $n \le 4$, $t \le 3$.
5. **El error plantado** (ordenar por duración) se detecta con dos tareas de duraciones distintas.

Salida del script:

```
pruebas: todas pasan (oráculo = fuerza bruta en 3000 instancias; 2 tareas siempre matroide; Teorema 2 falla en cada no matroide de 3 tareas)

instancias de 3 tareas con t, d en 1..4 que no son matroide: 297 de 4096
la de números más chicos: t = [1, 1, 2], d = [1, 2, 2]
  A = {z}, B = {x, y}
  A + x: duración total 3, plazo mayor 2, factible: False
  A + y: duración total 3, plazo mayor 2, factible: False
  pesos del Teorema 2: {'x': 2, 'y': 2, 'z': 3}
  goloso toma {z} con peso 3; óptimo {x, y} con peso 4
  penalización: goloso paga 4, óptimo paga 3

fracción de instancias al azar de 4 tareas (t en 1..3) que no son matroide: 0.022

duraciones iguales: 26122 instancias (n <= 4, t <= 3, todos los plazos 1..nt):
  factibilidad = la de tareas unitarias con plazos floor(d/t), y siempre matroide

error plantado (la más corta primero, duraciones distintas): falla con n = 2, t = [1, 2], d = [3, 2]
  más corta primero: False; plazo más cercano: True
```

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej06_plazos.py
python3 codigo/ej06_figuras.py
```

## Conclusión

| Inciso | Respuesta |
|:---|:---|
| (a) Oráculo | ordenar por plazo y comprobar cada tarea; $O(n \log n)$ |
| (b) Matroide | no: $x = (1, 1)$, $y = (1, 2)$, $z = (2, 2)$, con $A = \{z\}$ y $B = \{x, y\}$ |
| (c) Pesos | $w(z) = 3$, $w(x) = w(y) = 2$: el goloso obtiene 3, el óptimo 4 |
| (d) Duraciones iguales | sí: es el problema unitario con plazos $\lfloor d_i/t \rfloor$ |

El matroide de las tareas unitarias depende de que cada tarea ocupe lo mismo. Con duraciones
distintas, una tarea larga puede desplazar a dos cortas, las bases dejan de medir lo mismo y el
goloso por peso deja de ser óptimo. La factibilidad sigue siendo fácil de decidir, pero el
problema de peso máximo ya no lo resuelve el goloso.
