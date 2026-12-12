# Ejercicio: Conversión de algoritmos Monte Carlo y Las Vegas

## (a) Construcción de un algoritmo Las Vegas y cota de tiempo esperado

Supongamos que tenemos:

- Un algoritmo aleatorizado \(M(x)\) que produce una solución candidata en tiempo \(T\).
- Un verificador determinista \(V(x,y)\) que determina si la solución candidata \(y\) es correcta en tiempo \(T'\).
- Una probabilidad de éxito de \(M\) de al menos \(p>0\).

El verificador debe cumplir:

\[
V(x,y)=\text{verdadero}
\iff y\text{ es una solución correcta para }x
\]

### Algoritmo Las Vegas \(L(x)\)

Construimos el siguiente algoritmo:

1. Ejecutar \(y\leftarrow M(x)\).
2. Ejecutar el verificador determinista \(V(x,y)\).
3. Si el verificador devuelve verdadero, retornar \(y\) y terminar.
4. Si devuelve falso, repetir desde el paso 1, utilizando nuevos bits aleatorios independientes.

De esta manera, el algoritmo nunca devuelve una solución incorrecta. Si termina, su respuesta está garantizada.

### Requisito de independencia

Las ejecuciones sucesivas de \(M(x)\) deben utilizar cadenas de bits aleatorios independientes.

Esto garantiza que la probabilidad de éxito de un nuevo intento sigue siendo al menos \(p\), independientemente de los resultados anteriores.

Si reutilizamos los mismos bits aleatorios, un fallo inicial podría repetirse indefinidamente.

### Demostración del tiempo esperado

Sea \(N\) el número de iteraciones necesarias hasta obtener una respuesta correcta.

En cada iteración existe una probabilidad de éxito \(q\geq p\).

Por la independencia de las ejecuciones, \(N\) sigue una distribución geométrica de parámetro \(q\).

Por tanto:

\[
E[N]=\frac1q
\]

Como \(q\geq p\):

\[
\boxed{E[N]\leq\frac1p}
\]

Cada iteración cuesta como máximo:

\[
T+T'
\]

Por tanto, el tiempo total esperado satisface:

\[
E[T_L]\leq E[N](T+T')
\]

Finalmente:

\[
\boxed{
E[T_L]\leq\frac{T+T'}p
}
\]

Hemos construido un algoritmo Las Vegas: nunca devuelve una respuesta incorrecta y su tiempo esperado está acotado por la expresión anterior.

---

## (b) ¿Por qué no se puede aplicar directamente a Freivalds?

El algoritmo de Freivalds verifica si una multiplicación de matrices es correcta:

\[
AB=C
\]

Su funcionamiento es probabilístico y presenta **error unilateral**.

Sus propiedades son:

- Si \(AB=C\), siempre responde SÍ.
- Si \(AB\neq C\), puede responder SÍ por error con probabilidad como máximo \(1/2\).
- Si \(AB\neq C\), responde NO con probabilidad de al menos \(1/2\).

El problema para aplicar la construcción del apartado (a) es que no disponemos de un verificador determinista rápido que certifique las respuestas positivas de Freivalds.

### 1. No existe un certificado positivo rápido en la construcción habitual

Si Freivalds responde SÍ, no sabemos con certeza si:

\[
AB=C
\]

Para verificarlo determinísticamente, habría que calcular el producto matricial exacto y compararlo con \(C\).

Esto requiere, mediante la multiplicación clásica:

\[
O(n^3)
\]

operaciones, o el costo de un algoritmo determinista de multiplicación matricial más rápido.

Si ya disponemos de un procedimiento determinista para calcular y verificar el producto, utilizar Freivalds repetidamente para obtener la misma respuesta no proporciona una ventaja.

### 2. El error unilateral tiene la dirección problemática

Si Freivalds responde NO, sabemos con certeza que:

\[
AB\neq C
\]

Pero si responde SÍ, todavía existe la posibilidad de que la igualdad sea falsa.

Por tanto, no podemos aceptar directamente las respuestas positivas como soluciones verificadas.

Si repetimos Freivalds hasta obtener una respuesta NO, el algoritmo podría no terminar cuando \(AB=C\), porque en ese caso siempre responderá SÍ.

**Conclusión:** No podemos convertir directamente Freivalds en un algoritmo Las Vegas mediante la construcción del apartado (a), porque no tenemos un verificador determinista eficiente que certifique las respuestas positivas.

---

## (c) Aplicación a la contracción de Karger

Consideremos un grafo no dirigido con:

- \(n\) vértices.
- \(m\) aristas.

El algoritmo básico de contracción de Karger encuentra un corte mínimo global con probabilidad de éxito de al menos:

\[
\boxed{p=\frac{2}{n(n-1)}}
\]

Su tiempo de ejecución depende de la implementación. Supongamos que utilizamos una implementación con:

\[
T_K=O(n^2)
\]

También puede expresarse como \(O(m)\) utilizando una implementación apropiada.

### Construcción del verificador determinista

Para aplicar el apartado (a), necesitamos verificar si el corte encontrado por Karger es realmente mínimo.

Podemos construir un verificador determinista calculando el valor del corte mínimo global.

Una posibilidad es fijar un vértice \(s\) y calcular los cortes mínimos entre \(s\) y cada uno de los otros \(n-1\) vértices mediante problemas de flujo máximo.

Para un grafo no dirigido, el mínimo de estos cortes \(s-t\) coincide con el corte mínimo global.

Si \(T_{\text{flujo}}\) representa el costo de una ejecución de flujo máximo, entonces:

\[
\boxed{T_V=O(nT_{\text{flujo}})}
\]

El verificador compara el tamaño del corte devuelto por Karger con el valor mínimo calculado.

Si coinciden, acepta el corte candidato.

### Costo esperado del algoritmo Las Vegas

Aplicamos la cota obtenida en el apartado (a):

\[
E[T_L]\leq\frac{T_K+T_V}{p}
\]

Sustituyendo:

\[
E[T_L]
=
O\left(
\frac{n^2+nT_{\text{flujo}}}{1/n^2}
\right)
\]

Por tanto:

\[
\boxed{
E[T_L]=O(n^4+n^3T_{\text{flujo}})
}
\]

Si suponemos un algoritmo de flujo máximo con:

\[
T_{\text{flujo}}=O(n^3)
\]

obtenemos:

\[
\boxed{E[T_L]=O(n^6)}
\]

En el caso de Edmonds-Karp:

\[
T_{\text{flujo}}=O(nm^2)
\]

Por tanto:

\[
\boxed{E[T_L]=O(n^4m^2+n^4)}
\]

Para grafos conectados con \(m\geq n-1\), el primer término domina y podemos expresar:

\[
\boxed{E[T_L]=O(n^4m^2)}
\]

### ¿Por qué no tiene sentido esta construcción?

Aunque la conversión es matemáticamente válida, resulta poco útil por dos razones.

**1. Redundancia del verificador:**

El verificador ya calcula el valor del corte mínimo global de forma determinista.

Por tanto, una vez realizado ese cálculo, podemos devolver directamente el corte mínimo que hemos obtenido mediante el procedimiento determinista.

No tiene sentido volver a ejecutar Karger hasta conseguir por azar un resultado que ya podemos calcular exactamente.

**2. Costo innecesario:**

La conversión multiplica el costo de cada intento por el inverso de la probabilidad de éxito:

\[
\frac1p=\Theta(n^2)
\]

Esto introduce un factor cuadrático adicional.

En consecuencia, la construcción no consigue una ventaja respecto a utilizar directamente el algoritmo determinista de corte mínimo.

---

## (d) Relación con el ejercicio 7 del capítulo 8: Las Vegas → Monte Carlo → Las Vegas

El ejercicio 7 del capítulo 8 estudia la conversión de un algoritmo Las Vegas en uno Monte Carlo mediante truncamiento del tiempo de ejecución y la desigualdad de Markov.

Supongamos que tenemos un algoritmo Las Vegas \(A\), cuyo tiempo de ejecución es una variable aleatoria \(X\), con:

\[
E[X]=\mu
\]

Como \(A\) siempre devuelve una respuesta correcta, podemos construir un algoritmo Monte Carlo truncando su ejecución.

### 1. Conversión de Las Vegas a Monte Carlo

Elegimos un tiempo límite:

\[
T=c\mu
\]

donde \(c>1\).

Aplicando la desigualdad de Markov:

\[
P(X\geq T)\leq\frac{\mu}{T}
\]

Sustituyendo \(T=c\mu\):

\[
P(X\geq c\mu)\leq\frac1c
\]

Por tanto:

\[
P(X<c\mu)\geq1-\frac1c
\]

Construimos el algoritmo \(M\):

1. Ejecuta \(A\) durante un máximo de \(c\mu\) unidades de tiempo.
2. Si \(A\) termina, devuelve su respuesta exacta.
3. Si no termina dentro del límite, devuelve un símbolo especial de fallo \(\bot\).

Como \(A\) nunca produce respuestas incorrectas, todas las respuestas diferentes de \(\bot\) son correctas.

La probabilidad de obtener una respuesta válida es:

\[
\boxed{p\geq1-\frac1c}
\]

Para \(c=2\):

\[
T=2\mu
\]

y:

\[
\boxed{p\geq\frac12}
\]

### 2. Conversión de Monte Carlo nuevamente a Las Vegas

Ahora aplicamos la construcción del apartado (a).

El verificador determinista es muy sencillo:

\[
V(x,y)=
\begin{cases}
\text{verdadero},&y\neq\bot\\
\text{falso},&y=\bot
\end{cases}
\]

Esto es válido porque cualquier respuesta obtenida cuando \(A\) termina es necesariamente correcta.

Si el algoritmo devuelve \(\bot\), simplemente reiniciamos la ejecución de \(A\) utilizando nuevos bits aleatorios.

El costo máximo de cada intento es:

\[
T+T'
\]

donde \(T'=O(1)\) es el costo de comprobar si el resultado es \(\bot\).

Aplicando la cota del apartado (a):

\[
E[T_{L'}]\leq\frac{T+T'}p
\]

Como:

\[
T=c\mu
\]

y:

\[
p\geq1-\frac1c
\]

obtenemos:

\[
E[T_{L'}]\leq
\frac{c\mu+O(1)}{1-\frac1c}
\]

Simplificando:

\[
\boxed{
E[T_{L'}]\leq
\frac{c^2}{c-1}\mu+O(1)
}
\]

Para \(c=2\):

\[
E[T_{L'}]\leq
\frac{4}{1}\mu+O(1)
\]

Por tanto:

\[
\boxed{E[T_{L'}]\leq4\mu+O(1)}
\]

Hemos recuperado un algoritmo Las Vegas con tiempo esperado del mismo orden que el algoritmo original.

### 3. ¿Qué aporta el ciclo Las Vegas → Monte Carlo → Las Vegas?

Aunque recuperamos la misma clase de algoritmo, la distribución del tiempo de ejecución cambia.

El algoritmo original \(A\) puede tener una distribución de tiempos con una cola muy pesada: algunas ejecuciones pueden tardar muchísimo más que otras.

El nuevo algoritmo \(L'\) tiene las siguientes propiedades:

- Cada intento está limitado por un tiempo máximo \(T=c\mu\).
- La probabilidad de éxito de cada intento es al menos \(1-1/c\).
- Los intentos son independientes.
- El número de intentos sigue una distribución geométrica.

Por tanto, la probabilidad de necesitar más de \(k\) intentos está acotada por:

\[
P(N>k)\leq\left(\frac1c\right)^k
\]

Como cada intento consume como máximo \(T+T'\), también obtenemos una cola exponencial para el tiempo total:

\[
P(T_{L'}>k(T+T'))
\leq
\left(\frac1c\right)^k
\]

Esto garantiza que el nuevo algoritmo tiene momentos finitos y evita las colas pesadas del algoritmo original.

En particular, el número de reinicios tiene varianza finita, incluso cuando el tiempo de ejecución original puede tener varianza infinita.

**Conclusión:** El procedimiento de truncar y reiniciar permite conservar un tiempo esperado del mismo orden y, al mismo tiempo, obtener una distribución de tiempos con una cola exponencial, siempre que dispongamos de una cota conocida para la esperanza original y utilicemos aleatoriedad independiente en cada reinicio.

---

## Conclusión general

Los cuatro apartados muestran distintas relaciones entre algoritmos Monte Carlo y Las Vegas:

- **(a)** Un algoritmo Monte Carlo puede convertirse en Las Vegas si sus resultados pueden verificarse determinísticamente en tiempo eficiente.
- **(b)** Freivalds no permite esta conversión directamente porque sus respuestas positivas no están certificadas.
- **(c)** Karger puede convertirse formalmente en Las Vegas mediante un verificador determinista del corte mínimo, pero el costo de esa verificación hace que la construcción sea redundante.
- **(d)** Un algoritmo Las Vegas puede truncarse para obtener uno Monte Carlo y, posteriormente, recuperarse como Las Vegas mediante reinicios independientes.

La idea fundamental es:

\[
\boxed{
\text{Verificación determinista}
+
\text{éxito probabilístico}
\Longrightarrow
\text{algoritmo Las Vegas}
}
\]

Y, mediante el truncamiento y los reinicios, podemos conseguir que el algoritmo tenga una distribución de tiempos más controlada sin cambiar el orden de su tiempo esperado.