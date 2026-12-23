# Ejercicio 14 — Un problema nuevo, el ciclo completo: la moneda falsa

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★★ · usa las conferencias 2 a 5*

## Enunciado

(Leído de la imagen de la página 5 del PDF, para no equivocar nada.)

> Escoge un problema que no hayamos visto, recorre el ciclo completo de la conferencia 2 sobre él y consigue que el algoritmo y la cota mínima coincidan. Es el formato de la pregunta larga del examen final. (C2 a C5)

## Respuesta

El problema que elijo es **la moneda falsa**: hay $n$ monedas iguales salvo una falsa, que pesa menos; con una balanza de dos platos hay que decir cuál es, con el menor número de pesadas.

| pregunta de la conferencia 2 | respuesta |
|---|---|
| 1. ¿Cuál es el problema? | $n$ monedas, una falsa más liviana, una balanza que compara dos platos del mismo tamaño. Costo = número de pesadas (sección 1) |
| 2. ¿Qué algoritmo lo resuelve? | Pesar $\lceil m/3\rceil$ contra $\lceil m/3\rceil$ entre las $m$ candidatas y quedarse con el tercio donde está la falsa (sección 2) |
| 3. ¿Es correcto? | Invariante "la falsa está entre las candidatas" + potencial $m \to \lceil m/3\rceil$ (sección 3) |
| 4. ¿Cuánto cuesta? | **exactamente $\lceil\log_3 n\rceil$ pesadas** en el peor caso, y $O(n)$ monedas colocadas en total (sección 4) |
| 5. ¿Se puede hacer mejor? | **No**: todo algoritmo necesita al menos $\lceil\log_3 n\rceil$ pesadas, por información y por un adversario (sección 5) |

**El algoritmo y la cota coinciden exactamente** (no solo en el orden de crecimiento): $\lceil\log_3 n\rceil$, con la constante incluida. Eso se demuestra en las secciones 4 y 5 y se verifica por tres caminos independientes en la sección 6 (el algoritmo en todas las posiciones de la falsa hasta $n=300$; el mínimo exacto sobre *todas* las estrategias por programación dinámica hasta $n=250$; y una búsqueda sin simetrías hasta $n=10$).

La cota también se lee al revés (sección 8): con $r$ pesadas se identifican **exactamente $3^r$ posiciones**, y un algoritmo que promete una pesada menos que la cota tiene que equivocarse en al menos $n-3^r$ de ellas, aunque casi nunca lo vean las pruebas al azar.

---

## 0. Por qué este problema

Busqué un problema con cuatro propiedades:

1. **No lo hemos visto.** Ninguna conferencia usa una balanza; es un modelo de cómputo nuevo.
2. **La cota exacta se demuestra entera con papel y lápiz.** No hay que citar ningún teorema grande (como el de Ben-Or de la conferencia 2): la técnica es la de la conferencia 5, el árbol de decisión, con la base cambiada de 2 a 3.
3. **Algoritmo y cota coinciden *exactamente***, no solo salvo constantes. Eso permite verificar cada afirmación con enteros, sin fórmulas aproximadas.
4. **El modelo tiene un detalle instructivo** (conferencia 2, sección 10): la cota depende de cuántas respuestas tiene cada pregunta, y se puede ver cómo cambia.

Además, es un problema donde la solución ingenua (partir en mitades) es *casi* óptima y se equivoca por un factor constante: $\lceil\log_2 n\rceil$ contra $\lceil\log_3 n\rceil$, alrededor de un $58\,\%$ más pesadas (el cociente $\log_2 3\approx1{,}58$). Es justo el tipo de situación donde la quinta pregunta del ciclo importa.

---

## 1. ¿Cuál es el problema?

**Moneda falsa.** Hay $n\ge1$ monedas numeradas $0,\dots,n-1$. Exactamente una es falsa y pesa menos que las demás, que pesan todas lo mismo. Se dispone de una balanza de dos platos, sin pesas ni medidas: solo compara. Una *pesada* elige dos conjuntos disjuntos de monedas, uno en cada plato, y la balanza responde $<$ (el plato izquierdo pesa menos), $>$ (el derecho pesa menos) o $=$ (pesan igual). Hay que devolver el número de la moneda falsa.

