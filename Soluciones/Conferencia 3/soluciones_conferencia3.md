# Conferencia 3: demostrar que un algoritmo es correcto — Soluciones de los ejercicios

Diseño y Análisis de Algoritmos · Ciencia de la Computación · MatCom · 2026

> **Cómo está hecho.** Leí las 13 páginas de la conferencia como imagen (figuras, trazas, listas de preferencias y fórmulas incluidas). Las soluciones usan las herramientas de la propia conferencia: invariante, potencial y primer fallo. Todo lo que se puede comprobar con código está comprobado con `verificacion_c3.py` (también va en el apéndice B, con su salida en el A). Las figuras están en `img/`; para verlas, deja esa carpeta junto al `.md`.
>
> **Convenciones.** Las instancias de emparejamiento se escriben con índices desde 1 ($a_1,\dots$; $b_1,\dots$). "Orden de preferencia" se escribe de mayor a menor preferencia: $b_1>b_2>b_3$ significa que prefiere $b_1$.

**Resumen de resultados**

| # | Resultado |
|---|---|
| 1 | La traza de Boyer-Moore sobre `C A B A A C A B A` termina con 4 parejas de distintos y una copia de `A`. El contador vale 0 en todos los pasos pares, y `A` sale como mayoría (5 de 9). |
| 2 | Misra-Gries: $k-1$ pares candidato-contador, invariante "el prefijo se parte en grupos de $k$ distintos más $c_e$ copias de cada candidato $e$". Hacen falta **dos pasadas**. Se cumple además $f-n/k\le c\le f$. |
| 3 | Con dos símbolos $c=\lvert\#a-\#b\rvert$ y el candidato es el más frecuente. El atajo es correcto allí y falla en el 38 % (3 símbolos), 60 % (4) y 72 % (5) de las cadenas de longitud $\le7$. |
| 4 | Instancia $A,B,C,D$ sin emparejamiento estable. Falla el invariante "un receptor comprometido no vuelve a quedar libre", que necesita proponentes y receptores como conjuntos separados. |
| 5 | Demostración: la pareja de Gale-Shapley de cada receptor es su **peor** pareja válida, usando estabilidad y optimalidad para los proponentes. |
| 6 | Instancia $3\times3$ con un ciclo de 4 reparaciones; instancia $4\times4$ en la que la regla determinista "reparar la pareja bloqueante menor" cicla con 6. |
| 7 | Con `lo = mid` el invariante sigue valiendo (parcialmente correcta) pero el potencial se atasca en 1 o 2: `[1,2]`, $x=2$ no termina. |
| 8 | Instancia $3\times3$ donde $b_1$ pasa de su 2.ª opción a su 1.ª mintiendo. En el 1.85 % de las 46 656 instancias algún receptor gana mintiendo; ningún proponente gana. |

---

## Ejercicio 1

**Enunciado.** Traza Boyer-Moore sobre `C A B A A C A B A` y escribe, después de cada paso, la partición en parejas y copias que promete el invariante.

**Convención.** Cuando $x\ne$ candidato y $c>0$, $x$ se empareja con la copia **más reciente** del candidato (la conferencia permite "una de las copias"; cualquier elección sirve). Escribo cada elemento con su posición, por ejemplo `C1`.

| paso | $x$ | candidato | $c$ | parejas de distintos | copias del candidato |
|---|---|---|---|---|---|
| 1 | C | C | 1 | — | C1 |
| 2 | A | – | 0 | (C1,A2) | — |
| 3 | B | B | 1 | (C1,A2) | B3 |
| 4 | A | – | 0 | (C1,A2) (B3,A4) | — |
| 5 | A | A | 1 | (C1,A2) (B3,A4) | A5 |
| 6 | C | – | 0 | (C1,A2) (B3,A4) (A5,C6) | — |
| 7 | A | A | 1 | (C1,A2) (B3,A4) (A5,C6) | A7 |
| 8 | B | – | 0 | (C1,A2) (B3,A4) (A5,C6) (A7,B8) | — |
| 9 | A | A | 1 | (C1,A2) (B3,A4) (A5,C6) (A7,B8) | A9 |

![Traza de Boyer-Moore sobre C A B A A C A B A](img/c3_ej1_traza.png)

**Lectura.**

- En cada fila, el prefijo es exactamente la unión disjunta de las parejas y las $c$ copias. Lo comprobé con `assert` en cada paso (parejas de elementos distintos, $c$ copias del candidato, todas las posiciones cubiertas una sola vez).
- Con $c=0$ (pasos pares) el candidato está "viejo": el invariante no dice nada de él, y el prefijo es solo parejas. Es la misma situación de la posición 4 de la figura 2 de la conferencia.
- Al final: $n=9$, $c=1$, luego $(9-1)/2=4$ parejas, como en la conclusión de la sección 4. `A` aparece una vez en cada una de las 4 parejas y una vez en la copia, $4+1=5$ veces, que es exactamente $\lvert\{A\}\rvert=5$ y coincide con la cota "a lo sumo $(n-c)/2$ veces en las parejas".
- Segunda pasada: $2\cdot5=10>9$, devuelve `A`.

---

## Ejercicio 2

**Enunciado.** Misra-Gries. Generaliza Boyer-Moore para encontrar todos los elementos que aparecen más de $n/k$ veces, usando $k-1$ pares candidato-contador. Enuncia el invariante, demuéstralo y di cuántas pasadas hacen falta.

### El algoritmo

Se guarda un conjunto $D$ de a lo sumo $k-1$ pares $(e,c_e)$ con $c_e\ge1$ y elementos $e$ distintos. Para cada $x$ del arreglo:

1. si $x$ ya está en $D$: $c_x\mathrel{+}=1$;
2. si no y $\lvert D\rvert<k-1$: se añade $(x,1)$;
3. si no ($\lvert D\rvert=k-1$ y $x\notin D$): se resta 1 a **todos** los contadores, se descartan los que llegan a 0, y $x$ se descarta.

Solo usa comparaciones por igualdad. Con $k=2$ es Boyer-Moore.

### Invariante

> **$I(i)$.** El prefijo $A[1..i]$ se puede partir en $g$ **grupos de $k$ elementos distintos entre sí**, más $c_e$ copias de $e$ por cada $(e,c_e)\in D$.

(Boyer-Moore es el caso $k=2$: los grupos son las parejas.)

**Inicialización.** El prefijo vacío tiene $g=0$ y $D=\emptyset$.

**Mantenimiento.** Supongamos $I(i)$ y procesemos $x=A[i+1]$:

- *Caso 1* ($x\in D$): la partición es la misma, con una copia más de $x$, y $c_x$ sube en 1.
- *Caso 2* ($x\notin D$, $\lvert D\rvert<k-1$): la partición es la misma, con una copia de $x$, que es lo que dice el nuevo par $(x,1)$.
- *Caso 3* ($x\notin D$, $\lvert D\rvert=k-1$): tomo una copia de cada uno de los $k-1$ candidatos (existe, porque todos los $c_e\ge1$) y $x$. Son $k$ elementos **distintos**: los candidatos lo son entre sí y $x\notin D$. Ese es un grupo nuevo, y a cada candidato le quedan $c_e-1$ copias, que es lo que hace el algoritmo. Los que quedan en 0 se descartan sin copias.

**Conclusión.** Al terminar, $n=kg+\sum_e c_e$, de donde $g\le n/k$. Sea $m$ un elemento con frecuencia $f_m$ y $c_m$ su contador ($c_m=0$ si $m\notin D$). En la partición, $m$ aparece a lo sumo una vez por grupo y exactamente $c_m$ veces entre las copias:
$$f_m\ \le\ g+c_m\ \le\ \frac nk+c_m .$$
Por tanto
$$\boxed{\,f_m-\frac nk\ \le\ c_m\ \le\ f_m\,}$$
y si $f_m>n/k$ entonces $c_m>0$, es decir, $m\in D$. **Todo elemento que aparece más de $n/k$ veces es uno de los $\le k-1$ candidatos.** ∎

### Lema para el invariante ejecutable

Un multiconjunto $S$ se parte en grupos de $k$ elementos distintos si y solo si $\lvert S\rvert$ es múltiplo de $k$ y ninguna multiplicidad supera $\lvert S\rvert/k$.

