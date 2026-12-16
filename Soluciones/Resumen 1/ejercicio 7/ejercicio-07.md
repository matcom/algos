# Ejercicio 7 — Mediana de dos arreglos ordenados

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★★ · usa las conferencias 2, 3 y 5*

## Enunciado

> Mediana de dos arreglos ordenados de largo $n$: el $n$-ésimo menor de los $2n$ elementos. Diseña un algoritmo $O(\log n)$, demuestra su correctitud y da la cota de información. (C2, C3, C5)

## Respuesta

| | Resultado |
|---|---|
| **Algoritmo** | **Descarte de candidatos** (sección 4): compara $A[p]$ con $B[q]$ con $p+q=m-2$ y descarta la mitad de los candidatos en cada vuelta |
| **Costo** | exactamente $\lceil \log_2 n\rceil + 1$ comparaciones en el peor caso, $O(\log n)$ tiempo, $O(1)$ memoria |
| **Cota de información** | $\lceil \log_2 2n\rceil = \lceil\log_2 n\rceil + 1$ comparaciones (sección 5) |
| **Conclusión** | La cota se alcanza: el algoritmo es **óptimo de forma exacta**, no solo salvo constantes |

Además presento el algoritmo estándar, la **búsqueda binaria sobre la partición** (sección 3), que cuesta $\lceil\log_2(n+1)\rceil+1$: igual al óptimo salvo cuando $n$ es potencia de 2, donde pierde una comparación. Se ve completo por qué.

Qué hay detrás de estos números (todo está en esta carpeta, y la sección 8 explica las 32 pruebas):

- demostraciones de correctitud con invariante, y de costo con un potencial;
- la cota de información, con la construcción explícita de las $2n$ respuestas posibles;
- el **óptimo verdadero calculado por búsqueda minimax exhaustiva** sobre todos los algoritmos de comparaciones, sin usar ninguno de los dos míos: coincide con la cota para $n=1..6$;
- verificación exhaustiva de **todas** las entradas posibles hasta $n=9$ (y con repetidos), y ejecuciones con $n=10^{18}$ usando arreglos que no existen en memoria;
- dos errores plantados que muestran, otra vez, qué atrapa la cota y qué no atrapan las pruebas.

---

## 0. Precisiones del enunciado

Cuatro precisiones que el enunciado no da y que conviene fijar (conferencia 2, §2: *un enunciado tiene que dar los casos raros*):

1. **"Mediana" es el $n$-ésimo menor**, es decir, la mediana *inferior* de los $2n$ elementos (hay dos medianas: la $n$-ésima y la $(n+1)$-ésima). Es lo que pide el enunciado.
2. **Repetidos permitidos.** Los arreglos son *no decrecientes*. El resultado es el *valor* del $n$-ésimo elemento de la mezcla ordenada, que está bien definido aunque haya empates.
3. **Modelo.** El de comparaciones de la conferencia 5: el algoritmo solo accede a los datos preguntando si $A[i] \le B[j]$. El costo es el número de preguntas. Comparar dos elementos *del mismo arreglo* no cuesta, porque la respuesta ya se sabe (el arreglo está ordenado).
4. **Un orden total que desempata.** Para razonar con repetidos sin análisis de casos, ordeno los $2n$ elementos con la clave $(\text{valor},\ \text{arreglo},\ \text{índice})$, con $A$ antes que $B$ en los empates. Escribo $x \prec y$. Es un orden total estricto que respeta el orden de cada arreglo, y para $a\in A$, $b \in B$:

$$a \prec b \iff a \le b \text{ (en valor)}, \qquad b \prec a \iff b < a .$$

Con esto "el $n$-ésimo menor" es "el $n$-ésimo elemento en $\prec$", sin ambigüedad. *(En el código y en las figuras los índices son 0-based en el código y 1-based en los textos y dibujos: $A[3]$ de la figura es `A[2]`.)*

---

## 1. Las cinco preguntas (conferencia 2)

| Pregunta | Dónde |
|---|---|
| 1. ¿Cuál es el problema? | sección 0 |
| 2. ¿Qué algoritmo lo resuelve? | secciones 2, 3 y 4 |
| 3. ¿Es correcto? | invariantes de las secciones 3.2 y 4.2 |
| 4. ¿Cuánto cuesta? | secciones 3.3 y 4.3 |
| 5. ¿Se puede hacer mejor? | sección 5: **no**, la cota coincide |

---

## 2. El punto de partida: lo obvio es lineal

