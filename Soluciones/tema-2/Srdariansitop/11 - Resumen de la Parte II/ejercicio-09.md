# Pregunta 9: 

**[implementar y medir]** (capítulos 6 y 8) (a) Corre quickselect 10 000 veces sobre una misma entrada de $n = 10^5$ elementos distintos buscando la mediana, y dibuja la distribución del número de comparaciones dividido entre $n$. Compara la fracción de corridas que pasan de $t$ veces la media con lo que permite Markov (capítulo 8, §7), para varios $t$. (b) Diseña un híbrido: quickselect que, si ya gastó $4n$ comparaciones, sigue con la mediana de las medianas del capítulo 6 sobre el pedazo que le queda. Demuestra que su peor caso es $O(n)$ y su costo esperado también. (c) Mide el híbrido y los dos algoritmos originales con entradas al azar, ordenadas y con todas las claves iguales. ¿Qué hipótesis del capítulo 8 hace falta revisar en el último caso?

---

**Las implementaciones.** `quickselect` es el del capítulo 8, §8: elige el pivote $x$ uniforme en el arreglo actual, cobra $m - 1$ comparaciones por vuelta sobre $m$ elementos, y sigue por los menores, devuelve $x$ si $k$ cae en el bloque de los iguales, o sigue por los mayores. El particionado se hace con numpy, para poder correr 10 000 veces con $n = 10^5$, pero el conteo es el del libro. La mediana de las medianas es la del capítulo 6, §9: grupos de 5 ordenados por inserción, y en la partición una comparación $a < x$ por elemento más una $a = x$ para los que no son menores. Por el capítulo 6 hace a lo sumo $20m$ comparaciones sobre $m$ elementos, en el peor caso.

## (a) La distribución y Markov

Sobre una misma permutación de $0, \dots, n - 1$ con $n = 10^5$, buscando la mediana ($k = 49\,999$), 10 000 corridas de quickselect dan:

- media $3.3894\,n$ y desvío $0.9851\,n$;
- mínimo $1.508\,n$ y máximo $9.413\,n$, es decir 2.777 veces la media;
- 2 475 corridas pasan de $4n$ y 692 pasan de $5n$.

La media queda por debajo de las cotas del capítulo 8: $8n$ en la §9 y $4n$ en su ejercicio 3. El 4 es una cota de la **media**, no de cada corrida: una de cada cuatro corridas la pasa.

**Contra Markov.** Markov (§7) dice que, para todo $t \ge 1$, $\Pr[X > t\,\mathbb E X] \le 1/t$:

| $t$ | corridas por encima de $t \cdot$ media | Markov permite |
|---|---|---|
| 1.1 | 0.3282 (3 282) | 0.909 |
| 1.2 | 0.2302 (2 302) | 0.833 |
| 1.3 | 0.1541 (1 541) | 0.769 |
| 1.5 | 0.0607 (607) | 0.667 |
| 2.0 | 0.0031 (31) | 0.500 |

Markov acierta (la fracción medida queda siempre por debajo), pero es muy débil: con $t = 2$ permite la mitad y pasa el 0.3 %. Es lo mismo que la §7 encontró con quicksort. Markov solo usa la media y que $X \ge 0$, así que tiene que valer también para la peor variable con esa media: una que vale $t\,\mathbb E X$ con probabilidad $1/t$ y 0 el resto del tiempo (con $\ge$ en lugar de $>$, esa la alcanza). Quickselect está muy lejos de ese caso. La cola real cae casi geométricamente (en escala logarítmica la curva medida es casi una recta), porque pasar de $t$ veces la media exige muchas vueltas seguidas con pivotes malos.

## (b) El híbrido

```
hibrido(A, k):
    n ← |A|;  gastado ← 0
    mientras verdadero:
        si gastado ≥ 4n:
            devolver seleccionar(A, k)          (mediana de las medianas, capítulo 6)
        x ← elemento uniforme de A;  gastado ← gastado + |A| − 1
        menores, iguales, mayores ← partir A con x
        si k < |menores|:                    A ← menores
        si no, si k < |menores| + |iguales|: devolver x
        si no:  k ← k − |menores| − |iguales|;  A ← mayores
```

**Correctitud.** Es la de los dos algoritmos: cada vuelta de quickselect conserva que el elemento buscado es el $k$-ésimo del arreglo actual (capítulo 8, §8), y la mediana de las medianas devuelve el $k$-ésimo del pedazo que recibe (capítulo 6).

