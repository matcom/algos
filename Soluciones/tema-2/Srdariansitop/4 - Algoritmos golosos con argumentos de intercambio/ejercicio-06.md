# Pregunta 6: 

**[demostración]** Hay $n$ intervalos $[s_i, f_i)$ y se quiere elegir la mayor cantidad posible sin que dos se solapen. La regla golosa es tomar el que termina primero, descartar los que se solapan con él y repetir. Demuestra por intercambio que es óptima. ¿Cuál es la medida que decrece?

---

## Modelo

Hay $n$ intervalos semiabiertos $I_i = [s_i, f_i)$ con $s_i < f_i$. Dos intervalos $I_a$ e $I_b$ **no se solapan** si $f_a \le s_b$ o $f_b \le s_a$; por ser semiabiertos, dos intervalos que se tocan en un extremo ($f_a = s_b$) son compatibles. Un conjunto es **compatible** si no tiene dos intervalos que se solapen. Se busca un conjunto compatible de tamaño máximo.

Un conjunto compatible $A = \{a_1, \dots, a_r\}$ se escribe siempre **ordenado por fin**, $f_{a_1} \le \dots \le f_{a_r}$. Entonces también está ordenado por inicio, y la compatibilidad equivale a $f_{a_q} \le s_{a_{q+1}}$ para cada $q$: si $a_q$ y $a_{q+1}$ no se solapan y $f_{a_q} \le f_{a_{q+1}}$, tiene que ser $f_{a_q} \le s_{a_{q+1}}$ (la otra opción, $f_{a_{q+1}} \le s_{a_q}$, daría $f_{a_{q+1}} \le s_{a_q} < f_{a_q}$).

**El goloso.**

```
G ← []; fin ← −∞
para cada i en orden de f_i creciente (empates: cualquier orden):
    si s_i ≥ fin:            # no se solapa con el último elegido
        agregar i a G; fin ← f_i
devolver G
```

Recorrer en orden de fin y tomar el primero que empieza después del último elegido es exactamente "tomar el que termina primero, descartar los que se solapan con él y repetir": un intervalo descartado es uno con $s_i < $ fin del último elegido, es decir, uno que se solapa con él. Cuesta $O(n \log n)$ por el ordenamiento, y $O(n)$ el recorrido. Escribimos $G = (g_1, \dots, g_k)$, ya ordenado por fin.

**Propiedad del goloso (P).** Para cada $j$, $g_j$ es un intervalo de fin mínimo entre los que empiezan en $f_{g_{j-1}}$ o después (con $f_{g_0} = -\infty$). En efecto, todos los intervalos con $s_i \ge f_{g_{j-1}}$ que terminan antes que $g_j$ se habrían recorrido antes, y en ese momento el fin vigente era $f_{g_{j-1}}$ o menor, así que se habrían tomado.

## Demuestra por intercambio que es óptima

Sea $O = (o_1, \dots, o_m)$ un conjunto compatible de tamaño máximo, ordenado por fin. Si $G$ y $O$ coinciden en las primeras $\min(k, m)$ posiciones, vamos a ver que $m = k$. Si no, vamos a cambiar $O$ para que coincida con $G$ en una posición más, sin achicarlo.

**Lema 1 (el intercambio).** Sea $j \le \min(k, m)$ la primera posición con $o_j \ne g_j$, de modo que $o_q = g_q$ para $q < j$. Entonces $O' = (o_1, \dots, o_{j-1}, g_j, o_{j+1}, \dots, o_m)$ es compatible, tiene $m$ elementos y coincide con $G$ en las primeras $j$ posiciones.

*Demostración.*
1. $o_j$ empieza después de que termina $o_{j-1} = g_{j-1}$: $s_{o_j} \ge f_{o_{j-1}} = f_{g_{j-1}}$ (si $j = 1$, no hay condición). Entonces $o_j$ era un candidato en la propiedad (P), y como $g_j$ tiene fin mínimo entre los candidatos, $f_{g_j} \le f_{o_j}$.
2. **Con los anteriores:** $g_j$ es compatible con $g_1, \dots, g_{j-1}$ porque el goloso lo tomó, y esos son $o_1, \dots, o_{j-1}$.
3. **Con los posteriores:** para $q > j$, $s_{o_q} \ge f_{o_j} \ge f_{g_j}$, por la compatibilidad de $O$ ordenado por fin y el paso 1. Entonces $g_j$ no se solapa con ningún $o_q$, $q > j$.
4. **Tamaño:** $g_j \notin O$. Si estuviera, sería algún $o_q$; no puede ser $q < j$, porque $o_q = g_q \ne g_j$, ni $q = j$, porque $o_j \ne g_j$, y si fuera $q > j$ tendríamos $s_{g_j} = s_{o_q} \ge f_{o_j} \ge f_{g_j}$, imposible porque $s_{g_j} < f_{g_j}$. Así que quitar $o_j$ y poner $g_j$ deja $m$ elementos distintos.
5. $O'$ sigue ordenado por fin: $f_{g_{j-1}} \le f_{g_j}$ porque el goloso recorre por fin, y $f_{g_j} \le f_{o_j} \le f_{o_{j+1}}$. Coincide con $G$ en las posiciones $1, \dots, j$. $\square$

**Lema 2 (el final).** Si $O$ coincide con $G$ en las primeras $\min(k, m)$ posiciones, entonces $m = k$.

