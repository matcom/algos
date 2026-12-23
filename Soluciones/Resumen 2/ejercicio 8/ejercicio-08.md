# Ejercicio 8 · Dinic contra push-relabel FIFO: contados, cronometrados y comparados con sus cotas

**[implementar y medir]** · capítulos 13 (§8, §9, §11, §12) y 14 (§6 a §9, §11) · Resumen de la Parte II

> Corre Dinic (capítulo 13, §8) y push-relabel FIFO con relabel global y gap (capítulo 14, §9 y §11) sobre tres familias: las escaleras bipartitas del capítulo 13, §12, el embudo del capítulo 14, §11, y redes en capas al azar. Cuenta fases y aristas examinadas en Dinic, y empujes y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para cada familia y cada algoritmo, di cuál de las cotas $O(E\sqrt V)$, $O(V^2E)$ y $O(V^3)$ se aplica y qué tan cerca queda lo medido. Informa los tiempos también, y explica por qué los conteos son más fiables que los segundos para comparar con las cotas.

Qué hay aquí y cómo se sabe que es cierto:

- **282 corridas** (3 algoritmos × 94 instancias: 6 escaleras, 40 embudos y 48 capas), en [`ejercicio_08_resultados.csv`](ejercicio_08_resultados.csv). Cada una pasó, antes de contarse, por un oráculo ajeno (el Dinic en C de `scipy`), un certificado propio (flujo válido y corte de la misma capacidad: por dualidad débil, el flujo es máximo) y la verificación de **todas las cotas de los capítulos contra lo contado**. Si un conteo hubiera violado una cota demostrada, el experimento se habría detenido: sería un error mío o del libro. No se detuvo.
- Los conteos salen de las versiones instrumentadas; los milisegundos, de versiones **sin contadores** que dejan exactamente la misma red residual y las mismas alturas (comprobado en las 282 corridas). Así los segundos no incluyen el costo de contar.
- Los contadores mismos se validaron contra dos reimplementaciones independientes (un Dinic con pila explícita y un FIFO escrito aparte), y la batería de 29 pruebas se probó con errores plantados (§7).
- Entorno: Python 3.12.3 · Linux x86_64 · 1 núcleo(s) (sin control sobre otras cargas de la máquina). Los conteos no dependen de él; los segundos sí, y la §6 lo muestra.

## Respuestas

| familia | algoritmo | cotas que se aplican | cotas que no | lo medido, en el mayor tamaño | pendiente log-log: medida / de la cota |
|---|---|---|---|---|---|
| **escaleras** ($V$ hasta 1 058; $E \approx 2V$) | **Dinic** | $O(E\sqrt V)$, porque la red es unitaria, y $O(V^2E)$ (que con $E = \Theta(V)$ es $O(V^3)$) | — | fases $= k$, el 0,48 de $2\sqrt V + 1$; aristas examinadas $= 2{,}85\,E\sqrt V$, el 0,28 de la cota explícita | 1,54 / 1,54 para $E\sqrt V$ |
| | **FIFO + heur.** | $O(V^3)$ (y $O(V^2E)$) | $O(E\sqrt V)$: ningún capítulo la demuestra para push-relabel | trabajo $= 1{,}8 \cdot 10^{-5}\,V^3$; ningún empuje no saturante | 1,11 / 3 |
| **embudo** ($V$ hasta 800; $E \approx 4{,}2V$) | **Dinic** | $O(V^2E)$ (con $E = \Theta(V)$, también $O(V^3)$) | $O(E\sqrt V)$: capacidades hasta 100, la red no es unitaria | 3 a 6 fases contra $V - 1 = 799$; examinadas $= 4{,}0 \cdot 10^{-5}$ de la cota explícita | 1,01 / 3,01 |
| | **FIFO + heur.** | $O(V^3)$ | $O(E\sqrt V)$ | trabajo $= 9{,}5 \cdot 10^{-5}\,V^3$; altura ganada: el 0,51 de su cota | 1,02 / 3 |
| **capas** ($V$ hasta 402; $E \approx V^{1{,}5}/2$) | **Dinic** | $O(V^2E)$, que aquí es $O(V^{3{,}5})$: **no** se reduce a $V^3$ | $O(E\sqrt V)$ (no unitaria); $O(V^3)$ no es cota de Dinic en los capítulos | 1 fase desde $w = 12$ (hasta 3 con $w$ chico); examinadas $= 4{,}0 \cdot 10^{-5}$ de la cota explícita | 1,48 / 3,54 |
| | **FIFO + heur.** | $O(V^3)$ | $O(E\sqrt V)$ | trabajo $= 5{,}7 \cdot 10^{-4}\,V^3$; altura ganada: $\approx 0{,}5$ de su cota | 1,50 / 3 |

**Lo esencial, en cuatro líneas.**

1. **Dinic en las escaleras es el único caso donde la cota del propio algoritmo se toca.** Las fases quedan a un factor 2 de $2\sqrt V + 1$ y las aristas examinadas a un factor 3,6 de la cota explícita, con la **misma pendiente** que $E\sqrt V$. En las otras dos familias la cota que se aplica, $V^2E$, queda cuatro o cinco órdenes de magnitud por encima de lo medido.
2. **Para FIFO, $V^3$ queda lejos en las tres familias** (de $10^{-5}$ a $10^{-1}$), pero **dos cosas que las demostraciones acotan sí se acercan a su cota**: la altura total ganada ($\approx 0{,}5$ de $(2V-1)(V-2)$ en el embudo y en las capas) y, sin heurísticas, los recorridos de listas (0,36 a 0,47 de $4VE$). Lo que domina el trabajo del FIFO en estas redes ralas es $O(VE)$, no $O(V^3)$.
3. **Las heurísticas no bajan la altura total, bajan el número de subidas**: la altura ganada es prácticamente la misma con y sin ellas (630 153 contra 651 211 en el embudo, 121 161 contra 124 048 en las capas), pero el número de subidas cae de $0{,}69\,V^2$ a unas 3 o 4 por vértice (3,9 $V$ en el embudo, 2,8 $V$ en las capas). Y en las escaleras *empeoran* el trabajo (+31 %).
4. **Los conteos sirven para comparar con una cota; los segundos no.** Con el mismo trabajo, el tiempo varió ×1,7 sin ninguna carga y hasta ×4,5 con otro proceso; el costo por unidad de trabajo va de 74 a 444 ns; y en el embudo el algoritmo que hace menos trabajo (FIFO + heur.) es el que **tarda más** en los cinco tamaños.

---

## 0. Qué se cuenta, exactamente

### 0.1 Las tres familias

Se usan las generadoras de los capítulos, sin cambiar su comportamiento. Las semillas son de texto (`"ej08/familia/tamaño/instancia"`), así que son las mismas redes en toda máquina.

| familia | parámetro | tamaños ($V$) | $E$ | instancias por tamaño | de dónde |
|---|---|---|---|---:|---|
| escaleras | $k$ escaleras de largo $1, \dots, k$; $V = k^2 + k + 2$ | $k = 4, 8, 12, 16, 24, 32$: 22, 74, 158, 274, 602, 1 058 | 36 a 2 080 | 1 (determinista) | cap. 13, §12: `escalera` y `red_bipartita` |
| embudo | $V$ | 50, 100, 200, 400, 800 | 208 a 3 398 (media) | 8 | cap. 14, §11: `embudo` y `aleatoria` (capacidades hasta 100) |
| capas | $k = w$ capas de $w$ vértices; $V = w^2 + 2$ | $w = 4, 6, 8, 12, 16, 20$: 18, 38, 66, 146, 258, 402 | 33 a 3 857 (media) | 8 | cap. 13, §8: `red_en_capas`, arista con probabilidad 1/2, capacidades hasta 10 |

Qué cosas de la forma importan para lo que sigue, y se **verifican con código** (`es_unitaria`) en vez de afirmarse:

- Las escaleras son una **red unitaria** en el sentido del §12: capacidades 1, sin aristas paralelas ni antiparalelas, y cada vértice distinto de $s$ y $t$ con una sola arista de entrada (los $x$) o una sola de salida (los $y$). El embudo y las capas **no** lo son.
- $E/V$ vale $1{,}97$ en las escaleras ($k = 32$), $4{,}25$ en el embudo ($V = 800$), y en las capas $E \approx V^{1{,}5}/2$ (3 857 contra $402^{1{,}5}/2 = 4\,030$). Esto decide si $V^2E$ se reduce a $V^3$: sí en las dos primeras, no en la tercera.

