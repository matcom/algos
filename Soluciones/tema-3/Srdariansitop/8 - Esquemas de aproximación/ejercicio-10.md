# Pregunta 10: 

Una empresa evalúa 80 proyectos, cada uno con un costo en pesos de hasta $10^9$ y un beneficio estimado, con un presupuesto fijo. (a) Modela la elección y compara la tabla por capacidad, la tabla por valores y el FPTAS. ¿Cuál usarías si los beneficios se estiman con un error de un 5 %, y con qué $\varepsilon$? (b) La misma empresa tiene 30 camiones idénticos y 90 contenedores; cada uno ocupa más de un cuarto y menos de la mitad de un camión, entre todos llenan exactamente los 30, y cada camión tiene que salir lleno. Di qué problema es y qué puedes esperar de un algoritmo polinomial.

---

## (a) Los 80 proyectos

**Modelo.** Es la mochila 0-1. Cada proyecto $i$ es un objeto con peso $p_i$, su costo en pesos (hasta $10^9$), y valor $v_i$, su beneficio estimado. La capacidad $W$ es el presupuesto. Se busca $S$ que maximice $\sum_{i \in S} v_i$ con $\sum_{i \in S} p_i \le W$.

**Comparación de los tres métodos.**

| método | tiempo | aquí |
|---|---|---|
| tabla por capacidad (cap. 20) | $O(nW)$ | $W$ es una suma de costos de hasta $10^9$: con $W \approx 1.26 \cdot 10^{10}$, son $\approx 10^{12}$ celdas. Inviable. |
| tabla por valores (§2) | $O(n \sum v_i)$ | depende de cómo se escriban los beneficios. En pesos, con beneficios de hasta $1.6\cdot 10^8$, son $3.3 \cdot 10^{11}$ celdas. Inviable. |
| FPTAS (§3–5) | $O(n^3/\varepsilon)$, o $O(n^2/\varepsilon)$ con el ejercicio 3 | no depende de las magnitudes, solo de $n = 80$ y $\varepsilon$. |

Las dos tablas exactas son pseudopolinomiales, y aquí los números son grandes. El FPTAS es el único de los tres que se puede ejecutar.

**El error de 5 %.** Supongamos que cada beneficio estimado $\hat v_i$ cumple $0.95\, v_i \le \hat v_i \le 1.05\, v_i$, donde $v_i$ es el beneficio real. Sea $S$ lo que devuelve un algoritmo de razón $1 - \varepsilon$ sobre los $\hat v$, y $S^*$ el óptimo con los beneficios reales. Entonces

$$v(S) \ge \frac{\hat v(S)}{1.05} \ge \frac{(1 - \varepsilon)\,\widehat{\mathrm{OPT}}}{1.05} \ge \frac{(1-\varepsilon)\,\hat v(S^*)}{1.05} \ge (1 - \varepsilon)\,\frac{0.95}{1.05}\, v(S^*).$$

Aun resolviendo exacto, con $\varepsilon = 0$, la garantía sobre el beneficio real es solo $0.95/1.05 \approx 0.905$. Con $\varepsilon = 1/100$ baja a 0.896, y con $\varepsilon = 1/20$ a 0.860. Pedir $\varepsilon$ mucho menor que el error de los datos no compra nada real. Pedirlo del mismo orden, $\varepsilon = 1/20$, duplica la pérdida garantizada.

**Recomendación.** Usaría el **FPTAS**, mejor en la versión $O(n^2/\varepsilon)$ del ejercicio 3, con **$\varepsilon = 1/100$**, un orden de magnitud por debajo del error de las estimaciones. Su aporte a la pérdida garantizada es de un 1 %, frente al 9.5 % que ya ponen los datos. Con $n = 80$ cuesta $80 \cdot (2 \cdot 80 \cdot 100 + 1) \approx 1.3 \cdot 10^6$ celdas: es instantáneo.

**Experimento.** `extra 10/generate.py` simula 80 proyectos con costos entre $10^7$ y $10^9$, beneficios estimados de hasta $1.6\cdot 10^8$ y $W = \sum p_i/3$. Como no se puede calcular el óptimo exacto, se compara contra la cota de la mochila fraccionaria (lemas 1 y 2 del capítulo 20), que es al menos el óptimo:

| algoritmo | celdas | tiempo | estimado / cota | peor real / cota real |
|---|---|---|---|---|
| capítulo, $\varepsilon = 1/20$ | 3 259 680 | 0.53 s | 0.9984 | 0.9933 |
| ejercicio 3, $\varepsilon = 1/20$ | 256 080 | 0.03 s | 0.9979 | 0.9927 |
| ejercicio 3, $\varepsilon = 1/100$ | 1 280 080 | 0.19 s | 0.9984 | 0.9933 |

