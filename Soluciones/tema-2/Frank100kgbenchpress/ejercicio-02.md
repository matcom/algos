
```markdown
# (a) Contraejemplos

Utilizamos la recurrencia estándar del ABB óptimo. Para un intervalo de claves $i..j$:

$$c(i,j)=w(i,j)+\min_{i\le k\le j} \left(c(i,k-1)+c(k+1,j)\right),$$

donde

$$w(i,j)=\sum_{t=i}^{j}f_t,$$

con $c(i,i)=f_i$ y $c(i,j)=0$ si $i>j$.

El costo de un árbol cuya raíz está forzada a ser $k$ es:

$$w(i,j)+c(i,k-1)+c(k+1,j).$$

## Regla (i): raíz = clave más buscada

Consideremos las frecuencias:

$$(f_1,f_2,f_3,f_4)=(11,1,10,9).$$

Todas son distintas. La clave más buscada es la 1, por lo que el algoritmo goloso la selecciona como raíz. Luego, en el intervalo $\{2,3,4\}$, la clave más buscada es la 3.

El árbol goloso es:

```text
        1
         \
          3
         / \
        2   4

```

Su costo es:

$$\begin{aligned} C_{\text{goloso}} &=11+2\cdot10+3\cdot1+3\cdot9\\ &=11+20+3+27\\ &=\boxed{61}. \end{aligned}$$

Ahora calculamos el costo óptimo mediante la recurrencia:

$$c(1,2)=13,\qquad c(2,3)=12,\qquad c(3,4)=28,$$

$$c(1,3)=34,\qquad c(2,4)=30.$$

Para el intervalo completo:

$$w(1,4)=11+1+10+9=31.$$

Evaluamos las cuatro posibles raíces:

$$\begin{aligned} c(1,4) =31+\min\{& c(2,4),\\ &c(1,1)+c(3,4),\\ &c(1,2)+c(4,4),\\ &c(1,3)\}. \end{aligned}$$

Sustituyendo:

$$\begin{aligned} c(1,4) &=31+\min\{30,\;11+28,\;13+9,\;34\}\\ &=31+\min\{30,39,22,34\}\\ &=31+22\\ &=\boxed{53}. \end{aligned}$$

El mínimo se alcanza con la raíz 3. El árbol óptimo es:

```text
        3
       / \
      1   4
       \
        2

```

Su costo es:

$$\begin{aligned} C_{\text{óptimo}} &=10+2\cdot11+3\cdot1+2\cdot9\\ &=10+22+3+18\\ &=\boxed{53}. \end{aligned}$$

Por tanto, el algoritmo goloso obtiene un costo de 61, mientras que el óptimo es 53. Esto demuestra que la regla (i) no siempre produce un ABB óptimo.

---

## Regla (ii): raíz que minimiza el peso del subárbol más pesado

Consideremos ahora las frecuencias:

$$(f_1,f_2,f_3,f_4)=(6,2,5,1).$$

Todas son distintas. Para determinar la raíz, calculamos el peso del subárbol más pesado para cada posible elección:

| Raíz | Peso izquierdo | Peso derecho | Máximo |
| --- | --- | --- | --- |
| 1 | 0 | 8 | 8 |
| 2 | 6 | 6 | 6 |
| 3 | 8 | 1 | 8 |
| 4 | 13 | 0 | 13 |

El mínimo único es 6, por lo que el algoritmo goloso elige la clave 2 como raíz.

En el intervalo $\{3,4\}$, las frecuencias son 5 y 1. Si elegimos la clave 3 como raíz, el subárbol más pesado tiene peso 1; si elegimos la clave 4, tiene peso 5. Por tanto, el algoritmo elige la clave 3.

El árbol goloso es:

```text
        2
       / \
      1   3
           \
            4

