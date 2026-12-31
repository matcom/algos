# Ejercicio 10. Trabajos nocturnos y rutas del laboratorio

> **[modelar]** (capítulos 11, 21, 22 y 23) Un laboratorio de cómputo
> tiene cuatro servidores iguales y recibe cada noche unos 200 trabajos
> con su duración estimada. (a) Hay que repartirlos para que el último
> termine lo antes posible. (b) Algunas noches hay más trabajo del que
> cabe en 8 horas por servidor, y se aceptan los trabajos que más
> beneficio dan sin pasarse; supón primero un solo servidor.
> (c) Un técnico recorre cada mañana los 12 locales donde están los
> equipos, con los tiempos de caminata entre ellos, y vuelve al inicio.
> Para cada parte, di qué problema de la Parte III es, qué algoritmo
> usarías (exacto, con razón o un esquema), qué garantía y qué tiempo
> tiene, y qué cambia si en lugar de 4 servidores fueran 200, o si en
> lugar de 12 locales fueran 120.

## Resumen

Para repartir todos los trabajos entre cuatro servidores usamos LPT,
con razón $5/4$. Para admitir trabajos en un servidor usamos mochila
exacta por capacidad. Con varios servidores resolvemos una mochila
por servidor, lo cual da una garantía sobre el beneficio total.
Para la ruta usamos Held–Karp con 12 locales y doble árbol, mejorado
con 2-opt, con 120 si las distancias son métricas.

[Capítulo 11, §§8–10. Held–Karp](../../../Lectures/2026/11-dp-arboles-subconjuntos/notas.md) ·
[Capítulo 21, §§5–7. Balanceo de carga](../../../Lectures/2026/21-aproximacion/notas.md) ·
[Capítulo 22, §§2–4 y 7–8. TSP métrico](../../../Lectures/2026/22-tsp-lp/notas.md) ·
[Capítulo 23, §§2–5 y 8–11. Mochila, FPTAS y PTAS del balanceo](../../../Lectures/2026/23-esquemas/notas.md)

## 1. Repartir todos los trabajos

Es **balanceo de carga en máquinas idénticas**. Suponemos que
los trabajos están disponibles al comienzo, son independientes y
cada uno se ejecuta completo en un solo servidor. Si $A_i$ es el
conjunto asignado al servidor $i$ y $t_j$ es la duración estimada
del trabajo $j$, minimizamos el makespan

$$L=\max_{1\le i\le m}\sum_{j\in A_i} t_j.$$

Con cuatro servidores usaría **LPT**. Ordena los $n$ trabajos
de mayor a menor duración y envía cada uno al servidor menos
cargado. Un montículo de cargas da tiempo
$O(m+n\log n+n\log m)$. El teorema 4 del capítulo 21 garantiza
$L\le(4/3-1/(3m))\mathrm{OPT}$, que para $m=4$ es
$L\le\tfrac54\mathrm{OPT}$. La garantía se mide sobre las
duraciones estimadas que recibe el algoritmo.

También hay un esquema. Con $m$ fijo, el PTAS del capítulo 23, §§10–11,
garantiza $1+(1-1/m)\varepsilon$, pero reparte de forma óptima las
$k=m(\lceil1/\varepsilon\rceil-1)$ tareas más largas, con hasta $m^k$
asignaciones. Para $m=4$, $\varepsilon=1/3$ da la misma razón $5/4$
que LPT y puede probar $4^8=65536$ asignaciones. Con
$\varepsilon=1/10$ la razón baja a $1{,}075$, pero son hasta
$4^{36}\approx4{,}7\cdot10^{21}$. Por eso prefiero LPT, que además queda
muy cerca del óptimo en los datos de la §4.

Con $m=200$, si llegan a lo sumo 200 trabajos, basta asignar uno
por servidor. El makespan es $\max_j t_j$, una cota inferior
para cualquier reparto, de modo que la asignación es óptima
y cuesta $O(n+m)$ si incluimos los servidores vacíos. Si llegan
más de 200 trabajos, seguiría usando LPT. Su garantía general
en ese caso es $799/600$.

Si el número de servidores deja de ser una constante y pasa a ser parte
de la entrada, el problema es fuertemente NP-duro (capítulo 23, §8,
teorema 4). No tiene FPTAS si $P\ne NP$ (§9), aunque con $m$ fijo sí lo
tiene (§11).

## 2. Admitir trabajos con un límite de ocho horas

Con un servidor es **mochila 0-1**. Cada trabajo tiene peso
$t_j$ y beneficio $v_j$. Se elige un subconjunto de duración
total a lo sumo $W=8$ horas y beneficio total máximo.
Si las duraciones están dadas en minutos enteros, $W=480$ y
usaría programación dinámica por capacidad, con tiempo
$O(nW)$. La tabla permite reconstruir el subconjunto óptimo.
Si la unidad exacta de las duraciones hace que $W$ sea muy grande,
usaría el FPTAS del capítulo 23, §§3–5. Devuelve valor al menos
$(1-\varepsilon)\mathrm{OPT}$ en tiempo $O(n^3/\varepsilon)$,
y respeta la capacidad. El esquema trabaja con los pesos exactos
en esa unidad y redondea los beneficios.

Con cuatro servidores es **mochila múltiple**. Cada elegido debe
caber completo en un servidor, así que hay cuatro restricciones
de capacidad de ocho horas. La restricción sobre la suma de
tiempos solo es necesaria. Por ejemplo, cinco trabajos de cinco
horas suman 25 horas, pero requieren cinco servidores.