**Teorema.** El híbrido hace menos de $25n$ comparaciones en el peor caso, para toda entrada y toda moneda. Su costo esperado es a lo sumo $\mathbb E[Q] + 20n \Pr[Q \ge 4n] \le 24n$, donde $Q$ es el costo de quickselect sobre la misma entrada.

*Demostración.*

1. *La parte de quickselect cuesta menos de $5n$.* Una vuelta se hace solo si antes de ella $\text{gastado} < 4n$, y cuesta $|A| - 1 \le n - 1$, porque los arreglos solo se achican. Entonces, al terminar la última vuelta, $\text{gastado} < 4n + n - 1 < 5n$.
2. *La parte de la mediana de las medianas cuesta a lo sumo $20n$.* Recibe un pedazo de $m \le n$ elementos, y por el capítulo 6 hace a lo sumo $20m \le 20n$ comparaciones.
3. *Peor caso.* Sumando, menos de $5n + 20n = 25n$, para toda entrada y toda moneda. Es $O(n)$.
4. *Esperanza.* Acoplamos el híbrido con quickselect: mismas monedas. Hasta el cambio hacen exactamente las mismas vueltas, así que la parte de quickselect del híbrido cuesta a lo sumo $Q$. El cambio ocurre solo si quickselect, con esas monedas, ya había gastado $4n$ sin terminar, es decir, solo si $Q \ge 4n$, y entonces cuesta a lo sumo $20n$ más (paso 2). Tomando esperanzas,
   $$\mathbb E[\text{híbrido}] \le \mathbb E[Q] + 20n\,\Pr[Q \ge 4n] \le 4n + 20n = 24n,$$
   con $\mathbb E[Q] \le 4n$ del ejercicio 3 del capítulo 8 (o $8n$ con la §9, y entonces $28n$). Es $O(n)$. (También sale del paso 3, porque la esperanza no supera al peor caso; la cuenta del paso 4 dice además cuánto se paga sobre quickselect: $20n \Pr[Q \ge 4n]$.) $\blacksquare$

Markov no ayuda a acotar $\Pr[Q \ge 4n]$: daría $\mathbb E[Q]/(4n) \le 1$. Medido en la mediana, $\Pr[Q > 4n] \approx 0.25$, y el sobrecosto real es mucho menor que $20n \cdot 0.25 = 5n$, porque cuando cambia, el pedazo que queda ya es chico: el híbrido promedia $3.802\,n$ contra $3.390\,n$ de quickselect. Con un umbral mayor, por ejemplo $8n$, el híbrido cambiaría casi nunca y el peor caso seguiría siendo $O(n)$, con $29n$.

## (c) Las mediciones

Con $n = 10^5$ y $k$ la mediana; quickselect y el híbrido, 200 corridas por entrada; la mediana de las medianas es determinista y corre una vez:

| entrada | quickselect: media / máx. | mediana de medianas | híbrido: media / máx. | cambios del híbrido |
|---|---|---|---|---|
| al azar | $3.390\,n$ / $5.511\,n$ | $9.929\,n$ | $3.802\,n$ / $10.852\,n$ | 55 de 200 |
| ordenada | $3.329\,n$ / $7.055\,n$ | $7.473\,n$ | $3.642\,n$ / $9.914\,n$ | 50 de 200 |
| todas iguales | $1.000\,n$ / $1.000\,n$ | $3.500\,n$ | $1.000\,n$ / $1.000\,n$ | 0 de 200 |

Los tiempos medios fueron 2.0, 0.9 y 0.2 ms para quickselect, 163.4, 109.6 y 41.9 ms para la mediana de las medianas y 10.7, 6.7 y 0.2 ms para el híbrido. No sirven para comparar los algoritmos entre sí: quickselect particiona con numpy y la mediana de las medianas es Python puro, así que el costo de cada comparación es muy distinto. Las comparaciones sí se comparan.