```

Su costo es:

$$\begin{aligned} C_{\text{goloso}} &=2+2\cdot6+2\cdot5+3\cdot1\\ &=2+12+10+3\\ &=\boxed{27}. \end{aligned}$$

Ahora calculamos el óptimo mediante la recurrencia.

Para los intervalos de dos claves:

$$c(1,2)=10,$$

$$c(2,3)=9,$$

$$c(3,4)=7.$$

Para los intervalos de tres claves:

$$c(1,3)=13+\min\{9,\;6+5,\;10\}=22,$$

$$c(2,4)=8+\min\{7,\;2+1,\;9\}=11.$$

Finalmente:

$$w(1,4)=6+2+5+1=14.$$

Evaluamos las cuatro posibles raíces:

$$\begin{aligned} c(1,4)=14+\min\{& c(2,4),\\ &c(1,1)+c(3,4),\\ &c(1,2)+c(4,4),\\ &c(1,3)\}. \end{aligned}$$

Sustituyendo:

$$\begin{aligned} c(1,4) &=14+\min\{11,\;6+7,\;10+1,\;22\}\\ &=14+\min\{11,13,11,22\}\\ &=14+11\\ &=\boxed{25}. \end{aligned}$$

El mínimo se alcanza con la raíz 1 o la raíz 3. Por ejemplo, con raíz 3 obtenemos el árbol:

```text
        3
       / \
      1   4
       \
        2

```

Su costo es:

$$\begin{aligned} C_{\text{óptimo}} &=5+2\cdot6+3\cdot2+2\cdot1\\ &=5+12+6+2\\ &=\boxed{25}. \end{aligned}$$

Por tanto, el algoritmo goloso obtiene un costo de 27, mientras que el óptimo es 25. Esto demuestra que la regla (ii) tampoco garantiza un ABB óptimo.

---

# (b) El intercambio que no se puede escribir

La regla (i) intenta imitar el argumento de intercambio utilizado en el capítulo 9: tomar un árbol óptimo y modificarlo para que su raíz sea la clave más buscada, sin aumentar el costo.

El paso que no se puede justificar es el siguiente lema:

> Si en un ABB óptimo la raíz es $r$ y $m$ es la clave más buscada, entonces podemos cambiar la raíz por $m$ sin aumentar el costo.

En un ABB, a diferencia de un problema de ordenamiento lineal, las claves no son elementos intercambiables de manera independiente. Si $m<r$, la clave $m$ pertenece al subárbol izquierdo de $r$. Para colocarla como raíz es necesario reorganizar los subárboles, haciendo que algunos nodos cambien de profundidad.

Por tanto, no se mueven únicamente las claves $m$ y $r$: también pueden cambiar de profundidad otros nodos y subárboles.

El único dato que proporciona la regla es que $f_m\geq f_r$. Sin embargo, esto no garantiza que el ahorro obtenido al subir la clave más buscada compense el incremento de costo producido por las demás claves que bajan de profundidad.

Podemos observarlo en el primer contraejemplo. El árbol óptimo tiene raíz 3:

```text
        3
       / \
      1   4
       \
        2

```

Su costo es:

$$C_{\text{óptimo}}=53.$$

La clave más buscada es la 1. Para colocarla como raíz, podemos realizar una rotación derecha:

```text
        1
         \
          3
         / \
        2   4

```

Analicemos cómo cambian las profundidades:

| Clave | Frecuencia | Profundidad original | Nueva profundidad |
| --- | --- | --- | --- |
| 1 | 11 | 2 | 1 |
| 2 | 1 | 3 | 3 |
| 3 | 10 | 1 | 2 |
| 4 | 9 | 2 | 3 |

La clave 1 sube un nivel, produciendo un ahorro de:

$$-11.$$

Sin embargo, la clave 3 baja un nivel, aumentando el costo en 10, y la clave 4 también baja un nivel, aumentando el costo en 9.

El cambio total es:

$$\Delta C=-11+10+9=8.$$

Por tanto, el nuevo costo es:

$$C_{\text{nuevo}}=53+8=\boxed{61}.$$

Así, colocar como raíz la clave más buscada aumenta el costo, en lugar de reducirlo.

Esto demuestra que el argumento de intercambio falla porque no podemos garantizar que el ahorro obtenido al subir una clave compense el aumento provocado por los nodos que deben bajar de profundidad.

En consecuencia, no existe una justificación general para afirmar que elegir la clave más buscada como raíz conduce a un ABB óptimo.

