# Ejercicio 10 — Par más cercano en una dimensión

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★ · usa las conferencias 2 y 5*

## Enunciado

Texto leído directamente de la imagen de la página 4 de `resumen.pdf`:

> Par más cercano en una dimensión. Demuestra $\Omega(n\log n)$ en árboles de decisión algebraicos por reducción desde distinción de elementos. Después di qué algoritmo de la conferencia 2 rompe la cota, en qué modelo, y adáptalo a una dimensión. (C2, C5)

Son tres encargos, y van en un orden con intención: primero una **cota mínima en un modelo**, después el **algoritmo que se escapa de ese modelo**, y por último su **adaptación**. La lección de fondo es la de la conferencia 2, sección 10: *una cota mínima siempre viene con un modelo pegado*.

## Respuesta

| Encargo | Respuesta |
|---|---|
| Cota inferior | **Ω(n log n)** en árboles de decisión algebraicos. Un árbol de profundidad $T(n)$ para el par más cercano da uno de profundidad $T(n)+1$ para distinción de elementos: se le agrega, en cada hoja $(i,j)$, **una sola prueba** de $\operatorname{signo}(x_i-x_j)$. En una dimensión la transformación de la entrada es la identidad y no cuesta ninguna prueba. Con el teorema de Ben-Or, $T(n)\ge c\,n\log n-1$ |
| Algoritmo que rompe la cota | El **incremental aleatorio con rejilla y tabla hash** (conferencia 2, sección 9), de costo esperado $O(n)$ |
| ¿En qué modelo? | En uno que el árbol algebraico no tiene: **parte entera $\lfloor x/\delta\rfloor$** (no es un polinomio ni es continua) **y direccionamiento indirecto** (tabla hash). Es un modelo tipo RAM. **El azar no es lo que rompe la cota** |
| Adaptación a 1D | Celdas de lado $\delta$; **a lo sumo 1 punto por celda**; al insertar solo hay que mirar **3 celdas** (en el plano eran 25); se reconstruye cuando $\delta$ baja, con probabilidad $\le 2/k$ en el paso $k$. Costo esperado $\approx 6n$ accesos a la tabla |

Además, hay tres cosas que el enunciado no pide pero que el análisis exige y que están demostradas más abajo:

1. **La reducción necesita que las entradas puedan repetirse.** Con la promesa «todos distintos» la reducción falla (sección 2.3).
2. **La cota Ω(n log n) tiene una demostración elemental en el sub-modelo de comparaciones** (sección 4). Aquí sí se puede probar *todo*, con papel y lápiz, y se comprobó por búsqueda exhaustiva que es **exacta** para $n=2,\dots,7$.
3. **El azar compra rapidez, no corrección** (sección 7): sin barajar, el mismo algoritmo hace $n-2$ reconstrucciones sobre una entrada explícita.

Todo el código, las figuras y las pruebas están en esta carpeta; al final hay una tabla con los archivos.

---

## 0. Qué se pide exactamente

**El problema.** Dada una lista $x_1,\dots,x_n$ de números reales, $n\ge 2$, devolver un par de **índices distintos** $i\ne j$ que minimice $|x_i-x_j|$. Si varios pares empatan, cualquiera sirve. Es la versión unidimensional del problema de la conferencia 2, sección 2, con la misma observación sobre los repetidos: *si es una lista y admite repeticiones, la respuesta es 0 y el problema se vuelve el de decidir si hay repetidos*. Eso es, exactamente, lo que usa la reducción.

**El modelo** (conferencia 2, sección 8). Un **árbol de decisión algebraico**: cada nodo interno prueba el signo de un polinomio de grado acotado en las coordenadas de la entrada y ramifica en tres ($<0$, $=0$, $>0$); cada hoja da una respuesta; el costo es la profundidad. Aquí la respuesta de una hoja es el **par de índices**.

Para hacer el modelo *ejecutable* escribí la clase `Entrada` (en `ej10_cercano.py`): **esconde los valores** y solo deja hacer dos clases de pruebas, contándolas.

| método | polinomio | grado | variables |
|---|---|---|---|
| `signo_resta(i, j)` | $x_i-x_j$ | 1 | 2 |
| `signo_dif(i, j, k, l)` | $(x_j-x_i)-(x_l-x_k)$ | 1 | 4 |

Todo algoritmo escrito contra esa clase **es** un árbol de decisión algebraico, y su número de pruebas en una entrada es la longitud del camino que recorre. Es la herramienta para comprobar las afirmaciones de las secciones 1 a 3.

