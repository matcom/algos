# Pregunta 4: 

**[demostración]** (capítulos 9, 10 y 11) Hay $n$ intervalos $[s_i, f_i)$, y llamamos independiente a un conjunto de intervalos que no se solapan dos a dos. (a) Demuestra que es un sistema de independencia y que no es un matroide. (b) El ejercicio 6 del capítulo 9 demuestra que tomar el que termina primero da la mayor cantidad de intervalos. ¿Por qué eso no contradice el Teorema 2 del capítulo 10? (c) Ahora cada intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso falla y otra donde falla el que termina primero. (d) Resuelve el caso con pesos con una programación dinámica: di el estado, la recurrencia, demuestra el principio de optimalidad para ese estado como en el capítulo 11, §4, y da el costo.

---

**Convenciones.** El intervalo $i$ es $[s_i, f_i)$ con $s_i < f_i$. Dos intervalos se solapan si comparten algún punto: $[s_i, f_i)$ y $[s_k, f_k)$ se solapan si y solo si $s_i < f_k$ y $s_k < f_i$. Así, $[0, 5)$ y $[5, 10)$ no se solapan. $E$ es el conjunto de los $n$ intervalos e $\mathcal I$ la familia de los subconjuntos que no se solapan dos a dos. Los axiomas son los del capítulo 10, §3.

## (a) Es un sistema de independencia y no es un matroide

**(I1).** $\varnothing \in \mathcal I$: no tiene pares de intervalos, así que ningún par se solapa.

**(I2) Herencia.** Si $A \in \mathcal I$ y $B \subseteq A$, cada par de $B$ es un par de $A$, y no se solapa. Entonces $B \in \mathcal I$.

**(I3) falla.** Sean $a = [0, 10)$, $b = [0, 5)$ y $c = [5, 10)$, con $A = \{a\}$ y $B = \{b, c\}$. Los dos son independientes ($b$ y $c$ no se solapan porque $5 \not< 5$), y $|A| = 1 < 2 = |B|$. Pero $a$ se solapa con $b$ (en $[0, 5)$) y con $c$ (en $[5, 10)$), así que ni $A \cup \{b\}$ ni $A \cup \{c\}$ son independientes. No hay $e \in B \setminus A$ que agrande $A$, y $(E, \mathcal I)$ no es un matroide.

## (b) Por qué el ejercicio 6 del capítulo 9 no contradice el Teorema 2

El Teorema 2 dice: si $(E, \mathcal I)$ es un sistema de independencia que no es matroide, **existe** una función de peso para la que el goloso por peso no devuelve un independiente de peso máximo. Es la vuelta del Teorema 1, que pide que el goloso acierte **para toda** función de peso. El ejercicio 6 del capítulo 9 resuelve un solo caso, y las dos afirmaciones no chocan:

1. **Es un solo peso.** "La mayor cantidad de intervalos" es el peso $w \equiv 1$. El Teorema 2 no dice que el goloso falle con ese peso, sino que falla con alguno. En la instancia de (a), su demostración arma los pesos $w = |A| + 2 = 3$ en $A$ y $|A| + 1 = 2$ en $B \setminus A$ (y 0 en el resto): el goloso toma $a$ (peso 3), rechaza $b$ y $c$, y pierde contra $\{b, c\}$ (peso 4). Esos pesos no son todos iguales: el ejercicio 6 nunca los ve.
2. **No es el goloso del Teorema 2, ni siquiera con $w \equiv 1$.** Con todos los pesos iguales, el goloso del capítulo 10, §1 recorre los elementos en un orden cualquiera entre los empatados. "El que termina primero" es un desempate muy particular. Con otro desempate el goloso por peso falla con $w \equiv 1$: si mira primero el más largo, toma $a$ y se queda con 1 intervalo, contra los 2 de $\{b, c\}$. Sobre un matroide el desempate no importa (Teorema 1); aquí importa, y el capítulo 9 lo fija con un argumento de intercambio propio, que no pasa por (I3).

El script confirma las dos cosas: con los pesos del Teorema 2 el goloso devuelve peso 3 contra 4, y con $w \equiv 1$ toma 2 intervalos desempatando por fin y 1 desempatando por largo. El que termina primero coincide con la fuerza bruta en 2 000 familias de 8 intervalos al azar.

