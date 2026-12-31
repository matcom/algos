# Pregunta 5: 

**[traza]** Aplica el primer nivel de Hirschberg a $X = \text{PARALELO}$ e $Y = \text{PARABOLA}$: calcula $F$ y $B$, las sumas $F_k + B_k$ y el corte $k$. Sigue la recursión hasta obtener la subsecuencia.

---

## Convenciones

Seguimos la §9 y el código de la §10. $X = \text{PARALELO}$ ($n = 8$) e $Y = \text{PARABOLA}$ ($m = 8$), con posiciones desde 0. En la llamada sobre $X[i_0{:}i_1]$ e $Y[j_0{:}j_1]$:

- $h = \lfloor (i_0 + i_1)/2 \rfloor$ parte a $X$ en la mitad de arriba $X[i_0{:}h]$ y la de abajo $X[h{:}i_1]$;
- $F_t = \mathrm{LCS}(X[i_0{:}h],\ Y[j_0{:}j_0+t])$, la última fila de la DP sobre la mitad de arriba;
- $B_t = \mathrm{LCS}(X[h{:}i_1],\ Y[j_0+t{:}j_1])$, la DP sobre la mitad de abajo con las dos cadenas al revés;
- $t = 0, \dots, j_1 - j_0$, y el corte es $k = j_0 + t$ para el **primer** $t$ que maximiza $F_t + B_t$ (`max` de Python devuelve el primero).

Después se recurre sobre $X[i_0{:}h] \times Y[j_0{:}k]$ y $X[h{:}i_1] \times Y[k{:}j_1]$. Si un pedazo es vacío no se hace nada, y si a $X$ le queda una letra, la respuesta es esa letra si aparece en el pedazo de $Y$.

## El primer nivel: $F$, $B$, las sumas y el corte

$h = \lfloor 8/2 \rfloor = 4$: la mitad de arriba es PARA y la de abajo LELO.

**$F$: PARA contra los prefijos de PARABOLA.** Los cuatro primeros prefijos son P, PA, PAR, PARA, y PARA es prefijo de PARABOLA, así que $F_t = t$ para $t \le 4$. Agregar B, O, L o A no sube la cuenta, porque PARA ya está entera en $Y[0{:}4]$ y la LCS no puede pasar de 4:

| $t$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| $Y[0{:}t]$ | ∅ | P | PA | PAR | PARA | PARAB | PARABO | PARABOL | PARABOLA |
| $F_t$ | 0 | 1 | 2 | 3 | 4 | 4 | 4 | 4 | 4 |

Es la fila 4 de la tabla completa de la §8 (figura 4).

**$B$: LELO contra los sufijos de PARABOLA.** LELO solo tiene en común con PARABOLA las letras L y O. Una subsecuencia común de largo 2 tendría que ser LO, OL o LL: en PARABOLA la O va antes que la L (no hay LO), en LELO la O va al final (no hay OL), y PARABOLA tiene una sola L. Así que $B_t = 1$ mientras el sufijo contenga una L o una O, y 0 si no:

| $t$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| $Y[t{:}8]$ | PARABOLA | ARABOLA | RABOLA | ABOLA | BOLA | OLA | LA | A | ∅ |
| $B_t$ | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 0 |

**Las sumas.**

| $t$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| $F_t + B_t$ | 1 | 2 | 3 | 4 | **5** | 5 | 5 | 4 | 4 |

El máximo es 5, y por el Lema 3 es la longitud de la subsecuencia común más larga. Se alcanza en $t = 4, 5, 6$, y el código toma el primero: **$k = 4$**. La recursión sigue en PARA × PARA ($X[0{:}4] \times Y[0{:}4]$) y en LELO × BOLA ($X[4{:}8] \times Y[4{:}8]$), los dos rectángulos sombreados de la figura 1.

## La recursión hasta obtener la subsecuencia

Cada línea es una llamada, con su sangría según la profundidad, en el orden en que se ejecutan (la mitad de arriba antes que la de abajo).

**PARA × PARA** ($X[0{:}4]$, $Y[0{:}4]$), $h = 2$: arriba PA, abajo RA.

| $t$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| $F_t = \mathrm{LCS}(\text{PA}, Y[0{:}t])$ | 0 | 1 | 2 | 2 | 2 |
| $B_t = \mathrm{LCS}(\text{RA}, Y[t{:}4])$ | 2 | 2 | 2 | 1 | 0 |
| suma | 2 | 3 | **4** | 3 | 2 |

$k = 2$. Sigue en PA × PA y RA × RA.

- **PA × PA** ($X[0{:}2]$, $Y[0{:}2]$), $h = 1$: $F = (0, 1, 1)$, $B = (1, 1, 0)$, sumas $(1, \mathbf{2}, 1)$, $k = 1$.
  - P × P: una letra, P aparece → **P**.
  - A × A: una letra, A aparece → **A**.