La última columna simula 200 veces los beneficios reales, con cada estimado multiplicado por un factor de $[1/1.05,\ 1.05]$, y compara el beneficio real de la elección con la cota fraccionaria real. Los tres quedan a menos de un 1 % de la cota, muy por encima de las garantías. Las diferencias entre ellos, de una milésima, son menores que el ruido de los datos. Las garantías son de peor caso, y estos números son de una instancia: el experimento respalda la recomendación, pero no la sustituye.

## (b) Los 30 camiones

**Qué problema es.** Sea $B$ la capacidad de un camión y $a_1, \dots, a_{90}$ los tamaños de los contenedores, enteros en la unidad de medida que se use. Las condiciones son:

- $B/4 < a_i < B/2$;
- $\sum_i a_i = 30B$;
- cada camión sale lleno, con carga exactamente $B$.

Es exactamente **3-PARTICIÓN** con $q = 30$, el problema de §8 del capítulo: repartir los $3q$ números en $q$ grupos que sumen $B$. Las cotas obligan a tres contenedores por camión, y que salgan todos llenos equivale a que todos los grupos sumen $B$, porque la suma total es $30B$.

**Qué esperar de un algoritmo polinomial.** 3-PARTICIÓN es **fuertemente** NP-completo (Garey y Johnson). Si P ≠ NP:

1. **No hay algoritmo polinomial** que decida siempre si los camiones pueden salir llenos, ni que encuentre el reparto cuando existe.
2. **Tampoco hay algoritmo pseudopolinomial** (teorema 3). Medir los contenedores en unidades chicas, de modo que $B$ sea un número pequeño, no ayuda: el problema sigue siendo difícil con números polinomiales en el tamaño. En el problema de los proyectos, los números grandes se domaban redondeando. Aquí la dificultad no está en los números.
3. **Ningún esquema ayuda a decidir.** "Salir lleno" es una condición exacta, sin nada que aproximar. Si se relaja a "usar el menor número de camiones", el problema es empaquetamiento en cajas, que por el ejercicio 5 es fuertemente NP-duro, no tiene FPTAS (corolario 6) y no admite razón menor que $3/2$. Lo que se puede esperar es una razón constante, como el $2\,\mathrm{OPT}$ de Next Fit: algunos camiones más de 30, no medio llenos.

En la práctica, lo razonable es combinar:

- heurísticas;
- un método exacto exponencial, como ramificación con poda o programación entera, que puede resolver instancias concretas de este tamaño sin garantía de tiempo;
- y, si no encuentra el reparto en un tiempo razonable, aceptar un camión de más.

**Experimento.** Se planta una instancia con solución: 30 tríos que suman $B = 1000$, con cada contenedor entre 251 y 499. First Fit Decreasing usa 33 camiones, y solo 7 salen llenos. Una vuelta atrás simple, con límite de $2 \cdot 10^5$ nodos, encuentra el reparto con $q = 5$, en 24 271 nodos, pero se rinde desde $q = 8$, aunque todas las instancias tienen solución. FFD no llena todos los camiones en ninguno de los tamaños probados. Esto ilustra la dificultad, pero no la demuestra: un método exacto más inteligente resolvería estas instancias concretas. Lo que el teorema excluye es un método polinomial que funcione **siempre**.

**Conclusión.** (a) Es una mochila con números grandes. Las tablas por capacidad y por valores pedirían del orden de $10^{11}$ a $10^{12}$ celdas, y el FPTAS no depende de las magnitudes. Con beneficios estimados con un error de 5 %, la garantía real ya es solo $0.95/1.05$ aun con el óptimo exacto, así que basta $\varepsilon = 1/100$, con la versión $O(n^2/\varepsilon)$ del ejercicio 3. (b) Los camiones son 3-PARTICIÓN con $q = 30$, que es fuertemente NP-completo. Si P ≠ NP, no hay algoritmo polinomial ni pseudopolinomial que garantice llenarlos, por chicos que sean los números. Lo que se puede esperar son heurísticas, métodos exactos sin cota de tiempo o una aproximación con algún camión de más.

## Código

**`fig1_proyectos_y_camiones.png` (proyectos y camiones).** A la izquierda, el beneficio estimado de cada FPTAS sobre la cota fraccionaria, y el peor beneficio real simulado sobre la cota real, con la línea de la garantía $0.95/1.05$ del óptimo exacto. A la derecha, las cargas de los 33 camiones de First Fit Decreasing en la instancia plantada de 3-PARTICIÓN, con los 7 llenos en azul.
