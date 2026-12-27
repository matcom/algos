# Ejercicio 6: tareas con plazos y duraciones variables

> 6. **[cambio de hipótesis]** (capítulos 9 y 10) En las tareas con plazos del capítulo 10,
>    §8, todas duran 1. Ahora la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$, y un
>    conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una
>    a tiempo. (a) Con el teorema del retraso máximo del capítulo 9, da un oráculo de
>    costo $O(n \log n)$ que decida si un conjunto es factible. (b) Demuestra que los
>    conjuntos factibles ya no forman un matroide, con una instancia de tres tareas.
>    (c) Construye con el Teorema 2 del capítulo 10 los pesos que hacen fallar al goloso
>    en tu instancia, y comprueba que falla. (d) Si todas las tareas duran lo mismo,
>    $t_i = t$, ¿se recupera el matroide? Demuéstralo o da un contraejemplo.

**Código:** [`ejercicio-06.py`](ejercicio-06.py). Contrasta el oráculo con la
búsqueda por permutaciones en 4681 listas de hasta cuatro tareas, con duraciones
en $\{1,2\}$ y plazos en $\{1,2,3,4\}$. Cuando las duraciones coinciden, también
comprueba la reducción del inciso (d).

**Resultado.** Podemos decidir la factibilidad en $O(n\log n)$. Con duraciones
distintas puede fallar el intercambio. Con duración común se recupera el matroide.

**Intuición.** Una tarea larga puede ocupar todo el tiempo en que cabrían dos
cortas. Eso permite que el conjunto con menos tareas ya esté lleno.

## (a) ¿En qué orden probamos las tareas?

Ordenamos por plazo no decreciente y empezamos en el instante 0. A cada paso
sumamos la duración de la tarea al tiempo acumulado y lo comparamos con su
plazo. Si lo supera, rechazamos. Si llegamos al final, aceptamos.

Al aceptar tenemos un horario que cumple todos los plazos. Al rechazar, el
retraso máximo de este orden es positivo. Por el teorema del capítulo 9,
este orden minimiza el retraso máximo, así que en cualquier otro orden también
habrá alguna tarea atrasada. Ordenar cuesta $O(n\log n)$ y el recorrido $O(n)$.

## (b) Tres tareas y un intercambio imposible

Las tres tienen plazo 2. La larga $L$ dura 2 y las cortas $C_1,C_2$ duran 1
cada una. El vacío es factible y quitar tareas de un horario factible conserva
la factibilidad. Veamos qué ocurre con el intercambio.

Tanto $A=\{L\}$ como $B=\{C_1,C_2\}$ son factibles: en ambos horarios la
última tarea termina justo en 2. Aunque $|A|<|B|$, agregar a $A$ cualquiera
de las dos cortas lleva la duración total a 3. En cualquier orden la última
tarea se atrasa. Falla el intercambio y, por tanto, la familia no es un matroide.

## (c) Los pesos que hacen fallar al goloso

El Teorema 2 del capítulo 10 asigna peso $a+2$ a cada elemento de $A$ y
$a+1$ a cada elemento de $B\setminus A$, donde $a=|A|=1$. Así,

$$w(L)=3,\qquad w(C_1)=w(C_2)=2.$$

El goloso toma primero $L$ y rechaza las dos cortas por (b), cualquiera que
sea el desempate. Obtiene **3**. Las dos cortas juntas dan **4**, que es el
óptimo: todo conjunto factible que contiene a $L$ consta solo de esa tarea,
y todos los demás son subconjuntos de $B$.

## (d) Si todas duran lo mismo

Podemos cerrar los huecos de cualquier horario sin atrasar ninguna tarea.
En un horario sin huecos la tarea $i$ que ocupa la posición $k$ termina en
$kt$. Por tanto,

$$kt\le d_i \quad\Longleftrightarrow\quad k\le \left\lfloor d_i/t\right\rfloor.$$

Esto vale para cada posición de cada orden. Al dar a cada tarea duración 1
y plazo $\lfloor d_i/t\rfloor$ conservamos exactamente los conjuntos factibles.
Los plazos mayores que $n$ se pueden bajar a $n$, pues solo hay $n$ posiciones.
Las tareas con plazo reducido 0 nunca caben: las apartamos y aplicamos el
resultado del capítulo 10, §8, a las restantes. Al reincorporarlas como lazos
el intercambio sigue valiendo, pues ningún conjunto factible las contiene.
Así recuperamos el matroide.