---

## 1. La cota superior: ordenar y recorrer

La cota inferior solo es interesante si hay un algoritmo que la alcance.

**Lema (conferencia 2, sección 3).** Si $x_{(1)}\le x_{(2)}\le\dots\le x_{(n)}$ son los valores ordenados, existe un par más cercano de la forma $(x_{(t)},x_{(t+1)})$.

*Demostración.* Sea $(x_{(i)},x_{(j)})$, $i<j$, un par con distancia mínima. Si $j=i+1$ ya es consecutivo. Si $j>i+1$, como la sucesión está ordenada, $x_{(i+1)}-x_{(i)}\le x_{(j)}-x_{(i)}$. Entonces $(x_{(i)},x_{(i+1)})$ es *al menos tan cercano*, y como el original era mínimo, también es mínimo. $\square$

(El argumento no necesita que los valores sean distintos: con empates o repetidos sigue valiendo, porque solo usa desigualdades no estrictas. Es el ejercicio 1 de la conferencia 2.)

**Algoritmo.** Ordenar y mirar los $n-1$ huecos consecutivos. En el modelo:

- el mergesort usa solo `signo_resta` (peor caso exacto $W(n)=n\lceil\log_2 n\rceil-2^{\lceil\log_2 n\rceil}+1$, el de la conferencia 5);
- el recorrido compara huecos con `signo_dif`: «¿el hueco mejor menos el hueco candidato es positivo?», $n-2$ pruebas.

Es un árbol algebraico de grado 1 y profundidad $\le W(n)+n-2=O(n\log n)$.

**Comprobación.** Las pruebas verifican `ordenar_y_recorrer` contra la fuerza bruta en **todas** las listas de longitud 2 a 6 con valores en $\{0,\dots,4\}$ (hay repetidos y empates por todas partes), y comprueban que el peor caso de pruebas de signo del árbol, sobre todas las permutaciones, es *exactamente* $W(n)+n-2$ para $n=2,\dots,7$.

Así que, en este modelo, el problema cuesta **$O(n\log n)$**. La pregunta es si cuesta menos.

---

## 2. La cota inferior, por reducción

![La reducción](ej10_fig1_reduccion.png)

*Figura 1. La reducción sobre dos entradas concretas. La entrada de distinción es, tal cual, la entrada del par más cercano. El par que devuelve la caja negra pasa por una única prueba final.*

### 2.1 El enunciado

Sea $D(n)$ la profundidad mínima de un árbol de decisión algebraico (de grado $\le d$) que decide si $x_1,\dots,x_n$ son todos distintos, y $T(n)$ la profundidad mínima de uno (del mismo grado, con $d\ge1$) que resuelve el par más cercano en una dimensión.

**Teorema.** $D(n)\le T(n)+1$. En consecuencia, por el teorema de Ben-Or (distinción de elementos requiere $\Omega(n\log n)$ en árboles de decisión algebraicos),

$$T(n)\;\ge\; D(n)-1\;=\;\Omega(n\log n).$$

### 2.2 La demostración

Sea $\mathcal T$ un árbol de profundidad $T(n)$ para el par más cercano. Construyo $\mathcal T'$ para distinción **así**:

1. Se usa $\mathcal T$ tal cual, sin tocar su entrada (el mapa de reducción es la **identidad** $x_i\mapsto x_i$: la lista de distinción *es* una entrada válida del par más cercano, y la transformación no hace ninguna prueba de signo).
2. En cada hoja de $\mathcal T$, con respuesta $(i,j)$, se cuelga **un nodo nuevo** que prueba el signo del polinomio $x_i-x_j$, con tres hijos: si es $<0$ o $>0$, la hoja es «**todos distintos**»; si es $=0$, la hoja es «**hay dos iguales**».

*Es un árbol algebraico válido.* Los nodos nuevos prueban un polinomio de grado 1 $\le d$, y las hojas son respuestas de sí/no.

*Su profundidad es $\le T(n)+1$.* Cada camino de $\mathcal T$ tiene longitud $\le T(n)$ y se le suma un nodo.

*Es correcto.*

- Si la entrada **tiene un repetido**, la distancia mínima es $0$, así que **todo** par mínimo $(i,j)$ cumple $x_i=x_j$. Como $\mathcal T$ es correcto, su hoja devuelve uno de esos pares, y la prueba final da $=0$: respuesta «hay dos iguales». ✔
- Si la entrada es **toda distinta**, cualquier par de índices distintos cumple $x_i\ne x_j$, en particular el que devuelve $\mathcal T$: la prueba da $\ne0$: «todos distintos». ✔

