# Pregunta 6: 

Con grupos de 7, rehaz el conteo de la §9 y la recurrencia de la §10. ¿Sigue siendo lineal? ¿Cómo cambian la razón con que decrece el árbol y el trabajo por elemento de cada nivel?

---

## Convenciones

Usamos el código de la §9 tal cual, con el parámetro `g=7`: grupos de 7 (el último puede tener menos), cada grupo se ordena por inserción con `ordenar_grupo` y su mediana es la posición $(|G|-1)/\!/2$ (para un grupo completo, la posición 3, el cuarto menor). El pivote $x$ es la mediana de las $\lceil n/7 \rceil$ medianas, calculada por recursión, y se reparte en `menores`, `iguales` y `mayores`. Como en la §10, $a$ es la constante del trabajo lineal de una llamada (ordenar los grupos y repartir), por elemento.

---

## Rehaz el conteo de la §9

**Idea.** Igual que en la figura 36: si ordenamos cada grupo de abajo hacia arriba y ponemos las columnas en orden de su mediana, toda mediana $\ge x$ tiene encima, en su grupo, elementos que también son $\ge x$. Con grupos de 5 eran 2 por encima de la mediana; con grupos de 7 son **3**, así que cada grupo aporta **4** elementos $\ge x$ (la mediana y los 3 de arriba).

**Lema 1.** Con grupos de 7, al menos
$$4\left(\left\lceil \tfrac12 \left\lceil \tfrac{n}{7} \right\rceil \right\rceil - 2\right) \;\ge\; \frac{2n}{7} - 8$$
elementos de $A$ son mayores o iguales que $x$, y otros tantos son menores o iguales. En consecuencia, la cubeta donde se sigue (`menores` o `mayores`) tiene a lo sumo $\dfrac{5n}{7} + 8$ elementos.

**Demostración.**
1. Sea $m = \lceil n/7 \rceil$ el número de grupos y de medianas. $x$ es la mediana de las medianas, en la posición $\lfloor (m-1)/2 \rfloor$ de la lista ordenada, así que hay $m - \lfloor (m-1)/2 \rfloor \ge \lceil m/2 \rceil$ medianas $\ge x$ (las de esa posición en adelante).
2. Sea $G$ un grupo **completo** (7 elementos), **distinto del grupo de $x$**, cuya mediana $\mu$ cumple $\mu \ge x$. En $G$ ordenado, $\mu$ está en la posición 3, y las posiciones 4, 5 y 6 tienen elementos $\ge \mu \ge x$. Junto con $\mu$, son 4 elementos de $G$ que son $\ge x$.
3. De los $\lceil m/2 \rceil$ grupos del paso 1 quitamos, como en la §9, a lo sumo dos: el último (que puede estar incompleto y no dar 4) y el del propio $x$ (que sí da 4, contando a $x$, pero así no distinguimos casos). Quitar grupos solo achica la cuenta. Quedan al menos $\lceil m/2 \rceil - 2$ grupos del paso 2, disjuntos, cada uno con 4 elementos $\ge x$: en total al menos $4(\lceil m/2 \rceil - 2)$.
4. La cota cerrada: $\lceil m/2 \rceil \ge m/2 \ge n/14$, así que $4(\lceil m/2 \rceil - 2) \ge 4(n/14 - 2) = 2n/7 - 8$. (Si $2n/7 - 8 \le 0$ la afirmación no dice nada y es trivialmente cierta.)
5. Ninguno de esos elementos $\ge x$ está en `menores`, que tiene entonces a lo sumo $n - (2n/7 - 8) = 5n/7 + 8$ elementos. El argumento simétrico (medianas $\le x$, posiciones 0, 1, 2 y 3 de su grupo) da la misma cota para `mayores`. Igual que en la §9, "mayor o igual" incluye a los iguales, que tienen su propia cubeta y no entran en la recursión. $\blacksquare$

**Ejemplo pequeño** (figura 1). Con 61 elementos al azar hay $m = 9$ grupos, el último de 5. El pivote es $x = 45$. El lema garantiza $4(\lceil 9/2 \rceil - 2) = 4 \cdot 3 = 12$ elementos $\ge x$: son los 12 azules, de los 3 grupos completos con mediana $46$, $49$ y $53$. De verdad quedaron 32 menores y 28 mayores, ambos por debajo de $5 \cdot 61/7 + 8 \approx 51{,}6$.

