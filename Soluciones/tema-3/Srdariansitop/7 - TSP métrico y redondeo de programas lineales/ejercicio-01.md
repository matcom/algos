# Pregunta 1: 

Sean las seis ciudades $a = (0, 5)$, $b = (2, 0)$, $c = (4, 0)$, $d = (4, 3)$, $e = (7, 6)$ y $f = (8, 4)$ del plano, con la distancia euclídea (todas las distancias son distintas). Ejecuta Prim a mano desde $a$, y después el doble árbol con raíz $a$, visitando los hijos de cada vértice por orden alfabético. Da el recorrido y su costo, y compáralo con el doble del peso del árbol.

---

## Las distancias

Todas las coordenadas son enteras, así que cada distancia es la raíz de un entero:

| | $b$ | $c$ | $d$ | $e$ | $f$ |
|---|---|---|---|---|---|
| $a$ | $\sqrt{29} \approx 5.385$ | $\sqrt{41} \approx 6.403$ | $\sqrt{20} \approx 4.472$ | $\sqrt{50} \approx 7.071$ | $\sqrt{65} \approx 8.062$ |
| $b$ | | $2$ | $\sqrt{13} \approx 3.606$ | $\sqrt{61} \approx 7.810$ | $\sqrt{52} \approx 7.211$ |
| $c$ | | | $3$ | $\sqrt{45} \approx 6.708$ | $\sqrt{32} \approx 5.657$ |
| $d$ | | | | $\sqrt{18} \approx 4.243$ | $\sqrt{17} \approx 4.123$ |
| $e$ | | | | | $\sqrt{5} \approx 2.236$ |

Comparar distancias es comparar los enteros que están bajo la raíz, así que todas las decisiones de Prim se pueden verificar sin decimales.

## Prim desde $a$

Prim mantiene, para cada ciudad fuera del árbol, la arista más barata que la une al árbol. En cada paso agrega la ciudad cuya arista más barata es la menor de todas.

| paso | candidatos: ciudad (por dónde, costo) | agrega | arista |
|---|---|---|---|
| 1 | — | $a$ | — |
| 2 | $b(a, \sqrt{29})$, $c(a, \sqrt{41})$, $d(a, \sqrt{20})$, $e(a, \sqrt{50})$, $f(a, \sqrt{65})$ | $d$ | $ad = \sqrt{20}$ |
| 3 | $b(d, \sqrt{13})$, $c(d, 3)$, $e(d, \sqrt{18})$, $f(d, \sqrt{17})$ | $c$ | $dc = 3$ |
| 4 | $b(c, 2)$, $e(d, \sqrt{18})$, $f(d, \sqrt{17})$ | $b$ | $cb = 2$ |
| 5 | $e(d, \sqrt{18})$, $f(d, \sqrt{17})$ | $f$ | $df = \sqrt{17}$ |
| 6 | $e(f, \sqrt{5})$ | $e$ | $fe = \sqrt{5}$ |

Al entrar $d$, todas las ciudades restantes están más cerca de $d$ que de $a$, así que todas cambian de "por dónde". Al entrar $c$, solo cambia $b$ ($2 < \sqrt{13}$). Al entrar $f$, cambia $e$ ($\sqrt5 < \sqrt{18}$).

El árbol mínimo tiene las aristas $ad$, $dc$, $cb$, $df$ y $fe$, y su peso es

$$w(T) = \sqrt{20} + 3 + 2 + \sqrt{17} + \sqrt{5} \approx 15.831.$$

## El doble árbol

Con raíz $a$, el árbol es: $a$ tiene un hijo, $d$; los hijos de $d$, en orden alfabético, son $c$ y $f$; $c$ tiene un hijo, $b$, y $f$ tiene un hijo, $e$.

El **paseo** del árbol baja por cada hijo y vuelve, y cruza cada arista dos veces:

$$a\,d\,c\,b\,c\,d\,f\,e\,f\,d\,a, \qquad \text{costo } 2w(T) \approx 31.663.$$

El **recorrido** son las primeras apariciones, que forman el preorden $a, d, c, b, f, e$, y se cierra volviendo a $a$:

$$a \to d \to c \to b \to f \to e \to a,$$

$$\text{costo} = \sqrt{20} + 3 + 2 + \sqrt{52} + \sqrt5 + \sqrt{50} \approx 4.472 + 3 + 2 + 7.211 + 2.236 + 7.071 = 25.990.$$

## Comparación con $2w(T)$

El recorrido cuesta $25.990$, por debajo de $2w(T) \approx 31.663$, como garantiza el teorema 3. La diferencia, $5.672$, sale de los dos atajos:

- de $b$ a $f$, el paseo hace $b \to c \to d \to f$, que cuesta $2 + 3 + \sqrt{17} \approx 9.123$, y el atajo $bf$ cuesta $\sqrt{52} \approx 7.211$, un ahorro de $1.912$;
- de $e$ a $a$, el paseo hace $e \to f \to d \to a$, que cuesta $\sqrt5 + \sqrt{17} + \sqrt{20} \approx 10.831$, y el atajo $ea$ cuesta $\sqrt{50} \approx 7.071$, un ahorro de $3.760$.

En cada caso, la desigualdad triangular garantiza que el atajo no es más largo que el tramo del paseo que reemplaza, que es lo que dice la demostración del teorema 3.

Como referencia, Held-Karp da el óptimo $\approx 23.815$, con el recorrido $a\,b\,c\,d\,f\,e$. El doble árbol paga un $9.1\,\%$ de más, mientras que la cota $2w(T)$ queda un $33\,\%$ por encima del óptimo. Además, $w(T) \approx 15.831 \le 23.815$, como dice el lema 2.

**Conclusión.** Prim desde $a$ agrega las aristas $ad, dc, cb, df, fe$, con peso $\approx 15.831$. El doble árbol da el recorrido $a\,d\,c\,b\,f\,e$, de costo $\approx 25.990$. Eso queda $5.672$ por debajo de $2w(T) \approx 31.663$, gracias a los atajos $bf$ y $ea$, y está a $1.091$ veces el óptimo.

## Código

`extra 01/generate.py` numera las ciudades $a, \dots, f$ como $0, \dots, 5$, así que el orden alfabético de los hijos coincide con el `sorted` del `preorden` del capítulo. Usa `prim`, `preorden` y `held_karp` del capítulo. Imprime las distancias exactas, la traza de Prim con los candidatos en cada paso, el paseo, el recorrido y los costos que cita el texto.

**`fig1_prim_doble_arbol.png` (Prim y el doble árbol).** Tres paneles:

1. el árbol de Prim, con el orden en que entra cada arista y su longitud;
2. la posición de cada ciudad en el preorden;
3. el recorrido, con los tramos del árbol en rojo y los dos atajos en gris discontinuo.