## (c) Con pesos, los dos golosos fallan

**Falla el goloso por peso:** la instancia de (a) con los pesos del Teorema 2, $w(a) = 3$, $w(b) = w(c) = 2$. El goloso toma $a$ y ya no puede tomar ni $b$ ni $c$: peso 3. El óptimo $\{b, c\}$ pesa 4.

**Falla el que termina primero:** $[0, 5)$ con peso 1 y $[0, 10)$ con peso 10. El que termina primero toma $[0, 5)$, que se solapa con el otro: peso 1. El óptimo toma $[0, 10)$: peso 10. Terminar primero deja más lugar para los que vienen, pero no mira cuánto pesa lo que deja fuera.

## (d) La programación dinámica con pesos

**Estado.** Numeramos los intervalos por fin no decreciente, $f_1 \le f_2 \le \dots \le f_n$ (los empates en cualquier orden). Para $0 \le j \le n$, $\mathrm{OPT}(j)$ es el mayor peso de un independiente contenido en $\{1, \dots, j\}$. Sea

$$p(j) = \max\,\{\,i : f_i \le s_j\,\} \quad (\text{y } p(j) = 0 \text{ si no hay ninguno}),$$

el último intervalo que termina antes de que empiece el $j$.

**Recurrencia.**

$$\mathrm{OPT}(0) = 0, \qquad \mathrm{OPT}(j) = \max\bigl(\mathrm{OPT}(j-1),\ w_j + \mathrm{OPT}(p(j))\bigr).$$

La respuesta es $\mathrm{OPT}(n)$. La idea es la de la frontera del capítulo 11, §1: lo que la parte resuelta le cuenta al resto es solo hasta dónde llegan los intervalos elegidos. Si se toma $j$, lo que queda compatible con él es exactamente un prefijo, $\{1, \dots, p(j)\}$.

**Lema (la frontera).** Sea $1 \le j \le n$.

- (a) $\{\, i : f_i \le s_j \,\} = \{1, \dots, p(j)\}$, y $p(j) < j$.
- (b) Si $S$ es independiente, $S \subseteq \{1, \dots, j\}$ y $j \in S$, entonces $S \setminus \{j\} \subseteq \{1, \dots, p(j)\}$.
- (c) Si $S' \subseteq \{1, \dots, p(j)\}$ es independiente, entonces $S' \cup \{j\}$ es independiente.

*Demostración.*

1. (a) Si $f_i \le s_j$ y $k < i$, entonces $f_k \le f_i \le s_j$: el conjunto es un prefijo de la numeración, y su último elemento es $p(j)$ por definición. Además $f_{p(j)} \le s_j < f_j$, así que $p(j) \ne j$ y, como la numeración es por fin no decreciente, $p(j) < j$.
2. (b) Sea $i \in S$, $i \ne j$. Entonces $i < j$ y $f_i \le f_j$. Como $i$ y $j$ no se solapan, $f_i \le s_j$ o $f_j \le s_i$. La segunda es imposible: daría $f_j \le s_i < f_i \le f_j$. Luego $f_i \le s_j$, y por (a), $i \le p(j)$.
3. (c) Los pares dentro de $S'$ no se solapan porque $S'$ es independiente. Para $i \in S'$, $f_i \le s_j$ por (a), así que $s_j < f_i$ es falso y $i$ no se solapa con $j$. $\square$

**Teorema (principio de optimalidad).** Para todo $0 \le j \le n$, el valor que da la recurrencia es el mayor peso de un independiente contenido en $\{1, \dots, j\}$.

*Demostración.* Por inducción sobre $j$. Para $j = 0$, el único subconjunto es $\varnothing$, de peso 0. Sea $j \ge 1$ y supongamos el teorema para todo $j' < j$; en particular para $j - 1$ y para $p(j) < j$ (Lema (a)).

1. *Cota superior.* Sea $S \subseteq \{1, \dots, j\}$ independiente. Hay dos casos, y la cota tiene que cubrir los dos.
   - Si $j \notin S$, entonces $S \subseteq \{1, \dots, j-1\}$ y $w(S) \le \mathrm{OPT}(j-1)$ por inducción.
   - Si $j \in S$, por el Lema (b), $S \setminus \{j\}$ es un independiente (por (I2)) contenido en $\{1, \dots, p(j)\}$, así que $w(S) = w_j + w(S \setminus \{j\}) \le w_j + \mathrm{OPT}(p(j))$ por inducción.

   En los dos casos $w(S)$ es a lo sumo el máximo de la recurrencia.
