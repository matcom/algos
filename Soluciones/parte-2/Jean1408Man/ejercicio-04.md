# Ejercicio 4: intervalos, golosos y programación dinámica

## Enunciado

**[demostración]** (capítulos 9, 10 y 11) Hay $n$ intervalos $[s_i, f_i)$, y llamamos
independiente a un conjunto de intervalos que no se solapan dos a dos. (a) Demuestra
que es un sistema de independencia y que no es un matroide. (b) El ejercicio 6 del
capítulo 9 demuestra que tomar el que termina primero da la mayor cantidad de
intervalos. ¿Por qué eso no contradice el Teorema 2 del capítulo 10? (c) Ahora cada
intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso
falla y otra donde falla el que termina primero. (d) Resuelve el caso con pesos con
una programación dinámica: di el estado, la recurrencia, demuestra el principio de
optimalidad para ese estado como en el capítulo 11, §4, y da el costo.

## Respuesta corta

- **(a)** "No solaparse dos a dos" es una condición sobre pares, así que se hereda a los
  subconjuntos: es un sistema de independencia. No es un matroide: con
  $A = \{[0, 2)\}$ y $B = \{[0, 1), [1, 2)\}$, los dos intervalos de $B$ se solapan con el de
  $A$, y (I3) falla. Es el contraejemplo más chico: con uno o dos intervalos el sistema
  siempre es un matroide.
- **(b)** El Teorema 2 dice que **existe** una función de peso que hace fallar al goloso.
  Contar intervalos es **una** función de peso, $w \equiv 1$, y además "termina primero" es
  el goloso con un **desempate** particular. El teorema no dice nada de ese peso ni de ese
  orden. De hecho, con $w \equiv 1$ y otro desempate (el que empieza primero) el goloso sí
  falla. Lo que un matroide da de más es que el goloso acierta con **todo** peso y **todo**
  desempate.
- **(c)** El goloso por peso falla en $[0, 1), [0, 2), [1, 2)$ con pesos $2, 4, 3$: toma
  $[0, 2)$ (4) y el óptimo es 5. "Termina primero" falla en $[0, 1), [0, 2)$ con pesos 1 y 2.
  Las dos instancias son mínimas, por búsqueda exhaustiva.
- **(d)** Se ordenan por fin. El estado es $\text{OPT}(j)$, el mejor peso usando solo los $j$
  primeros, y
  $$\text{OPT}(j) = \max\big(\text{OPT}(j-1),\; w_j + \text{OPT}(p(j))\big),$$
  donde $p(j)$ es el último intervalo que termina a más tardar donde empieza $j$. El costo es
  $O(n \log n)$: ordenar y $n$ búsquedas binarias; la tabla es $O(n)$.

## Modelo

- **Elementos:** $E = \{1, \dots, n\}$, el intervalo $i$ es $[s_i, f_i)$ con $s_i < f_i$.
- **Solaparse:** $[s_i, f_i)$ y $[s_j, f_j)$ se solapan si y solo si $s_i < f_j$ y $s_j < f_i$.
  Como son semiabiertos, dos intervalos que **se tocan**, como $[0, 1)$ y $[1, 2)$, no se
  solapan.
- **Independientes:** $\mathcal I$ = los conjuntos de intervalos que no se solapan dos a dos.
- **El goloso por peso** es el de los matroides: recorre los intervalos de mayor a menor peso
  y agrega cada uno si no se solapa con los que ya tomó. Cuando hay pesos iguales, el orden
  entre ellos es el **desempate**.

Todo está en [`codigo/ej04_intervalos.py`](codigo/ej04_intervalos.py).

## (a) Sistema de independencia, pero no matroide

> **Proposición.** $(E, \mathcal I)$ es un sistema de independencia.

*Demostración.* **(I1)** El conjunto vacío no tiene pares, así que no tiene pares que se
solapen. **(I2)** Si $B \in \mathcal I$ y $A \subseteq B$, todo par de $A$ es un par de $B$, y en $B$
ningún par se solapa. $\square$

> **Proposición.** $(E, \mathcal I)$ no es, en general, un matroide.