*Demostración.* ($\Rightarrow$) Cada grupo contiene un elemento a lo sumo una vez, así que su multiplicidad es $\le$ el número de grupos $=\lvert S\rvert/k$. ($\Leftarrow$) Por inducción sobre $g=\lvert S\rvert/k$. Si $g=0$, es trivial. Si $g\ge1$: hay al menos $k$ elementos distintos (cada uno aparece $\le g$ veces y suman $kg$). Elijo los $k$ de mayor multiplicidad y les quito una copia a cada uno. Un elemento de multiplicidad $g$ (la máxima permitida) hay a lo sumo $k$ (porque $g\cdot\#\le kg$) y todos están entre los elegidos, así que tras quitar la copia todas las multiplicidades son $\le g-1$, y se aplica la hipótesis de inducción. ∎

(Con $k=2$ es el lema de la sección 4 de la conferencia.)

### Número de pasadas

**Dos.** La primera calcula $D$. La segunda cuenta con exactitud la frecuencia de los $\le k-1$ elementos de $D$ y se queda con los que cumplen $kf>n$.

La segunda no sobra, por la misma razón que en Boyer-Moore: el teorema dice "si $f>n/k$, entonces está en $D$", no al revés. Ejemplo con $k=3$ y `A B C D`: tras la primera pasada $D=\{\text{D}:1\}$, pero `D` aparece una vez y $n/k=4/3$. Que un elemento sobreviva no certifica que sea frecuente.

Con una sola pasada y memoria $o(n)$ no se puede decidir exactamente (resultado conocido de complejidad de comunicación; no lo demuestro aquí).

**Costo.** Memoria $O(k)$ elementos y contadores. Tiempo $O(nk)$ comparaciones por igualdad (cada elemento se compara con los $\le k-1$ candidatos). Cada paso del caso 3 cuesta $O(k)$ pero consume $k$ elementos, así que no cambia el orden.

![Contador frente a frecuencia real](img/c3_ej2_misra_gries.png)

**Comprobación.** 8 000 flujos con $k\in\{2,3,4,5\}$ (163 470 prefijos): el invariante, la cota $f-n/k\le c\le f$ y "todo frecuente es candidato" se cumplieron sin fallos. También `k=3`, `AABACADAEAAFAGA` da $D=\{\text{A}:6\}$ con frecuentes $\{\text{A}\}$.

---

## Ejercicio 3

**Enunciado.** Demuestra que con un alfabeto de dos símbolos el contador final de Boyer-Moore es la diferencia entre las dos cuentas, y deduce que el atajo de la sección 5 nunca se equivoca en ese caso.

### El contador es la diferencia

Sea el alfabeto $\{a,b\}$ y $N_a,N_b$ las cuentas de cada símbolo en el prefijo procesado. Por el invariante de la sección 4, el prefijo se parte en $(i-c)/2$ parejas de elementos distintos más $c$ copias del candidato.

Con dos símbolos, **cada pareja de distintos es exactamente un $a$ y un $b$**, así que contribuye $0$ a $N_a-N_b$. Las $c$ copias son todas del candidato, y contribuyen $c$ a favor de su símbolo. Por tanto
$$\boxed{\,c=\lvert N_a-N_b\rvert\,}$$
y si $c>0$, el candidato es el símbolo **estrictamente** más frecuente. Si $c=0$, $N_a=N_b$. ∎

(La demostración directa por inducción sobre el paso a paso también sale: en la rama `x != candidato` con $c>0$, $x$ es necesariamente *el otro* símbolo, así que $\lvert N_a-N_b\rvert$ baja en 1, igual que $c$. Con tres símbolos esa frase es falsa: $x$ puede ser un tercero.)

### El atajo es correcto con dos símbolos

El atajo devuelve el candidato si $c>0$ y `None` si $c=0$.

- Si $c>0$: $N_{\text{cand}}-N_{\text{otro}}=c>0$ y $N_{\text{cand}}+N_{\text{otro}}=n$, luego $N_{\text{cand}}>n/2$: es mayoría y el atajo la devuelve.
- Si $c=0$: $N_a=N_b=n/2$, ningún símbolo supera $n/2$, no hay mayoría y `None` es correcto. (Con $n=0$ también.) ∎

![Contador y diferencia, y fallos del atajo](img/c3_ej3_binario.png)

### Con tres o más símbolos falla

El contraejemplo mínimo es `A B C` ($c=1$, candidato `C`, ninguno es mayoría): la demostración anterior no se aplica porque las parejas $(A,B)$ no son "un $a$ y un $b$".

**Comprobación exhaustiva:**

- Las 32 767 cadenas binarias de longitud $\le14$: $c=\lvert N_a-N_b\rvert$ siempre, el candidato es el más frecuente si $c>0$, y el atajo coincide con el oráculo siempre.
- Cadenas de longitud $\le7$ en las que el atajo falla:

| símbolos | fallos | de | % |
|---|---|---|---|
| 2 | 0 | 254 | 0.0 |
| 3 | 1 254 | 3 279 | 38.2 |
| 4 | 13 080 | 21 844 | 59.9 |
| 5 | 69 900 | 97 655 | 71.6 |

- Sobre $\{a,b,c\}$ hay exactamente 6 contraejemplos de longitud 3 (por ejemplo `abc`).

---

## Ejercicio 4

**Enunciado.** Compañeros de cuarto. Exhibe cuatro personas con preferencias tales que ningún emparejamiento de a dos sea estable. ¿En qué lugar del algoritmo de la sección 7 se usa que hay dos lados, y por qué no se puede aplicar tal cual con un solo grupo?

### Una instancia sin emparejamiento estable

Cuatro personas $A,B,C,D$. Las tres primeras forman un ciclo de preferencias y **todas ponen a $D$ última**:

| persona | preferencias |
|---|---|
| $A$ | $B>C>D$ |
| $B$ | $C>A>D$ |
| $C$ | $A>B>D$ |
| $D$ | $A>B>C$ (cualquiera) |

Hay exactamente 3 emparejamientos perfectos. Cada uno tiene una pareja bloqueante:

| emparejamiento | pareja bloqueante | por qué |
|---|---|---|
| $AD,\ BC$ | $(A,C)$ | $A$ prefiere $C$ a $D$ (su peor), y $C$ prefiere $A$ a $B$ |
| $BD,\ AC$ | $(A,B)$ | $A$ prefiere $B$ a $C$, y $B$ prefiere $A$ a $D$ |
| $CD,\ AB$ | $(B,C)$ | $B$ prefiere $C$ a $A$, y $C$ prefiere $B$ a $D$ |

Ninguno es estable. ∎

![Los tres emparejamientos y su pareja bloqueante](img/c3_ej4_companeros.png)

Comprobado por fuerza bruta. De paso: de los $6^4=1\,296$ perfiles de preferencias de 4 personas, **48 no tienen emparejamiento estable**.

### Dónde se usan los dos lados

El invariante de la sección 7 es: **un receptor, una vez comprometido, no vuelve a quedar libre, y su pareja solo mejora.** Se usa en dos sitios:

1. **Terminación con emparejamiento perfecto.** "Cada receptor recibió una propuesta y desde entonces está comprometido; los $n$ receptores están comprometidos con $n$ proponentes distintos, pero $a$ está libre, así que solo hay $n-1$ comprometidos". Cuenta dos conjuntos disjuntos del mismo tamaño $n$.
2. **Estabilidad.** "$b$ rechazó a $a$, y por el primer invariante la pareja de $b$ solo mejora". Usa que un receptor *solo recibe* propuestas y un proponente *solo propone*.

### Por qué no se puede aplicar tal cual con un solo grupo

Si cada persona puede proponer y recibir, un **proponente emparejado también recibe propuestas**. El invariante falla: si $x$ está comprometido con $y$ y llega alguien que $x$ prefiere, $x$ abandona a $y$, y $y$ vuelve a quedar libre sin haber mejorado. Probé exactamente esa adaptación sobre la instancia anterior:

| orden de ejecución | resultado |
|---|---|
| cola | la lista de $D$ se agota: $D$ propone a $A$, $B$, $C$ y los tres lo rechazan |
| pila | termina con $AC,\ BD$, que bloquea $(A,B)$ |
| azar (semillas 0, 1, 3) | termina con $AD,\ BC$, que bloquea $(A,C)$ |
| azar (semillas 2) | la lista de $D$ se agota |
| azar (semillas 4, 5) | termina con $AC,\ BD$, que bloquea $(A,B)$ |

En la ejecución con cola ocurre justo lo anterior: se forma $B$–$C$ (propone $C$ a $B$), luego $A$ propone a $C$, $C$ prefiere a $A$ y deja a $B$ libre. $B$ estaba comprometido y quedó libre, que es lo que el invariante prohíbe.

Estos resultados no son un error de la adaptación: como no existe emparejamiento estable, **todo** procedimiento que termine con un emparejamiento perfecto devuelve uno inestable. Que el corolario de la sección 8 ("toda instancia tiene uno") dependa de que haya dos lados es lo que el ejercicio quiere ver.

(Existe un algoritmo de Irving, de 1985, que decide en $O(n^2)$ si hay emparejamiento estable en esta versión, pero es otro algoritmo y queda fuera de la conferencia.)

---

## Ejercicio 5

**Enunciado.** Demuestra que Gale-Shapley le da a cada receptor su **peor** pareja válida.

Sea $M$ el emparejamiento que devuelve Gale-Shapley. Para un receptor $b$ sea $V(b)$ el conjunto de proponentes que son pareja válida de $b$ (los $a$ tales que algún emparejamiento estable contiene $(a,b)$).

> **Afirmación.** $M(b)\in V(b)$ y, para todo $a'\in V(b)$ con $a'\ne M(b)$, $b$ prefiere $a'$ a $M(b)$.

**Demostración.** Sea $a_0=M(b)$.

1. $M$ es estable (teorema de la sección 8) y contiene $(a_0,b)$, así que $a_0\in V(b)$.
2. Por el teorema de la sección 9, $M(a_0)=b=\text{mejor}(a_0)$: $b$ es la pareja válida preferida de $a_0$.
3. Sea $a'\in V(b)$, $a'\ne a_0$, y $M'$ un emparejamiento estable con $(a',b)\in M'$. Supongamos, para llegar a una contradicción, que $b$ prefiere $a_0$ a $a'$.
4. En $M'$, $a_0$ está con $b'=M'(a_0)$, y $b'\ne b$ porque $b$ está con $a'\ne a_0$. Pero $b'$ es una pareja válida de $a_0$ (aparece en un emparejamiento estable) distinta de $b=\text{mejor}(a_0)$. Como las preferencias son estrictas, **$a_0$ prefiere $b$ a $b'$**.
5. Entonces $(a_0,b)$ es una pareja bloqueante de $M'$: $a_0$ prefiere $b$ a su pareja $b'$, y $b$ prefiere $a_0$ a su pareja $a'$. Contradicción con que $M'$ es estable.

Luego $b$ prefiere todo $a'\in V(b)\setminus\{a_0\}$ a $a_0$, es decir, $a_0$ es la **peor** pareja válida de $b$. ∎

La demostración no repite el argumento del primer fallo: lo recibe empaquetado en el teorema de optimalidad de la sección 9.

### Comprobación

Para cada receptor, comparé su pareja en Gale-Shapley con su peor pareja válida, calculada enumerando todos los emparejamientos estables. Resultado: 300 de 300 instancias con $n=4$, 300 de 300 con $n=5$ y 60 de 60 con $n=6$.

En la instancia de la figura 4 (tres emparejamientos estables), la suma de lugares de cada lado (1 = su favorito) muestra el reparto:

| emparejamiento estable | proponentes | receptores |
|---|---|---|
| $a_1b_1,\ a_2b_2,\ a_3b_3$ (Gale-Shapley) | 3 | 9 |
| $a_1b_2,\ a_2b_3,\ a_3b_1$ | 6 | 6 |
| $a_1b_3,\ a_2b_1,\ a_3b_2$ | 9 | 3 |

![Reparto entre proponentes y receptores](img/c3_ej5_espectro.png)

Lo que gana un lado lo pierde el otro. Quien propone decide quién gana.

---

## Ejercicio 6

**Enunciado.** Construye una instancia y un emparejamiento inicial en los que la reparación local de la sección 6 vuelva a un emparejamiento que ya visitó.

**La reparación.** Dada una pareja bloqueante $(a,b)$, con $b'$ la pareja actual de $a$ y $a'$ la de $b$: se empareja $a$ con $b$, y $a'$ con $b'$.

### Instancia $3\times3$

| proponente | preferencias | receptor | preferencias |
|---|---|---|---|
| $a_1$ | $b_1>b_2>b_3$ | $b_1$ | $a_3>a_1>a_2$ |
| $a_2$ | $b_1>b_2>b_3$ | $b_2$ | $a_1>a_3>a_2$ |
| $a_3$ | $b_2>b_1>b_3$ | $b_3$ | $a_1>a_2>a_3$ |

Emparejamiento inicial: $M_1=\{a_1b_1,\ a_2b_2,\ a_3b_3\}$. Elijo en cada paso una de las parejas bloqueantes de ese momento (todas verificadas con la definición):

| emparejamiento | parejas bloqueantes | se repara | resultado |
|---|---|---|---|
| $M_1=\{a_1b_1,\ a_2b_2,\ a_3b_3\}$ | $(a_3,b_1),\ (a_3,b_2)$ | $(a_3,b_1)$ | $M_2=\{a_1b_3,\ a_2b_2,\ a_3b_1\}$ |
| $M_2$ | $(a_1,b_2),\ (a_3,b_2)$ | $(a_3,b_2)$ | $M_3=\{a_1b_3,\ a_2b_1,\ a_3b_2\}$ |
| $M_3$ | $(a_1,b_1),\ (a_1,b_2)$ | $(a_1,b_2)$ | $M_4=\{a_1b_2,\ a_2b_1,\ a_3b_3\}$ |
| $M_4$ | $(a_1,b_1),\ (a_3,b_1)$ | $(a_1,b_1)$ | $M_1$ |

Tras 4 reparaciones se vuelve a $M_1$, **un emparejamiento ya visitado**. ∎

![Ciclo de 4 reparaciones](img/c3_ej6_ciclo.png)

Observaciones:

- La reparación elimina la pareja bloqueante elegida, pero crea otras: **el número de parejas bloqueantes es 2 en los cuatro emparejamientos del ciclo**, así que no hay un potencial "número de bloqueantes".
- La instancia sí tiene emparejamientos estables ($\{a_1b_1,\ a_2b_3,\ a_3b_2\}$, que es el de Gale-Shapley, y $\{a_1b_2,\ a_2b_3,\ a_3b_1\}$), pero el ciclo no pasa por ninguno.
- Hay 648 de las 46 656 instancias $3\times3$ con algún ciclo en el grafo de reparaciones (cadena de reparaciones válidas que vuelve al punto de partida), y en las 648 la longitud mínima del ciclo es 4.

### Una regla determinista que cicla para siempre ($4\times4$)

El ciclo anterior depende de elegir bien la pareja bloqueante. Con $n=4$ hay instancias en las que una regla fija, **"reparar siempre la pareja bloqueante menor $(a,b)$"**, ya cicla:

| proponente | preferencias | receptor | preferencias |
|---|---|---|---|
| $a_1$ | $b_1>b_4>b_2>b_3$ | $b_1$ | $a_2>a_4>a_1>a_3$ |
| $a_2$ | $b_2>b_1>b_4>b_3$ | $b_2$ | $a_1>a_2>a_3>a_4$ |
| $a_3$ | $b_4>b_2>b_3>b_1$ | $b_3$ | $a_2>a_4>a_3>a_1$ |
| $a_4$ | $b_1>b_3>b_2>b_4$ | $b_4$ | $a_4>a_1>a_3>a_2$ |

Desde $\{a_1b_4,\ a_2b_2,\ a_3b_1,\ a_4b_3\}$ la regla produce, tras 6 reparaciones, otra vez el mismo emparejamiento:

| emparejamiento | repara |
|---|---|
| $a_1b_4,\ a_2b_2,\ a_3b_1,\ a_4b_3$ | $(a_1,b_1)$ |
| $a_1b_1,\ a_2b_2,\ a_3b_4,\ a_4b_3$ | $(a_4,b_1)$ |
| $a_1b_3,\ a_2b_2,\ a_3b_4,\ a_4b_1$ | $(a_1,b_2)$ |
| $a_1b_2,\ a_2b_3,\ a_3b_4,\ a_4b_1$ | $(a_1,b_4)$ |
| $a_1b_4,\ a_2b_3,\ a_3b_2,\ a_4b_1$ | $(a_2,b_1)$ |
| $a_1b_4,\ a_2b_1,\ a_3b_2,\ a_4b_3$ | $(a_2,b_2)$ |

(Con $n=3$, esta misma regla no cicla en ninguna de las $46\,656\cdot6$ combinaciones instancia–inicio, según el script; en una búsqueda aparte, que no incluí en él, tampoco ciclaron otras cuatro reglas que probé. Con $n=3$ el ciclo exige elegir la pareja bloqueante a mano.)

---

## Ejercicio 7

**Enunciado.** Escribe la búsqueda binaria con el invariante de la sección 1. Después cambia `lo = mid + 1` por `lo = mid`, encuentra una entrada donde no termina y di en qué paso deja de bajar el potencial `hi - lo`.

### La búsqueda binaria

**Especificación.** Precondición: $A$ ordenado de menor a mayor. Postcondición: devuelve $i$ con $A[i]=x$, o $-1$ si $x\notin A$.

```python
def busqueda_binaria(A, x):
    lo, hi = 0, len(A) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if A[mid] == x:
            return mid
        elif A[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
```

**Invariante $I$.** Si $x$ está en $A$, entonces está en $A[lo..hi]$.

- *Inicialización.* $lo=0$, $hi=n-1$: el intervalo es todo $A$.
- *Mantenimiento.* Como $lo\le mid\le hi$: si $A[mid]=x$ se devuelve, y la salida es correcta. Si $A[mid]<x$, por estar $A$ ordenado, $A[i]\le A[mid]<x$ para todo $i\le mid$, así que $x$ no está en $A[lo..mid]$; si estaba en $A[lo..hi]$, está en $A[mid+1..hi]$, que es el nuevo intervalo. El caso $A[mid]>x$ es simétrico.
- *Conclusión.* Al salir del ciclo, $lo>hi$: el intervalo es vacío, y por $I$ $x\notin A$. Devolver $-1$ es correcto.

Es la **correctitud parcial**.

**Potencial.** $\Phi=hi-lo+1$ (tamaño del intervalo; es $\ge1$ mientras el ciclo corre). En cada vuelta:

- si `lo = mid + 1`: $\Phi'=hi-mid\le hi-lo=\Phi-1$, pues $mid\ge lo$;
- si `hi = mid - 1`: $\Phi'=mid-lo\le hi-lo=\Phi-1$, pues $mid\le hi$.

$\Phi$ es un entero que baja en cada vuelta, así que el ciclo termina. De hecho $\Phi'\le\lfloor\Phi/2\rfloor$ (porque $mid-lo=\lfloor(\Phi-1)/2\rfloor$ y $hi-mid=\lfloor\Phi/2\rfloor$), luego hay a lo sumo $\lfloor\log_2 n\rfloor+1$ vueltas. Es la **terminación**.

### La mutación `lo = mid`

```python
        elif A[mid] < x:
            lo = mid          # antes: mid + 1
```

- **El invariante sigue valiendo.** El nuevo intervalo $[mid,hi]$ contiene al anterior $[mid+1,hi]$, así que $I$ se mantiene. El programa sigue siendo **parcialmente correcto**: si termina, la respuesta es correcta.
- **El potencial deja de bajar.** Con `lo = mid`, $\Phi'=hi-mid+1=\Phi-(mid-lo)$. El potencial baja *solo si* $mid>lo$. Como $mid=\lfloor(lo+hi)/2\rfloor$, se tiene $mid=lo$ exactamente cuando $hi-lo\in\{0,1\}$, es decir **cuando $\Phi\in\{1,2\}$**. Si en ese paso $A[mid]<x$, `lo` y `hi` no cambian, el estado se repite y el ciclo es infinito.

**Entradas donde no termina:**

- $A=[1]$, $x=2$: $lo=hi=0$, $mid=0$, $A[0]=1<2$, `lo = 0`. Se repite el estado $(0,0)$ siempre.
- $A=[1,2]$, $x=2$: $lo=0$, $hi=1$, $mid=0$, $A[0]=1<2$, `lo = 0`. Atascada con $\Phi=2$ **aunque $x$ está en el arreglo**.

![Potencial de la búsqueda correcta y de la mutante](img/c3_ej7_potencial.png)

Sobre $A=0..15$ y $x=15$ el potencial de la versión correcta es $16,8,4,2,1$ y el de la mutante es $16,9,5,3,2,2,2,\dots$ (se atasca en $\Phi=2$ cuando $lo=14$, $hi=15$).

### Comprobación

Probé 1 260 entradas (arreglos ordenados de longitud $\le6$ con valores $0..3$, y $x\in\{-1,\dots,4\}$):

- Versión correcta: 0 respuestas incorrectas, con el invariante y la bajada de $\Phi$ comprobados con `assert` en cada vuelta.
- Versión mutante: **518 entradas no terminan**, y en las **742 que terminan las 742 dan la respuesta correcta**.

Es lo que dice la sección 1: parcialmente correcta no implica que termine.

---

## Ejercicio 8

