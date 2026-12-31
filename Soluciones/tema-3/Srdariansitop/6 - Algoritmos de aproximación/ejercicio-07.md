# Pregunta 7: 

Quita el azar del algoritmo de §12 por **esperanzas condicionales**: decide las variables una a una; para $x_1$, calcula el número esperado de cláusulas satisfechas si $x_1$ es verdadero y el resto al azar, y lo mismo con $x_1$ falso, y quédate con el valor que da la esperanza mayor; repite con $x_2$, y así. Demuestra que la asignación final satisface al menos $7k/8$ cláusulas y que cada esperanza se calcula en tiempo polinomial. Impleméntalo y compáralo con el algoritmo de Las Vegas en fórmulas al azar de 10 a 20 variables: cláusulas satisfechas y tiempo.

---

## El algoritmo

Sea $F$ una fórmula con $k$ cláusulas sobre las variables $x_1, \dots, x_v$. Cada cláusula tiene tres literales de variables distintas, como en la §12. Para una asignación parcial $\rho$ de las variables $x_1, \dots, x_i$, escribimos

$$E(\rho) = E\bigl[X \mid x_1, \dots, x_i \text{ fijadas según } \rho,\ x_{i+1}, \dots, x_v \text{ al azar}\bigr],$$

donde $X$ es el número de cláusulas satisfechas y cada variable libre vale verdadero o falso con probabilidad $1/2$, de forma independiente. El algoritmo fija las variables en orden. Para $x_{i+1}$, calcula $E(\rho, x_{i+1} = \text{V})$ y $E(\rho, x_{i+1} = \text{F})$, y se queda con el valor que da la mayor de las dos esperanzas.

## Cada esperanza se calcula en tiempo polinomial

**Lema A.** Para una cláusula $C$ y una asignación parcial $\rho$:

- si algún literal de $C$ con variable fijada es verdadero bajo $\rho$, $\Pr[C \text{ satisfecha}] = 1$;
- si no, y $C$ tiene $u$ literales con variable libre, $\Pr[C \text{ satisfecha}] = 1 - 2^{-u}$. En particular vale 0 si $u = 0$.

Por linealidad de la esperanza, $E(\rho) = \sum_{C \in F} \Pr[C \text{ satisfecha}]$, que se calcula en $O(k)$ operaciones.

**Demostración.** En el primer caso, $C$ ya está satisfecha sin importar las variables libres. En el segundo, sus literales fijados son todos falsos, y $C$ queda sin satisfacer exactamente cuando sus $u$ literales libres salen falsos. Como los literales son de variables distintas, cada uno es falso con probabilidad $1/2$ de forma independiente, y los $u$ lo son a la vez con probabilidad $2^{-u}$. Para la suma, $X = \sum_C X_C$ con indicadoras, y la linealidad de la esperanza (capítulo 8) no pide independencia entre cláusulas. Cada cláusula se mira en tiempo constante, porque tiene tres literales. $\square$

El algoritmo calcula $2v$ esperanzas, dos por variable, así que el tiempo total es $O(vk)$, polinomial. Los números $1 - 2^{-u}$ son múltiplos de $1/8$, así que se calculan sin redondeo.

## La asignación final satisface al menos $7k/8$

**Lema B.** Para toda asignación parcial $\rho$ de $x_1, \dots, x_i$:

$$E(\rho) = \tfrac12\,E(\rho, x_{i+1} = \text{V}) + \tfrac12\,E(\rho, x_{i+1} = \text{F}) \le \max\bigl\{E(\rho, x_{i+1} = \text{V}),\ E(\rho, x_{i+1} = \text{F})\bigr\}.$$

**Demostración.** La igualdad es la ley de la esperanza total, condicionando en el valor de $x_{i+1}$, que es verdadero o falso con probabilidad $1/2$ cada uno. Un promedio de dos números no supera al mayor de los dos. $\square$

**Teorema C.** La asignación $a$ que devuelve el algoritmo satisface al menos $7k/8$ cláusulas.

**Demostración.** Sea $\rho_i$ la asignación parcial después de fijar $i$ variables, y $E_i = E(\rho_i)$.

- Al principio no hay nada fijado, y por la §12, $E_0 = E[X] = \sum_C 7/8 = 7k/8$.
- El algoritmo elige el valor de $x_{i+1}$ que alcanza el máximo del lema B, así que $E_{i+1} \ge E_i$.
- Al final están fijadas todas las variables, no queda azar, y $E_v$ es exactamente el número de cláusulas que satisface $a$.

Por lo tanto, $\text{satisfechas}(a) = E_v \ge E_{v-1} \ge \dots \ge E_0 = 7k/8$. $\blacksquare$