*Demostración.* Sean $[0, 1)$, $[0, 2)$ y $[1, 2)$, con $A = \{[0, 2)\}$ y
$B = \{[0, 1), [1, 2)\}$. Los dos son independientes: $A$ tiene un solo intervalo, y los de $B$
solo se tocan en 1. Además $|A| = 1 < 2 = |B|$. Pero $[0, 1)$ y $[1, 2)$ se solapan los dos con
$[0, 2)$, así que ningún $e \in B \setminus A$ cumple $A \cup \{e\} \in \mathcal I$. Falla (I3). $\square$

**Es el contraejemplo más chico.** Con un intervalo, todos los subconjuntos son
independientes. Con dos, o no se solapan (todos los subconjuntos son independientes) o se
solapan (los independientes son $\emptyset$ y los dos unitarios). En los dos casos (I3) vale:
si $|A| < |B|$, o $A = \emptyset$ y cualquier elemento de $B$ sirve, o $B$ tiene los dos elementos,
y entonces son disjuntos y el que falta en $A$ sirve. El script lo confirma: recorre todas las
instancias con extremos en $\{0, \dots, 5\}$ y uno o dos intervalos, y la búsqueda exhaustiva
del primer sistema que falla (I3) encuentra justo estos tres intervalos.

**Lo que dice el Teorema 2 en esta instancia.** Con $a = |A| = 1$, los pesos son $a + 2 = 3$
para $[0, 2)$, $a + 1 = 2$ para los de $B$ y 0 para el resto. El goloso toma primero $[0, 2)$ y
después rechaza los otros dos: pesa 3, y $B$ pesa 4.

![Tres paneles de intervalos sobre una recta. Arriba, el intervalo de 0 a 2 en naranja contra los de 0 a 1 y de 1 a 2 en azul. En el medio, de 0 a 3 en rojo contra los de 1 a 2 y de 2 a 3 en verde. Abajo, de 0 a 1 con peso 1 en rojo contra el de 0 a 2 con peso 2 en verde.](codigo/figuras/ej04_contraejemplos.svg)

## (b) Por qué "termina primero" no contradice el Teorema 2

El ejercicio 6 del capítulo 9 demuestra que tomar el que termina primero da la mayor
**cantidad** de intervalos. El Teorema 2 dice que como el sistema no es un matroide, hay
pesos que hacen fallar al goloso. No se contradicen, por dos razones.

**1. El Teorema 2 es existencial.** Dice que **existe** un $w \ge 0$ para el que el goloso
falla. Contar intervalos es maximizar con un peso concreto, $w \equiv 1$. El teorema no dice
nada sobre ese $w$, y los pesos que construye no son constantes: en la instancia de (a) son
$2, 3, 2$.

**2. "Termina primero" es el goloso con un desempate elegido.** Con $w \equiv 1$ todos los
pesos son iguales, y el goloso por peso recorre los intervalos en el orden del
desempate. "Termina primero" es exactamente el goloso con $w \equiv 1$ y desempate por fin
creciente. Con otro desempate falla: en $[0, 3), [1, 2), [2, 3)$, recorrer por inicio toma
$[0, 3)$ y se queda con un intervalo, y el óptimo tiene dos.

El panel del medio de la figura muestra ese caso.

Entonces la diferencia entre un matroide y este sistema es de cuantificadores:

| | Pesos | Desempate | ¿El goloso acierta? |
|:---|:---|:---|:---|
| Matroide (Teorema 1) | todos | todos | sí, siempre |
| No matroide (Teorema 2) | alguno | el que sea | no, para ese peso |
| Intervalos, "termina primero" | solo $w \equiv 1$ | solo por fin | sí |

La razón de fondo es que en un matroide todas las bases tienen el mismo tamaño
(ejercicio 3 del capítulo 10), y entonces con $w \equiv 1$ el goloso acierta con cualquier
orden: toda base es óptima. Aquí no: $\{[0, 3)\}$ y $\{[1, 2), [2, 3)\}$ son los dos
independientes maximales, de tamaños 1 y 2. Que el goloso acierte depende del orden, y
"termina primero" es el orden que el argumento de intercambio del capítulo 9 justifica.
Es una propiedad de esta regla y de este peso, no del sistema.

## (c) Con pesos, los dos golosos fallan

