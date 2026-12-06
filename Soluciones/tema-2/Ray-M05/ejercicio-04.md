# Ejercicio 4. Intervalos independientes

> **Enunciado.** [demostración] (capítulos 9, 10 y 11) Hay $n$ intervalos $[s_i, f_i)$, y llamamos independiente a un conjunto de intervalos que no se solapan dos a dos. (a) Demuestra que es un sistema de independencia y que no es un matroide. (b) El ejercicio 6 del capítulo 9 demuestra que tomar el que termina primero da la mayor cantidad de intervalos. ¿Por qué eso no contradice el Teorema 2 del capítulo 10? (c) Ahora cada intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso falla y otra donde falla el que termina primero. (d) Resuelve el caso con pesos con una programación dinámica: di el estado, la recurrencia, demuestra el principio de optimalidad para ese estado como en el capítulo 11, §4, y da el costo.

## Respuesta

- **(a)** Es un sistema de independencia, y no es un matroide: $A = \{[1,4)\}$ y $B = \{[0,2), [3,5)\}$ violan el intercambio.
- **(b)** El Teorema 2 dice que existen pesos para los que el goloso por peso falla, y no que ningún orden sirva para cada vector de pesos. Terminar primero es otro orden, y solo es óptimo con pesos todos iguales.
- **(c)** Por peso: $[1,4)$ con $w=3$, $[0,2)$ y $[3,5)$ con $w=2$. Terminar primero: $[0,2)$ con $w=1$ y $[1,3)$ con $w=10$.
- **(d)** Con los intervalos ordenados por final, $\mathrm{OPT}(i) = \max\{\mathrm{OPT}(i-1),\ w_i + \mathrm{OPT}(p(i))\}$. Cuesta $O(n \log n)$.

### Justificación

Dos intervalos se solapan si $s_i < f_j$ y $s_j < f_i$.

**(a)** El conjunto vacío es independiente. Si un conjunto no tiene solapes, tampoco los tiene ninguno de sus subconjuntos. Esas son las dos propiedades de un sistema de independencia. Para ver que no es un matroide, $A = \{[1,4)\}$ y $B = \{[0,2), [3,5)\}$ son independientes y $|A| < |B|$, pero $[0,2)$ y $[3,5)$ solapan con $[1,4)$, así que no hay elemento de $B \setminus A$ que se pueda agregar a $A$: falla el intercambio (I3).

**(b)** El Teorema 2 es de la forma "si falla (I3), existen pesos para los que el goloso, que ordena por peso, no es óptimo". Con $A$ y $B$ de (a), los pesos del teorema son $w([1,4)) = 3$ y $w = 2$ para los otros dos: el goloso toma $[1,4)$ y obtiene $3 < 4$. El ejercicio 6 trabaja con todos los pesos iguales a 1. Con pesos iguales, el goloso por peso puede desempatar como quiera, y el orden por final es un desempate que sí funciona. No hay contradicción porque ordenar por final no es el goloso por peso, y funciona solo para ese vector de pesos.

**(c)** *Goloso por peso.* Los intervalos $a = [1,4)$ con $w = 3$, $b = [0,2)$ con $w = 2$ y $c = [3,5)$ con $w = 2$. El goloso toma $a$ y descarta $b$ y $c$: peso $3$. El óptimo es $\{b, c\}$, con peso $4$.

*Terminar primero.* Los intervalos $x = [0,2)$ con $w = 1$ y $y = [1,3)$ con $w = 10$. Termina primero $x$, que solapa con $y$: el goloso saca peso $1$. El óptimo es $\{y\}$, con peso $10$.

**(d)** Ordenamos los intervalos por final, $f_1 \le \dots \le f_n$, y sea $p(i)$ el mayor $j < i$ con $f_j \le s_i$ (o $0$ si no hay).

*Estado.* $\mathrm{OPT}(i)$ es el peso máximo de un conjunto independiente dentro de los primeros $i$ intervalos.

*Recurrencia.* $\mathrm{OPT}(0) = 0$ y

$$
\mathrm{OPT}(i) = \max\{\mathrm{OPT}(i-1),\ w_i + \mathrm{OPT}(p(i))\}.
$$

*Principio de optimalidad* (por inducción sobre $i$, en dos partes). Sea $S$ un conjunto independiente de los primeros $i$.

- Si $i \notin S$, entonces $S$ está dentro de los primeros $i-1$, y su peso es a lo sumo $\mathrm{OPT}(i-1)$.
- Si $i \in S$, cualquier otro $j \in S$ cumple $j < i$, $f_j \le f_i$, y no solapa con $i$. Si fuera $f_j > s_i$, como $s_j < f_j \le f_i$ los dos solaparían. Así que $f_j \le s_i$, es decir, $j \le p(i)$ (los que terminan antes que $s_i$ forman un prefijo, porque están ordenados por final). Entonces $S \setminus \{i\}$ es independiente dentro de los primeros $p(i)$, y su peso es a lo sumo $\mathrm{OPT}(p(i))$.

Esto da la cota superior $\mathrm{OPT}(i) \le \max\{\cdot\}$. Para la inversa: un óptimo de los primeros $i-1$ es independiente en los primeros $i$; y un óptimo de los primeros $p(i)$ más $i$ es independiente, porque todos terminan en $s_i$ o antes. Entonces $\mathrm{OPT}(i)$ es igual al máximo.

*Costo.* Ordenar cuesta $O(n \log n)$. Cada $p(i)$ sale por búsqueda binaria sobre los finales, $O(\log n)$. La tabla se llena en $O(n)$. El total es $O(n \log n)$. El conjunto óptimo se recupera hacia atrás en $O(n)$.