**Enunciado.** Un receptor miente sobre sus preferencias. Construye una instancia de $3\times3$ en la que, con Gale-Shapley, consigue una pareja mejor que diciendo la verdad.

### Instancia

| proponente | preferencias | receptor | preferencias reales |
|---|---|---|---|
| $a_1$ | $b_1>b_2>b_3$ | $b_1$ | $a_3>a_1>a_2$ |
| $a_2$ | $b_1>b_2>b_3$ | $b_2$ | $a_1>a_3>a_2$ |
| $a_3$ | $b_2>b_1>b_3$ | $b_3$ | $a_1>a_2>a_3$ |

(Es la misma instancia del ejercicio 6.)

**Diciendo la verdad** ($a_3>a_1>a_2$), con la estrategia de cola:

| paso | propone | a | tenía | se queda con |
|---|---|---|---|---|
| 1 | $a_1$ | $b_1$ | — | $a_1$ |
| 2 | $a_2$ | $b_1$ | $a_1$ | $a_1$ |
| 3 | $a_3$ | $b_2$ | — | $a_3$ |
| 4 | $a_2$ | $b_2$ | $a_3$ | $a_3$ |
| 5 | $a_2$ | $b_3$ | — | $a_2$ |

Resultado: $a_1b_1,\ a_2b_3,\ a_3b_2$. **$b_1$ queda con $a_1$**, su segunda opción.

**Mintiendo**: $b_1$ declara $a_3>a_2>a_1$ (los demás dicen la verdad):

| paso | propone | a | tenía | se queda con |
|---|---|---|---|---|
| 1 | $a_1$ | $b_1$ | — | $a_1$ |
| 2 | $a_2$ | $b_1$ | $a_1$ | $a_2$ |
| 3 | $a_3$ | $b_2$ | — | $a_3$ |
| 4 | $a_1$ | $b_2$ | $a_3$ | $a_1$ |
| 5 | $a_3$ | $b_1$ | $a_2$ | $a_3$ |
| 6 | $a_2$ | $b_2$ | $a_1$ | $a_1$ |
| 7 | $a_2$ | $b_3$ | — | $a_2$ |

Resultado: $a_1b_2,\ a_2b_3,\ a_3b_1$. **$b_1$ queda con $a_3$**, su **primera** opción real. ∎

![b1 con la verdad y con la mentira](img/c3_ej8_mentira.png)

### Por qué funciona

La instancia tiene dos emparejamientos estables con las preferencias reales: $\{a_1b_1,\ a_2b_3,\ a_3b_2\}$ y $\{a_1b_2,\ a_2b_3,\ a_3b_1\}$. Gale-Shapley devuelve el primero, que es el óptimo para los proponentes y el peor para $b_1$ (ejercicio 5: $b_1$ recibe su peor pareja válida, $a_1$).

Con la mentira, $b_1$ "usa a $a_2$ de carnada": al declarar $a_2>a_1$ rechaza a $a_1$ cuando propone $a_2$. $a_1$ sigue por su lista, propone a $b_2$ y desplaza a $a_3$ (porque $b_2$ prefiere $a_1$). $a_3$, que quedó libre, propone a $b_1$, y $b_1$ declaró a $a_3$ en primer lugar. El resultado es **el otro emparejamiento estable de la instancia real**, el que es mejor para $b_1$.

### Comprobación sobre todas las instancias $3\times3$

Enumeré las $6^6=46\,656$ instancias, y para cada una todas las listas alternativas de cada agente:

- Instancias en las que **algún receptor mejora mintiendo: 864** (1.85 %).
- Instancias en las que **algún proponente mejora mintiendo: 0**, lo que coincide con el teorema de Dubins y Freedman citado en el enunciado (para $n=3$).

---

## Apéndice A: salida completa de `verificacion_c3.py`

```text
=== Ej. 1: traza de Boyer-Moore sobre C A B A A C A B A ===
paso 1: x=C  candidato=C c=1   parejas: ninguna   copias: C1
paso 2: x=A  candidato=– c=0   parejas: (C1,A2)   copias: ninguna
paso 3: x=B  candidato=B c=1   parejas: (C1,A2)   copias: B3
paso 4: x=A  candidato=– c=0   parejas: (C1,A2) (B3,A4)   copias: ninguna
paso 5: x=A  candidato=A c=1   parejas: (C1,A2) (B3,A4)   copias: A5
paso 6: x=C  candidato=– c=0   parejas: (C1,A2) (B3,A4) (A5,C6)   copias: ninguna
paso 7: x=A  candidato=A c=1   parejas: (C1,A2) (B3,A4) (A5,C6)   copias: A7
paso 8: x=B  candidato=– c=0   parejas: (C1,A2) (B3,A4) (A5,C6) (A7,B8)   copias: ninguna
paso 9: x=A  candidato=A c=1   parejas: (C1,A2) (B3,A4) (A5,C6) (A7,B8)   copias: A9
segunda pasada: A (A aparece 5 veces de 9 )

=== Ej. 2: Misra-Gries ===
8000 flujos, 163470 prefijos: invariante, cota f - n/k <= c <= f, y 'todo frecuente es candidato' comprobados sin fallos
k=3, A = A B C D  ->  contadores tras la 1.ª pasada: {'D': 1}   frecuentes reales: set()
k=3, A = AABACADAEAAFAGA -> {'A': 6}  frecuentes: {'A'}

=== Ej. 3: alfabeto binario ===
32767 cadenas binarias de longitud <= 14: c = |#a - #b|, el candidato es el símbolo más frecuente si c > 0, y el atajo coincide siempre con el oráculo
  alfabeto de 2 símbolos, longitud <= 7: el atajo falla en 0 de 254 (0.0 %)
  alfabeto de 3 símbolos, longitud <= 7: el atajo falla en 1254 de 3279 (38.2 %)
  alfabeto de 4 símbolos, longitud <= 7: el atajo falla en 13080 de 21844 (59.9 %)
  alfabeto de 5 símbolos, longitud <= 7: el atajo falla en 69900 de 97655 (71.6 %)
  contraejemplos de longitud 3 sobre {a,b,c}: 6 (p. ej. abc)

=== Ej. 4: compañeros de cuarto ===
  A: B > C > D
  B: C > A > D
  C: A > B > D
  D: A > B > C
  emparejamiento A–B C–D -> pareja bloqueante: ['BC']
  emparejamiento A–C B–D -> pareja bloqueante: ['AB']
  emparejamiento A–D B–C -> pareja bloqueante: ['AC']
  perfiles de 4 personas sin emparejamiento estable: 48 de 1296
  Gale-Shapley 'tal cual' con un solo grupo sobre esta instancia:
     cola 0: lista de D agotada  
     pila 0: terminó  AC BD  bloquea: ['AB']
     azar 0: terminó  AD BC  bloquea: ['AC']
     azar 1: terminó  AD BC  bloquea: ['AC']
     azar 2: lista de D agotada  
     azar 3: terminó  AD BC  bloquea: ['AC']
     azar 4: terminó  AC BD  bloquea: ['AB']
     azar 5: terminó  AC BD  bloquea: ['AB']

=== Ej. 5: peor pareja válida del receptor ===
  n=4: 300 de 300 instancias: cada receptor queda con su peor pareja válida
  n=5: 300 de 300 instancias: cada receptor queda con su peor pareja válida
  n=6: 60 de 60 instancias: cada receptor queda con su peor pareja válida
  a1–b1 a2–b2 a3–b3   suma de lugares: proponentes 3, receptores 9
  a1–b2 a2–b3 a3–b1   suma de lugares: proponentes 6, receptores 6
  a1–b3 a2–b1 a3–b2   suma de lugares: proponentes 9, receptores 3

=== Ej. 6: ciclo de la reparación local ===
  instancia 3x3 (1-indexada):
    a1: b1 > b2 > b3
    a2: b1 > b2 > b3
    a3: b2 > b1 > b3
    b1: a3 > a1 > a2
    b2: a1 > a3 > a2
    b3: a1 > a2 > a3
  ciclo de 4 reparaciones (cada una elimina la pareja bloqueante elegida):
    a1–b1 a2–b2 a3–b3   bloqueantes [('a3', 'b1'), ('a3', 'b2')]   se repara (a3,b1)  ->  a1–b3 a2–b2 a3–b1
    a1–b3 a2–b2 a3–b1   bloqueantes [('a1', 'b2'), ('a3', 'b2')]   se repara (a3,b2)  ->  a1–b3 a2–b1 a3–b2
    a1–b3 a2–b1 a3–b2   bloqueantes [('a1', 'b1'), ('a1', 'b2')]   se repara (a1,b2)  ->  a1–b2 a2–b1 a3–b3
    a1–b2 a2–b1 a3–b3   bloqueantes [('a1', 'b1'), ('a3', 'b1')]   se repara (a1,b1)  ->  a1–b1 a2–b2 a3–b3
  emparejamientos estables de la instancia: ['a1–b1 a2–b3 a3–b2', 'a1–b2 a2–b3 a3–b1'] | Gale-Shapley: a1–b1 a2–b3 a3–b2
  instancia 4x4 con regla determinista 'reparar siempre la pareja bloqueante menor (a,b)':
    tras 6 reparaciones vuelve a a1–b4 a2–b2 a3–b1 a4–b3 (el inicial era a1–b4 a2–b2 a3–b1 a4–b3):
      a1–b4 a2–b2 a3–b1 a4–b3   repara (a1,b1)
      a1–b1 a2–b2 a3–b4 a4–b3   repara (a4,b1)
      a1–b3 a2–b2 a3–b4 a4–b1   repara (a1,b2)
      a1–b2 a2–b3 a3–b4 a4–b1   repara (a1,b4)
      a1–b4 a2–b3 a3–b2 a4–b1   repara (a2,b1)
      a1–b4 a2–b1 a3–b2 a4–b3   repara (a2,b2)
  n=3, las 46656 instancias (1 s): 648 tienen algún ciclo de reparaciones; longitud mínima del ciclo -> {4: 648}
  n=3, regla 'reparar la pareja bloqueante menor (a,b)': 0 combinaciones (instancia, inicio) que ciclan

=== Ej. 7: búsqueda binaria ===
  1260 entradas (arreglos ordenados de longitud <= 6, valores 0..3, x en -1..4):
    versión correcta: 0 respuestas incorrectas, invariante y potencial vigilados en cada vuelta
    versión lo = mid: 518 entradas no terminan; en las 742 que sí terminan 742 dan la respuesta correcta
    ejemplos que no terminan: [([0], 1), ([0], 2), ([0], 3), ([0], 4)]
    A=[1,2], x=2 con lo = mid: ('NO TERMINA', 6) [(0, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 2)]
    A=[1], x=2 con lo = mid: ('NO TERMINA', 6) [(0, 0, 1), (0, 0, 1), (0, 0, 1)]
    A=0..15, x=15, correcta: (15, 4) [16, 8, 4, 2, 1]
    A=0..15, x=15, lo = mid : ('NO TERMINA', 9) [16, 9, 5, 3, 2, 2, 2, 2, 2]

=== Ej. 8: un receptor miente ===
  a1: b1 > b2 > b3
  a2: b1 > b2 > b3
  a3: b2 > b1 > b3
  b1: a3 > a1 > a2
  b2: a1 > a3 > a2
  b3: a1 > a2 > a3
  b1 dice la verdad:
    1: a1 -> b1 (tenía —, se queda con a1)
    2: a2 -> b1 (tenía a1, se queda con a1)
    3: a3 -> b2 (tenía —, se queda con a3)
    4: a2 -> b2 (tenía a3, se queda con a3)
    5: a2 -> b3 (tenía —, se queda con a2)
    resultado: a1–b1 a2–b3 a3–b2
  b1 miente y declara: a3 > a2 > a1:
    1: a1 -> b1 (tenía —, se queda con a1)
    2: a2 -> b1 (tenía a1, se queda con a2)
    3: a3 -> b2 (tenía —, se queda con a3)
    4: a1 -> b2 (tenía a3, se queda con a1)
    5: a3 -> b1 (tenía a2, se queda con a3)
    6: a2 -> b2 (tenía a1, se queda con a1)
    7: a2 -> b3 (tenía —, se queda con a2)
    resultado: a1–b2 a2–b3 a3–b1
  b1 consigue a1 diciendo la verdad y a3 mintiendo; su lista real es a3 > a1 > a2
  Enumeración de las 46656 instancias 3x3 (12 s):
    instancias donde algún receptor mejora mintiendo: 864 (1.85 %)
    instancias donde algún proponente mejora mintiendo: 0

figuras escritas en /mnt/user-data/outputs/img
```