**El goloso por peso.** Con $[0, 1)$, $[0, 2)$, $[1, 2)$ y pesos $2, 4, 3$, toma primero $[0, 2)$,
que pesa 4, y rechaza los otros dos. El óptimo es $\{[0, 1), [1, 2)\}$, que pesa $2 + 3 = 5$. Es la
misma estructura de (a), con pesos distintos entre sí. Con tres intervalos y pesos distintos
en $\{1, 2, 3\}$ no se puede, porque $3 \ge 1 + 2$; por eso la búsqueda usa pesos distintos en
$\{1, \dots, 4\}$, y tres intervalos es el mínimo. Con dos, el goloso siempre acierta: si se
solapan toma el más pesado, y si no, toma los dos.

**"Termina primero".** Con $[0, 1)$ de peso 1 y $[0, 2)$ de peso 2, toma $[0, 1)$, que termina
antes, y descarta $[0, 2)$: pesa 1, y el óptimo es 2. La regla mira los fines y no los pesos, y
dos intervalos que se solapan bastan para hacerla fallar.

## (d) La programación dinámica

Numeramos los intervalos por fin creciente, $f_1 \le f_2 \le \dots \le f_n$ (los empates en
cualquier orden), y definimos

$$p(j) = \max\{\, i < j : f_i \le s_j \,\}, \qquad \text{con } p(j) = 0 \text{ si no hay ninguno.}$$

Como los fines están ordenados, los $i < j$ con $f_i \le s_j$ son un **prefijo**: si $f_i \le s_j$ e
$i' < i$, entonces $f_{i'} \le f_i \le s_j$. Así que $\{i < j : f_i \le s_j\} = \{1, \dots, p(j)\}$, y $p(j)$
se calcula con una búsqueda binaria sobre los fines.

- **Estado:** $\text{OPT}(j)$ = el mayor peso de un independiente contenido en $\{1, \dots, j\}$.
- **Recurrencia:** $\text{OPT}(0) = 0$ y, para $j \ge 1$,
  $$\text{OPT}(j) = \max\big(\text{OPT}(j-1),\; w_j + \text{OPT}(p(j))\big).$$
- **Respuesta:** $\text{OPT}(n)$. El conjunto se reconstruye hacia atrás: si
  $w_j + \text{OPT}(p(j)) \ge \text{OPT}(j-1)$, se toma $j$ y se salta a $p(j)$; si no, se pasa a $j - 1$.

### El principio de optimalidad

Como en el capítulo 11, la recurrencia se apoya en un hecho sobre la estructura.

> **Lema (la frontera).** Sea $j \ge 1$. (a) Si $S \subseteq \{1, \dots, j\}$ es independiente y $j \in S$, entonces $S \setminus \{j\} \subseteq \{1, \dots, p(j)\}$. (b) Si $S' \subseteq \{1, \dots, p(j)\}$ es independiente, $S' \cup \{j\}$ también lo es.

*Demostración.* (a) Sea $i \in S$, $i \ne j$. Entonces $i < j$, así que $f_i \le f_j$, y $i$ no se solapa con
$j$: o $f_i \le s_j$, o $f_j \le s_i$. El segundo caso es imposible, porque daría
$f_j \le s_i < f_i \le f_j$. Así que $f_i \le s_j$, e $i \le p(j)$ por la propiedad del prefijo.

(b) Todo $i \le p(j)$ cumple $f_i \le s_j$, así que no se solapa con $j$. Los pares dentro de $S'$ no
se solapan porque $S'$ es independiente. $\square$

El intervalo $p(j)$ es la **frontera**: todo lo que es compatible con $j$ y está antes que $j$ en
el orden por fin queda a la izquierda de ella, y todo lo que está a su izquierda es compatible.

> **Teorema.** Para todo $j$, el valor $\text{OPT}(j)$ que calcula la recurrencia es el mayor peso de un independiente contenido en $\{1, \dots, j\}$.

*Demostración.* Por inducción sobre $j$. Con $j = 0$ el único conjunto es el vacío, que pesa 0.
Supongamos el enunciado para todo índice menor que $j$, y sea $\text{M}(j)$ el verdadero
óptimo sobre $\{1, \dots, j\}$.

*Cota superior.* Sea $S$ un independiente óptimo de $\{1, \dots, j\}$.

- Si $j \notin S$, entonces $S \subseteq \{1, \dots, j - 1\}$, y por hipótesis de inducción
  $w(S) \le \text{OPT}(j - 1)$.
