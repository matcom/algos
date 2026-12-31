# Pregunta 4: 

**[modelar]** Una **cobertura de vértices** es un conjunto que toca todas las aristas. Diseña una DP en $O(n)$ para la cobertura de vértices de peso mínimo en un árbol con pesos positivos: di el estado, la recurrencia y la demostración. ¿Qué relación hay entre tu respuesta y la de §3 sobre el mismo árbol? Demuéstrala.

---

## Modelo

Árbol $T$ con raíz 0, pesos $w(v) > 0$ y $\text{padre}(v) < v$, como en §2. $C \subseteq V$ es una **cobertura** si toda arista $uv$ tiene $u \in C$ o $v \in C$. Se busca la de peso mínimo. $T_v$ es el subárbol de $v$, y $w(X) = \sum_{x \in X} w(x)$.

## La DP: estado, recurrencia y demostración

**Estado.** Igual que en §3, lo que $T_v$ le tiene que contar a su padre es si $v$ está o no, porque eso decide si la arista $v\,\text{padre}(v)$ ya está cubierta desde abajo:

- $\text{den}(v)$ = peso de la mejor cobertura de $T_v$ que **contiene** a $v$;
- $\text{fue}(v)$ = peso de la mejor cobertura de $T_v$ que **no contiene** a $v$.

**Recurrencia.**

$$\text{den}(v) = w(v) + \sum_{c} \min\big(\text{den}(c), \text{fue}(c)\big), \qquad \text{fue}(v) = \sum_{c} \text{den}(c),$$

sumando sobre los hijos $c$ de $v$. En una hoja, $\text{den} = w(v)$ y $\text{fue} = 0$: la hoja sola no tiene aristas, y el conjunto vacío las cubre. La respuesta es $\min(\text{den}(0), \text{fue}(0))$. Se recorre de $n - 1$ a $0$, como en §3, y para reconstruir se baja desde la raíz: $v$ está en la cobertura si su padre no está (porque es obligatorio) o si $\text{den}(v) \le \text{fue}(v)$.

**Lema (la frontera).** Sea $v$ con hijos $c_1, \dots, c_k$. Las aristas de $T_v$ son las de cada $T_{c_i}$ más las aristas $v c_i$.

(a) Si $C$ cubre $T_v$, cada $C \cap T_{c_i}$ cubre $T_{c_i}$.

(b) Si $C_i$ cubre $T_{c_i}$ para cada $i$, la unión de los $C_i$ cubre las aristas internas de los subárboles. Le falta cubrir las aristas $v c_i$, que quedan cubiertas si se agrega $v$, o, sin $v$, si cada $c_i \in C_i$.

*Demostración.* (a) Cada arista de $T_{c_i}$ es una arista de $T_v$, cubierta por un extremo que está en $T_{c_i}$. (b) No hay aristas entre subárboles de hijos distintos, por el lema de la frontera de §4: en un árbol, una arista así cerraría un ciclo con $v$. $\square$

**Teorema.** Para todo $v$, $\text{den}(v)$ y $\text{fue}(v)$ son los pesos de las mejores coberturas de $T_v$ con $v$ y sin $v$.

*Demostración.* Por inducción sobre la altura. En una hoja es inmediato. Supongamos que vale para los hijos de $v$.

- **$\text{fue}(v)$.**
  - *Cota inferior:* si $C$ cubre $T_v$ y $v \notin C$, cada arista $v c_i$ obliga a que $c_i \in C$. Por (a), $C \cap T_{c_i}$ es una cobertura de $T_{c_i}$ que contiene a $c_i$, y por hipótesis pesa al menos $\text{den}(c_i)$. Como $v \notin C$, $w(C)$ es la suma de esas partes.
  - *Alcanzabilidad:* por (b), la unión de las mejores coberturas de cada $T_{c_i}$ con $c_i$ cubre $T_v$ sin usar $v$.
- **$\text{den}(v)$.**
  - *Cota inferior:* $C \cap T_{c_i}$ cubre $T_{c_i}$, con o sin $c_i$, así que pesa al menos $\min(\text{den}(c_i), \text{fue}(c_i))$; además se paga $w(v)$.
  - *Alcanzabilidad:* por (b), con $v$ en el conjunto, cada hijo puede usar su mejor opción. $\blacksquare$

