# Pregunta 1: 

Da un certificado y un verificador polinomial para cada problema: clique ("¿tiene $G$ un clique de tamaño al menos $k$?"), ciclo hamiltoniano ("¿tiene $G$ un ciclo que pasa una vez por cada vértice?") y suma de subconjuntos ("dados enteros positivos $a_1, \dots, a_n$ y $T$, ¿hay un subconjunto que sume exactamente $T$?"). Para cada uno, acota el tamaño del certificado en bits en función del tamaño de la entrada, y el tiempo del verificador.

---

**Convenciones (capítulo 16, §3 y §4).** El tamaño $|x|$ de la entrada se mide en bits. Un grafo de $n$ vértices se da con su matriz de adyacencia, $n^2$ bits; con una lista de aristas el tamaño cambia de forma polinomial, y las cotas de abajo cambian a lo sumo en un polinomio. Los números van en binario: $a$ ocupa $\lceil \log_2 (a + 1) \rceil$ bits. Un problema está en NP si hay un verificador $V$ de tiempo polinomial y un polinomio $q$ tales que $x$ es una instancia "sí" si y solo si existe un certificado $y$ con $|y| \le q(|x|)$ que hace aceptar a $V(x, y)$. Hay que comprobar las dos direcciones: que toda instancia "sí" tiene un certificado corto y que ninguna instancia "no" tiene uno que el verificador acepte. Escribimos $L = \lceil \log_2 n \rceil$ para los bits de un número de vértice.

## Clique

**Certificado.** Una lista $S = (v_1, \dots, v_r)$ de vértices.

**Verificador.**

```
V((G, k), S):
    si r < k o r > n: rechazar
    marcar[0..n-1] ← falso
    para cada v en S:
        si v no está en 0..n-1 o marcar[v]: rechazar      (fuera de rango o repetido)
        marcar[v] ← verdadero
    para cada par i < j:
        si G no tiene la arista v_i v_j: rechazar
    aceptar
```

**Corrección.**

- *Si $G$ tiene un clique de tamaño $\ge k$*, tomamos $k$ de sus vértices (un subconjunto de un clique es un clique), o la lista vacía si $k \le 0$. Son distintos, están en rango y son adyacentes dos a dos: $V$ acepta.
- *Si $V$ acepta*, $S$ tiene $r \ge k$ vértices distintos, adyacentes dos a dos: es un clique de tamaño $\ge k$. Ningún certificado engaña a $V$ en una instancia "no".

**Tamaño.** Basta con $r = \max(k, 0) \le n$ vértices de $L$ bits: a lo sumo $nL = n \lceil \log_2 n \rceil$ bits, menos que $|x| \ge n^2$. (Si $k > n$ la instancia es "no" y no hace falta certificado.)

**Tiempo.** Leer la matriz cuesta $O(n^2)$, revisar repetidos $O(n)$ y los pares $O(r^2) = O(n^2)$: en total $O(n^2) = O(|x|)$.

## Ciclo hamiltoniano

**Certificado.** Un orden $(v_1, \dots, v_n)$ de los vértices.

**Verificador.** Rechaza si $n < 3$ (en un grafo simple no hay ciclos con menos de 3 vértices), si la lista no tiene exactamente $n$ elementos, o si alguno está fuera de rango o repetido (con el mismo arreglo de marcas). Después comprueba las aristas $v_i v_{i+1}$ para $i = 1, \dots, n-1$ y la arista $v_n v_1$, y acepta si están todas.

**Corrección.**

- *Si hay un ciclo hamiltoniano*, sus vértices en el orden en que el ciclo los recorre forman una lista de $n$ vértices distintos con aristas entre consecutivos y entre el último y el primero: $V$ acepta.
- *Si $V$ acepta*, la lista es una permutación de los $n$ vértices (son $n$, sin repetir y en rango), y las $n$ aristas comprobadas forman un ciclo que pasa exactamente una vez por cada vértice.

**Tamaño.** $n$ números de $L$ bits: $n \lceil \log_2 n \rceil$ bits, $O(\sqrt{|x|} \log |x|)$ con $|x| = n^2$.

**Tiempo.** $O(n^2)$ para leer la matriz, $O(n)$ para la permutación y $O(n)$ consultas a la matriz: $O(|x|)$.

## Suma de subconjuntos