**Comprobación con código.** El script verifica la desigualdad del paso 4 para todo $n < 200\,000$ y corre 3000 repartos al azar ($8 \le n \le 2000$): ninguno deja más de $5n/7 + 8$ en un lado, y en todos se descartan al menos los elementos que dice el lema. El peor reparto al azar con $n \ge 200$ dejó $0{,}565\,n$. La entrada construida del capítulo con $g = 7$ (la mitad de los grupos con sus siete elementos chicos y la otra mitad con tres chicos y cuatro grandes) deja $1003$ de $1407$, es decir, $0{,}713\,n$, contra $5n/7 + 8 = 1013$: la cota se alcanza.

---

## Rehaz la recurrencia de la §10

Con el lema 1, la llamada sobre las medianas tiene $\lceil n/7 \rceil$ elementos y la de la cubeta a lo sumo $5n/7 + 8$:
$$T(n) \;\le\; T(\lceil n/7 \rceil) + T\!\left(\tfrac{5n}{7} + 8\right) + a n .$$

**El árbol.** Olvidando el techo y el $+8$: la raíz trabaja $an$, sus dos hijos tienen tamaños $n/7$ y $5n/7$, que suman $6n/7$, y cada nodo reparte su tamaño igual. El nivel $i$ trabaja a lo sumo $(6/7)^i a n$, y
$$T(n) \;\le\; an \sum_{i \ge 0} \left(\frac67\right)^i = 7an .$$

**Teorema.** Existe $c$ tal que $T(n) \le cn$ para todo $n \ge 1$; basta $c \ge 14a$ (y $c$ mayor que $T(n)/n$ para los $n < 126$).

**Demostración** (sustitución, por inducción fuerte, con lo que el árbol olvidó).
1. *Casos base, $n < 126$:* hay finitos, cada $T(n)$ es una constante, y basta tomar $c \ge \max_{n<126} T(n)/n$.
2. *Paso, $n \ge 126$:* los dos tamaños son menores que $n$: $\lceil n/7 \rceil < n$ para $n \ge 2$, y $5n/7 + 8 < n$ equivale a $n > 28$. Por hipótesis de inducción, y con $\lceil n/7 \rceil \le n/7 + 1$,
$$T(n) \le c\left(\frac n7 + 1\right) + c\left(\frac{5n}{7} + 8\right) + an = \frac{6cn}{7} + 9c + an .$$
3. Queremos que eso sea a lo sumo $cn$, es decir, $c\left(\dfrac n7 - 9\right) \ge an$.
4. Con $n \ge 126$, $\dfrac n7 - 9 \ge \dfrac{n}{14}$ (equivale a $n/14 \ge 9$), así que basta $c \cdot \dfrac{n}{14} \ge an$, es decir, $c \ge 14a$. $\blacksquare$

El margen es ahora $1 - 6/7 = 1/7$ en lugar de $1/10$: ese séptimo que sobra paga el $+1$ del techo y el $+8$, que suman $9c$, en cuanto $cn/7 - 9c \ge cn/14$, o sea desde $n = 126$ (con grupos de 5 hacía falta $n \ge 140$). El script comprueba que $n/7 - 9 \ge n/14$ vale desde 126 y no en 125, y que la función `cota` de la §10 con $g = 7$ y $a = 1$ cumple $T(n) \le 14n$ para todo $n < 30\,000$.

---

## ¿Sigue siendo lineal?

**Sí.** Por el teorema, la selección con grupos de 7 es $O(n)$ en el peor caso, y es $\Omega(n)$ porque la §8 muestra que nada baja de $\Omega(n)$. Lo que decide es lo mismo que en la §10: las fracciones suman $\tfrac17 + \tfrac57 = \tfrac67 < 1$. Con grupos de cualquier tamaño impar $g \ge 5$ pasa lo mismo, con fracciones $\tfrac1g$ y $\tfrac{3g-1}{4g}$ (salvo constantes aditivas), que suman $\tfrac{3g+3}{4g} < 1$ si y solo si $g > 3$: grupos de 3 son justo el caso del error plantado de la §11, donde la suma es 1.

La recurrencia evaluada con la función `cota` de la §10 ($a = 1$) confirma que se aplana:

| $n$ | $10^3$ | $10^4$ | $10^5$ | $10^6$ | $10^7$ |
|---|---|---|---|---|---|
| $g = 5$: $T(n)/n$ | 4,18 | 5,97 | 7,20 | 8,07 | 8,66 |
| $g = 7$: $T(n)/n$ | 3,96 | 5,27 | 6,00 | 6,42 | 6,66 |

La fila de $g = 5$ coincide con la tabla de la §10, y la de $g = 7$ con la columna $g = 7$ de la §11.

---

## ¿Cómo cambian la razón con que decrece el árbol y el trabajo por elemento de cada nivel?

Son dos efectos que van en sentidos opuestos, y la cota total es su producto.

**1. La razón del árbol baja de $9/10$ a $6/7$.** Cada nivel trabaja a lo sumo $r$ veces lo que el anterior, con $r = \tfrac15 + \tfrac7{10} = \tfrac9{10}$ para grupos de 5 y $r = \tfrac17 + \tfrac57 = \tfrac67 \approx 0{,}857$ para grupos de 7. El árbol decrece más deprisa porque cada grupo descarta 4 de 7 en lugar de 3 de 5 ($\tfrac27$ de los elementos frente a $\tfrac3{10}$), y además la llamada sobre las medianas es más chica ($n/7$ frente a $n/5$). El factor de la serie geométrica, $1/(1-r)$, baja de 10 a 7.

**2. El trabajo por elemento de cada nivel sube.** Con el código de la §9, en una llamada:
- ordenar un grupo de $g$ por inserción cuesta en el peor caso $g(g-1)/2$ comparaciones (el grupo al revés; el script lo comprueba): $10$ por cada 5 elementos con $g=5$ y $21$ por cada 7 con $g = 7$, es decir, **2 y 3 comparaciones por elemento**;
- repartir cuesta a lo sumo 2 comparaciones por elemento (`a < x` y, si no, `a == x`), igual con cualquier $g$.

Así, el peor trabajo por elemento de un nivel pasa de $a_5 = 4$ a $a_7 = 5$ comparaciones. En general es $(g-1)/2 + 2$: crece linealmente con $g$, porque ordenar el grupo es cuadrático en $g$.

**El producto.** Con la cuenta del árbol, la cota es $a_g/(1-r_g)$ comparaciones por elemento: $4 \cdot 10 = 40$ con grupos de 5 y $5 \cdot 7 = 35$ con grupos de 7. Con la sustitución, $20 a_5 = 80$ y $14 a_7 = 70$. La recurrencia de la §10 evaluada con el peor trabajo por elemento ($a = 4$ y $a = 5$) da:

| $n$ | $10^3$ | $10^5$ | $10^7$ |
|---|---|---|---|
| $g = 5$, $a = 4$ | 16,72 | 28,81 | 34,66 |
| $g = 7$, $a = 5$ | 19,80 | 30,02 | 33,32 |

Con $n$ chico gana $g = 5$, porque el trabajo por elemento pesa más que la razón cuando el árbol tiene pocos niveles; con $n$ grande las dos cotas quedan casi iguales. Esto es lo que advertía la §11: que $g = 7$ quede por debajo con $a = 1$ "no es una ventaja medida", porque ordenar grupos de 7 cuesta más.

**Lo medido.** Con el código de la §9, buscando la mediana de $n = 50\,000$ elementos al azar, el script cuenta por nivel del árbol los elementos y las comparaciones propias de las llamadas (figura 2):
- los niveles 1 a 4 tienen $0{,}701$, $0{,}490$, $0{,}343$ y $0{,}240$ de $n$ con $g = 5$, y $0{,}645$, $0{,}414$, $0{,}267$ y $0{,}172$ con $g = 7$. La suma de todos los niveles es $3{,}27\,n$ con $g = 5$ y $2{,}78\,n$ con $g = 7$. Las dos decrecen más rápido que las cotas $(9/10)^i$ y $(6/7)^i$, que son de peor caso, y la de 7 decrece más rápido que la de 5;
- en el nivel 0 cada elemento cuesta $3{,}04$ comparaciones con $g = 5$ y $3{,}63$ con $g = 7$, los dos por debajo de los peores casos 4 y 5;
- el total es $9{,}89\,n$ con $g = 5$ y $10{,}05\,n$ con $g = 7$: el árbol más chico no compensa del todo el trabajo extra por elemento.

