# Ejercicio 9 — 3-SAT → conjunto independiente, compuesto con `independiente_max`

> **Enunciado** (Resumen de la Parte III, ejercicios, #9, *implementar y medir*; usa los capítulos 17, 18, 20).
> Compón la reducción de 3-SAT a conjunto independiente del capítulo 18, §2 con `independiente_max` del capítulo 20, §10, y úsalo para decidir fórmulas al azar con $n$ de 3 a 6 variables y $m = 2n$ y $m = 4n$ cláusulas. Cuenta las llamadas a `rec` y compáralas con los $2^n$ casos de la fuerza bruta sobre la fórmula y con la cota $2\alpha^{3m}$ del teorema 7 del capítulo 20. Explica lo que ves con el tamaño de la instancia que produce la reducción. ¿Por qué el teorema 8 del capítulo 20 puede usar esta misma reducción para pasar la ETH, si como algoritmo es tan mala?

---

## 0. Resumen de resultados

| Qué se pide | Resultado |
|---|---|
| **La composición decide bien** | Coincide con la fuerza bruta en las 255 fórmulas sobre $x_1,x_2,x_3$, en las **820** fórmulas del experimento (una por una, el experimento se detiene si falla alguna) y en las baterías de fórmulas plantadas e insatisfacibles de los tests. Dos reducciones defectuosas (sin triángulos; un vértice por literal) fallan en **60 de 60** fórmulas cada una, así que la batería sí detecta una reducción mala (§6). |
| **Llamadas contra $2^n$** | En las 8 celdas pedidas la media de llamadas a `rec` **supera $2^n$**: ×4,4 a ×8,0 con $m=2n$ y ×35,9 a ×537 con $m=4n$ ($n=3$ a $6$), y el cociente **crece con $n$** en cada paso. En tiempo real la composición es entre ×40 y ×12 975 más lenta que la fuerza bruta. |
| **Llamadas contra $2\alpha^{3m}$** | La cota se cumple en **todas** las instancias (también `llamadas` $\le C(N)$, la recurrencia exacta), pero queda entre **19 y 695 654 veces** por encima de la media medida, y la holgura crece con $N$: las llamadas crecen como $\approx 1{,}16^N$ ($m=2n$) y $\approx 1{,}14^N$ ($m=4n$), no como $1{,}3803^N$. |
| **Qué se ve con el tamaño** | La reducción convierte $n$ variables en $N=3m=6n$ o $12n$ vértices. `independiente_max` solo ve $N$, y una base $b$ por vértice se vuelve $b^{6}$ o $b^{12}$ **por variable**: con la base probada $\alpha$ son $6{,}92^n$ y $47{,}8^n$; midiendo, $2{,}45^n$ y $4{,}94^n$; la fuerza bruta es $2^n$. Para empatar con ella haría falta $b<2^{1/6}=1{,}1225$ (con $m=2n$) o $b<2^{1/12}=1{,}0595$ (con $m=4n$), y el mejor algoritmo que cita el capítulo es $1{,}1996$. |
| **¿Y el teorema 8?** | El teorema **no ejecuta** la composición: supone un algoritmo hipotético $A$ en $2^{o(N)}$ y llega a una contradicción. Ahí la constante $3c$ del tamaño $N\le 3cn$ **desaparece** dentro del $o(\cdot)$; lo único que se le exige a la reducción es que el grafo sea de tamaño **lineal en $n$**, y eso lo da el lema de esparcimiento (sin él, $m$ podría ser $\sim n^3$). Como algoritmo, en cambio, la constante está en el exponente de la base y es lo que decide (§4 y §5). |

**Archivos de esta carpeta (los de este ejercicio).**

| Archivo | Contenido |
|---|---|
| `ejercicio_09.py` | las funciones del libro (cap. 18 y 20) sin cambiar su lógica, la composición `decidir`, el oráculo con contador y dos reducciones defectuosas (§6) |
| `experimento_09.py` | el experimento, con semilla fija por celda; los datos quedan en `datos_09.json` (820 instancias) |
| `tablas_09.py` | imprime desde `datos_09.json` todas las tablas de este texto (`tablas_09.txt`) |
| `test_ejercicio_09.py` | 21 casos de prueba (§7); `salida_tests_09.txt` guarda la última corrida |
| `figuras_09.py` | genera las cinco figuras `fig-09-*.png` |

Solo hace falta la biblioteca estándar (más `matplotlib` para las figuras). Para reproducir todo: `python3 experimento_09.py 100 3 4 5 6` (unos 2,5 minutos), `python3 test_ejercicio_09.py`, `python3 figuras_09.py`.

---

## 1. Qué se está componiendo

### La reducción (cap. 18, §2)

Para una fórmula $\varphi=C_1\wedge\dots\wedge C_m$ de 3-SAT (cada cláusula con tres literales sobre tres variables distintas), el grafo $G_\varphi$ tiene un vértice $(j,i)$ por cada **aparición** $i\in\{0,1,2\}$ de un literal en la cláusula $C_j$, una arista entre los tres vértices de cada cláusula (un **triángulo**) y una arista de **conflicto** entre dos apariciones de literales opuestos ($x$ y $\neg x$). El tamaño pedido es $k=m$.

![La reducción en la fórmula del libro](fig-09-1-reduccion.png)

*Figura 1. Izquierda: $G_\varphi$ para $\varphi=(x_1\vee\neg x_2\vee x_3)\wedge(\neg x_1\vee x_2\vee x_3)\wedge(\neg x_1\vee\neg x_2\vee\neg x_3)$, la fórmula del capítulo 18. Los vértices verdes son un independiente de tamaño $m=3$, que es la asignación $x_1=x_2=x_3=$ falso. Derecha: lo que la reducción hace con el tamaño en las celdas del ejercicio.*

Lo que se usa de ella, con su prueba (la del teorema 1 del capítulo 18, en la forma que necesita este ejercicio):

* **Tamaño.** $N=3m$ vértices. Las aristas son $3m$ de triángulo más las de conflicto; como las tres variables de una cláusula son distintas, dos apariciones de la misma cláusula nunca son opuestas, y las de conflicto son exactamente los pares (aparición de $x$, aparición de $\neg x$): si $p_x$ y $q_x$ son las apariciones de $x$ y de $\neg x$, hay $\sum_x p_xq_x$ (`test_tamano_del_grafo` lo comprueba en 400 fórmulas). Para $\varphi_1$ de la figura: $9$ vértices y $9+6=15$ aristas.
* **$\alpha(G_\varphi)\le m$.** Un triángulo aporta a lo sumo un vértice a un conjunto independiente, y hay $m$ triángulos. Por eso decidir con «$\alpha\ge m$» o con «$\alpha=m$» es lo mismo; el código usa $\ge$.
* **$\varphi$ es satisfacible $\iff\alpha(G_\varphi)=m$.** ($\Rightarrow$) Con una asignación que cumple $\varphi$, se toma en cada cláusula una aparición de un literal verdadero: $m$ vértices, uno por triángulo, y ninguna arista de conflicto los une porque $x$ y $\neg x$ no son ambos verdaderos. ($\Leftarrow$) Un independiente de tamaño $m$ tiene **exactamente un** vértice por triángulo; la asignación «el literal de cada vértice elegido es verdadero» está bien definida porque $x$ y $\neg x$ no pueden estar ambos (son adyacentes), y cumple todas las cláusulas.
* **Costo.** Recorrer los pares de $3m$ vértices es $O(m^2)$.

### La composición

`independiente_max(n, aristas)` pide los vértices numerados $0,\dots,n-1$ y devuelve la pareja (tamaño del independiente máximo, número de llamadas a `rec`). El vértice $(j,i)$ pasa a $3j+i$ (`a_enteros`), y la decisión es $\alpha\ge m$:

```python
def decidir(phi, reduccion=a_independiente):
    V, E, k = reduccion(phi)
    N, aristas = a_enteros(V, E)
    alfa, llamadas = independiente_max(N, aristas)
    return dict(sat=alfa >= k, alfa=alfa, llamadas=llamadas, N=N, E=len(aristas), m=k, ...)
```

Por el teorema 7 del capítulo 20, `independiente_max` hace a lo sumo $C(N)<2\alpha^N$ llamadas sobre un grafo de $N$ vértices, con $\alpha=1{,}380278\ldots$ la raíz de $x^4=x^3+1$. Aquí $N=3m$, de ahí la cota $2\alpha^{3m}$ del enunciado. Atención: es la cota en el número de **vértices del grafo**, no en el de variables.

---

## 2. Cómo se mide

* **Celdas.** $n\in\{3,4,5,6\}$ y $m\in\{2n,4n\}$: 8 celdas, con **100 fórmulas** cada una (semilla fija por celda, `90000 + 100n + c`). Como extensión, claramente aparte, $n=7$ con 10 fórmulas por densidad.
* **Generador.** El `formula_al_azar` del libro (tres variables distintas por cláusula, signos al azar, cláusulas que pueden repetirse), con su propio `random.Random` para que cada celda sea reproducible (`test_los_datos_se_pueden_reproducir`).
* **Qué se guarda de cada fórmula:** las llamadas a `rec`, $N$, el número de aristas, $\alpha$, la decisión, cuántas asignaciones prueba la fuerza bruta (con el oráculo del libro, que **para en la primera que cumple**, así que prueba exactamente $2^n$ solo si la fórmula es insatisfacible) y los tiempos.
* **Tres comprobaciones por instancia**, que detienen el experimento si fallan: (i) la composición y la fuerza bruta deciden igual; (ii) $\alpha\le m$; (iii) `llamadas` $\le C(N)<2\alpha^N$. No se publica ninguna cifra de una corrida que contradiga una demostración.
* **Un detalle del lado «no».** Con $m=2n$ las 400 fórmulas fueron satisfacibles; con $m=4n$, entre 84 y 94 de cada 100. Las fórmulas al azar casi nunca prueban el lado «no», así que ese lado se prueba aparte, con fórmulas insatisfacibles construidas a propósito (§6 y §7).

---

## 3. Resultados

### El tamaño de lo que se le da a `independiente_max`

| $n$ | $m$ | $N=3m$ | aristas (media) | grado medio | fórmulas sí |
|:-:|:-:|:-:|:-:|:-:|:-:|
| 3 | 6 ($=2n$) | 18 | 40,6 | 4,51 | 100 de 100 |
| 4 | 8 ($=2n$) | 24 | 55,7 | 4,64 | 100 de 100 |
| 5 | 10 ($=2n$) | 30 | 70,4 | 4,69 | 100 de 100 |
| 6 | 12 ($=2n$) | 36 | 84,5 | 4,69 | 100 de 100 |
| 3 | 12 ($=4n$) | 36 | 135,1 | 7,50 | 94 de 100 |
| 4 | 16 ($=4n$) | 48 | 182,2 | 7,59 | 94 de 100 |
| 5 | 20 ($=4n$) | 60 | 229,4 | 7,65 | 84 de 100 |
| 6 | 24 ($=4n$) | 72 | 277,2 | 7,70 | 89 de 100 |

Con $m=4n$ el grafo tiene unas 7,5 aristas por vértice. El grado máximo inicial medio va de $6{,}4$ ($n=3$, $m=2n$) a $11{,}9$ ($n=6$, $m=4n$), mucho más que el 3 con que el teorema 7 acota el vértice por el que ramifica.

### Llamadas a `rec` contra $2^n$

| $n$ | $m$ | llamadas: media | mediana | mín – máx | $2^n$ | media $/\,2^n$ | prueba la fuerza bruta (media) |
|:-:|:-:|--:|--:|:-:|--:|--:|--:|
| 3 | 6 | 35,4 | 37 | 7 – 63 | 8 | ×4,4 | 1,9 |
| 4 | 8 | 88,6 | 87 | 19 – 157 | 16 | ×5,5 | 3,0 |
| 5 | 10 | 226,8 | 209 | 37 – 539 | 32 | ×7,1 | 4,0 |
| 6 | 12 | 513,8 | 424 | 77 – 1 377 | 64 | ×8,0 | 7,6 |
| 3 | 12 | 286,8 | 289 | 45 – 535 | 8 | ×35,9 | 3,7 |
| 4 | 16 | 1 424,0 | 1 403 | 335 – 2 711 | 16 | ×89,0 | 6,6 |
| 5 | 20 | 7 206,8 | 6 702 | 1 409 – 16 441 | 32 | ×225,2 | 13,6 |
| 6 | 24 | 34 373,2 | 32 228 | 7 327 – 61 413 | 64 | ×537,1 | 26,4 |

![Llamadas a rec](fig-09-2-llamadas.png)

*Figura 2. Izquierda: llamadas contra $n$, con la banda mín–máx de cada celda, $2^n$ y la cota $2\alpha^{3m}$. Derecha: las mismas llamadas contra $N$, que es lo que ve el algoritmo, y la cota $2\alpha^N$. Los círculos huecos son $n=7$ (10 fórmulas).*

Lo que se lee:

1. **En todas las celdas las llamadas superan $2^n$**, y por bastante: ×4,4 a ×8,0 con $m=2n$ y ×35,9 a ×537 con $m=4n$. Hasta la celda más favorable ($n=3$, $m=2n$) hace 35 llamadas contra 8 casos.
2. **El cociente llamadas$/2^n$ crece con $n$ en cada paso**, también en la extensión ($n=7$: ×13,0 y ×1 596). Esto es lo importante: no es un efecto de constantes pequeñas que se diluya, es una base mayor.
3. **El «2^n» de la fuerza bruta es un techo, y en las fórmulas sí casi nunca se llega.** El oráculo para en la primera asignación que cumple: prueba en promedio entre 1,9 y 26,4 asignaciones. Solo en las insatisfacibles prueba las $2^n$ (`test_el_oraculo_con_contador_no_cambia_la_respuesta`). Y `independiente_max` no tiene ese atajo: calcula $\alpha$ completo.
4. **Cada llamada cuesta más que cada caso.** Una asignación se evalúa en $O(m)$; una llamada a `rec` calcula grados y ramifica en $O(N+|E|)$. Por eso el tiempo (abajo) pierde por más que el número de llamadas.

### Contra la cota $2\alpha^{3m}$

| $n$ | $m$ | $N=3m$ | $C(N)$ | $2\alpha^{N}$ | media medida | cota $/$ media | máx medido $/\,C(N)$ |
|:-:|:-:|:-:|--:|--:|--:|--:|--:|
| 3 | 6 | 18 | 361 | 6,61·10² | 35,4 | 19 | 1,75·10⁻¹ |
| 4 | 8 | 24 | 2 503 | 4,57·10³ | 88,6 | 52 | 6,27·10⁻² |
| 5 | 10 | 30 | 17 313 | 3,16·10⁴ | 226,8 | 139 | 3,11·10⁻² |
| 6 | 12 | 36 | 119 727 | 2,19·10⁵ | 513,8 | 426 | 1,15·10⁻² |
| 3 | 12 | 36 | 119 727 | 2,19·10⁵ | 286,8 | 762 | 4,47·10⁻³ |
| 4 | 16 | 48 | 5 725 233 | 1,05·10⁷ | 1 424,0 | 7 344 | 4,74·10⁻⁴ |
| 5 | 20 | 60 | 273 772 865 | 5,00·10⁸ | 7 206,8 | 69 386 | 6,01·10⁻⁵ |
| 6 | 24 | 72 | 13 091 444 419 | 2,39·10¹⁰ | 34 373,2 | 695 654 | 4,69·10⁻⁶ |

La cota **se cumple siempre** (`test_las_llamadas_respetan_el_teorema_7_en_toda_instancia_medida` la recalcula sobre las 820 instancias guardadas), y también la versión exacta $C(N)$. Lo notable es lo floja que queda, y que la holgura **crece** con $N$: con $m=4n$ pasa de ×762 ($N=36$) a ×695 654 ($N=72$).

**Por qué queda floja.** El teorema 7 demuestra $C(n)=1+C(n-1)+C(n-4)$, que supone que **en cada llamada** el vértice de ramificación tiene grado exactamente 3 y que las dos ramas bajan a $n-1$ y $n-4$. Aquí el grado máximo inicial va de $5$ a $16$ (en promedio de $6{,}4$ a $11{,}9$), así que la rama «con $v$» borra de entrada $1+\deg v$ vértices, entre $7{,}4$ y $12{,}9$ en promedio, y no 4, y a medida que se borran vértices el grafo se vuelve ralo y llega pronto a grado máximo $\le2$, donde el lema 5 lo resuelve de golpe. Además el teorema es una cota **sobre todos los grafos** de $N$ vértices, y el grafo de la reducción de una fórmula al azar no es el peor caso. El capítulo lo dice de las medidas del §11: «no contradice nada» y el libro no demuestra que algún grafo alcance $C(n)$.

**Un chequeo de coherencia.** Si las llamadas crecen como $b^N$ con $b\approx1{,}1424$ y la cota como $\alpha^N$, la holgura debería crecer como $(\alpha/b)^N$ por vértice añadido. Entre $N=36$ y $N=72$ (con $m=4n$) creció ×913, es decir $913^{1/36}=1{,}2085$ por vértice, y $\alpha/b=1{,}3803/1{,}1424=1{,}2083$. Coinciden.

### Cuánto crecen realmente

Ajuste de mínimos cuadrados de $\ln(\text{llamadas medias})$ sobre las celdas $n=3,\dots,6$:

| | por variable | por vértice | cocientes entre $n$ consecutivos |
|---|:-:|:-:|:-:|
| $m=2n$ | $2{,}45^n$ | $1{,}161^N$ | 2,50 · 2,56 · 2,27 · 3,23 (el último paso usa $n=7$) |
| $m=4n$ | $4{,}94^n$ | $1{,}142^N$ | 4,96 · 5,06 · 4,77 · 5,94 (el último paso usa $n=7$) |

(Con la extensión $n=7$ incluida salen $2{,}57^n$ y $5{,}11^n$.) Son cuatro puntos con $T=100$: es un **ajuste descriptivo**, no un teorema, y lo que está demostrado sigue siendo la cota superior del teorema 7. Pero es consistente en las dos densidades: el factor por variable es mayor que 2 en **todos** los pasos observados, y `independiente_max` crece por vértice mucho más despacio que la base $1{,}38$ del teorema.

### Tiempo real

| $n$ | $m$ | composición (media) | fuerza bruta (media) | veces más lenta |
|:-:|:-:|--:|--:|--:|
| 3 | 6 | 0,30 ms | 7,5 µs | ×40 |
| 4 | 8 | 0,88 ms | 10,8 µs | ×82 |
| 5 | 10 | 2,76 ms | 14,6 µs | ×190 |
| 6 | 12 | 8,10 ms | 25,3 µs | ×321 |
| 3 | 12 | 4,16 ms | 15,1 µs | ×276 |
| 4 | 16 | 29,95 ms | 27,6 µs | ×1 086 |
| 5 | 20 | 207,37 ms | 56,4 µs | ×3 678 |
| 6 | 24 | 1,29 s | 99,1 µs | ×12 975 |

![Tiempos](fig-09-3-tiempos.png)

*Figura 3. Tiempo medio (Python, escala logarítmica). Los círculos huecos son $n=7$.*

La composición pierde por ×40 ($n=3$, $m=2n$) hasta ×12 975 ($n=6$, $m=4n$). Son tiempos de Python y las constantes dependen de la máquina; lo que no depende de ella es que la distancia se abre con $n$.

---

## 4. Lo que se ve con el tamaño de la instancia

### El tipo de cambio: $N=3m=3cn$

Con $m=cn$, la reducción manda $n$ variables a **$N=3cn$ vértices**: ×6 con $m=2n$ y ×12 con $m=4n$ (figura 1, derecha). `independiente_max` no sabe cuántas variables había: solo ve el grafo. La figura 2 lo muestra: contra $n$ las dos densidades se separan mucho, pero contra $N$ son dos curvas casi paralelas de pendiente parecida ($1{,}161$ y $1{,}142$ por vértice).

Eso convierte cualquier base por vértice $b$ en una base **por variable** $b^{3c}$:
$$T_{\text{composición}}(n)\;=\;\mathrm{poly}\cdot b^{N}\;=\;\mathrm{poly}\cdot\big(b^{3c}\big)^{n}\qquad\text{contra}\qquad T_{\text{fuerza bruta}}(n)=\mathrm{poly}\cdot 2^n .$$
Así que la composición solo puede ganarle a la fuerza bruta si $b^{3c}<2$, es decir
$$b\;<\;2^{1/(3c)}\qquad\Longleftrightarrow\qquad c\;<\;c^*(b)=\frac{\ln 2}{3\ln b}.$$
Con $c=2$ hace falta $b<2^{1/6}=1{,}1225$; con $c=4$, $b<2^{1/12}=1{,}0595$.

| algoritmo para independiente máximo | base $b$ | $b^{6}$ ($m=2n$) | $b^{12}$ ($m=4n$) | $c^*$ |
|---|:-:|:-:|:-:|:-:|
| el del capítulo, con la cota probada (teorema 7) | $\alpha=1{,}3803$ | 6,92 | 47,8 | 0,717 |
| Tarjan–Trojanowski, 1977: $2^{N/3}$ | $2^{1/3}=1{,}2599$ | 4 | 16 | 1,000 |
| Xiao–Nagamochi, 2017 | $1{,}1996$ | 2,98 | 8,88 | 1,270 |
| **el mismo `independiente_max`, medido** | $1{,}161$ / $1{,}142$ | $2{,}45$ | $4{,}94$ | (no es una base probada) |
| **lo que haría falta** | $<1{,}1225$ / $<1{,}0595$ | $<2$ | $<2$ | |

![El exponente por variable](fig-09-4-exponente.png)

*Figura 4. Bits de tiempo por variable, $\log_2(\text{tiempo})/n$, contra la densidad $c=m/n$. La composición con una base $b$ es la recta $y=3c\log_2 b$; la fuerza bruta es $y=1$. Los puntos marcan $c^*$, donde se cruzan. Los rombos son lo medido.*

Lo que dice la tabla, en limpio:

* **Con la base probada ($\alpha$) la composición pierde a partir de $m>0{,}72\,n$**, es decir, para casi cualquier fórmula interesante; con las dos densidades del ejercicio pierde por un factor $6{,}9^n$ y $47{,}8^n$ contra $2^n$.
* **Ni el mejor algoritmo conocido salva la composición.** Con la base $1{,}1996$ de Xiao y Nagamochi solo empataría con la fuerza bruta en $c^*=1{,}27$ cláusulas por variable; con $m=2n$ da $2{,}98^n$.
* **Lo medido es mejor que lo probado** ($2{,}45^n$ contra $6{,}9^n$) **y aun así pierde**: las dos medidas están por encima de $2^n$. Esa es la respuesta cuantitativa a «lo que ves»: no es que la cota del teorema 7 sea pesimista y la práctica reparta suerte; el cambio de moneda ($n\to3cn$) es lo que hace que cualquier base exponencial razonable salga mal parada.

(Se compara solo el exponente; los factores polinomiales y el hecho de que existan algoritmos de 3-SAT mucho mejores que $2^n$ no cambian la lectura, solo la agravan.)

---

## 5. ¿Por qué el teorema 8 puede usar esta reducción?

**Teorema 8 (cap. 20, §12).** Si se cumple la ETH, conjunto independiente no se resuelve en tiempo $2^{o(N)}$ en grafos de $N$ vértices.

La pregunta tiene una respuesta corta y cinco razones que la sostienen.

**Respuesta corta.** Porque el teorema usa la reducción como **traductor de parámetros dentro de una prueba por contradicción**, no como algoritmo. A un traductor no se le pide que el resultado sea competitivo; se le pide que el tamaño de lo que produce sea **lineal** en el tamaño de lo que recibe. Lo otro —la constante $3c$, el costo de $2^{\varepsilon n}$ piezas— se esconde dentro del $o(\cdot)$ o se hace tan chico como se quiera con $\varepsilon$.

![Dos usos de la misma reducción](fig-09-5-eth.png)

*Figura 5. Arriba, lo que hicimos en este ejercicio: ejecutar la composición, donde la constante $3c$ decide. Abajo, la estructura del teorema 8: nada se ejecuta, y la constante se absorbe.*

**1. El teorema no ejecuta nada.** Supone un algoritmo $A$ para conjunto independiente en tiempo $2^{g(N)}$ con $g(N)/N\to0$ y deriva un algoritmo para 3-SAT en $2^{o(n)}$, contra la ETH. Que `independiente_max` sea malo no toca el teorema, porque `independiente_max` no es el $A$ de la prueba: tiene como cota probada $g(N)=N\log_2\alpha$, que **no** es $o(N)$ (y lo medido, que ronda $N\log_2 1{,}15$, tampoco lo parece). Nuestra composición y la del teorema tienen la misma forma y la diferencia es solo el $A$ que se enchufa.

**2. El $o(\cdot)$ se traga la constante que nos hundía.** Si $N\le\kappa n$ con $\kappa$ constante y $g(N)/N\to0$, entonces
$$\frac{g(N)}{n}\;\le\;\kappa\,\frac{g(N)}{N}\;\longrightarrow\;0 ,$$
así que $2^{g(N)}=2^{o(n)}$ cualquiera sea $\kappa$. En el teorema $\kappa=3c$: el factor 6 o 12 que aquí hacía $b^{6}$ o $b^{12}$ **no cuenta**. Es exactamente el mismo número que en §4 decide si ganamos o perdemos, y en la prueba no decide nada. Por eso la distinción es de clase y no de constante: un $A$ con $g(N)=\sqrt N\log_2N$ (que es $o(N)$) haría que la composición **gane** a $2^n$ para $n\ge930$ con $m=2n$ y para $n\ge2693$ con $m=4n$ (sin contar polinomios; `test_con_un_algoritmo_subexponencial_la_composicion_si_gana`): tarde, pero gana, y ganaría más cuanto mayor fuera $n$. Lo que separa los dos mundos es si la base se acerca a 1, no el 3.

**3. Lo único que hay que preservar es la linealidad: de ahí el lema de esparcimiento.** La reducción da $N=3m$, y $m$ puede ser enorme: hay $8\binom n3=\Theta(n^3)$ cláusulas distintas de tres variables distintas. Con $m=\Theta(n^3)$ un $A$ en $2^{o(N)}$ sería un algoritmo en $2^{o(n^3)}$ para 3-SAT, que no dice nada (la fuerza bruta ya es $2^n$). El **lema de esparcimiento** (Impagliazzo, Paturi y Zane, 2001) parte $F$ en $t\le2^{\varepsilon n}$ fórmulas, cada una con a lo sumo $cn$ cláusulas con $c=c(3,\varepsilon)$; entonces $N_i\le3cn$ y vale el punto 2. Nuestro experimento ya vive en ese régimen ralo ($m=2n$, $4n$) por elección; el teorema tiene que *probarlo*.

**4. El costo extra se paga con $\varepsilon$.** El esparcimiento cuesta $\mathrm{poly}(n)\,2^{\varepsilon n}$, y se hacen $t\le2^{\varepsilon n}$ llamadas a $A$, cada una de a lo sumo $2^{g(N_i)}\le2^{\varepsilon n}$ (para $n$ grande). El total es $O(2^{3\varepsilon n})$. Como algoritmo sería una composición pésima, con la parte de esparcimiento incluida; en la prueba basta con que valga **para todo** $\varepsilon>0$, y eso da $s_3=0$.

**5. El orden de los cuantificadores.** La prueba fija primero $\varepsilon$, después $c=c(3,\varepsilon)$, y recién entonces toma $n$ lo bastante grande para que $g(N)\le\frac{\varepsilon}{3c}N$ valga para todo $N\ge N_0$ (existe $N_0$ porque $g(N)/N\to0$); así $g(N_i)\le\frac{\varepsilon}{3c}\cdot3cn=\varepsilon n$. La constante $c$ depende de $\varepsilon$ y puede ser astronómica sin que nada se rompa: solo afecta a **cuán grande hay que tomar $n$**, no al exponente final. Un algoritmo real tiene que pagar ese «$n$ suficientemente grande» en cada entrada; una prueba por contradicción, no.

| | Como algoritmo (§3–§4) | Como paso de la ETH (teorema 8) |
|---|---|---|
| Qué se hace con la reducción | se ejecuta, con $m=cn$ fijo | se usa dentro de un «si existiera $A$…» |
| ¿Importa la constante $3c$? | **sí**: está en la base, $b^{3c}$ | **no**: la absorbe el $o(\cdot)$ |
| ¿Hace falta el lema de esparcimiento? | no (elegimos $m=cn$) | **sí**: para que $N=O(n)$ |
| ¿Importa $2^{\varepsilon n}$ piezas? | habría que pagarlas | se paga con $\varepsilon$ arbitrario |
| Qué se compara | $b^{3c}$ contra $2$ | $g(3cn)/n$ contra $0$ |

### Una nota sobre la hipótesis

El teorema 8 es una **implicación**, y sigue siéndolo pase lo que pase con su hipótesis. El propio capítulo (§12) avisa que el 25 de octubre de 2026 apareció un manuscrito que afirma refutar la ETH con un algoritmo $2^{o(n)}$ para $k$-SAT, con prueba formalizada en Lean. Fuentes posteriores lo recogen: MathWorld (artículo «Exponential Time Hypothesis») cita un manuscrito de OpenAI del 25 de octubre de 2026 y uno de Anthropic del 26 de octubre, con una cota del orden $2^{O(n\log\log n/\sqrt{\log n})}$, y el blog *Computational Complexity* del 28 de octubre de 2026 habla de demostraciones posteriores de terceros. **No he verificado la demostración ni conozco el resultado de una revisión formal**; lo trato como una afirmación reportada, no como un hecho establecido. Para este ejercicio no cambia nada de la respuesta, que es un argumento sobre cómo se transforman los parámetros: si la ETH resultara falsa, el teorema 8 seguiría siendo verdadero, aunque ya no se podría usar para concluir nada sobre conjunto independiente.

---

## 6. Cómo sabemos que el montaje mide lo correcto

Un experimento que cuenta llamadas es tan bueno como la corrección de lo que cuenta. Además de comparar cada decisión con la fuerza bruta, se comprobó que la batería **detecta** una reducción mala. Se plantaron dos defectos, ambos en `ejercicio_09.py`:

| Defecto | Qué rompe | Resultado |
|---|---|---|
| `a_independiente_sin_triangulos` | sin las aristas de triángulo un independiente puede tomar dos apariciones de una cláusula y ninguna de otra; $\alpha\ge m$ ya no significa «una por cláusula» | declara «sí» en **60 de 60** fórmulas insatisfacibles |
| `a_independiente_por_literal` | el «primer intento» del cap. 18, §2: un vértice por literal **distinto**, no por aparición; un literal que es testigo de dos cláusulas se cuenta una vez | declara «no» en **60 de 60** fórmulas al azar con $n=4$, $m=8$; y en la fórmula $(x_1\vee x_2\vee x_3)\wedge(x_1\vee x_2\vee\neg x_3)$, satisfacible, da $\alpha=1<2$ |

Las dos reducciones buenas (la del libro) aciertan 60 de 60 en la misma batería (`test_las_dos_reducciones_buenas_si_aciertan_en_la_misma_bateria`). Y el lado «no» de la reducción correcta se prueba con las fórmulas insatisfacibles construidas con las 8 cláusulas sobre tres variables (`test_el_lado_no_se_prueba_con_formulas_insatisfacibles`), no con las del experimento, que casi nunca lo ejercitan.

Para `independiente_max`: 120 grafos de la reducción con $N\le12$ coinciden con la fuerza bruta (`test_independiente_max_igual_a_la_fuerza_bruta_en_grafos_de_la_reduccion`), además de las 600 pruebas con grafos al azar que ya trae el capítulo 20.

---

## 7. Casos de prueba

`python3 test_ejercicio_09.py` corre 21 pruebas, con las mismas semillas que el experimento donde hace falta. Cada una respalda una frase de este documento.

| Prueba | Qué respalda |
|---|---|
| `test_phi1_coincide_con_el_libro` | §1: la fórmula del cap. 18 da 9 vértices, 15 aristas, $\alpha=3$, sí |
| `test_tamano_del_grafo` | §1: $N=3m$ y $\lvert E\rvert=3m+\sum_xp_xq_x$ en 400 fórmulas |
| `test_numeracion_de_vertices` | §1: $(j,i)\mapsto3j+i$ |
| `test_alfa_nunca_pasa_de_m` | §1: $\alpha\le m$ (un vértice por triángulo) |
| `test_casos_borde` | §1: $m=0$ (grafo vacío, 1 llamada), $m=1$ (triángulo) |
| `test_las_255_formulas_sobre_tres_variables` | §6: exhaustivo; una sola es insatisfacible |
| `test_decide_igual_que_la_fuerza_bruta_en_las_celdas_del_enunciado` | §0/§2: las 8 celdas |
| `test_el_lado_no_se_prueba_con_formulas_insatisfacibles` | §6: las 8 cláusulas más ruido ⇒ $\alpha<m$ |
| `test_el_lado_si_con_formulas_plantadas_y_la_vuelta_del_teorema_1` | §1: la asignación leída del independiente cumple $\varphi$ |
| `test_independiente_max_igual_a_la_fuerza_bruta_en_grafos_de_la_reduccion` | §6: 120 grafos con $N\le12$ |
| `test_el_oraculo_con_contador_no_cambia_la_respuesta` | §3: el contador de intentos no altera el oráculo; insatisfacible ⇒ $2^n$ intentos |
| `test_alfa_es_raiz_de_x4_menos_x3_menos_1` | §1: $\alpha=1{,}380278$ y es **mayor** que $1{,}38$ |
| `test_recurrencia_C_y_su_cota` | §1: $C(n)=1+C(n-1)+C(n-4)$ y $C(n)<2\alpha^n$ hasta $n=90$ |
| `test_las_llamadas_respetan_el_teorema_7_en_toda_instancia_medida` | §3: las 820 instancias, `llamadas` $\le C(N)<2\alpha^N$ |
| `test_los_datos_se_pueden_reproducir` | §2: la semilla reproduce las llamadas guardadas |
| `test_las_llamadas_superan_2_a_la_n_en_toda_celda` | §3: media $>4\cdot2^n$ en las 8 celdas |
| `test_umbrales_de_densidad_del_punto_de_equilibrio` | §4: $c^*=0{,}717;\ 1{,}000;\ 1{,}270$; $2^{1/6}$, $2^{1/12}$, $\alpha^6$, $\alpha^{12}$, $1{,}1996^6$, $1{,}1996^{12}$ |
| `test_con_un_algoritmo_subexponencial_la_composicion_si_gana` | §5: con $g=\sqrt N\log_2N$ la composición gana para $n$ grande |
| `test_sin_triangulos_se_equivoca` | §6: 60 de 60 |
| `test_por_literal_se_equivoca` | §6: 60 de 60 y la fórmula del libro |
| `test_las_dos_reducciones_buenas_si_aciertan_en_la_misma_bateria` | §6: control |

---

## 8. Errores que este ejercicio invita a cometer

1. **Usar $n$ en la cota.** El teorema 7 acota las llamadas en el número de vértices del grafo que recibe `independiente_max`, que aquí es $N=3m$. $2\alpha^n$ no es una cota para esta composición (con $n=6$ y $m=24$ sería $2\alpha^6\approx14$, y se hicieron más de 34 000 llamadas).
2. **Redondear $\alpha$ a $1{,}38$.** $\alpha=1{,}380278$ es mayor; el capítulo lo avisa en el §11. Lo correcto es $O(1{,}3803^n)$.
3. **Concluir que el teorema 7 está «mal» porque las medidas quedan muy por debajo.** Es una cota superior sobre todos los grafos de $N$ vértices; el de una fórmula al azar no es el peor caso, y aquí además el grado de ramificación inicial es 5 a 16 y no 3.
4. **Comparar las llamadas con $2^n$ como si fueran la misma moneda.** Una llamada cuesta $O(N+|E|)$ y un caso de la fuerza bruta $O(m)$; y además la composición ve $N=3cn$, no $n$.
5. **Decir que el teorema 8 «demuestra» que `independiente_max` es lento** (o que la lentitud observada contradice el teorema). Ninguna de las dos: el teorema habla de un $A$ hipotético en $2^{o(N)}$.
6. **Olvidar el lema de esparcimiento.** Sin él, $N=3m$ puede ser $\Theta(n^3)$ y un algoritmo en $2^{o(N)}$ no da nada para 3-SAT.
7. **Poner los vértices como `(j, i)` al llamar a `independiente_max`.** Pide enteros $0,\dots,N-1$.
8. **Probar solo con fórmulas al azar y dar por buena la reducción.** Con $m=2n$ todas fueron «sí» y con $m=4n$ casi todas; el lado «no» (y los dos defectos de §6) solo aparecen con fórmulas construidas a propósito.
9. **Decidir con $\alpha=m$ en una reducción que podría devolver $\alpha>m$.** Con la reducción correcta es lo mismo, pero con la defectuosa «sin triángulos» $\alpha$ puede pasar de $m$; el código usa $\ge$.