Aquí el caso que obliga es el de **$v$ fuera**: entonces los hijos no quedan libres, sino obligados a estar. Es justo al revés que en §3, donde el caso libre era $v$ fuera. El error simétrico al de §5 sería escribir $\text{fue}(v) = \sum_c \min(\text{den}(c), \text{fue}(c))$, que deja aristas sin cubrir.

**Costo.** Cada vértice aparece una vez como hijo en cada suma: $O(n)$, igual que en §4.

## Relación con la respuesta de §3

**Teorema.** En cualquier grafo (en particular, en el árbol), $C$ es una cobertura si y solo si $V \setminus C$ es independiente. Por lo tanto,

$$\text{cobertura mínima} = w(V) - \text{independiente máximo}.$$

*Demostración.* $C$ no es cobertura $\iff$ hay una arista $uv$ con $u \notin C$ y $v \notin C$ $\iff$ hay una arista con los dos extremos en $V \setminus C$ $\iff$ $V \setminus C$ no es independiente. Entonces la función $C \mapsto V \setminus C$ es una biyección entre coberturas e independientes, y $w(C) = w(V) - w(V \setminus C)$. Minimizar el lado izquierdo es maximizar $w(V \setminus C)$. $\blacksquare$

La relación vale también vértice por vértice, con las tablas de las dos DP:

$$\text{den}(v) = w(T_v) - \text{no}(v), \qquad \text{fue}(v) = w(T_v) - \text{tom}(v).$$

Es el mismo complemento dentro de $T_v$: una cobertura de $T_v$ **con** $v$ corresponde a un independiente **sin** $v$, y al revés. También se demuestra por inducción, sustituyendo en las recurrencias. Por ejemplo, $\text{fue}(v) = \sum_c \text{den}(c) = \sum_c (w(T_c) - \text{no}(c)) = (w(T_v) - w(v)) - \sum_c \text{no}(c) = w(T_v) - \text{tom}(v)$, y $\text{den}(v) = w(v) + \sum_c \min\big(w(T_c) - \text{no}(c),\ w(T_c) - \text{tom}(c)\big) = w(v) + \sum_c \big(w(T_c) - \max(\text{tom}(c), \text{no}(c))\big) = w(T_v) - \text{no}(v)$.

**Ejemplo.** En el árbol del ejercicio 1 ($w(V) = 45$), la DP da $\text{den}(0) = 17$ y $\text{fue}(0) = 15$. La cobertura mínima pesa 15: es $\{1, 2, 4, 5, 7\}$, y la fuerza bruta lo confirma. Su complemento, $\{0, 3, 6, 8\}$, es justamente el independiente óptimo del ejercicio 1, de peso $30 = 45 - 15$. Además, $17 = 45 - 28$ y $15 = 45 - 30$, con los $\text{no}(0) = 28$ y $\text{tom}(0) = 30$ del ejercicio 1, como dice la identidad.

**Conclusión.** El estado es el mismo que en §3, el vértice y si está, pero ahora el caso "fuera" obliga a los hijos a estar, para cubrir sus aristas con el padre. La cobertura mínima es el complemento del independiente máximo, $w(V)$ menos la respuesta de §3, porque una arista sin cubrir es exactamente una arista con los dos extremos fuera.

## Código

`extra 04/generate.py` usa `hijos_de`, `conjunto_independiente` y `forma` del capítulo, y define `cobertura`, `reconstruir_cobertura` y una fuerza bruta. Comprueba con `assert`, en 600 árboles al azar (150 de cada una de las cuatro formas del capítulo, hasta 11 vértices, pesos de 1 a 9):

- que la DP coincide con la fuerza bruta;
- que la reconstrucción es una cobertura del peso correcto;
- que la cobertura mínima es igual a $w(V)$ menos el independiente máximo de §3.

También comprueba la identidad vértice por vértice en el árbol del ejercicio 1. La salida queda en `salida.txt`.

**`fig1_cobertura_y_complemento.png` (ejemplo).** El árbol del ejercicio 1. A la izquierda, la cobertura mínima en rojo, con $\text{den} \mid \text{fue}$ al lado de cada vértice. A la derecha, su complemento en verde, que es el independiente de peso 30.

**`fig2_complemento.png` (Relación con §3).** El esquema de la equivalencia: $C$ cubre todas las aristas si y solo si $V \setminus C$ es independiente, y los pesos suman $w(V)$.

**`fig3_identidad.png` (comprobación).** Para cada uno de los 600 árboles al azar, la cobertura mínima contra $w(V)$ menos el independiente máximo. Todos caen en la diagonal. Respalda la demostración, pero no la sustituye.
