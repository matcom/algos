# Pregunta 2: 

**[demostración]** Demuestra el Lema 2 para la **menor** raíz óptima. ¿Qué cambia en la contradicción? Si un programa guarda la mayor raíz en unas celdas y la menor en otras, ¿sigue valiendo la demostración del teorema de Knuth? ¿Y su resultado?

---

## Convenciones

Se usa la notación de las §5 y §6: $c_k(i, j) = w(i, j) + c(i, k-1) + c(k, j)$ es el costo de usar la raíz $k$ en $[i, j]$, válida si $i < k \le j$, y $c(i, j) = \min_k c_k(i, j)$. Llamamos

- $O(i, j) = \{k : c_k(i, j) = c(i, j)\}$ al conjunto de raíces óptimas de $[i, j]$;
- $K(i, j) = \max O(i, j)$ a la mayor raíz óptima, la del capítulo;
- $k(i, j) = \min O(i, j)$ a la menor.

Como en el Lema 2, se supone que $c$ cumple la desigualdad del cuadrilátero (lo garantiza el Lema 1 para el árbol de búsqueda). De la §6 tomamos dos desigualdades, que se obtienen sumando a la desigualdad del cuadrilátero los mismos términos $w(\cdot) + c(\cdot)$ que allí y que **no dependen de cuál raíz es óptima**:

$$(*)\qquad c_{k'}(i+1, j) - c_k(i+1, j) \;\le\; c_{k'}(i, j) - c_k(i, j) \qquad \text{si } i+1 < k < k' \le j,$$

$$(**)\qquad c_{k'}(i, j) - c_k(i, j) \;\le\; c_{k'}(i, j-1) - c_k(i, j-1) \qquad \text{si } i < k < k' \le j-1.$$

## El Lema 2 para la menor raíz óptima

**Lema 2′.** Si $c$ cumple la desigualdad del cuadrilátero, para $j - i \ge 2$,

$$k(i, j-1) \;\le\; k(i, j) \;\le\; k(i+1, j).$$

**Demostración de $k(i, j) \le k(i+1, j)$.**