**Modelo de cómputo y costo.** Como en la conferencia 5, donde un algoritmo solo accede a los datos preguntando $a_i<a_j$, aquí solo se accede a las monedas pesándolas. **El costo es el número de pesadas**, en el peor caso sobre las $n$ posiciones posibles de la falsa.

**Precisiones** (la conferencia 2 pide dar las que "casi nunca se dan"):

- **La promesa.** Hay *exactamente una* falsa y *más liviana*. Si no se sabe si es más liviana o más pesada, o si puede haber dos, es otro problema, con otra cota y otro algoritmo. Este documento trata solo el de arriba.
- **Los platos tienen el mismo número de monedas.** Si no, el resultado dependería de cuánto menos pesa la falsa (que no se conoce): $5$ monedas buenas contra $3$ buenas y una falsa siempre irían para el lado de las $5$. Es la formulación estándar del problema, y la implementación la exige (`TestBalanza`).
- **Una moneda no puede estar en los dos platos.**
- **Casos raros:** con $n=1$ no hace falta pesar (cero pesadas); con $n=2$ una pesada, $1$ contra $1$.
- **No hay pesas.** Si hubiera una balanza que mide el peso, el problema cambia por completo.

---

## 2. ¿Qué algoritmo lo resuelve?

### Cómo se le ocurre a uno

*La fuerza bruta* (conferencia 2, sección 4): comparar las monedas de a pares, $1$ contra $2$, $3$ contra $4$, y así. Si un par se desbalancea, ya está; si no, seguir. Son hasta $\lfloor n/2\rfloor$ pesadas. Es correcta, pero lineal.

*Dividir y vencer en mitades.* Poner la mitad de las monedas en cada plato: el plato más liviano contiene la falsa, y se repite con esa mitad. Son $\lceil\log_2 n\rceil$ pesadas, mucho mejor. Pero algo huele mal: **la balanza tiene tres respuestas y este algoritmo solo usa dos**. Con un número par de monedas, el resultado "iguales" no puede ocurrir nunca.

La mejora es usar la tercera respuesta: **dejar una parte afuera**. Si los platos se desbalancean, la falsa está en el plato más liviano; si quedan iguales, está en la parte que quedó afuera. Con tres partes del mismo tamaño, *cada pesada divide el problema en tres*.

### El algoritmo

Con $m$ candidatas, sea $a=\lceil m/3\rceil$. Se pesan $a$ candidatas contra otras $a$; las $m-2a$ restantes quedan afuera. Se sigue con el conjunto que corresponde a la respuesta. Se para cuando queda una sola candidata.

```python
def buscar_falsa(balanza):
    C = list(range(balanza.n))                  # candidatas
    while len(C) > 1:
        a = -(-len(C) // 3)                     # ⌈|C|/3⌉
        izq, der, afuera = C[:a], C[a:2 * a], C[2 * a:]
        r = balanza.pesar(izq, der)
        C = izq if r < 0 else der if r > 0 else afuera
    return C[0]
```

La figura 1 muestra una ejecución con $n=12$ y la falsa en la moneda $7$: tres pesadas ($4$ contra $4$, $2$ contra $2$, $1$ contra $1$).

![Traza del algoritmo con 12 monedas](ej14_fig1_traza.png)

*Figura 1. Cada fila es una pesada. Azul = candidatas, gris = ya se sabe que son buenas, naranja y verde = platos izquierdo y derecho. En cada paso la falsa queda en el plato más liviano.*

Observaciones que se usan después:

- Las candidatas son siempre un **intervalo** de índices, así que la implementación necesita solo $O(1)$ de memoria para llevarlas.
- Con $m=2$: $a=1$, un plato con cada moneda y nada afuera. Con $m=4$: $a=2$, $2$ contra $2$, nada afuera. Esas pesadas nunca dan "iguales" si se cumple la promesa. Si la balanza respondiera "iguales" y no hubiera nada afuera, la promesa no se cumple, y la implementación lo avisa en vez de inventar una respuesta.

---

## 3. ¿Es correcto?

Una especificación (conferencia 3): **precondición**, hay exactamente una falsa y es más liviana; **postcondición**, devuelve su número. La correctitud total son dos demostraciones separadas.

### Lema de los tercios

Para $m\ge2$ y $a=\lceil m/3\rceil$:

1. $2a\le m$ (cabe: los dos platos usan solo candidatas).
2. $0\le m-2a\le a$ (lo que queda afuera no es más grande que un plato).
3. $a<m$ (el conjunto se achica).

*Demostración.* Escribo $m=3q+s$ con $s\in\{0,1,2\}$. Si $s=0$: $a=q$, $2a=2q\le 3q$. Si $s=1$: como $m\ge2$ se tiene $q\ge1$ y $a=q+1$, $2a=2q+2\le 3q+1$ porque $q\ge1$. Si $s=2$: $a=q+1$, $2a=2q+2\le 3q+2$. Eso prueba (1). Para (2): $m\le 3a$ por definición de techo, es decir $m-2a\le a$. Para (3): $a=\lceil m/3\rceil\le(m+2)/3<m$ si $m>1$. $\square$

### Correctitud parcial: invariante

**Invariante:** *la moneda falsa está en $C$.*

- **Inicialización.** Antes de la primera vuelta $C$ son todas las monedas; la falsa está.
- **Mantenimiento.** Si la falsa está en $C$ y los platos y "afuera" son una partición de $C$ (por el lema, caben), exactamente una de las tres cosas ocurre: la falsa está en el plato izquierdo (respuesta $<$, porque ese plato pesa menos), o en el derecho (respuesta $>$), o afuera (respuesta $=$, porque los dos platos tienen solo monedas buenas y pesan igual). El algoritmo se queda con el conjunto correspondiente.
- **Conclusión.** Al salir, $|C|=1$ y la falsa está en $C$: es esa moneda.

### Terminación: potencial

**Potencial:** $|C|$, un entero positivo. En cada vuelta pasa de $m$ a, como máximo, $a=\lceil m/3\rceil$, y por el lema (3) eso es estrictamente menor que $m$ mientras $m\ge2$. Un entero positivo no puede bajar para siempre, así que el ciclo termina.

Es la misma estructura que la conferencia 3 usó con Boyer-Moore y con Gale-Shapley.

### Verificación del invariante y del potencial

`TestAlgoritmo.test_invariante_y_potencial_en_cada_paso` instrumenta el algoritmo y comprueba, en **cada paso** de cada ejecución para $n\in\{2,3,7,10,27,50,100\}$ y todas las posiciones de la falsa: la falsa está en $C$; $|C|$ baja; los platos son disjuntos, del mismo tamaño, de tamaño $\lceil|C|/3\rceil$, y junto con "afuera" forman $C$; y el conjunto que se elige contiene a la falsa. Otra prueba verifica $|C_j|\le\lceil n/3^j\rceil$ después de $j$ pesadas.

---

## 4. ¿Cuánto cuesta?

### Cuántas pesadas

**Lema (techo anidado).** Para enteros $m\ge1$ y $j\ge0$: $\left\lceil\lceil m/3^j\rceil/3\right\rceil=\lceil m/3^{j+1}\rceil$.

*Demostración.* Sea $q=\lceil m/3^j\rceil$, así que $m/3^j\le q$ y $q-1<m/3^j$. Entonces $\lceil q/3\rceil\ge\lceil m/3^{j+1}\rceil$ por la primera desigualdad. Para la inversa, sea $t=\lceil m/3^{j+1}\rceil$, es decir $m\le 3^{j+1}t$, o sea $m/3^j\le 3t$; como $3t$ es entero, $q=\lceil m/3^j\rceil\le 3t$ y $\lceil q/3\rceil\le t$. $\square$

**Teorema 1.** Con $n$ monedas el algoritmo hace a lo sumo $\lceil\log_3 n\rceil$ pesadas, para cualquier posición de la falsa.

*Demostración.* Sea $k=\lceil\log_3 n\rceil$, el menor $k$ con $n\le 3^k$. Después de $j$ pesadas hay a lo sumo $\lceil n/3^j\rceil$ candidatas: para $j=0$ son $n$; el paso $j\to j+1$ lleva $m$ a lo sumo a $\lceil m/3\rceil$, que es creciente en $m$, y con $m\le\lceil n/3^j\rceil$ el lema anidado da $\lceil n/3^{j+1}\rceil$. Con $j=k$ queda a lo sumo $\lceil n/3^k\rceil=1$. $\square$