Por tanto $D(n)\le T(n)+1$. Combinando con Ben-Or, $D(n)\ge c\,n\log n$ para alguna constante $c>0$ y todo $n$ grande, luego $T(n)\ge c\,n\log n-1$. $\square$

*Observaciones.*

- **Es la misma reducción de la conferencia 2, sección 8, más simple.** Allí, en el plano, la entrada se transformaba $x_i\mapsto(x_i,0)$ con costo $O(n)$ y sin pruebas de signo. En una dimensión ni siquiera hace falta transformar.
- **Se da una cota directa, no por contradicción.** Es más fuerte: no solo dice que no puede ser $o(n\log n)$, sino que $T(n)\ge D(n)-1$ para cada $n$.
- **Qué sale de la caja negra.** Si el algoritmo devolviera solo la *distancia* (un real) en vez del par, no habría un par $(i,j)$ que probar en cada hoja. El problema se define, como en la conferencia 2, como *encontrar el par*.
- **El teorema de Ben-Or se cita, no se prueba** (igual que en la conferencia 2). La sección 4 da una demostración completa del caso análogo en el sub-modelo de comparaciones, y explica por qué es la misma idea.
- **Cota ajustada.** Con la sección 1, el problema cuesta $\Theta(n\log n)$ en este modelo.

### 2.3 Dónde falla la reducción: la promesa «todos distintos»

La demostración usa, en un punto esencial, que **el par más cercano puede tener distancia 0**. Si el enunciado prometiera que los puntos son todos distintos (un *conjunto*, no una lista), el par más cercano nunca tendría distancia 0, la prueba final contestaría siempre «distintos», y la reducción no probaría nada. La prueba `test_la_reduccion_no_funciona_si_se_promete_que_no_hay_repetidos` lo muestra.

La cota para la versión con promesa necesita otro argumento (por ejemplo, el de la $\varepsilon$-cercanía), que no desarrollo aquí. Lo que este ejercicio demuestra es el resultado para la **versión de lista**, que es la que usa la conferencia 2.

---

## 3. La reducción, ejecutada

La reducción es una función en `ej10_cercano.py`:

```python
def distincion_via_par(e):
    if e.n < 2:
        return True
    i, j = par_modelo(e)                  # la caja negra: T(n) pruebas
    return e.signo_resta(i, j) != 0       # UNA prueba más
```

Qué se comprobó, en todas las entradas que se pueden enumerar:

| comprobación | alcance | resultado |
|---|---|---|
| decide bien la distinción | todas las listas de longitud 0 a 6 con valores en $\{0,..,4\}$ | ✔ |
| **costo $=$ pruebas del par $+\,1$, exacto** | todas las listas de longitud 2 a 6 con valores en $\{0,..,3\}$ | ✔ en cada entrada |
| $n<2$ no cuesta nada | $n=0,1$ | ✔ (0 pruebas) |
| con un repetido, todo par mínimo es de iguales | 300 listas al azar | ✔ |
| coincide con la distinción directa (ordenar y comparar vecinos) | 300 listas al azar | ✔ |

La fila del medio es el corazón de la reducción: no se acota, **se mide** que cuesta exactamente una prueba más, entrada por entrada.

---

## 4. Lo que sí se puede demostrar con papel y lápiz

Ben-Or es un teorema de geometría algebraica (Milnor–Thom). Pero en el sub-modelo donde el árbol solo compara pares, $x_i$ contra $x_j$ con tres respuestas $<,=,>$, hay una demostración **completa y elemental**, y es el mecanismo que Ben-Or generaliza. (Es el ejercicio 5 de la conferencia 5.)

### 4.1 El lema de los vecinos

**Lema.** Sea $A$ un algoritmo de comparaciones correcto para distinción de elementos y $x$ una entrada **toda distinta**. Entonces, sobre $x$, $A$ compara **todos** los pares $(a,b)$ que son vecinos en el orden de los valores (es decir, $x_a<x_b$ y ningún $x_w$ cae estrictamente entre ellos).

*Demostración.* Supongamos que $A$, sobre $x$, nunca compara cierto par de vecinos $(a,b)$. Defino $x'$ igual a $x$ salvo que $x'_b=x_a$. Cada comparación que hizo $A$ sobre $x$ da **la misma respuesta** sobre $x'$:

- Si no involucra a $b$, nada cambió.
- Si es $(w,b)$ con $w\ne a$: como $a$ y $b$ son vecinos, $x_w$ no está entre $x_a$ y $x_b$, o sea $x_w<x_a$ o $x_w>x_b$. En el primer caso $x_w<x_a=x'_b$ y $x_w<x_b$: misma respuesta. En el segundo, $x_w>x_b>x_a=x'_b$: misma respuesta.
- $(a,b)$ no se hizo.

Entonces $A$ recorre el mismo camino y responde lo mismo («todos distintos») sobre $x'$, que **tiene un repetido** ($x'_a=x'_b$). $A$ se equivoca: contradicción. $\square$

### 4.2 La cota

**Teorema.** Todo algoritmo de comparaciones que decide distinción de elementos hace al menos $\lceil\log_2 n!\,\rceil$ comparaciones en el peor caso.

*Demostración.* Sea $x$ toda distinta con orden $\pi$ (la permutación que lo ordena). Por el lema, el camino de $x$ contiene las comparaciones de los $n-1$ pares de vecinos, todas con respuesta $<$ o $>$ (nunca $=$, porque $x$ no tiene repetidos). Esas respuestas determinan la cadena $x_{\pi(1)}<x_{\pi(2)}<\dots<x_{\pi(n)}$, o sea **determinan $\pi$**. Por tanto dos órdenes distintos no pueden terminar en la misma hoja: **cada uno de los $n!$ órdenes tiene su propia hoja «todos distintos»**. Ninguna está debajo de una rama $=$, así que viven en un subárbol **binario** de altura $\le h$, y $n!\le 2^h$, es decir $h\ge\log_2 n!$. $\square$

**Conexión con Ben-Or.** El conjunto de entradas «todos distintos» tiene **exactamente $n!$ componentes conexas** (una por orden: para pasar de un orden a otro hay que cruzar un hiperplano $x_i=x_j$). Es el mismo $n!$ de la conferencia 2, sección 8. El argumento de Ben-Or es este conteo, con un teorema de Milnor–Thom que acota cuántas componentes puede separar un árbol de profundidad $h$ cuando los nodos son polinomios en lugar de comparaciones.

### 4.3 Comprobado por computadora

**La profundidad óptima exacta.** `profundidad_optima_distincion(n)` hace una búsqueda de juego completa: un estado es el conjunto de «tipos de orden» (con empates) todavía posibles; el algoritmo elige un par, el adversario la peor respuesta. Se busca la menor profundidad con la que *siempre* se decide. Resultado, calculado para **todos** los árboles posibles:

| $n$ | $\lceil\log_2 n!\rceil$ | **profundidad óptima de distinción** | mergesort $W(n)$ | ordenar + comparar vecinos |
|---|---|---|---|---|
| 2 | 1 | **1** | 1 | 2 |
| 3 | 3 | **3** | 3 | 5 |
| 4 | 5 | **5** | 5 | 8 |
| 5 | 7 | **7** | 8 | 12 |
| 6 | 10 | **10** | 11 | 16 |
| 7 | 13 | **13** | 14 | 20 |

Dos lecturas. **Primera:** el óptimo es *exactamente* $\lceil\log_2 n!\rceil$ para $n=2,\dots,7$: la cota del teorema 4.2 no solo es válida, es **la verdad** en ese rango. **Segunda:** el algoritmo de «ordenar y comparar vecinos» queda lejos del óptimo en las constantes (porque vuelve a comparar los vecinos que el ordenamiento ya comparó), pero crece igual: $\Theta(n\log n)$. (Para $n\le 6$ esto corre en las pruebas; $n=7$ tarda unos 15 segundos y se corrió aparte.)

**El adversario de los vecinos, como programa.** `contraejemplo_por_vecinos(algoritmo, n)` aplica la receta del lema: busca una permutación sobre la que el algoritmo no compara cierto par de vecinos, iguala los dos valores, y verifica que el algoritmo sigue diciendo «distintos». Se probó con algoritmos *defectuosos* que comparan cada elemento solo con los $w$ siguientes (`distincion_con_ventana(w)`):

- Para **toda** ventana demasiado corta ($1\le w\le n-2$, con $n=3,\dots,6$) construye un contraejemplo **verificado**.
- Contra los algoritmos correctos (ordenar y comparar; la ventana completa $w=n-1$) **no encuentra nada**, como debe ser.
- Y sobre las $n!$ permutaciones de cada $n\le 6$, los algoritmos correctos comparan **todos** los pares de vecinos, también `distincion_via_par`, es decir, la reducción.

