# Ejercicio 4: Intervalos sin solaparse: matroide, goloso y programación dinámica

> **Enunciado.** **[demostración]** (capítulos 9, 10 y 11) Hay $n$ intervalos $[s_i, f_i)$, y llamamos independiente a un conjunto de intervalos que no se solapan dos a dos. (a) Demuestra que es un sistema de independencia y que no es un matroide. (b) El ejercicio 6 del capítulo 9 demuestra que tomar el que termina primero da la mayor cantidad de intervalos. ¿Por qué eso no contradice el Teorema 2 del capítulo 10? (c) Ahora cada intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso falla y otra donde falla el que termina primero. (d) Resuelve el caso con pesos con una programación dinámica: di el estado, la recurrencia, demuestra el principio de optimalidad para ese estado como en el capítulo 11, §4, y da el costo.

## 1. Modelo

Cada intervalo es $[s_i, f_i)$ con $s_i < f_i$ (no vacío). Dos intervalos **se solapan** si comparten algún punto, es decir, si
$$s_i < f_j \quad\text{y}\quad s_j < f_i.$$
Como son semiabiertos, $[0, 2)$ y $[2, 4)$ **no** se solapan: uno termina justo cuando el otro empieza. $E$ es el conjunto de los $n$ intervalos y $\mathcal I$ la familia de los subconjuntos que no tienen dos intervalos solapados.

## 2. (a) Sistema de independencia, pero no matroide

**(I1)** El conjunto vacío no tiene ningún par, así que ningún par se solapa: $\emptyset \in \mathcal I$.

**(I2) Herencia.** Si $B \in \mathcal I$ y $A \subseteq B$, todo par de $A$ es un par de $B$, y no se solapa. Entonces $A \in \mathcal I$.

**(I3) falla.** Tomemos los tres intervalos
$$x = [0, 4), \qquad y = [0, 2), \qquad z = [2, 4),$$
y $A = \{x\}$, $B = \{y, z\}$. Los dos son independientes ($y$ y $z$ no se solapan) y $|A| = 1 < 2 = |B|$. Pero $x$ se solapa con $y$ (comparten $[0, 2)$) y con $z$ (comparten $[2, 4)$), así que ni $A \cup \{y\}$ ni $A \cup \{z\}$ son independientes. Ningún elemento de $B \setminus A$ agranda a $A$: no es un matroide.

"No es un matroide" quiere decir "no siempre": hay instancias que sí lo son (si todos los intervalos se solapan entre sí, los independientes son los conjuntos de a lo sumo un intervalo, el matroide uniforme de rango 1). La frontera exacta es esta:

**Lema (cuándo sí).** La familia de intervalos que no se solapan es un matroide **si y solo si** no hay tres intervalos $I, J, K$ con $I$ y $J$ solapados, $J$ y $K$ solapados, e $I$ y $K$ disjuntos.

*Demostración.* Si hay tres así, $A = \{J\}$ y $B = \{I, K\}$ rompen (I3) exactamente como arriba. Si no hay, la relación "son el mismo intervalo o se solapan" es transitiva: si $I$ se solapa con $J$ y $J$ con $K$, entonces $I$ se solapa con $K$. Es una relación de equivalencia, cada clase es un grupo de intervalos que se solapan dos a dos, y entre clases distintas no hay solapamientos. Un conjunto es independiente si y solo si toma a lo sumo un intervalo de cada clase: es un **matroide de partición** con cupo 1 (capítulo 10, §4). $\square$

Es el mismo fenómeno que los emparejamientos del diamante en el capítulo 10, §2: un elemento que "bloquea" a dos que no se bloquean entre sí. La prueba compara el lema con el comprobador de axiomas del capítulo 10, §4, en 3 000 instancias al azar.

![El intercambio que falla](Ilustraciones/ejercicio-04-intercambio.png)

## 3. (b) Por qué el que termina primero no contradice el Teorema 2

El Teorema 2 del capítulo 10 dice: si un sistema de independencia no es matroide, **existe** una función de peso $w \ge 0$ para la que **el goloso del capítulo 10, §1** (ordenar por peso decreciente y agregar lo que siga siendo independiente) no da el óptimo. El ejercicio 6 del capítulo 9 afirma otra cosa, y no choca con él por dos razones.