- **Al azar y ordenada.** Para quickselect da igual el orden de la entrada: el pivote es al azar, y el orden no cambia la distribución. La mediana de las medianas, en cambio, depende de la entrada: $9.9\,n$ al azar y $7.5\,n$ ordenada (en la ordenada los grupos ya están ordenados y la inserción hace 4 comparaciones por grupo). El híbrido paga unas $0.3$ a $0.4\,n$ más que quickselect en promedio, y su máximo ($10.9\,n$) queda lejos de la cota $25n$. Forzando el cambio con un presupuesto de $n$ en lugar de $4n$, el híbrido cambia en las 200 corridas y su máximo es $11.730\,n$.
- **Todas iguales.** Quickselect hace exactamente $n - 1$ comparaciones: el primer pivote tiene a todos en su bloque de iguales, y $k$ cae ahí. La mediana de las medianas hace $3.5\,n$ y termina en la primera partición. El híbrido no llega a cambiar.

**La hipótesis que hay que revisar es la de claves distintas.** El análisis del capítulo 8 (§4 y el teorema de la §9) supone que los elementos son distintos: habla del rango del pivote y de cuántos quedan de cada lado. Con claves repetidas hay que mirar dos cosas.

1. *Con el bloque de iguales, como en el código del libro, el argumento de la §9 sigue valiendo.* Ordenemos el arreglo actual y sea $i$ la posición del pivote en ese orden (con repetidos, cualquiera de sus copias). Hay a lo sumo $i$ menores y a lo sumo $m - 1 - i$ mayores, porque los iguales no cuentan en ningún lado. Si $i$ está en la mitad central de las posiciones, los dos lados tienen a lo sumo $\frac34 m$, así que un pivote es central con probabilidad al menos $\frac12$, igual que con claves distintas. Las repeticiones solo achican los lados.
2. *Sin el bloque de iguales, la hipótesis es necesaria.* La variante que parte en $< x$ y $\ge x$ (quitando una copia del pivote), con todas las claves iguales, saca **un** elemento por vuelta: la $j$-ésima vuelta cuesta $m - 1 - j$ y hacen falta $\lfloor (m-1)/2 \rfloor + 1$ vueltas, unas $\frac38 m^2$ comparaciones. Medido: $374\,750$, $1\,499\,500$ y $5\,999\,000$ comparaciones con $m = 1\,000$, $2\,000$ y $4\,000$, es decir $0.375\,m^2$, contra $m - 1$ del quickselect del libro. Es el mismo error plantado que la §6 encontró en quicksort. Aquí el híbrido salva el caso: con esa variante, corta en $4m$ y termina con la mediana de las medianas, en $33\,965$ comparaciones $= 8.49\,m$ para $m = 4\,000$.

**Conclusión.** Quickselect en la mediana de $10^5$ elementos hace $3.39\,n$ comparaciones en promedio, con una cola que cae mucho más rápido que lo que permite Markov (0.3 % por encima del doble de la media, contra el 50 % de Markov). El híbrido corta quickselect a las $4n$ comparaciones y sigue con la mediana de las medianas: su peor caso es menor que $25n$ y su esperanza a lo sumo $\mathbb E[Q] + 20n\Pr[Q \ge 4n] \le 24n$. Medido, cuesta $0.3$ a $0.4\,n$ más que quickselect en promedio y nunca pasa de $11\,n$. Con todas las claves iguales, la hipótesis del capítulo 8 que hay que revisar es la de claves distintas: con el bloque de iguales el análisis sigue valiendo y quickselect hace $n - 1$ comparaciones, y sin él cuesta $\frac38 n^2$.

## Código

`extra 09/generate.py` implementa el quickselect del capítulo 8 (y su variante de dos partes), la mediana de las medianas del capítulo 6 con su conteo y el híbrido. Comprueba en cada corrida que el resultado es el $k$-ésimo de la entrada ordenada. La salida está en `salida.txt`; los tiempos cambian en cada ejecución y los conteos no. Las mediciones respaldan la demostración de (b), pero no la sustituyen.

**`fig1_distribucion_y_markov.png` (a).** A la izquierda, el histograma de comparaciones$/n$ en las 10 000 corridas, con la media $3.389$ y el 4 del ejercicio 3 del capítulo 8. A la derecha, la fracción de corridas que pasan de $t$ veces la media, para $t$ de 1 a 2, contra la cota $1/t$ de Markov, en escala logarítmica.

**`fig2_tres_entradas.png` (c).** Comparaciones$/n$ (barra: media; raya: máximo) y tiempo medio de quickselect, la mediana de las medianas y el híbrido sobre las entradas al azar, ordenada y con todas las claves iguales.