1. Supongamos, por contradicción, que $k' = k(i, j)$ es mayor que $k = k(i+1, j)$.
2. *Las dos raíces valen en los dos intervalos.* $k \in O(i+1, j)$ da $k \ge i + 2 > i + 1$, y $k' \le j$. Así que $i + 1 < k < k' \le j$, que es la hipótesis de $(*)$.
3. *El lado izquierdo de $(*)$ es $\ge 0$*: $k$ es óptima en $[i+1, j]$, luego $c_k(i+1, j) \le c_{k'}(i+1, j)$.
4. Por $(*)$, el lado derecho también es $\ge 0$: $c_k(i, j) \le c_{k'}(i, j) = c(i, j)$. Entonces $k \in O(i, j)$.
5. Pero $k < k' = k(i, j)$, que era la menor raíz óptima de $[i, j]$. Contradicción. $\square$

**Demostración de $k(i, j-1) \le k(i, j)$.**

1. Supongamos que $k = k(i, j)$ es menor que $k' = k(i, j-1)$.
2. $k \in O(i, j)$ da $k > i$, y $k' \in O(i, j-1)$ da $k' \le j - 1$. Así que $i < k < k' \le j-1$, la hipótesis de $(**)$.
3. *El lado izquierdo de $(**)$ es $\ge 0$*: $k$ es óptima en $[i, j]$, luego $c_{k'}(i, j) \ge c_k(i, j)$.
4. Por $(**)$, $c_{k'}(i, j-1) - c_k(i, j-1) \ge 0$: $k$ es al menos tan buena como $k'$ en $[i, j-1]$, y como $k'$ es óptima allí, $k \in O(i, j-1)$.
5. Pero $k < k' = k(i, j-1)$, la menor. Contradicción. $\square$

El caso $j - i = 2$ entra en las dos demostraciones: allí $k(i, j-1) = i+1$ y $k(i+1, j) = j$, y la desigualdad dice solo que la raíz está entre $i+1$ y $j$.

**Otra manera: la simetría.** Si se invierte el orden de las claves, la clave $k$ pasa a ser la $n + 1 - k$, el intervalo $[i, j]$ pasa a ser $[n - j, n - i]$, los costos no cambian y la mayor raíz óptima de uno es la menor del otro: $K'(n-j, n-i) = n + 1 - k(i, j)$. El Lema 2 aplicado a las frecuencias invertidas, $K'(n-j, n-i-1) \le K'(n-j, n-i) \le K'(n-j+1, n-i)$, se traduce en $n+1-k(i+1, j) \le n+1-k(i, j) \le n+1-k(i, j-1)$, que es el Lema 2′. La demostración directa de arriba muestra además qué cambia por dentro.

## ¿Qué cambia en la contradicción?

La suposición es la misma en los dos lemas (la raíz de $[i, j]$ queda a la derecha de la de $[i+1, j]$) y la desigualdad $(*)$ también. Lo que cambia es **en qué dirección se lee** y **en qué celda cae la contradicción**:

| | mayor raíz $K$ (capítulo) | menor raíz $k$ (Lema 2′) |
|---|---|---|
| suposición | $k' = K(i,j) > k = K(i+1,j)$ | $k' = k(i,j) > k = k(i+1,j)$ |
| lado de $(*)$ que se conoce | derecho $\le 0$ ($k'$ óptima en $[i,j]$) | izquierdo $\ge 0$ ($k$ óptima en $[i+1,j]$) |
| qué raíz se traslada | la grande, $k'$, de $[i,j]$ a $[i+1,j]$ | la chica, $k$, de $[i+1,j]$ a $[i,j]$ |
| a quién contradice | a $K(i+1,j)$, que era la mayor | a $k(i,j)$, que era la menor |

En palabras, $(*)$ dice "si la raíz grande es al menos tan buena en $[i, j]$, lo es en $[i+1, j]$", y su contrarrecíproco, "si la raíz chica es al menos tan buena en $[i+1, j]$, lo es en $[i, j]$". La mayor raíz usa la primera lectura y la menor usa la segunda. Con $(**)$ pasa lo mismo, intercambiando los papeles de $[i, j]$ y $[i, j-1]$.

## Si se mezclan criterios, ¿sigue valiendo la demostración del teorema?

**No, tal como está escrita.** La demostración del teorema de Knuth es una inducción cuya hipótesis es "cada celda ya calculada guarda el verdadero $K$, la **mayor** raíz óptima". Con esa hipótesis, el Lema 2 pone a $K(i, j)$ dentro de la franja, y el recorrido con `<=` lo encuentra. Si un programa guarda la menor raíz en algunas celdas, la hipótesis de inducción es falsa en esas celdas, y el Lema 2 deja de aplicarse a la franja: sus extremos ya no son $K(i, j-1)$ y $K(i+1, j)$. El Lema 2′ tampoco sirve, porque habla de dos celdas que guardan la menor.

El fallo no es solo de redacción. En la figura 2, con $f = (1, 0, 2, 0, 2, 0, 1)$ y la regla "mayor si $i + j$ es par, menor si no", la celda $[1, 5]$ usa `<=` y aun así guarda 3, no $K(1, 5) = 5$. Su franja es $[3, 3]$, porque la vecina $[2, 5]$ usó `<` y guardó 3. Una celda que "guarda la mayor" puede no guardar la mayor raíz óptima, y la inducción del capítulo no tiene de dónde agarrarse.

## ¿Y su resultado?

**El resultado sí sigue valiendo**: el programa mezclado calcula $c(0, n)$ correctamente y hace a lo sumo $(3n^2 - 5n + 2)/2$ evaluaciones. Hace falta otra demostración, con una hipótesis de inducción más débil y un lema que no hable de la mayor ni de la menor.

**Lema 3 (intercambio).** Supongamos que $c$ cumple la desigualdad del cuadrilátero y $j - i \ge 2$.

- (a) Si $z \in O(i, j)$, $b \in O(i+1, j)$ y $z > b$, entonces $b \in O(i, j)$.
- (b) Si $a \in O(i, j-1)$, $z \in O(i, j)$ y $a > z$, entonces $a \in O(i, j)$.

**Demostración.**

(a) Como $b \in O(i+1, j)$, $b \ge i + 2$; y $z \le j$. Entonces $i + 1 < b < z \le j$ y $(*)$ vale con $k = b$, $k' = z$. Su lado izquierdo es $\ge 0$ porque $b$ es óptima en $[i+1, j]$. Luego $c_z(i, j) - c_b(i, j) \ge 0$, es decir, $c_b(i, j) \le c_z(i, j) = c(i, j)$, y $b \in O(i, j)$.

(b) Como $z > i$ y $a \le j - 1$, se tiene $i < z < a \le j - 1$, y $(**)$ vale con $k = z$, $k' = a$. Su lado derecho es $\le 0$ porque $a$ es óptima en $[i, j-1]$. Luego $c_a(i, j) - c_z(i, j) \le 0$, es decir, $c_a(i, j) \le c_z(i, j) = c(i, j)$, y $a \in O(i, j)$. $\square$

El lema dice que si dos raíces óptimas de celdas vecinas están "cruzadas", cada una sirve también en la otra celda. Es lo que usan a la vez los Lemas 2 y 2′, sin elegir extremo.

**Teorema (Knuth con cualquier criterio).** Considérese el algoritmo de la §4, pero en el que cada celda $[i, j]$ de largo $\ge 2$ guarda en $r(i, j)$ **cualquier** raíz que realice el mínimo dentro de su franja $[r(i, j-1),\, r(i+1, j)]$ (la mayor, la menor o cualquier otra, con un criterio que puede cambiar de celda en celda), y las celdas de largo 1 guardan $r(i, i+1) = i+1$. Entonces, para toda celda:

1. la franja no es vacía: $r(i, j-1) \le r(i+1, j)$;
2. el valor calculado es $c(i, j)$ y $r(i, j) \in O(i, j)$;
3. $r(i, j-1) \le r(i, j) \le r(i+1, j)$.

Además, el número de evaluaciones es a lo sumo $(3n^2 - 5n + 2)/2$.

**Demostración.** Por inducción en el largo $d = j - i$.

*Base, $d = 1$.* La única raíz es $i + 1$, y $c(i, i+1) = f_{i+1}$. Los puntos 1 y 3 no se aplican.

*Paso, $d \ge 2$.* Las celdas más cortas cumplen 1, 2 y 3. Sean $a = r(i, j-1)$ y $b = r(i+1, j)$.

1. *La franja no es vacía.* Si $d = 2$, $a = i + 1 < i + 2 = b$. Si $d \ge 3$, la celda $[i+1, j-1]$ existe y tiene largo $d - 2 \ge 1$, y el punto 3 aplicado a las celdas $[i, j-1]$ y $[i+1, j]$ (de largo $d - 1$) da $a = r(i, j-1) \le r(i+1, j-1)$ y $r(i+1, j-1) \le r(i+1, j) = b$. (Si $d = 3$, $[i+1, j-1]$ tiene largo 1 y la cadena se comprueba igual: $a \le i+2 = r(i+1, i+2) \le b$, por el punto 3 de las celdas de largo 2.) Luego $a \le b$.
2. *Hay una raíz óptima en la franja.* Sea $z \in O(i, j)$ cualquiera. Por hipótesis de inducción, $a \in O(i, j-1)$ y $b \in O(i+1, j)$.
   - Si $a \le z \le b$, ya está.
   - Si $z < a$, el Lema 3(b) da $a \in O(i, j)$, y $a$ está en la franja.
   - Si $z > b$, el Lema 3(a) da $b \in O(i, j)$, y $b$ está en la franja.
3. *El valor es correcto.* Como la franja contiene una raíz óptima, el mínimo de $c_k(i, j)$ sobre la franja es el mínimo sobre todas las raíces, $c(i, j)$, y la raíz que se guarde, cualquiera que realice ese mínimo, está en $O(i, j)$. Eso es el punto 2.
4. *Monotonía de la tabla guardada.* $r(i, j)$ está en la franja $[a, b]$ por construcción, que es el punto 3.

*Costo.* El lema de la suma telescópica solo usa que la celda $[i, i+d]$ prueba $r(i+1, i+d) - r(i, i+d-1) + 1$ raíces y que cada $r$ está entre 1 y $n$. Las dos cosas valen para la tabla $r$, así que la cuenta $\sum_{d=2}^{n} (2n - d) = (3n^2 - 5n + 2)/2$ se repite sin cambios. $\blacksquare$

**Comprobación con código.** El script recorre todas las instancias con $n = 2, \dots, 6$ y frecuencias de 0 a 3 (de 0 a 2 para $n = 6$), 2089 instancias, y en cada una **todas** las maneras de elegir una raíz óptima de la franja en cada celda. Si solo se elige entre la mayor y la menor de la franja son 53 065 ejecuciones distintas; con cualquier raíz óptima, 96 278. Ninguna deja una franja vacía ni calcula mal una celda. Con frecuencias de 1 a 3 (424 instancias) son 12 945 y 17 548 ejecuciones, también sin fallos. Además, en las 3000 instancias al azar del experimento de la §3 (2467 de ellas con alguna celda donde $K \ne k$), la menor raíz óptima no viola nunca la monotonía, y Knuth con `<` coincide siempre con la DP cúbica. Esto respalda las demostraciones, pero no las sustituye.

**Conclusión.** El Lema 2 vale igual para la menor raíz: se usa la misma desigualdad $(*)$, pero la raíz que se traslada es la chica y la contradicción cae en $[i, j]$ en lugar de $[i+1, j]$. Si un programa mezcla criterios, la demostración del teorema de Knuth no vale tal cual, porque su hipótesis de inducción ("cada celda guarda la mayor") es falsa; pero el resultado se conserva, con la hipótesis más débil "cada celda guarda alguna raíz óptima y la tabla guardada es monótona" y el lema de intercambio.

## Código

`extra 02/generate.py` calcula $K$ y $k$ con la DP cúbica, ejecuta Knuth con una regla que mezcla criterios y recorre exhaustivamente todas las elecciones de raíz en las instancias pequeñas. La salida está en `salida.txt`.

**`fig1_dos_lecturas.png` (¿Qué cambia en la contradicción?).** La desigualdad $(*)$ arriba y, debajo, las dos contradicciones: en azul la del capítulo, donde la raíz grande pasa de $[i, j]$ a $[i+1, j]$; en naranja la del Lema 2′, donde la raíz chica pasa de $[i+1, j]$ a $[i, j]$.

**`fig2_tablas_mayor_menor_mezcla.png` (mezclar criterios).** Para $f = (1, 0, 2, 0, 2, 0, 1)$, la tabla de la mayor raíz, la de la menor y la que guarda Knuth con la regla "mayor si $i+j$ es par". Sombreadas, las cinco celdas con empate. La tabla mezclada no coincide con ninguna de las otras dos (en $[1,5]$ guarda 3 aunque la regla pide la mayor), pero es monótona y da el costo óptimo, 11.

**`fig3_comprobacion_exhaustiva.png` (comprobación experimental).** Número de ejecuciones distintas en el recorrido exhaustivo, en verde las correctas y en rojo las que fallan, que son 0 en los cuatro grupos. Respalda el teorema de arriba, pero no lo sustituye.
