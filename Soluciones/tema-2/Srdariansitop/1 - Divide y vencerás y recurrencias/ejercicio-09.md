# Pregunta 9: 

Dados dos arreglos ordenados de largo n, encuentra el k-ésimo menor de su unión en O(log n) comparaciones, con su recurrencia.


---

## Convenciones

$A$ y $B$ están ordenados de menor a mayor y pueden tener repetidos. Como en la §8, el $k$-ésimo menor es el que quedaría en la posición $k$ al ordenar, con $k = 0$ el mínimo: buscamos $\text{sorted}(A + B)[k]$, con $0 \le k < |A| + |B|$. El enunciado pide $|A| = |B| = n$, pero el algoritmo funciona con largos cualesquiera, y lo necesita: después de descartar, los dos trozos que quedan ya no miden lo mismo. Contamos **comparaciones entre elementos**.

Es cómodo contar desde 1: $t = k + 1$ es "cuántos hay que dejar pasar, contando la respuesta". Para los empates fijamos un orden total entre las **posiciones**: primero por valor, y a igual valor, los de $A$ antes que los de $B$, y dentro de cada arreglo por índice. El **rango** de un elemento es cuántos lo preceden en ese orden. Ordenar $A + B$ con ese orden da la lista $\text{sorted}(A + B)$, así que la respuesta es el valor del elemento de rango $t - 1$.

---

## Encuentra el k-ésimo menor en O(log n) comparaciones

**Idea.** Es una búsqueda binaria sobre los dos arreglos a la vez. Si miramos los $\lfloor t/2 \rfloor$ primeros de cada uno y comparamos los últimos de esos dos trozos, el menor de los dos tiene a lo sumo $t - 2$ elementos antes que él, así que su trozo entero está antes de la respuesta y se puede tirar. Cada comparación tira la mitad de lo que falta recorrer, o vacía uno de los dos arreglos.

**Algoritmo.** Sin copiar: $a$ y $b$ son cuántos se descartaron del principio de $A$ y de $B$.

```
kesimo(A, B, k):
    a ← 0;  b ← 0;  t ← k + 1
    repetir:
        si a = |A|: devolver B[b + t − 1]              (A se vació)
        si b = |B|: devolver A[a + t − 1]              (B se vació)
        si t = 1:   devolver min(A[a], B[b])            (1 comparación)
        i ← min(|A| − a, ⌊t/2⌋);   j ← min(|B| − b, ⌊t/2⌋)
        si A[a + i − 1] ≤ B[b + j − 1]:                 (1 comparación; empate: lado de A)
            a ← a + i;  t ← t − i                       (descarta A[a..a+i−1])
        si no:
            b ← b + j;  t ← t − j                       (descarta B[b..b+j−1])
```

**Invariante.** Al empezar cada vuelta, la respuesta es el elemento de rango $t - 1$ entre los que quedan, $A[a..]$ y $B[b..]$, y $1 \le t \le (|A| - a) + (|B| - b)$. Al principio vale porque no se descartó nada y $t = k + 1 \le |A| + |B|$.

**Lema 1 (el descarte).** Supongamos que quedan elementos en los dos arreglos y $t \ge 2$, y sean $i, j$ como en el algoritmo (los dos son $\ge 1$). Si $A[a+i-1] \le B[b+j-1]$, entonces los $i$ elementos $A[a], \dots, A[a+i-1]$ tienen, entre los que quedan, rango a lo sumo $t - 2$. Si $A[a+i-1] > B[b+j-1]$, lo mismo vale para $B[b], \dots, B[b+j-1]$.

*Prueba.* Hagamos el primer caso; el segundo es simétrico. Con el desempate a favor de $A$, $A[a+i-1] \le B[b+j-1]$ quiere decir que $x = A[a+i-1]$ va antes que $y = B[b+j-1]$ en el orden total. ¿Qué elementos de los que quedan van antes que $x$?
1. De $A$: solo $A[a], \dots, A[a+i-2]$, que son $i - 1$, porque $A$ está ordenado y a igual valor manda el índice.
2. De $B$: si $B[q]$ va antes que $x$, también va antes que $y$, así que $q < b + j - 1$. Son a lo sumo $j - 1$.

Entonces el rango de $x$ es a lo sumo $(i - 1) + (j - 1) = i + j - 2 \le 2\lfloor t/2 \rfloor - 2 \le t - 2$. Los $A[a..a+i-1]$ van todos antes que $x$ o son $x$, así que todos tienen rango $\le t - 2$. $\square$

**Teorema (corrección).** `kesimo(A, B, k)` devuelve $\text{sorted}(A + B)[k]$.

