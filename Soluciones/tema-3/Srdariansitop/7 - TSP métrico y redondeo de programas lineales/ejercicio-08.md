# Pregunta 8: 

En set cover con pesos (capítulo 21, §10), sea $f$ el mayor número de conjuntos que contienen a un mismo elemento. Escribe el programa entero y su relajación, y demuestra que tomar los conjuntos con $x_S \ge 1/f$ da un cubrimiento de costo a lo sumo $f \cdot \mathrm{OPT}$. ¿Qué algoritmo del capítulo es el caso $f = 2$? Modela con esto elegir cámaras de seguridad, cada una con su precio, que vigilen todos los pasillos de un edificio, si cada pasillo lo ven a lo sumo tres cámaras.

---

## El programa entero y su relajación

Hay un universo $U$, una familia de conjuntos $\mathcal{S}$ con costos $c_S > 0$, y $f = \max_{e \in U} |\{S \in \mathcal{S} : e \in S\}|$. Usamos una variable $x_S$ por conjunto, que vale 1 si se elige $S$:

$$\text{(PE)}\qquad \min \sum_{S \in \mathcal{S}} c_S\, x_S \quad\text{sujeto a}\quad \sum_{S \ni e} x_S \ge 1 \ \ \forall e \in U, \qquad x_S \in \{0, 1\}.$$

La restricción de $e$ dice que algún conjunto elegido lo contiene. La **relajación** cambia $x_S \in \{0, 1\}$ por $x_S \ge 0$. No hace falta la cota $x_S \le 1$: en un óptimo, ningún $x_S$ pasa de 1, porque bajarlo a 1 mantiene la factibilidad y no sube el costo.

$$\text{(PL)}\qquad \mathrm{LP} = \min \sum_{S} c_S\, x_S \quad\text{sujeto a}\quad \sum_{S \ni e} x_S \ge 1 \ \ \forall e \in U, \qquad x_S \ge 0.$$

Como en el lema 6, el vector característico de un cubrimiento óptimo es factible para (PL), así que $\mathrm{LP} \le \mathrm{OPT}$.

## El redondeo en $1/f$

**Teorema A.** Sea $x$ un óptimo de (PL) y $C = \{ S : x_S \ge 1/f \}$. Entonces $C$ cubre $U$, y $c(C) \le f \cdot \mathrm{LP} \le f \cdot \mathrm{OPT}$.

**Demostración.**

*$C$ cubre.* Sea $e \in U$, y sean $S_1, \dots, S_k$ los conjuntos que lo contienen, con $k \le f$. La restricción de $e$ da $x_{S_1} + \dots + x_{S_k} \ge 1$. Si todos fueran menores que $1/f$, la suma sería menor que $k/f \le 1$, una contradicción. Así que algún $x_{S_i} \ge 1/f$, ese $S_i$ está en $C$, y cubre a $e$.

*Costo.* Cada $S \in C$ cumple $1 \le f\, x_S$, así que

$$c(C) = \sum_{S \in C} c_S \le \sum_{S \in C} f\, c_S\, x_S \le f \sum_{S} c_S\, x_S = f \cdot \mathrm{LP} \le f \cdot \mathrm{OPT}.$$

La segunda desigualdad agrega los términos de los $S \notin C$, que son no negativos. La última es $\mathrm{LP} \le \mathrm{OPT}$. Como (PL) se resuelve en tiempo polinomial, el algoritmo es una $f$-aproximación polinomial. $\blacksquare$

Igual que en el teorema 7, el umbral tiene que ser **al menos** $1/f$, no "más que $1/f$": un elemento puede estar en exactamente $f$ conjuntos, todos con $x_S = 1/f$.

## El caso $f = 2$

En la reducción de vertex cover a set cover del capítulo 18, los elementos son las aristas, y cada vértice $v$ da el conjunto de sus aristas, con costo $w_v$. Cada arista está en exactamente los dos conjuntos de sus extremos, así que $f = 2$. Escrito en esos términos, (PL) es exactamente

$$\min \sum_v w_v x_v \quad \text{sujeto a} \quad x_u + x_v \ge 1 \ \ \forall \{u,v\} \in E, \qquad x_v \ge 0,$$

la relajación de vertex cover de la §10. El umbral $1/f = 1/2$ da $C = \{v : x_v \ge 1/2\}$, que es el **redondeo de Hochbaum, el teorema 7**. La cota $f \cdot \mathrm{LP}$ es su $2\,\mathrm{LP}$. Como dice el capítulo, Hochbaum lo publicó en esta generalidad, para set cover con pesos.

