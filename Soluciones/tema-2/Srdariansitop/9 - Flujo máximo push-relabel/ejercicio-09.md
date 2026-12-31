# Pregunta 9: 

★ **Entrada que rompe.** Busca una familia de redes y una regla de elección de activos en la que los empujes no saturantes crezcan lo más rápido que puedas en función de $V$ y $E$. Compara con la cota $4V^2(V + E)$ de la §8: ¿qué parte de la demostración paga tu familia?

---

## Qué hay que pagar para tener muchos no saturantes

La cuenta de la §8 usa el potencial $\Phi = \sum_{v \text{ activo}} h(v)$. Cada empuje no saturante lo baja al menos 1, así que los no saturantes no pueden pasar de lo que sube $\Phi$ en toda la ejecución. $\Phi$ solo sube por dos causas:

- **reetiquetados**, que en total lo suben a lo sumo $(2V - 1)(V - 2) < 2V^2$;
- **empujes saturantes que activan a alguien**, cada uno a lo sumo $h(v) \le 2V - 1$, y hay a lo sumo $2VE$ saturantes: en total $(2V - 1) \cdot 2VE$.

El término grande es el segundo, $\approx 4V^2E$. Para acercarse hay que lograr dos cosas a la vez: (a) que cada saturante active un vértice **alto**, que después baje su exceso **escalón a escalón**, un no saturante por escalón; y (b) que haya **muchos** saturantes. La familia que sigue consigue (a) por completo y (b) solo en parte.

## La familia: el carrusel $C(L, K)$

- Vértices: $s = 0$; una **cadena** $x_1, \dots, x_L$ (números $1$ a $L$); $K$ **alimentadores** $y_1, \dots, y_K$ (números $L + 1$ a $L + K$); y $t$.
- Aristas: $x_1 \to x_2 \to \dots \to x_L \to t$, cada una de capacidad $K^2$; $s \to y_j$ con capacidad $K$; y desde cada $y_j$, **$K$ aristas paralelas** $y_j \to x_1$ de capacidad 1.

Son $V = L + K + 2$ vértices y $E = L + K + K^2$ aristas. El flujo máximo es $K^2$: el corte $\{s\}$ tiene capacidad $K \cdot K$, y las $K^2$ aristas paralelas lo llevan entero a $x_1$.

**La regla** es la del `generico` del capítulo: el activo de **menor número**. Como la cadena está numerada antes que los alimentadores, mientras haya exceso en la cadena se atiende a la cadena.

**Lo que pasa.** Un alimentador $y_j$, a altura $h(x_1) + 1$, empuja por una de sus aristas paralelas: manda **una** unidad y la satura. Eso activa a $x_1$, que tiene menor número que cualquier alimentador, así que la unidad baja por la cadena **antes** de que entre la siguiente: un empuje por arista, $L$ empujes, cada uno de 1 unidad por una arista de capacidad $K^2$. Esos empujes no saturan, salvo los de la última unidad, que llena cada arista de la cadena exactamente hasta $K^2$. Las primeras $L$ unidades además construyen la escalera de alturas $h(x_i) = L - i + 1$ (la figura 1 muestra las alturas finales). Resultado:

$$\#\text{no saturantes} = L\,(K^2 - 1).$$

El script lo comprueba para **todo** $1 \le L, K \le 12$: el genérico del capítulo da flujo $K^2$ y exactamente $L(K^2 - 1)$ no saturantes. La explicación de arriba no es una demostración completa: la parte delicada es que ninguna unidad retrocede por la cadena, y eso lo comprobamos con código para esos tamaños, no en general.

## Cuánto crece

Con $L = K$: $V = 2K + 2$, $E = K^2 + 2K$, y los no saturantes son $K(K^2 - 1) = K^3 - K$. Como $V \cdot E \approx 2K^3$, el cociente con $V E$ tiende a $1/2$.

| $K$ | $V$ | $E$ | no saturantes | no sat./$(VE)$ | no sat./cota $4V^2(V + E)$ |
|---|---|---|---|---|---|
| 4 | 10 | 24 | 60 | 0.250 | 0.00441 |
| 8 | 18 | 80 | 504 | 0.350 | 0.00397 |
| 16 | 34 | 288 | 4 080 | 0.417 | 0.00274 |
| 32 | 66 | 1 088 | 32 736 | 0.456 | 0.00163 |
| 48 | 98 | 2 400 | 110 544 | 0.470 | 0.00115 |

