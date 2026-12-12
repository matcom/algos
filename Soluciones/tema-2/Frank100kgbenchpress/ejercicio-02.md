
# Árbol binario de búsqueda óptimo: evaluación de dos estrategias golosas

Consideramos claves ordenadas:

\[
k_1<k_2<\cdots<k_n
\]

con frecuencias de búsqueda exitosas \(f_1,\ldots,f_n\).

El costo de un árbol es:

\[
C(T)=\sum_{i=1}^{n}f_i\cdot profundidad_T(k_i)
\]

Tomamos la profundidad de la raíz igual a 1.

Para calcular el óptimo utilizamos la recurrencia:

\[
C[i,j]=
\min_{i\leq r\leq j}
\left(C[i,r-1]+C[r+1,j]\right)
+\sum_{m=i}^{j}f_m
\]

con:

\[
C[i,i-1]=0
\]

---

## (a) Contraejemplos para las dos reglas golosas

### Regla (i): elegir la clave más buscada

Consideramos tres claves con frecuencias:

\[
\boxed{f=(10,9,8)}
\]

Todas las frecuencias son distintas.

**Árbol construido por el goloso:**

La clave más buscada es \(k_1\), por lo que se coloca en la raíz. Aplicando recursivamente la misma regla, \(k_2\) queda como raíz del subárbol derecho y \(k_3\) como su hijo derecho.

El árbol es una cadena:

\[
k_1\rightarrow k_2\rightarrow k_3
\]

Su costo es:

\[
C_G=10(1)+9(2)+8(3)
\]

\[
\boxed{C_G=52}
\]

**Cálculo del óptimo:**

Para intervalos de dos claves:

\[
C[1,2]=19+\min(9,10)=28
\]

\[
C[2,3]=17+\min(8,9)=25
\]

Para las tres claves, cuya suma de frecuencias es 27, evaluamos las posibles raíces:

\[
r=1:\quad 25+27=52
\]

\[
r=2:\quad 10+8+27=45
\]

\[
r=3:\quad 28+27=55
\]

Por tanto, el árbol óptimo tiene \(k_2\) como raíz, con \(k_1\) a la izquierda y \(k_3\) a la derecha.

Su costo es:

\[
\boxed{C^*=45}
\]

Como:

\[
45<52
\]

la regla (i) no produce siempre un árbol óptimo.

### Regla (ii): elegir la clave que minimiza el peso del subárbol más pesado

Consideramos cuatro claves con frecuencias:

\[
\boxed{f=(2,10,3,14)}
\]

Todas son distintas.

Para cada posible raíz calculamos:

\[
G(r)=\max\left(
\sum_{i<r}f_i,\sum_{i>r}f_i
\right)
\]

Los resultados son:

| Raíz | Peso izquierdo | Peso derecho | Máximo |
|---|---:|---:|---:|
| \(k_1\) | 0 | 27 | 27 |
| \(k_2\) | 2 | 17 | 17 |
| \(k_3\) | 12 | 14 | 14 |
| \(k_4\) | 15 | 0 | 15 |

No existen empates y el goloso elige \(k_3\).

En el subárbol izquierdo, formado por \(k_1,k_2\), las puntuaciones son:

\[
G(k_1)=10,\qquad G(k_2)=2
\]

Por tanto, elige \(k_2\). El subárbol derecho contiene únicamente \(k_4\).

El árbol resultante tiene \(k_3\) como raíz, \(k_2\) como hijo izquierdo, \(k_1\) como hijo izquierdo de \(k_2\) y \(k_4\) como hijo derecho de \(k_3\).

Su costo es:

\[
C_G=3(1)+10(2)+14(2)+2(3)
\]

\[
\boxed{C_G=57}
\]

**Cálculo del óptimo mediante la recurrencia:**

Los costos para intervalos de una clave son:

\[
C[1,1]=2,\quad C[2,2]=10,\quad
C[3,3]=3,\quad C[4,4]=14
\]

Para intervalos de dos claves:

\[
C[1,2]=12+\min(10,2)=14
\]

\[
C[2,3]=13+\min(3,10)=16
\]

\[
C[3,4]=17+\min(14,3)=20
\]

Para intervalos de tres claves:

\[
C[1,3]=15+\min(16,5,14)=20
\]

\[
C[2,4]=27+\min(20,24,16)=43
\]

Finalmente, para las cuatro claves, la suma de frecuencias es 29:

\[
r=1:\quad 43+29=72
\]

\[
r=2:\quad 2+20+29=51
\]

\[
r=3:\quad 14+14+29=57
\]

\[
r=4:\quad 20+29=49
\]

El costo mínimo es:

\[
\boxed{C^*=49}
\]

El árbol óptimo tiene \(k_4\) como raíz y \(k_2\) como raíz de su subárbol izquierdo, con \(k_1\) y \(k_3\) como hijos de \(k_2\).

Como:

\[
49<57
\]

la regla (ii) tampoco garantiza un árbol óptimo.

---

## (b) El argumento de intercambio para la regla (i)

Intentemos adaptar el argumento de intercambio utilizado para demostrar la optimalidad de algunos algoritmos golosos.

Supongamos que tenemos un árbol binario de búsqueda óptimo cuya raíz es \(k_r\), mientras que la clave más buscada \(k_m\), con \(f_m>f_r\), está a profundidad \(d>1\).

La idea sería intercambiar ambas claves para colocar \(k_m\) en la raíz.

En un problema de ordenación o planificación, un intercambio puede analizarse comparando únicamente las contribuciones de los dos elementos intercambiados, suponiendo que las posiciones de los demás permanecen iguales.

En este caso, ese razonamiento falla.

Si intercambiamos directamente las etiquetas de la raíz y de \(k_m\), podemos violar la propiedad de orden del árbol binario de búsqueda.

Si, en cambio, utilizamos rotaciones para llevar \(k_m\) a la raíz y conservar la propiedad de orden, también modificamos las posiciones y profundidades de otros nodos y subárboles.

Por tanto, no podemos afirmar que el cambio total de costo sea simplemente:

\[
\Delta C=(f_r-f_m)(d-1)
\]

El cambio real incluye las variaciones de profundidad de todas las claves afectadas:

\[
\Delta C=
f_r\Delta d_r+
f_m\Delta d_m+
\sum_{i\neq r,m}f_i\Delta d_i
\]

Los términos adicionales no tienen por qué ser nulos ni negativos.

**Conclusión:** El paso que no puede escribirse es el intercambio que supone que podemos colocar la clave más buscada en la raíz sin violar la propiedad BST ni modificar desfavorablemente las profundidades de las demás claves. Por tanto, el argumento de intercambio clásico no se puede aplicar directamente para demostrar la optimalidad de la regla (i).