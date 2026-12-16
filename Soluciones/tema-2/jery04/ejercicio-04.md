# Ejercicio 4: Intervalos sin solapamiento, con y sin pesos

> **Enunciado:** Hay $n$ intervalos $[s_i, f_i)$ y llamamos independiente a un conjunto de intervalos que no se solapan dos a dos. (a) Demuestra que es un sistema de independencia y que no es un matroide. (b) Tomar el que termina primero da la mayor cantidad de intervalos. ¿Por qué eso no contradice el Teorema 2 del capítulo 10? (c) Ahora cada intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso falla y otra donde falla el que termina primero. (d) Resuelve el caso con pesos con programación dinámica: estado, recurrencia, principio de optimalidad y costo.


## 1. Enunciado preciso del problema

**Qué es la entrada.** $n$ intervalos semiabiertos $[s_i, f_i)$ con $s_i < f_i$ y, desde (c), pesos $w_i \ge 0$.

**Qué es la salida.** Un conjunto de intervalos disjuntos dos a dos de peso total máximo (en (b), de cardinal máximo).

**Precisión.** Como los intervalos son semiabiertos, $[0,1)$ y $[1,2)$ no se solapan.

## 2. Observación clave

Un intervalo largo puede chocar con dos cortos que entre sí no chocan. Esa sola configuración rompe el intercambio (I3) y también hace fallar al goloso por peso.

## 3. Procedimiento

### (a) Sistema de independencia, pero no matroide

(I1) El conjunto vacío no tiene pares que se solapen. (I2) Si $B$ es independiente y $A \subseteq B$, todo par de $A$ es un par de $B$, así que tampoco se solapa.

(I3) no se cumple en general. Tomo $x = [0,3)$, $y = [0,1)$, $z = [2,3)$, con $A = \{x\}$ y $B = \{y, z\}$. Los dos son independientes y $|A| < |B|$, pero $x$ se solapa con $y$ y con $z$, así que ningún elemento de $B \setminus A$ se puede agregar a $A$.

(Hay instancias particulares que sí son matroides, por ejemplo si todos los intervalos son disjuntos. Lo que falla es que lo sean siempre.)

### (b) Por qué no contradice el Teorema 2

El Teorema 2 dice que, si no hay matroide, **existe** una función de peso para la que el goloso **que ordena por peso** no es óptimo. El resultado sobre "el que termina primero" habla de otra cosa en los dos sentidos:

- resuelve una sola función de peso, $w \equiv 1$, no todas;
- usa otro algoritmo: ordena por tiempo de fin, que es información de la estructura y no del peso.

Con $w \equiv 1$ el goloso del capítulo 10 tendría todo empatado y podría tomar primero $[0,3)$. El que termina primero tiene éxito porque aprovecha la geometría de los intervalos, algo que el marco de matroides no usa.

### (c) Dos instancias con pesos

**Falla el goloso por peso.** Uso los pesos del Teorema 2 con $a = |A| = 1$: peso $a+2 = 3$ para $A$ y $a+1 = 2$ para $B \setminus A$.

| intervalo | peso |
|---|---|
| $[0,3)$ | 3 |
| $[0,1)$ | 2 |
| $[2,3)$ | 2 |

El goloso toma $[0,3)$ y rechaza los otros dos: obtiene 3, cuando el óptimo es 4.

**Falla el que termina primero.** Con $[0,1)$ de peso 1 y $[0,2)$ de peso 5, la regla toma $[0,1)$, descarta el otro y obtiene 1. El óptimo es 5.

### (d) Programación dinámica

Ordeno los intervalos de modo que $f_1 \le f_2 \le \dots \le f_n$ y defino

$$\pi(j) = \max\{\, i < j : f_i \le s_j \,\} \quad (\pi(j) = 0 \text{ si no existe}).$$

**Estado.** $\text{opt}(j)$ es el peso máximo de un conjunto independiente formado con los primeros $j$ intervalos.

**Recurrencia.**

$$\text{opt}(0) = 0, \qquad \text{opt}(j) = \max\bigl(\text{opt}(j-1),\; w_j + \text{opt}(\pi(j))\bigr).$$

**Lema (la frontera).** Para $i < j$, el intervalo $i$ es compatible con $j$ si y solo si $i \le \pi(j)$. En efecto, como $f_i \le f_j$ y $s_i < f_i$, el intervalo $i$ no puede estar a la derecha de $j$; es compatible exactamente cuando $f_i \le s_j$. Por el orden de los tiempos de fin, los índices que lo cumplen forman el prefijo $1, \dots, \pi(j)$.

**Demostración del principio de optimalidad**, por inducción sobre $j$. El caso $j = 0$ es inmediato.

*Cota superior.* Sea $S$ un conjunto independiente óptimo entre los primeros $j$. Contiene o no contiene a $j$.
- Si no lo contiene, está dentro de los primeros $j-1$ y $w(S) \le \text{opt}(j-1)$.
- Si lo contiene, $S \setminus \{j\}$ es independiente y, por el lema, está dentro de los primeros $\pi(j)$. Entonces $w(S) \le w_j + \text{opt}(\pi(j))$.

*Alcanzabilidad.* Un óptimo de los primeros $j-1$ es factible para $j$. Un óptimo de los primeros $\pi(j)$, unido a $\{j\}$, es independiente por el lema. Las dos opciones del máximo se logran. $\square$

**Reconstrucción.** Desde $j = n$: si $\text{opt}(j) = \text{opt}(j-1)$, paso a $j-1$; si no, incluyo $j$ y paso a $\pi(j)$.

**Costo.** Ordenar cuesta $O(n \log n)$. Cada $\pi(j)$ sale por búsqueda binaria en $O(\log n)$. Llenar la tabla y reconstruir cuesta $O(n)$. Total: $O(n \log n)$ en tiempo y $O(n)$ en memoria.

## Interpretación

El estado cabe en un solo índice porque, ordenados por fin, lo que queda compatible con $j$ es un prefijo. Es la idea del capítulo 11: el estado solo cuenta lo que el resto necesita saber. Para contar intervalos basta un goloso; al agregar pesos hace falta poder comparar "lo tomo" con "no lo tomo".