---

## 5. Qué algoritmo de la conferencia 2 rompe la cota, y en qué modelo

Hay exactamente uno que lo hace: el de la **sección 9**, *incremental aleatorio con rejilla*, de costo esperado $O(n)$.

**En qué modelo trabaja.** La conferencia 2, sección 10, lo dice con precisión. El algoritmo hace dos cosas que ningún árbol de decisión algebraico puede hacer:

1. **Calcula una parte entera**, $\lfloor q/\delta\rfloor$, para convertir una coordenada en un número de celda. La parte entera no es un polinomio y ni siquiera es continua.
2. **Usa el resultado como dirección**: va a buscar a una tabla hash la celda cuyo índice acaba de calcular. Un árbol de decisión no tiene direccionamiento indirecto: su única operación es ramificar según el signo de un polinomio.

Es un modelo de tipo **RAM**, con palabras que se pueden usar como índices (el de la conferencia 1), y con tablas hash a costo esperado constante.

**No es una contradicción.** Hay dos modelos distintos y el segundo es estrictamente más poderoso para este problema. Se ve con la clase `Entrada`: **el algoritmo de la rejilla no se puede escribir contra ella**, porque necesita el *valor* de $x_p$ para calcular la celda. Los métodos `signo_resta` y `signo_dif` solo devuelven signos.

**El azar no es la causa.** Barajar los puntos no es lo que rompe la cota: Grigoriev, Karpinski, Meyer auf der Heide y Smolensky (1996) demostraron que distinción de elementos sigue requiriendo $\Omega(n\log n)$ en árboles algebraicos *aleatorizados*. El azar sirve para que se esperen pocas reconstrucciones (sección 6); lo que saca al algoritmo del modelo son la parte entera y la tabla hash.

**Una segunda salida, determinista, para enteros.** El ordenamiento por conteo de la conferencia 5, sección 9, también rompe la cota por la misma razón (usa los valores como índices). Para este problema es `par_radix`: radix sort de los índices y recorrido de consecutivos, $O(n\cdot\lceil\log_{256}U\rceil)$ para enteros en $[0,U)$. No tiene azar. Está verificado contra la fuerza bruta (exhaustivo hasta $n=5$ y 300 listas aleatorias con enteros de hasta $\pm10^9$ y bases 2, 10 y 256). El ejercicio pide *el algoritmo de la conferencia 2*, que es la rejilla; el radix es un contrapunto.

---

## 6. Adaptación a una dimensión

### 6.1 El algoritmo

![La rejilla en una dimensión](ej10_fig2_rejilla.png)

*Figura 2. Una rejilla en una dimensión. Los puntos azules ya están insertados (a lo sumo uno por celda, a distancia $\ge\delta$). El punto $p$ que llega solo puede tener vecinos a distancia $<\delta$ en las tres celdas sombreadas. A la derecha, la comparación con el plano.*

1. Barajar los índices al azar.
2. $\delta\leftarrow|x_{p_1}-x_{p_2}|$. Si $\delta=0$, terminar (hay un repetido).
3. Rejilla: tabla hash de **celdas de lado $\delta$**; la celda de $x$ es $\lfloor x/\delta\rfloor$.
4. Para cada punto $p=p_k$, $k=3,\dots,n$:
   - mirar las **3 celdas** $c-1,c,c+1$, con $c=\lfloor x_p/\delta\rfloor$, y quedarse con el punto más cercano a $p$ si está a distancia $<\delta$;
   - si $\delta$ **no** bajó: insertar $p$ en su celda;
   - si $\delta$ **bajó** a $\delta'$: si $\delta'=0$, terminar; si no, **reconstruir** la rejilla con lado $\delta'$ insertando los $k$ puntos.

### 6.2 Qué cambia con respecto al plano

En el plano el lado era $\delta/2$ porque la **diagonal** de la celda tiene que ser $<\delta$ (si no, una celda podría tener dos puntos). Eso obligaba a mirar un bloque de $5\times5=25$ celdas. En una recta una celda no tiene diagonal: **el lado puede ser $\delta$**, y alcanza con $3$ celdas.

**Invariante.** Cada celda contiene a lo sumo un punto.
*Demostración.* Dos puntos de la misma celda $[k\delta,(k+1)\delta)$ están a distancia $<\delta$, pero $\delta$ es la mínima distancia entre los puntos insertados. $\square$

