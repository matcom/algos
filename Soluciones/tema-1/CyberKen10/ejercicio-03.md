# Ejercicio 3: pila con mínimo, y lo que no se puede

## Enunciado

> **Pila con mínimo, y lo que no se puede** (capítulos 3, 4 y 5). Diseña una pila con
> `apilar`, `desapilar` y `minimo`, las tres en $O(1)$ en el peor caso, y demuestra
> su correctitud con un invariante. Después demuestra que ninguna estructura del
> modelo de comparaciones puede tener `insertar` y `extraer_minimo` con costo
> amortizado $O(1)$ las dos. ¿Por qué no contradice esto la primera parte?

## Algoritmo

Cada nodo guarda un valor, el mínimo hasta esa altura y un enlace al nodo anterior. Al apilar se calcula el nuevo mínimo con una comparación. `minimo` solo lee la celda del tope.

Código: [ejercicio_03.py](codigo/ejercicio_03.py).

## Comprobación

Salida de `python codigo/ejercicio_03.py`:

```text
valores distintos: 60000 operaciones correctas; comparaciones en la peor: apilar 1, desapilar 0, minimo 0
muchos repetidos: 60000 operaciones correctas; comparaciones en la peor: apilar 1, desapilar 0, minimo 0
invariante: se cumple en 120000 estados
```

## Demostraciones y análisis

### Una pila que recuerda el mínimo

Numeramos las celdas de la base al tope. La celda $i$ contiene el valor $a_i$ y un segundo campo $m_i$. El invariante es

```math
m_i=\min\lbrace a_1,\ldots,a_i\rbrace\qquad(1\le i\le h),
```

donde $h$ es la altura actual. La consulta y la extracción requieren una pila no vacía.

**Inicialización.** La pila vacía no tiene celdas que puedan incumplir la condición. Si el primer valor es $x$, se guarda $(x,x)$.

**Mantenimiento.** Al apilar $x$ sobre una pila no vacía, las celdas anteriores conservan sus prefijos. La nueva guarda $\min(m_h,x)$, que es justamente el mínimo de los $h+1$ valores. Al desapilar, solo desaparece la última celda. Ningún prefijo restante cambia. Esto incluye mínimos repetidos. Por ejemplo, tras apilar $5,2,2$ y extraer un $2$, el mínimo sigue siendo $2$.

**Conclusión.** El segundo campo del tope responde `minimo` y el primero es el valor que debe devolver `desapilar`. Consultar no modifica la pila.

### Costo en el peor caso

Cada nodo enlaza con el anterior. Apilar crea un nodo, hace a lo sumo una comparación de claves y cambia el tope. Desapilar mueve un enlace y devuelve un valor. Consultar lee un campo. Las dos últimas operaciones hacen cero comparaciones de claves. Los tres métodos terminan tras un número fijo de pasos y cuestan $\Theta(1)$ en RAM, con $\Theta(h)$ espacio total. La vista `celdas` recorre la pila solo en las pruebas.

### Por qué extraer el mínimo cambia el problema

Supongamos que una estructura inicialmente vacía admite `insertar` y `extraer_minimo` con costo amortizado constante. Insertamos $n$ claves distintas y extraemos el mínimo $n$ veces. Cada salida es el menor elemento restante, así que las $2n$ operaciones ordenan cualquier permutación con $O(n)$ comparaciones.

Un árbol binario de comparaciones que ordena $n$ claves distintas necesita al menos $n!$ hojas. En una hoja se fija una permutación de las posiciones y dos órdenes distintos no admiten la misma permutación correcta. Su altura es al menos $\lceil\log_2(n!)\rceil=\Omega(n\log n)$, pues al menos la mitad de los factores de $n!$ son mayores o iguales que $n/2$. Esto contradice el costo lineal. En alguna secuencia el promedio es $\Omega(\log n)$ por operación.

La pila puede **consultar** el mínimo, pero solo **retira** el tope. Al apilar $2$ y después $7$, la consulta devuelve $2$ y la extracción devuelve $7$. La reducción a ordenar necesita retirar el $2$.