## Apéndice B: código completo (`verificacion_c3.py`)

```python
"""Verificación numérica y figuras de los ejercicios de la Conferencia 3.

Uso:  python3 verificacion_c3.py        (escribe las figuras en ./img/)
"""
import math
import os
import random
import time
from collections import Counter, deque
from itertools import combinations, permutations, product

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Rectangle

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
os.makedirs(IMG, exist_ok=True)
AZ, NA, RJ, GR = "#1f77b4", "#d95f02", "#c0143c", "#666666"


# ======================================================================
#  Código de la conferencia (secciones 3, 4, 5, 7, 8 y 9)
# ======================================================================
def mayoria(A):
    candidato, c = None, 0
    for x in A:
        if c == 0:
            candidato, c = x, 1
        elif x == candidato:
            c += 1
        else:
            c -= 1
    return candidato if 2 * A.count(candidato) > len(A) else None


def primera_pasada(A):
    candidato, c = None, 0
    for x in A:
        if c == 0:
            candidato, c = x, 1
        elif x == candidato:
            c += 1
        else:
            c -= 1
    return candidato, c


def mayoria_atajo(A):
    candidato, c = primera_pasada(A)
    return candidato if c > 0 else None


def oraculo(A):
    for x, k in Counter(A).items():
        if 2 * k > len(A):
            return x
    return None


def gale_shapley(pref_a, pref_b, orden="cola", semilla=0, traza=None):
    n = len(pref_a)
    rango = [[0] * n for _ in range(n)]
    for b in range(n):
        for lugar, a in enumerate(pref_b[b]):
            rango[b][a] = lugar
    siguiente = [0] * n
    pareja_de_b = [None] * n
    libres = deque(range(n))
    azar = random.Random(semilla)
    propuestas = 0
    while libres:
        if orden == "azar":
            libres.rotate(azar.randrange(len(libres)))
        a = libres.popleft() if orden == "cola" else libres.pop()
        b = pref_a[a][siguiente[a]]
        siguiente[a] += 1
        propuestas += 1
        actual = pareja_de_b[b]
        if actual is None:
            pareja_de_b[b] = a
        elif rango[b][a] < rango[b][actual]:
            pareja_de_b[b] = a
            libres.append(actual)
        else:
            libres.append(a)
        if traza is not None:
            traza.append((a, b, actual, pareja_de_b[b]))
    M = [None] * n
    for b, a in enumerate(pareja_de_b):
        M[a] = b
    return M, propuestas


def pares_bloqueantes(M, pref_a, pref_b):
    pareja_de_b = {b: a for a, b in enumerate(M)}
    return [(a, b) for a in range(len(M)) for b in range(len(M))
            if b != M[a]
            and pref_a[a].index(b) < pref_a[a].index(M[a])
            and pref_b[b].index(a) < pref_b[b].index(pareja_de_b[b])]


def instancia(n, rng):
    return ([rng.sample(range(n), n) for _ in range(n)],
            [rng.sample(range(n), n) for _ in range(n)])


def todos_estables(pref_a, pref_b):
    n = len(pref_a)
    return [list(M) for M in permutations(range(n))
            if not pares_bloqueantes(list(M), pref_a, pref_b)]


def nom_a(i):
    return f"a{i + 1}"


def nom_b(i):
    return f"b{i + 1}"


def mostrar(M):
    return " ".join(f"{nom_a(a)}–{nom_b(b)}" for a, b in enumerate(M))


# ======================================================================
#  Ejercicio 1: traza de Boyer-Moore con la partición explícita
# ======================================================================
def traza_bm(A):
    cand, c = None, 0
    copias, parejas, filas = [], [], []
    for i, x in enumerate(A, 1):
        if c == 0:
            cand, c = x, 1
            copias = [i]
        elif x == cand:
            c += 1
            copias.append(i)
        else:
            j = copias.pop()                    # se empareja con la última copia
            parejas.append((j, i))
            c -= 1
        # el invariante, comprobado en cada paso
        assert len(copias) == c and all(A[p - 1] == cand for p in copias)
        assert all(A[p - 1] != A[q - 1] for p, q in parejas)
        assert sorted([p for pq in parejas for p in pq] + copias) == list(range(1, i + 1))
        filas.append((i, x, cand if c > 0 else "–", c, list(parejas), list(copias)))
    return filas


def e1():
    print("=== Ej. 1: traza de Boyer-Moore sobre C A B A A C A B A ===")
    A = list("CABAACABA")
    filas = traza_bm(A)
    for i, x, cand, c, parejas, copias in filas:
        pp = " ".join(f"({A[j - 1]}{j},{A[k - 1]}{k})" for j, k in parejas) or "ninguna"
        cc = " ".join(f"{A[p - 1]}{p}" for p in copias) or "ninguna"
        print(f"paso {i}: x={x}  candidato={cand} c={c}   parejas: {pp}   copias: {cc}")
    print("segunda pasada:", mayoria(A), "(A aparece", A.count("A"), "veces de", len(A), ")\n")
    return A, filas


# ======================================================================
#  Ejercicio 2: Misra-Gries
# ======================================================================
def se_parte_en_grupos(S, k):
    """S se parte en grupos de k elementos distintos <=> |S| múltiplo de k y
    ninguna multiplicidad supera |S|/k."""
    return len(S) % k == 0 and all(k * m <= len(S) for m in Counter(S).values())


def misra_gries(A, k, vigilar=False):
    cands = []                                   # lista de [elemento, contador]; solo usa ==
    for i, x in enumerate(A, 1):
        for par in cands:
            if par[0] == x:
                par[1] += 1
                break
        else:
            if len(cands) < k - 1:
                cands.append([x, 1])
            else:                                # k elementos distintos: se cancelan
                for par in cands:
                    par[1] -= 1
                cands = [p for p in cands if p[1] > 0]
        if vigilar:
            resto = Counter(A[:i])
            for e, c in cands:
                resto[e] -= c
            assert all(v >= 0 for v in resto.values()) and len(cands) <= k - 1
            assert se_parte_en_grupos(list(resto.elements()), k)
    return {e: c for e, c in cands}


def frecuentes(A, k):
    cand = misra_gries(A, k)                                   # primera pasada
    return {x for x in cand if k * A.count(x) > len(A)}       # segunda pasada


def e2():
    print("=== Ej. 2: Misra-Gries ===")
    random.seed(4)
    prefijos, flujos = 0, 0
    puntos = []
    for k in (2, 3, 4, 5):
        for _ in range(2000):
            s, n = random.randint(2, 8), random.randint(1, 40)
            A = random.choices(range(s), weights=[1 / (j + 1) for j in range(s)], k=n)
            cont = misra_gries(A, k, vigilar=True)
            prefijos += n
            flujos += 1
            f = Counter(A)
            for x, fx in f.items():
                c = cont.get(x, 0)
                assert fx - n / k <= c <= fx
                if k * fx > n:
                    assert x in cont
            assert frecuentes(A, k) == {x for x, fx in f.items() if k * fx > n}
    print(f"{flujos} flujos, {prefijos} prefijos: invariante, cota f - n/k <= c <= f, y "
          "'todo frecuente es candidato' comprobados sin fallos")
    print("k=3, A = A B C D  ->  contadores tras la 1.ª pasada:", misra_gries(list("ABCD"), 3),
          "  frecuentes reales:", frecuentes(list("ABCD"), 3))
    A = list("AABACADAEAAFAGA")
    print("k=3, A =", "".join(A), "->", misra_gries(A, 3), " frecuentes:", frecuentes(A, 3))
    for _ in range(300):
        k, n = 4, 200
        A = random.choices(range(10), weights=[1 / (j + 1) ** 1.2 for j in range(10)], k=n)
        cont = misra_gries(A, k)
        for x, fx in Counter(A).items():
            puntos.append((fx / n, cont.get(x, 0) / n))
    print()
    return puntos


# ======================================================================
#  Ejercicio 3: alfabeto binario
# ======================================================================
def e3():
    print("=== Ej. 3: alfabeto binario ===")
    total = 0
    for L in range(0, 15):
        for s in product("ab", repeat=L):
            A = list(s)
            cand, c = primera_pasada(A)
            na, nb = A.count("a"), A.count("b")
            assert c == abs(na - nb)
            if c > 0:
                assert cand == ("a" if na > nb else "b")
            assert mayoria_atajo(A) == oraculo(A)
            total += 1
    print(f"{total} cadenas binarias de longitud <= 14: c = |#a - #b|, el candidato es el símbolo más "
          "frecuente si c > 0, y el atajo coincide siempre con el oráculo")
    tasas = {}
    for q in (2, 3, 4, 5):
        malos = tot = 0
        for L in range(1, 8):
            for s in product(range(q), repeat=L):
                A = list(s)
                tot += 1
                malos += mayoria_atajo(A) != oraculo(A)
        tasas[q] = (malos, tot)
        print(f"  alfabeto de {q} símbolos, longitud <= 7: el atajo falla en {malos} de {tot} ({100 * malos / tot:.1f} %)")
    minimos = [A for A in product("abc", repeat=3) if mayoria_atajo(list(A)) != oraculo(list(A))]
    print("  contraejemplos de longitud 3 sobre {a,b,c}:", len(minimos), "(p. ej.", "".join(minimos[0]) + ")")
    print()
    random.seed(12)
    A = [random.choice("ab") for _ in range(40)]
    serie_c, serie_d, c, cand, d = [], [], 0, None, 0
    for x in A:
        if c == 0:
            cand, c = x, 1
        elif x == cand:
            c += 1
        else:
            c -= 1
        d += 1 if x == "a" else -1
        serie_c.append(c)
        serie_d.append(abs(d))
    return serie_c, serie_d, tasas


# ======================================================================
#  Ejercicio 4: compañeros de cuarto
# ======================================================================
def perfectos(personas):
    if not personas:
        yield {}
        return
    x, resto = personas[0], personas[1:]
    for y in resto:
        for M in perfectos([p for p in resto if p != y]):
            N = dict(M)
            N[x], N[y] = y, x
            yield N


def bloqueantes_cuarto(M, pref):
    res = []
    for x, y in combinations(range(len(pref)), 2):
        if M[x] != y and pref[x].index(y) < pref[x].index(M[x]) \
                and pref[y].index(x) < pref[y].index(M[y]):
            res.append((x, y))
    return res


def gs_un_grupo(pref, orden="cola", semilla=0):
    """Gale-Shapley 'tal cual' con un solo grupo: cada persona propone en orden decreciente;
    quien recibe se queda con la mejor propuesta; la pareja es simétrica."""
    n = len(pref)
    rango = [[0] * n for _ in range(n)]
    for p in range(n):
        for lugar, q in enumerate(pref[p]):
            rango[p][q] = lugar
    pareja, siguiente = [None] * n, [0] * n
    libres, azar = deque(range(n)), random.Random(semilla)
    while True:
        while libres and pareja[libres[0] if orden != "pila" else libres[-1]] is not None:
            libres.popleft() if orden != "pila" else libres.pop()
        if not libres:
            return "terminó", list(pareja)
        if orden == "azar":
            libres.rotate(azar.randrange(len(libres)))
        x = libres.popleft() if orden != "pila" else libres.pop()
        if pareja[x] is not None:
            continue
        if siguiente[x] >= len(pref[x]):
            return f"lista de {'ABCD'[x]} agotada", list(pareja)
        y = pref[x][siguiente[x]]
        siguiente[x] += 1
        actual = pareja[y]
        if actual is None or rango[y][x] < rango[y][actual]:
            if actual is not None:
                pareja[actual] = None
                libres.append(actual)
            pareja[y], pareja[x] = x, y
        else:
            libres.append(x)


def e4():
    print("=== Ej. 4: compañeros de cuarto ===")
    nombres = "ABCD"
    pref = [[1, 2, 3], [2, 0, 3], [0, 1, 3], [0, 1, 2]]
    for p in range(4):
        print(f"  {nombres[p]}: " + " > ".join(nombres[q] for q in pref[p]))
    ms = list(perfectos([0, 1, 2, 3]))
    resumen = []
    for M in ms:
        pares = sorted({tuple(sorted((x, M[x]))) for x in range(4)})
        bl = bloqueantes_cuarto(M, pref)
        resumen.append((pares, bl))
        print("  emparejamiento", " ".join(nombres[x] + "–" + nombres[y] for x, y in pares),
              "-> pareja bloqueante:", [nombres[x] + nombres[y] for x, y in bl])
    assert all(bl for _, bl in resumen)
    sin = 0
    perms3 = {p: list(permutations([q for q in range(4) if q != p])) for p in range(4)}
    total = 0
    for prefs in product(*[perms3[p] for p in range(4)]):
        total += 1
        pr = [list(x) for x in prefs]
        if all(bloqueantes_cuarto(M, pr) for M in perfectos([0, 1, 2, 3])):
            sin += 1
    print(f"  perfiles de 4 personas sin emparejamiento estable: {sin} de {total}")
    print("  Gale-Shapley 'tal cual' con un solo grupo sobre esta instancia:")
    for orden, sem in [("cola", 0), ("pila", 0)] + [("azar", s) for s in range(6)]:
        res, par = gs_un_grupo(pref, orden, sem)
        txt = ""
        if res == "terminó":
            pares = sorted({tuple(sorted((x, par[x]))) for x in range(4)})
            M = {x: par[x] for x in range(4)}
            txt = " ".join(nombres[x] + nombres[y] for x, y in pares) + \
                  "  bloquea: " + str([nombres[x] + nombres[y] for x, y in bloqueantes_cuarto(M, pref)])
        print(f"    {orden:>5} {sem}: {res}  {txt}")
    print()
    return pref, resumen


# ======================================================================
#  Ejercicio 5: Gale-Shapley da a cada receptor su peor pareja válida
# ======================================================================
def e5():
    print("=== Ej. 5: peor pareja válida del receptor ===")
    rng = random.Random(5)
    for n, veces in ((4, 300), (5, 300), (6, 60)):
        ok = 0
        for _ in range(veces):
            pa, pb = instancia(n, rng)
            M, _ = gale_shapley(pa, pb)
            est = todos_estables(pa, pb)
            inv = {b: a for a, b in enumerate(M)}
            bien = True
            for b in range(n):
                validas = {E.index(b) for E in est}              # proponentes válidos de b
                peor = max(validas, key=lambda a: pb[b].index(a))
                bien &= inv[b] == peor
            ok += bien
        print(f"  n={n}: {ok} de {veces} instancias: cada receptor queda con su peor pareja válida")
    pa = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
    pb = [[1, 2, 0], [2, 0, 1], [0, 1, 2]]
    est = todos_estables(pa, pb)
    filas = []
    for E in est:
        cp = sum(pa[a].index(E[a]) + 1 for a in range(3))
        inv = {b: a for a, b in enumerate(E)}
        cr = sum(pb[b].index(inv[b]) + 1 for b in range(3))
        filas.append((mostrar(E), cp, cr))
        print(f"  {mostrar(E)}   suma de lugares: proponentes {cp}, receptores {cr}")
    print()
    return filas


# ======================================================================
#  Ejercicio 6: la reparación local cicla
# ======================================================================
def reparar(M, a, b):
    inv = {bb: aa for aa, bb in enumerate(M)}
    a2, b2 = inv[b], M[a]                       # antiguas parejas de b y de a
    N = list(M)
    N[a], N[a2] = b, b2                         # a-b juntos, y las dos antiguas parejas juntas
    return tuple(N)


def ciclo_mas_corto(pa, pb, n):
    G = {M: [(reparar(M, a, b), (a, b)) for a, b in pares_bloqueantes(list(M), pa, pb)]
         for M in permutations(range(n))}
    mejor = None
    for s in G:
        q, vis = deque([(s, [])]), {s}
        while q:
            u, camino = q.popleft()
            for v, bp in G[u]:
                if v == s:
                    c = camino + [(u, bp)]
                    if mejor is None or len(c) < len(mejor):
                        mejor = c
                elif v not in vis:
                    vis.add(v)
                    q.append((v, camino + [(u, bp)]))
    return mejor


INST3_PA = [[0, 1, 2], [0, 1, 2], [1, 0, 2]]
INST3_PB = [[2, 0, 1], [0, 2, 1], [0, 1, 2]]
INST4_PA = [[0, 3, 1, 2], [1, 0, 3, 2], [3, 1, 2, 0], [0, 2, 1, 3]]
INST4_PB = [[1, 3, 0, 2], [0, 1, 2, 3], [1, 3, 2, 0], [3, 0, 2, 1]]


def tiene_ciclo(G):
    color = {}

    def dfs(u):
        color[u] = 1
        for v, _ in G[u]:
            if color.get(v, 0) == 1:
                return True
            if color.get(v, 0) == 0 and dfs(v):
                return True
        color[u] = 2
        return False
    return any(color.get(u, 0) == 0 and dfs(u) for u in G)


def busqueda_n3():
    """Todas las instancias 3x3: ¿en cuántas el grafo de reparaciones tiene un ciclo, y qué longitud mínima
    tienen?; y ¿cicla alguna vez la regla determinista 'reparar la pareja bloqueante menor (a,b)'?"""
    P3 = list(permutations(range(3)))
    con_ciclo, lexmin_cicla, longitudes = 0, 0, Counter()
    t0 = time.time()
    for pa in product(P3, repeat=3):
        pa_ = [list(x) for x in pa]
        for pb in product(P3, repeat=3):
            pb_ = [list(x) for x in pb]
            G = {M: [(reparar(M, a, b), (a, b)) for a, b in pares_bloqueantes(list(M), pa_, pb_)]
                 for M in permutations(range(3))}
            if tiene_ciclo(G):
                con_ciclo += 1
                longitudes[len(ciclo_mas_corto(pa_, pb_, 3))] += 1
            for M0 in G:
                M, visto = M0, set()
                while M not in visto:
                    visto.add(M)
                    if not G[M]:
                        break
                    M = min(G[M], key=lambda t: t[1])[0]
                else:
                    lexmin_cicla += 1
    print(f"  n=3, las {6 ** 6} instancias ({time.time() - t0:.0f} s): {con_ciclo} tienen algún ciclo de "
          f"reparaciones; longitud mínima del ciclo -> {dict(longitudes)}")
    print(f"  n=3, regla 'reparar la pareja bloqueante menor (a,b)': {lexmin_cicla} combinaciones "
          f"(instancia, inicio) que ciclan")



def e6():
    print("=== Ej. 6: ciclo de la reparación local ===")
    print("  instancia 3x3 (1-indexada):")
    for a in range(3):
        print(f"    {nom_a(a)}: " + " > ".join(nom_b(b) for b in INST3_PA[a]))
    for b in range(3):
        print(f"    {nom_b(b)}: " + " > ".join(nom_a(a) for a in INST3_PB[b]))
    cic = ciclo_mas_corto(INST3_PA, INST3_PB, 3)
    print(f"  ciclo de {len(cic)} reparaciones (cada una elimina la pareja bloqueante elegida):")
    for M, (a, b) in cic:
        bl = [(nom_a(x), nom_b(y)) for x, y in pares_bloqueantes(list(M), INST3_PA, INST3_PB)]
        N = reparar(M, a, b)
        print(f"    {mostrar(M)}   bloqueantes {bl}   se repara ({nom_a(a)},{nom_b(b)})  ->  {mostrar(N)}")
    est = todos_estables(INST3_PA, INST3_PB)
    print("  emparejamientos estables de la instancia:", [mostrar(E) for E in est],
          "| Gale-Shapley:", mostrar(gale_shapley(INST3_PA, INST3_PB)[0]))
    print("  instancia 4x4 con regla determinista 'reparar siempre la pareja bloqueante menor (a,b)':")
    M0 = (3, 1, 0, 2)
    M, paso, hist = M0, 0, []
    while True:
        bl = pares_bloqueantes(list(M), INST4_PA, INST4_PB)
        a, b = min(bl)
        hist.append((M, (a, b)))
        M = reparar(M, a, b)
        paso += 1
        if M in [h[0] for h in hist]:
            break
    print(f"    tras {paso} reparaciones vuelve a {mostrar(M)} (el inicial era {mostrar(M0)}):")
    for M_, (a, b) in hist:
        print(f"      {mostrar(M_)}   repara ({nom_a(a)},{nom_b(b)})")
    busqueda_n3()
    print()
    return cic


# ======================================================================
#  Ejercicio 7: búsqueda binaria
# ======================================================================
def busqueda_binaria(A, x, mutante=False, limite=200, traza=None, vigilar=False):
    lo, hi = 0, len(A) - 1
    pasos = 0
    while lo <= hi:
        if vigilar:                                            # invariante
            assert (x not in A) or (x in A[lo:hi + 1])
        phi = hi - lo + 1
        if traza is not None:
            traza.append((lo, hi, phi))
        mid = (lo + hi) // 2
        if A[mid] == x:
            return mid, pasos
        elif A[mid] < x:
            lo = mid if mutante else mid + 1
        else:
            hi = mid - 1
        pasos += 1
        if vigilar and not mutante:
            assert hi - lo + 1 < phi                           # el potencial baja
        if pasos > limite:
            return "NO TERMINA", pasos
    return -1, pasos


def e7():
    print("=== Ej. 7: búsqueda binaria ===")
    total = malos_c = 0
    lazo = parcial_ok = 0
    ejemplos = []
    for n in range(0, 7):
        for A in product(range(4), repeat=n):
            A = list(A)
            if A != sorted(A):
                continue
            for x in range(-1, 5):
                total += 1
                r, _ = busqueda_binaria(A, x, vigilar=True)
                ok = (r == -1 and x not in A) or (r != -1 and A[r] == x)
                malos_c += not ok
                m, _ = busqueda_binaria(A, x, mutante=True)
                if m == "NO TERMINA":
                    lazo += 1
                    if len(ejemplos) < 4 and (len(A) <= 2):
                        ejemplos.append((A, x))
                else:
                    parcial_ok += (m == -1 and x not in A) or (m != -1 and A[m] == x)
    print(f"  {total} entradas (arreglos ordenados de longitud <= 6, valores 0..3, x en -1..4):")
    print(f"    versión correcta: {malos_c} respuestas incorrectas, invariante y potencial vigilados en cada vuelta")
    print(f"    versión lo = mid: {lazo} entradas no terminan; en las {total - lazo} que sí terminan "
          f"{parcial_ok} dan la respuesta correcta")
    print("    ejemplos que no terminan:", ejemplos)
    t = []
    print("    A=[1,2], x=2 con lo = mid:", busqueda_binaria([1, 2], 2, mutante=True, limite=5, traza=t), t[:4])
    t = []
    print("    A=[1], x=2 con lo = mid:", busqueda_binaria([1], 2, mutante=True, limite=5, traza=t), t[:3])
    A = list(range(16))
    t1, t2 = [], []
    print("    A=0..15, x=15, correcta:", busqueda_binaria(A, 15, traza=t1), [p for _, _, p in t1])
    print("    A=0..15, x=15, lo = mid :", busqueda_binaria(A, 15, mutante=True, limite=8, traza=t2), [p for _, _, p in t2])
    print()
    return [p for _, _, p in t1], [p for _, _, p in t2]


# ======================================================================
#  Ejercicio 8: un receptor miente
# ======================================================================
LIE_PA = [[0, 1, 2], [0, 1, 2], [1, 0, 2]]
LIE_PB = [[2, 0, 1], [0, 2, 1], [0, 1, 2]]
LIE_L = [2, 1, 0]


def e8():
    print("=== Ej. 8: un receptor miente ===")
    for a in range(3):
        print(f"  {nom_a(a)}: " + " > ".join(nom_b(b) for b in LIE_PA[a]))
    for b in range(3):
        print(f"  {nom_b(b)}: " + " > ".join(nom_a(a) for a in LIE_PB[b]))
    out = {}
    for etiqueta, pb in (("verdad", LIE_PB), ("miente", [LIE_L] + LIE_PB[1:])):
        tr = []
        M, k = gale_shapley(LIE_PA, pb, traza=tr)
        print("  b1 dice la verdad:" if etiqueta == "verdad"
              else "  b1 miente y declara: " + " > ".join(nom_a(a) for a in LIE_L) + ":")
        for i, (a, b, actual, nuevo) in enumerate(tr, 1):
            qp = "—" if actual is None else nom_a(actual)
            print(f"    {i}: {nom_a(a)} -> {nom_b(b)} (tenía {qp}, se queda con {nom_a(nuevo)})")
        print("    resultado:", mostrar(M))
        out[etiqueta] = M
    M0 = out["verdad"]
    inv0 = {b: a for a, b in enumerate(M0)}
    inv1 = {b: a for a, b in enumerate(out["miente"])}
    print(f"  b1 consigue {nom_a(inv0[0])} diciendo la verdad y {nom_a(inv1[0])} mintiendo; su lista real es "
          + " > ".join(nom_a(a) for a in LIE_PB[0]))
    t0 = time.time()
    P3 = list(permutations(range(3)))
    recept = prop = tot = viol = 0
    for pa in product(P3, repeat=3):
        pa_ = [list(x) for x in pa]
        for pb in product(P3, repeat=3):
            pb_ = [list(x) for x in pb]
            tot += 1
            M, _ = gale_shapley(pa_, pb_)
            inv = {b: a for a, b in enumerate(M)}
            gana_r = False
            for b in range(3):
                for L in P3:
                    if list(L) == pb_[b]:
                        continue
                    pbm = [x[:] for x in pb_]
                    pbm[b] = list(L)
                    M2, _ = gale_shapley(pa_, pbm)
                    inv2 = {bb: aa for aa, bb in enumerate(M2)}
                    if pb_[b].index(inv2[b]) < pb_[b].index(inv[b]):
                        gana_r = True
            recept += gana_r
            gana_p = False
            for a in range(3):
                for L in P3:
                    if list(L) == pa_[a]:
                        continue
                    pam = [x[:] for x in pa_]
                    pam[a] = list(L)
                    M2, _ = gale_shapley(pam, pb_)
                    if pa_[a].index(M2[a]) < pa_[a].index(M[a]):
                        gana_p = True
            prop += gana_p
    print(f"  Enumeración de las {tot} instancias 3x3 ({time.time() - t0:.0f} s):")
    print(f"    instancias donde algún receptor mejora mintiendo: {recept} ({100 * recept / tot:.2f} %)")
    print(f"    instancias donde algún proponente mejora mintiendo: {prop}")
    print()
    return out


# ======================================================================
#  Figuras
# ======================================================================
def fig_e1(A, filas):
    n = len(A)
    _, _, _, _, parejas, copias = filas[-1]
    fig, ax = plt.subplots(figsize=(9.2, 3.8))
    for i, x in enumerate(A, 1):
        ax.add_patch(Rectangle((i - 0.35, 0), 0.7, 0.7, fc="#d7ebf2" if i in copias else "white", ec="k"))
        ax.text(i, 0.35, x, ha="center", va="center", fontsize=12)
        ax.text(i, 1.0 + 0.0, "", ha="center")
        ax.text(i, -0.35, str(i), ha="center", fontsize=8, color=GR)
        _, _, cand, c, _, _ = filas[i - 1]
        ax.text(i, -0.95, cand, ha="center", fontsize=10, color=AZ)
        ax.text(i, -1.5, str(c), ha="center", fontsize=10, color=NA)
    for j, i in parejas:
        w = i - j
        ax.add_patch(Arc(((i + j) / 2, 0.7), w, 0.55 * w ** 0.8 + 0.2, theta1=0, theta2=180, color=GR))
    ax.text(0.2, -0.35, "posición", ha="right", fontsize=8, color=GR)
    ax.text(0.2, -0.95, "candidato", ha="right", fontsize=8, color=AZ)
    ax.text(0.2, -1.5, "contador", ha="right", fontsize=8, color=NA)
    ax.set_xlim(-1.2, n + 1)
    ax.set_ylim(-1.9, 3.1)
    ax.axis("off")
    ax.set_title("Ej. 1: C A B A A C A B A. Arcos = parejas de distintos; azul = copia que sobrevive")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c3_ej1_traza.png"), dpi=140)
    plt.close(fig)


def fig_e2(puntos, k=4):
    fig, ax = plt.subplots(figsize=(5.8, 5.2))
    ax.scatter([p[0] for p in puntos], [p[1] for p in puntos], s=10, alpha=0.35, color=AZ)
    t = [0, 0.8]
    ax.plot(t, t, "k--", lw=1, label="c = f")
    ax.plot(t, [max(0, x - 1 / k) for x in t], "--", color=RJ, lw=1, label="c = f − n/k")
    ax.axvline(1 / k, color=GR, ls=":", label="f = n/k (umbral)")
    ax.set_xlim(0, 0.6)
    ax.set_ylim(-0.01, 0.6)
    ax.set_xlabel("frecuencia real f / n")
    ax.set_ylabel("contador de Misra-Gries c / n")
    ax.set_title("Ej. 2: f − n/k ≤ c ≤ f  (k = 4, 300 flujos)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c3_ej2_misra_gries.png"), dpi=140)
    plt.close(fig)


def fig_e3(serie_c, serie_d, tasas):
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.8))
    a.plot(range(1, len(serie_c) + 1), serie_d, "-", color=NA, lw=5, alpha=0.5, label="|#a − #b|")
    a.plot(range(1, len(serie_c) + 1), serie_c, "o", color=AZ, ms=4, label="contador c")
    a.set_xlabel("posición en la cadena binaria")
    a.set_title("c coincide con |#a − #b| en cada paso")
    a.legend()
    qs = sorted(tasas)
    b.bar([str(q) for q in qs], [100 * tasas[q][0] / tasas[q][1] for q in qs], color=[GR] + [RJ] * (len(qs) - 1))
    b.set_xlabel("símbolos del alfabeto")
    b.set_ylabel("% de cadenas (longitud ≤ 7) donde el atajo falla")
    b.set_title("El atajo: 0 % con 2 símbolos")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c3_ej3_binario.png"), dpi=140)
    plt.close(fig)


def fig_e4(pref):
    nombres = "ABCD"
    pos = {0: (0, 1), 1: (1, 1), 2: (1, 0), 3: (0, 0)}
    paneles = [((0, 3), (1, 2), (0, 2)), ((1, 3), (0, 2), (0, 1)), ((2, 3), (0, 1), (1, 2))]
    fig, axs = plt.subplots(1, 3, figsize=(11, 4.4))
    for ax, (e1, e2, bl) in zip(axs, paneles):
        for (x, y), c in ((e1, AZ), (e2, AZ)):
            ax.plot([pos[x][0], pos[y][0]], [pos[x][1], pos[y][1]], color=c, lw=4, zorder=1)
        ax.plot([pos[bl[0]][0], pos[bl[1]][0]], [pos[bl[0]][1], pos[bl[1]][1]], color=RJ, lw=2.5, ls="--", zorder=2)
        for p, (x, y) in pos.items():
            ax.add_patch(Circle((x, y), 0.11, fc="white", ec="k", zorder=3))
            ax.text(x, y, nombres[p], ha="center", va="center", fontsize=12, zorder=4)
        ax.text(0.5, 1.45, f"{nombres[e1[0]]}{nombres[e1[1]]} y {nombres[e2[0]]}{nombres[e2[1]]}: "
                f"bloquea {nombres[bl[0]]}{nombres[bl[1]]}", ha="center", va="center", fontsize=11)
        ax.set_xlim(-0.35, 1.35)
        ax.set_ylim(-0.35, 1.6)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.text(0.5, 0.02, "A: B>C>D   B: C>A>D   C: A>B>D   D: A>B>C      azul = emparejados, rojo discontinuo = pareja bloqueante",
             ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(IMG, "c3_ej4_companeros.png"), dpi=140)
    plt.close(fig)


def fig_e5(filas):
    fig, ax = plt.subplots(figsize=(6.6, 4))
    xs = range(len(filas))
    ax.bar([x - 0.2 for x in xs], [f[1] for f in filas], 0.4, color=AZ, label="proponentes (suma de lugares)")
    ax.bar([x + 0.2 for x in xs], [f[2] for f in filas], 0.4, color=NA, label="receptores (suma de lugares)")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f[0].replace(" ", "\n") for f in filas], fontsize=8)
    ax.set_ylabel("suma de lugares (1 = su favorito; menos es mejor)")
    ax.set_title("Ej. 5: el óptimo de un lado es el pésimo del otro (instancia de la fig. 4)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c3_ej5_espectro.png"), dpi=140)
    plt.close(fig)


def fig_e6(cic):
    k = len(cic)
    fig, ax = plt.subplots(figsize=(7.6, 5.6))
    pts = [(math.cos(-2 * math.pi * i / k + math.pi / 2) * 2.6, math.sin(-2 * math.pi * i / k + math.pi / 2) * 1.9)
           for i in range(k)]
    for i, (M, (a, b)) in enumerate(cic):
        x, y = pts[i]
        ax.add_patch(Rectangle((x - 0.7, y - 0.45), 1.4, 0.9, fc="white", ec="k", zorder=3))
        ax.text(x, y, "\n".join(f"{nom_a(aa)}–{nom_b(bb)}" for aa, bb in enumerate(M)), ha="center", va="center",
                fontsize=9, zorder=4)
        x2, y2 = pts[(i + 1) % k]
        ax.add_patch(FancyArrowPatch((x, y), (x2, y2), arrowstyle="-|>", mutation_scale=16, color=RJ, lw=1.8,
                                     shrinkA=42, shrinkB=42, connectionstyle="arc3,rad=-0.15", zorder=2))
        ax.text((x + x2) / 2 * 1.2, (y + y2) / 2 * 1.2, f"repara\n({nom_a(a)},{nom_b(b)})", ha="center", va="center",
                color=RJ, fontsize=9)
    ax.set_xlim(-4.2, 4.2)
    ax.set_ylim(-3.2, 3.2)
    ax.axis("off")
    ax.set_title(f"Ej. 6: ciclo de {k} reparaciones locales (instancia 3×3)")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c3_ej6_ciclo.png"), dpi=140)
    plt.close(fig)


def fig_e7(c, m):
    fig, ax = plt.subplots(figsize=(6.6, 4))
    ax.plot(range(len(c)), c, "o-", color=AZ, label="correcta (lo = mid + 1)")
    ax.plot(range(len(m)), m, "s--", color=RJ, label="mutante (lo = mid)")
    ax.set_xlabel("vuelta")
    ax.set_ylabel("potencial  hi − lo + 1")
    ax.set_title("Ej. 7: A = 0..15, x = 15. El mutante se atasca en 2")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c3_ej7_potencial.png"), dpi=140)
    plt.close(fig)


def fig_e8(out):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for ax, etiqueta, pb in ((axs[0], "verdad", LIE_PB), (axs[1], "miente", [LIE_L] + LIE_PB[1:])):
        M = out[etiqueta]
        for a in range(3):
            col = RJ if M[a] == 0 else AZ
            ax.plot([0, 1], [2 - a, 2 - M[a]], color=col, lw=3 if M[a] == 0 else 2)
            ax.add_patch(Circle((0, 2 - a), 0.12, fc="white", ec="k", zorder=3))
            ax.text(0, 2 - a, nom_a(a), ha="center", va="center", zorder=4)
            ax.text(-0.2, 2 - a, " > ".join(nom_b(x) for x in LIE_PA[a]), ha="right", va="center", fontsize=8)
        for b in range(3):
            ax.add_patch(Circle((1, 2 - b), 0.12, fc="white", ec=RJ if b == 0 else "k", lw=2 if b == 0 else 1, zorder=3))
            ax.text(1, 2 - b, nom_b(b), ha="center", va="center", zorder=4)
            ax.text(1.2, 2 - b, " > ".join(nom_a(x) for x in pb[b]), ha="left", va="center", fontsize=8,
                    color=RJ if (b == 0 and etiqueta == "miente") else "k")
        inv = {b: a for a, b in enumerate(M)}
        ax.set_title(f"b1 dice la {'verdad' if etiqueta == 'verdad' else 'mentira'}: se queda con {nom_a(inv[0])}", fontsize=10)
        ax.set_xlim(-1.5, 2.5)
        ax.set_ylim(-0.5, 2.5)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c3_ej8_mentira.png"), dpi=140)
    plt.close(fig)


# ======================================================================
if __name__ == "__main__":
    A1, filas1 = e1()
    puntos2 = e2()
    c3, d3, tasas3 = e3()
    pref4, _ = e4()
    filas5 = e5()
    cic6 = e6()
    c7, m7 = e7()
    out8 = e8()
    fig_e1(A1, filas1)
    fig_e2(puntos2)
    fig_e3(c3, d3, tasas3)
    fig_e4(pref4)
    fig_e5(filas5)
    fig_e6(cic6)
    fig_e7(c7, m7)
    fig_e8(out8)
    print("figuras escritas en", IMG)
```