Junto con la cota $\mathrm{OPT} \le k$, esto da una $7/8$-aproximación **determinista**. Es la misma garantía que la de la §12, pero sin azar y sin repetir intentos.

## Implementación y comparación

`extra 07/generate.py` implementa la esperanza del lema A con fracciones exactas, el algoritmo por esperanzas condicionales y el algoritmo de Las Vegas de la §12, que repite asignaciones al azar hasta satisfacer al menos $7k/8$ cláusulas.

**La esperanza es correcta.** En 100 asignaciones parciales al azar sobre fórmulas con $v = 10$ y $k = 40$, la fórmula del lema A coincide con el promedio sobre todas las completaciones en todos los casos.

**El invariante se cumple.** En todas las corridas, $E_{i+1} \ge E_i$ y $E_v$ es igual al número de cláusulas satisfechas. En la figura 1, con $v = 16$ y $k = 64$, la esperanza sube de $E_0 = 56 = 7k/8$ a $E_{16} = 64$, que en esa fórmula es el óptimo.

**Comparación.** Fórmulas al azar con $v = 10, \dots, 20$ y $k = 4v$ cláusulas, 8 por cada $v$, con el óptimo calculado sobre las $2^v$ asignaciones.

| $v$ | $k$ | $7k/8$ | condicionales | Las Vegas | óptimo | ms cond. | ms LV | intentos LV |
|---|---|---|---|---|---|---|---|---|
| 10 | 40 | 35.0 | 39.38 | 37.00 | 40.00 | 1.57 | 0.034 | 2.00 |
| 12 | 48 | 42.0 | 46.25 | 43.62 | 48.00 | 2.50 | 0.031 | 1.50 |
| 14 | 56 | 49.0 | 54.25 | 50.62 | 56.00 | 3.00 | 0.041 | 1.75 |
| 16 | 64 | 56.0 | 63.00 | 57.38 | 63.75 | 3.94 | 0.064 | 2.50 |
| 18 | 72 | 63.0 | 70.75 | 65.00 | 71.75 | 7.42 | 0.068 | 1.88 |
| 20 | 80 | 70.0 | 78.50 | 72.50 | 79.50 | 8.01 | 0.067 | 1.50 |

La tabla completa, con todos los $v$ de 10 a 20, está en `salida.txt`.

- **Cláusulas satisfechas.** Las esperanzas condicionales satisfacen más cláusulas que Las Vegas en los 11 valores de $v$. Llegan a entre el 96 % y el 99 % de las cláusulas, y nunca a menos de $0.938$ veces el óptimo. Las Vegas se detiene en cuanto pasa $7k/8$, así que queda cerca de ese umbral, entre el 90 % y el 93 %. Es lo que se le pide y nada más.
- **Tiempo.** Las Vegas es unas 50 a 100 veces más rápido. Necesita entre 1.4 y 2.5 intentos en promedio, y cada intento cuesta $O(v + k)$. Las esperanzas condicionales recalculan $2v$ esperanzas de costo $O(k)$, en total $O(vk)$, y con fracciones exactas. Su tiempo crece con $v$, de 1.6 a 8 ms.
- **La garantía.** Lo que se gana es la certeza. Las Vegas tiene tiempo **esperado** a lo sumo $8k$ intentos, pero un número de intentos sin cota fija; en estas corridas el máximo fue 7. Las esperanzas condicionales tienen tiempo determinista $O(vk)$ y siempre la misma respuesta.

**Conclusión.** Fijar cada variable al valor de mayor esperanza condicional nunca hace bajar esa esperanza. Como empieza en $7k/8$ y termina en el número de cláusulas satisfechas, la asignación final satisface al menos $7k/8$. Cada esperanza es una suma de $1$ o $1 - 2^{-u}$ por cláusula, y se calcula en $O(k)$. En la práctica, el algoritmo determinista satisface más cláusulas que Las Vegas y tarda más, aunque sigue siendo polinomial y con un tiempo garantizado. Las mediciones respaldan la demostración, pero no la sustituyen.

## Código

**`fig1_esperanza_por_paso.png` (la esperanza no baja).** La esperanza condicional $E_i$ después de fijar $i$ variables, para una fórmula con $v = 16$ y $k = 64$. Empieza en $7k/8 = 56$, sube en cada paso y termina en 64, el óptimo de esa fórmula.

**`fig2_comparacion.png` (la comparación).** A la izquierda, la fracción media de cláusulas satisfechas por cada algoritmo y por el óptimo, contra $7/8$. A la derecha, el tiempo medio de cada algoritmo en escala logarítmica.
