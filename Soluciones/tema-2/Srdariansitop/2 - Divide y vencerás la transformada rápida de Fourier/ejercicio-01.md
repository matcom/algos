# Pregunta 1: 

Calcula a mano la DFT de (1, 2, 3, 4) con la recursión de la §5, escribiendo las DFT de los pares y de los impares antes de combinarlas.


---

## Convenciones

Como en la §5, la DFT de $(a_0, \dots, a_{n-1})$ es la lista de valores de $A(x) = a_0 + a_1 x + \dots + a_{n-1}x^{n-1}$ en las raíces $n$-ésimas de la unidad,
$$y_k = A(\omega_n^k) = \sum_{j=0}^{n-1} a_j\,\omega_n^{jk}, \qquad \omega_n = e^{2\pi i/n},$$
con el signo $+$ del libro. La recursión de la §5 calcula $P$, la DFT de los pares $(a_0, a_2, \dots)$, e $I$, la DFT de los impares $(a_1, a_3, \dots)$, las dos de tamaño $n/2$, y las combina, para $k < n/2$, con
$$y_k = P_k + \omega_n^k I_k, \qquad y_{k+n/2} = P_k - \omega_n^k I_k .$$
El caso base es $n = 1$, con $y_0 = a_0$. Para $n = 4$, $\omega_4 = e^{\pi i/2} = i$, y para $n = 2$, $\omega_2 = -1$.

---

## La DFT de los pares y de los impares

$A(x) = 1 + 2x + 3x^2 + 4x^3$. Los pares son $(a_0, a_2) = (1, 3)$ y los impares $(a_1, a_3) = (2, 4)$. Cada uno es una DFT de tamaño 2, que la recursión vuelve a partir.

**DFT de los pares, $(1, 3)$.** Sus pares e impares son $(1)$ y $(3)$, de tamaño 1, así que sus DFT son $P' = (1)$ e $I' = (3)$. Con $n = 2$ y $k = 0$, $\omega_2^0 = 1$:
$$P_0 = 1 + 1 \cdot 3 = 4, \qquad P_1 = 1 - 1 \cdot 3 = -2 .$$
Así, $P = (4, -2)$. (Es $1 + 3x$ en $x = 1$ y en $x = -1$.)

**DFT de los impares, $(2, 4)$.** Igual, con $(2)$ y $(4)$:
$$I_0 = 2 + 1 \cdot 4 = 6, \qquad I_1 = 2 - 1 \cdot 4 = -2 .$$
Así, $I = (6, -2)$. (Es $2 + 4x$ en $x = 1$ y en $x = -1$.)

---

## La combinación

Con $n = 4$ y $\omega_4 = i$, para $k = 0, 1$:

| $k$ | $\omega_4^k$ | $t = \omega_4^k I_k$ | $y_k = P_k + t$ | $y_{k+2} = P_k - t$ |
|---|---|---|---|---|
| 0 | $1$ | $1 \cdot 6 = 6$ | $y_0 = 4 + 6 = 10$ | $y_2 = 4 - 6 = -2$ |
| 1 | $i$ | $i \cdot (-2) = -2i$ | $y_1 = -2 - 2i$ | $y_3 = -2 + 2i$ |

**Resultado.**
$$\operatorname{DFT}(1, 2, 3, 4) = (10,\ -2 - 2i,\ -2,\ -2 + 2i).$$

**Comprobación directa.** Evaluando $A$ en las cuatro raíces cuartas, $1, i, -1, -i$:
- $A(1) = 1 + 2 + 3 + 4 = 10$;
- $A(i) = 1 + 2i + 3i^2 + 4i^3 = 1 + 2i - 3 - 4i = -2 - 2i$;
- $A(-1) = 1 - 2 + 3 - 4 = -2$;
- $A(-i) = 1 - 2i + 3i^2 - 4i^3 = 1 - 2i - 3 + 4i = -2 + 2i$.

Coincide con la recursión. Dos controles más: $y_3 = \overline{y_1}$, como tiene que pasar con coeficientes reales, porque $\omega_4^3 = \overline{\omega_4}$ y $A(\bar z) = \overline{A(z)}$; y por la inversa de la §6, $a_0 = \frac14 \sum_k y_k = \frac14 (10 - 2 - 2i - 2 - 2 + 2i) = \frac{4}{4} = 1$.

**Lo que hizo la recursión.** En el último paso, $y_0$ e $y_2$ salen del mismo par $(P_0, I_0)$ con signos opuestos, porque $\omega_4^2 = -1$ (la primera parte del lema de la mitad), y lo mismo $y_1$ e $y_3$. En total se hicieron 4 multiplicaciones por potencias de $\omega$: una en cada DFT de tamaño 2 y dos en la combinación final. Es $(n/2)\log_2 n = 2 \cdot 2 = 4$, que es lo que demuestra el ejercicio 2.

**Conclusión.** Las DFT de tamaño 2 son $P = (4, -2)$ para los pares $(1, 3)$ e $I = (6, -2)$ para los impares $(2, 4)$. Combinándolas con $\omega_4 = i$ queda $\operatorname{DFT}(1, 2, 3, 4) = (10, -2-2i, -2, -2+2i)$, los valores de $1 + 2x + 3x^2 + 4x^3$ en $1, i, -1, -i$.

## Código

`extra 01/generate.py` copia `raiz`, `dft` y `fft` de la §4 y la §5. A la `fft` solo le agrega un registro de cada llamada (entrada, $P$, $I$ y cada paso $k$ de la combinación), que no cambia lo que calcula. Imprime la traza de arriba y compara el resultado con la `dft` de la definición y con Horner en $i^k$: los tres coinciden.

**`fig1_arbol_de_recursion.png` (La DFT de los pares y de los impares).** El árbol de llamadas de `fft([1, 2, 3, 4])`. Cada nodo muestra su entrada y su DFT: las hojas $(1), (3), (2), (4)$, las DFT de tamaño 2 de los pares (azul) y de los impares (naranja), y la raíz con el resultado (verde).

**`fig2_traza_combinaciones.gif` (animación paso a paso).** Cada paso de combinación en el orden en que lo ejecuta la recursión, un paso por fotograma: primero $(1, 3)$, después $(2, 4)$, y al final $k = 0$ y $k = 1$ de la llamada sobre $(1, 2, 3, 4)$. Cada fotograma muestra $P$ e $I$, el factor $t = \omega_n^k I_k$ (rojo) y los dos valores que salen, $y_k$ e $y_{k+n/2}$ (verde).

**`fig3_valores_en_el_plano.png` (La combinación).** A la izquierda, los cuatro puntos de evaluación, las raíces cuartas de la unidad. A la derecha, los cuatro valores $y_k = A(\omega_4^k)$ en el plano complejo: $y_1$ e $y_3$ son conjugados, e $y_0$ e $y_2$ son reales.