### 0.2 Dinic: fases y aristas examinadas

Es el Dinic del §8, con el puntero `it[u]`. Una **fase** es una BFS que llega a $t$ (como en el libro: `len(distancias)`), y la BFS final, la que no llega, no es una fase pero su costo se cuenta. Se cuenta por fase:

| contador | qué es |
|---|---|
| `dist` | distancia de $s$ a $t$ al empezar la fase |
| `aug` | aumentos: llamadas de `empujar` desde $s$ que devuelven flujo |
| `bfs` | aristas examinadas por la BFS: cada vértice que sale de la cola examina todas sus posiciones (también las de capacidad residual 0) |
| `dfs` | aristas examinadas por `empujar`: una por cada vuelta de su `while` |
| `avances` | de las `dfs`, las que avanzan el puntero |
| `en_camino` | de las `dfs`, las que mandan flujo y **no** avanzan el puntero: un aumento de largo $\ell$ aporta $\ell$ |
| `llamadas` | las veces que `empujar` entra a un vértice nuevo (los "pasos" del Lema 4) |

Siempre `dfs` $=$ `avances` $+$ `en_camino` y `en_camino` $= \ell \cdot$ `aug`; ambas identidades se verifican en cada fase de cada corrida. Las **aristas examinadas** son $\texttt{bfs} + \texttt{dfs}$, sumadas sobre las fases y la BFS final. Es también el "trabajo" de Dinic.

### 0.3 Push-relabel FIFO: empujes, subidas de altura y trabajo

Es la descarga con cola FIFO y arista actual del §9. Un vértice que se reetiqueta vuelve al final de la cola aunque le quede exceso. Las dos heurísticas están escritas como en `mayor_etiqueta` del libro (§10-§11): **relabel global** al empezar y cada $V$ reetiquetados locales (altura $=$ distancia residual a $t$, o $V +$ distancia a $s$, o $2V - 1$), y **gap** tras cada reetiquetado (si la altura que se deja queda vacía, todo lo que está entre ella y $V$ sube a $V + 1$). Se mide también el FIFO **puro** como referencia, que es el de la demostración de $O(V^3)$.

- **Empujes**: saturantes (`sat`) y no saturantes (`nosat`). Los $E_s$ empujes de la inicialización van aparte (`init`) y se suman a los saturantes al comparar con la cota.
- **Subidas de altura.** El §11 pide leer "reetiquetado" como *cualquier subida de altura*, y así se cuenta, con dos medidas: el **número de subidas** (reetiquetados locales + vértices que sube cada relabel global + vértices que sube cada gap) y la **altura ganada**, la suma de lo que subió cada vértice. Las demostraciones de §6 a §9 acotan la segunda: ninguna altura pasa de $2V - 1$, así que la suma es a lo sumo $(2V-1)(V-2) < 2V^2$. Cada subida sube al menos 1, así que el número de subidas es a lo sumo la altura ganada (se verifica).
- **Trabajo**: todo lo que cuesta tiempo y que $O(V^3)$ acota: empujes $+$ `init` $+$ posiciones que deja atrás la arista actual (`avances`) $+$ posiciones leídas al reetiquetar (`esc_reetiq`) $+$ aristas leídas por las BFS globales (`bfs_glob`) $+$ $V$ por cada gap (`esc_gap`, porque el gap del libro recorre los $V$ vértices).

### 0.4 Los segundos

Son el **mejor de 3** corridas de la versión sin contadores (`dinic_libro`, el código del libro tal cual, y `fifo_limpio`), con el recolector de basura apagado. Para cada instancia se exige que la versión limpia deje la misma red residual (y las mismas alturas) que la instrumentada. En las tablas, `ms` es la media sobre las instancias del tamaño.

## 1. Las cotas, con sus hipótesis y sus constantes

Para comparar un conteo con una cota hace falta la cota **con constantes**, no solo su orden. Estas son las que se verifican contra cada instancia (las que son del libro, con su sección; las constantes de los recorridos son las que se obtienen siguiendo sus demostraciones):

| cantidad | cota explícita | de dónde | hipótesis |
|---|---|---|---|
| fases de Dinic | $\le V - 1$ | cap. 13, §9: la distancia crece en cada fase | ninguna |
| fases de Dinic | $< 2\sqrt V + 1$ | cap. 13, §12 | **red unitaria** |
| aristas examinadas por fase | BFS $\le 2E$; DFS $\le 2E + \ell A$, con $A \le E$ aumentos y $\ell \le V - 1$ | Lema 4: cada aumento satura una arista del grafo de niveles; una arista y su inversa no pueden estar las dos en él | ninguna |
| aristas examinadas por fase, unitaria | $\le 5E$ | los caminos usan aristas distintas: $\ell A \le E$ | **red unitaria** |
| aristas examinadas en total | $(V-1)\bigl(4E + (V-1)E\bigr) + 2E$ $\;[O(V^2E)]$; $5E(2\sqrt V + 1) + 2E$ $\;[O(E\sqrt V)]$ | producto de lo anterior por las fases, más la BFS final | la segunda: unitaria |
| empujes saturantes | $< (2V - 1)E$ | cap. 14, §7 | ninguna |
| empujes no saturantes de FIFO | $< 4V^3$ | cap. 14, §9; con heurísticas, por herencia (§11) | ninguna |
| altura total ganada | $\le (2V - 1)(V - 2)$ | cap. 14, §6, leído como "cualquier subida" (§11) | ninguna |
| posiciones de la arista actual | $\le 4VE$ | la arista actual de $u$ pasa por sus posiciones una vez por "época" y $u$ cambia de altura a lo sumo $2V - 1$ veces | ninguna |
| posiciones leídas al reetiquetar | $\le 2E(2V - 1)$ | idem | ninguna |
| BFS globales; gaps | $\le 2E$ por llamada y a lo sumo $1 + \lfloor \text{reetiq} / V \rfloor$ llamadas; $V$ por gap y gaps $\le$ reetiquetados | §11 | ninguna |

### 1.1 Qué cota se aplica a qué

- **$O(V^2E)$** es la de Dinic en general (§11), sin hipótesis. Se aplica a las tres familias.
- **$O(E\sqrt V)$** exige una red unitaria. Se aplica solo a las escaleras, y `es_unitaria` lo comprueba para cada tamaño. A push-relabel no se aplica: los capítulos no la demuestran para él.
- **$O(V^3)$** es la de FIFO (§9) y, según el §11, la heredan las heurísticas (lo que se verifica en cada corrida). **No** es una cota de Dinic en los capítulos. Pero cuando $E = O(V)$, como en las escaleras y en el embudo, $V^2E = O(V^3)$, y entonces sí vale para Dinic *como consecuencia*. En las capas, con $E \approx V^{1{,}5}/2$, $V^2E \approx V^{3{,}5}/2$ es **peor** que $V^3$ y no se reduce a ella.
- $O(V^2E)$ también cubre a push-relabel (es la cota del genérico, §8), pero como $E \ge V - 1$ es siempre igual o más floja que $V^3$.

### 1.2 Contrapunto: la hipótesis "unitaria" no es un adorno

La *forma* de las escaleras (cada vértice con una sola arista de entrada) no basta; hacen falta las capacidades 1. La **columna** $s \to 1 \to 2 \to \cdots \to m$, con capacidad $m$ en cada arista de la columna y una arista $j \to t$ de capacidad 1 por vértice, tiene una sola entrada por vértice, igual que las escaleras, pero sus capacidades no son 1. Dinic necesita una fase por cada $j$ (la distancia a $t$ sube 1 cada vez), y se toca la cota general $V - 1$ mientras $2\sqrt V + 1$ se rompe por mucho:

| $m$ | $V$ | $E$ | fases | $V-1$ | $2\sqrt V+1$ | examinadas | examinadas / $E\sqrt V$ | examinadas / $V^2E$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 10 | 16 | 8 | 9 | 7,3 | 478 | 9,4 | 0,299 |
| 16 | 18 | 32 | 16 | 17 | 9,5 | 1 914 | 14,1 | 0,185 |
| 32 | 34 | 64 | 32 | 33 | 12,7 | 7 666 | 20,5 | 0,104 |
| 64 | 66 | 128 | 64 | 65 | 17,2 | 30 690 | 29,5 | 0,055 |
| 128 | 130 | 256 | 128 | 129 | 23,8 | 122 818 | 42,1 | 0,028 |