1. **Habla de una sola función de peso.** Maximizar la cantidad de intervalos es usar $w \equiv 1$. El Teorema 2 no dice que el goloso falle con todos los pesos: dice que falla con **alguno**, y lo construye. Aquí, con el par $A = \{x\}$, $B = \{y, z\}$ de (a) y $a = |A| = 1$, los pesos del Teorema 2 son $w(x) = a + 2 = 3$ y $w(y) = w(z) = a + 1 = 2$. El goloso toma $x$ (peso 3), rechaza $y$ y $z$, y se queda en 3; el óptimo $\{y, z\}$ pesa 4.
2. **Es otro algoritmo.** Con $w \equiv 1$ todos los pesos empatan, y el goloso del capítulo 10 recorre los elementos en el orden del desempate. "El que termina primero" es ese goloso con un desempate muy particular, por $f_i$ creciente. El Teorema 1 del capítulo 10 garantiza optimalidad para **cualquier** peso y **cualquier** desempate; aquí la optimalidad depende del desempate. Con $w \equiv 1$ y el desempate "el más largo primero", el goloso toma $x = [0, 4)$ y se queda con un intervalo donde caben dos.

Las dos cosas son coherentes con la regla del capítulo 10, §12: sin matroide no hay un goloso para **todos** los pesos, pero puede haber un goloso para **algunos**, y entonces hace falta un intercambio propio, inventado para ese orden. Es el del ejercicio 6 del capítulo 9: la medida es, como en la caché del capítulo 9, el largo del prefijo en que un óptimo coincide con la solución golosa (o, si se quiere una que decrezca, cuántos intervalos del óptimo quedan fuera de ese prefijo), y el paso cambia el primer intervalo del óptimo que difiere por el que eligió el goloso, que termina antes y por lo tanto no choca con los que siguen.

## 4. (c) Con pesos, los dos golosos fallan

**El goloso por peso falla** en la instancia de (a) con pesos $w = (3, 2, 2)$ para $x, y, z$: toma $[0, 4)$ y obtiene 3, cuando $\{[0, 2), [2, 4)\}$ obtiene 4.

**El que termina primero falla** con dos intervalos: $[0, 2)$ con peso 1 y $[1, 3)$ con peso 10. Toma $[0, 2)$, que termina primero, descarta $[1, 3)$, que se solapa, y obtiene 1, cuando se podía obtener 10. La regla mira solo el final y nunca el peso: ninguna demostración por intercambio la salva, porque cambiar el primer intervalo del óptimo por el que termina antes puede bajar el peso.

## 5. (d) La programación dinámica

**Orden y notación.** Se ordenan los intervalos por fin: $f_1 \le f_2 \le \dots \le f_n$ (los empates en cualquier orden). Para cada $j$,
$$p(j) = \big|\{\, i : f_i \le s_j \,\}\big|,$$
el número de intervalos que terminan a más tardar cuando empieza $j$. Como los fines están ordenados, esos intervalos son exactamente $1, \dots, p(j)$, un **prefijo**; y $p(j) < j$, porque $f_i \ge f_j > s_j$ para todo $i \ge j$.

**Estado.** $\text{OPT}(j)$ es el mayor peso de un conjunto independiente contenido en los primeros $j$ intervalos, $\{1, \dots, j\}$. El resultado es $\text{OPT}(n)$.

**Recurrencia.**
$$\text{OPT}(0) = 0, \qquad \text{OPT}(j) = \max\big(\,\text{OPT}(j - 1),\ \ w_j + \text{OPT}(p(j))\,\big).$$

### El principio de optimalidad, como en el capítulo 11, §4

El capítulo 11 aisló primero un hecho estructural, el lema de la frontera, y después hizo la inducción con cota superior y alcanzabilidad. Aquí la frontera es el número $p(j)$.