*Demostración.*
1. $m \ge k$, porque $O$ es de tamaño máximo y $G$ es compatible (el goloso solo agrega intervalos que empiezan después del fin del último, y por lo dicho en el Modelo eso basta).
2. Supongamos $m > k$. Entonces $o_1, \dots, o_k = g_1, \dots, g_k$ y existe $o_{k+1}$, con $s_{o_{k+1}} \ge f_{o_k} = f_{g_k}$. Pero el goloso recorre todos los intervalos, y al llegar a $o_{k+1}$ (que se recorre después de $g_k$, porque $f_{o_{k+1}} > s_{o_{k+1}} \ge f_{g_k}$) el fin vigente es $f_{g_k}$ (no se agregó nada después de $g_k$), así que lo habría tomado: el goloso tendría más de $k$ intervalos. Contradicción. Si $k = 0$, entonces $n = 0$ (el goloso toma siempre el primero), y también $m = 0$. $\square$

**Teorema.** El goloso devuelve un conjunto compatible de tamaño máximo.

**Demostración.** Sea $O$ un óptimo (existe, porque hay $2^n$ subconjuntos). Mientras $O$ difiera de $G$ en alguna de las primeras $\min(k, m)$ posiciones, el Lema 1 lo cambia por otro óptimo que coincide con $G$ en un prefijo estrictamente más largo. Como el prefijo común no puede pasar de $\min(k, m)$, después de a lo sumo $\min(k, m)$ pasos se llega a un óptimo que coincide con $G$ en las primeras $\min(k, m)$ posiciones, y por el Lema 2, $k = m$. Entonces $|G| = |O|$ y el goloso es óptimo. $\blacksquare$

**Empates.** La demostración no usa cómo se desempatan intervalos con el mismo fin: el paso 1 del Lema 1 solo necesita $f_{g_j} \le f_{o_j}$, que vale igual con empates.

## ¿Cuál es la medida que decrece?

La medida es la **cantidad de posiciones $j \le \min(k, m)$ en que el óptimo difiere del goloso**, $\#\{j : o_j \ne g_j\}$, o, equivalentemente, cuánto le falta al prefijo común de $O$ y $G$ para llegar a $\min(k, m)$. Cada aplicación del Lema 1 la baja al menos en 1 (la posición $j$ pasa a coincidir y las anteriores siguen coincidiendo), y el tamaño de $O$ no cambia. Es la misma forma que el Lema 5 de la caché (§9), "el largo del prefijo en que el óptimo coincide con el goloso", pero aquí cada paso cambia un solo intervalo, como el Lema 3 del retraso máximo.

**Ejemplo.** Con los 12 intervalos de la figura 1, el goloso elige $I_2 = [0, 2)$, $I_4 = [3, 5)$, $I_6 = [6, 8)$, $I_9 = [9, 11)$ e $I_{12} = [11, 14)$: 5 intervalos, que es el óptimo según la fuerza bruta. Otro óptimo es $O = (I_3, I_5, I_8, I_9, I_{12})$, con $I_3 = [1, 3)$, $I_5 = [3, 6)$, $I_8 = [6, 9)$, que difiere del goloso en las posiciones 1, 2 y 3: medida 3. El primer paso cambia $o_1 = I_3$ por $g_1 = I_2$, que termina antes (2 contra 3) y no choca con $I_5$, que empieza en 3; la medida baja a 2. Después $I_5 \to I_4$ (medida 1) e $I_8 \to I_6$ (medida 0), y $O$ quedó igual a $G$.

**La regla importa.** Con las otras dos reglas naturales y el mismo esquema (recorrer en un orden y tomar lo que no choca), en 3000 instancias al azar "el que empieza primero" queda por debajo del óptimo en 461 y "el más corto" en 77; "el que termina primero" en 0. Para "el más corto", el paso 1 del Lema 1 se rompe: el intervalo más corto no tiene por qué terminar antes que $o_j$, y puede chocar con $o_{j+1}$.

**Conclusión.** Si un óptimo difiere del goloso, en la primera posición $j$ donde difieren se cambia $o_j$ por $g_j$: $g_j$ termina no después que $o_j$, así que no choca con los siguientes, y el tamaño se mantiene. La medida que decrece es el número de posiciones en que el óptimo difiere del goloso; cuando llega a 0, el goloso no puede tener menos intervalos que el óptimo porque habría tomado el siguiente.

## Código

`extra 06/generate.py` implementa el goloso, un oráculo por fuerza bruta y la cadena de intercambios del Lema 1, con `assert` en cada paso (sigue compatible, mismo tamaño, la medida baja, $f_{g_j} \le f_{o_j}$). En 3000 instancias al azar (hasta 10 intervalos) el goloso coincide con el óptimo y se comprobaron 2030 intercambios. La salida queda en `salida.txt`.

**`fig1_instancia.png` (el problema).** Los 12 intervalos del ejemplo ordenados por fin. A la izquierda, en verde, los 5 que elige el goloso ($g_1, \dots, g_5$); a la derecha, en azul, el otro óptimo $O$ ($o_1, \dots, o_5$).

**`fig2_intercambios.gif` (animación paso a paso).** La transformación de $O$ en $G$. En cada fotograma el intervalo naranja es el $g_j$ que acaba de entrar en lugar de $o_j$; en verde, las posiciones que ya coinciden con el goloso, y en azul las que todavía no. El título lleva $|O|$, que no cambia, y la medida, que baja de 3 a 0.

**`fig3_intercambio.png` (Lema 1).** El esquema del intercambio: el prefijo común, $g_j$ terminando no después que $o_j$, y $o_{j+1}$ empezando después del fin de $o_j$. Las dos desigualdades encadenadas son los pasos 1 y 3 de la demostración.