(`test_hipotesis_unitaria_es_necesaria`). Las aristas examinadas no son del orden $E\sqrt V$ (el cociente crece de 9 a 42), ni cerca de $V^2E$ (baja de 0,30 a 0,03): aquí la que se toca es la cota de las *fases*.

## 2. Escaleras bipartitas

![Escalera, fases y aristas examinadas](ejercicio-08-fig-escaleras.png)

*Figura 1. Izquierda: una escalera de largo 4. La fase 1 empareja las diagonales (naranja) y deja libres $x_1$ y $y_4$; el único camino de aumento (rojo) alterna entre las verticales y esas diagonales recorridas al revés, y tiene $2m + 1 = 9$ aristas contando $s$ y $t$. Centro: las fases medidas ($= k$) siguen a $\sqrt V$ y quedan a un factor un poco mayor que 2 de la cota de §12. Derecha: aristas examinadas sobre $E\sqrt V$, que se mantiene entre 2,8 y 3,0 mientras $V$ crece de 22 a 1 058.*

**Dinic.**

| $V$ | $E$ | fases | cota de fases | aristas examinadas | examinadas / $E\sqrt V$ | examinadas / cota explícita | ms |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 22 | 36 | 4 | $2\sqrt V + 1 = 10,4$ | 493 | 2,920 | 0,254 | 0,07 |
| 74 | 136 | 8 | $2\sqrt V + 1 = 18,2$ | 3 485 | 2,979 | 0,275 | 0,44 |
| 158 | 300 | 12 | $2\sqrt V + 1 = 26,1$ | 11 101 | 2,944 | 0,279 | 1,08 |
| 274 | 528 | 16 | $2\sqrt V + 1 = 34,1$ | 25 453 | 2,912 | 0,279 | 4,02 |
| 602 | 1 176 | 24 | $2\sqrt V + 1 = 50,1$ | 82 813 | 2,870 | 0,279 | 8,28 |
| 1 058 | 2 080 | 32 | $2\sqrt V + 1 = 66,1$ | 192 461 | 2,845 | 0,278 | 17,42 |

La estructura de la familia explica el número de fases: la fase 1 empareja todo con caminos de largo 3 salvo un par por escalera, y cada fase siguiente tiene **exactamente un** camino de aumento, el de la escalera de largo $m$, de largo $2m + 1$ (`test_escaleras_un_camino_de_aumento_por_fase`). Hay $k$ fases y $k \approx \sqrt V$, a un factor 2 de la cota $2\sqrt V + 1$, que no puede bajar más: $V = k^2 + k + 2$ da $k < \sqrt V$.

El costo es del orden de la cota $E\sqrt V$, no una cota floja: el cociente a $E\sqrt V$ no crece (2,85 a 2,98), la cota explícita de la demostración es solo 3,6 veces mayor que lo medido (el 0,25 a 0,28), y las dos pendientes coinciden (1,54). En cambio $V^2E$ queda a $8{,}3 \cdot 10^{-5}$. Por cada arista, Dinic examina 92,5 posiciones a $k = 32$, el 69 % en las BFS: una BFS completa por cada una de las 32 fases.

**FIFO con relabel global y gap.**

| $V$ | $E$ | saturantes | no saturantes | subidas (local + global + gap) | altura ganada | sat. / cota | no sat. / $4V^3$ | altura / cota | trabajo / $V^3$ | ms |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 22 | 36 | 60 | 0 | 40 (20 + 20 + 0) | 70 | 0,045 | 0 | 0,081 | 0,026 | 0,07 |
| 74 | 136 | 236 | 0 | 208 (74 + 134 + 0) | 3 444 | 0,014 | 0 | 0,325 | $3{,}3 \cdot 10^{-3}$ | 0,59 |
| 158 | 300 | 540 | 0 | 448 (158 + 290 + 0) | 6 786 | $6{,}5 \cdot 10^{-3}$ | 0 | 0,138 | $7{,}7 \cdot 10^{-4}$ | 0,72 |
| 274 | 528 | 946 | 0 | 794 (274 + 520 + 0) | 33 884 | $3{,}7 \cdot 10^{-3}$ | 0 | 0,228 | $2{,}6 \cdot 10^{-4}$ | 2,04 |
| 602 | 1 176 | 2 162 | 0 | 1 754 (602 + 1 152 + 0) | 28 080 | $1{,}7 \cdot 10^{-3}$ | 0 | 0,039 | $5{,}5 \cdot 10^{-5}$ | 3,24 |
| 1 058 | 2 080 | 3 822 | 0 | 3 110 (1 058 + 2 052 + 0) | 173 992 | $9{,}9 \cdot 10^{-4}$ | 0 | 0,078 | $1{,}8 \cdot 10^{-5}$ | 6,21 |

Con capacidades 1 y exceso entero $\ge 1$, $\min(\text{exceso}, \text{cap}) = \text{cap} = 1$ siempre: **todo empuje satura**, y la cota $4V^3$ de los no saturantes es vacía (se asegura en cada corrida de esta familia). El trabajo queda en $1{,}8 \cdot 10^{-5}V^3$ con pendiente 1,11. La altura ganada es el 0,078 de su cota: el 99 % la pone el relabel global (solo 2 llamadas, que suben casi todos los vértices desde 0 hasta su distancia) y nunca hay un gap.

**Con y sin heurísticas.** Aquí las heurísticas **no ayudan**:

| $V$ | empujes: puro | con heur. | subidas: puro | con heur. | trabajo: puro | con heur. | ms: puro | con heur. |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 22 | 38 | 60 | 32 | 40 | 244 | 276 | 0,07 | 0,07 |
| 74 | 142 | 236 | 128 | 208 | 1 000 | 1 346 | 0,27 | 0,59 |
| 158 | 310 | 540 | 288 | 448 | 2 268 | 3 038 | 0,59 | 0,72 |
| 274 | 542 | 946 | 512 | 794 | 4 048 | 5 303 | 1,80 | 2,04 |
| 602 | 1 198 | 2 162 | 1 152 | 1 754 | 9 144 | 12 053 | 2,26 | 3,24 |
| 1 058 | 2 110 | 3 822 | 2 048 | 3 110 | 16 288 | 21 330 | 4,59 | 6,21 |

A $V = 1\,058$ el FIFO puro hace 16 288 unidades de trabajo y 4,59 ms; con heurísticas, 21 330 y 6,21 ms (+31 % y +35 %). Los flujos son de una unidad y el puro apenas reetiqueta (la altura ganada es $\approx E$); el relabel global paga una BFS entera (el 39 % del trabajo) para ahorrar subidas que no iban a ocurrir.

<details>
<summary>FIFO puro en las escaleras</summary>

| $V$ | $E$ | saturantes | no saturantes | subidas (local + global + gap) | altura ganada | sat. / cota | no sat. / $4V^3$ | altura / cota | trabajo / $V^3$ | ms |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 22 | 36 | 38 | 0 | 32 (32 + 0 + 0) | 35 | 0,031 | 0 | 0,041 | 0,023 | 0,07 |
| 74 | 136 | 142 | 0 | 128 (128 + 0 + 0) | 135 | $8{,}9 \cdot 10^{-3}$ | 0 | 0,013 | $2{,}5 \cdot 10^{-3}$ | 0,27 |
| 158 | 300 | 310 | 0 | 288 (288 + 0 + 0) | 299 | $4{,}1 \cdot 10^{-3}$ | 0 | $6{,}1 \cdot 10^{-3}$ | $5{,}8 \cdot 10^{-4}$ | 0,59 |
| 274 | 528 | 542 | 0 | 512 (512 + 0 + 0) | 527 | $2{,}3 \cdot 10^{-3}$ | 0 | $3{,}5 \cdot 10^{-3}$ | $2{,}0 \cdot 10^{-4}$ | 1,80 |
| 602 | 1 176 | 1 198 | 0 | 1 152 (1 152 + 0 + 0) | 1 175 | $1{,}1 \cdot 10^{-3}$ | 0 | $1{,}6 \cdot 10^{-3}$ | $4{,}2 \cdot 10^{-5}$ | 2,26 |
| 1 058 | 2 080 | 2 110 | 0 | 2 048 (2 048 + 0 + 0) | 2 079 | $6{,}0 \cdot 10^{-4}$ | 0 | $9{,}3 \cdot 10^{-4}$ | $1{,}4 \cdot 10^{-5}$ | 4,59 |

</details>