**Lema (la frontera).** Sea $1 \le j \le n$.
(a) Todo intervalo $i$ con $p(j) < i < j$ se solapa con $j$.
(b) Todo intervalo $i \le p(j)$ es disjunto de $j$. En consecuencia, si $S' \subseteq \{1, \dots, p(j)\}$ es independiente, $S' \cup \{j\}$ también lo es.

*Demostración.* (a) Como $i > p(j)$, el intervalo $i$ no está en el prefijo: $f_i > s_j$. Y como $i < j$, $s_i < f_i \le f_j$. Las dos condiciones del solapamiento se cumplen. (b) Si $i \le p(j)$, entonces $f_i \le s_j$: $i$ termina antes de que $j$ empiece. Para $S'$: sus pares ya no se solapan, y ninguno de sus intervalos se solapa con $j$. $\square$

**Teorema.** Para todo $j$, el valor que calcula la recurrencia es el mayor peso de un independiente contenido en $\{1, \dots, j\}$.

*Demostración.* Por inducción en $j$. Para $j = 0$ el único conjunto es el vacío, de peso 0. Supongamos el enunciado para todo índice menor que $j$, en particular para $j - 1$ y para $p(j) < j$.

*Cota superior.* Sea $S$ un independiente óptimo dentro de $\{1, \dots, j\}$. O no contiene a $j$, o lo contiene.
- Si $j \notin S$, entonces $S \subseteq \{1, \dots, j - 1\}$ y, por hipótesis de inducción, $w(S) \le \text{OPT}(j - 1)$.
- Si $j \in S$, ningún otro elemento de $S$ se solapa con $j$, así que por el lema (a) ninguno está entre $p(j) + 1$ y $j - 1$: $S \setminus \{j\} \subseteq \{1, \dots, p(j)\}$, y es independiente por herencia. Por hipótesis de inducción pesa a lo sumo $\text{OPT}(p(j))$, y $w(S) \le w_j + \text{OPT}(p(j))$.

En los dos casos $w(S) \le \max\big(\text{OPT}(j-1),\ w_j + \text{OPT}(p(j))\big)$.

*Alcanzabilidad.* El primer término lo realiza un independiente óptimo de $\{1, \dots, j-1\}$, que también está dentro de $\{1, \dots, j\}$. El segundo, un independiente óptimo $S'$ de $\{1, \dots, p(j)\}$ más el intervalo $j$, que por el lema (b) es independiente y pesa $w_j + \text{OPT}(p(j))$. $\square$

El paso que es fácil saltarse está en la cota superior con $j \in S$: hay que saber que **todo** lo que sobrevive junto a $j$ cae en el prefijo $\{1, \dots, p(j)\}$, y eso lo da el lema (a), que usa el orden **por fin**. Ese es el paso que rompe el error plantado de la sección 6.

**El estado es la frontera.** En el sentido del capítulo 11, §1 y §11, $j$ es lo que la parte ya decidida le tiene que contar al resto: si $j$ entra, lo único que importa de lo anterior es que nada termine después de $s_j$, y eso es el prefijo $\{1, \dots, p(j)\}$. Un estado con menos información (por ejemplo, solo "el último intervalo tomado", sin orden) daría una recurrencia falsa; uno con más (qué intervalos se tomaron) sería exponencial.

**Reconstrucción.** Desde $j = n$: si $w_j + \text{OPT}(p(j)) \ge \text{OPT}(j - 1)$, se toma $j$ y se salta a $p(j)$; si no, se baja a $j - 1$. Cada paso baja $j$ en al menos 1.

**Costo.**

| paso | costo |
|---|---|
| ordenar por fin | $O(n \log n)$ |
| los $p(j)$, con búsqueda binaria de $s_j$ en los fines ordenados | $O(n \log n)$ |
| la tabla $\text{OPT}(0..n)$ | $O(n)$ |
| reconstrucción | $O(n)$ |
| **total** | $O(n \log n)$ tiempo, $O(n)$ memoria |

La prueba cuenta las comparaciones del orden y de las búsquedas binarias: dividido entre $n \lceil \log_2(n+1) \rceil$ da $1{,}96$, $1{,}97$ y $1{,}97$ para $n = 1\,000$, $4\,000$ y $16\,000$, constante como predice $\Theta(n \log n)$.

