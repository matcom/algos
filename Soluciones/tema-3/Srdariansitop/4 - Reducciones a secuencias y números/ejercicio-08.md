# Pregunta 8: 

Queremos reducir SAT a suma de subconjuntos sin pasar por 3-SAT, con cláusulas de cualquier largo. La columna de una cláusula de $m$ literales puede sumar de 0 a $m$ por los literales. Diseña las holguras de esa columna y su meta para que la reducción sea correcta, con la menor cantidad de números de holgura que puedas, y di qué base hace falta para que no haya acarreos. Demuestra las dos direcciones.

---

**Notación.** $\varphi$ es una fórmula en FNC con $n$ variables y cláusulas $C_1, \dots, C_k$, donde $C_j$ tiene $m_j$ literales distintos y $m = \max_j m_j$. Igual que en la §8, $y_i$ y $z_i$ tienen un 1 en la columna de $x_i$ y un 1 en la de cada cláusula donde aparece $x_i$ o $\lnot x_i$, respectivamente. Para una asignación $\alpha$, $t_j(\alpha)$ es el número de literales verdaderos de $C_j$.

## La construcción

Para una cláusula de $m_j$ literales:

- **meta** $m_j$ en su columna;
- **holguras** con $s_j = \lceil \log_2 m_j \rceil$ números en su columna:
  $$H(m_j) = \{1, 2, 4, \dots, 2^{s_j - 2}\} \cup \{\, m_j - 2^{s_j - 1} \,\}.$$
  Si $m_j = 1$, no hay holguras. Si $m_j = 2$, la única holgura es $2 - 1 = 1$.

Cada columna de variable tiene meta 1, y los números se escriben en base $b = \max(3, 2m)$.

**Lema 1.** Las sumas de los subconjuntos de $H(m_j)$ son exactamente $0, 1, \dots, m_j - 1$.

*Demostración.* Para $m_j = 1$, la única suma es la vacía, 0. Para $m_j \ge 2$, se escribe $s = s_j$, de modo que $2^{s-1} < m_j \le 2^s$. Las potencias $1, \dots, 2^{s-2}$ suman en binario cada valor de $0$ a $2^{s-1} - 1$, y nada más. El último número, $r = m_j - 2^{s-1}$, cumple $1 \le r \le 2^{s-1}$. Los subconjuntos que lo contienen dan los valores de $r$ a $r + 2^{s-1} - 1 = m_j - 1$. Como $r \le 2^{s-1}$, los dos intervalos se tocan o se solapan, y su unión es $0, \dots, m_j - 1$. $\square$

Por ejemplo, $H(5) = \{1, 2, 1\}$, $H(7) = \{1, 2, 3\}$, $H(8) = \{1, 2, 4\}$ y $H(17) = \{1, 2, 4, 8, 1\}$. El script comprueba el Lema 1 para todo $m_j$ de 1 a 199.

**Lema 2.** Ningún subconjunto produce acarreos en base $b = \max(3, 2m)$.

*Demostración.* Una columna de variable recibe a lo sumo $y_i + z_i = 2 < 3$. La columna de $C_j$ recibe a lo sumo sus $m_j$ literales más todas sus holguras, que por el Lema 1 suman $m_j - 1$. Eso da $2m_j - 1 < 2m \le b$. $\square$

## La reducción es correcta

**Teorema 3.** $\varphi$ es satisfacible si y solo si algún subconjunto suma $T$.

*Demostración.*

- (⇒) Sea $\alpha$ una asignación que cumple $\varphi$. Se toma $y_i$ o $z_i$ según $\alpha(x_i)$. Para cada $C_j$, como $1 \le t_j(\alpha) \le m_j$, el déficit $m_j - t_j(\alpha)$ está en $0, \dots, m_j - 1$, y por el Lema 1 hay holguras de $C_j$ que lo suman. Cada columna llega exactamente a su meta, sin acarreos.
- (⇐) Por el Lema 2, un subconjunto que suma $T$ llega a cada meta columna por columna.
  - La columna de $x_i$ suma 1, así que contiene exactamente uno de $y_i, z_i$, y eso define una asignación $\alpha$.
  - En la columna de $C_j$, los literales verdaderos aportan $t_j(\alpha)$ y las holguras a lo sumo $m_j - 1$. Como la suma es $m_j$, $t_j(\alpha) \ge 1$.

  Así que $\alpha$ cumple todas las cláusulas. $\blacksquare$

