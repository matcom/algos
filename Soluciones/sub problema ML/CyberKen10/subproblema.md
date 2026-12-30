# Subproblema de ML: aislamiento mínimo con margen

Propuesta para el método de evaluación adicional, a partir de
[ML_Final_Project](https://github.com/ChickenLittle02/ML_Final_Project) y del componente
Isolation Forest.

## De dónde sale

Isolation Forest parte de una idea: una ventana rara se separa de las normales con pocos
cortes. El bosque hace los cortes al azar y promedia. La pregunta natural es cuál es el
**mínimo** de cortes, eligiéndolos bien.

Responderla le sirve al proyecto. Los cortes elegidos dicen por qué saltó una alarma, por
ejemplo "por el pico/promedio y la entropía", que es algo que la puntuación sola no dice.
El margen δ representa el ruido: con bajo SNR, una diferencia menor que δ no cuenta.

## Definición

**Entrada.** Una ventana $x \in \mathbb{Q}^d$, ventanas normales
$p_1, \dots, p_n \in \mathbb{Q}^d$, un margen racional $\delta \ge 0$ y un entero $k\ge0$.

**Cortes.** Hay dos por característica $j$:

- $(j, <)$ separa a $p$ si $p_j < x_j$ y $x_j - p_j \ge \delta$.
- $(j, >)$ separa a $p$ si $p_j > x_j$ y $p_j - x_j \ge \delta$.

**Decisión.** ¿Hay a lo sumo $k$ cortes tales que cada $p_i$ queda separada por al menos
uno?

**Optimización.** Minimizar la cantidad de cortes. Si alguna $p_i$ no la separa ningún
corte, la entrada no tiene solución, y $x$ está demasiado cerca de lo normal.

## Demostraciones y análisis

### Cómo se representa un corte

Dada una ventana $x\in\mathbb{Q}^d$, se quiere separarla de las $n$ ventanas normales $p_i$ con el menor número de cortes. Tomamos un margen racional $\delta\ge0$ y un presupuesto entero $k\ge0$. Para cada característica $j$ se forman dos subconjuntos de $U=\lbrace 1,\ldots,n\rbrace$,

```math
\begin{aligned}
C_j^-&=\lbrace i:p_{ij}<x_j\ \text{y}\ x_j-p_{ij}\ge\delta\rbrace,\\
C_j^+&=\lbrace i:p_{ij}>x_j\ \text{y}\ p_{ij}-x_j\ge\delta\rbrace.
\end{aligned}
```

La desigualdad estricta evita que una coordenada idéntica separe dos ventanas cuando $\delta=0$. Una selección de cortes aísla $x$ exactamente cuando la unión de sus conjuntos es $U$. Si la unión de todos los cortes no cubre $U$, no hay solución. Para $n=0$ el óptimo es cero.

**Ejemplo.** Sean $x=(0,0,0)$, $\delta=1$ y seis ventanas $(-1,-1,0)$, $(-1,-1,0)$, $(-1,0,-1)$, $(-1,0,-1)$, $(0,-1,0)$ y $(0,0,-1)$. Los únicos conjuntos no vacíos son

```math
C_1^-=\lbrace 1,2,3,4\rbrace,\quad C_2^-=\lbrace 1,2,5\rbrace,\quad C_3^-=\lbrace 3,4,6\rbrace.
```

El primero cubre más ventanas, pero deja pendientes la 5 y la 6, que requieren cortes distintos. El goloso usa tres. Los cortes segundo y tercero juntos cubren todo y ninguno lo hace solo. El óptimo es dos.

### La decisión pertenece a NP

El certificado es una lista de $s\le\min(k,2d)$ cortes distintos, cada uno descrito por un índice y un signo. Basta eliminar repeticiones. Su longitud es $O(s\log(d+1))$ bits, además de la codificación de $s$. El verificador comprueba índices, signos y presupuesto. Luego recorre las ventanas y confirma que para cada una se cumple al menos una de las condiciones elegidas.

Se hacen a lo sumo $ns$ pruebas de separación y $O(d+s+n)$ operaciones de preparación y control. Las comparaciones y restas de racionales tienen costo polinomial en los bits de entrada. Un certificado aceptado cubre todas las ventanas y toda solución produce un certificado aceptable.

### Reducción desde Set Cover

Dada una instancia con universo $\lbrace u_1,\ldots,u_n\rbrace$, conjuntos $S_1,\ldots,S_d$ y presupuesto $k$, construimos $x=0^d$, $\delta=1$ y $p_{ij}=-1$ si $u_i\in S_j$, o $p_{ij}=0$ en otro caso. Conservamos $k$. La construcción escribe $nd$ coordenadas pequeñas y es polinomial.

**Ida.** Una cubierta con índices $J$ da los cortes negativos de esos índices. Si $u_i\in S_j$, la distancia al centro es uno y el corte separa $p_i$. Todas las ventanas quedan cubiertas con $|J|$ cortes.

**Vuelta.** Ningún corte positivo separa una ventana. Se eliminan esos cortes y los negativos restantes corresponden exactamente a conjuntos que cubren el universo. El tamaño no aumenta. La decisión es NP-completa y la optimización es NP-dura cuando $d$ forma parte de la entrada. Ambas transformaciones conservan el valor óptimo y el número $n$ de elementos.

### Algoritmo goloso y garantía

Mientras queden ventanas sin separar, se elige un corte que cubra la mayor cantidad de ellas. Tras cada elección, el conjunto pendiente es exactamente $U$ menos la unión de los cortes seleccionados. Es cierto al inicio y se conserva al retirar los índices recién cubiertos. Si la ganancia máxima es cero y queda algún índice, ningún corte puede separarlo. En una instancia factible, cada paso quita al menos un índice y el proceso termina con una cubierta.

Sea $q=\mathrm{OPT}>0$ y supongamos que quedan $r$ índices. Los $q$ cortes óptimos aún cubren esos índices entre todos. Por promedio, alguno cubre al menos $r/q$, así que el corte goloso cubre $g\ge r/q$. Repartamos su costo unitario por igual entre los $g$ índices que acaba de separar. Cada uno paga $1/g\le q/r$.

Numeremos los índices en el orden en que se cubren, rompiendo empates dentro de una ronda. Cuando se cubre el índice número $i$, al comenzar su ronda quedaban al menos $n-i+1$. Por tanto, su cargo es a lo sumo $q/(n-i+1)$. La suma de los cargos es exactamente el número de cortes elegidos. De aquí se obtiene

```math
|G|\le q\sum_{i=1}^n\frac{1}{n-i+1}=qH_n\le q(1+\ln n).
```

La última desigualdad usa $1/j\le\int_{j-1}^j dx/x$ para $j\ge2$. El ejemplo anterior muestra por qué esta garantía no implica que el goloso siempre sea óptimo.

### Costos del código y cotas inferiores

Sean $f\le2d$ los cortes no vacíos y $a$ los elegidos por el goloso. En el modelo de operaciones unitarias y conjuntos con acceso promedio constante, formar la familia cuesta $O(nd)$ tiempo y espacio para $n,d\ge1$. En cada ronda se examinan $f$ conjuntos de hasta $n$ índices. Como $a\le\min(f,n)$, el costo es $O(nd+(a+1)fn)$, con espacio $O(nd)$. La búsqueda exacta prueba subconjuntos por tamaño creciente. El primero que cubre todo es óptimo. En el peor caso se prueban hasta $2^f$ subconjuntos y cada unión cuesta $O(fn+n)$, para un total $O(nd+n(f+1)2^f)$. Con $d$ fijo esto es lineal en $n$.

Para una instancia factible no vacía, si el mayor de los conjuntos cubre $b$ índices, entonces $\mathrm{OPT}\ge\lceil n/b\rceil$. También pueden ser necesarias $\Omega(nd)$ lecturas. Fijemos $x=0^d$, $\delta=1$, $k=d$ y entradas en $\lbrace 0,-1\rbrace$. El adversario da ceros en cada fila hasta su última coordenada sin leer, donde da $-1$. Una fila incompleta aún puede ser toda cero o contener un $-1$. En el primer caso es imposible aislar y en el segundo se pueden completar todas las filas para que los $d$ cortes negativos basten. Hay que terminar cada fila.

### Límite de aproximación

La reducción conserva $n$ y el óptimo. Una solución aproximada se traduce de vuelta sin aumentar el costo. Si para algún $0<\varepsilon<1$ fijo existiera una aproximación polinomial de factor $(1-\varepsilon)\ln n$ para instancias generales suficientemente grandes, daría el mismo factor para Set Cover. Esto contradice el [resultado de Dinur y Steurer (2014)](https://www.dsteurer.org/paper/productgames.pdf) salvo que $\mathrm{P}=\mathrm{NP}$. Es un límite de peor caso con dimensión variable. Las pruebas sintéticas con diez características no lo establecen ni lo refutan.

## Experimento de prueba

`aislamiento_minimo.py` compara el óptimo por fuerza bruta con el goloso. Los datos son
sintéticos, con 150 ventanas normales y 10 características. **No son de radiofrecuencia.**

```text
150 ventanas normales, 10 características, 60 ventanas x por fila
   δ  ventana x         aislables  óptimo  goloso  goloso peor  peor razón
   0  normal                60/60    1.87    1.87         0/60        1.00
   0  1 rasgo, débil        60/60    1.72    1.72         0/60        1.00
   0  3 rasgos, débil       60/60    1.28    1.28         0/60        1.00
   0  1 rasgo, fuerte       60/60    1.00    1.00         0/60        1.00
 1.0  normal                49/60    4.69    4.76         3/49        1.20
 1.0  1 rasgo, débil        53/60    3.34    3.40         3/53        1.25
 1.0  3 rasgos, débil       58/60    2.24    2.28         2/58        1.50
 1.0  1 rasgo, fuerte       60/60    1.15    1.15         0/60        1.00
 1.5  normal                 6/60    4.83    4.83         0/6        1.00
 1.5  1 rasgo, débil        18/60    3.83    3.89         1/18        1.20
 1.5  3 rasgos, débil       43/60    3.16    3.21         2/43        1.33
 1.5  1 rasgo, fuerte       57/60    1.25    1.26         1/57        1.25
```

Con $\delta=0$, las 60 ventanas normales de prueba se aislaron, con un óptimo medio de 1,87 cortes. Al pasar a $\delta=1{,}5$ solo pudieron aislarse 6 de 60 ventanas normales y 57 de 60 ventanas con un rasgo fuertemente desplazado. Son resultados de simulación. Para evaluar el método sobre radiofrecuencia harían falta los vectores reales y un criterio para fijar el margen.

## Alcance y referencias

La selección tiene costos unitarios y debe cubrir todas las ventanas. Asignar costos por característica o permitir que queden ventanas sin separar cambiaría el problema. La reducción prueba la dificultad de esta formulación, sin atribuirle novedad frente a otros métodos de explicación de anomalías.

- I. Dinur y D. Steurer (2014). [Analytical Approach to Parallel Repetition](https://www.dsteurer.org/paper/productgames.pdf). STOC 2014.
- Como antecedente señalado en el material inicial, [Coverage-based Outlier Explanation](https://arxiv.org/abs/1911.02617).
