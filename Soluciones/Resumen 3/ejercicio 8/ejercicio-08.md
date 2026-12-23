# Ejercicio 8 — Branch and bound para vertex cover mínimo, con dos cotas

> **Enunciado** (Resumen de la Parte III, ejercicios, #8, *implementar y medir* ★; usa los capítulos 20, 21, 22).
> Escribe un branch and bound para vertex cover mínimo, que ramifica en una arista como `cover_k` y poda un nodo cuando lo elegido más una cota inferior del grafo que queda no mejora lo mejor visto. Usa dos cotas: el tamaño de un emparejamiento maximal del grafo que queda (21, lema 1), y el óptimo de la relajación lineal con `relajacion` del capítulo 22, §11.
> **(a)** Demuestra que las dos son cotas inferiores válidas, y que para todo emparejamiento $M$ de un grafo la relajación vale al menos $|M|$. **(b)** Demuestra que el algoritmo es exacto, adaptando el teorema 3 del capítulo 20 a minimizar. **(c)** Mide nodos y tiempo con cada cota en grafos al azar de 10 a 30 vértices, y di cuándo compensa la cota más fuerte su costo.

---

## 0. Resumen de resultados

| Parte | Resultado |
|---|---|
| **(a)** | Con $S$ lo ya elegido y $E'$ las aristas que $S$ no toca, todo cubrimiento que contiene a $S$ pesa al menos $\lvert S\rvert+\tau(E')$ (lema A). Entonces $\lvert M\rvert\le\tau(E')$ por el lema 1 del cap. 21 y $\lceil\mathrm{LP}(E')\rceil\le\tau(E')$ por el lema 6 del cap. 22 y porque $\tau$ es entero. Además $\mathrm{LP}\ge\lvert M\rvert$ **para todo** emparejamiento $M$ (proposición A4), y para $M$ maximal $\mathrm{LP}\le2\lvert M\rvert$. |
| **(b)** | Teorema 3′: `vc_bb` devuelve $\tau(G)$ y un cubrimiento de ese tamaño, con cualquier cota válida. Corolario (proposición B2): si una cota es mayor o igual que otra en todo nodo, visita un subconjunto de sus nodos. Entonces $\text{nodos}(\mathrm{LP})\le\text{nodos}(\text{emparejamiento})\le\text{nodos}(\text{sin cota})$ **siempre**. |
| **(c)** | El LP visita entre $1{,}0$ y $17{,}8$ veces menos nodos en grafos al azar de 10 a 30 vértices, pero cada nodo le cuesta entre $147$ y $15\,272$ veces más: **en tiempo, el emparejamiento gana en todas las celdas medidas** (el LP es entre $124$ y $2\,178$ veces más lento). El LP compensa cuando el emparejamiento maximal es *estructuralmente* flojo: en la familia de copias de $P_4$ la ventaja en nodos crece como $2^{c+1}/(4c+1)$ y los tiempos se cruzan en $n\approx64$ vértices. |
| Extra | Con poda estricta (`>` en vez de `>=`) las dos cotas pierden **todo** el ahorro en esa familia (§5). Dos cotas falsas plantadas devuelven resultados incorrectos en $91$ y $108$ de $516$ grafos (§6). |

**Archivos de esta carpeta (los de este ejercicio).**

| Archivo | Contenido |
|---|---|
| `ejercicio_08.py` | `vc_bb`, las cotas, y las dos cotas falsas del §6. Reutiliza `cubrimiento_emparejamiento`, `relajacion` y `cover_k` de `ejercicio_01.py` sin tocarlas |
| `test_ejercicio_08.py` | 19 casos de prueba (§8); `salida_tests_08.txt` guarda la última corrida |
| `experimento_08.py`, `experimento_08_raiz.py` | los experimentos de (c), con semillas fijas; los datos quedan en `datos_08.json` |
| `figuras_08.py` | genera las seis figuras `fig-08-*.png` |

Todo corre con la biblioteca estándar (más `matplotlib` para las figuras). El LP usa las fracciones exactas del libro, así que ninguna decisión de poda depende de un `float`.

---

## 1. El algoritmo

Un **nodo** es un par $(S,E')$: $S$ son los vértices elegidos en el camino desde la raíz, y $E'$ son las aristas de $G$ que $S$ **no** toca. $E'$ es "el grafo que queda". La raíz es $(\varnothing,E)$ y una **hoja** es un nodo con $E'=\varnothing$: ahí $S$ es un cubrimiento.

```python
def vc_bb(aristas, cota=cota_emparejamiento, registro=None, podar=True, estricto=False):
    mejor = [math.inf, None]; nodos = [0]

    def rec(E, S, padre, etiqueta):
        nodos[0] += 1
        c = cota(E) if (E and podar) else 0
        if not E:                                   # hoja: S cubre todo
            if len(S) < mejor[0]:
                mejor[0], mejor[1] = len(S), set(S)
            return
        if podar and len(S) + c >= mejor[0]:        # lo elegido + cota no mejora
            return
        u, v = E[0]                                 # ramifica en la PRIMERA arista, como cover_k
        for x in (u, v):
            rec(quitar(E, x), S + [x], ...)         # quitar = la línea `resto` de cover_k

    rec(list(aristas), [], None, None)
    return mejor[0], mejor[1], nodos[0]
```

(El archivo tiene además el código para guardar el árbol en `registro`; aquí quedó solo lo que importa.)

**Decisiones de diseño**, todas con una razón:

* **Ramificación idéntica a `cover_k`.** Primera arista $\{u,v\}$ de la lista, primero la rama de $u$ y luego la de $v$. Cada rama quita las aristas que toca el vértice elegido. Así las cotas son lo único que cambia entre variantes, y las comparaciones del §4 y la proposición B2 son limpias.
* **`mejor` empieza en $\infty$.** "Lo mejor visto" no existe hasta llegar a la primera hoja. La primera inmersión tiene a lo sumo $\min(n,m)$ nodos (§3), así que `mejor` es finito muy pronto.
* **Se poda con `>=`.** "No mejora" significa $|S|+\text{cota}\ge\text{mejor}$: completar el nodo no puede dar *menos* que lo que ya tenemos. El §5 muestra que este detalle vale una exponencial.
* **La cota se calcula sobre $E'$, no sobre $G$.** Se calcula en cada nodo que no es hoja, también si `mejor` es todavía $\infty$ (no puede podar entonces, pero así el código y el registro son uniformes).
* **El LP se resuelve sobre los vértices que aún tienen alguna arista** (`compactar`). Los vértices aislados valen 0 en el óptimo y solo harían crecer el simplex; la §2 demuestra que no cambian el valor.
* **Se usa $\lceil\mathrm{LP}\rceil$.** Un cubrimiento tiene tamaño entero (§2). El §4 mide cuánto ayuda.

### Un ejemplo completo: $K_4$

![Árboles de B&B sobre K4](fig-08-1-arboles-k4.png)

*Figura 1. $K_4$ con aristas $01,02,03,12,13,23$. Cada nodo muestra $S$, cuántas aristas quedan y la comparación $|S|+\text{cota}$ contra `mejor` (rojo: poda; verde: hoja). Óptimo $=3$.*

Con el emparejamiento son 9 nodos y con el LP son 7; sin cota (`cota = 0`, solo se poda por $|S|\ge\text{mejor}$) son 15. Las dos cotas hacen lo mismo hasta que `mejor` vale 3. La diferencia está en un solo nodo, $S=\{1\}$: queda el triángulo $\{0,2,3\}$. Un emparejamiento maximal del triángulo tiene **1** arista (cota total $1+1=2<3$: hay que abrir el nodo), mientras que la relajación del triángulo vale $3/2$ y su techo es **2** ($1+2=3\ge3$: se poda). Por eso el árbol de la derecha no abre esa rama, que contenía dos nodos más.

---

## 2. (a) Las dos cotas son cotas inferiores válidas

Sea $\tau(H)$ el tamaño mínimo de un vertex cover del grafo $H$. Un nodo $(S,E')$ de la búsqueda *completa* el trabajo con cualquier cubrimiento $C$ de $G$ que contenga a $S$. Lo que la poda necesita es una cota inferior del tamaño de todos esos $C$.

**Lema A (lo que queda).** Si $C$ es un vertex cover de $G$ y $S\subseteq C$, entonces
$$|C|\;\ge\;|S|+\tau(E').$$

*Demostración.* Sea $\{u,v\}\in E'$. Como $S$ no toca esa arista, $u,v\notin S$. Pero $C$ la cubre, así que $u\in C$ o $v\in C$, y como no está en $S$, está en $C\setminus S$. Luego $C\setminus S$ cubre todas las aristas de $E'$, y por definición de $\tau$, $|C\setminus S|\ge\tau(E')$. Como $S\subseteq C$, $|C|=|S|+|C\setminus S|$. $\square$

Una **cota válida** es entonces una función $b$ de grafos en números tal que $b(E')\le\tau(E')$ para todo grafo $E'$. El lema A dice que $|S|+b(E')$ es una cota inferior del tamaño de todo cubrimiento que extiende a $S$.

### Cota 1: el emparejamiento maximal (cap. 21, lema 1)

**Proposición A1.** Sea $M$ el emparejamiento que arma `cubrimiento_emparejamiento` sobre $E'$. Entonces $|M|\le\tau(E')$.

*Demostración.* Las aristas de $M$ se toman de $E'$ y solo se agrega una cuando ninguno de sus extremos está ya en $C$, así que no comparten extremos: $M$ es un emparejamiento de $(V,E')$. Si $C'$ es un cubrimiento de $E'$, el lema 1 del cap. 21 da $|C'|\ge|M|$; en particular para uno mínimo. $\square$

(El paso que el capítulo avisa que se salta es la inyectividad de "arista $\mapsto$ extremo en $C'$", que usa que $M$ no tenga extremos compartidos. Se usa aquí en $E'$, no en $E$: es la razón por la que el emparejamiento se arma *de nuevo en cada nodo*.)

### Cota 2: la relajación lineal (cap. 22)

La relajación de $E'$ con pesos 1 es $\min\sum_v x_v$ sujeto a $x_u+x_v\ge1$ para $\{u,v\}\in E'$ y $0\le x_v\le1$.

**Proposición A2.** $\mathrm{LP}(E')\le\tau(E')$.

*Demostración* (lema 6 del cap. 22). El vector característico de un cubrimiento mínimo es factible (cada arista tiene un extremo con $x=1$) y vale $\tau(E')$. El mínimo sobre un conjunto que lo contiene no puede ser mayor. $\square$

**Proposición A3 (el techo).** $\lceil\mathrm{LP}(E')\rceil\le\tau(E')$.

*Demostración.* $\tau(E')$ es un entero mayor o igual que $\mathrm{LP}(E')$ (A2), y el menor entero mayor o igual que $\mathrm{LP}(E')$ es su techo. $\square$

**Los vértices aislados no importan.** La implementación llama a `relajacion` sobre los $k$ vértices que tienen alguna arista de $E'$, renumerados. Es legítimo: si $x$ es factible para $(V,E')$, poner en 0 las variables de los vértices aislados mantiene la factibilidad (no figuran en ninguna restricción de arista) y no aumenta el objetivo; y recíprocamente un $x$ factible para el grafo compactado se extiende con ceros. Los dos óptimos coinciden (`test_a_aislados_no_cambian_el_lp` lo comprueba con el simplex del libro en 80 grafos).

### La relajación vale al menos $|M|$, para **todo** emparejamiento $M$

**Proposición A4.** Si $M$ es un emparejamiento de un grafo $H$, entonces $\mathrm{LP}(H)\ge|M|$.

*Demostración.* Sea $x$ un punto factible cualquiera. Los extremos de las aristas de $M$ son todos distintos, así que
$$\sum_v x_v\;\ge\;\sum_{\{u,v\}\in M}(x_u+x_v)\;\ge\;\sum_{\{u,v\}\in M}1\;=\;|M|.$$
La primera desigualdad es porque cada vértice aparece a lo sumo una vez en el lado derecho (por ser $M$ un emparejamiento) y todos los $x_v\ge0$, así que los vértices que no están en $M$ solo agregan términos no negativos. La segunda es la restricción de cada arista. Como vale para todo punto factible, vale para el mínimo. $\square$

Esto es lo que se pidió, y se comprueba por fuerza bruta: `test_a_relajacion_vale_al_menos_cada_emparejamiento` enumera **todos** los emparejamientos de 120 grafos al azar y verifica $\mathrm{LP}\ge|M|$ en cada uno.

**Consecuencias, con números:**

1. $\lceil\mathrm{LP}\rceil\ge|M|$ siempre, porque $|M|$ es entero y $\mathrm{LP}\ge|M|$. **La cota del LP domina a la del emparejamiento en todo nodo.**
2. Si $M$ es *maximal*, además $\mathrm{LP}\le2|M|$: los extremos de $M$ forman un cubrimiento (si una arista no tocara a $V(M)$, se podría agregar a $M$) de tamaño $2|M|$, y su vector característico es factible. Es la misma cadena $|M|\le\mathrm{LP}\le\tau\le2|M|$ del teorema 2: **las dos cotas están a un factor 2 una de la otra**, no más.
3. Las dos desigualdades pueden ser estrictas, y cada extremo se alcanza:

| Grafo | $\lvert M\rvert$ | LP | $\lceil\mathrm{LP}\rceil$ | $\tau$ |
|---|:-:|:-:|:-:|:-:|
| camino $0\text{–}1\text{–}2\text{–}3$ con las aristas en el orden $12,01,23$ | 1 | 2 | 2 | 2 |
| triángulo $K_3$ | 1 | $3/2$ | 2 | 2 |
| ciclo $C_5$ (el ejercicio 1) | 2 | $5/2$ | 3 | 3 |

El camino muestra el factor 2 completo entre las dos cotas, y no por culpa de la paridad: es bipartito, así que el LP es exacto, pero el emparejamiento *maximal* que arma el goloso con ese orden tiene una sola arista aunque hay uno *máximo* de dos. Es el ingrediente de la familia $P_4$ del §4.

---

## 3. (b) El algoritmo es exacto

El teorema 3 del capítulo 20 dice que `mochila_bb` devuelve el valor óptimo, y su demostración tiene dos mitades: lo que guarda `mejor` es el valor de una solución factible (así que no pasa del óptimo), y el camino de una solución óptima o llega a su hoja o se interrumpe en un nodo podado, donde la cota garantiza que `mejor` ya alcanzaba el óptimo. La adaptación a minimizar invierte las desigualdades y cambia la forma del árbol.

**Antes, dos hechos de estructura.**

* *Terminación.* La primera arista $\{u,v\}$ de $E'$ no está tocada por $S$, así que $u,v\notin S$: cada rama agrega a $S$ un vértice nuevo, y además la arista elegida desaparece de $E'$. Por lo tanto la profundidad es a lo sumo $\min(n,m)$ y el árbol tiene a lo sumo $2^{n+1}-1$ nodos.
* *Las hojas son cubrimientos.* En una hoja $E'=\varnothing$, es decir, $S$ toca todas las aristas.

**Teorema 3′.** Con cualquier cota válida $b$, `vc_bb` devuelve $\tau(G)$, y un cubrimiento de ese tamaño.

*Demostración.* Sea $\mathrm{OPT}=\tau(G)$.

*(≥) Lo que guarda `mejor` es un cubrimiento.* `mejor` solo se actualiza en una hoja, con $|S|$ donde $S$ es un cubrimiento de $G$. Entonces el valor devuelto es el tamaño de un cubrimiento, y por tanto $\ge\mathrm{OPT}$. (Si $G$ tiene aristas, la primera inmersión llega a una hoja sin podar nada, porque mientras `mejor`$=\infty$ la poda no dispara, así que el valor es finito. Si no tiene, la raíz es hoja y devuelve $0=\tau$.)

*(≤) La búsqueda llega a un valor $\le\mathrm{OPT}$.* Sea $C^\*$ un cubrimiento óptimo, $|C^\*|=\mathrm{OPT}$. Construimos un camino desde la raíz por nodos $(S,E')$ con $S\subseteq C^\*$ (invariante). La raíz lo cumple ($S=\varnothing$). Si $(S,E')$ cumple el invariante y no es hoja, la arista de ramificación $\{u,v\}$ está en $E'$, así que, por el argumento con que se demostró el lema A (ninguno de los dos está en $S$ y $C^\*$ cubre la arista), $u\in C^\*$ o $v\in C^\*$, y el algoritmo explora **ambos** hijos si no se poda; el hijo cuyo vértice está en $C^\*$ cumple el invariante. Esto es lo que hace que no se pierda nada: no importa que las dos ramas se solapen (un cubrimiento que contiene a $u$ y a $v$ está en las dos), solo que alguna lo contenga.

Seguimos el camino mientras el algoritmo no pode. Hay dos casos:

1. *El camino llega a una hoja $(S,\varnothing)$ con $S\subseteq C^\*$.* El algoritmo actualiza `mejor` $\le|S|\le|C^\*|=\mathrm{OPT}$, y `mejor` solo baja.
2. *Algún nodo $(S,E')$ del camino se poda.* En ese momento, por la regla de poda, $|S|+b(E')\ge\text{mejor}$. Como $b$ es válida y por el lema A ($S\subseteq C^\*$),
$$\text{mejor}\;\le\;|S|+b(E')\;\le\;|S|+\tau(E')\;\le\;|C^\*|=\mathrm{OPT},$$
y `mejor` nunca sube.

En los dos casos el valor final es $\le\mathrm{OPT}$; con la mitad anterior, igual a $\mathrm{OPT}$. El cubrimiento guardado es el de la última actualización de `mejor`, que tiene ese tamaño. $\square$

**Lo que el teorema no dice.** Habla de la respuesta, no del tiempo: del tiempo lo único demostrado es $2^{n+1}-1$ nodos, cada uno con el costo de su cota. (Es lo mismo que cierra el §6 del cap. 20 para la mochila.) Tampoco depende de *qué* cota válida se use: lo que cambia entre las cotas es cuántos nodos se visitan, que es lo que mide (c). Y requiere que la cota sea **inferior**: el §6 muestra qué pasa si no.

### Más cota, a lo sumo los mismos nodos

**Proposición B2.** Sean $b_1,b_2$ cotas válidas con $b_1(E')\ge b_2(E')$ para todo $E'$. Con el mismo orden de ramificación, los nodos que visita `vc_bb` con $b_1$ son un subconjunto de los que visita con $b_2$.

*Demostración.* Ambas corridas recorren en preorden el mismo árbol sin podar $T$ y se saltan los subárboles que podan. Sea $m_i(t)$ el valor de `mejor` de la corrida $i$ al llegar al nodo $v_t$ de $T$ (en el orden del preorden). Por inducción sobre $t$ se prueba: **(I)** $m_1(t)=m_2(t)$ y **(II)** si $v_t$ está visitado por la corrida 1, también por la 2.

*(II).* Si la corrida 1 visita $v_t$, no podó a ninguno de sus ancestros $w$: $|S_w|+b_1(E'_w)<m_1(w)$. Como $m_1(w)=m_2(w)$ por (I) y $b_2\le b_1$, también $|S_w|+b_2(E'_w)<m_2(w)$, así que la corrida 2 no podó $w$ y llegó a $v_t$.

*(I).* Los dos valores solo cambian en hojas. Si ambas corridas visitan una hoja, la actualizan igual (por (I) tenían el mismo `mejor`). Queda el caso en que la corrida 2 visita una hoja que la 1 no visita: está dentro de un subárbol podado por la 1, con raíz $u$, que la corrida 1 podó con $|S_u|+b_1(E'_u)\ge m_1(u)=m_2(u)$. Toda hoja $(S,\varnothing)$ de ese subárbol extiende $S_u$, y por el lema A $|S|\ge|S_u|+\tau(E'_u)\ge|S_u|+b_1(E'_u)\ge m_2(u)\ge$ el `mejor` actual de la corrida 2 (que solo baja). La actualización exige $|S|<$ `mejor`, así que no ocurre. $\square$

**Corolario.** Como $\lceil\mathrm{LP}\rceil\ge\mathrm{LP}\ge|M|\ge0$ en todo nodo (§2), con todas las cotas válidas,
$$\text{nodos}(\lceil\mathrm{LP}\rceil)\;\le\;\text{nodos}(\mathrm{LP}\text{ sin techo})\;\le\;\text{nodos}(\text{emparejamiento})\;\le\;\text{nodos}(\text{sin cota}).$$
`test_monotonia_de_nodos` lo verifica en 300 grafos al azar, y `test_datos_medidos_coinciden_con_la_teoria` en **cada una** de las instancias medidas en (c). Y `LP con techo < LP sin techo` ocurre de verdad: el techo no es un adorno (en una corrida exploratoria con 389 grafos al azar, en 90 el techo evitó nodos; el §4 mide el efecto).

**Qué cambia entonces entre las cotas.** Nunca el resultado, y nunca "a peor" los nodos. Lo que queda abierto es el **tiempo**: cada nodo con la cota fuerte cuesta más. Es la pregunta (c).

---

## 4. (c) Medir

### Qué se mide

* **Nodos visitados** (el contador `nodos` de `vc_bb`) y **tiempo de pared** (`time.perf_counter`, una sola corrida por instancia, Python 3.12, un solo hilo). Solo importan las razones entre columnas, no los segundos absolutos.
* **Familias de grafos** (semillas fijas, `datos_08.json`): $G(n,p)$ **ralo** con $p=3/(n-1)$ (grado medio $\approx3$); $G(n,p)$ **medio** con $p=0{,}2$; **árboles** al azar (cada vértice se pega a uno anterior). Tamaños $n=10,15,20,25,30$, **8 instancias por celda** (**4** en $n=30$ del medio: el simplex exacto tarda allí del orden de un minuto por instancia, y 8 no cabían en una corrida).
* **Variantes**: sin cota (`cota=0`, se poda solo por $|S|\ge$ `mejor`; solo hasta $n=20$, porque después el árbol es demasiado grande), emparejamiento maximal, y LP con techo. En cada instancia las variantes **tienen que dar el mismo óptimo** (se comprueba con un `assert`; es el teorema 3′ puesto a prueba otra vez).

### Resultados

![Nodos visitados](fig-08-3-nodos.png)

*Figura 3. Nodos visitados (media de las instancias), escala logarítmica. El orden de las curvas es el del corolario del §3.*

**Grafos ralos, $G(n,3/(n-1))$**

| $n$ | aristas | OPT | nodos sin cota | nodos emp. | nodos LP | emp./LP | t emp. (s) | t LP (s) | t LP / t emp. |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 10 | 16 | 5,0 | 94 | 25 | 20 | 1,3× | 0,0001 | 0,016 | 269× |
| 15 | 20 | 6,9 | 558 | 80 | 46 | 1,7× | 0,0002 | 0,073 | 389× |
| 20 | 31 | 9,9 | 3 865 | 230 | 74 | 3,1× | 0,0006 | 0,218 | 364× |
| 25 | 41 | 12,9 | — | 537 | 93 | 5,8× | 0,0017 | 0,559 | 329× |
| 30 | 50 | 15,0 | — | 2 414 | 136 | 17,8× | 0,0079 | 1,436 | 182× |

**Grafos medios, $G(n,0{,}2)$** (en $n=30$, 4 instancias)

| $n$ | aristas | OPT | nodos sin cota | nodos emp. | nodos LP | emp./LP | t emp. (s) | t LP (s) | t LP / t emp. |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 10 | 8 | 3,4 | 44 | 21 | 18 | 1,2× | 0,0000 | 0,005 | 124× |
| 15 | 22 | 7,5 | 474 | 52 | 33 | 1,6× | 0,0001 | 0,053 | 412× |
| 20 | 38 | 10,6 | 5 899 | 259 | 86 | 3,0× | 0,0007 | 0,462 | 619× |
| 25 | 61 | 14,6 | — | 1 890 | 233 | 8,1× | 0,0064 | 4,644 | 724× |
| 30 | 88 | 18,2 | — | 5 732 | 818 | 7,0× | 0,0269 | 58,547 | 2 178× |

**Árboles al azar**

| $n$ | aristas | OPT | nodos sin cota | nodos emp. | nodos LP | emp./LP | t emp. (s) | t LP (s) | t LP / t emp. |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 10 | 9 | 4,1 | 49 | 16 | 16 | 1,0× | 0,0000 | 0,006 | 181× |
| 15 | 14 | 6,0 | 190 | 32 | 26 | 1,2× | 0,0001 | 0,020 | 297× |
| 20 | 19 | 8,5 | 1 051 | 60 | 36 | 1,7× | 0,0001 | 0,045 | 312× |
| 25 | 24 | 9,6 | — | 84 | 53 | 1,6× | 0,0002 | 0,099 | 421× |
| 30 | 29 | 12,1 | — | 198 | 66 | 3,0× | 0,0006 | 0,188 | 338× |

![Tiempos](fig-08-4-tiempos.png)

*Figura 4. Tiempo de pared, escala logarítmica. El LP queda por encima de las otras dos curvas en todas las celdas. La de «sin cota» pierde contra el emparejamiento por visitar muchísimos más nodos, pero no contra el LP.*

### Lectura de las tablas

1. **La cota sirve, y mucho.** Pasar de "sin cota" a emparejamiento reduce los nodos de $3\,865$ a $230$ en $G(20,\cdot)$ ralo, y de $5\,899$ a $259$ en medio. Es la diferencia entre un árbol casi completo y uno podado.
2. **El LP visita menos nodos siempre** (corolario del §3), de $1{,}0\times$ a $17{,}8\times$ en estas familias, y la ventaja crece con $n$ (en medio, $1{,}2\to8{,}1\times$ hasta 25; baja a $7{,}0\times$ en 30 con solo 4 instancias, es ruido de muestra).
3. **En tiempo gana el emparejamiento en todas las celdas**, por factores de 124 a 2 178. Cada nodo con el LP resuelve un simplex exacto en fracciones; cada nodo con el emparejamiento recorre las aristas una vez.

### El costo por nodo, que es lo que decide

Si $N$ es el número de nodos y $c$ el costo medio por nodo, el tiempo es $T=N\cdot c$, así que

$$\boxed{\;T_{\mathrm{LP}}<T_{\mathrm{emp}}\iff\frac{N_{\mathrm{emp}}}{N_{\mathrm{LP}}}\;>\;\frac{c_{\mathrm{LP}}}{c_{\mathrm{emp}}}\;}$$

La ventaja en nodos (columna emp./LP) tiene que superar el sobrecosto por nodo. Medido (tiempo total sobre nodos totales de las 8 instancias):

| Familia | $n$ | $c_{\mathrm{emp}}$ | $c_{\mathrm{LP}}$ | $c_{\mathrm{LP}}/c_{\mathrm{emp}}$ | ventaja en nodos |
|---|--:|--:|--:|--:|--:|
| ralo | 10 | 2,4 µs | 0,80 ms | 338× | 1,3× |
| ralo | 20 | 2,6 µs | 2,93 ms | 1 124× | 3,1× |
| ralo | 30 | 3,3 µs | 10,56 ms | 3 225× | 17,8× |
| medio | 10 | 1,8 µs | 0,27 ms | 147× | 1,2× |
| medio | 20 | 2,9 µs | 5,40 ms | 1 874× | 3,0× |
| medio | 30 | 4,7 µs | 71,62 ms | 15 272× | 7,0× |
| árbol | 10 | 2,2 µs | 0,42 ms | 190× | 1,0× |
| árbol | 20 | 2,4 µs | 1,27 ms | 529× | 1,7× |
| árbol | 30 | 2,8 µs | 2,85 ms | 1 011× | 3,0× |

La ventaja en nodos va de $1\times$ a $18\times$; el sobrecosto va de $147\times$ a $15\,272\times$ y **crece** con $n$, más deprisa que la ventaja: el costo de un simplex crece con el tamaño del grafo que queda (más filas y columnas), el de recorrer las aristas apenas.

### Por qué el LP no poda más en estas familias

La proposición A4 dice que el LP es una cota mejor, y lo es. La tabla de la raíz, en 100 grafos por celda (`experimento_08_raiz.py`), muestra cuánto mejor:

| familia | $n$ | $\lvert M\rvert/\mathrm{OPT}$ | $\lceil\mathrm{LP}\rceil/\mathrm{OPT}$ | $\mathrm{LP}/\mathrm{OPT}$ (sin techo) | $\lvert M\rvert=\mathrm{OPT}$ | $\lceil\mathrm{LP}\rceil=\mathrm{OPT}$ |
|---|--:|--:|--:|--:|--:|--:|
| ralo | 10 | 0,800 | 0,959 | 0,946 | 18 % | 76 % |
| ralo | 20 | 0,814 | 0,981 | 0,966 | 5 % | 80 % |
| ralo | 30 | 0,838 | 0,980 | 0,968 | 5 % | 74 % |
| medio | 10 | 0,910 | 0,998 | 0,983 | 64 % | 99 % |
| medio | 20 | 0,774 | 0,918 | 0,905 | 1 % | 33 % |
| medio | 30 | 0,715 | 0,809 | 0,807 | 0 % | 0 % |
| árbol | 10 | 0,845 | 1,000 | 1,000 | 43 % | 100 % |
| árbol | 20 | 0,812 | 1,000 | 1,000 | 11 % | 100 % |
| árbol | 30 | 0,827 | 1,000 | 1,000 | 2 % | 100 % |

En la raíz el emparejamiento maximal queda en el 72–91 % de OPT, y el LP en el 81–100 %: en los **árboles** el LP es *exacto* (todo árbol es bipartito) y en los grafos ralos casi. Pero acertar la raíz no basta: el árbol de búsqueda necesita que la cota sea buena en **todos** los nodos, y la ganancia se queda en un factor $\le18$ porque el emparejamiento maximal ya recorta casi todo. En los **densos** ($p=0{,}2$, $n=30$) las dos cotas se alejan de OPT por la misma razón: con grado medio 6 el LP tiende a poner $\tfrac12$ en todo, vale $\approx n/2$ y $\tau$ es bastante mayor ($K_n$ es el caso extremo: $\mathrm{LP}=n/2$, $\tau=n-1$).

### Cuándo sí compensa: cuando el emparejamiento maximal es *estructuralmente* flojo

Una familia así existe, y salió del ejemplo del §2. Sea $c$ el número de **copias disjuntas de $P_4$** (camino de 4 vértices), con las aristas listadas poniendo primero la del medio de cada copia. Aquí $n=4c$, $\tau=2c$, el LP es exacto ($P_4$ es bipartito: $\mathrm{LP}=2$ por copia) y el emparejamiento maximal toma solo la arista del medio de cada copia, cota $=c$: **la mitad del óptimo**, el peor caso posible por la consecuencia 2 del §2.

![Familia P4](fig-08-5-p4.png)

*Figura 5. Copias de $P_4$: nodos y tiempos. A la derecha, la línea punteada marca donde el LP deja de ser más lento.*

| $c$ | $n$ | OPT | nodos sin cota | nodos emp. | nodos LP | t emp. (s) | t LP (s) |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 2 | 8 | 4 | 31 | 11 | 9 | 0,0000 | 0,002 |
| 4 | 16 | 8 | 511 | 39 | 17 | 0,0001 | 0,011 |
| 6 | 24 | 12 | 8 191 | 139 | 25 | 0,0005 | 0,036 |
| 8 | 32 | 16 | 131 071 | 527 | 33 | 0,0017 | 0,080 |
| 10 | 40 | 20 | 2 097 151 | 2 067 | 41 | 0,0079 | 0,151 |
| 12 | 48 | 24 | — | 8 215 | 49 | 0,0361 | 0,286 |
| 14 | 56 | 28 | — | 32 795 | 57 | 0,1481 | 0,410 |
| **16** | **64** | 32 | — | 131 103 | 65 | **0,6275** | **0,615** |
| 17 | 68 | 34 | — | 262 177 | 69 | 1,3050 | 0,750 |
| 18 | 72 | 36 | — | 524 323 | 73 | 2,7849 | 0,882 |
| 20 | 80 | 40 | — | 2 097 191 | 81 | 12,3969 | 1,193 |
| 22 | 88 | 44 | — | 8 388 651 | 89 | 50,7729 | 1,603 |

Las tres columnas de nodos siguen fórmulas exactas, medidas para todo $c=2,\dots,22$ y fijadas como aserciones en `test_familia_p4_formulas_de_nodos` (para $c\le8$, y $c\le7$ la de sin cota):
$$\text{sin cota: }2^{2c+1}-1\qquad\text{emparejamiento: }2^{c+1}+2c-1\qquad\text{LP: }4c+1 .$$

* **Con el LP el árbol es lineal.** La cota de la raíz ya vale $2c=\tau$, la primera inmersión elige dos vértices por copia y llega a un cubrimiento de tamaño $2c$ (óptimo), con $2c+1$ nodos; cada uno de los $2c$ nodos internos de esa inmersión tiene un segundo hijo que se poda al instante, porque su cota total vale otra vez $2c$ y poda por `>=`. Total $(2c+1)+2c=4c+1$.
* **Con el emparejamiento la cota se equivoca en 1 por copia**, el algoritmo no logra podar hasta casi agotar los vértices de cada copia, y los nodos se **duplican por cada copia que se agrega**: $2^{c+1}$.
* **Los tiempos se cruzan en $c=16$, $n=64$.** Ahí la ventaja en nodos es $131\,103/65\approx2\,017$ y el sobrecosto por nodo es $(0{,}6153/65)/(0{,}6275/131\,103)\approx1\,978$: las dos cantidades de la caja se igualan, como debe (los tiempos son $0{,}6275$ s y $0{,}6153$ s, casi un empate). Desde $c=17$ gana el LP y a $c=22$ lo hace $32\times$.

![El equilibrio](fig-08-6-equilibrio.png)

*Figura 6. Para cada familia, la ventaja en nodos (continua) y el sobrecosto por nodo (discontinua). El LP compensa donde la continua pasa por encima de la discontinua; solo la familia $P_4$ lo logra, en $n\approx64$.*

### Efecto del techo $\lceil\cdot\rceil$

En 12 grafos $G(20,0{,}2)$ (`ablacion`): emparejamiento, $226$ nodos; LP **sin** techo, $88$ nodos y $0{,}40$ s; LP **con** techo, $71$ nodos y $0{,}31$ s. El techo cuesta una línea y le ahorra a la búsqueda el 19 % de los nodos y el 21 % del tiempo (en las 12 instancias, nunca visita más: es lo que dice el corolario). Es el dato menos dependiente de la familia que mide este ejercicio.

### Respuesta a "¿cuándo compensa la cota más fuerte su costo?"

La cota fuerte compensa si y solo si $N_{\mathrm{emp}}/N_{\mathrm{LP}}>c_{\mathrm{LP}}/c_{\mathrm{emp}}$. De lo medido:

1. **No compensa** en grafos al azar de hasta 30 vértices, ni ralos, ni medios, ni árboles: la ventaja en nodos es $\le18\times$ y el sobrecosto $\ge147\times$ (hasta $15\,272\times$). El emparejamiento maximal ya hace casi todo el trabajo, y barato.
2. **Compensa** cuando el emparejamiento maximal queda estructuralmente lejos de $\tau$ (cercano al factor 2) *y* el LP está cerca. Entonces la ventaja en nodos crece **exponencialmente** con el tamaño (aquí como $2^{c+1}/(4c+1)$) mientras que el sobrecosto crece **polinomialmente**, y el cruce llega: en esta familia, en $n\approx64$.
3. **Qué lo mueve.** El costo por nodo del LP aquí es el de un simplex **exacto** en `Fraction`, escrito para ser claro, no rápido (el libro dice que lo usa "como el `sorted`"). Un simplex en coma flotante cuesta mucho menos por nodo, aunque con tolerancias en la comparación de la poda que habría que cuidar. **No lo medimos**; solo se puede decir qué haría la fórmula: con un sobrecosto 100 veces menor el cruce en la familia $P_4$ bajaría de $c=16$ a $c\approx9$, donde la ventaja en nodos ya es $1\,041/37\approx28\times$.
4. **Los dos extremos no se mezclan:** el LP pierde cuando es barato podar con una cota floja (grafos pequeños o con muchas soluciones óptimas cercanas) y gana cuando una cota floja lleva a una exponencial. Que una cota sea mejor **no es** que el algoritmo sea más rápido: el teorema solo promete lo primero.

---

## 5. Un detalle que parece menor: `>=` contra `>`

El enunciado dice "poda cuando [...] no mejora lo mejor visto". Eso es $\ge$: si $|S|+\text{cota}=\text{mejor}$, completar el nodo en el mejor caso **empata**, no mejora. Con `>` el algoritmo sigue siendo exacto (la demostración del teorema 3′ no cambia, solo que `mejor` se alcanza un poco más tarde), pero se pierde el ahorro en las instancias con muchos empates:

| $c$ | nodos con `>=` (emp. / LP) | nodos con `>` (emp. / LP) | árbol completo |
|--:|:-:|:-:|--:|
| 2 | 11 / 9 | 31 / 31 | 31 |
| 4 | 39 / 17 | 511 / 511 | 511 |
| 6 | 139 / 25 | 8 191 / 8 191 | 8 191 |
| 8 | 527 / 33 | 131 071 / 131 071 | 131 071 |

En la familia $P_4$ **todos** los cubrimientos de tamaño $2c$ son óptimos y la cota los iguala siempre, así que la poda estricta no descarta ninguno: las dos cotas visitan el árbol completo, $2^{2c+1}-1$ nodos, exactamente igual que sin cota (`test_empates_poda_estricta_pierde_todo_el_ahorro_en_p4`). Es el mismo detalle que el libro señala para la mochila ("la poda compara con `<=`") y vale una exponencial.

---

## 6. Errores plantados: cotas que no son cotas inferiores

El teorema 3′ pide $b(E')\le\tau(E')$. El capítulo 20 insiste en lo mismo para la mochila: la cota tiene que estar demostrada, y no basta con que la poda haya funcionado en las pruebas. Dos candidatos tentadores para vertex cover que la violan:

* **$|E'|$** ("cada arista necesita un vértice"). Falso: una estrella con $k$ aristas se cubre con uno. Es una cota *superior* de $\tau$, no inferior.
* **$2|M|$** (el tamaño del cubrimiento que construye el emparejamiento). También superior: $\tau\le2|M|$ por el teorema 2.

Ambas parecen "cotas" y no producen errores en grafos chicos o simétricos. Sobre **516 grafos al azar con aristas** (600 al azar, 84 vacíos, $n\le8$, aristas barajadas) comparadas contra la fuerza bruta (`test_cotas_falsas_dan_respuestas_malas`):

| Cota | Respuestas incorrectas | Contraejemplo más chico |
|---|:-:|---|
| $\lvert E'\rvert$ | 91 de 516 | 5 vértices, aristas $01,02,13,24$: devuelve 3, el óptimo es 2 ($\{1,2\}$) |
| $2\lvert M\rvert$ | 108 de 516 | 5 vértices, aristas $01,12,34$: devuelve 3, el óptimo es 2 ($\{1,3\}$) |
| emparejamiento $\lvert M\rvert$ | **0** | — |
| $\lceil\mathrm{LP}\rceil$ | **0** | — |

![La cota falsa 2|M|](fig-08-2-cota-falsa.png)

*Figura 2. El contraejemplo de $2|M|$. Izquierda, con la cota falsa: el nodo $S=\{1\}$ se poda con $1+2\ge3$ y se pierde el cubrimiento $\{1,3\}$ de tamaño 2, que cuelga de él. Derecha, con $|M|$ ($=1$ para la arista que queda): $1+1=2<3$, el nodo se abre y aparece el óptimo.*

La falla es siempre la misma, y la señala el teorema: en el caso 2 de la demostración se necesita $\text{mejor}\le|S|+b(E')\le|S|+\tau(E')$. Con una cota que supera a $\tau(E')$ la segunda desigualdad se rompe, y `mejor` puede quedar por encima de $\mathrm{OPT}$.

---

## 7. Casos de prueba

`python3 test_ejercicio_08.py` corre 19 pruebas (≈ 30 s, casi todo el tiempo es el simplex exacto). Cada una respalda una frase de este documento:

| Prueba | Qué respalda |
|---|---|
| `test_casos_borde` | sin aristas $\to0$; una arista $\to1$; $K_6\to5$; emparejamiento perfecto; estrella |
| `test_ejemplos_del_texto` | nodos de $K_4$ (15 / 9 / 7) y de $C_5$ (17 / 9 / 9) |
| `test_a_ejemplos_de_cada_cota` | la tabla del §2: camino mal ordenado, $K_3$ y $C_5$ |
| `test_a_lema1_todo_emparejamiento_cabe_bajo_todo_cubrimiento` | A1: $\nu\le\tau$ y $\lvert M\rvert\le\tau$, 120 grafos |
| `test_a_lp_es_cota_inferior_del_optimo` | A2 y A3 |
| `test_a_relajacion_vale_al_menos_cada_emparejamiento` | A4 sobre **todos** los emparejamientos de 120 grafos, y $\lceil\mathrm{LP}\rceil\ge\lvert M\rvert$ |
| `test_a_aislados_no_cambian_el_lp` | `compactar` es legítimo |
| `test_b_exacto_con_las_cuatro_cotas` | teorema 3′ (250 grafos, 4 cotas): óptimo, el conjunto devuelto cubre y nodos $\le2^{n+1}-1$ |
| `test_b_igual_a_cover_k_del_libro` | coincide con el menor $k$ para el que `cover_k` dice sí |
| `test_b_no_depende_del_orden_de_las_aristas` | exactitud con distintos órdenes |
| `test_b_invariante_cada_poda_cumple_la_desigualdad` | en cada nodo podado, $\lvert S\rvert+\text{cota}\ge\text{mejor}$; en cada nodo abierto, $<$ |
| `test_b_cota_valida_en_cada_nodo_visitado` | el lema A en cada nodo: cota $\le\tau(E')$ por fuerza bruta |
| `test_b_poda_estricta_tambien_es_exacta_pero_visita_mas` | §5, aspecto de exactitud |
| `test_monotonia_de_nodos` | proposición B2 y su corolario, y que el techo mejora de verdad |
| `test_cotas_falsas_dan_respuestas_malas`, `test_contraejemplo_minimo_de_la_cota_mala` | §6 |
| `test_familia_p4_formulas_de_nodos` | las tres fórmulas de nodos del §4 |
| `test_empates_poda_estricta_pierde_todo_el_ahorro_en_p4` | §5: la poda estricta visita el árbol completo |
| `test_datos_medidos_coinciden_con_la_teoria` | en cada instancia medida: nodos(LP) $\le$ nodos(emp.) $\le$ nodos(sin cota) y con techo $\le$ sin techo |

Para reproducir las mediciones: `python3 experimento_08.py ralo 10 15 20 25 30` (y análogos para `medio`, `arbol`, `p4`, `ablacion`; en `medio 30` usar `INST=4`), luego `python3 experimento_08_raiz.py` y `python3 figuras_08.py`.

---

## 8. Errores que este ejercicio invita a cometer

1. **Calcular la cota sobre $G$ y no sobre $E'$.** Daría una cota que no crece al elegir vértices y no podaría casi nada, o peor, una que no sea válida para el nodo. La cota va sobre el grafo que *queda*, y se suma a lo *ya elegido*.
2. **Usar el emparejamiento de la raíz en todos los nodos.** No es un emparejamiento de $E'$: contiene aristas ya cubiertas por $S$ y rompe A1.
3. **Poner `>` en lugar de `>=`** (§5): exacto pero exponencialmente peor cuando hay empates.
4. **Usar $|E'|$ o $2|M|$ como cota** (§6): son cotas superiores y no son válidas.
5. **Dar por hecho que la cota más fuerte siempre ahorra tiempo.** Ahorra *nodos* (proposición B2); el tiempo depende de $c_{\mathrm{LP}}/c_{\mathrm{emp}}$ (§4), y en grafos al azar de 10 a 30 vértices, con un simplex exacto, el emparejamiento gana siempre.
6. **Olvidar el techo.** $\mathrm{LP}=5/2$ y $\tau$ entero: $\lceil5/2\rceil=3$ es una cota más fuerte y válida, y en la medición ahorra un 19 % de los nodos.
7. **Medir con una sola instancia.** En $G(30,0{,}2)$ la ventaja en nodos pasa de $8{,}1\times$ ($n=25$) a $7{,}0\times$ ($n=30$) con 4 instancias; la tendencia hay que leerla con ruido de muestra, y por eso la familia $P_4$, que no tiene azar, es la que fija el cruce.
