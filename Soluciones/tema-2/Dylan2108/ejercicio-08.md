# Ejercicio 8: Dinic y push-relabel FIFO

> 8. **[implementar y medir]** (capítulos 13 y 14) Corre Dinic (capítulo 13, §8) y
>    push-relabel FIFO con relabel global y gap (capítulo 14, §9 y §11) sobre tres
>    familias: las escaleras bipartitas del capítulo 13, §12, el embudo del capítulo 14,
>    §11, y redes en capas al azar. Cuenta fases y aristas examinadas en Dinic, y empujes
>    y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para
>    cada familia y cada algoritmo, di cuál de las cotas $O(E \sqrt V)$, $O(V^2 E)$ y
>    $O(V^3)$ se aplica y qué tan cerca queda lo medido. Informa los tiempos también, y
>    explica por qué los conteos son más fiables que los segundos para comparar con las
>    cotas.

**Código:** [`ejercicio-08.py`](ejercicio-08.py). Al ejecutar `python3 ejercicio-08.py`
se comprueban ambos algoritmos por enumeración de cortes en 353 redes pequeñas
(incluidas redes sin camino de $s$ a $t$), se imprime la tabla y se regenera la figura.
En caminos largos, la DFS recursiva de Dinic (`bloquear`) puede alcanzar el
límite de recursión de Python. En esos casos conviene usar una pila explícita.

**Resultado.** La escalera obliga a Dinic a hacer una fase por cada longitud de
camino de aumento. Con 1058 vértices son 32 fases y 192461 visitas. En las otras
dos familias hubo a lo sumo cinco fases. Los empujes de FIFO quedaron lejos del
crecimiento cúbico en las tres.

## Qué redes usé

En cada red $V$ cuenta también a $s$ y $t$, y $E$ cuenta los arcos originales con
sus multiplicidades. Cada algoritmo construye su propia red residual con un arco
inverso por original. Así los dos reciben las mismas capacidades y el mismo orden.

- **Escalera.** Para $k=2,4,8,16,32$ junto los bloques de tamaños $m=1,\ldots,k$
  del capítulo 13. Todo tiene capacidad 1. En cada bloque, $s$ visita primero
  $x_2,\ldots,x_m$ y al final $x_1$. Cada $x_i$ prueba $y_{i-1}$ si existe y luego
  $y_i$; cada $y_i$ tiene salida a $t$. Quedan $V=k(k+1)+2$ y $E=2k(k+1)-k$.
- **Embudo.** Como en el capítulo 14, genero $4V$ pares ordenados de extremos
  distintos con capacidad uniforme de 1 a 100. Descarto entradas a $s$ y salidas
  de $t$. Agrego arcos de capacidad 100 desde $s$ a $\lfloor V/4\rfloor$ vértices
  interiores distintos y arcos desde cinco interiores distintos a $t$ con capacidad
  aleatoria de 1 a 100. Los cinco se **añaden** a las entradas de $t$ que ya había.
- **Capas.** Uso seis capas de ancho $a=8,16,32,64,128$. Conecto $s$ a toda la
  primera y toda la última a $t$. Cada vértice de las primeras cinco elige cuatro
  vecinos distintos al azar en la capa siguiente. Las capacidades son uniformes
  de 1 a 100; $V=6a+2$ y $E=22a$.

Uso un generador `Random(4)` para los embudos y otro `Random(14)` para las capas,
en orden creciente de tamaño, sin reiniciarlos entre filas.

## Qué cuenta cada algoritmo y por qué termina

**Dinic.** Una fase empieza con una BFS que alcanza a $t$. El DFS conserva la
arista actual y aumenta por caminos que avanzan un nivel por paso. Cuando se
agotan, ningún camino mínimo anterior sobrevive: las aristas inversas recién
abiertas retroceden un nivel. Por eso aumenta estrictamente la distancia a $t$.
Cuando la BFS ya no lo alcanza, el conjunto alcanzable certifica un corte de
capacidad igual al flujo. Cuento en $D$ cada consulta a una entrada de adyacencia
en BFS y DFS, incluidas las repeticiones, las capacidades nulas y la BFS final.