**Demostración.**
1. *El descarte conserva el invariante.* Por el lema 1, los $i$ descartados tienen rango $\le t - 2 < t - 1$: ninguno es la respuesta, y todos van antes que ella. Al quitarlos, la respuesta pierde exactamente $i$ elementos delante, así que pasa a tener rango $t - 1 - i$ entre los que quedan, que es lo que dice el invariante con $t \leftarrow t - i$. Además $t - i \ge t - \lfloor t/2 \rfloor \ge 1$, y la cota $t \le$ (los que quedan) se mantiene porque los dos lados bajan en $i$.
2. *Los casos de salida.* Si $A$ se vació, los que quedan son $B[b..]$, ordenados, y el de rango $t - 1$ es $B[b + t - 1]$, que existe por la cota del invariante. Igual si se vació $B$. Si $t = 1$, la respuesta es el mínimo de los que quedan, que es el menor de los dos primeros, $\min(A[a], B[b])$.
3. *Termina.* Cada vuelta que no sale descarta $i \ge 1$ o $j \ge 1$ elementos. $\blacksquare$

**Ejemplo a mano.** $A = [1, 4, 7, 9, 12, 15, 20, 22]$, $B = [2, 3, 8, 10, 11, 16, 18, 25]$ y $k = 10$; la respuesta es $\text{sorted}(A + B)[10] = 15$.

| paso | $t$ | $i$, $j$ | se compara | resultado | $t$ pasa a |
|---|---|---|---|---|---|
| 1 | 11 | 5, 5 | $A[4] = 12$ con $B[4] = 11$ | $12 > 11$: descarta $B[0..4]$ | 6 |
| 2 | 6 | 3, 3 | $A[2] = 7$ con $B[7] = 25$ | $7 \le 25$: descarta $A[0..2]$ | 3 |
| 3 | 3 | 1, 1 | $A[3] = 9$ con $B[5] = 16$ | $9 \le 16$: descarta $A[3]$ | 2 |
| 4 | 2 | 1, 1 | $A[4] = 12$ con $B[5] = 16$ | $12 \le 16$: descarta $A[4]$ | 1 |
| 5 | 1 | | $\min(A[5], B[5]) = \min(15, 16)$ | **15** | |

En el paso 2, $j = \min(3, 3) = 3$ porque a $B$ le quedan 3 elementos ($B[5..7]$), y por eso se compara con $B[7]$. Son 5 comparaciones, y la cota de abajo da $\lceil \log_2 11 \rceil + 1 = 5$.

---

## Su recurrencia

Sea $C(t)$ el máximo de comparaciones que hace el bucle cuando se busca el $t$-ésimo de lo que queda (sobre todos los largos y contenidos posibles). Si uno de los arreglos ya está vacío, no hay más comparaciones. Si $t = 1$, hay una. Si $t \ge 2$, hay una comparación, y después:
- si el lado descartado tenía al menos $\lfloor t/2 \rfloor$ elementos, se descartan exactamente $\lfloor t/2 \rfloor$, y $t$ pasa a $t - \lfloor t/2 \rfloor = \lceil t/2 \rceil$;
- si tenía menos, se descartan **todos** los que le quedaban, ese arreglo se vacía y la vuelta siguiente sale sin comparar.

Entonces
$$C(1) = 1, \qquad C(t) \le C(\lceil t/2 \rceil) + 1 \quad (t \ge 2).$$

**Teorema.** $C(t) \le \lceil \log_2 t \rceil + 1$. En particular, con $|A| = |B| = n$, `kesimo` hace a lo sumo $\lceil \log_2 (k+1) \rceil + 1 \le \lceil \log_2 (2n) \rceil + 1 = \lceil \log_2 n \rceil + 2$ comparaciones: $O(\log n)$. El trabajo que no es comparar es $O(1)$ por vuelta, así que el tiempo también es $O(\log n)$, y el espacio extra es $O(1)$.

**Demostración** (inducción fuerte en $t$).
1. *$t = 1$:* $C(1) = 1 = \lceil \log_2 1 \rceil + 1$.
2. *$t \ge 2$:* usamos que $\lceil \log_2 \lceil t/2 \rceil \rceil = \lceil \log_2 t \rceil - 1$. Para verlo, sea $p = \lceil \log_2 t \rceil \ge 1$, el menor entero con $t \le 2^p$. Entonces $\lceil t/2 \rceil \le 2^{p-1}$ (porque $t \le 2^p$ da $t/2 \le 2^{p-1}$, y $2^{p-1}$ es entero), y $\lceil t/2 \rceil > 2^{p-2}$ si $p \ge 2$ (porque $t > 2^{p-1}$ da $t/2 > 2^{p-2}$); si $p = 1$, $\lceil t/2 \rceil = 1 = 2^0$. En los dos casos $\lceil \log_2 \lceil t/2 \rceil \rceil = p - 1$. Por hipótesis de inducción,
$$C(t) \le C(\lceil t/2 \rceil) + 1 \le (p - 1) + 1 + 1 = \lceil \log_2 t \rceil + 1. \qquad\blacksquare$$

Es la recurrencia de la búsqueda binaria, $T(n) = T(n/2) + 1$, la primera fila de la tabla de la §6: $a = 1$, $b = 2$, $d = 0$, $r = 1$, y $T = \Theta(\log n)$. Cada nivel cuesta una comparación y hay $\lceil \log_2 t \rceil$ niveles.