Con números:

| $n$ | 1 | 2–3 | 4–9 | 10–27 | 28–81 | 82–243 |
|---|---|---|---|---|---|---|
| pesadas | 0 | 1 | 2 | 3 | 4 | 5 |

Con $n=3^k$ todas las posiciones gastan *exactamente* $k$ pesadas; con $n=10$, las dos monedas que quedan afuera en la primera pesada ($10=4+4+2$) se resuelven en $2$ pesadas, las otras ocho en $3$ (hay pruebas para las dos afirmaciones).

![Árboles de decisión de n = 9 y n = 10](ej14_fig2_arboles.png)

*Figura 2. El árbol de decisión ternario del algoritmo. Con $n=9$ es perfecto: nueve hojas a profundidad $2$, ninguna de sobra. Con $n=10$ llega a profundidad $3$ y solo usa $10$ de las $27$ hojas posibles. Los nodos con $4$ candidatas no tienen rama "$=$": las dos mitades son platos.*

### Trabajo total

El costo del modelo son las pesadas. Para completar el análisis: **las monedas colocadas en platos suman a lo sumo $n+2\lceil\log_3 n\rceil$**.

*Demostración.* Sea $a_j$ el tamaño de cada plato en la pesada $j$. Se tiene $a_1\le(n+2)/3\le n/3+1$ y, como $m_{j+1}\le a_j$, $a_{j+1}\le(a_j+2)/3$. Por inducción $a_j\le n/3^j+1$. La suma de $2a_j$ sobre las $k$ pesadas es a lo sumo $2\sum_j(n/3^j+1)\le 2(n/2+k)=n+2k$. $\square$

Es lineal: el trabajo físico de poner las monedas es proporcional al número de monedas.

---

## 5. ¿Se puede hacer mejor? La cota mínima

### El modelo

Un algoritmo cualquiera del modelo de la balanza puede ser **adaptativo**: elige la segunda pesada mirando el resultado de la primera, y así. Como en la conferencia 5, todas las ejecuciones posibles forman un **árbol de decisión**: cada nodo interno es una pesada, con **a lo sumo tres ramas** (una por respuesta $<,>,=$), y cada hoja es una respuesta (el número de una moneda). El costo en el peor caso es la altura. Este modelo es más general que el algoritmo de la sección 2: los platos pueden ser *cualquier* par de subconjuntos disjuntos del mismo tamaño, con cualquier moneda, en cualquier paso.

### Prueba por información (la de la conferencia 5, con base 3)

**Lema 1.** Un árbol con a lo sumo tres hijos por nodo y altura $h$ tiene a lo sumo $3^h$ hojas.

*Demostración.* Por inducción sobre $h$. Con $h=0$ es una hoja y $1=3^0$. Si $h\ge1$, la raíz tiene a lo sumo tres subárboles, cada uno de altura a lo sumo $h-1$ y, por hipótesis, con a lo sumo $3^{h-1}$ hojas: en total a lo sumo $3\cdot 3^{h-1}=3^h$. $\square$

**Lema 2.** El árbol de un algoritmo correcto tiene al menos $n$ hojas.

*Demostración.* Sean $f\ne g$ dos posiciones posibles de la falsa. El algoritmo solo ve las respuestas de la balanza, así que dos instancias que reciben las mismas respuestas recorren el mismo camino, llegan a la misma hoja y devuelven la misma moneda. Si $f$ y $g$ llegaran a la misma hoja, el algoritmo devolvería la misma moneda en las dos, y esa moneda no puede ser a la vez $f$ y $g$: se equivocaría en una. Por tanto posiciones distintas llegan a hojas distintas: hay al menos $n$ hojas. $\square$

**Teorema 2 (cota mínima).** Todo algoritmo de la balanza hace, en el peor caso, al menos $\lceil\log_3 n\rceil$ pesadas.

*Demostración.* Por los dos lemas, $n\le(\text{hojas})\le 3^h$, o sea $h\ge\log_3 n$. La altura es entera, así que $h\ge\lceil\log_3 n\rceil$. $\square$

### Prueba por adversario (la otra herramienta de la conferencia 5)

