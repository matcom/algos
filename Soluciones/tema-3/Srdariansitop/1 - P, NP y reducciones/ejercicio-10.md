# Pregunta 10: 

La suma de subconjuntos se resuelve en $O(nT)$ con una tabla de booleanos, y el capítulo 19 demuestra que es NP-completo. ¿Contradice esto que $P \ne NP$ sea posible? Mide el tamaño de la entrada en bits, explica cuál de las dos afirmaciones habla de qué, y di qué pasaría si los números se escribieran en unario.

---

**El algoritmo.** $S[i][t]$ dice si algún subconjunto de $a_1, \dots, a_i$ suma $t$:

$$S[0][t] = [t = 0], \qquad S[i][t] = S[i-1][t] \lor \big(t \ge a_i \land S[i-1][t - a_i]\big).$$

La respuesta es $S[n][T]$. Son $(n + 1)(T + 1)$ casillas de costo $O(1)$: $O(nT)$ operaciones.

## El tamaño de la entrada

La entrada son $n$ números y $T$, escritos **en binario**: $|x| = \sum_i \lceil \log_2(a_i + 1) \rceil + \lceil \log_2(T + 1) \rceil$ bits (más separadores). Un número $v$ ocupa $\Theta(\log v)$ bits, así que $T \ge 2^{\lceil \log_2(T+1) \rceil - 1}$ puede ser **exponencial** en $|x|$.

**Lema.** $O(nT)$ no es polinomial en $|x|$.

*Demostración.* Tomemos instancias con $n$ números de $L$ bits cada uno y $T$ igual a la mitad de su suma, así que $T \ge n 2^{L-1}/2$. El tamaño es $|x| = \Theta(nL)$, y la tabla tiene $(n + 1)(T + 1) \ge n^2 2^{L-2}$ casillas. Con $n$ fijo, el tamaño crece linealmente en $L$ y las casillas como $2^L$, que es $2^{\Theta(|x|)}$. Ningún polinomio en $|x|$ acota eso. $\square$

Por eso a $O(nT)$ se le llama **pseudopolinomial**: es polinomial en el **valor** de los números, no en su **longitud**.

## No hay contradicción

Las dos afirmaciones hablan de cosas distintas:

- **"Suma de subconjuntos es NP-completo"** (capítulo 19) habla del problema con los números en **binario**, y del tiempo medido en bits. Si se resolviera en tiempo polinomial en ese tamaño, por el Teorema 2 sería P = NP.
- **"Se resuelve en $O(nT)$"** mide el tiempo en función de $n$ y del **valor** $T$. Medido en bits es $2^{\Theta(|x|)}$ (Lema), así que no es un algoritmo polinomial y no dice nada sobre P contra NP.

Son compatibles: $P \ne NP$ sigue siendo posible. Lo único que dice el algoritmo es que las instancias difíciles son las que tienen números **grandes**, de muchos bits. Con números acotados por un polinomio en $n$, $T \le \text{poly}(n)$ y $O(nT)$ sí es polinomial.

## Si los números se escribieran en unario

En unario, $v$ ocupa $v$ símbolos, y $|x|_{\text{un}} = \sum_i a_i + T + O(n) \ge \max(n, T)$.

1. **El algoritmo se vuelve polinomial.** $(n + 1)(T + 1) \le |x|_{\text{un}}^2$, así que SUMA-DE-SUBCONJUNTOS-UNARIA está en P.
2. **La versión unaria no puede ser NP-completa, salvo que P = NP.** Si lo fuera, el Teorema 2 daría P = NP. Mirado desde la reducción: una reducción polinomial desde un problema NP-completo, como la del capítulo 19, tiene que producir, salvo que P = NP, números de valor superpolinomial en el tamaño de su entrada, aunque en binario se escriban en espacio polinomial. Si todos sus números tuvieran valor polinomial, la tabla resolvería en tiempo polinomial un problema NP-completo. Escribir esos números en unario haría la salida superpolinomial, y eso ya no es una reducción polinomial.
3. **La codificación es parte del problema.** El mismo problema abstracto es NP-completo en binario y está en P en unario, porque la versión unaria **infla** la entrada hasta el tamaño en que la tabla es barata. Los algoritmos no se volvieron mejores: la entrada se volvió exponencialmente más grande. Un problema que sigue siendo NP-completo incluso en unario se llama **fuertemente** NP-completo, y suma de subconjuntos no lo es (salvo que P = NP).

**Ejemplo.** Con $a = (3, 5, 7, 4)$ y $T = 15$ la tabla tiene $5 \cdot 16 = 80$ casillas, y $S[4][15]$ es verdadera, por ejemplo con $3 + 5 + 7 = 15$.

**Medición.** Con $n = 20$ números de $L$ bits, para $L = 2, 4, \dots, 22$, y $T$ igual a la mitad de la suma:

| $L$ | tamaño en binario (bits) | tamaño en unario (símbolos) | casillas $(n+1)(T+1)$ |
|---|---|---|---|
| 2 | 45 | 99 | 567 |
| 10 | 213 | 22 360 | 156 387 |
| 16 | 339 | 1 470 274 | 10 291 785 |
| 22 | 465 | 92 839 641 | 649 877 361 |

Cada 2 bits más por número, que son 40 bits más de entrada, multiplican las casillas por entre 3.65 y 4.37: crecimiento exponencial en el tamaño binario. Contra el tamaño unario, las casillas son casi exactamente 7 veces el tamaño: $(n + 1)/3 = 7$, porque la tabla tiene $(n + 1)(T + 1)$ casillas, $T$ es la mitad de la suma, y el tamaño unario es la suma más $T$, es decir, $3T$. La tabla y la versión con máscara de bits coinciden con la fuerza bruta en 2 000 instancias al azar.

**Conclusión.** $O(nT)$ es polinomial en el valor de $T$ pero exponencial en su número de bits, que es como se mide el tamaño de la entrada. Por eso no contradice que suma de subconjuntos sea NP-completo, ni que $P \ne NP$. En unario el mismo algoritmo es polinomial, porque la entrada ya es tan grande como $T$, y por la misma razón la versión unaria no es NP-completa salvo que P = NP.

## Código

`extra 10/generate.py` implementa la tabla, una versión con máscara de bits y la fuerza bruta, y mide las casillas contra el tamaño binario y el unario. La salida está en `salida.txt`. Las mediciones respaldan los argumentos, pero no los sustituyen.

**`fig1_binario_y_unario.png` (el tamaño de la entrada y unario).** A la izquierda, las casillas contra el tamaño en binario, en escala semilogarítmica: una recta, es decir, exponencial, que cruza $|x|^2$ y $|x|^3$. A la derecha, contra el tamaño en unario, en escala log-log: por debajo de $|x|^2$.

**`fig2_tabla.png` (el ejemplo).** La tabla $S$ para $a = (3, 5, 7, 4)$ y $T = 15$, con las casillas verdaderas en verde y $S[4][15]$ marcada en rojo.