**Comprobación con código.** El script compara `kesimo` con `sorted(A + B)[k]` en los 127 008 casos que salen de todos los pares de arreglos ordenados de largo 0 a 5 con valores en $\{0, 1, 2, 3\}$ (muchos empates) y todos los $k$, y en 20 000 pares al azar de largos distintos (hasta 300) con repetidos. Siempre coincide, y siempre con a lo sumo $\lceil \log_2(k+1) \rceil + 1$ comparaciones. Con $n = 64$, el máximo observado sobre todos los $k$ es 8, y la cota para $k = 127$ es 8.

**¿Se puede con menos?** Para la mediana ($k = n - 1$ con $|A| = |B| = n$) el algoritmo es óptimo. Con valores distintos, para cada una de las $2n$ posiciones hay una entrada en que la respuesta está ahí: para que la respuesta sea $A[p]$ basta poner $p$ elementos de $A$ y $n - 1 - p$ de $B$ por debajo de él, y para $B[q]$, lo simétrico. Un algoritmo de comparaciones es un árbol de decisión binario cuyas hojas devuelven una posición, y una hoja que devuelve una posición se equivoca en las entradas cuya respuesta está en otra, así que hacen falta al menos $2n$ hojas y la altura es al menos $\lceil \log_2 (2n) \rceil$. El script calcula el peor caso exacto de `kesimo` sobre todas las intercalaciones de dos arreglos de largo $n \le 7$:

| $n$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| peor caso con $k = n - 1$ | 1 | 2 | 3 | 3 | 4 | 4 | 4 |
| cota mínima $\lceil \log_2 2n \rceil$ | 1 | 2 | 3 | 3 | 4 | 4 | 4 |
| peor caso sobre todo $k$ | 1 | 3 | 4 | 4 | 5 | 5 | 5 |
| cota $\lceil \log_2 2n \rceil + 1$ | 2 | 3 | 4 | 4 | 5 | 5 | 5 |

Para la mediana se alcanza exactamente la cota mínima, y sobre todos los $k$ la cota del teorema es exacta para $n \ge 2$.

**Conclusión.** Comparando $A[\lfloor t/2 \rfloor - 1]$ con $B[\lfloor t/2 \rfloor - 1]$ (recortados al largo que queda) se descartan los $\lfloor t/2 \rfloor$ primeros del lado menor, porque tienen a lo sumo $t - 2$ elementos delante (lema 1). Cada comparación lleva $t$ a $\lceil t/2 \rceil$ o vacía un arreglo, así que $C(t) = C(\lceil t/2 \rceil) + 1$, que da $C(t) \le \lceil \log_2 t \rceil + 1 \le \lceil \log_2 n \rceil + 2$: $O(\log n)$ comparaciones, sin copiar nada. Para la mediana es óptimo: hace falta $\lceil \log_2 2n \rceil$, y se alcanza.

## Código

`extra 09/generate.py` implementa `kesimo` como en el pseudocódigo (con un contador de comparaciones y una traza) y la cota $\lceil \log_2(k+1) \rceil + 1$. Hace las comprobaciones exhaustivas y al azar, calcula el peor caso exacto para $n \le 7$ y la tabla del ejemplo. Todos los números de la solución salen de su salida.

**`fig1_traza.gif` (animación paso a paso).** El ejemplo con $k = 10$, un paso por fotograma. Los descartados se ponen grises, los dos elementos comparados se marcan en rojo y el título dice qué $t$ se busca, cuánto valen $i$ y $j$ y de qué lado se descarta. El último fotograma marca la respuesta, 15, en verde.

**`fig2_lema_del_descarte.png` (Lema 1).** Esquema del lema del descarte: si $A[i-1] \le B[j-1]$, antes de $A[i-1]$ solo pueden ir los $i - 1$ de $A$ a su izquierda y a lo sumo $j - 1$ de $B$, así que su rango es a lo sumo $t - 2$ y su trozo entero se puede tirar.

**`fig3_comparaciones.png` (comprobación experimental).** A la izquierda, con $n = 64$, el máximo de comparaciones observado para cada $k$ sobre 300 entradas al azar y 3 extremas, contra la cota $\lceil \log_2(k+1) \rceil + 1$, que se alcanza en todos los escalones. (Con $k = 127$, el máximo, basta una comparación: los dos trozos son los arreglos enteros y uno se vacía.) A la derecha, el peor caso exacto para $n \le 7$, con la cota del teorema y, para la mediana, la cota mínima. Respalda las demostraciones, pero no las sustituye.

**`fig4_recurrencia.png` (Su recurrencia).** El valor de $t$ después de cada comparación, en escala logarítmica, buscando la mediana con $n = 16$, $256$ y $4096$ (arreglos intercalados). Cada comparación baja $t$ a la mitad, y por eso son líneas rectas de pendiente $-1$ en $\log_2 t$: es la recurrencia $C(t) = C(\lceil t/2 \rceil) + 1$.