## 3. El embudo

**Dinic.**

| $V$ | $E$ | fases | cota de fases | aristas examinadas | examinadas / $V^2 E$ | examinadas / cota explícita | ms |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 208 | 4,4 (máx. 6) | $V - 1 = 49$ | 3 987 | $7{,}7 \cdot 10^{-3}$ | $9{,}5 \cdot 10^{-3}$ | 0,45 |
| 100 | 423 | 3,6 (máx. 5) | $V - 1 = 99$ | 6 945 | $1{,}6 \cdot 10^{-3}$ | $2{,}1 \cdot 10^{-3}$ | 0,64 |
| 200 | 848 | 3,2 (máx. 4) | $V - 1 = 199$ | 12 618 | $3{,}7 \cdot 10^{-4}$ | $4{,}4 \cdot 10^{-4}$ | 0,98 |
| 400 | 1 698 | 4,0 (máx. 5) | $V - 1 = 399$ | 30 345 | $1{,}1 \cdot 10^{-4}$ | $1{,}4 \cdot 10^{-4}$ | 2,77 |
| 800 | 3 398 | 4,1 (máx. 6) | $V - 1 = 799$ | 62 371 | $2{,}9 \cdot 10^{-5}$ | $4{,}0 \cdot 10^{-5}$ | 6,16 |

No es unitaria, así que solo se aplica $V^2E$ (y, como $E \approx 4{,}2V$, también $V^3$). Dinic hace entre 2 y 6 fases en cualquier instancia (contra $V - 1$ hasta 799) y las aristas examinadas crecen con pendiente 1,01: casi proporcionales a $E$, unas 18 por arista a $V = 800$. La cota explícita queda a $4{,}0 \cdot 10^{-5}$.

**FIFO con relabel global y gap.**

| $V$ | $E$ | saturantes | no saturantes | subidas (local + global + gap) | altura ganada | sat. / cota | no sat. / $4V^3$ | altura / cota | trabajo / $V^3$ | ms |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 208 | 74 | 98 | 196 (79 + 84 + 33) | 2 475 | $5{,}1 \cdot 10^{-3}$ | $2{,}5 \cdot 10^{-4}$ | 0,533 | 0,030 | 0,50 |
| 100 | 423 | 154 | 203 | 403 (164 + 172 + 68) | 10 179 | $2{,}7 \cdot 10^{-3}$ | $6{,}1 \cdot 10^{-5}$ | 0,530 | $8{,}0 \cdot 10^{-3}$ | 0,78 |
| 200 | 848 | 330 | 449 | 845 (347 + 361 + 138) | 40 363 | $1{,}3 \cdot 10^{-3}$ | $1{,}7 \cdot 10^{-5}$ | 0,523 | $2{,}0 \cdot 10^{-3}$ | 1,35 |
| 400 | 1 698 | 662 | 950 | 1 740 (738 + 730 + 273) | 163 426 | $6{,}9 \cdot 10^{-4}$ | $4{,}4 \cdot 10^{-6}$ | 0,521 | $5{,}1 \cdot 10^{-4}$ | 3,07 |
| 800 | 3 398 | 1 353 | 2 001 | 3 103 (1 469 + 1 448 + 186) | 651 211 | $3{,}0 \cdot 10^{-4}$ | $1{,}1 \cdot 10^{-6}$ | 0,514 | $9{,}5 \cdot 10^{-5}$ | 6,67 |

**Con y sin heurísticas** (la comparación que hace el §11 del capítulo 14):

| $V$ | empujes: puro | con heur. | subidas: puro | con heur. | trabajo: puro | con heur. | ms: puro | con heur. |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 1 984 | 172 | 1 595 | 196 | 29 325 | 2 870 | 5,22 | 0,50 |
| 100 | 8 471 | 357 | 6 918 | 403 | 128 199 | 5 770 | 16,73 | 0,78 |
| 200 | 33 991 | 780 | 28 056 | 845 | 521 054 | 11 978 | 56,01 | 1,35 |
| 400 | 130 354 | 1 612 | 109 348 | 1 740 | 2 024 387 | 24 980 | 255,65 | 3,07 |
| 800 | 521 815 | 3 354 | 438 820 | 3 103 | 8 125 803 | 47 118 | 1 055,78 | 6,67 |

El FIFO puro hace $1{,}43$ a $1{,}55\,V^2$ operaciones (empujes + subidas; $1{,}50\,V^2$ a $V = 800$): lo mismo que el libro mide para mayor etiqueta. Con las heurísticas son 7,4 a 8,4 **por vértice** (el libro dice 8 a 15): a $V = 800$ pasa de 8,1 millones de unidades de trabajo a 47 mil (172 veces menos) y de 1 056 ms a 6,7 ms. El número de subidas cae de 438 820 a 3 103, pero la **altura ganada** casi no cambia (630 153 contra 651 211, ambas $\approx V^2$): los vértices terminan en las mismas alturas, solo que llegan de un salto.

## 4. Redes en capas al azar

**Dinic.**

| $V$ | $E$ | fases | cota de fases | aristas examinadas | examinadas / $V^2 E$ | examinadas / cota explícita | ms |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 18 | 33 | 1,4 (máx. 2) | $V - 1 = 17$ | 207 | 0,020 | 0,027 | 0,03 |
| 38 | 103 | 1,4 (máx. 3) | $V - 1 = 37$ | 610 | $4{,}2 \cdot 10^{-3}$ | $7{,}8 \cdot 10^{-3}$ | 0,07 |
| 66 | 235 | 1,1 (máx. 2) | $V - 1 = 65$ | 1 588 | $1{,}6 \cdot 10^{-3}$ | $1{,}9 \cdot 10^{-3}$ | 0,19 |
| 146 | 810 | 1 | $V - 1 = 145$ | 4 216 | $2{,}4 \cdot 10^{-4}$ | $3{,}2 \cdot 10^{-4}$ | 0,48 |
| 258 | 1 951 | 1 | $V - 1 = 257$ | 10 448 | $8{,}1 \cdot 10^{-5}$ | $9{,}9 \cdot 10^{-5}$ | 1,05 |
| 402 | 3 857 | 1 | $V - 1 = 401$ | 21 916 | $3{,}5 \cdot 10^{-5}$ | $4{,}0 \cdot 10^{-5}$ | 2,24 |

Una observación de estas instancias, no un teorema: **desde $w = 12$ Dinic hace una sola fase** en las 24 instancias; con $w$ chico hace hasta 3. En una red por capas todos los caminos de $s$ a $t$ miden lo mismo ($k + 1$ aristas), y con la densidad de $1/2$ el flujo bloqueante del grafo de niveles ya es máximo. Por eso el costo es una BFS más un DFS ($\approx 5{,}7$ posiciones por arista a $w = 20$) y la pendiente (1,48) es la de $E$, no la de $V$. La cota general $V - 1$ fases queda a $2{,}5 \cdot 10^{-3}$ y $V^2E$ a $4{,}0 \cdot 10^{-5}$.

**FIFO con relabel global y gap.**

| $V$ | $E$ | saturantes | no saturantes | subidas (local + global + gap) | altura ganada | sat. / cota | no sat. / $4V^3$ | altura / cota | trabajo / $V^3$ | ms |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 18 | 33 | 13 | 27 | 32 (10 + 18 + 4) | 150 | 0,023 | $1{,}8 \cdot 10^{-3}$ | 0,516 | 0,064 | 0,04 |
| 38 | 103 | 36 | 54 | 68 (18 + 40 + 10) | 546 | $8{,}7 \cdot 10^{-3}$ | $4{,}1 \cdot 10^{-4}$ | 0,540 | 0,021 | 0,10 |
| 66 | 235 | 93 | 107 | 177 (46 + 84 + 47) | 3 403 | $4{,}4 \cdot 10^{-3}$ | $1{,}2 \cdot 10^{-4}$ | 0,541 | $8{,}9 \cdot 10^{-3}$ | 0,24 |
| 146 | 810 | 168 | 188 | 332 (68 + 192 + 72) | 11 387 | $1{,}3 \cdot 10^{-3}$ | $2{,}6 \cdot 10^{-5}$ | 0,526 | $2{,}6 \cdot 10^{-3}$ | 0,52 |
| 258 | 1 951 | 317 | 299 | 613 (138 + 315 + 160) | 42 861 | $4{,}5 \cdot 10^{-4}$ | $6{,}3 \cdot 10^{-6}$ | 0,519 | $1{,}1 \cdot 10^{-3}$ | 1,14 |
| 402 | 3 857 | 592 | 510 | 1 141 (253 + 588 + 300) | 124 048 | $2{,}5 \cdot 10^{-4}$ | $2{,}8 \cdot 10^{-6}$ | 0,515 | $5{,}7 \cdot 10^{-4}$ | 2,50 |