- Si $j \in S$, por el lema (a), $S \setminus \{j\}$ es un independiente de $\{1, \dots, p(j)\}$, y como
  $p(j) < j$, por hipótesis de inducción pesa a lo sumo $\text{OPT}(p(j))$. Entonces
  $w(S) \le w_j + \text{OPT}(p(j))$.

En los dos casos $\text{M}(j) = w(S) \le \max(\text{OPT}(j-1), w_j + \text{OPT}(p(j))) = \text{OPT}(j)$.

*Alcanzabilidad.* Si el máximo es $\text{OPT}(j - 1)$, el conjunto que lo realiza, por
hipótesis de inducción, está en $\{1, \dots, j - 1\} \subseteq \{1, \dots, j\}$. Si es
$w_j + \text{OPT}(p(j))$, se toma el conjunto $S'$ que realiza $\text{OPT}(p(j))$ y se le agrega $j$:
por el lema (b) es independiente, y pesa $w_j + \text{OPT}(p(j))$. Entonces
$\text{OPT}(j) \le \text{M}(j)$. $\square$

El paso que más se olvida es el lema (a): que **todos** los compatibles con $j$ anteriores a $j$
estén en el prefijo $\{1, \dots, p(j)\}$. Es lo que permite resumir "lo que queda disponible si
tomo $j$" con un solo número. Depende de haber ordenado por **fin**: si se ordena por
inicio, un intervalo largo anterior a $j$ puede terminar después de $j$, y los compatibles ya
no forman un prefijo.

![Seis intervalos ordenados por fin sobre una recta de 0 a 11, con su peso, su p(j) y el cálculo de OPT(j) a la derecha. Los intervalos 1, 4 y 6, en naranja, forman la solución de peso 10.](codigo/figuras/ej04_dp.svg)

### El costo

- Ordenar por fin: $O(n \log n)$ comparaciones.
- Cada $p(j)$ es una búsqueda binaria sobre $f_1, \dots, f_{j-1}$: $O(\log n)$, y $O(n \log n)$ en
  total.
- La tabla tiene $n + 1$ entradas y cada una cuesta $O(1)$: $O(n)$. La reconstrucción también.
- Memoria: $O(n)$.

En total, $O(n \log n)$ tiempo y $O(n)$ memoria. Si los intervalos llegan ya ordenados por fin y
por inicio, los $p(j)$ salen con dos punteros en $O(n)$, y todo el algoritmo es $O(n)$. La tabla
siguiente cuenta las comparaciones de las búsquedas binarias más los pasos de la tabla (sin
el ordenamiento), con extremos reales al azar:

| $n$ | comparaciones | por $n \log_2 n$ |
|---:|---:|---:|
| $10^3$ | 9 978 | 0,998 |
| $10^4$ | 133 618 | 0,954 |
| $10^5$ | 1 668 930 | 0,982 |
| $10^6$ | 19 951 426 | 0,998 |

## El error plantado: el borde del intervalo

La versión con error calcula $p(j)$ con $f_i < s_j$ estricto, en lugar de $f_i \le s_j$. Parece
inofensivo, pero los intervalos son **semiabiertos**: $[0, 1)$ y $[1, 2)$ no se solapan, y la
versión con error los trata como si se solaparan. Con esos dos intervalos y pesos 1 y 1,
devuelve 1, y el óptimo es 2.

La desigualdad estricta rompe el lema (a): el conjunto
$\{i < j : f_i < s_j\}$ sigue siendo un prefijo, pero ya no contiene a todos los compatibles con
$j$ (deja fuera a los que terminan justo en $s_j$), así que falla la cota superior del caso
$j \in S$. El lema (b) sigue valiendo: lo que se rompe es que la tabla ya no ve todas las opciones.

Este error solo se ve si hay intervalos que se tocan. Con extremos enteros chicos pasa
seguido, y la versión con error falla en 910 de 2000 instancias. Con extremos reales al azar
dos intervalos casi nunca se tocan, y falla en 0 de 2000. Un banco de pruebas solo con
números reales al azar no lo encuentra nunca.

## Casos de prueba

[`codigo/ej04_intervalos.py`](codigo/ej04_intervalos.py) comprueba con `assert`, sobre 3000
instancias al azar de hasta 10 intervalos con extremos enteros (para que haya bordes que se
toquen):