**FIFO.** Saturo las salidas de $s$ y encolo los interiores al pasar de exceso
cero a positivo. Saco por el frente y empujo por arcos residuales con
$h(u)=h(v)+1$. Si queda exceso al agotar la lista, subo a $u$ al mínimo de las
alturas de sus vecinos residuales más uno y lo devuelvo al final de la cola.
Ahí termina su turno. Una subida reinicia su puntero; las heurísticas conservan
el orden de la cola. En $P$ incluyo las saturaciones iniciales y en $H$ cuento
cada cambio estricto de altura de un interior una vez, aunque salte varios niveles.

- Al inicio, después de saturar, y cada $V$ reetiquetados **locales**, el relabel
  global hace BFS inversas: asigna $d_t$ a quienes llegan a $t$, $V+d_s$ a los
  restantes que llegan a $s$ y $2V-1$ al resto. Las distancias son residuales.
- Si una subida local vacía el nivel $j<V$, el gap sube a $V+1$ a los interiores
  con $j<h<V$. Para llegar a $t$ tendrían que pasar por el nivel vacío.

Con $h(s)=V$ y $h(t)=0$, ambas reglas mantienen $h(u)\le h(v)+1$ en cada arco
residual: las distancias cumplen esa desigualdad y del grupo elevado por gap
solo se puede salir hacia alturas al menos $V$. Tampoco bajan alturas, pues
sumar la desigualdad por un camino hasta cada raíz da las cotas usadas por las
BFS. Un empuje abre la inversa entre alturas consecutivas y conserva el invariante.
Cada activo tiene camino residual de vuelta a $s$, así que siempre puede avanzar
o subir. Al terminar, sin excesos interiores, hay flujo factible y no puede haber
camino residual simple de $s$ a $t$: necesitaría al menos $V$ arcos. El flujo es máximo.

## Mediciones

$F$ es el flujo común, $f$ las fases y $D,P,H$ los conteos anteriores. Para ver el
costo de las heurísticas incluyo las llamadas globales $G$, las entradas examinadas
en sus BFS $B$ y los barridos de gap $g$. Cada barrido consulta $V-2$ interiores.
El programa imprime además las subidas locales entre $H$ y $G$.