**Con y sin heurísticas:**

| $V$ | empujes: puro | con heur. | subidas: puro | con heur. | trabajo: puro | con heur. | ms: puro | con heur. |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 18 | 102 | 40 | 78 | 32 | 739 | 236 | 0,11 | 0,04 |
| 38 | 457 | 90 | 336 | 68 | 4 277 | 633 | 0,58 | 0,10 |
| 66 | 3 381 | 200 | 2 532 | 177 | 40 586 | 1 771 | 4,91 | 0,24 |
| 146 | 11 466 | 356 | 9 276 | 332 | 222 230 | 4 817 | 21,42 | 0,52 |
| 258 | 45 152 | 616 | 36 392 | 613 | 1 160 449 | 11 370 | 100,79 | 1,14 |
| 402 | 135 012 | 1 102 | 109 089 | 1 141 | 4 381 033 | 25 702 | 384,60 | 2,50 |

A $V = 402$ el FIFO puro hace 4,38 millones de unidades de trabajo (385 ms) y con heurísticas 25 702 (2,5 ms): 170 veces menos trabajo. Las subidas bajan de 109 089 a 1 141 (96 veces) y la altura ganada se queda igual (121 161 contra 124 048).

**Por qué el FIFO puro tiene pendiente 2,8 a 2,9 aquí y no por acercarse a $V^3$.** Descomponiendo el trabajo a $V = 402$: los empujes son el 3 % y los no saturantes están a $4 \cdot 10^{-4}$ de su cota $4V^3$; el 97 % son recorridos de listas, y esos sí están a **0,47 de su cota $4VE$**. Los reetiquetados crecen como $V^{2{,}4}$, pero cada uno recorre una lista de grado medio $2E/V \approx 19$ que crece como $V^{0{,}5}$: $V^{2{,}4} \cdot V^{0{,}5} \approx V^{2{,}9}$. La cota que se acerca es $O(VE)$, que en esta familia es $V^{2{,}5}$; la pendiente local de 2,9 es de rango chico (18 a 402) y no puede sostenerse más allá, porque $4VE \sim V^{2{,}5}$ la frena. Es el ejemplo de por qué conviene mirar el *cociente a la cota explícita* y no solo la pendiente.

<details>
<summary>FIFO puro en el embudo y en las capas</summary>

Embudo:

| $V$ | $E$ | saturantes | no saturantes | subidas (local + global + gap) | altura ganada | sat. / cota | no sat. / $4V^3$ | altura / cota | trabajo / $V^3$ | ms |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 208 | 883 | 1 101 | 1 595 (1 595 + 0 + 0) | 2 418 | 0,052 | $2{,}4 \cdot 10^{-3}$ | 0,525 | 0,265 | 5,22 |
| 100 | 423 | 4 403 | 4 068 | 6 918 (6 918 + 0 + 0) | 9 926 | 0,057 | $1{,}2 \cdot 10^{-3}$ | 0,515 | 0,134 | 16,73 |
| 200 | 848 | 18 053 | 15 938 | 28 056 (28 056 + 0 + 0) | 39 325 | 0,058 | $5{,}3 \cdot 10^{-4}$ | 0,503 | 0,068 | 56,01 |
| 400 | 1 698 | 69 360 | 60 993 | 109 348 (109 348 + 0 + 0) | 158 049 | 0,053 | $2{,}5 \cdot 10^{-4}$ | 0,500 | 0,033 | 255,65 |
| 800 | 3 398 | 279 274 | 242 541 | 438 820 (438 820 + 0 + 0) | 630 153 | 0,053 | $1{,}2 \cdot 10^{-4}$ | 0,498 | 0,016 | 1 055,78 |

Capas:

| $V$ | $E$ | saturantes | no saturantes | subidas (local + global + gap) | altura ganada | sat. / cota | no sat. / $4V^3$ | altura / cota | trabajo / $V^3$ | ms |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 18 | 33 | 30 | 72 | 78 (78 + 0 + 0) | 130 | 0,083 | $6{,}2 \cdot 10^{-3}$ | 0,504 | 0,281 | 0,11 |
| 38 | 103 | 152 | 305 | 336 (336 + 0 + 0) | 473 | 0,068 | $4{,}2 \cdot 10^{-3}$ | 0,482 | 0,227 | 0,58 |
| 66 | 235 | 1 198 | 2 184 | 2 532 (2 532 + 0 + 0) | 3 236 | 0,058 | $2{,}6 \cdot 10^{-3}$ | 0,512 | 0,200 | 4,91 |
| 146 | 810 | 4 206 | 7 260 | 9 276 (9 276 + 0 + 0) | 10 688 | 0,039 | $1{,}2 \cdot 10^{-3}$ | 0,507 | 0,141 | 21,42 |
| 258 | 1 951 | 17 272 | 27 879 | 36 392 (36 392 + 0 + 0) | 41 623 | 0,029 | $6{,}6 \cdot 10^{-4}$ | 0,503 | 0,112 | 100,79 |
| 402 | 3 857 | 53 428 | 81 585 | 109 089 (109 089 + 0 + 0) | 121 161 | 0,024 | $4{,}3 \cdot 10^{-4}$ | 0,503 | 0,094 | 384,60 |

</details>

## 5. Qué tan cerca queda lo medido

![Lo contado contra las cotas, en log-log](ejercicio-08-fig-conteos.png)

*Figura 2. Aristas examinadas (Dinic) y trabajo (FIFO) contra $V$, con la media y la banda mínimo-máximo de las instancias, y las cotas explícitas (rojo) y $V^3$ (punteada). La leyenda trae la pendiente medida de cada serie.*

**Pendientes.** Pendiente log-log de lo medido contra $V$, frente a la de la cota evaluada en las mismas instancias:

| familia | algoritmo | cantidad | cota | pendiente medida (todos / 3 mayores) | pendiente de la cota | medido / cota, mayor tamaño |
|---|---|---|---|---:|---:|---:|
| escaleras | Dinic | aristas examinadas | $E\sqrt V$ | 1,54 / 1,50 | 1,54 | 2,845 |
| escaleras | Dinic | aristas examinadas | $V^2E$ | 1,54 / 1,50 | 3,04 | $8{,}3 \cdot 10^{-5}$ |
| escaleras | FIFO puro | trabajo | $V^3$ | 1,08 / 1,03 | 3,00 | $1{,}4 \cdot 10^{-5}$ |
| escaleras | FIFO + heur. | trabajo | $V^3$ | 1,11 / 1,03 | 3,00 | $1{,}8 \cdot 10^{-5}$ |
| embudo | Dinic | aristas examinadas | $V^2E$ | 1,01 / 1,15 | 3,01 | $4{,}0 \cdot 10^{-5}$ |
| embudo | FIFO puro | trabajo | $V^3$ | 2,02 / 1,98 | 3,00 | 0,016 |
| embudo | FIFO + heur. | trabajo | $V^3$ | 1,02 / 0,99 | 3,00 | $9{,}5 \cdot 10^{-5}$ |
| capas | Dinic | aristas examinadas | $V^2E$ | 1,48 / 1,63 | 3,54 | $4{,}0 \cdot 10^{-5}$ |
| capas | FIFO puro | trabajo | $V^3$ | 2,80 / 2,94 | 3,00 | 0,094 |
| capas | FIFO + heur. | trabajo | $V^3$ | 1,50 / 1,65 | 3,00 | $5{,}7 \cdot 10^{-4}$ |

Las pendientes de las cotas son 3,0 para $V^3$, 3,04 y 3,01 para $V^2E$ en las familias con $E = \Theta(V)$, y 3,54 en las capas. Lo medido es menor o igual en todos los casos y, en la mayoría, mucho menor. Las dos excepciones de cercanía son Dinic en las escaleras (misma pendiente que $E\sqrt V$) y el FIFO puro en las capas, que ya se explicó.

![Medido sobre cota](ejercicio-08-fig-cotas.png)

*Figura 3. Cada cantidad contada sobre su cota explícita, en el mayor tamaño de cada familia (el peor de las instancias). La línea roja es la cota.*