Las comparaciones por elemento sobre entradas al azar se quedan quietas al crecer $n$:

| $n$ | 1000 | 4000 | 16 000 | 64 000 |
|---|---|---|---|---|
| $g = 5$, al azar | 8,78 | 9,65 | 9,73 | 9,89 |
| $g = 7$, al azar | 9,41 | 9,77 | 9,91 | 10,00 |
| $g = 5$, ordenada | 6,89 | 7,23 | 7,37 | 7,48 |
| $g = 7$, ordenada | 3,07 | 6,29 | 6,44 | 3,27 |

(La fila de $g = 5$ al azar coincide con la tabla de la §10 en los tres $n$ que tiene. Con la entrada ordenada, la inserción hace solo $g - 1$ comparaciones por grupo, y la columna de $g = 7$ salta según $n$, pero no crece.)

**Conclusión.** Con grupos de 7 el conteo da al menos $2n/7 - 8$ descartados y la cubeta tiene a lo sumo $5n/7 + 8$ elementos, la recurrencia es $T(n) \le T(\lceil n/7 \rceil) + T(5n/7 + 8) + an$ y **sigue siendo lineal**, porque $\tfrac17 + \tfrac57 = \tfrac67 < 1$ ($T(n) \le 14an$). El árbol decrece más rápido (razón $6/7$ en lugar de $9/10$; factor 7 en lugar de 10), pero cada elemento de cada nivel cuesta más (hasta 5 comparaciones en lugar de 4, por ordenar grupos más grandes). Las dos cosas casi se compensan: la cota del árbol pasa de $40n$ a $35n$, y lo medido de $9{,}89\,n$ a $10{,}05\,n$.

## Código

`extra 06/generate.py` copia de la §9 `ordenar_grupo`, `pivote`, `seleccionar` (con un contador de elementos y de comparaciones por nivel) y `construida`, y de la §10 la función `cota`, con un parámetro más para el trabajo por elemento. Comprueba el lema 1, la corrección con $g = 7$ en 3000 instancias con repetidos, la cota $5n/7 + 8$ en 3000 repartos, la sustitución con umbral 126, y mide las comparaciones. Todos los números de la solución salen de su salida.

**`fig1_conteo_grupos_de_7.png` (Rehaz el conteo de la §9).** Es la figura 36 con grupos de 7, sobre 61 elementos al azar. Cada columna es un grupo ordenado de abajo hacia arriba, y las columnas van en orden de su mediana; el pivote $x = 45$ está en rojo. Los azules son los 12 elementos que el lema 1 garantiza $\ge x$ (4 por grupo, en los 3 grupos completos con mediana mayor que $x$, sin contar el de $x$ ni el incompleto), y los naranja, los $\le x$.

**`fig2_niveles_del_arbol.png` (la razón y el trabajo por elemento).** A la izquierda, en escala logarítmica, los elementos de cada nivel del árbol (relativos a $n = 50\,000$) para $g = 5$ y $g = 7$, con las cotas $(9/10)^i$ y $(6/7)^i$ punteadas: el árbol de 7 decrece más rápido. A la derecha, las comparaciones propias por elemento en cada nivel, con las líneas del peor caso 4 y 5: el de 7 trabaja más por elemento. Los últimos niveles tienen muy pocos elementos y por eso oscilan.

**`fig3_lineal_con_7.png` (¿Sigue siendo lineal?).** A la izquierda, $T(n)/n$ de la recurrencia de la §10 con el peor trabajo por elemento ($a = 4$ para $g = 5$, $a = 5$ para $g = 7$), con las cotas del árbol (40 y 35) y de la sustitución (80 y 70): las dos curvas se aplanan por debajo de ellas. A la derecha, las comparaciones por elemento medidas sobre entradas al azar y ordenadas: no crecen con $n$. Respalda la demostración, pero no la sustituye.

**`fig4_peor_reparto.gif` (animación de la entrada construida).** Va armando, un grupo por fotograma, la entrada construida con 9 grupos de 7: 4 grupos de chicos (c, naranja) y 5 con 3 chicos y 4 grandes (G, azul). El pivote es el menor grande (rojo), y los 43 chicos de 63 quedan todos en `menores`. Muestra por qué el lema 1 no se puede mejorar mucho: los grupos con mediana grande solo garantizan 4 grandes.