El adversario es una balanza que **no se compromete con ninguna moneda falsa**: mantiene el conjunto $C$ de las monedas que todavía podrían serlo, y a cada pesada responde de forma consistente con la respuesta que **deja más candidatas** (empates: $<$, luego $>$, luego $=$). Siempre es consistente: $C$ nunca queda vacío, y existe una instancia que da todas las respuestas hasta ahora.

**Teorema 3.** Después de $j$ pesadas, el adversario deja al menos $\lceil n/3^j\rceil$ candidatas. Un algoritmo que no sabe cuál es la falsa mientras queden dos o más necesita entonces $3^j\ge n$.

*Demostración.* Una pesada reparte $C$ en tres clases (candidatas del plato izquierdo, del derecho, y de afuera); la más grande tiene al menos $\lceil|C|/3\rceil$ elementos (principio del palomar), y es la que elige el adversario. Inducción con el lema del techo anidado: $|C_j|\ge\lceil n/3^j\rceil$. El algoritmo puede parar solo si $|C|=1$ (si quedaran dos, el adversario puede poner la falsa en cualquiera de las dos y el algoritmo se equivocaría en una), es decir $\lceil n/3^j\rceil\le1$, $3^j\ge n$. $\square$

El algoritmo de los tercios y este adversario son espejo: el algoritmo reparte lo mejor que puede ($a=\lceil m/3\rceil$ por plato), y el adversario elige la rama más grande, que tiene $\lceil m/3\rceil$. Los dos juegan la misma partida.

### Conclusión del ciclo

> **Teorema final.** El mínimo número de pesadas en el peor caso para encontrar la moneda falsa entre $n$ es **exactamente $\lceil\log_3 n\rceil$**. El algoritmo de los tercios lo alcanza, y es óptimo.

Más fino: con $k$ pesadas se pueden distinguir **exactamente $3^k$** posiciones de la falsa. La cota (Lema 1 + 2) dice que no más; el algoritmo con $n=3^k$ (todas las hojas a profundidad $k$, sin ninguna de sobra, figura 2 izquierda) dice que ni una menos.

---

## 6. Verificaciones independientes

La demostración dice que el algoritmo y la cota coinciden. Para no confiar solo en ella, se comprueba por caminos que no usan ninguno de los argumentos de arriba (`python3 ej14_verificacion.py`, unos 15 segundos).

### 6.1 El algoritmo, en todas las posiciones

Para cada $n=1..300$ y cada una de las $n$ posiciones de la falsa se ejecuta el algoritmo contra una balanza simulada y se cuentan las pesadas ($45\,150$ ejecuciones). En **ningún** $n$ el peor caso medido difiere de $\lceil\log_3 n\rceil$. Con $n=27,81,243$ todas las posiciones gastan exactamente $3,4,5$ pesadas.

![Costo medido, cota y cota con otra aridad](ej14_fig3_costo_y_aridad.png)

*Figura 3, izquierda. El peor caso medido (azul) tapa por completo a la cota (verde): son la misma escalera. La línea punteada es $\lceil\log_2 n\rceil$, el costo de partir en mitades. Derecha: se vuelve en la sección 7.*

### 6.2 El mínimo exacto sobre TODAS las estrategias

El teorema 2 dice que ninguna estrategia baja de la cota. Se comprueba calculando el mínimo exacto por programación dinámica, sin suponer nada sobre cómo piensa la estrategia más allá del modelo.

**Estado:** $m$ = número de candidatas; las otras $n-m$ monedas son buenas conocidas y sirven de relleno. Una pesada pone $x$ candidatas a la izquierda e $y$ a la derecha; los platos se igualan con relleno, lo que exige $|x-y|\le n-m$ (al principio $n-m=0$, así que $x=y$). Las respuestas dejan $x$, $y$ o $m-x-y$ candidatas:

$$f(m)=1+\min_{x,y}\ \max\big(f(x),f(y),f(m-x-y)\big),\qquad f(0)=f(1)=0,$$

descartando solo las pesadas sin progreso (que nunca mejoran). Resultado: **$f(n)=\lceil\log_3 n\rceil$ para todo $n=1..250$**, sin una sola excepción; las pruebas lo repiten hasta $n=90$ y en los bordes $80,81,82$ y $242,243,244$.

