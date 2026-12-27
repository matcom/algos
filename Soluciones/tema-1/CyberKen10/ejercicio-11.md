# Ejercicio 11: tutores de tesis

## Enunciado

> **Tutores de tesis** (capítulos 2 y 3). Los estudiantes de un año eligen tutor.
> Cada estudiante lista, en orden de preferencia, solo a los tutores que le
> interesan, y prefiere quedarse sin tutor antes que tener uno que no listó. Cada
> tutor ordena a los estudiantes que lo listaron y acepta a lo sumo uno. Modela el
> problema: define qué es una asignación y qué es una pareja bloqueante en este
> caso. Adapta Gale-Shapley con los estudiantes como proponentes, da su potencial y
> su costo en función del total de entradas de las listas, y demuestra que el
> resultado es estable con un argumento de primer fallo o por contradicción.

## Algoritmo

Los estudiantes proponen en el orden de su lista. Un tutor libre acepta. Un tutor ocupado se queda con el estudiante que prefiere y el otro vuelve a estar libre. Un estudiante que agota su lista queda sin tutor. En el código, una pareja $(e, t)$ es bloqueante si se listaron mutuamente y los dos preferirían estar juntos antes que como están, y ambos prefieren una pareja admisible a quedar libres.

Código: [ejercicio_11.py](codigo/ejercicio_11.py).

## Comprobación

Salida de `python codigo/ejercicio_11.py`:

```text
ejemplo: 4 estudiantes, 2 tutores
    E0 lista ['T0', 'T1']
    E1 lista ['T0']
    E2 lista ['T1', 'T0']
    E3 lista ['T0']
    T0 prefiere ['E2', 'E1', 'E0', 'E3']
    T1 prefiere ['E0', 'E2']
    resultado: E0-T1, E1-sin tutor, E2-T0, E3-sin tutor (6 propuestas)
    parejas bloqueantes: []

2000 instancias chicas: el resultado siempre está entre las asignaciones estables

    n    m  prob.  entradas L  propuestas  sin tutor  bloqueantes
   50   50    0.1         279         133          7            0
   50   50    1.0        2500         160          0            0
  200  100   0.05        1044         796        100            0
  200  100    0.5        9964        7319        100            0
  400  400    0.1       15939        2432          1            0
```

## Demostraciones y análisis

### Modelo de asignación

Sean $n$ estudiantes y $m$ tutores con preferencias estrictas. Una pareja $(e,t)$ es admisible si $e$ incluyó a $t$ y $t$ ordena a $e$ en su lista. Ambos prefieren cualquier pareja admisible a quedar libres. Una **asignación** es un conjunto de parejas admisibles en el que nadie aparece dos veces. Escribimos $M(v)=\bot$ si $v$ queda libre.

Una pareja admisible que no está asignada es **bloqueante** si $e$ prefiere a $t$ sobre $M(e)$ y $t$ prefiere a $e$ sobre $M(t)$. Una asignación es estable si no hay ninguna pareja bloqueante. Por eso `bloqueantes` revisa los tutores anteriores al asignado y, para cada estudiante libre, la lista completa.

### Propuestas y terminación

Cada estudiante libre propone al siguiente tutor de su lista. Cada tutor retiene la mejor propuesta que ha recibido. Si cambia de estudiante, el desplazado vuelve a la cola. Quien agota la lista sale de la cola sin tutor.

**Invariante.** Al principio todas las listas de propuestas recibidas están vacías. Un tutor libre acepta la primera y, en adelante, conserva al mejor entre quien tenía y quien acaba de proponer. Por inducción retiene siempre su mejor propuesta y nunca empeora. Solo propone un estudiante libre y cada tutor retiene a lo sumo a uno. El resultado es una asignación válida.

Sea $L=\sum_e|P_e|$ el número de parejas admisibles, contado una vez como en el programa. Si $s_e$ cuenta las propuestas de $e$, $U=\sum_e(|P_e|-s_e)$ empieza en $L$ y baja en uno por propuesta. Hay a lo sumo $L$ propuestas. Para incluir las vueltas sin propuesta, usamos $\Phi=U+|Q|$, con $Q$ la cola de libres. En cada propuesta sale uno y entra a lo sumo uno. Si se agotó su lista, sale sin reemplazo. El potencial entero baja en ambos casos.

### Estabilidad por contradicción

Supongamos que $(e,t)$ bloquea el resultado. Si $e$ acabó con un tutor peor, debió proponer antes a $t$. Si acabó libre, agotó su lista y también le propuso. O bien $t$ lo rechazó de inmediato por alguien preferido, o bien lo aceptó y luego lo sustituyó por alguien mejor. En ambos casos $t$ termina ocupado con alguien a quien prefiere sobre $e$. Esto contradice el bloqueo. En el ejemplo, seis propuestas dejan a $E_0$ con $T_1$, a $E_2$ con $T_0$ y a los otros dos libres.

### Costo y cota mínima

Se precalcula el rango de cada estudiante en la lista de cada tutor y se mantiene un índice por estudiante. Con acceso constante a los rangos, tiempo y espacio son $O(n+m+L)$, o $O(L)$ si no hay listas vacías. Contar ambas partes da $2L$. Los diccionarios de Python dan acceso constante en promedio.

Para ver que $\Omega(L)$ lecturas pueden ser necesarias, tomemos $n=m$ y listas completas, todas en orden $1,\ldots,n$. La única asignación estable es $i$ con $i$, pues los primeros se prefieren mutuamente y se repite el argumento al quitarlos. Si en la lista del estudiante $i$ quedan sin leer una posición $h<i$ y otra $j>i$, intercambiarlas hace que $(i,j)$ bloquee esa asignación sin cambiar lo observado. Hay que leer al menos $\min(i-1,n-i)$ posiciones por estudiante. La suma es $\Omega(n^2)=\Omega(L)$ en este modelo de listas explícitas.