**Cociente a la cota explícita**, en el mayor tamaño:

| cantidad | escaleras ($V = 1 058$) | embudo ($V = 800$) | capas ($V = 402$) |
|---|---:|---:|---:|
| Dinic: fases / cota ($2\sqrt V + 1$ si es unitaria, $V - 1$ si no) | 0,484 | $7{,}5 \cdot 10^{-3}$ | $2{,}5 \cdot 10^{-3}$ |
| Dinic: examinadas / cota explícita (de $E\sqrt V$ si es unitaria, de $V^2E$ si no) | 0,278 | $4{,}0 \cdot 10^{-5}$ | $4{,}0 \cdot 10^{-5}$ |
| FIFO puro: saturantes / $(2V-1)E$ | $6{,}0 \cdot 10^{-4}$ | 0,053 | 0,024 |
| FIFO puro: no saturantes / $4V^3$ | 0 | $1{,}2 \cdot 10^{-4}$ | $4{,}3 \cdot 10^{-4}$ |
| FIFO puro: altura ganada / $(2V-1)(V-2)$ | $9{,}3 \cdot 10^{-4}$ | 0,498 | 0,503 |
| FIFO puro: recorridos de la arista actual / $4VE$ | $8{,}6 \cdot 10^{-4}$ | 0,359 | 0,469 |
| FIFO puro: trabajo / $V^3$ | $1{,}4 \cdot 10^{-5}$ | 0,016 | 0,094 |
| FIFO + heur.: saturantes / $(2V-1)E$ | $9{,}9 \cdot 10^{-4}$ | $3{,}0 \cdot 10^{-4}$ | $2{,}5 \cdot 10^{-4}$ |
| FIFO + heur.: no saturantes / $4V^3$ | 0 | $1{,}1 \cdot 10^{-6}$ | $2{,}8 \cdot 10^{-6}$ |
| FIFO + heur.: altura ganada / $(2V-1)(V-2)$ | 0,078 | 0,514 | 0,515 |
| FIFO + heur.: recorridos de la arista actual / $4VE$ | $6{,}4 \cdot 10^{-4}$ | $1{,}6 \cdot 10^{-3}$ | $1{,}9 \cdot 10^{-3}$ |
| FIFO + heur.: trabajo / $V^3$ | $1{,}8 \cdot 10^{-5}$ | $9{,}5 \cdot 10^{-5}$ | $5{,}7 \cdot 10^{-4}$ |

Cómo leerlo, por familia:

- **Escaleras.** Lo único cerca de una cota es Dinic: fases 0,48 y examinadas 0,28 de las cotas de §12. FIFO está a $10^{-3}$ a $10^{-5}$ de casi todo (la excepción es la altura ganada con heurísticas, 0,078), y sus no saturantes son exactamente 0.
- **Embudo y capas.** Dinic está por debajo del 1 % de sus cotas. En FIFO hay una cantidad que **sí** llega: la altura ganada, 0,50 (puro) y 0,51 (con heurísticas) de $(2V-1)(V-2)$. Quiere decir que los vértices acaban, en promedio, en altura $\approx V$, lo que es lo que hay que subir para devolver el exceso a $s$, y las demostraciones lo acotan por $2V$. Y los recorridos de listas del FIFO puro llegan a 0,36 y 0,47 de su cota.
- **$V^3$ no se prueba con estas redes.** Lo que hace crecer a $V^3$ es $E = \Theta(V^2)$ (la cota de los recorridos es $VE$), y las tres familias son ralas ($E \approx 2V$, $4V$, $V^{1{,}5}/2$). El cociente $\text{trabajo}/V^3$ del FIFO puro baja con $V$ en las dos familias aleatorias (0,27 a 0,016 en el embudo y 0,28 a 0,094 en las capas), y no se estabiliza: de estos datos no se puede decir que la constante de $V^3$ sea ajustada ni que no lo sea.

## 6. Los segundos, y por qué los conteos son más fiables

![Costo por operación y repeticiones](ejercicio-08-fig-tiempos.png)

*Figura 4. Izquierda: nanosegundos por unidad de trabajo contada en cada familia y tamaño. Derecha: el mismo trabajo ejecutado 15 veces, solo (verde) y con otro proceso gastando el procesador (rojo), relativo a la mediana de las corridas sin carga; debajo, el trabajo contado, que es idéntico en las dos.*

Los milisegundos de las versiones sin contadores están en las tablas de cada familia (columna `ms`), y los de FIFO puro, con heurísticas y Dinic juntos, aquí:

<details>
<summary>Milisegundos por familia, y cuánto cuesta contar</summary>

Escaleras:

| $V$ | Dinic | FIFO puro | FIFO + heur. | contar cuesta: Dinic | contar cuesta: FIFO + heur. |
|---:|---:|---:|---:|---:|---:|
| 22 | 0,07 | 0,07 | 0,07 | ×0,88 | ×1,12 |
| 74 | 0,44 | 0,27 | 0,59 | ×0,73 | ×1,41 |
| 158 | 1,08 | 0,59 | 0,72 | ×1,34 | ×1,34 |
| 274 | 4,02 | 1,80 | 2,04 | ×0,99 | ×0,87 |
| 602 | 8,28 | 2,26 | 3,24 | ×1,25 | ×1,50 |
| 1 058 | 17,42 | 4,59 | 6,21 | ×1,43 | ×1,37 |

Embudo:

| $V$ | Dinic | FIFO puro | FIFO + heur. | contar cuesta: Dinic | contar cuesta: FIFO + heur. |
|---:|---:|---:|---:|---:|---:|
| 50 | 0,45 | 5,22 | 0,50 | ×1,39 | ×1,30 |
| 100 | 0,64 | 16,73 | 0,78 | ×1,28 | ×1,39 |
| 200 | 0,98 | 56,01 | 1,35 | ×1,25 | ×1,29 |
| 400 | 2,77 | 255,65 | 3,07 | ×1,18 | ×1,37 |
| 800 | 6,16 | 1 055,78 | 6,67 | ×1,13 | ×1,30 |

Capas:

| $V$ | Dinic | FIFO puro | FIFO + heur. | contar cuesta: Dinic | contar cuesta: FIFO + heur. |
|---:|---:|---:|---:|---:|---:|
| 18 | 0,03 | 0,11 | 0,04 | ×1,25 | ×1,49 |
| 38 | 0,07 | 0,58 | 0,10 | ×1,19 | ×1,30 |
| 66 | 0,19 | 4,91 | 0,24 | ×1,22 | ×1,32 |
| 146 | 0,48 | 21,42 | 0,52 | ×1,15 | ×1,37 |
| 258 | 1,05 | 100,79 | 1,14 | ×1,21 | ×1,36 |
| 402 | 2,24 | 384,60 | 2,50 | ×1,25 | ×1,42 |

La columna "contar cuesta" es el tiempo de la versión instrumentada sobre el de la limpia: la mediana, en las corridas de $\ge 1$ ms, es ×1,21 para Dinic y ×1,32 a ×1,36 para FIFO, con extremos de ×0,75 a ×2,14. Medir los segundos con los contadores puestos habría distorsionado a los dos algoritmos de forma distinta.

</details>

Un conteo es una cantidad que la demostración acota; un tiempo es esa cantidad multiplicada por un costo por paso, más ruido. Cuatro razones concretas, con los datos de este ejercicio:

**1. El costo por paso no es constante.** Tiempo sobre trabajo contado, en las 282 corridas: de 74 a 176 ns por unidad en Dinic (mediana 105) y de 84 a 444 en FIFO (mediana 126 a 129). Una cota $O(V^3)$ dice cuántos pasos, no cuántos nanosegundos, y el factor que los separa cambia con el algoritmo, la familia y el tamaño (Fig. 4, izquierda). Una consecuencia: en las escaleras a $V = 1\,058$, Dinic hace 9,0 veces el trabajo de FIFO + heur., pero tarda solo 2,8 veces más. El conteo exagera la diferencia $\times 3{,}2$.

**2. El ganador por conteo y por reloj puede ser distinto.** Entre Dinic y FIFO + heurísticas, en el embudo:

| $V$ | trabajo: Dinic | trabajo: FIFO + heur. | menos trabajo | ms: Dinic | ms: FIFO + heur. | más rápido |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | 3 987 | 2 870 | FIFO + heur. | 0,45 | 0,50 | Dinic ← |
| 100 | 6 945 | 5 770 | FIFO + heur. | 0,64 | 0,78 | Dinic ← |
| 200 | 12 618 | 11 978 | FIFO + heur. | 0,98 | 1,35 | Dinic ← |
| 400 | 30 345 | 24 980 | FIFO + heur. | 2,77 | 3,07 | Dinic ← |
| 800 | 62 371 | 47 118 | FIFO + heur. | 6,16 | 6,67 | Dinic ← |