Para minutos enteros, usaría una mochila exacta por servidor,
retirando de la lista los trabajos ya admitidos. Cuesta
$O(mnW+m)$ en tiempo. Para justificar su garantía, sea $P_i$ el
beneficio acumulado después de llenar $i$ servidores y sea $O$
un reparto óptimo para los $m$ servidores. Al borrar de $O$ lo
que ya admitimos, queda beneficio al menos $\mathrm{OPT}-P_i$.
Los trabajos que quedan en cada servidor de $O$ forman una
mochila factible, así que alguno de esos $m$ grupos vale al
menos $(\mathrm{OPT}-P_i)/m$. La mochila exacta del servidor
siguiente obtiene al menos ese valor. Por tanto,

$$
\mathrm{OPT}-P_{i+1}
\le \left(1-\frac1m\right)(\mathrm{OPT}-P_i),
\qquad
P_m\ge\left[1-\left(1-\frac1m\right)^m\right]\mathrm{OPT}.
$$

Con cuatro servidores la fracción garantizada es $175/256$.
Con 200 servidores, si hay a lo sumo 200 trabajos que caben
individualmente y tienen beneficio positivo, se admiten todos
en servidores distintos. Eso es óptimo y se puede hacer en
$O(n+m)$. Si hay más, el algoritmo de mochilas sucesivas
mantiene la garantía anterior con $m=200$, que es al menos
$1-1/e$.

## 3. Recorrer los locales y regresar al inicio

Es **TSP**. Se fija el local inicial y se busca un orden que visite
los demás locales una vez y vuelva al inicio. El costo es la
suma de los tiempos de los tramos. Con $r=12$ locales usaría
**Held–Karp**, que es exacto y permite reconstruir la gira.
Cuesta $O(2^r r^2)$ en tiempo y $O(2^r r)$ en memoria. El código
con inicio fijo usa 11264 estados alcanzables y 56320 transiciones
entre esos estados para 12 locales.

Con 120 locales, Held–Karp tendría $119\cdot2^{118}$
estados alcanzables. Si los tiempos son simétricos y satisfacen
la desigualdad triangular, usaría **doble árbol**. Calcula un
árbol generador mínimo, recorre sus aristas en ambos sentidos y
aplica atajos. El teorema 3 del capítulo 22 garantiza costo a lo
sumo $2\,\mathrm{OPT}$ en tiempo $O(r^2)$. Christofides mejora
la garantía a $3/2$ en tiempo polinomial cuando el emparejamiento
perfecto mínimo se calcula con un algoritmo polinomial.

A la gira obtenida le aplicaría **2-opt**: mientras exista un par de
tramos que se pueda cambiar por otro más barato, invirtiendo la parte
intermedia, se cambia. Cada paso acorta la gira, así que se conserva la
razón 2. Eso no mejora la garantía demostrada, y el número de pasos puede ser
grande, pero se puede parar en cualquier momento.

Si los tiempos vienen de caminos mínimos de una red de caminata
simétrica, forman una métrica. Si se dan tiempos directos
arbitrarios, los atajos pueden aumentar el costo. Con 12 locales
Held–Karp sigue siendo exacto. Con 120 se puede usar la clausura
métrica y expandir sus tramos cuando el técnico puede volver a
pasar por locales visitados. En ese caso, la garantía es para el
paseo cerrado que visita todos, como se demuestra en el
[ejercicio 6](ejercicio-06.md).

## 4. Verificación numérica

El cuaderno [ejercicio-10.ipynb](ejercicio-10.ipynb) ejecuta los
algoritmos sobre datos sintéticos con semilla 102026. Usa 200
trabajos con duraciones enteras y una instancia euclidiana para
cada tamaño de ruta. Estos son algunos resultados.

| Caso | Resultado |
|---|---|
| LPT, 4 servidores | Makespan de 2312 minutos, frente a una cota inferior de 2309 por carga promedio. |
| Reparto, 200 servidores | Óptimo de 550 minutos, la duración del trabajo más largo. |
| Mochila exacta, 1 servidor | 34 trabajos aceptados y beneficio 2350. |
| Mochilas sucesivas, 4 servidores | 73 trabajos aceptados y beneficio 5146. Usa 480, 480, 480 y 479 minutos. |
| Selección, 200 servidores | 199 trabajos aceptados y beneficio óptimo 9687. El trabajo de 550 minutos excede la capacidad individual. |
| Held–Karp, 12 locales | Gira óptima de costo 115,861. |
| Doble árbol, 120 locales | Gira de costo 596,048 y árbol mínimo de costo 385,357. |

En estos datos las pérdidas son mucho menores que las del peor caso:

- LPT queda a lo sumo un $0{,}13\,\%$ por encima del óptimo, porque
  $2312/2309\approx1{,}0013$.
- El beneficio 5146 con cuatro servidores es **óptimo**. Un reparto en
  cuatro servidores de 480 minutos es también una selección factible para
  uno solo de 1920, así que el óptimo de esa mochila es una cota superior,
  y también vale 5146.
- El doble árbol cuesta $1{,}55$ veces el árbol mínimo, que es una cota
  inferior del óptimo. Con 2-opt la gira baja de 596,048 a 466,958,
  unas $1{,}21$ veces el árbol mínimo.

Ejecuta las celdas con Python 3 y `matplotlib` para reproducir
los resultados y la figura.

![Figura 1. Cargas, selección y rutas](ejercicio-10.png)

*Figura 1. Arriba, carga al repartir todos los trabajos y uso de
la capacidad al maximizar beneficio con cuatro servidores. Abajo,
las giras calculadas para 12 y 120 locales. El punto rojo marca
el inicio.*

## 5. Conclusiones

Con tantos servidores como trabajos, ambas decisiones sobre el
reparto se simplifican a asignaciones individuales. En las rutas,
pasar de 12 a 120 locales cambia la viabilidad de la tabla
exacta. La desigualdad triangular es lo que permite sustituirla
por una aproximación con garantía.