**Sin simetrías.** El DP usa una simplificación (el estado es un número, no un conjunto). Para no confiar en ella, una segunda búsqueda trabaja con el **conjunto** de candidatas y prueba **todos** los pares de platos del mismo tamaño, con cualquier moneda en cualquier plato:

| $n$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| mínimo explícito | 0 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | **3** |
| DP | 0 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 3 |
| $\lceil\log_3 n\rceil$ | 0 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 3 |

El caso interesante es $n=10$: la búsqueda explícita confirma que con $10$ monedas **ninguna** estrategia lo logra en $2$ pesadas, probando cada una de las $8\,952$ pesadas posibles en cada estado alcanzable (4 segundos). Con $9$ sí.

### 6.3 El adversario contra el algoritmo y contra estrategias al azar

Contra el algoritmo de los tercios, el adversario fuerza exactamente la cota (y deja una sola candidata). Contra estrategias que pesan subconjuntos al azar y llevan la cuenta de las candidatas, ninguna baja de la cota, y la mayoría pierde por mucho (300 estrategias por $n$):

| $n$ | cota | algoritmo | mejor de 300 aleatorias | mediana aleatorias |
|---|---|---|---|---|
| 2 | 1 | 1 | 1 | 1 |
| 5 | 2 | 2 | 2 | 2 |
| 9 | 2 | 2 | 2 | 4 |
| 10 | 3 | 3 | 3 | 4 |
| 27 | 3 | 3 | 4 | 7 |
| 28 | 4 | 4 | 4 | 7 |
| 81 | 4 | 4 | 5 | 9 |
| 82 | 5 | 5 | 6 | 9 |

---

## 7. Qué escondía el modelo

La conferencia 2 (sección 10) termina con una regla que vale otra vez aquí: **una cota mínima siempre viene con un modelo pegado.** En este problema el modelo se ve en una sola cifra, la base del logaritmo, que es **el número de respuestas por pregunta**.

**Teorema 2 generalizado.** Si cada pregunta tiene a lo sumo $q$ respuestas, hacen falta al menos $\lceil\log_q n\rceil$ preguntas. (La misma demostración, con $q$ ramas en vez de $3$.)

| $n$ | 2 respuestas por pregunta | **balanza (3)** | 4 respuestas |
|---|---|---|---|
| 10 | 4 | **3** | 2 |
| 100 | 7 | **5** | 4 |
| 1000 | 10 | **7** | 5 |
| $10^6$ | 20 | **13** | 10 |

(La figura 3 derecha lo dibuja: cuántas monedas distingue cada tipo de pregunta con $k$ preguntas.)

Lecturas:

- **El algoritmo en mitades** usa preguntas de dos respuestas y por eso gasta $\lceil\log_2 n\rceil$: no es "peor" por descuidado, es óptimo *para ese tipo de pregunta*. Lo que lo hace subóptimo aquí es que la balanza ofrece una tercera respuesta que no aprovecha.
- **La balanza es exactamente un dispositivo de tres respuestas**, y el algoritmo de los tercios es el que reparte las candidatas en tres clases iguales.
- **Si el modelo permitiera preguntas con cuatro respuestas, la cota de este documento dejaría de valer**: lo que este argumento demostraría sería $\lceil\log_4 n\rceil$. Es la misma situación que el algoritmo de la rejilla frente a la cota de Ben-Or en la conferencia 2, o el ordenamiento por conteo frente a la cota de comparaciones en la conferencia 5: la cota es un teorema sobre un modelo, y cambiar de herramienta cambia lo que es posible.
- **La promesa es parte del modelo.** Con otra promesa (por ejemplo, que la falsa pueda ser más pesada *o* más liviana) el número de respuestas distintas que hay que distinguir cambia, y con él la cota y el algoritmo. No es una modificación de este resultado, es otro problema.

---

## 8. La cota como detector de errores

La conferencia 5 (sección 8) termina con una idea: **una cota mínima también es una especificación**; un algoritmo que dice hacer menos trabajo que la cota demostrada está mal, aunque pase las pruebas. Aquí se puede ver con la misma forma.

**El atajo.** Un algoritmo que *promete $r$ pesadas*, con $r<\lceil\log_3 n\rceil$, y cuando se le acaban adivina entre las candidatas que quedan (`buscar_con_presupuesto`). Parece razonable: hace la mayor cantidad posible de trabajo útil (pone $3^{r-1}$ monedas en cada plato) y solo adivina al final.

