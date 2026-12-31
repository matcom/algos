# Ejercicio 2. Dos reglas golosas para el árbol binario de búsqueda óptimo

> **[entrada que rompe]** (capítulos 9 y 12) Para el árbol binario de búsqueda óptimo
> del capítulo 12, §2, se proponen dos golosos que eligen la raíz y siguen por
> recursión en cada lado: (i) la clave más buscada; (ii) la clave que deja más liviano
> el más pesado de sus dos subárboles. (a) Para cada regla, encuentra frecuencias
> distintas entre sí, y sin empates en la regla (ii), donde no da el óptimo, y calcula
> los dos costos con la recurrencia de la §2.
> (b) Intenta para la regla (i) un argumento de intercambio como el del capítulo 9,
> §5: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso
> no se puede escribir?

## Resumen

Con frecuencias $(4,3,2)$, la regla de la clave más buscada cuesta $16$ comparaciones
frente a $15$ del óptimo. Con $(5,2,4)$, la regla del lado más pesado cuesta $20$
frente a $19$, con una sola elección en cada subproblema. Intercambiar dos etiquetas
viola el orden de búsqueda, y en el primer ejemplo subir la clave más buscada mediante
una rotación válida aumenta el costo.

[Capítulo 9. Algoritmos golosos con argumentos de intercambio](../../../Lectures/2026/09-golosos/notas.md) ·
[Capítulo 12. Optimizaciones de programación dinámica](../../../Lectures/2026/12-dp-optimizaciones/notas.md)

## 1. Recurrencia y costo de fijar una raíz

Numeramos las claves como en el capítulo 12, §2. Buscar la clave $k$ a profundidad
$p_k$ cuesta $p_k+1$ comparaciones. Para el intervalo de claves $i+1,\ldots,j$, sean
$w(i,j)=\sum_{k=i+1}^j f_k$ y $c(i,j)$ el costo óptimo, con $c(i,i)=0$. La recurrencia es

$$c(i,j)=w(i,j)+\min_{i<k\le j}\bigl(c(i,k-1)+c(k,j)\bigr).$$

El costo óptimo con raíz fijada en $k$ es $w(i,j)+c(i,k-1)+c(k,j)$. Para evaluar un
árbol goloso, se usa la misma suma en cada intervalo, pero con la raíz elegida por la
regla y los costos de sus propios subárboles. Un intervalo de una clave cuesta su
frecuencia. Con dos frecuencias $a,b$, el costo óptimo es $a+b+\min(a,b)$, porque la
clave más liviana paga la comparación adicional.

## 2. Elegir la clave más buscada

Tomemos $(f_1,f_2,f_3)=(4,3,2)$. La raíz golosa es $1$ y la del subárbol derecho
es $2$. Como ese subárbol es óptimo entre las dos claves que contiene, el costo
goloso coincide con el mejor costo condicionado a que $1$ sea raíz. Para las tres
raíces posibles, la recurrencia da:

| raíz | costo izquierdo | costo derecho | costo total |
|---:|---:|---:|---:|
| 1 | 0 | $3+2+2=7$ | $9+7=16$ |
| 2 | 4 | 2 | $9+4+2=15$ |
| 3 | $4+3+3=10$ | 0 | $9+10=19$ |

El óptimo pone $2$ en la raíz y tiene costo $15$.

## 3. Minimizar el peso del lado más pesado

Tomemos $(f_1,f_2,f_3)=(5,2,4)$. La regla evalúa cada raíz $k$ por
$\max(w(i,k-1),w(k,j))$. La puntuación mide el número de búsquedas del lado más
pesado, mientras que la recurrencia suma las comparaciones de los dos lados.

| raíz | peso izquierdo | peso derecho | puntuación | costo total con subárboles óptimos |
|---:|---:|---:|---:|---:|
| 1 | 0 | 6 | 6 | $11+(2+4+2)=19$ |
| 2 | 5 | 4 | 5 | $11+5+4=20$ |
| 3 | 7 | 0 | 7 | $11+(5+2+2)=20$ |

La regla elige la raíz $2$ y ambos subárboles son hojas. Cuesta $20$, y el mínimo
es $19$, con raíz $1$ y con $3$ como raíz del subárbol derecho. Las tres puntuaciones
son distintas en el intervalo completo. En cualquier intervalo de dos claves, las
puntuaciones son las frecuencias de las claves que quedarían debajo de la raíz y,
por tanto, también son distintas.

## 4. El paso que falla en el intercambio

El intercambio del capítulo 9, §5, necesita una transformación que conserve una
solución válida y cuyo costo se pueda acotar. En el óptimo de la sección 2, la raíz
es $2$ y su hijo izquierdo es $1$. Si se intercambian sus etiquetas y se dejan los
enlaces, la clave $2$ queda en el subárbol izquierdo de $1$. El recorrido en orden
pasa de $(1,2,3)$ a $(2,1,3)$ y se viola la propiedad de búsqueda.

Si se hace una rotación a la derecha, la clave $1$ sube a la raíz y el árbol sí
conserva el orden. Ahora bajan un nivel tanto $2$ como $3$. El cambio de costo es
$-f_1+f_2+f_3=-4+3+2=1$. Por tanto, falla el paso que afirmaría que se puede
poner la clave más buscada en la raíz sin aumentar el costo de un óptimo. La
recurrencia ya muestra que incluso el mejor árbol con raíz $1$ cuesta más.

En el capítulo 9, §5, las dos tareas son vecinas y las demás terminan donde
terminaban, así que basta comparar la pareja. Aquí no se consiguen las dos cosas a la
vez. Al cambiar solo las etiquetas, las demás claves no se mueven y la suma bajaría en
$f_1-f_2=1$, pero el árbol deja de ser de búsqueda. Al rotar, el árbol es válido, pero
también baja la clave $3$, y su frecuencia entra en la cuenta. El paso que no se puede
escribir es "las demás claves quedan a la misma profundidad".

## 5. Verificación numérica

El cuaderno [`ejercicio-02.ipynb`](ejercicio-02.ipynb) calcula las tablas con la
recurrencia, ejecuta las dos reglas y compara sus resultados con un oráculo que
enumera los cinco árboles posibles en cada instancia y suma $f_k(p_k+1)$.
También comprueba que las puntuaciones de la regla (ii) son distintas en todos los
intervalos de ambas instancias. Ejecuta sus celdas con Python 3 y `matplotlib` para
reproducir los resultados y la figura.

![Figura 1](ejercicio-02.png)

*Figura 1. Costo mínimo para cada raíz fija en las dos instancias. Se señalan la
raíz elegida por la regla que falla y la raíz óptima.*

## 6. Conclusiones

El valor de una raíz depende del costo de los dos subárboles que induce. La mayor
frecuencia y el menor desbalance de pesos pueden llevar a una raíz subóptima aun
cuando cada elección golosa esté determinada de forma única.