- **RA × RA** ($X[2{:}4]$, $Y[2{:}4]$), $h = 3$: $F = (0, 1, 1)$, $B = (1, 1, 0)$, sumas $(1, \mathbf{2}, 1)$, $k = 3$.
  - R × R → **R**.
  - A × A → **A**.

**LELO × BOLA** ($X[4{:}8]$, $Y[4{:}8]$), $h = 6$: arriba LE, abajo LO.

| $t$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| $F_t = \mathrm{LCS}(\text{LE}, Y[4{:}4+t])$ | 0 | 0 | 0 | 1 | 1 |
| $B_t = \mathrm{LCS}(\text{LO}, Y[4+t{:}8])$ | 1 | 1 | 1 | 0 | 0 |
| suma | **1** | 1 | 1 | 1 | 1 |

Todas las sumas valen 1, y el primer máximo está en $t = 0$: $k = 4 + 0 = 4$. Sigue en LE × ∅ y en LO × BOLA.

- **LE × ∅** ($Y[4{:}4]$ vacío): nada.
- **LO × BOLA** ($X[6{:}8]$, $Y[4{:}8]$), $h = 7$: $F = \mathrm{LCS}(\text{L}, \cdot) = (0, 0, 0, 1, 1)$, $B = \mathrm{LCS}(\text{O}, \cdot) = (1, 1, 0, 0, 0)$, sumas $(\mathbf{1}, 1, 0, 1, 1)$, $k = 4$.
  - L × ∅: nada.
  - O × BOLA: una letra, O aparece → **O**.

**La subsecuencia.** Las letras salen en el orden de la recursión: P, A, R, A, O. Hirschberg devuelve **PARAO**, de largo 5, que es subsecuencia de PARALELO (P A R A · · · O) y de PARABOLA (P A R A · O · ·).

**Comprobación.** La tabla completa de la §8 también da largo 5, pero su recorrido hacia atrás devuelve PARAL. Las dos son las únicas subsecuencias comunes de largo 5 (el script las enumera todas). La diferencia está en el empate de LELO × BOLA: todas las sumas valen 1, y el corte en $t = 0$ manda la L de LE contra un pedazo vacío de $Y$. Si el código tomara $t = 3$ ($k = 7$), la mitad LE quedaría frente a BOL y encontraría la L. Como dice la §9, cualquier máximo sirve: el Lema 3 no pide que el punto sea único, solo garantiza que el largo no se pierde.

**Las celdas.** El primer nivel calcula $4 \cdot 8 + 4 \cdot 8 = 64 = nm$ celdas; el segundo, $16 + 16 = 32$; el tercero, $4 + 4 + 0 + 8 = 16$; y las hojas, $1 + 1 + 1 + 1 + 0 + 4 = 8$. En total 120, menos que $2nm = 128$, como corresponde a $n = 8$, potencia de 2.

**Conclusión.** En el primer nivel $F = (0,1,2,3,4,4,4,4,4)$, $B = (1,1,1,1,1,1,1,0,0)$, el máximo de $F + B$ es 5 y el corte es $k = 4$. La recursión parte el problema en PARA × PARA, que da PARA, y LELO × BOLA, que da O, y Hirschberg devuelve PARAO, una subsecuencia común más larga de largo 5.

## Código

`extra 05/generate.py` usa `fila_adelante`, `fila_atras`, `corte` y `hirschberg` del capítulo, con `hirschberg` instrumentado para guardar cada llamada, y `lcs_tabla` de la §8 para comparar. La salida está en `salida.txt`, y las tablas de arriba salen de ella.

**`fig1_primer_nivel.png` (El primer nivel).** La rejilla de PARALELO (filas) por PARABOLA (columnas) con la fila $h = 4$ en negro y el corte $k = 4$ en verde punteado. Debajo, $F$ en azul, $B$ en naranja y $F + B$ en verde, con el máximo elegido rodeado. Los rectángulos sombreados son los dos subproblemas.

**`fig2_recursion_completa.png` (La recursión).** Todos los rectángulos de la recursión, los puntos de corte $(h, k)$ en verde y, en verde claro, las hojas de una letra que agregan su letra a la salida: P, A, R, A y O.

**`fig3_traza_recursion.gif` (animación de la recursión).** Una llamada por fotograma, en el orden de ejecución. El rectángulo activo va en azul, y a la derecha están sus pedazos de $X$ y de $Y$, $h$, $F$, $B$, $F + B$ y $k$, o el caso base, con la salida acumulada.

**`fig4_tabla_completa.png` (Comprobación).** La tabla $L(i, j)$ completa de la §8, con la fila 4 en verde: es el $F$ del primer nivel. El valor final es 5, y el recorrido hacia atrás da PARAL, otra subsecuencia óptima.