**Lo que dice la cota, sin correr nada.** Por los Lemas 1 y 2, con $r$ pesadas hay a lo sumo $3^r$ hojas, y las posiciones que el algoritmo acierta van a hojas distintas: **acierta como mucho $3^r$ posiciones, y falla al menos $n-3^r$**. El algoritmo con presupuesto acierta *exactamente* $3^r$, así que la cota es ajustada también para esto.

**Medido** (exhaustivo, todas las posiciones de la falsa):

| $r$ | $n$ | posiciones donde falla | $n-3^r$ |
|---|---|---|---|
| 2 | 9 | 0 | 0 |
| 2 | 10 | **1** | 1 |
| 2 | 14 | 5 | 5 |
| 2 | 27 | 18 | 18 |
| 3 | 27 | 0 | 0 |
| 3 | 28 | **1** | 1 |
| 3 | 54 | 27 | 27 |
| 4 | 81 | 0 | 0 |
| 4 | 82 | **1** | 1 |
| 4 | 162 | 81 | 81 |

La prueba `test_con_r_pesadas_se_aciertan_exactamente_3_a_la_r_posiciones` lo verifica para todo $n$ hasta $3^{r+1}+2$ con $r=0..4$.

![Prometer menos que la cota](ej14_fig4_presupuesto.png)

*Figura 4. Izquierda: la fracción de posiciones en que falla el algoritmo con presupuesto es exactamente $(n-3^r)/n$. Derecha: con $n=3^r+1$ falla en **una sola** posición, y una batería de 20 pruebas al azar lo detecta con probabilidad $1-(1-1/n)^{20}$, que se hunde al crecer $r$.*

**Qué ven las pruebas.** Con $n=3^r+1$ el atajo falla en una sola posición (la última moneda, $n-1$: es la segunda de la pareja final en la cadena de "iguales"). Una batería de $20$ pruebas al azar lo detecta con probabilidad $1-(1-1/n)^{20}$. Medido sobre $5000$ baterías con semilla fija:

| $r$ | $n=3^r+1$ | probabilidad teórica | baterías que lo detectan |
|---|---|---|---|
| 2 | 10 | 0,878 | 0,876 |
| 3 | 28 | 0,517 | 0,510 |
| 4 | 82 | 0,218 | 0,230 |
| 5 | 244 | 0,079 | 0,076 |

Con $244$ monedas, $92$ de cada $100$ baterías pasan en verde sobre un algoritmo incorrecto. Es el mismo patrón de las conferencias 2 a 5: *probar verifica que implementaste lo que pensaste; la demostración dice dónde buscar.* Aquí la demostración (los lemas 1 y 2) no solo dice que el atajo está mal: dice **cuántas** posiciones fallan y que no hay forma de evitarlas.

Un hecho más fino, verificado por el adversario: contra el atajo, el adversario deja al terminar **dos o más candidatas** (`test_con_una_pesada_menos_que_la_cota...`, para todo $n<200$ y todo presupuesto menor que la cota): hay una moneda falsa consistente con todas las respuestas que contradice la adivinanza.

---

## 9. Qué se lleva de este ejercicio

1. **El ciclo completo cabe en una página** (la forma de respuesta de examen que pide el resumen del Tema): enunciado con su modelo (sección 1); algoritmo (2); invariante con sus tres pasos y potencial (3); costo exacto (4); cota mínima con su modelo (5).
2. **La cota por información y la cota por adversario dicen lo mismo** (conferencia 5): la primera cuenta hojas del árbol y la segunda construye la rama peor. Aquí se demuestran las dos y coinciden con el algoritmo.
3. **La base del logaritmo es el número de respuestas.** Es el único lugar donde el modelo entra en la cota, y es lo que hay que preguntar antes de citarla (conferencia 2, sección 10).
4. **Una cota exacta se puede verificar con enteros.** Se comprobó por tres caminos (el algoritmo en todas las posiciones; el óptimo exacto por programación dinámica; el óptimo sin simetrías para $n\le10$), y ninguno encontró una excepción.
5. **La cota detecta lo que las pruebas no ven**: un algoritmo con una pesada menos que la cota tiene que fallar en al menos $n-3^r$ posiciones, y puede ser una sola.

