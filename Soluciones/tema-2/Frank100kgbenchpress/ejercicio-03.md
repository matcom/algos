```markdown
## (a) Transformar un algoritmo Monte Carlo en uno Las Vegas mediante un verificador

Dado un algoritmo Monte Carlo $M$ y un verificador determinista exacto $V$, podemos construir un algoritmo Las Vegas repitiendo ejecuciones de $M$ hasta obtener un resultado aceptado por $V$.

```text
LasVegas(x):
    repetir:
        y = M(x)                 # corrida nueva, monedas frescas
        si V(x, y) = acepta:
            devolver y

```

Suponemos que:

* Cada ejecución de $M$ termina en un tiempo máximo $T$.
* El verificador $V$ termina en un tiempo máximo $T'$.
* Para toda entrada $x$, $M$ produce un resultado correcto con probabilidad al menos $p>0$.
* Las ejecuciones de $M$ utilizan monedas aleatorias nuevas e independientes.
* $V$ es determinista y exacto: acepta si y solo si el objeto proporcionado es correcto.

### Correctitud

Si $V$ acepta un resultado $y$, entonces $y$ es correcto, porque el verificador es determinista y exacto. Por tanto, el algoritmo nunca devuelve un objeto incorrecto.

### Tiempo esperado

Para una entrada fija $x$, cada iteración tiene una probabilidad de éxito de al menos $p$. Como las ejecuciones son independientes, también lo son los intentos.

Sea $N$ el número de intentos hasta obtener el primer resultado aceptado. Entonces:

$$\Pr[N>t]\leq (1-p)^t.$$

Utilizando la fórmula de la cola para la esperanza de una variable aleatoria entera positiva:

$$\mathbb{E}[N]
=\sum_{t\geq 0}\Pr[N>t].$$

Por tanto:

$$\begin{aligned}
\mathbb{E}[N]
&\leq \sum_{t\geq 0}(1-p)^t\\
&=\frac{1}{1-(1-p)}\\
&=\frac{1}{p}.
\end{aligned}$$

Cada intento cuesta como máximo $T+T'$, por lo que:

$$\begin{aligned}
\mathbb{E}[\text{tiempo}]
&\leq (T+T')\mathbb{E}[N]\\
&\leq (T+T')\frac{1}{p}.
\end{aligned}$$

En conclusión:

$$\boxed{\mathbb{E}[\text{tiempo}]\leq\frac{T+T'}{p}}.$$

Como $p>0$, el algoritmo termina con probabilidad 1. Por tanto, se obtiene un algoritmo Las Vegas.

### Condiciones necesarias

Las ejecuciones de $M$ deben utilizar monedas aleatorias nuevas e independientes en cada intento; la probabilidad de éxito $p$ debe estar garantizada para toda entrada; y el verificador debe ser determinista y exacto.

Si $V$ acepta objetos incorrectos, se pierde la garantía Las Vegas. Si rechaza objetos correctos, también cambia la probabilidad de éxito y deja de ser válido el análisis anterior.

---

## (b) Por qué no se aplica directamente a Freivalds

El algoritmo de Freivalds es un algoritmo Monte Carlo de decisión: comprueba si dos matrices cumplen $AB=C$, devolviendo «sí» o «no».

El problema es que no proporciona un objeto que permita verificar determinísticamente y de manera eficiente el resultado «sí».

* Si Freivalds devuelve «no», puede proporcionar un vector $r$ que cumple:

$$A(Br)\neq Cr.$$

Este vector constituye un testigo de que $AB\neq C$, y se puede verificar determinísticamente en $O(n^2)$, mediante las multiplicaciones de matrices por vectores.

* Si Freivalds devuelve «sí», el resultado no necesariamente es correcto, porque existe una probabilidad de falso positivo. El objeto que se tendría que verificar es la afirmación $AB=C$.

Verificar esta igualdad de manera determinista y exacta requiere comprobar el producto matricial. Con el algoritmo escolar, esto cuesta:

$$O(n^3).$$

No se dispone, en el planteamiento usual, de un verificador determinista exacto de coste $O(n^2)$ para este resultado.

Por tanto, no se puede aplicar directamente la transformación del apartado (a) con un verificador barato para ambos resultados.

Si permitimos un verificador que recalcule el producto matricial, la construcción del apartado (a) funciona, pero su tiempo esperado queda dominado por:

$$O\left(\frac{n^3}{p}\right).$$

Esto resulta peor que calcular directamente $AB$ una sola vez.

La transformación Monte Carlo a Las Vegas requiere un verificador determinista exacto y suficientemente eficiente. Freivalds no dispone de uno de estas características para verificar el resultado «sí».

---

## (c) Aplicar la transformación a Karger utilizando el verificador basado en $n-1$ flujos máximos

Una ejecución del algoritmo de contracción de Karger tiene una probabilidad de encontrar el corte mínimo global de al menos:

$$p\geq\frac{2}{n(n-1)}.$$

Para verificar si el corte encontrado es realmente mínimo, podemos calcular el corte mínimo global mediante $n-1$ flujos máximos.

### Construcción del verificador

Fijamos un vértice $s$ de grado mínimo $\delta$ y calculamos un flujo máximo entre $s$ y cada uno de los otros $n-1$ vértices.

El mínimo de estos valores de flujo es precisamente el corte mínimo global:

$$\lambda(G)=\min_{t\neq s}\lambda(s,t).$$

Esto se debe a que todo corte que separa $s$ de algún vértice $t$ es también un corte global, por lo que:

$$\lambda(G)\leq\lambda(s,t).$$

Por otro lado, si tomamos un corte mínimo global, como $s$ pertenece a uno de sus lados, podemos elegir un vértice $t$ del otro lado. El corte mínimo entre $s$ y $t$ no puede ser mayor que ese corte global. Por tanto:

$$\min_{t\neq s}\lambda(s,t)\leq\lambda(G).$$

De ambas desigualdades se obtiene la igualdad.

### Costo del verificador

Suponiendo un grafo no ponderado, con capacidades unitarias por arista, el algoritmo de Ford-Fulkerson tiene un costo de:

$$O(m|f^*|),$$

donde $|f^*|$ es el valor del flujo máximo.

Como el grado de $s$ es $\delta$, el valor de cualquier flujo que sale de $s$ está acotado por:

$$|f^*|\leq\delta.$$

Por tanto, cada cálculo de flujo máximo cuesta:

$$O(m\delta).$$

Como realizamos $n-1$ cálculos:

$$T'=O(nm\delta).$$

Además, el grado mínimo no puede superar el grado promedio:

$$\delta\leq\frac{2m}{n}.$$

Sustituyendo:

$$\begin{aligned}
T'
&=O\left(nm\frac{2m}{n}\right)\\
&=O(2m^2)\\
&=\boxed{O(m^2)}.
\end{aligned}$$

El verificador calcula el corte mínimo global y acepta el resultado de Karger si el valor del corte encontrado coincide con el valor mínimo calculado.

### Aplicación de la transformación

Construimos un algoritmo Las Vegas que ejecuta Karger hasta que el verificador acepte el corte obtenido.

Aplicando el resultado del apartado (a):

$$\mathbb{E}[\text{tiempo}]
\leq\frac{T+T'}{p}.$$

Utilizando la cota de Karger:

$$\begin{aligned}
\mathbb{E}[\text{tiempo}]
&\leq (T+O(m^2))\frac{n(n-1)}{2}\\
&=O(n^2T+n^2m^2).
\end{aligned}$$

Por tanto:

$$\boxed{\mathbb{E}[\text{tiempo}]
=O(n^2T+n^2m^2)}.$$

Si $T=O(m\alpha(n))$, obtenemos:

$$O(n^2m\alpha(n)+n^2m^2)
=O(n^2m^2).$$

Si $T=O(n^2)$, como el grafo es conexo y $m\geq n-1$, también obtenemos:

$$O(n^4+n^2m^2)=O(n^2m^2).$$

### ¿Por qué no tiene sentido esta transformación?

Aunque la construcción es correcta, el verificador ya resuelve exactamente el problema original: calcula el corte mínimo global en $O(m^2)$.

Por tanto, podríamos ejecutar directamente el verificador una sola vez y devolver el corte mínimo.

En cambio, la transformación hace que se ejecute Karger y se invoque el verificador repetidamente, con un costo esperado acotado por $O(n^2m^2)$.

Así, la transformación Monte Carlo a Las Vegas es válida, pero resulta completamente innecesaria en este caso, porque el propio verificador ya proporciona una solución determinista y más eficiente.

---

## (d) Aplicar la transformación al algoritmo Monte Carlo construido en el ejercicio 7 del capítulo 8

El ejercicio 7 del capítulo 8 plantea la transformación contraria: dado un algoritmo Las Vegas $A$ con tiempo esperado $T$, construir un algoritmo Monte Carlo $M_k$.

Para ello, se ejecutan $k$ copias independientes de $A$, limitando cada ejecución a $2T$ pasos, y se devuelve la primera respuesta que termine.

Si ninguna de las $k$ ejecuciones termina dentro de su límite, el algoritmo devuelve una respuesta arbitraria.

Como el tiempo esperado de $A$ es $T$, por la desigualdad de Markov:

$$\Pr[\text{una ejecución de }A\text{ tarda más de }2T]
\leq\frac{T}{2T}
=\frac{1}{2}.$$

Por tanto, cada copia tiene una probabilidad de fallar por tiempo de como máximo $1/2$.

Como las $k$ ejecuciones son independientes:

$$\Pr[\text{todas las copias fallan}]
\leq\left(\frac{1}{2}\right)^k.$$

Si alguna ejecución termina, su respuesta es correcta, porque $A$ es un algoritmo Las Vegas.

Por tanto:

$$\Pr[M_k\text{ falla}]\leq 2^{-k}.$$

El tiempo máximo de $M_k$ es:

$$T_{M_k}\leq 2kT.$$

Así, $M_k$ es un algoritmo Monte Carlo con probabilidad de éxito al menos:

$$p_k\geq 1-2^{-k}.$$

### Aplicación de la transformación del apartado (a)

Suponiendo que existe un verificador determinista exacto $V$ para el problema original, cuyo costo es $T'$, podemos aplicar la transformación del apartado (a): repetir $M_k$ hasta que el verificador acepte.

El tiempo esperado del nuevo algoritmo Las Vegas queda acotado por:

$$\begin{aligned}
\mathbb{E}[\text{tiempo}]
&\leq\frac{T_{M_k}+T'}{p_k}\\
&\leq\frac{2kT+T'}{1-2^{-k}}.
\end{aligned}$$

Por tanto:

$$\boxed{
\mathbb{E}[\text{tiempo}]
\leq\frac{2kT+T'}{1-2^{-k}}
}.$$

De esta manera:

* Se obtiene un algoritmo Las Vegas correcto.
* No se reconstruye el algoritmo original $A$; se construye otro algoritmo Las Vegas mediante la combinación de $M_k$ y el verificador.
* El tiempo esperado puede ser considerablemente mayor que el de $A$.

Por ejemplo, para $k=1$:

$$\begin{aligned}
\mathbb{E}[\text{tiempo}]
&\leq\frac{2T+T'}{1-1/2}\\
&=\boxed{4T+2T'}.
\end{aligned}$$

Si $k$ aumenta, la probabilidad de error de $M_k$ disminuye, pero su tiempo de ejecución aumenta. Para $k$ grande:

$$\frac{2kT+T'}{1-2^{-k}}
\approx 2kT+T'.$$

Si el verificador fuera gratuito, es decir, $T'=0$, la mejor elección para minimizar esta cota es $k=1$, que da un tiempo esperado acotado por $4T$.

Cuando $T'>0$, no necesariamente $k=1$ es la mejor elección, ya que aumentar $k$ puede reducir el número esperado de invocaciones del verificador, aunque también aumenta el costo de cada ejecución de $M_k$.

### Conclusión

Las transformaciones Las Vegas a Monte Carlo y Monte Carlo a Las Vegas no son inversas. La primera permite convertir un algoritmo Las Vegas en uno Monte Carlo mediante truncamiento, mientras que la segunda necesita un verificador determinista exacto para garantizar que nunca se devuelva una respuesta incorrecta.

Además, la conversión Monte Carlo a Las Vegas introduce un factor de repetición de hasta $1/p$, y puede resultar poco eficiente cuando el verificador es costoso o cuando ya resuelve el problema por sí mismo.