**Búsqueda.** Un punto $q$ con $|x_p-x_q|<\delta$ cumple $x_q/\delta\in(x_p/\delta-1,\ x_p/\delta+1)$, así que $\lfloor x_q/\delta\rfloor$ difiere de $\lfloor x_p/\delta\rfloor$ en a lo sumo $1$: $q$ está en $c-1$, $c$ o $c+1$. Y solo importan los $q$ con $|x_p-x_q|<\delta$, porque los demás no mejoran la distancia. Por el invariante, esas 3 celdas tienen a lo sumo 3 puntos: **$O(1)$ trabajo por inserción**.

**Corrección.** El invariante «$\delta$ es la distancia mínima entre los insertados y `par` la realiza» se mantiene: al insertar $p$, la nueva mínima es $\min(\delta,\min_q|x_p-x_q|)$, y la búsqueda encuentra exactamente los $q$ que pueden mejorarla. Termina porque el ciclo recorre una lista finita (o antes, si $\delta=0$).

### 6.3 El costo esperado, con el análisis hacia atrás

La inserción cuesta $O(1)$; el problema es la reconstrucción, que cuesta $O(k)$ en el paso $k$. Hay que acotar con qué probabilidad ocurre.

Sea $S$ el conjunto de los primeros $k$ puntos ($k\ge3$). **La reconstrucción ocurre en el paso $k$ si y solo si $p_k$ pertenece a todos los pares más cercanos de $S$.** (Si hay un par más cercano que no contiene a $p_k$, la distancia mínima de $S$ ya se alcanzaba sin $p_k$ y no bajó.)

¿Cuántos puntos pertenecen a todos los pares más cercanos de $S$?

- Si hay **un único** par más cercano: sus 2 puntos.
- Si hay **dos o más**: la intersección de dos pares distintos tiene a lo sumo 1 punto.

En cualquier caso, **a lo sumo 2**. Como el orden de inserción es una permutación uniforme, condicionado a cuál es $S$, el punto $p_k$ es uniforme entre los $k$ de $S$:

$$\Pr[\text{reconstruir en el paso }k]\;\le\;\frac{2}{k}.$$

(La conferencia supone el par más cercano único; con empates la cota sigue valiendo, y es todo lo que hace falta.) Por linealidad de la esperanza,

$$\mathbb E[\text{reconstrucciones}]\le\sum_{k=3}^{n}\frac2k=2H_n-3\approx2\ln n,\qquad
\mathbb E[\text{costo de reconstruir}]\le\sum_{k=3}^{n}\frac2k\cdot k=2(n-2).$$

Contando como trabajo los accesos a la tabla (3 lecturas por punto y una escritura, o $k$ en una reconstrucción), cuando el par más cercano de cada prefijo es único:

$$\mathbb E[\text{trabajo}]=2+6(n-2)-(2H_n-3)\;<\;6n .$$

**Costo esperado $O(n)$**, para **toda** entrada: la esperanza es sobre el azar del algoritmo (la permutación), no sobre la entrada. Con una tabla hash de costo esperado $O(1)$ por operación, el total sigue siendo $O(n)$ esperado.

---

## 7. Midiendo el algoritmo

### 7.1 Correcto, comparado con tres oráculos

`par_rejilla` se compara con la fuerza bruta y con ordenar-y-recorrer en:

- **todas** las listas de longitud 2 a 5 con valores en $\{0,..,5\}$ y tres semillas cada una (con repetidos y empates);
- 300 listas con valores enteros pequeños, **sin barajar**;
- 100 listas con enteros de hasta $\pm10^{15}$, y 100 con **dos nubes** a $10^{12}$ de distancia;
- 300 listas de flotantes uniformes;
- 200 listas con repetidos: devuelve $0$ y un par de iguales.

Además, con la misma entrada y la misma semilla, el resultado es idéntico (es determinista dado el azar), y cada punto hace **exactamente 3 consultas**.

### 7.2 Costo por elemento: dentro y fuera del modelo

![Costo por elemento](ej10_fig3_costos.png)

*Figura 3 (8 semillas por punto, 3 para $n$ grande; la tabla de abajo usa otras). Operaciones por elemento. En naranja, el árbol algebraico (ordenar y recorrer, pruebas de signo): crece como $\log_2 n$. En azul, la rejilla (accesos a la tabla): queda plano, alrededor de 6. Las barras son el desvío entre semillas.*

