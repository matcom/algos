## (a) Contraejemplo al axioma de intercambio y comparación entre goloso y programación dinámica

Consideremos el camino:

$$
1-2-3.
$$

Los conjuntos independientes son:

$$
\mathcal{I}=
\{\varnothing,\{1\},\{2\},\{3\},\{1,3\}\}.
$$

El par que rompe el axioma de intercambio $(I3)$ es:

$$
A=\{2\},\qquad B=\{1,3\}.
$$

Ambos conjuntos son independientes y:

$$
|A|=1<2=|B|.
$$

Sin embargo:

$$
A\cup\{1\}=\{1,2\},
$$

$$
A\cup\{3\}=\{2,3\}.
$$

Ninguno de estos conjuntos es independiente, porque contiene dos vértices adyacentes.

Por tanto, no existe ningún elemento $x\in B\setminus A$ que podamos agregar a $A$ manteniendo la independencia.

Así, falla el axioma de intercambio y el sistema no es un matroide.

### Construcción de pesos y fallo del algoritmo goloso

Aplicamos la construcción del Teorema 2 del capítulo 10, tomando:

$$
a=|A|=1.
$$

Asignamos los siguientes pesos:

$$
w(v)=
\begin{cases}
a+2=3, & v\in A,\\
a+1=2, & v\in B\setminus A.
\end{cases}
$$

Por tanto:

$$
w(1)=2,\qquad w(2)=3,\qquad w(3)=2.
$$

El algoritmo goloso selecciona primero el vértice 2, porque tiene el mayor peso. Después elimina sus vecinos, los vértices 1 y 3, y termina.

El peso obtenido es:

$$
\boxed{G=3}.
$$

### Solución mediante programación dinámica

Utilizamos la recurrencia del capítulo 11, §3:

$$
\operatorname{tom}(v)
=w(v)+\sum_{c\in \text{hijos}(v)}\operatorname{no}(c),
$$

$$
\operatorname{no}(v)
=\sum_{c\in \text{hijos}(v)}
\max(\operatorname{tom}(c),\operatorname{no}(c)).
$$

Para los vértices hoja 1 y 3:

$$
\operatorname{tom}(1)=2,\qquad
\operatorname{no}(1)=0,
$$

$$
\operatorname{tom}(3)=2,\qquad
\operatorname{no}(3)=0.
$$

Para el vértice 2:

$$
\begin{aligned}
\operatorname{tom}(2)
&=3+\operatorname{no}(1)+\operatorname{no}(3)\\
&=3+0+0\\
&=3.
\end{aligned}
$$

Por otro lado:

$$
\begin{aligned}
\operatorname{no}(2)
&=\max(\operatorname{tom}(1),\operatorname{no}(1))\\
&\quad +\max(\operatorname{tom}(3),\operatorname{no}(3))\\
&=\max(2,0)+\max(2,0)\\
&=4.
\end{aligned}
$$

Por tanto, la solución óptima es:

$$
\begin{aligned}
OPT
&=\max(\operatorname{tom}(2),\operatorname{no}(2))\\
&=\max(3,4)\\
&=\boxed{4}.
\end{aligned}
$$

Se alcanza seleccionando el conjunto independiente:

$$
\{1,3\}.
$$

En conclusión:

$$
\boxed{G=3<4=OPT}.
$$

El algoritmo goloso no obtiene la solución óptima, mientras que la programación dinámica sí.

---

## (b) El algoritmo goloso puede ser arbitrariamente malo

Consideremos una estrella $K_{1,m}$, formada por un vértice central $c$ conectado a $m$ hojas.

Asignamos los siguientes pesos:

$$
w(c)=2,
$$

$$
w(v)=1\qquad\text{para cada hoja }v.
$$

El algoritmo goloso ordena los vértices por peso decreciente. Como el centro tiene peso 2 y las hojas tienen peso 1, selecciona primero el centro $c$.

Al seleccionarlo, elimina todas sus hojas adyacentes. Por tanto, termina con un peso total de:

$$
\boxed{G=2}.
$$

Sin embargo, todas las hojas son independientes entre sí, por lo que podemos seleccionar las $m$ hojas simultáneamente.

Para $m\geq 3$, el peso de esta solución es:

$$
OPT=m>2.
$$

Además, no existe otra solución con mayor peso, porque cualquier conjunto independiente contiene o bien el centro o bien un subconjunto de las hojas, pero nunca ambos.

Por tanto, la razón de aproximación obtenida por el algoritmo es:

$$
\boxed{\frac{G}{OPT}=\frac{2}{m}}.
$$

Dado cualquier $\varepsilon>0$, podemos elegir un entero:

$$
m>\max\left\{2,\frac{2}{\varepsilon}\right\}.
$$

Entonces:

$$
\frac{G}{OPT}=\frac{2}{m}<\varepsilon.
$$

Por tanto, la fracción del óptimo obtenida por el algoritmo puede ser tan pequeña como queramos.

En conclusión, el algoritmo goloso no garantiza ninguna fracción constante positiva del óptimo para el problema del conjunto independiente con pesos.

---

## (c) Comparación con el error plantado en la recurrencia del capítulo 11, §5

Sí. La misma estrella del apartado (b) sirve como contraejemplo para el algoritmo goloso: el centro tiene peso 2 y cada hoja tiene peso 1. El algoritmo selecciona el centro y obtiene peso 2, mientras que la solución óptima selecciona todas las hojas y obtiene peso $m$.

Sin embargo, este ejemplo no detecta el error plantado en la recurrencia del capítulo 11, §5.

La diferencia entre la recurrencia correcta y la errónea está en el cálculo de:

$$
\operatorname{no}(v).
$$

La recurrencia correcta es:

$$
\operatorname{no}(v)=
\sum_{c\in \text{hijos}(v)}
\max(\operatorname{tom}(c),\operatorname{no}(c)).
$$

La recurrencia errónea utiliza:

$$
\operatorname{no}(v)=
\sum_{c\in \text{hijos}(v)}\operatorname{tom}(c).
$$

En el caso de una estrella, cada hijo $c$ del centro es una hoja. Para cualquier hoja:

$$
\operatorname{tom}(c)=w(c),
$$

$$
\operatorname{no}(c)=0.
$$

Por tanto:

$$
\max(\operatorname{tom}(c),\operatorname{no}(c))
=\max(w(c),0)=w(c)
=\operatorname{tom}(c).
$$

Así, en una estrella, la recurrencia correcta y la errónea producen exactamente el mismo resultado.

Esto ocurre porque, al no seleccionar el centro, todas las hojas pueden seleccionarse simultáneamente. No existen nietos ni subárboles adicionales que obliguen a decidir entre seleccionar o no seleccionar un hijo.

Por tanto, la estrella no permite detectar el error de la recurrencia.

### Diferencia entre ambos fallos

Los dos algoritmos fallan por razones distintas:

* **Error del goloso:** toma decisiones locales e irreversibles. Selecciona el vértice de mayor peso individual sin comparar su peso con el beneficio conjunto de los vértices que elimina.
* **Error de la recurrencia:** utiliza incorrectamente el estado correspondiente a no seleccionar un vértice. Al no considerar que cada hijo puede estar seleccionado o no seleccionado, puede descartar soluciones óptimas en árboles donde los hijos tienen sus propios descendientes.

En conclusión, la estrella permite demostrar que el goloso puede ser arbitrariamente malo, pero no sirve para detectar el error específico de la recurrencia dinámica.