La mediana es el $n$-ésimo elemento de la mezcla, y la mezcla de la conferencia 5 se detiene en el $n$-ésimo elemento tras $n$ comparaciones. Correcto, pero $\Theta(n)$ (`mediana_por_mezcla`; hay un test que confirma que su peor caso es exactamente $n$ para $n\le 8$).

El ejercicio pide $O(\log n)$. Eso exige **no mirar** casi ningún elemento, y para eso hay que descartar sin mirar: cada comparación tiene que eliminar una fracción *constante* de los candidatos. Los dos algoritmos que siguen son dos maneras de lograrlo.

---

## 3. Algoritmo 1: búsqueda binaria sobre la partición

### 3.1 La idea

Los $n$ elementos menores de $A\cup B$ (la "mitad baja") son un prefijo de $A$ y un prefijo de $B$. Si el prefijo de $A$ tiene $i$ elementos, el de $B$ tiene $j=n-i$. Entonces **basta encontrar $i$**, y la mediana es el mayor de los dos últimos elementos de esa mitad baja: $\max(A[i-1],\,B[j-1])$.

¿Cuándo es $i$ el correcto? Cuando todo lo de la izquierda es $\le$ todo lo de la derecha. Dentro de cada arreglo eso ya se cumple por estar ordenados, así que solo faltan dos comparaciones cruzadas:

$$A[i-1] \le B[j] \qquad\text{y}\qquad B[j-1] \le A[i] \tag{V}$$

(con $-\infty$ y $+\infty$ para los índices fuera de rango).

**Lema 1 (la partición válida da la mediana).** Si $i\in[0,n]$ cumple (V), el $n$-ésimo menor es $\max(A[i-1],B[j-1])$.

*Demostración.* Sea $L=A[0..i-1]\cup B[0..j-1]$, con $|L|=i+j=n$ elementos. Todo elemento de $L$ es $\le$ todo elemento fuera de $L$: dentro de $A$ y dentro de $B$ por el orden de los arreglos, y entre arreglos por (V) (cruzando con los extremos $A[i-1]$ y $B[j-1]$, que son los mayores de cada prefijo). Entonces $L$ son los $n$ menores y el $n$-ésimo es el mayor de $L$, o sea $\max(A[i-1],B[j-1])$ (el que exista; con $n\ge1$ al menos uno existe). $\square$

### 3.2 Cómo se encuentra $i$ y por qué es correcto

Defino, para $0\le i\le n-1$,

$$Q(i) \;:=\; A[i] < B[n-i-1], \qquad Q(n) := \text{falso}.$$

$Q(i)$ verdadero significa $B[j-1] > A[i]$: **se violó la segunda condición de (V)**, es decir, $i$ es *demasiado chico* y hay que tomar más de $A$.

**Lema 2 (monotonía).** $Q$ es verdadero en un prefijo de $[0,n]$: existe $i^\star$ con $Q(i)$ verdadero si $i<i^\star$ y falso si $i\ge i^\star$.