| $n$ | peor caso del árbol ($W(n)+n-2$) | pruebas medidas | pruebas $/\,n$ | rejilla: accesos $/\,n$ (media de 10 semillas; 4 para $2^{16}$) |
|---|---|---|---|---|
| $2^{4}$ | 63 | 57 | 3,56 | 5,16 |
| $2^{8}$ | 2 047 | 1 986 | 7,76 | 6,37 |
| $2^{12}$ | 49 151 | 48 071 | 11,74 | 5,66 |
| $2^{16}$ | 1 048 575 | 1 031 172 | 15,73 | 5,91 |

Pruebas por elemento: $3{,}6\to7{,}8\to11{,}7\to15{,}7$, siempre unas $0{,}3$ por debajo de $\log_2 n$. La rejilla: $5{,}2\to6{,}4\to5{,}7\to5{,}9$, **sin tendencia**, que es lo que predice $6n-O(\log n)$ (la fórmula da $5{,}83$; $5{,}98$; $6{,}00$ para $n=10^2,10^3,10^4$).

### 7.3 Las reconstrucciones: lo que predice el análisis hacia atrás

| $n$ | $2H_n-3$ (teoría) | medido (media de 60 semillas) |
|---|---|---|
| $10^2$ | 7,37 | 7,70 |
| $10^3$ | 11,97 | 11,38 |
| $10^4$ | 16,58 | 17,40 |

Y el trabajo esperado, $\mathbb E[\text{trabajo}]$, contra el medido para $n=2000$ (100 semillas): teoría $11\,977$, medido $12\,176$ (diferencia de $1{,}7\,\%$). Los tests lo exigen dentro del $5\,\%$.

### 7.4 Qué compra el azar

![El papel del azar](ej10_fig4_azar.png)

*Figura 4. Izquierda: reconstrucciones. Barajando, siguen $2H_n-3$; sin barajar la entrada armónica, son $n-2$. Derecha: trabajo por elemento; el segundo caso crece linealmente, es decir, el trabajo total es cuadrático.*

Construí una entrada que **destruye el algoritmo si no se baraja**: `entrada_armonica(n)` son enteros cuyas distancias entre vecinos son $L,\ L/2,\ L/3,\dots$ (estrictamente decrecientes). En ese orden, **cada** inserción baja $\delta$, y hay una reconstrucción por paso:

| $n$ | sin barajar: reconstrucciones | sin barajar: trabajo | barajando: reconstrucciones (media de 20) | barajando: trabajo (media de 20) |
|---|---|---|---|---|
| 500 | **498** $=n-2$ | 126 743 | 10,45 | 2 987 |
| 2000 | **1 998** $=n-2$ | 2 006 993 | 14,30 | 12 518 |

Cuadrático contra lineal: para $n=2000$, $160\times$ más trabajo. **El resultado es el mismo en ambos casos** (pruebas verifican la distancia correcta sin barajar); el azar solo compra la velocidad, que es exactamente lo que dice el análisis: la probabilidad $\le 2/k$ es sobre la permutación.

### 7.5 Un límite honesto: flotantes

El algoritmo supone un $\lfloor x/\delta\rfloor$ **exacto**: es el modelo «real RAM». Con **enteros**, `x // lado` es exacto (el lado $\delta$ es entero) y el programa es correcto sin reservas. Con flotantes de doble precisión, si $x/\delta$ es enorme (por ejemplo, $10^{12}/10^{-9}$), el redondeo de la división puede desplazar un punto a otra celda y romper el argumento de «3 celdas». Por eso las pruebas con flotantes usan datos uniformes en $[0,1)$ y las de rango enorme usan enteros. Para garantizar la corrección con flotantes de rango arbitrario habría que calcular la celda de forma exacta (por ejemplo con racionales), a un costo mayor.

---

## 8. Casos de prueba

