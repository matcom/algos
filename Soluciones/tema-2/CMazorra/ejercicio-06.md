# Ejercicio 6. Tareas con plazos cuando cambia la duración

> **[cambio de hipótesis]** (capítulos 9 y 10) En las tareas con plazos del capítulo 10,
> §8, todas duran 1. Ahora la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$, y un
> conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una
> a tiempo. (a) Con el teorema del retraso máximo del capítulo 9, da un oráculo de
> costo $O(n \log n)$ que decida si un conjunto es factible. (b) Demuestra que los
> conjuntos factibles ya no forman un matroide, con una instancia de tres tareas.
> (c) Construye con el Teorema 2 del capítulo 10 los pesos que hacen fallar al goloso
> en tu instancia, y comprueba que falla. (d) Si todas las tareas duran lo mismo,
> $t_i = t$, ¿se recupera el matroide? Demuéstralo o da un contraejemplo.

## Resumen

Ordenar por plazo y comprobar los tiempos de finalización decide la factibilidad en
$O(n\log n)$. Con duraciones $2,1,1$ y plazo común $2$, falla el intercambio. Los
pesos $3,2,2$ del Teorema 2 hacen que el goloso obtenga $3$ cuando el óptimo vale
$4$. Si todas las duraciones son iguales, medir en casillas de duración $t$
recupera el matroide de tareas unitarias.

[Capítulo 9. Algoritmos golosos con argumentos de intercambio](../../../Lectures/2026/09-golosos/notas.md) ·
[Capítulo 10. Matroides](../../../Lectures/2026/10-matroides/notas.md)

## 1. Oráculo de factibilidad

Dado un conjunto $S$, se ordenan sus tareas por plazo no decreciente y se
ejecutan desde el instante $0$, sin huecos. Si la tarea en la posición $k$ es
$i_k$, su tiempo de finalización es $C_k=\sum_{j=1}^{k}t_{i_j}$. Se acepta si
$C_k\le d_{i_k}$ para todo $k$. El vacío se acepta.

El teorema del retraso máximo del capítulo 9, §5, dice que ese orden minimiza
$L=\max_k\max(0,C_k-d_{i_k})$. Por tanto, si el oráculo encuentra un retraso
positivo, todos los órdenes tienen un retraso positivo. Si acepta, el orden
calculado es un testigo de factibilidad. Para $m=|S|$, ordenar y recorrer cuesta
$O(m\log(m+1))$, y por tanto $O(n\log n)$ para $n\ge 2$.

## 2. Fallo del intercambio

El vacío es factible y, al quitar tareas de un orden factible, las restantes
pueden conservar su orden y terminar igual o antes. Así, (I1) e (I2) se mantienen.
Consideremos estas tres tareas:

| tarea | duración | plazo |
|---|---:|---:|
| $a$ | 2 | 2 |
| $b$ | 1 | 2 |
| $c$ | 1 | 2 |

$A=\{a\}$ es factible, al igual que $B=\{b,c\}$, que se ejecuta con tiempos de
finalización $1$ y $2$. Cualquiera de $A\cup\{b\}$ y $A\cup\{c\}$ tiene duración
total $3$, así que su última tarea termina después del plazo común. Tenemos
$|A|=1<2=|B|$, pero ningún elemento de $B\setminus A$ se puede agregar. Falla (I3).

## 3. Los pesos del Teorema 2

La construcción del capítulo 10, §6, da peso $|A|+2=3$ a los elementos de $A$ y
peso $|A|+1=2$ a los de $B\setminus A$. Aquí son $w(a)=3$ y $w(b)=w(c)=2$.
El goloso examina primero $a$, que acepta, y después rechaza tanto $b$ como $c$
porque cada adición hace infactible el conjunto. Termina con peso $3$. El único
par factible es $B$ y pesa $4$, más que cualquier tarea sola, así que es óptimo.
El empate entre $b$ y $c$ no cambia el resultado.

## 4. Duración común y tareas unitarias

Supongamos $t_i=t>0$ para toda tarea. En cualquier orden sin huecos, la tarea en
posición $k$ termina en $kt$. Cumple el plazo $d_i$ si y solo si

$$kt\le d_i\quad\Longleftrightarrow\quad k\le\left\lfloor\frac{d_i}{t}\right\rfloor.$$

Los órdenes y los conjuntos factibles coinciden exactamente con los de tareas
unitarias con plazos efectivos $\lfloor d_i/t\rfloor$. Se pueden bajar a $n$ los
plazos efectivos mayores que $n$, porque ningún conjunto ocupa más de $n$
casillas. Las tareas de plazo efectivo menor que $1$ no son factibles ni solas.
Se excluyen al aplicar el Lema 4 del capítulo 10, §8, y al reintroducirlas no
pertenecen a ningún conjunto factible, así que no afectan (I1), (I2) ni (I3).
Por tanto, con duración común sí se recupera el matroide, aunque los plazos
originales no sean múltiplos de $t$.

En la demostración del Lema 4, agregar una tarea sube el conteo en $1$, y el conjunto
más grande garantiza que ese lugar existe. Con duraciones distintas, tener más tareas
no significa ocupar más tiempo: en la sección 2, $B$ tiene una tarea más que $A$, pero
los dos ocupan $2$ unidades. Con duración común, contar tareas y medir tiempo vuelve a
ser lo mismo.

## 5. Verificación numérica

El cuaderno [`ejercicio-06.ipynb`](ejercicio-06.ipynb) compara el oráculo con la
enumeración de órdenes en la instancia de tres tareas, construye los pesos a
partir de $A$ y $B$ y verifica el resultado del goloso. También comprueba la
equivalencia al reescalar los plazos y el axioma de intercambio en 125 instancias
de tres tareas con duración común. Python 3 y `matplotlib` permiten reproducir
los resultados y la figura.

![Figura 1](ejercicio-06.png)

*Figura 1. El goloso ocupa todo el tiempo disponible con la tarea $a$. El óptimo
usa el mismo tiempo para ejecutar $b$ y $c$ y obtiene mayor peso.*

## 6. Conclusiones

La regla por plazo permite comprobar factibilidad incluso con duraciones
distintas, pero la factibilidad por sí sola no garantiza el intercambio. Con
duración común, dividir el tiempo en casillas hace aplicable el resultado sobre
tareas unitarias.