**Certificado.** Un vector $x \in \{0, 1\}^n$: $x_i = 1$ si $a_i$ está en el subconjunto.

**Verificador.** Rechaza si $x$ no tiene $n$ componentes en $\{0, 1\}$. Si no, suma los $a_i$ con $x_i = 1$ y acepta si la suma es exactamente $T$.

**Corrección.** Los subconjuntos de $\{1, \dots, n\}$ y los vectores de $\{0,1\}^n$ se corresponden uno a uno, y $V$ acepta $x$ si y solo si el subconjunto de $x$ suma $T$. Entonces hay un certificado aceptado si y solo si hay un subconjunto que suma $T$.

**Tamaño.** $n$ bits. Cada $a_i \ge 1$ ocupa al menos un bit, así que $n \le |x|$: el certificado no es más largo que la entrada.

**Tiempo.** Las sumas parciales son a lo sumo $\sum_i a_i$, que tiene a lo sumo $|x|$ bits (sumar no alarga más que la suma de las longitudes). Cada una de las a lo sumo $n \le |x|$ sumas cuesta $O(|x|)$ operaciones de bit, y la comparación final otro $O(|x|)$: en total $O(|x|^2)$ operaciones de bit. Es polinomial en el número de **bits**, no en el valor de los números. Por eso el certificado es corto aunque los $a_i$ sean enormes, y por eso no es un problema que sean enormes. (En el modelo de palabras del capítulo, con sumas de costo 1, son $O(n)$ operaciones.)

## Resumen

| problema | certificado | bits del certificado | tiempo del verificador |
|---|---|---|---|
| clique | $k$ vértices | $\le n \lceil \log_2 n \rceil \le |x|$ | $O(n^2) = O(|x|)$ |
| ciclo hamiltoniano | permutación de los $n$ vértices | $n \lceil \log_2 n \rceil \le |x|$ | $O(n^2) = O(|x|)$ |
| suma de subconjuntos | vector $x \in \{0,1\}^n$ | $n \le |x|$ | $O(|x|^2)$ operaciones de bit |

Los tres certificados son más cortos que la entrada, y los tres verificadores son polinomiales, así que los tres problemas están en NP.

**Comprobación.** En 1 500 instancias al azar de cada problema (grafos de hasta 7 vértices, hasta 10 números de hasta 30), el script recorre todos los certificados de la forma propuesta y comprueba que alguno es aceptado si y solo si la fuerza bruta dice "sí": 0 diferencias en los tres. También le da a cada verificador certificados mal formados (vértices repetidos o fuera de rango, componentes que no son 0 o 1, vectores del largo equivocado), y no acepta ninguno. En instancias de hasta unos 25 600 bits, el certificado más largo, medido en relación con la entrada, es 0.222 $|x|$ (clique), 0.600 $|x|$ (ciclo) y 0.139 $|x|$ (suma), y los pasos contados del verificador son a lo sumo 1.049, 1.400 y 0.987 veces $|x|$.

**Conclusión.** Clique se certifica con $k$ vértices, $n \lceil \log_2 n \rceil$ bits a lo sumo; ciclo hamiltoniano con el orden de los $n$ vértices, $n \lceil \log_2 n \rceil$ bits; suma de subconjuntos con un vector de $n$ bits. Los tres verificadores revisan que el certificado esté bien formado (sin repetidos, en rango, del largo justo) y lo comprueban en $O(|x|)$, $O(|x|)$ y $O(|x|^2)$ operaciones de bit. Los tres problemas están en NP.

## Código

`extra 01/generate.py` implementa los tres verificadores, contando sus pasos, y la fuerza bruta de cada problema. La salida está en `salida.txt`. La comprobación experimental respalda las demostraciones, pero no las sustituye.

**`fig1_tamanos.png` (tamaño y tiempo).** A la izquierda, los bits del certificado contra $|x|$ para los tres problemas, debajo de la diagonal $|x|$. A la derecha, los pasos del verificador contra $|x|$, junto a $|x|$ y a la cota $|x|^2$.

**`fig2_tres_certificados.png` (los certificados).** Un certificado de cada problema: el clique $\{0, 1, 2, 3\}$ con $k = 4$ en un grafo de 6 vértices, el ciclo $(0, 3, 2, 1, 4, 5)$, y el vector $001010$ que elige $4 + 5 = 9$ entre $(3, 34, 4, 12, 5, 2)$.