`ej10_test.py` tiene **38 pruebas** (`python3 -m unittest ej10_test -v`, unos 8 segundos, sin dependencias). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestAlgoritmosClasicos` | 5 | casos a mano; $n<2$ es error; **todas** las listas de longitud 2 a 6 en $\{0,..,4\}$ contra la fuerza bruta; flotantes y negativos; el lema de los consecutivos (siempre hay un par mínimo consecutivo) |
| `TestModeloAlgebraico` | 6 | la entrada no expone los valores; cada prueba cuesta 1 y da el signo correcto; mergesort del modelo ordena y su peor caso es $W(n)$ ($n\le7$, todas las permutaciones); `par_modelo` correcto en todas las listas pequeñas; peor caso exactamente $W(n)+n-2$; el costo crece como $n\log_2 n$ (razón entre $0{,}9$ y $1{,}1$ hasta $n=2^{14}$) |
| `TestReduccion` | 6 | decide bien la distinción en todas las listas pequeñas; **costo $=$ pruebas del par $+\,1$, exacto**; $n<2$ cuesta 0; con repetidos, todo par mínimo es de iguales; coincide con la distinción directa; **no funciona con la promesa «todos distintos»** |
| `TestSubmodeloDeComparaciones` | 5 | los algoritmos correctos comparan todos los vecinos (todas las permutaciones, $n\le6$); el adversario construye contraejemplos verificados contra ventanas cortas; no encuentra nada contra los correctos; **profundidad óptima exacta $=\lceil\log_2 n!\rceil$** para $n=2,\dots,6$; ordenar+vecinos queda por encima del óptimo |
| `TestRejilla` | 13 | corrección exhaustiva con todas las semillas; sin barajar; enteros grandes y nubes separadas; flotantes; repetidos; $n=2$; determinismo; **$\mathbb E[\text{reconstrucciones}]=2H_n-3$** medido; **trabajo esperado lineal** (dentro del $5\,\%$ de la fórmula y $<6{,}3\,n$); exactamente 3 consultas por inserción; **la entrada armónica fuerza $n-2$ reconstrucciones sin barajar**; barajando cuesta casi lineal ($>10\times$ de diferencia); la entrada armónica es estrictamente decreciente |
| `TestRadix` | 2 | correcto, exhaustivo y aleatorio con varias bases; rechaza flotantes |
| `TestLosTresAcuerdan` | 1 | fuerza bruta, ordenar y recorrer, rejilla, radix y el árbol algebraico dan la misma distancia en 200 listas con negativos |

Las pruebas que dependen del azar usan **semillas fijas**: son deterministas, y las tolerancias están justificadas por el desvío medido de cada cantidad.

---

## 9. Qué se lleva de este ejercicio

1. **La cota inferior vale en un modelo, y el modelo tiene una frontera que se puede señalar.** Aquí la frontera es: *¿puede el algoritmo usar el valor de $x$ como un índice?* El árbol algebraico solo ve signos. La rejilla usa $\lfloor x/\delta\rfloor$ como dirección.
2. **Una reducción es una pieza de dos direcciones.** Leída hacia adelante da un algoritmo; leída hacia atrás da una cota mínima. Esta cuesta una prueba y ninguna transformación de la entrada.
3. **El hecho de que la reducción funcione depende de los repetidos.** Con la promesa «todos distintos» la misma demostración no dice nada. Un teorema es también la lista de sus hipótesis.
4. **El análisis hacia atrás es independiente de la dimensión**: la probabilidad $2/k$ solo cuenta cuántos puntos pertenecen a *todos* los pares más cercanos, y eso es $\le2$ en cualquier dimensión. Lo que sí cambia es la geometría: $3$ celdas en la recta, $25$ en el plano.
5. **El azar compra velocidad, no corrección.** Sin barajar el algoritmo es igual de correcto, pero cuadrático en una entrada explícita. Lo que se vuelve improbable es que muchas inserciones seguidas bajen $\delta$; el resultado nunca estuvo en juego.
6. **Una cota mínima exacta se puede calcular.** Para $n\le7$ la profundidad óptima de distinción en comparaciones es *igual* a $\lceil\log_2 n!\rceil$, comprobado por búsqueda exhaustiva sobre todos los árboles posibles.

---

## Archivos de esta carpeta (ejercicio 10)

| archivo | contenido |
|---|---|
| `ejercicio-10.md` | este documento |
| `ej10_cercano.py` | fuerza bruta y ordenar-y-recorrer; el modelo algebraico ejecutable (`Entrada`); la reducción; el lema de los vecinos y su adversario; la profundidad óptima exacta; la rejilla aleatoria 1D, sus fórmulas esperadas y la entrada armónica; el radix. `python3 ej10_cercano.py` imprime una demostración |
| `ej10_test.py` | las 38 pruebas. `python3 -m unittest ej10_test -v` |
| `ej10_figuras.py` | genera las cuatro figuras (necesita `matplotlib`; tarda unos 20 segundos) |
| `ej10_fig1_reduccion.png` | figura 1 |
| `ej10_fig2_rejilla.png` | figura 2 |
| `ej10_fig3_costos.png` | figura 3 |
| `ej10_fig4_azar.png` | figura 4 |