Sobre qué conferencias intervienen: la **2** (el ciclo de cinco preguntas, la fuerza bruta como punto de partida, el modelo pegado a la cota), la **3** (invariante, potencial, y el argumento del primer fallo en forma de adversario), la **5** (árbol de decisión, información, adversario, cota como detector de errores). La conferencia **4** (análisis amortizado) no interviene: aquí cada pesada se cuenta por separado, sin secuencias de operaciones sobre una estructura.

---

## 10. Casos de prueba

`ej14_test.py` tiene **34 pruebas** (`python3 -m unittest ej14_test -v`, unos 11 segundos, sin dependencias). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestCota` | 6 | $\lceil\log_3 n\rceil$ con enteros: valores a mano; potencias de $3$ y vecinos hasta $3^{40}$; contra el techo flotante donde no falla; recurrencia $W(n)=1+W(\lceil n/3\rceil)$; el lema del techo anidado ($1500\times7$ casos); $\lceil\log_2 n\rceil=$ `bit_length` |
| `TestBalanza` | 3 | las tres respuestas; platos inválidos (vacío, de distinto tamaño, solapados, repetidos, moneda inexistente) se rechazan y no cuestan; falsa inexistente |
| `TestAlgoritmo` | 10 | el lema de los tercios para $m<500$; correcto en las $n$ posiciones para todo $n<130$; nunca pasa de la cota; **peor caso medido $=$ cota para $n=1..300$**; potencias de $3$ gastan lo mismo en todas las posiciones; distribución $\{2:2,\,3:8\}$ para $n=10$; invariante y potencial en cada paso; tamaños $\le\lceil n/3^j\rceil$; trabajo total $\le n+2k$; promesa violada avisa |
| `TestCotaMinima` | 6 | el árbol ternario tiene $n$ hojas, profundidad $=$ cota y $\le3^{\text{prof}}$ (lema 1); posiciones distintas $\to$ secuencias de respuestas distintas (lema 2); el adversario fuerza exactamente la cota y deja una sola candidata; $|C_j|\ge\lceil n/3^j\rceil$ y nunca vacío; cualquier estrategia aleatoria gasta $\ge$ cota (300 corridas); con una pesada menos queda más de una candidata |
| `TestOptimoExacto` | 5 | DP $=$ cota para $n\le90$ y en $80..82$, $242..244$; búsqueda explícita sin simetrías $=$ cota para $n\le9$ y para $n=10$; las dos búsquedas coinciden |
| `TestPresupuesto` | 4 | con presupuesto suficiente es el algoritmo correcto; con $r$ pesadas se acierta exactamente $3^r$ posiciones; $n=3^r+1$ falla en una sola; la detección por pruebas al azar sigue $1-(1-1/n)^{20}$ |

Al contrario que en los ejercicios anteriores, ninguna prueba falló al escribirla; sí tuve que corregir mi propia cuenta en dos puntos del documento antes de fijarlos (la cota de trabajo total $n+2k$: mi primer planteo, $\le n$, es falso —con $n=4$ se colocan $6$ monedas— y lo vi antes de escribir la prueba; y el mayor $n$ de la lista de la sección 6.2 pasó de $400$ a $250$ porque la programación dinámica cuadrática tardaba un minuto).

---

## Archivos de esta carpeta (ejercicio 14)

| archivo | contenido |
|---|---|
| `ejercicio-14.md` | este documento |
| `ej14_monedas.py` | la balanza, el algoritmo de los tercios, la versión con presupuesto, el adversario, el mínimo exacto (DP y búsqueda explícita), el árbol de decisión. `python3 ej14_monedas.py` imprime la tabla cota / algoritmo / óptimo |
| `ej14_verificacion.py` | imprime todas las tablas de las secciones 6 y 8 (unos 15 s) |
| `ej14_test.py` | las 34 pruebas |
| `ej14_figuras.py` | genera las cuatro figuras (necesita `matplotlib` y `numpy`) |
| `ej14_fig1_traza.png`, `ej14_fig2_arboles.png`, `ej14_fig3_costo_y_aridad.png`, `ej14_fig4_presupuesto.png` | figuras 1 a 4 |