1. **(I1) e (I2)** para la familia de independientes, calculada por fuerza bruta.
2. **La DP** contra la fuerza bruta sobre todos los subconjuntos, y que el conjunto
   reconstruido sea independiente y pese lo que dice la tabla.
3. **"Termina primero"** da la mayor cantidad, contra la fuerza bruta con $w \equiv 1$.
4. **El Teorema 2:** en cada instancia que no es un matroide, toma el par $A, B$ que rompe (I3),
   construye los pesos $a + 2$, $a + 1$, 0, y comprueba que el goloso por peso falla.

Además busca exhaustivamente los contraejemplos mínimos de (a), (b), (c) y del error
plantado. Salida del script:

```
pruebas: todas pasan (3000 instancias contra fuerza bruta)

(a) menor sistema que no es matroide (búsqueda exhaustiva, extremos 0..4):
    I = [0, 1), [0, 2), [1, 2)
    A = [1], B = [0, 2]: ningún elemento de B se puede agregar a A
    con 1 o 2 intervalos (extremos 0..5) todos los sistemas son matroides
    pesos del Teorema 2: [2, 3, 2]; goloso [1] pesa 3, óptimo 4

(b) pesos todos 1: el goloso de los matroides depende del desempate
    I = [0, 3), [1, 2), [2, 3): termina primero toma 2, empieza primero toma 1, óptimo 2
    termina primero no óptimo en 0 instancias de todas las de hasta 5 intervalos con extremos 0..5

(c) goloso por peso: menor instancia que falla (pesos distintos en 1..4): I = [0, 1), [0, 2), [1, 2), w = [2, 4, 3]
    toma [1] con peso 4; óptimo 5
(c) termina primero: menor instancia que falla (pesos distintos en 1..4): I = [0, 1), [0, 2), w = [1, 2]
    toma [0] con peso 1; óptimo 2

(d) ejemplo: I = [0, 3), [1, 5), [4, 6), [3, 8), [6, 9), [8, 11), w = [2, 4, 4, 7, 2, 1]
      j  intervalo   w  p(j)  OPT(j)
      1     [0, 3)   2     0       2
      2     [1, 5)   4     0       4
      3     [4, 6)   4     1       6
      4     [3, 8)   7     1       9
      5     [6, 9)   2     3       9
      6    [8, 11)   1     4      10
    óptimo 10, intervalos [1, 4, 6] (numerados por fin)

error plantado (p(j) con f_i < s_j):
    menor instancia: I = [0, 1), [1, 2), w = [1, 1]: da 1, óptimo 2
    extremos enteros 0..8: falla en 910 de 2000
    extremos reales al azar: falla en 0 de 2000

       n  comparaciones  comp / (n log2 n)  segundos
    1000           9978              0.998      0.00
   10000         133618              0.954      0.04
  100000        1668930              0.982      0.57
 1000000       19951426              0.998      9.31
```

Los índices de (a) y (c) se cuentan desde 0 en el orden de la lista: `[1]` es $[0, 2)$. Los
segundos dependen de la máquina; las comparaciones no.

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej04_intervalos.py
python3 codigo/ej04_figuras.py
```

## Conclusión

| Inciso | Respuesta |
|:---|:---|
| (a) | sistema de independencia porque la condición es sobre pares; no matroide con $[0, 1), [0, 2), [1, 2)$ |
| (b) | el Teorema 2 da **algún** peso que falla; "termina primero" es **un** peso ($w \equiv 1$) con **un** desempate |
| (c) | por peso: $[0, 1), [0, 2), [1, 2)$ con pesos $2, 4, 3$; por fin: $[0, 1), [0, 2)$ con pesos $1, 2$ |
| (d) | $\text{OPT}(j) = \max(\text{OPT}(j-1), w_j + \text{OPT}(p(j)))$ con orden por fin; $O(n \log n)$ |

Los intervalos son el ejemplo típico de un problema donde un goloso funciona para una
pregunta (la cantidad) y deja de funcionar en cuanto aparecen pesos. Como el sistema no es
un matroide, el Teorema 2 garantiza que ningún orden por peso sirve para todos los pesos.
La programación dinámica no necesita (I3): solo usa que, ordenando por fin, lo compatible
con $j$ es un prefijo.