![La DP con los p(j)](Ilustraciones/ejercicio-04-dp.png)

## 6. El error plantado: ordenar por inicio

Una variante natural ordena los intervalos por **inicio** y escribe la misma recurrencia con $p(j)$ = el mayor $i < j$ con $f_i \le s_j$. Con tres intervalos ya falla: $[0, 10)$ con peso 5, $[2, 3)$ con peso 1 y $[5, 6)$ con peso 1. Ordenados por inicio, $p$ del tercero es el segundo, y $\text{OPT}(2) = 5$ viene de $[0, 10)$, que se solapa con $[5, 6)$: la variante responde $5 + 1 = 6$, un conjunto que no es independiente, cuando el óptimo es 5. Con dos intervalos no puede fallar.

| batería (2 000 instancias de hasta 9 intervalos) | fallos de la variante |
|---|---|
| todos los intervalos del mismo largo | 0 |
| largos al azar | 246 |

Con largos iguales, ordenar por inicio **es** ordenar por fin, y la variante coincide con la DP: una batería así no la ve nunca. La demostración lo anunciaba: el lema (a) usa $f_i \le f_j$ para $i < j$, y con el orden por inicio un intervalo largo con índice chico ($[0, 10)$) termina después que uno corto con índice grande, y "lo de antes del prefijo" deja de ser compatible con $j$.

## 7. Comprobación con código

`pruebas/prueba_ejercicio_04.py` (biblioteca estándar, 2 s):

| Comprobación | Resultado |
|---|---|
| (I1) y (I2) en 500 instancias | se cumplen |
| (a) $\{[0,4), [0,2), [2,4)\}$ | (I3) falla con $A = \{[0,4)\}$, $B = \{[0,2), [2,4)\}$ |
| Lema "matroide si y solo si no hay tres en camino" | coincide con el comprobador de axiomas en 3 000 instancias (1 874 eran matroides) |
| (b) el que termina primero, sin pesos | óptimo en 1 500 instancias contra fuerza bruta |
| (b) pesos del Teorema 2, $(3, 2, 2)$ | el goloso da 3, el óptimo 4 |
| (b) $w \equiv 1$ con dos desempates | por fin: 2 intervalos; el más largo primero: 1 |
| (c) goloso por peso / el que termina primero | 3 contra 4 / 1 contra 10 |
| (d) DP contra fuerza bruta | igual en 6 000 instancias, con empates y pesos 0 |
| (d) lema de la frontera | comprobado para cada $j$ de esas instancias |
| (d) comparaciones / $(n \lceil \log_2 (n+1) \rceil)$ | $1{,}96$; $1{,}97$; $1{,}97$ |
| error plantado | 0 fallos con largos iguales, 246 de 2 000 con largos al azar |

## 8. Resumen

| Pregunta | Respuesta |
|---|---|
| (a) | Vacío y herencia, inmediatos. (I3) falla con $A = \{[0,4)\}$, $B = \{[0,2), [2,4)\}$. Es matroide exactamente cuando el solapamiento es transitivo (y entonces es de partición). |
| (b) | El Teorema 2 dice que **algún** peso rompe al goloso por peso; el que termina primero resuelve **un** peso ($w \equiv 1$) con **un** desempate (por fin). Los pesos del Teorema 2, $(3, 2, 2)$, sí lo rompen. |
| (c) | Goloso por peso: $[0,4)$ con 3 contra $[0,2), [2,4)$ con 2 y 2. El que termina primero: $[0,2)$ con 1 contra $[1,3)$ con 10. |
| (d) | Estado $j$ (prefijo por fin); $\text{OPT}(j) = \max(\text{OPT}(j-1),\ w_j + \text{OPT}(p(j)))$; lema de la frontera + inducción con cota superior y alcanzabilidad; $O(n \log n)$ tiempo, $O(n)$ memoria. |
| La regla | El orden por fin es lo que hace de $\{1, \dots, p(j)\}$ un prefijo; ordenar por inicio pasa las baterías de largos iguales y falla en las de largos al azar. |