**Tamaño.** Hay $2n + \sum_j \lceil \log_2 m_j \rceil$ números, cada uno con $n + k$ dígitos en base $b \le 2m + 3$. En total son $O\big((n + \sum_j \log m_j)(n + k)\log m\big)$ bits, que es polinomial en el tamaño de $\varphi$. Con todas las cláusulas de largo 3, sale lo de la §8 con holguras $\{1, 1\}$ y meta 3, la variante del ejercicio 5.

## Cuántas holguras hacen falta

**Teorema 4.** Si una columna de cláusula de $m_j$ literales tiene meta $M$ y holguras $h_1, \dots, h_s$ (enteros positivos), y la reducción tiene que aceptar cuando $t = 1, \dots, m_j$ literales son verdaderos, entonces $s \ge \lceil \log_2 m_j \rceil$.

*Demostración.* Para cada $t \in \{1, \dots, m_j\}$, hace falta un subconjunto de holguras que sume $M - t$. Esos son $m_j$ valores distintos, y cada uno es la suma de algún subconjunto. Con $s$ holguras hay a lo sumo $2^s$ subconjuntos, así que $2^s \ge m_j$, y $s \ge \lceil \log_2 m_j \rceil$. $\blacksquare$

La construcción usa exactamente $\lceil \log_2 m_j \rceil$ holguras, así que es mínima. La búsqueda exhaustiva del script, con meta $m_j$, holguras de valor a lo sumo $m_j$ y la condición de no aceptar $t = 0$, confirma los mínimos 0, 1, 2, 2, 3, 3, 3, 3 para $m_j = 1, \dots, 8$, que son los valores de $\lceil \log_2 m_j \rceil$.

**La base.** La cláusula más larga recibe hasta $2m - 1$ en su columna, así que la base $2m$ garantiza que no haya acarreos. Con $m = 1$ hace falta al menos 3, por las columnas de variable. No hace falta que la base sea más grande.

**Ejemplo.** En $(x_1 \lor \lnot x_2 \lor x_3 \lor x_4 \lor \lnot x_5)(\lnot x_1 \lor x_2)(x_3)$:

- las holguras son $\{1, 2, 1\}$, $\{1\}$ y ninguna;
- las metas son 5, 2 y 1;
- la columna más cargada puede llegar a 9, así que la base es 10.

Hay 23 subconjuntos que suman $T$, así que la fórmula es satisfacible. La holgura $\{1, 2, 1\}$ da algunas sumas de dos formas, así que no hay que esperar que ese número coincida con el de asignaciones.

**Comprobación.** Se tomaron 300 fórmulas al azar, con 2 a 5 variables y cláusulas de 1 a 7 literales. Un tercio lleva un pequeño núcleo insatisfacible mezclado, y en total quedaron 195 satisfacibles y 105 no. La respuesta de la reducción coincide con la satisfacibilidad en todas, y ninguna columna podía acarrear.

**Conclusión.** Una cláusula de $m_j$ literales se resuelve con meta $m_j$ y $\lceil \log_2 m_j \rceil$ holguras, $1, 2, \dots, 2^{s-2}$ y $m_j - 2^{s-1}$, cuyas sumas cubren justo $0, \dots, m_j - 1$. Se completan $t \ge 1$ literales verdaderos, pero no $t = 0$. Por conteo, menos holguras no alcanzan. La columna más cargada suma $2m - 1$, así que la base $\max(3, 2m)$ evita acarreos, y la reducción es polinomial para SAT con cláusulas de cualquier largo.

## Código

`extra 08/generate.py` construye las holguras y comprueba sus sumas. Busca por fuerza bruta el mínimo de holguras para $m_j \le 8$, y compara la reducción con la satisfacibilidad en fórmulas al azar con cláusulas de distintos largos. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_holguras.png` (cuántas holguras hacen falta).** Las holguras usadas, $\lceil \log_2 m \rceil$, para $m$ de 1 a 32, con los mínimos de la búsqueda exhaustiva marcados.

**`fig2_comprobacion.png` (la reducción es correcta).** Las 300 fórmulas, satisfacibles e insatisfacibles, con 0 fallos.