| Familia | V | E | F | f | D | P | H | G | B | g | Dinic (ms) | FIFO (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Escalera | 8 | 10 | 3 | 2 | 73 | 13 | 8 | 1 | 20 | 0 | 0.032 | 0.034 |
| Escalera | 22 | 36 | 10 | 4 | 493 | 70 | 40 | 1 | 72 | 0 | 0.122 | 0.146 |
| Escalera | 74 | 136 | 36 | 8 | 3485 | 272 | 208 | 2 | 544 | 0 | 0.673 | 0.518 |
| Escalera | 274 | 528 | 136 | 16 | 25453 | 1082 | 794 | 2 | 2112 | 0 | 4.880 | 2.162 |
| Escalera | 1058 | 2080 | 528 | 32 | 192461 | 4350 | 3110 | 2 | 8320 | 0 | 34.217 | 11.233 |
| Embudo | 50 | 213 | 569 | 5 | 4577 | 227 | 233 | 3 | 1275 | 1 | 1.102 | 1.057 |
| Embudo | 100 | 423 | 393 | 3 | 5916 | 343 | 381 | 2 | 1692 | 1 | 1.307 | 1.419 |
| Embudo | 200 | 845 | 506 | 3 | 11669 | 732 | 682 | 2 | 3352 | 1 | 2.661 | 2.889 |
| Embudo | 300 | 1273 | 433 | 3 | 17701 | 1121 | 1215 | 2 | 5064 | 1 | 3.935 | 5.082 |
| Embudo | 600 | 2551 | 271 | 4 | 45791 | 2540 | 2544 | 2 | 10099 | 1 | 11.462 | 12.347 |
| Capas | 50 | 176 | 499 | 1 | 966 | 159 | 61 | 1 | 352 | 0 | 0.578 | 0.336 |
| Capas | 98 | 352 | 840 | 1 | 2606 | 394 | 282 | 1 | 704 | 1 | 0.934 | 0.950 |
| Capas | 194 | 704 | 1458 | 2 | 7617 | 963 | 743 | 2 | 2816 | 2 | 2.062 | 2.588 |
| Capas | 386 | 1408 | 2731 | 1 | 6694 | 1095 | 522 | 1 | 2816 | 0 | 2.917 | 2.708 |
| Capas | 770 | 2816 | 6112 | 2 | 21245 | 2758 | 1232 | 1 | 5632 | 0 | 7.104 | 7.226 |

![Visitas de Dinic, empujes y subidas de FIFO según V, con ambos ejes logarítmicos](ejercicio-08-flujo.png)

Tiempos de referencia: mediana de cinco ejecuciones por método e instancia con
`perf_counter`, incluida la construcción residual y la instrumentación, excluidas
la generación de la entrada y la figura. Linux 6.17.0-23-generic x86-64, AMD Ryzen
5 3500U, Python 3.12.3 y Matplotlib 3.9.2. La carga del sistema, la frecuencia de
la CPU y el intérprete afectan los segundos. Con la misma entrada y orden, los
conteos se repiten y permiten estudiar cómo crece cada operación. Una visita y
un empuje tienen costos distintos: comparar $D$ directamente con $P$ no predice
qué implementación tarda menos.

## ¿Qué tan cerca quedan las cotas?

**Dinic en la escalera: $O(E\sqrt V)$.** Es la red unitaria del emparejamiento:
cada interior tiene una única entrada o una única salida de capacidad 1.
Cada fase cuesta $O(E)$ y, tras $\lceil\sqrt V\rceil$ fases, los caminos de
aumento que faltan en la diferencia con un flujo máximo son largos y disjuntos
en vértices interiores, de modo que quedan $O(\sqrt V)$ aumentos.
Aquí la primera fase empareja $x_i$ con $y_{i-1}$ para $i>1$ y completa el
bloque de tamaño 1. En cada bloque mayor solo queda el camino alternante de
$2m+1$ arcos. Como sus longitudes son distintas, se completa un bloque por fase:
$f=k$. El cociente $D/(E\sqrt V)$ pasa de 2.58 a 2.84 entre extremos. La escala
se alcanza: durante la primera mitad de las fases siguen accesibles desde $s$
los bloques mayores, que juntos contienen $\Theta(E)$ arcos.

**Dinic en embudo y capas: $O(V^2 E)$.** Las capacidades y los grados no garantizan
una red unitaria. La cota general, válida también para la escalera, admite menos
de $V$ fases de costo $O(VE)$: cada aumento satura algún arco del grafo de niveles
y recorre a lo sumo $V-1$ arcos; los punteros avanzan $O(E)$ veces por fase.
Aquí $E=O(V)$, así que también da $O(V^3)$. En el embudo $D/(V^2E)$ baja de
0.00860 a 0.0000499; en capas, de 0.00220 a 0.0000127. En capas incluso baja
$D$ al pasar de 194 a 386 vértices: la segunda red termina en una sola fase.

**FIFO en las tres familias: $O(V^3)$.** Las alturas solo suben y están acotadas
por $2V-1$, por lo que $H=O(V^2)$. En una pasada se atiende a los que estaban
en cola al empezar, con a lo sumo un empuje no saturante por turno. Sin subidas,
la altura máxima activa disminuye o la cola se vacía; sus aumentos se pagan con
los incrementos de altura, incluidos los colectivos. Hay $O(V^2)$ pasadas.
Los empujes saturantes y recorridos con arista actual cuestan $O(VE)$: para
volver a saturar en el mismo sentido se necesita un empuje inverso y una subida.
Se suman $O(V)$ búsquedas globales de costo $O(V+E)$ y hasta $O(V^2)$ barridos
de gap de costo $O(V)$ cada uno. Todo cabe en la cota cúbica, pues en las tres
familias $E=O(V)$ incluso contando arcos paralelos.

Entre el primer y el último tamaño, $P/V^3$ pasa de 0.0254 a 0.00000367 en
escaleras, de 0.00182 a 0.0000118 en embudos y de 0.00127 a 0.00000604 en
capas. También cae $H/V^2$: de 0.125 a 0.00278, de 0.0932 a 0.00707 y de
0.0244 a 0.00208, respectivamente. Las heurísticas hicieron a lo sumo tres
búsquedas globales dobles y dos barridos por red. Estos cocientes describen
las instancias medidas; con una sola red por tamaño no se estima el peor caso
ni el promedio de las familias aleatorias.