En general, para $V$ y $E$ dados (con $E \le V^2/4$, usando aristas paralelas), se toma $K \approx \sqrt{E}$ y $L \approx V - \sqrt{E}$, y salen unos $(V - \sqrt{E})\,E$ no saturantes: **$\Theta(VE)$**. La cota de la §8 es $\Theta(V^2E)$ (con $E \ge V$): nuestra familia queda un factor $V$ por debajo, y el cociente con la cota baja como $1/(16K)$.

**La regla importa.** En los mismos carruseles (con $L = K$):

| regla | no saturantes |
|---|---|
| menor número (la del capítulo) | $K(K^2 - 1)$ |
| menor altura | $K(K^2 - 1)$, lo mismo |
| mayor altura (la de la §10) | $K(K - 1)$ |
| mayor número | 0 |
| FIFO | 0 |

Los valores de la tabla son los medidos para $K = 4, 8, 16, 24, 32, 48$. Una explicación plausible, que no comprobamos paso a paso: con mayor número o FIFO, los alimentadores mandan muchas unidades a $x_1$ antes de que la cadena se mueva, y el exceso baja en bloques grandes que saturan la cadena; con mayor altura, los alimentadores, más altos que la cadena, se descargan antes. La familia rompe a la regla del capítulo, y no a las de las §9 y §10, como debe ser: sus cotas son mejores.

## ¿Qué parte de la demostración paga la familia?

El script mide lo que sube $\Phi$ por cada causa. Con $K = 48$:

- **Saturantes que activan:** suben $\Phi$ en 110 544, **exactamente** el número de no saturantes. Cada uno de los 2 352 saturantes activa a $x_1$ a una altura que en promedio es 47.0, del orden de $L = 48$; la cota de la §8 le cobra $2V - 1 = 195$. Y cada no saturante baja $\Phi$ exactamente 1: el vértice que recibe estaba vacío y está un escalón más abajo.
- **Reetiquetados:** suben $\Phi$ en 3 527, poco comparado con lo anterior. Son 1 271, el 6.6 % de $2V^2$.
- **Número de saturantes:** 2 352, del orden de $E$, solo el 0.5 % de los $2VE$ que permite la §7.

La familia **paga por completo el factor "$2V - 1$ por cada saturante"** (salvo una constante: cada saturante activa un vértice a altura $\approx V/2$ que baja escalón a escalón), y **no paga el factor "$2V$ saturantes por arista"**: cada arista paralela satura una sola vez. Ese es el factor $V$ que falta. Para pagarlo, cada arista tendría que saturarse $\Theta(V)$ veces, y cada vez activar a un vértice alto. Por la §7, entre dos saturantes sobre la misma arista las alturas de sus extremos suben 2 en total, así que hay que hacer subir los vértices sin que el exceso deje de entrar arriba. No encontramos una familia que lo logre, y no afirmamos que exista ni que no.

**Conclusión.** El carrusel $C(L, K)$ con la regla del genérico del capítulo hace exactamente $L(K^2 - 1)$ empujes no saturantes (comprobado para $L, K \le 12$), que con $L = K$ es $\Theta(VE)$, la mitad de $V \cdot E$ en el límite. Comparado con la cota $4V^2(V + E)$ de la §8, la familia paga entero el costo de que cada saturante active un vértice alto que baja escalón a escalón, pero cada arista satura una sola vez, así que le falta el factor $V$ de las §7 y §8. La regla es esencial: con FIFO o con mayor número la misma red no hace ningún no saturante.

## Código

`extra 09/generate.py` contiene `carrusel(L, K)` y `generico_con_regla`, que repite el bucle del genérico con cinco reglas de elección y mide lo que sube $\Phi$ por cada causa. Con la regla "menor número", el script comprueba que cuenta lo mismo que el `generico` del capítulo en 500 redes, y con las cinco que el flujo coincide con el oráculo. La salida está en `salida.txt`.

**`fig1_carrusel.png` (la familia).** El carrusel con $L = K = 4$, con cada vértice a la altura en que termina el genérico: los alimentadores (con sus aristas paralelas en verde) por encima de $x_1$, y la escalera $x_1, \dots, x_4$ bajando hasta $t$ (naranja).

**`fig2_no_saturantes.png` (cuánto crece).** Los no saturantes del carrusel con $L = K$, según la regla, contra $V \cdot E$ y contra la cota $4V^2(V + E)$, en ejes logarítmicos. La curva de la regla del capítulo va paralela a $V \cdot E$ y un orden de magnitud por debajo de la cota, que tiene más pendiente.

**`fig3_potencial.png` (qué se paga).** Para cada $K$, lo que suben $\Phi$ los reetiquetados (gris), lo que lo suben los saturantes que activan (verde) y los no saturantes (verde claro). Las dos barras verdes son iguales: todos los no saturantes los pagan los saturantes.
