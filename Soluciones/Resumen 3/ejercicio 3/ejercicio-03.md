# Ejercicio 3 — Un independiente sacado de un cubrimiento: qué conserva y qué no la reducción

> **Enunciado** (Resumen de la Parte III, ejercicios, #3, *demostración*; capítulos 16 y 21).
> El algoritmo siguiente busca un conjunto independiente grande: calcula un vertex cover $C$ con `cubrimiento_emparejamiento` y devuelve $V - C$. **(a)** Demuestra que devuelve un conjunto independiente. **(b)** Da una familia de grafos, uno para cada $n$ par, donde devuelve el conjunto vacío y el máximo tiene $n/2$ vértices; concluye que no tiene razón constante. **(c)** Demuestra que si el cubrimiento mínimo de $G$ tiene a lo sumo $n/3$ vértices, el conjunto que devuelve tiene al menos la mitad de los vértices de uno máximo. **(d)** El teorema 6 del capítulo 16 usa la misma relación entre los dos problemas. Explica qué conserva esa reducción y qué no, y por qué eso no contradice que la reducción sea correcta.

---

## 0. Resumen de resultados

Notación: $G=(V,E)$ simple, $V=\{0,\dots,n-1\}$; $\tau$ es el tamaño de un vertex cover mínimo y $\alpha$ el de un conjunto independiente máximo; $M$ es el emparejamiento que construye `cubrimiento_emparejamiento`, $C$ el conjunto de sus extremos y $S=V-C$ lo que devuelve el algoritmo.

| Apartado | Resultado |
|---|---|
| **(a)** | $S$ es independiente (dos pruebas: por el lema 5 y por contradicción directa). Además $\lvert S\rvert=n-2\lvert M\rvert$. |
| **(b)** | Con $n/2$ aristas disjuntas, y también con $K_{n/2,\,n/2}$ **sea cual sea el orden de las aristas**, el algoritmo toma todos los vértices: $S=\varnothing$, mientras que $\alpha=n/2$. Ninguna constante $c>0$ cumple $\lvert S\rvert\ge c\,\alpha$. |
| **(c)** | $\lvert S\rvert\ \ge\ n-2\tau\ \ge\ \alpha/2$ si y solo si $\tau\le n/3$. La constante $1/2$ **no se puede mejorar**: $t$ copias de $P_3$ la alcanzan con cualquier orden. |
| **(d)** | La reducción $(G,k)\mapsto(G,n-k)$ conserva la **respuesta**, las **soluciones**, el **óptimo exacto** ($\alpha+\tau=n$) y el **error absoluto** ($\alpha-\lvert V-C\rvert=\lvert C\rvert-\tau$). **No** conserva la **razón** ni el **parámetro**. No hay contradicción: «reducción correcta» solo promete lo primero. |

**Una sola identidad explica (b), (c) y (d).** Si $C$ es *cualquier* cubrimiento con razón $r=\lvert C\rvert/\tau$, el independiente $V-C$ tiene razón
$$\frac{\lvert V-C\rvert}{\alpha}\;=\;1-(r-1)\,\frac{\tau}{n-\tau}.$$
El mismo error de $C$ se mide ahora contra $\alpha=n-\tau$ en vez de contra $\tau$, y el cociente $\tau/(n-\tau)$ no está acotado. Con $r=2$: en (b) vale $\tau/(n-\tau)=1$ y la razón cae a $0$; en (c) vale a lo sumo $\tfrac12$ y la razón queda en al menos $\tfrac12$ (§5).

**Archivos** (en esta misma carpeta): `ejercicio_03.py` (el algoritmo, las familias de grafos y los óptimos exactos; reutiliza sin cambios las funciones del libro que ya trae `ejercicio_01.py`), `test_ejercicio_03.py` (28 casos de prueba, §6), `salida_tests_03.txt` (la última corrida: `28 pruebas, todas pasan`), `figuras_03.py` y las cuatro figuras `fig-e3-*.png`. Para reproducir: `python3 test_ejercicio_03.py && python3 figuras_03.py`. Solo hace falta la biblioteca estándar (y `matplotlib` para las figuras). Todos los cocientes se calculan con `Fraction`.

---

## 1. Lo que hay que fijar antes de demostrar

### El algoritmo

```python
def independiente_por_cubrimiento(n, aristas):
    C, M = cubrimiento_emparejamiento(aristas)   # cap. 21, §3
    return set(range(n)) - C, C, M               # S = V - C
```

Hay que pasar $n$ porque los vértices **aislados** no aparecen en ninguna arista, nunca entran en $C$ y por tanto siempre quedan en $S$.

### Tres hechos del libro, con la referencia de dónde salen

* **(F1) El cubrimiento y su emparejamiento** (cap. 21, §3, teorema 2). $C$ es un vertex cover; $M$ es un emparejamiento **maximal**; $C$ es exactamente el conjunto de extremos de $M$, de modo que $\lvert C\rvert=2\lvert M\rvert$.
* **(F2) Lema 1 del cap. 21.** Si $M$ es un emparejamiento y $T$ un cubrimiento, $\lvert T\rvert\ge\lvert M\rvert$. En particular $\lvert M\rvert\le\tau$.
* **(F3) Lema 5 del cap. 16.** $S$ es independiente $\iff V-S$ es un vertex cover. Como $S\mapsto V-S$ es una biyección entre conjuntos independientes y cubrimientos que manda tamaño $k$ a tamaño $n-k$, **máximo ↔ mínimo** y
$$\alpha+\tau=n .$$

### Sobre «el orden de las aristas»

El enunciado no fija el orden, así que toda afirmación debe valer **para todo orden**. Hay una forma más cómoda de decirlo:

> **Las salidas posibles de `cubrimiento_emparejamiento`, al variar el orden de las aristas, son exactamente los emparejamientos maximales de $G$.**

*Demostración.* ($\subseteq$) Es (F1). ($\supseteq$) Sea $M$ un emparejamiento maximal. Si se recorren **primero** las aristas de $M$ y después las demás, cada arista de $M$ está descubierta cuando le toca (sus extremos son distintos de los de las anteriores de $M$), así que el algoritmo las toma todas; y cada arista que no es de $M$ ya está tocada, porque $M$ es maximal. La salida es $M$. $\square$

(`test_a_salidas_posibles_son_los_emparejamientos_maximales` lo comprueba con **todas las permutaciones** de las aristas de todos los grafos con $n\le5$ y hasta 6 aristas; `test_a_orden_que_produce_cualquier_maximal` comprueba la construcción de la ida y vuelta.)

Entonces «para todo orden» equivale a «para todo emparejamiento maximal $M$», con
$$S=V-V(M),\qquad \lvert S\rvert=n-2\lvert M\rvert .\tag{$\ast$}$$
Esta fórmula es la que usan (b) y (c).

---

## 2. (a) $V-C$ es independiente

**Teorema.** Para todo grafo y todo orden de las aristas, $S=V-C$ es un conjunto independiente. Se calcula en tiempo $O(n+m)$.

**Prueba 1 (con el lema 5).** Por (F1), $C$ es un vertex cover. Por el lema 5 aplicado al conjunto $S=V-C$, que cumple $V-S=C$: como $V-S$ es un vertex cover, $S$ es independiente. $\square$

**Prueba 2 (directa, sin el lema).** Supón que $u,v\in S$ y que $\{u,v\}\in E$. Como $C$ solo crece durante el recorrido y al final ni $u$ ni $v$ están en él, **en ningún momento** estuvo $u$ ni $v$ en $C$. En particular, cuando el recorrido llegó a la arista $\{u,v\}$ ninguno de sus extremos estaba en $C$, y el algoritmo la habría tomado, metiendo $u$ y $v$ en $C$. Contradicción. $\square$

**Tiempo.** El algoritmo del libro cuesta $O(n+m)$ con un arreglo de marcas; calcular $V-C$ agrega $O(n)$.

**Notas.**

* $S=\varnothing$ **es** independiente (no hay arista con los dos extremos en él). Eso importa en (b): el algoritmo es *correcto* aunque devuelva el vacío; lo que falla es su calidad.
* Por (F1) $\lvert C\rvert=2\lvert M\rvert$, y por ($\ast$) $\lvert S\rvert=n-2\lvert M\rvert$.
* En el $C_5$ del ejercicio 1 el cubrimiento del emparejamiento era $\{0,1,2,3\}$; aquí devuelve $S=\{4\}$ (un vértice) frente a $\alpha=2$: razón $1/2$.

(`test_a_sale_independiente_y_complemento_de_cubrimiento` lo verifica en 3 000 grafos al azar con $n\le12$: $S$ es independiente, $C$ cubre, $S\sqcup C=V$ y $\lvert S\rvert=n-2\lvert M\rvert$. `test_a_con_vertices_aislados` verifica que los aislados quedan siempre en $S$.)

---

## 3. (b) Una familia donde devuelve el vacío

### Familia 1: $n/2$ aristas disjuntas

Para cada $n$ par, $n\ge2$, sea $G_n$ el grafo de $n$ vértices con las $n/2$ aristas $\{0,1\},\{2,3\},\dots,\{n-2,n-1\}$.

* **El algoritmo.** Las aristas son disjuntas, así que cuando le toca a cada una sus dos extremos están fuera de $C$ (nadie los ha tocado), y la toma. Al final $C=V$ y $S=V-C=\varnothing$. Pasa con cualquier orden.
* **El óptimo.** Un independiente tiene a lo sumo un extremo de cada arista, luego $\alpha\le n/2$; y tomar un extremo de cada arista da un independiente de tamaño $n/2$. Entonces $\alpha(G_n)=n/2$.

### Familia 2 (robusta): $K_{m,m}$, $n=2m$

Una objeción: $G_n$ es muy particular, porque ni siquiera es conexo. La familia $K_{m,m}$ es conexa y, además, **el orden de las aristas ya no importa**.

**Lema.** En $K_{m,m}$ todo emparejamiento maximal tiene $m$ aristas.

*Demostración.* Sea $M$ maximal con $\lvert M\rvert<m$. Cada arista de $M$ usa un vértice de cada lado, así que quedan sin emparejar al menos un vértice $a$ del lado izquierdo y al menos uno $b$ del derecho. Pero $\{a,b\}$ es una arista de $K_{m,m}$ y ninguno de sus extremos está en $M$: se podría agregar a $M$, que no sería maximal. Contradicción. $\square$

Por la equivalencia de la §1, **para cualquier orden** el algoritmo devuelve $C=V$ y $S=\varnothing$. Y $\alpha(K_{m,m})=m=n/2$: un lado entero es independiente; y todo independiente cae dentro de un solo lado, porque cada par izquierda–derecha es una arista.

![El algoritmo devuelve el conjunto vacío](fig-e3-1-familias.png)

*Figura 1. Izquierda: $n/2$ aristas disjuntas. Centro: $K_{3,3}$, con cualquier orden. Derecha: $K_{3,3}$ más un vértice aislado (§3, observaciones). Azul: $C$. Verde: $S$. Anillo naranja: un independiente máximo.*

### Conclusión: no tiene razón constante

Por la definición del cap. 21, §1, un algoritmo de maximización es una $c$-aproximación si $v(A(I))\ge c\cdot\mathrm{OPT}(I)$ para **toda** entrada $I$, con $c$ una constante, $0<c\le1$. Supón que el algoritmo lo fuera. Sobre $G_n$ (o sobre $K_{n/2,n/2}$) daría
$$0=\lvert S\rvert\ \ge\ c\cdot\frac n2\;>\;0,$$
contradicción para todo $n\ge2$ par y todo $c>0$. Luego **no existe ninguna constante** $c>0$ que sirva, ni siquiera $c=10^{-9}$: el cociente $\lvert S\rvert/\alpha$ es $0$. $\square$

(`test_b_perfecto_devuelve_vacio_y_alfa_es_n_medios` recorre $n=2,4,\dots,40$; `test_b_bipartito_completo_todos_los_maximales_son_perfectos` enumera **todos** los emparejamientos maximales de $K_{m,m}$ para $m\le4$ y comprueba que tienen $m$ aristas; `test_b_ninguna_constante_funciona` evalúa la desigualdad con $c=1,\ \tfrac12,\ 10^{-3},\ 10^{-9}$.)

### Observaciones

1. **No es un problema del conjunto vacío.** Arreglar «si sale vacío, devuelve un vértice» no sirve. Toma $K_{m,m}$ más un vértice aislado $w$ (figura 1, derecha): el algoritmo devuelve $S=\{w\}$, pero $\alpha=m+1$, la razón es $1/(m+1)=2/(n+1)$ y sigue sin cota constante (`test_b_arreglar_el_vacio_no_basta`).
2. **El orden importa en otros grafos.** En el camino $P_6$ con las aristas en orden natural sale el vacío; con el orden $\{1,2\},\{3,4\},\{4,5\},\{0,1\},\{2,3\}$ sale $\{0,5\}$ (2 de $\alpha=3$) (`test_b_el_camino_depende_del_orden`). Por eso las familias de arriba se eligieron de forma que **ningún orden** las salve.

---

## 4. (c) Si $\tau\le n/3$, el resultado tiene al menos la mitad de un máximo

Esta es una demostración de aproximación, y sigue la forma que el Resumen (§4) da para ellas: algoritmo, factibilidad, cota del óptimo, razón, tiempo.

**Teorema.** Para todo grafo $G$ y todo orden de las aristas, $\ \lvert S\rvert\ \ge\ n-2\tau$. En consecuencia, si $\tau\le n/3$ entonces $\lvert S\rvert\ge\alpha/2$.

* *Algoritmo y factibilidad:* §2, $S$ es independiente.
* *Cota del óptimo.* $\alpha=n-\tau\le n-\lvert M\rvert$. Se obtiene de (F3), $\alpha=n-\tau$, y de (F2), $\tau\ge\lvert M\rvert$. Para un problema de **maximizar**, la cota es **por arriba**, y el algoritmo la calcula con su propio $M$.
* *Razón.* Por ($\ast$), $\lvert S\rvert=n-2\lvert M\rvert$. Con $\lvert M\rvert\le\tau$ (F2):
$$\lvert S\rvert\;=\;n-2\lvert M\rvert\;\ge\;n-2\tau .$$
Ahora, si $\tau\le n/3$:
$$n-2\tau\;\ge\;\frac{n-\tau}{2}\iff 2n-4\tau\ge n-\tau\iff n\ge3\tau ,$$
que es la hipótesis. Y $\tfrac{n-\tau}{2}=\tfrac{\alpha}{2}$ por (F3). Juntando,
$$\lvert S\rvert\ \ge\ n-2\tau\ \ge\ \frac{\alpha}{2}.\qquad\square$$
* *Tiempo:* $O(n+m)$.

(Si $\tau\le n/3$ y $n\ge1$, entonces $\alpha\ge 2n/3>0$, así que el cociente está bien definido.)

### Qué dice la demostración, leída más fino

**La cota general.** Sin hipótesis, el teorema da para $c=\tau/n$
$$\frac{\lvert S\rvert}{\alpha}\ \ge\ \frac{n-2\tau}{n-\tau}=\frac{1-2c}{1-c}.$$
Esa curva vale $1$ en $c=0$, $\tfrac12$ en $c=\tfrac13$ (el umbral del enunciado) y llega a $0$ en $c=\tfrac12$, que es el caso de (b):

| $c=\tau/n$ | $0{,}1$ | $\tfrac14$ | $\tfrac13$ | $0{,}4$ | $0{,}45$ | $\tfrac12$ |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| razón garantizada | $\tfrac89\approx0{,}89$ | $\tfrac23$ | $\tfrac12$ | $\tfrac13$ | $\tfrac2{11}\approx0{,}18$ | $0$ |

**El umbral $n/3$ no es arbitrario:** es exactamente donde la curva cruza $\tfrac12$. Si la hipótesis solo dijera $\tau\le0{,}4\,n$, la garantía caería a $1/3$.

### La constante $1/2$ no se puede mejorar

**Familia ajustada: $t$ copias disjuntas de $P_3$** (caminos $a-b-c$). Aquí $n=3t$.

* $\tau=t$: cada copia necesita un vértice, y el centro $b$ cubre sus dos aristas. Luego $\tau=n/3$ (se cumple la hipótesis **con igualdad**).
* $\alpha=2t$: las dos hojas de cada copia (como mucho dos vértices por copia, que no sean adyacentes).
* El algoritmo, **con cualquier orden**: en cada copia, la primera arista examinada contiene al centro $b$ y a una hoja, y los mete en $C$; la otra arista toca a $b$ y queda cubierta. Cada copia aporta **una** hoja a $S$. Por tanto $\lvert S\rvert=t=\alpha/2$.

![Tres copias de P3](fig-e3-2-p3.png)

*Figura 2. Tres copias de $P_3$, con un orden distinto en la copia central (primero la arista $\{b,c\}$). Siempre queda una hoja por copia.*

**Más en general**, con $a$ copias de $P_3$, $b$ copias de $K_2$ e $i$ vértices aislados: $n=3a+2b+i$, $\tau=a+b$, $\alpha=2a+b+i$, y el algoritmo devuelve **exactamente** $n-2\tau=a+i$ vértices con cualquier orden. Es decir, la cota $\lvert S\rvert\ge n-2\tau$ **se alcanza** en todos los valores de $c\in[0,\tfrac12]$ que esas uniones producen (los puntos naranja de la figura 3).

![La curva de la cota](fig-e3-3-curva.png)

*Figura 3. Cada punto gris es un grafo (todos los de $n$ entre 2 y 5, y 3 000 al azar con $n=6,\dots,10$), con su **peor** orden: $\lvert S\rvert=n-2\nu$ con $\nu$ el mayor emparejamiento. Ninguno queda por debajo de la curva roja, y las uniones de $P_3$, $K_2$ y aislados (naranja) caen exactamente sobre ella.*

### La hipótesis no se puede quitar

$P_3\sqcup K_2$ tiene $n=5$ y $\tau=2>5/3$. El algoritmo devuelve 1 vértice (la hoja de $P_3$), y $\alpha=3$: $2\cdot1<3$ (`test_c_sin_la_hipotesis_falla`). Con $\tau\le n/3$ no habría pasado.

### El algoritmo puede certificar su propia garantía

La demostración usa solo $\lvert M\rvert$, que el algoritmo **conoce**, no $\tau$, que no. Con $m=\lvert M\rvert$:
$$\alpha\le n-m\quad\Longrightarrow\quad\frac{\lvert S\rvert}{\alpha}\ \ge\ \frac{n-2m}{n-m},\qquad\text{y si } 3m\le n,\ \text{la garantía } \tfrac12 \text{ se cumple}.$$
Como $m\le\tau$, la condición $3m\le n$ es **más débil** que $\tau\le n/3$: se cumple en más grafos, y se **verifica mirando la salida**. Es el segundo trabajo de la cota del Resumen (§3, «una cota del óptimo hace dos trabajos»): sirve para la demostración y como certificado sobre la entrada concreta (`garantia_a_posteriori`, probada en `test_c_certificado_a_posteriori`).

(Pruebas: `test_c_cota_dura_exhaustiva_n_hasta_5` verifica $\lvert S\rvert\ge n-2\tau$ y, si $\tau\le n/3$, $2\lvert S\rvert\ge\alpha$ para **todos** los grafos con $n\le5$ y **todas** sus salidas posibles, es decir, todos sus emparejamientos maximales; `test_c_al_azar_n_hasta_9` lo repite con 1 500 grafos al azar; `test_c_ajustada_p3_disjuntos_con_cualquier_orden` y `test_c_ajustada_en_cada_c_con_mezclas` prueban que la cota es ajustada. La hipótesis aparece en cientos de casos, así que no son pruebas vacías.)

---

## 5. (d) Qué conserva la reducción $(G,k)\mapsto(G,n-k)$ y qué no

**La reducción.** El teorema 6 del cap. 16 demuestra CONJUNTO-INDEPENDIENTE $\le_p$ VERTEX-COVER con $f(G,k)=(G,n-k)$; sus dos direcciones son el lema 5 leído de un lado y del otro. Lo que usa el algoritmo de este ejercicio es la **misma relación** $S\leftrightarrow V-S$, ahora aplicada a soluciones y no a la pregunta de decisión.

### Lo que conserva

1. **La respuesta (el sí/no).** Es lo que demuestra el teorema 6: $\alpha\ge k\iff\tau\le n-k$. (Incluye $k>n$, porque $n-k<0$ hace falso también al otro lado.) `test_d_conserva_la_respuesta_teorema_6` lo comprueba con 400 grafos y todo $k$ de $-1$ a $n+2$.
2. **Las soluciones, en las dos direcciones.** $S\mapsto V-S$ es una biyección entre independientes y cubrimientos, calculable en tiempo lineal. Una solución de un problema da una del otro, que es lo que hace falta para una reducción que no solo decide sino que **encuentra** (como la del cap. 18, cuya vuelta lee la asignación a partir del independiente).
3. **El óptimo exacto.** $\alpha=n-\tau$ (F3), y los óptimos se corresponden: un independiente máximo es el complemento de un cubrimiento mínimo (figura 5 del ejercicio 1: 5 de cada lado en $C_5$).
4. **El error absoluto.** Para **cualquier** cubrimiento $C$ (no solo el del emparejamiento):
$$\alpha-\lvert V-C\rvert=(n-\tau)-(n-\lvert C\rvert)=\lvert C\rvert-\tau .$$
Lo que le falta a $C$ para ser óptimo es exactamente lo que le falta a $V-C$.

(`test_d_conserva_el_optimo_exacto` y `test_d_conserva_el_error_absoluto`, este último con cubrimientos arbitrarios completados al azar.)

### Lo que NO conserva

**1. La razón.** Con $r=\lvert C\rvert/\tau$ y $\tau\ge1$:
$$\frac{\lvert V-C\rvert}{\alpha}=\frac{n-\lvert C\rvert}{n-\tau}=1-\frac{\lvert C\rvert-\tau}{n-\tau}=1-(r-1)\,\frac{\tau}{n-\tau}.$$
La razón $r$ no pasa tal cual: se multiplica el error $r-1$ por $\tau/(n-\tau)$, que depende de qué tan grande es el cubrimiento mínimo y **no está acotado** (crece sin límite cuando $\tau\to n/2$). Tres grafos con **la misma** razón $r=2$ para el cubrimiento dan razones de independiente muy distintas:

| Grafo | $n$ | $\tau$ | $\lvert C\rvert$ | $r$ | $\tau/(n-\tau)$ | razón del independiente |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| $K_{3,3}$ | 6 | 3 | 6 | 2 | 1 | $1-1=\mathbf{0}$ |
| 3 copias de $P_3$ | 9 | 3 | 6 | 2 | $\tfrac12$ | $1-\tfrac12=\mathbf{\tfrac12}$ |
| 2 copias de $P_3$ + 2 aislados | 8 | 2 | 4 | 2 | $\tfrac13$ | $1-\tfrac13=\mathbf{\tfrac23}$ |

![Lo que cruza la reducción](fig-e3-4-reduccion.png)

*Figura 4. Para cada grafo, la barra de arriba es el óptimo ($\tau+\alpha=n$) y la de abajo lo que da el algoritmo ($\lvert C\rvert+\lvert S\rvert=n$). La franja naranja $g=\lvert C\rvert-\tau$ es lo que sobra en azul y falta en verde: el mismo error absoluto a los dos lados, que es muy distinto en proporción.*

Esa fórmula es el puente con los otros apartados: con $r\le2$ la razón del independiente es al menos $1-\tau/(n-\tau)=(n-2\tau)/(n-\tau)$, la curva de (c). Positiva si $\tau<n/2$, al menos $\tfrac12$ si $\tau\le n/3$, y cero en $K_{m,m}$ (b). **El teorema (c) es esta fórmula leída en el rango donde da algo útil.** (`test_d_formula_de_la_razon` verifica la identidad exacta, con fracciones, en más de 1 000 grafos; `test_d_la_misma_razon_2_da_razones_distintas_al_otro_lado` los tres grafos de la tabla.)

**2. El parámetro.** $k\mapsto n-k$: un parámetro chico de un lado es grande del otro (un cubrimiento de tamaño $k$ pequeño da un independiente de $n-k$). Por eso el algoritmo FPT de vertex cover del cap. 20, §8 no pasa a independiente por esta reducción (es el ejercicio 8 del cap. 20).

**3. Un contraste.** El complemento del cap. 16, §9 (CLIQUE $\leftrightarrow$ CONJUNTO-INDEPENDIENTE) sí lleva cada solución a **otra del mismo tamaño**: $\alpha(G)=\omega(\overline G)$ y los conjuntos coinciden, así que conserva el valor, y con él la razón (`test_d_complemento_si_conserva_el_valor`). La diferencia no es «las reducciones no conservan razones» sino que esta, $k\mapsto n-k$, es una transformación **decreciente y afín** del valor, y no una identidad.

### Por qué no contradice que la reducción sea correcta

1. **«Correcta» promete menos de lo que aquí se le exige.** Una reducción $A\le_p B$ es correcta si $f$ es calculable en tiempo polinomial y $x\in A\iff f(x)\in B$ (cap. 16, §5). El teorema 6 demuestra exactamente eso, y el código del libro y `test_d_conserva_la_respuesta_teorema_6` lo confirman. **Nunca afirmó** nada sobre soluciones aproximadas.
2. **Transportar la aproximabilidad es otra propiedad.** Hace falta, además, una forma de volver de una solución aproximada a otra aproximada, con una cota sobre cómo se transforma el error. Aquí esa cota es el factor $\tau/(n-\tau)$ de arriba, que no está acotado: la propiedad es falsa, y sin embargo la reducción es correcta, porque eran dos propiedades distintas. El Resumen (§3, «una reducción lleva más que un sí o un no») lo dice con esta misma reducción: conserva el óptimo exacto, y no conserva ni el parámetro ni la razón.
3. **No podría conservarla.** Si $(G,k)\mapsto(G,n-k)$ transportara la razón 2 de vertex cover, tendríamos una aproximación de razón constante para conjunto independiente. La literatura (no el libro) dice lo contrario: conjunto independiente no admite un algoritmo polinomial que garantice $\lvert S\rvert\ge n^{-(1-\varepsilon)}\,\alpha$ para ningún $\varepsilon>0$ salvo que P $=$ NP (Håstad, 1999, bajo una hipótesis algo más fuerte; Zuckerman, 2007, bajo P $\ne$ NP). El libro no demuestra eso: dice que no da ni la razón 2 ni el algoritmo FPT para conjunto independiente. Este ejercicio muestra la versión que sí se puede demostrar aquí: la tubería «cubrimiento de emparejamiento, complemento» **concretamente** falla (b), y falla gradualmente según (c).
4. **La reducción sigue siendo lo que el capítulo 16 dice que es.** Sirve para el corolario 7: los tres problemas están en P o ninguno lo está, y si uno es NP-completo, los tres lo son.

| Propiedad | ¿La conserva $(G,k)\mapsto(G,n-k)$? | Razón |
|---|:-:|---|
| respuesta sí/no | **sí** | teorema 6 |
| soluciones (ida y vuelta) | **sí** | $S\leftrightarrow V-S$, lema 5 |
| óptimo exacto | **sí** | $\alpha+\tau=n$ |
| error absoluto | **sí** | $\alpha-\lvert V-C\rvert=\lvert C\rvert-\tau$ |
| razón de aproximación | **no** | $1-(r-1)\tau/(n-\tau)$, no acotado |
| parámetro | **no** | $k\mapsto n-k$ |

---

## 6. Casos de prueba

`python3 test_ejercicio_03.py` corre 28 pruebas, todas con aserciones exactas (fracciones, no flotantes) y sin depender de nada fuera de la carpeta. La parte exhaustiva cubre **todos** los grafos con $n\le5$ y **todas** las salidas posibles del algoritmo (los emparejamientos maximales); el resto usa grafos al azar con semilla fija.

| Prueba | Qué respalda |
|---|---|
| `test_a_sale_independiente_y_complemento_de_cubrimiento` | §2: $S$ independiente, $C$ cubre, $S\sqcup C=V$, $\lvert S\rvert=n-2\lvert M\rvert$ (3 000 grafos) |
| `test_a_vacio_es_independiente` | §2: el vacío cuenta como independiente |
| `test_a_prueba_directa_por_contradiccion` | §2: toda arista termina con un extremo en $C$ (prueba 2) |
| `test_a_con_vertices_aislados` | §1/§2: los aislados quedan siempre en $S$ |
| `test_a_salidas_posibles_son_los_emparejamientos_maximales` | §1: salidas posibles $=$ emparejamientos maximales (todas las permutaciones) |
| `test_a_orden_que_produce_cualquier_maximal` | §1: poner primero las aristas de $M$ produce exactamente $M$ |
| `test_a_lema5_exhaustivo_n_hasta_5` | §1/§5: lema 5 en todos los subconjuntos, y $\tau+\alpha=n$ con la fuerza bruta del libro |
| `test_b_perfecto_devuelve_vacio_y_alfa_es_n_medios` | §3: familia 1, $n=2,4,\dots,40$ |
| `test_b_perfecto_cualquier_orden` | §3: familia 1 con órdenes al azar |
| `test_b_bipartito_completo_todos_los_maximales_son_perfectos` | §3: lema de $K_{m,m}$ (todos los maximales, $m\le4$) y órdenes al azar hasta $m=8$ |
| `test_b_bipartito_completo_alfa_es_m` | §3: $\alpha(K_{m,m})=m$ |
| `test_b_ninguna_constante_funciona` | §3: $0\ge c\,n/2$ es falso para cada $c$ probada |
| `test_b_arreglar_el_vacio_no_basta` | §3, observación 1: $K_{m,m}$ + aislado da razón $1/(m+1)$ |
| `test_b_el_camino_depende_del_orden` | §3, observación 2 |
| `test_c_cota_dura_exhaustiva_n_hasta_5` | §4: $\lvert S\rvert\ge n-2\tau$ y $2\lvert S\rvert\ge\alpha$ si $\tau\le n/3$, en todos los grafos y todas las salidas |
| `test_c_al_azar_n_hasta_9` | §4: lo mismo en 1 500 grafos al azar |
| `test_c_certificado_a_posteriori` | §4: $\alpha\le n-\lvert M\rvert$ y la garantía calculable $(n-2m)/(n-m)$ |
| `test_c_ajustada_p3_disjuntos_con_cualquier_orden` | §4: $\lvert S\rvert=t=\alpha/2$, $\tau=n/3$ |
| `test_c_ajustada_en_cada_c_con_mezclas` | §4: $\lvert S\rvert=n-2\tau$ exacto en las uniones de $P_3$, $K_2$ y aislados |
| `test_c_sin_la_hipotesis_falla` | §4: $P_3\sqcup K_2$ |
| `test_d_conserva_la_respuesta_teorema_6` | §5: sí/no, incluidos los $k$ fuera de rango |
| `test_d_conserva_el_optimo_exacto` | §5: $\alpha=n-\tau$ |
| `test_d_conserva_el_error_absoluto` | §5: $\alpha-\lvert V-C\rvert=\lvert C\rvert-\tau$ para cubrimientos arbitrarios |
| `test_d_formula_de_la_razon` | §5: $\lvert S\rvert/\alpha=1-(r-1)\tau/(n-\tau)$ exacto |
| `test_d_la_misma_razon_2_da_razones_distintas_al_otro_lado` | §5: los tres grafos de la tabla |
| `test_d_complemento_si_conserva_el_valor` | §5: $\alpha(G)=\omega(\overline G)$ |
| `test_d_el_parametro_no_se_conserva` | §5: $k\mapsto n-k$ |
| `test_peor_orden_es_n_menos_2_nu` | figura 3: el peor orden da $n-2\nu(G)$ |

---

## 7. Errores que este ejercicio invita a cometer

1. **Decir que el conjunto vacío «no es» un independiente** y concluir que el algoritmo es incorrecto en (b). Es correcto: el problema de (b) es la **calidad**, no la validez.
2. **Dar como familia de (b) un camino $P_n$ sin fijar el orden de las aristas.** El resultado depende del orden (§3, observación 2). Con $n/2$ aristas disjuntas o con $K_{m,m}$ no hay manera de salvarse.
3. **Tomar «razón constante» como «razón finita»** y pensar que, como $\alpha/\lvert S\rvert$ no está definida, la afirmación es vacía. La definición del libro para maximizar es $v\ge c\cdot\mathrm{OPT}$ con $c>0$ **fijo**: con $v=0$ es falsa para todo $c$.
4. **Usar $\alpha\ge n/2$ en (c)** (que es falso, p. ej. en $K_n$) o confundir $\tau\le n/3$ con $\lvert M\rvert\le n/3$. La demostración necesita $\lvert M\rvert\le\tau$ (F2) y $\alpha=n-\tau$ (F3), y la hipótesis $n\ge3\tau$ aparece exactamente en la última desigualdad.
5. **Concluir que $1/2$ es solo una cota floja.** Es ajustada: con $P_3$ disjuntos se alcanza con **cualquier** orden, y la cota general $n-2\tau$ se alcanza para todos los $c\in[0,\tfrac12]$ de las uniones.
6. **Responder (d) con «la reducción conserva todo» o con «no sirve».** Ni una ni otra: conserva respuesta, soluciones, óptimo y error absoluto, y no conserva la razón ni el parámetro; es correcta y útil para decidir, y ese es el único contrato que firma.
7. **Citar la razón 2 de vertex cover como si valiera para independiente** «por reducción». La fórmula de la §5 muestra por qué no: el mismo error de $C$ se mide contra $n-\tau$ en vez de contra $\tau$.