FIFO + heur. hace entre 5 y 28 % menos trabajo en los cinco tamaños, y Dinic es entre 8 y 27 % más rápido en los cinco. (En las escaleras aparece una marca en $V = 74$; es una medición atípica, 0,59 ms cuando el FIFO puro, con 26 % menos trabajo, tarda 0,27, y no la cuento.) Un conteo no se convierte en segundos con un factor fijo, porque cada algoritmo paga distinto cada paso: Dinic recorre listas y hace recursión; FIFO reetiqueta y escribe en estructuras auxiliares. El capítulo 14, §11 lo anticipa: en Python, push-relabel con heurísticas "no le gana con claridad a Dinic", el cociente "cambia con la carga de la máquina" y cada relabel global es una BFS completa (aquí es el 29 a 45 % del trabajo del FIFO con heurísticas).

**3. Con el mismo trabajo, los segundos varían, y varían mucho cuando la máquina está ocupada.** Se ejecutó 15 veces el mismo cómputo (versión limpia) en cinco casos, solos y con otro proceso compitiendo (esta máquina tiene un solo núcleo); el conteo se verificó idéntico en cada pareja:

| caso | condición | trabajo contado | ms: mínimo | mediana | máximo | mediana / mediana sola |
|---|---|---:|---:|---:|---:|---:|
| Dinic, embudo 200 | sola | 11 777 | 0,98 | 1,10 | 1,58 | ×1,00 |
| Dinic, embudo 200 | con carga | 11 777 | 0,95 | 4,97 | 5,71 | ×4,50 |
| FIFO puro, embudo 200 | sola | 523 902 | 57,37 | 60,58 | 80,94 | ×1,00 |
| FIFO puro, embudo 200 | con carga | 523 902 | 111,92 | 118,42 | 167,81 | ×1,95 |
| FIFO + heur., embudo 200 | sola | 16 027 | 1,76 | 1,94 | 2,35 | ×1,00 |
| FIFO + heur., embudo 200 | con carga | 16 027 | 1,68 | 1,81 | 6,44 | ×0,93 |
| Dinic, escaleras 24 | sola | 82 813 | 4,99 | 5,65 | 8,49 | ×1,00 |
| Dinic, escaleras 24 | con carga | 82 813 | 14,92 | 15,70 | 16,27 | ×2,78 |
| FIFO + heur., escaleras 24 | sola | 12 053 | 2,70 | 3,10 | 3,40 | ×1,00 |
| FIFO + heur., escaleras 24 | con carga | 12 053 | 3,01 | 7,33 | 7,79 | ×2,37 |

Solos, el *mismo* trabajo de Dinic en las escaleras ($k = 24$, 82 813 aristas) tardó entre 4,99 y 8,49 ms (×1,7). Con otro proceso, la mediana se multiplicó por 4,5, 2,8, 2,4 y 1,95 en cuatro casos, y por **0,93** en el quinto (FIFO + heur., embudo 200), cuyo máximo casi se triplicó (6,44 contra 2,35 ms). Ni el mínimo ni la mediana son confiables bajo carga; el conteo no se movió.

**4. Los valores atípicos aparecen aun sin querer, en la tabla principal.** En las escaleras, Dinic a $V = 274$ tardó 4,02 ms para 25 453 unidades: 158 ns por unidad, contra 97, 100 y 90 de sus vecinos ($V = 158$, 602 y 1 058). Con el mejor de 3 y el recolector apagado. Y no hay forma de saberlo mirando solo los segundos; con los conteos, el punto cae donde debe.

**Qué sí dicen los segundos.** Que lo contado es lo que cuesta, a un factor de 2 a 3,5 (los 74 a 444 ns): sirven para comprobar que el conteo no ignora un costo escondido (por ejemplo, el relabel global o el gap), no para compararse con una cota. Y no se pueden comparar con los de otra máquina, otro lenguaje o la misma máquina otro día; los conteos sí, bit a bit.

## 7. Casos de prueba y cómo correrlos

```
python ejercicio_08_medir.py     # el experimento completo (2 min 15 s); reescribe los dos CSV
python ejercicio_08_figuras.py   # regenera las cuatro figuras desde los CSV
python test_ejercicio_08.py      # 29 pruebas (30 s), sin dependencias salvo numpy y scipy
pytest test_ejercicio_08.py      # las mismas, con pytest
```

| tema | pruebas | qué respaldan |
|---|---|---|
| familias | `test_escaleras_como_en_el_capitulo_13`, `test_escaleras_un_camino_de_aumento_por_fase`, `test_es_unitaria_distingue_las_tres_familias`, `test_es_unitaria_cada_condicion_por_separado`, `test_embudo_y_capas_cumplen_su_estructura`, `test_instancias_deterministas` | $V = k^2 + k + 2$, $k$ fases con distancias $3, 5, 7, \dots, 2k + 1$; cada cláusula de "unitaria" se rompe por separado; las semillas son estables |
| respuestas | `test_oraculo_exhaustivo_en_redes_chicas`, `test_oraculo_scipy_en_tamanos_medios`, `test_versiones_limpias_son_el_mismo_algoritmo`, `test_invariantes_en_cada_operacion` | los tres algoritmos contra los $2^{V-2}$ cortes y contra `scipy`; el invariante $h(u) \le h(v) + 1$ y compañía tras **cada** operación |
| contadores | `test_contadores_de_dinic_contra_el_iterativo`, `test_contadores_de_fifo_contra_la_referencia`, `test_identidades_entre_contadores`, `test_conteos_son_deterministas`, `test_el_csv_se_reproduce_desde_cero` | cada contador por fase igual al de un Dinic de pila escrito aparte; los del FIFO puro iguales a los de un FIFO de referencia, en cientos de redes; el CSV se recalcula y coincide |
| cotas | `test_las_cotas_valen_sobre_redes_al_azar_y_unitarias`, `test_cotas_sobre_las_instancias_medidas_chicas`, `test_escaleras_tocan_la_cota_de_fases_salvo_un_factor_2`, `test_escaleras_examinadas_son_del_orden_de_E_raiz_V`, `test_hipotesis_unitaria_es_necesaria`, `test_en_unitarias_el_fifo_no_hace_empujes_no_saturantes`, `test_la_altura_total_casi_toca_su_cota` | todas las cotas de la §1 sobre 500 redes al azar (250 unitarias); los hallazgos de las §2 y §5 |
| datos | `test_dinic_una_fase_en_capas_grandes`, `test_el_ganador_por_conteo_y_por_reloj_no_coincide_en_el_embudo`, `test_los_conteos_son_identicos_con_y_sin_carga`, `test_pendiente_y_formatos` | las afirmaciones de §4 y §6 que salen de los CSV, y las funciones que arman las tablas |
| mutación | `test_control_el_codigo_original_no_dispara_ninguna_alarma`, `test_mutantes_se_detectan_por_el_canal_esperado`, `test_mutante_equivalente_el_relabel_global_nunca_baja_alturas` | los errores plantados de abajo |

**¿La batería detecta errores?** Se plantaron ocho errores en una copia del código y se contó cuántas corridas dispara cada canal (153 redes chicas; 306 corridas de FIFO, 153 de Dinic). Ninguno pasa en silencio, y cada uno se ve por el canal que el capítulo anticipa:

| error plantado | valor distinto del oráculo | invariante de altura (vigilancia) | no termina | invariante de fases | contadores |
|---|---:|---:|---:|---:|---:|
| control: el código original | 0 | 0 | 0 | 0 | 0 |
| M1 Dinic avanza el puntero tras empujar (cap. 13, §10) | **0** | 0 | 0 | **59** | 0 |
| M2 FIFO no vuelve a la cola al reetiquetar | 176 | 230 | 0 | 0 | 135 |
| M3 el gap sin tope superior | **0** | **11** | 0 | 0 | 0 |
| M4 subir no reinicia la arista actual | 0 | 0 | **230** | 0 | 0 |
| M5 $h(s) = 3$ en vez de $V$ (cap. 14, §5) | **12** (de 306: 3,9 %) | 306 | 0 | 0 | 55 |
| M7 el relabel global mira `cap[k]` en vez de `cap[k ^ 1]` | 79 | 142 | 0 | 0 | 0 |
| C1 Dinic deja de contar las posiciones que mandan flujo | 0 | 0 | 0 | 0 | 125 |
| C2 FIFO intercambia saturantes y no saturantes | 0 | 0 | 0 | 0 | 121 |