## Las cámaras

**Modelo.**

- **Universo:** los pasillos del edificio.
- **Conjuntos:** las cámaras. Cada cámara posible $S$ es el conjunto de pasillos que ve.
- **Costo:** el precio de cada cámara, $c_S$.
- **Restricción:** vigilar todos los pasillos es cubrir $U$, y gastar lo menos posible es set cover con pesos.

La hipótesis "cada pasillo lo ven a lo sumo tres cámaras" es $f \le 3$.

**Algoritmo.** Resolver la relajación, que tiene una variable por cámara y una restricción por pasillo, y comprar las cámaras con $x_S \ge 1/3$.

**Garantía.** Por el teorema A, todos los pasillos quedan vigilados y el gasto es a lo sumo $3\,\mathrm{LP} \le 3\,\mathrm{OPT}$. La garantía no depende del número de pasillos ni de cámaras, solo de $f = 3$. Es mejor que la del goloso del capítulo 21, $H_n$, en cuanto un conjunto puede tener más de 10 pasillos, porque $H_{11} > 3$.

**Un edificio de prueba.** `extra 08/generate.py` construye una cuadrícula de $3 \times 4$ cruces, con 17 pasillos. En cada cruce pone una o dos cámaras, y cada una ve un subconjunto al azar de los pasillos de ese cruce, con precio proporcional a cuántos ve. Después recorta lo necesario para que cada pasillo lo vean a lo sumo 3 cámaras. Usamos la primera semilla en la que la relajación sale fraccionaria, que es la 50: tiene 17 cámaras.

| | cámaras | costo |
|---|---|---|
| $\mathrm{LP}$ | — | $143/2 = 71.5$ (valores $0, \tfrac12, 1$) |
| redondeo $x_S \ge 1/3$ | 13 | 106 |
| óptimo (fuerza bruta) | 9 | 73 |
| cota $3\,\mathrm{LP}$ | — | 214.5 |

La razón real es $106/73 \approx 1.45$, muy por debajo de la garantía 3. El redondeo compra todas las cámaras con $x_S = \tfrac12$, y ahí es donde paga de más.

## Comprobación con código

El `simplex` del capítulo maximiza con el origen factible, y (PL) es de minimización con restricciones $\ge$. Por eso el script resuelve el **dual**,

$$\max \sum_e y_e \quad \text{sujeto a} \quad \sum_{e \in S} y_e \le c_S, \quad y \ge 0,$$

que cumple esas condiciones, y lee el $x$ primal en la fila objetivo final, en los costos reducidos de las holguras. Luego verifica que $x$ es factible y que $c \cdot x$ es igual al valor del dual. Por dualidad débil, eso certifica que $x$ es óptimo.

- **Al azar.** En 1500 sistemas al azar con $f$ de 1 a 4 y óptimo por fuerza bruta, el redondeo siempre cubre, $\mathrm{LP} \le \mathrm{OPT}$, y el costo es a lo sumo $f\,\mathrm{LP}$. Las peores razones medidas fueron $1$ ($f = 1$), $35/18 \approx 1.94$ ($f = 2$), $64/27 \approx 2.37$ ($f = 3$) y $52/25 = 2.08$ ($f = 4$).
- **El caso $f = 2$.** En 193 grafos con pesos, la relajación de set cover vale lo mismo que la de vertex cover del capítulo, y el redondeo en $\tfrac12$ cubre con costo a lo sumo $2\,\mathrm{OPT}$.

**Conclusión.** Para set cover con pesos y frecuencia $f$, como cada elemento está en a lo sumo $f$ conjuntos y sus $x_S$ suman al menos 1, alguno vale al menos $1/f$, y tomar esos conjuntos cubre. Cada conjunto tomado paga a lo sumo $f$ veces su aporte a $\mathrm{LP}$, así que el costo es a lo sumo $f \cdot \mathrm{OPT}$. Con $f = 2$, esto es el redondeo de vertex cover del teorema 7. Para las cámaras, con $f = 3$, el algoritmo garantiza a lo sumo el triple del gasto mínimo. El código respalda la demostración, pero no la sustituye.

## Código

**`fig1_camaras.png` (las cámaras).** El edificio de prueba, con los pasillos en gris. A la izquierda, las cámaras que compra el redondeo, con su valor $x_S$, unidas por líneas a los pasillos que ven. A la derecha, las del óptimo.