*Demostración.* Al crecer $i$, $A[i]$ no decrece y $B[n-i-1]$ no crece. Si $A[i] \ge B[n-i-1]$ entonces para $i' > i$: $A[i'] \ge A[i] \ge B[n-i-1] \ge B[n-i'-1]$. Una vez falso, queda falso. $\square$

**Lema 3 (el menor $i$ con $Q$ falso cumple (V)).** Sea $i^\star = \min\{i : Q(i)\text{ falso}\}$ (existe porque $Q(n)$ es falso). Entonces $i^\star$ cumple (V).

*Demostración.* Sea $i=i^\star$ y $j=n-i$.
- $B[j-1]\le A[i]$: si $i<n$ es justo $\neg Q(i)$; si $i=n$, $j=0$ y $B[-1]=-\infty$.
- $A[i-1]\le B[j]$: si $i=0$, $A[-1]=-\infty$. Si $i\ge1$, por minimalidad $Q(i-1)$ es verdadero: $A[i-1] < B[n-(i-1)-1]=B[j]$. $\square$

**El algoritmo** es una búsqueda binaria de $i^\star$ y un cálculo final:

```python
def particion(A, B):
    n = len(A)
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2           # mid <= n-1 porque mid < hi <= n
        if A[mid] < B[n - mid - 1]:    # Q(mid): mid es demasiado chico
            lo = mid + 1
        else:
            hi = mid
    return lo                           # = i*

def mediana_particion(A, B):
    n = len(A); i = particion(A, B); j = n - i
    if i == 0: return B[n - 1]          # la mitad baja es todo B
    if j == 0: return A[n - 1]          # la mitad baja es todo A
    return max(A[i - 1], B[j - 1])
```

**Correctitud parcial (invariante, conferencia 3 §1).** Invariante del ciclo: *$Q(k)$ es verdadero para todo $k<\text{lo}$, y $Q(\text{hi})$ es falso.*

- *Inicialización.* $\text{lo}=0$: no hay $k<0$. $\text{hi}=n$ y $Q(n)$ es falso por definición.
- *Mantenimiento.* $\text{mid}\in[\text{lo},\text{hi})$. Si $Q(\text{mid})$ es verdadero, por el lema 2 lo es todo $k\le\text{mid}$, así que el nuevo $\text{lo}=\text{mid}+1$ mantiene "$Q$ verdadero antes de lo". Si es falso, el nuevo $\text{hi}=\text{mid}$ cumple "$Q(\text{hi})$ falso".
- *Conclusión.* Al salir, $\text{lo}=\text{hi}$: todo $k<\text{hi}$ tiene $Q$ verdadero y $Q(\text{hi})$ es falso, o sea $\text{hi}=i^\star$. Por el lema 3 cumple (V) y por el lema 1 la respuesta es la mediana.

**Terminación (potencial, conferencia 3 §1).** El potencial $\text{hi}-\text{lo}\ge 0$ baja en cada vuelta: pasa de $s$ a $s-\lfloor s/2\rfloor-1\le\lfloor s/2\rfloor$ (rama $Q$ verdadero) o a $\lfloor s/2\rfloor$ (rama falso).

El código está en `ej07_mediana.py`. Un test comprueba el lema 2 en 3000 entradas aleatorias ($Q$ es $V\cdots VF\cdots F$) y otro que el $i^\star$ encontrado cumple (V) en **todas** las intercalaciones con $n\le8$.

### 3.3 Costo

Cada vuelta hace **una** comparación cruzada. Como $s=\text{hi}-\text{lo}$ empieza en $n$ y cada vuelta lo lleva a $\le\lfloor s/2\rfloor$, hay a lo sumo $\lfloor\log_2 n\rfloor+1=\lceil\log_2(n+1)\rceil$ vueltas. El cálculo final necesita una comparación más, $A[i-1]$ contra $B[j-1]$, solo cuando $1\le i\le n-1$.

$$\boxed{\;\text{comparaciones}\;\le\;\lceil\log_2(n+1)\rceil+1\;}$$

Tiempo $O(\log n)$ y memoria $O(1)$. Con el cálculo exhaustivo (sección 6), este peor caso **se alcanza** para $2\le n\le10$. Notar que para $n=1$ hace una sola comparación (la final no ocurre: $i\in\{0,1\}$).

**Un detalle sobre repetidos.** $Q$ usa `<` estricto, y funciona con repetidos sin tocar nada. Con `<=` también funcionaría (equivale a desempatar con $B$ antes de $A$); lo único que no funciona es mezclar las dos convenciones.

---

## 4. Algoritmo 2: descartar la mitad de los candidatos

### 4.1 La idea

El algoritmo 1 deja una comparación de sobra cuando $n$ es potencia de 2. ¿Es evitable? La cota de información de la sección 5 dice que hay $2n$ elementos que pueden ser la mediana, así que un algoritmo ideal reduce los candidatos a la mitad con *cada* comparación y acaba en $\lceil\log_2 2n\rceil$.

Pensemos en cuántos elementos pueden ser la mediana. Con las ventanas $A[l_a..l_a+m)$ y $B[l_b..l_b+m)$, hay $2m$ candidatos. Una comparación bien elegida entre $a=A[l_a+p]$ y $b=B[l_b+q]$ con $p+q=m-2$ elimina $2p+2$ candidatos (si $a\prec b$) o $2q+2$ (si $b\prec a$): exactamente $m$ si $m$ es par ($p=q$), y $m-1$ o $m+1$ si $m$ es impar. Sea cual sea la respuesta:

- si $a\prec b$: $a$ y los $p$ anteriores de $A$ son demasiado chicos ($p+1$ elementos) y los $B$ posteriores a $b$ son demasiado grandes ($m-q-1=p+1$ elementos);
- si $b\prec a$: lo simétrico, $q+1$ y $q+1$ elementos.

Con $p+q=m-2$ el estado que queda es del **mismo tipo** (dos ventanas de largo $m'$, y se busca la $m'$-ésima mediana inferior), con $m'\approx m/2$.

![Traza del algoritmo de descarte](ej07_fig1_traza.png)

*Figura 1. El algoritmo sobre un ejemplo real con $n=8$. Cada fila de pares es una vuelta: en color la ventana que sigue viva, en gris lo descartado, con borde grueso los dos elementos comparados. Las ventanas son $m=8,4,2,1$ y la mediana es $9$, tras $4=\lceil\log_2 16\rceil$ comparaciones. La traza sale de ejecutar el código; un test fija sus valores.*

### 4.2 El algoritmo y su correctitud

```python
def mediana_descarte(A, B):
    n = len(A); la = lb = 0; m = n
    while m > 1:
        p = (m - 2) // 2;  q = m - 2 - p          # p + q = m - 2
        if A[la + p] <= B[lb + q]:                 # a ≺ b
            la += p + 1;   m = q + 1               # quedan A[la..) y B[lb..lb+q]
        else:                                      # b ≺ a
            lb += q + 1;   m = p + 1               # quedan A[la..la+p] y B[lb..)
    return min(A[la], B[lb])
```

(Solo cambian `la`, `lb` y `m`: las ventanas son siempre $A[l_a..l_a+m)$ y $B[l_b..l_b+m)$, así que no se copia nada.)

**Invariante $I$.** *El $n$-ésimo elemento de $A\cup B$ en el orden $\prec$ es el $m$-ésimo elemento de $W=A[l_a..l_a+m)\cup B[l_b..l_b+m)$.* Llamo $\mu$ a ese elemento y $\text{rg}_W(x)$ a la posición de $x$ en $W$ según $\prec$.

**Inicialización.** $l_a=l_b=0$, $m=n$: $W=A\cup B$ entero y $\mu$ es su $n$-ésimo. ✓.

**Mantenimiento.** Sea $m\ge2$, $a=A[l_a+p]$, $b=B[l_b+q]$, $p+q=m-2$, con $p,q\ge0$. Uso un hecho: *si un conjunto $R\subseteq W$ cumple que todos sus elementos preceden a $\mu$, entonces $\mu$ es el $(m-|R|)$-ésimo de $W\setminus R$; y si todos los elementos de $R$ van después de $\mu$, entonces $\mu$ sigue siendo el $m$-ésimo de $W\setminus R$.* (Es contar posiciones.)

*Caso $a\prec b$ (rama `<=`).*
- Sea $x=A[l_a+s]$ con $s\le p$. Entonces $x\preceq a\prec b$. Los elementos de $W$ que preceden a $x$ son $s$ de $A$ y, de $B$, solo pueden ser anteriores a $b$: a lo sumo $q$. Así $\text{rg}_W(x)\le s+q+1\le p+q+1=m-1<m$. Los $p+1$ elementos $A[l_a..l_a+p]$ **preceden a $\mu$**.
- Sea $y=B[l_b+s]$ con $s>q$. Preceden a $y$ los $p+1$ elementos $A[l_a..l_a+p]$ (todos $\preceq a\prec b\prec y$) y los $s\ge q+1$ anteriores de $B$. Luego $\text{rg}_W(y)\ge(p+1)+(q+1)+1=m+1>m$. Los $m-1-q=p+1$ elementos $B[l_b+q+1..l_b+m)$ **van después de $\mu$**.
- Quedan $A[l_a+p+1..l_a+m)$, de $m-p-1=q+1$ elementos, y $B[l_b..l_b+q]$, de $q+1$. Con $m'=q+1$, y por el hecho de arriba $\mu$ es el $(m-(p+1))=(q+1)=m'$-ésimo. $I$ se cumple con $m'$. ✓

*Caso $b\prec a$ (rama `else`, que es $a>b$ en valor).* Simétrico: los $q+1$ elementos $B[l_b..l_b+q]$ tienen rango $\le m-1$ (preceden a $\mu$) y los $m-1-p=q+1$ elementos $A[l_a+p+1..)$ tienen rango $\ge m+1$. Quedan $A[l_a..l_a+p]$ y $B[l_b+q+1..)$, de $p+1$ elementos cada una, y $\mu$ es el $(m-(q+1))=(p+1)$-ésimo. ✓

**Conclusión.** Con $m=1$, $W=\{A[l_a],B[l_b]\}$ y $\mu$ es el primero según $\prec$, es decir, el menor en valor: `min`. ✓

**Terminación.** El potencial $m$ es un entero positivo que baja estrictamente: $m'\in\{\lfloor m/2\rfloor,\lceil m/2\rceil\}<m$ para $m\ge2$.

**Experimentar antes de demostrar** (conferencia 3, §4). `mediana_descarte(..., vigilar=True)` ejecuta el invariante $I$ en *cada vuelta* con un `assert` (calcula la mediana de las ventanas por fuerza bruta). Corre sin fallos sobre **todas** las intercalaciones con $n\le8$ y sobre 1500 entradas aleatorias con muchos empates. Es el experimento que conviene antes de intentar la demostración.

### 4.3 Costo exacto

Con $p=\lfloor(m-2)/2\rfloor$ y $q=\lceil(m-2)/2\rceil$:

$$m' = q+1=\left\lceil \tfrac m2\right\rceil \quad(\text{rama } a\prec b), \qquad m'=p+1=\left\lfloor\tfrac m2\right\rfloor\quad(\text{rama } b\prec a).$$

En ambos casos $m'\le\lceil m/2\rceil$. Después de $t$ vueltas, $m\le\lceil n/2^t\rceil$ (los techos anidados se combinan: $\lceil\lceil n/2\rceil/2\rceil=\lceil n/4\rceil$), y vale $1$ en cuanto $2^t\ge n$. Hay entonces a lo sumo $\lceil\log_2 n\rceil$ vueltas, cada una con una comparación, más la comparación del final:

$$\boxed{\;\text{comparaciones}\;\le\;\lceil\log_2 n\rceil + 1\;=\;\lceil\log_2 2n\rceil\;}$$

**Se alcanza.** Si todo $A$ va antes que todo $B$ ($A[i]=i$, $B[i]=n+i$), siempre se toma la rama $a\prec b$ con $m'=\lceil m/2\rceil$ exactamente: $\lceil\log_2 n\rceil$ vueltas y $\lceil\log_2 n\rceil+1$ comparaciones. Un test lo comprueba para **todo** $n<400$ y para $10^3,\ 1024,\ 1025,\ 10^6,\ 2^{20},\ 2^{20}+1,\ 10^{18}$.

---

## 5. La cota de información

**Teorema.** Todo algoritmo de comparaciones que halle la mediana de dos arreglos ordenados de largo $n$ hace, en el peor caso, al menos $\lceil\log_2 2n\rceil=\lceil\log_2 n\rceil+1$ comparaciones.

Sigue el esquema de tres pasos de la conferencia 5 (§3).

**Paso 0: reducción a valores distintos.** Basta probar la cota para entradas con valores todos distintos: el peor caso sobre *todas* las entradas es al menos el peor caso sobre un subconjunto. Con valores distintos cada comparación $A[i]$ vs $B[j]$ tiene dos respuestas, y las comparaciones dentro de un mismo arreglo tienen respuesta conocida (no ramifican). El algoritmo es un **árbol de decisión binario** cuyas preguntas son comparaciones cruzadas. Cada hoja devuelve un elemento, identificado por su *posición* ($A[i]$ o $B[j]$): como en la conferencia 5 (lema 2), la salida depende solo de la hoja, porque el algoritmo solo ve las respuestas.

**Paso 1: hay $2n$ salidas posibles.**

**Lema 4.** Para cada $k\in[0,n-1]$ existe una entrada con valores distintos donde $A[k]$ es el $n$-ésimo menor, y otra donde lo es $B[k]$.

*Demostración.* Para $A[k]$: poner en $A$ los valores $1,\dots,k$, luego $100$, luego $n-1-k$ valores mayores que $1000$; y en $B$, $n-1-k$ valores entre $10$ y $99$, seguidos de $k+1$ valores mayores que $500$. Exactamente $k+(n-1-k)=n-1$ elementos son menores que $100=A[k]$. Ambos arreglos están ordenados y tienen largo $n$. Para $B[k]$ se intercambian los papeles. $\square$

Las $2n$ posiciones son entonces salidas posibles, y cada una necesita **su propia hoja** (si dos entradas con salidas distintas llegaran a la misma hoja, el algoritmo se equivocaría en una). Un test construye estas entradas para $n\le12$ y otro comprueba por enumeración que las $2n$ posiciones aparecen como mediana para $n\le8$.

**Paso 2: un árbol binario de altura $h$ tiene a lo sumo $2^h$ hojas** (lema 1 de la conferencia 5). Entonces $2^h\ge2n$, es decir $h\ge\log_2 2n$, y como $h$ es entero, $h\ge\lceil\log_2 2n\rceil=\lceil\log_2 n\rceil+1$. $\square$

### 5.1 Coincide con el algoritmo 2: el árbol sin hojas desperdiciadas

La cota y el algoritmo 2 dan **el mismo número**, $\lceil\log_2 2n\rceil$. El algoritmo es óptimo de forma exacta. Más aún: si se extrae el árbol de decisión del algoritmo 2 (corriéndolo sobre todas las $\binom{2n}{n}$ intercalaciones, como en la conferencia 5 §2), tiene **exactamente $2n$ hojas, todas con salidas distintas**, para $n=1..8$. No hay una sola hoja de sobra.

![Árbol de decisión n=4](ej07_fig2_arbol_n4.png)

*Figura 2. El árbol del algoritmo para $n=4$. Como $2n=8=2^3$, la cota dice que hay que llegar a profundidad 3, y el árbol es un árbol binario perfecto: ocho hojas a profundidad 3, una por cada candidato $A_1..A_4,B_1..B_4$. (Un test verifica que las ocho hojas están a profundidad 3.)*

### 5.2 Comprobación de que no hay algoritmo mejor, sin usar mis algoritmos

La cota es un teorema, pero conviene verla una vez *desde fuera*. `ej07_optimo.py` calcula el **óptimo verdadero** por minimax: el estado de conocimiento es el conjunto de intercalaciones aún compatibles con las respuestas; una comparación lo parte en dos; el adversario elige la parte más difícil; el costo óptimo es el mínimo sobre las comparaciones de ese máximo. No usa ninguno de los dos algoritmos.

| $n$ | óptimo exacto (minimax) | cota $\lceil\log_2 2n\rceil$ | algoritmo 2 (peor caso) | algoritmo 1 (peor caso) |
|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 2 | **3** |
| 3 | 3 | 3 | 3 | 3 |
| 4 | 3 | 3 | 3 | **4** |
| 5 | 4 | 4 | 4 | 4 |
| 6 | 4 | 4 | 4 | 4 |

El óptimo coincide con la cota en todos los casos (el test del minimax llega a $n=5$ en un par de segundos; $n=6$ se corrió aparte y tarda ~1,5 minutos), y el algoritmo 2 lo alcanza siempre. El algoritmo 1 se pasa de ese óptimo una comparación exactamente en $n=2$ y $n=4$ (y $n=8$ en la siguiente sección): las potencias de 2.

---

## 6. Los dos algoritmos frente a la cota

Para $n\le10$ recorrí **todas** las entradas (hasta $\binom{20}{10}=184\,756$ intercalaciones) y medí el peor caso exacto de cada algoritmo:

![Comparación de costos](ej07_fig3_cotas.png)

*Figura 3. Izquierda: peor caso exacto de los dos algoritmos y la cota. El algoritmo 2 coincide con la cota en todos los $n$; el algoritmo 1 la supera en 1 justo cuando $n$ es potencia de 2 ($n=2,4,8$). Derecha: con arreglos virtuales (se calcula $A[i]$ al vuelo, no hay memoria que alcance para $10^{18}$ elementos), el algoritmo 2 hace 61 comparaciones donde la mezcla hace $10^{18}$.*

**Por qué el algoritmo 1 pierde en las potencias de 2.** Su cota demostrada es $\lceil\log_2(n+1)\rceil+1$ y la de información $\lceil\log_2 n\rceil+1$. Los dos techos difieren exactamente cuando $n=2^k$ (ahí $n+1$ ya cruzó la potencia de 2): el algoritmo 1 hace una búsqueda binaria sobre los $n+1$ valores posibles de $i$, y esa búsqueda más la comparación final no cabe en el presupuesto de la cota cuando $n+1$ pasa a $2^k+1$. El algoritmo 2 no busca $i$: reduce directamente los $2n$ candidatos a la mitad, que es lo que la cota cuenta.

**Números concretos** (algoritmo 2, medidos sobre la entrada de peor caso, con arreglos virtuales; el algoritmo de mezcla hace $n$):

| $n$ | mezcla | descarte (medido) | cota | partición (cota demostrada) |
|---|---|---|---|---|
| $10^3$ | 1 000 | **11** | 11 | 11 |
| $10^6$ | 1 000 000 | **21** | 21 | 21 |
| $10^9$ | $10^9$ | **31** | 31 | 31 |
| $10^{12}$ | $10^{12}$ | **41** | 41 | 41 |
| $10^{18}$ | $10^{18}$ | **61** | 61 | 61 |

Salvo en las potencias de 2 los dos algoritmos son indistinguibles por conteo. La diferencia práctica es que el algoritmo 2 es *exactamente* óptimo y que su razonamiento es más corto de justificar (sin lemas sobre $Q$).

---

## 7. La cota como detector de errores (y lo que las pruebas no ven)

En las conferencias 2 a 5 se planta un error y se mide qué lo ve. Aquí hay dos.

### 7.1 "Ahorrar la última comparación"

Cuando queda un elemento por arreglo, parece innecesario compararlos: devolver `A[la]` y listo (`mediana_descarte_sin_final`). Ahorra una comparación y usa $\lceil\log_2 n\rceil$, **una menos que la cota**. Por el teorema de la sección 5, tiene que estar mal. Tres hechos:

- **Falla exactamente en la mitad de las intercalaciones**: $50{,}0\%$ para cada $n\le10$, recorriendo todas (el test lo comprueba hasta $n=8$).
- **El adversario da el contraejemplo sin correr nada.** Si un algoritmo para tras $\mathbf{traza}[:-1]$, hay dos entradas con el mismo recorrido y medianas distintas. Para $n=2$:

  | entrada | $A$ | $B$ | respuestas | mediana | el atajo devuelve |
  |---|---|---|---|---|---|
  | 1 | $[0,1]$ | $[2,3]$ | $A_1\le B_1$: sí | $1$ | $A[1]=1$ ✓ |
  | 2 | $[0,3]$ | $[1,2]$ | $A_1\le B_1$: sí | $1$ | $A[1]=3$ ✗ |

  Las dos hacen la misma única pregunta y reciben la misma respuesta, pero tienen salidas distintas ($A_2$ y $B_1$). (Un test lo hace para $n=2..6$ agrupando todas las intercalaciones por recorrido.)
- **Pasa en verde un generador que casi todos escribirían.** Con "todo $A$ antes que todo $B$" —la entrada *extrema*, la que uno escribe primero— el atajo devuelve la respuesta correcta siempre, hasta $n=10^{18}$, porque ahí $A[l_a]$ es el menor. Con todos los elementos iguales también pasa. Una batería con esos dos generadores no lo atrapa nunca.

La moraleja es la de la conferencia 5: *un algoritmo que hace menos trabajo que una cota demostrada está mal*, y la demostración del adversario dice qué entrada lo rompe.

### 7.2 "Comparar las dos medianas"

La intuición dice: compara los elementos centrales, $p=q=\lfloor m/2\rfloor-1$ (`mediana_descarte_p_igual_q`). Para $m$ par vale $p+q=m-2$ y el algoritmo es idéntico. Para $m$ impar, $p+q=m-3$, el invariante deja de valer y las ventanas ya no tienen el mismo largo que $m$.

| entradas | resultado |
|---|---|
| $n=1,2,4,8$: **todas** las intercalaciones | **0 fallos** |
| $n=2^k$ para $k\le10$: 200 aleatorias cada una | **0 fallos** |
| $n=3,5,7,9$ (impares): todas las intercalaciones | **fallos en el 100 %** |
| $n=6,10$ (pares, pero $m$ pasa por un impar) | fallos en el 100 % (medido aparte, no está en los tests) |

Una batería de pruebas con $n$ potencia de 2 —un tamaño tan natural de probar— lo da por bueno. **Leer el invariante** lo evita: pide $p+q=m-2$ y ahí se ve que la igualdad $p=q$ solo es posible si $m$ es par. Es la lección de la conferencia 3 (§5): leer la hipótesis de un teorema es leer la lista de casos que hay que probar.

---

## 8. Casos de prueba

`ej07_test.py` tiene **32 pruebas** (`python3 -m unittest ej07_test -v`, unos 7 segundos, sin dependencias). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestCasosAMano` | 2 | ejemplos chicos (intercalados, $A\prec B$, $B\prec A$, $n=1$, todo igual, empates), y la traza de la figura 1 (ventanas, comparaciones, respuesta $9$) |
| `TestExhaustivoDistintos` | 4 | **todas** las intercalaciones con $n\le9$ (hasta 48 620 por $n$) para los dos algoritmos; el invariante del algoritmo 2 vigilado en cada vuelta ($n\le8$); la partición hallada cumple (V); $Q$ es $V\cdots VF\cdots F$ |
| `TestConRepetidos` | 3 | **todos** los pares de arreglos con alfabeto chico (p. ej. $n=4$, valores $\{0,1,2\}$); 4000 aleatorios con $k\in\{1,2,3,10,1000\}$ valores distintos; invariante vigilado con empates |
| `TestGrandes` | 3 | $n=10^5$ aleatorio contra el oráculo; arreglos **virtuales** de $10^6$, $10^{12}$ y $10^{18}$ elementos; intercalados virtuales hasta $10^{15}$ |
| `TestCosto` | 6 | el algoritmo 2 nunca pasa de $\lceil\log_2 n\rceil+1$ y lo alcanza ($n\le10$ exhaustivo; peor caso exacto para $n<400$ y valores grandes); el algoritmo 1 alcanza $\lceil\log_2(n+1)\rceil+1$ y supera la cota de información solo si $n$ es potencia de 2; $n=1$; el logaritmo entero (`math.log2` falla en $2^{49}+1$, el entero no) |
| `TestLineaBase` | 2 | la mezcla es correcta y hace exactamente $n$ comparaciones en el peor caso |
| `TestCotaDeInformacion` | 5 | las $2n$ posiciones son posibles (construcción del lema 4, $n\le12$; enumeración, $n\le8$); el árbol del algoritmo 2 tiene exactamente $2n$ hojas distintas y altura $\lceil\log_2 2n\rceil$; es perfecto para $n=4$; **el óptimo por minimax es la cota** ($n\le5$) |
| `TestErroresPlantados` | 7 | el atajo usa $\text{cota}-1$ comparaciones; falla en exactamente la mitad de las intercalaciones; pasa con $A\prec B$ y con todo igual; existen dos entradas con el mismo recorrido y respuestas distintas; la variante $p=q$ pasa con $n=2^k$ y falla siempre con $n$ impar |

Dos pruebas fallaron al escribirlas, y los dos fallos eran de la *prueba*, no del código: comprobé la mediana comparando **valores**, pero con valores $0..2n-1$ el valor de la mediana es siempre $n-1$ y no distingue *qué elemento* es (el argumento del adversario necesita la *identidad* $A_i$ o $B_j$); y `math.ceil(math.log2(2**49 + 1))` da $49$ por redondeo cuando el entero exacto es $50$. El segundo es el mismo error de la conferencia 1 (la aritmética de punto flotante no sirve para contar): todo el código usa `(n - 1).bit_length()`.

---

## 9. Qué se lleva de este ejercicio

1. **El ciclo completo de las cinco preguntas** (C2): problema (con empates y modelo), dos algoritmos, correctitud con invariante y potencial (C3), costo exacto, y una cota (C5) que **coincide**: el ciclo se cierra en un número, $\lceil\log_2 2n\rceil$.
2. **La cota decide qué buscar.** Contar candidatos ($2n$) dice que hay que descartar *la mitad* en cada comparación, y de ahí sale el algoritmo 2. El algoritmo 1, que razona sobre $n+1$ posibles particiones, pierde una comparación porque cuenta mal lo que hay que averiguar.
3. **Óptimo no es "óptimo salvo constantes".** El minimax confirma, sin usar mis algoritmos, que no existe ninguno mejor para $n\le6$; el teorema lo extiende a todo $n$.
4. **Los generadores de pruebas importan.** El atajo de la última comparación pasa todo lo que sea "extremo" ($A\prec B$, todo igual); la variante $p=q$ pasa todo $n$ potencia de 2. La demostración y la cota dijeron dónde mirar antes de correr nada.

---

## Archivos de esta carpeta (ejercicio 7)

| archivo | contenido |
|---|---|
| `ejercicio-07.md` | este documento |
| `ej07_mediana.py` | los dos algoritmos, la línea base por mezcla, las dos variantes con error plantado, arreglos virtuales. `python3 ej07_mediana.py` imprime los conteos hasta $n=10^{18}$ |
| `ej07_optimo.py` | el óptimo exacto por minimax (`python3 ej07_optimo.py 5`) y la extracción del árbol de decisión |
| `ej07_test.py` | las 32 pruebas. `python3 -m unittest ej07_test -v` |
| `ej07_figuras.py` | genera las tres figuras (necesita `matplotlib`) |
| `ej07_fig1_traza.png` · `ej07_fig2_arbol_n4.png` · `ej07_fig3_cotas.png` | figuras 1, 2 y 3 |