Las lecciones de los capítulos reaparecen medidas: **M1** deja el valor siempre correcto y solo el invariante de las fases lo delata (§10 del capítulo 13); **M3** también deja el valor correcto y solo la vigilancia lo ve; **M5** es el error silencioso del capítulo 14, §5: falla el valor en 3,9 % de las corridas; **M4** no termina. Los errores en **los contadores** (C1, C2) no cambian ninguna respuesta; solo los atrapan las identidades entre contadores y las reimplementaciones independientes, que son justo lo que protege las cifras de este documento.

Un noveno mutante, quitar la guarda `nv > h[v]` del relabel global, **no se detecta, y no es una falla de la batería**: es un mutante *equivalente*. El lema del §11 dice que el relabel global nunca baja una altura, así que la guarda siempre es cierta cuando `nv ≠ h[v]`. Poner `assert nv >= h[v]` en esa línea no salta en ninguna corrida (`test_mutante_equivalente_...`): es evidencia empírica del lema.

<details>
<summary>Salida de <code>python test_ejercicio_08.py</code></summary>

```
ok    test_contadores_de_dinic_contra_el_iterativo
ok    test_contadores_de_fifo_contra_la_referencia
ok    test_conteos_son_deterministas
ok    test_control_el_codigo_original_no_dispara_ninguna_alarma
ok    test_cotas_sobre_las_instancias_medidas_chicas
ok    test_dinic_una_fase_en_capas_grandes
ok    test_el_csv_se_reproduce_desde_cero
ok    test_el_ganador_por_conteo_y_por_reloj_no_coincide_en_el_embudo
ok    test_embudo_y_capas_cumplen_su_estructura
ok    test_en_unitarias_el_fifo_no_hace_empujes_no_saturantes
ok    test_es_unitaria_cada_condicion_por_separado
ok    test_es_unitaria_distingue_las_tres_familias
ok    test_escaleras_como_en_el_capitulo_13
ok    test_escaleras_examinadas_son_del_orden_de_E_raiz_V
ok    test_escaleras_tocan_la_cota_de_fases_salvo_un_factor_2
ok    test_escaleras_un_camino_de_aumento_por_fase
ok    test_hipotesis_unitaria_es_necesaria
ok    test_identidades_entre_contadores
ok    test_instancias_deterministas
ok    test_invariantes_en_cada_operacion
ok    test_la_altura_total_casi_toca_su_cota
ok    test_las_cotas_valen_sobre_redes_al_azar_y_unitarias
ok    test_los_conteos_son_identicos_con_y_sin_carga
ok    test_mutante_equivalente_el_relabel_global_nunca_baja_alturas
ok    test_mutantes_se_detectan_por_el_canal_esperado
ok    test_oraculo_exhaustivo_en_redes_chicas
ok    test_oraculo_scipy_en_tamanos_medios
ok    test_pendiente_y_formatos
ok    test_versiones_limpias_son_el_mismo_algoritmo

29 de 29 pruebas pasan
```

</details>

<details>
<summary>Salida de <code>python ejercicio_08_medir.py</code>: cotas, costo por unidad, fiabilidad</summary>

```
Entorno: Python 3.12.3 · Linux x86_64 · 1 núcleo(s)
===== cotas =====
escaleras dinic     cota E√V  pendiente  1.54 (3 mayores  1.50) cota  1.54  medido/cota 2.845e+00  fases/cota 0.484  examinadas/cota explícita 2.785e-01
escaleras dinic     cota V²E  pendiente  1.54 (3 mayores  1.50) cota  3.04  medido/cota 8.266e-05  fases/cota 0.030  examinadas/cota explícita 8.251e-05
escaleras fifo      cota V³   pendiente  1.08 (3 mayores  1.03) cota  3.00  medido/cota 1.375e-05  nosat/4V³ 0.00e+00  sat/cota 6.00e-04  altura/cota 0.001
escaleras fifo_heur cota V³   pendiente  1.11 (3 mayores  1.03) cota  3.00  medido/cota 1.801e-05  nosat/4V³ 0.00e+00  sat/cota 9.89e-04  altura/cota 0.078
embudo    dinic     cota V²E  pendiente  1.01 (3 mayores  1.15) cota  3.01  medido/cota 4.028e-05  fases/cota 0.008  examinadas/cota explícita 4.018e-05
embudo    fifo      cota V³   pendiente  2.02 (3 mayores  1.98) cota  3.00  medido/cota 1.630e-02  nosat/4V³ 1.22e-04  sat/cota 5.34e-02  altura/cota 0.498
embudo    fifo_heur cota V³   pendiente  1.02 (3 mayores  0.99) cota  3.00  medido/cota 9.492e-05  nosat/4V³ 1.05e-06  sat/cota 3.05e-04  altura/cota 0.514
capas     dinic     cota V²E  pendiente  1.48 (3 mayores  1.63) cota  3.54  medido/cota 4.039e-05  fases/cota 0.002  examinadas/cota explícita 4.019e-05
capas     fifo      cota V³   pendiente  2.80 (3 mayores  2.94) cota  3.00  medido/cota 9.358e-02  nosat/4V³ 4.28e-04  sat/cota 2.40e-02  altura/cota 0.503
capas     fifo_heur cota V³   pendiente  1.50 (3 mayores  1.65) cota  3.00  medido/cota 5.732e-04  nosat/4V³ 2.84e-06  sat/cota 2.52e-04  altura/cota 0.515

===== costo por unidad de trabajo (ns): mínimo, mediana, máximo =====
Dinic                            73.7  105.2  176.2
FIFO puro                        84.0  125.5  444.5
FIFO + relabel global + gap      85.6  128.9  441.8
```

</details>

## 8. Qué no dice este ejercicio

- **Pendientes de 5 o 6 tamaños no son asintóticas.** Sirven para comparar con la pendiente de la cota y mostrar la distancia, no para afirmar un orden. El caso de las capas (§4) muestra cómo una pendiente local puede engañar.
- **Las familias son ralas.** Ninguna hace $E = \Theta(V^2)$, que es donde $V^3$ y $V^2E$ importan. Cuán ajustada es la cota $V^3$ de FIFO queda sin responder con estos datos.
- **Ocho instancias por tamaño** en las familias aleatorias. Las tablas dan medias, y los cocientes a cotas, el peor de las ocho. Las bandas de la Figura 2 son mínimo y máximo, no intervalos de confianza.
- **La elección de cómo escalar las capas** ($k = w$) cambia las pendientes (con $w$ fijo y $k$ creciente, $E = \Theta(V)$ y todo sería más ralo). Se eligió $k = w$ para que la familia crezca en las dos direcciones.
- **Los segundos son de una máquina de un solo núcleo y sin control sobre otras cargas**, con Python. La fiabilidad medida en la §6 es la de esa máquina; lo que importa es la conclusión cualitativa (el factor por paso no es constante y el ruido es grande), no los milisegundos.
- **El relabel global y el gap están escritos como los del libro** (el gap recorre los $V$ vértices por hueco). Una implementación con cubetas por altura cambiaría el costo del gap (hoy entre 0 y 1,2 % del trabajo), no los conteos de empujes ni de subidas.

## 9. Archivos de este ejercicio

| archivo | contenido |
|---|---|
| `ejercicio-08.md` | este documento |
| `ejercicio_08.py` | las familias, Dinic y FIFO instrumentados y limpios, certificados, oráculos y cotas explícitas |
| `ejercicio_08_medir.py` | el experimento, las verificaciones y las tablas |
| `ejercicio_08_figuras.py` | las cuatro figuras (desde los CSV) |
| `test_ejercicio_08.py` | las 29 pruebas, con las reimplementaciones independientes y los errores plantados |
| `ejercicio_08_resultados.csv` | 282 filas: todos los conteos, la versión limpia y la instrumentada |
| `ejercicio_08_fiabilidad.csv` | las 15 corridas repetidas de cada caso, con y sin carga |
| `ejercicio-08-fig-escaleras.png`, `-fig-conteos.png`, `-fig-cotas.png`, `-fig-tiempos.png` | Figuras 1 a 4 |