2. *Se alcanza.* Si el máximo es $\mathrm{OPT}(j-1)$, el independiente óptimo de $\{1, \dots, j-1\}$ está contenido en $\{1, \dots, j\}$. Si es $w_j + \mathrm{OPT}(p(j))$, tomamos el óptimo $S'$ de $\{1, \dots, p(j)\}$ y le agregamos $j$: por el Lema (c) es independiente, está contenido en $\{1, \dots, j\}$ y pesa $w_j + \mathrm{OPT}(p(j))$. $\blacksquare$

Como en el capítulo 11, el paso que no se puede saltar es la cota superior con los dos casos, y la herramienta es el Lema de la frontera. Los pesos $w_i \ge 0$ no se usan en la demostración: vale con cualquier signo, y un intervalo de peso negativo simplemente nunca se toma.

**Ejemplo.** Seis intervalos, ya numerados por fin:

| $j$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| intervalo | $[0,3)$ | $[1,5)$ | $[4,6)$ | $[3,8)$ | $[6,9)$ | $[8,11)$ |
| $w_j$ | 2 | 4 | 4 | 7 | 2 | 3 |
| $p(j)$ | 0 | 0 | 1 | 1 | 3 | 4 |
| $\mathrm{OPT}(j)$ | 2 | 4 | 6 | 9 | 9 | 12 |

Por ejemplo, $\mathrm{OPT}(4) = \max(6,\ 7 + \mathrm{OPT}(1)) = \max(6, 9) = 9$ y $\mathrm{OPT}(5) = \max(9,\ 2 + \mathrm{OPT}(3)) = \max(9, 8) = 9$. Volviendo desde $j = 6$ por la rama que dio el máximo se obtiene $\{[0,3), [3,8), [8,11)\}$, de peso 12, igual que la fuerza bruta.

**Costo.** Ordenar por fin cuesta $O(n \log n)$. Cada $p(j)$ se busca por bisección sobre los fines ordenados, en $O(\log n)$, y todos juntos en $O(n \log n)$. La tabla se llena en $O(n)$, y reconstruir el conjunto, volviendo desde $n$, en $O(n)$. En total, $O(n \log n)$ de tiempo y $O(n)$ de espacio.

**Conclusión.** Los intervalos que no se solapan forman un sistema de independencia, pero no un matroide: $\{[0,10)\}$ no se agranda con nada de $\{[0,5), [5,10)\}$. El ejercicio 6 del capítulo 9 no contradice el Teorema 2, porque resuelve un solo peso ($w \equiv 1$) con un desempate particular, mientras que el Teorema 2 solo promete que **algún** peso rompe al goloso. Con pesos fallan el goloso por peso y el que termina primero, y la programación dinámica $\mathrm{OPT}(j) = \max(\mathrm{OPT}(j-1), w_j + \mathrm{OPT}(p(j)))$ resuelve el problema en $O(n \log n)$.

## Código

`extra 04/generate.py` implementa el goloso por peso del capítulo 10 con desempate a elegir, el que termina primero, la programación dinámica y la fuerza bruta. Comprueba (I2) en 300 familias de 7 intervalos al azar sin fallas, y la programación dinámica contra la fuerza bruta en 3 000 instancias al azar (de 0 a 9 intervalos, con fines repetidos) sin diferencias. La salida está en `salida.txt`. Estas pruebas respaldan las demostraciones, pero no las sustituyen.

**`fig1_los_golosos_fallan.png` (a, b y c).** Arriba, la instancia donde falla (I3), con los pesos del Teorema 2: el goloso por peso toma $a$ (naranja, peso 3) y el óptimo toma $b$ y $c$ (azul, peso 4). Abajo, la instancia donde el que termina primero toma $[0,5)$ (peso 1) y el óptimo $[0,10)$ (peso 10).

**`fig2_programacion_dinamica.png` (d).** Los seis intervalos del ejemplo numerados por fin, con $w_j$ y $p(j)$, y la tabla de la recurrencia. En cada fila se resalta la rama que da el máximo, y en azul quedan los tres intervalos de la solución, de peso 12.
