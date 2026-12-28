# Ejercicio 9: decidir 3-SAT con la reducción y `independiente_max`

## Enunciado

Compón la reducción de 3-SAT a conjunto independiente del capítulo 18, §2 con `independiente_max` del capítulo 20, §10, y úsalo para decidir fórmulas al azar con $n$ de 3 a 6 variables y $m = 2n$ y $m = 4n$ cláusulas. Cuenta las llamadas a `rec` y compáralas con los $2^n$ casos de la fuerza bruta sobre la fórmula y con la cota $2\alpha^{3m}$ del teorema 7 del capítulo 20. Explica lo que ves con el tamaño de la instancia que produce la reducción. ¿Por qué el teorema 8 del capítulo 20 puede usar esta misma reducción para pasar la ETH, si como algoritmo es tan mala? (17, 18, 20)

## Respuesta corta

- La composición **decide bien**: en 320 fórmulas al azar coincide con la fuerza bruta.
- Las llamadas a `rec` quedan **muy por encima de $2^n$**: con $n = 6$ y $m = 24$ el promedio es 33 891 contra 64, unas 530 veces más. Y quedan **muy por debajo de la cota** $2\alpha^{3m}$, que ahí vale $2{,}4 \cdot 10^{10}$.
- La razón es el **tamaño de la instancia**: la reducción produce un grafo de $N = 3m$ vértices, y el costo de `independiente_max` depende de $N$, no de $n$. La cota crece como $(\alpha^{3c})^n$ con $m = cn$, es decir $6{,}9^n$ para $m = 2n$ y $47{,}8^n$ para $m = 4n$. Lo medido crece como $2{,}4^n$ y $4{,}9^n$ aproximadamente (media geométrica de los cocientes medidos).
- El teorema 8 puede usar la reducción porque **no usa `independiente_max`**: supone un algoritmo hipotético $2^{o(N)}$, y de la reducción solo necesita que sea polinomial y que el grafo tenga $N = O(n)$ vértices, cosa que garantiza el lema de esparcimiento al dejar $m \le cn$.

## La composición

La reducción del capítulo 18, §2 pone un triángulo por cláusula y une las apariciones de literales opuestos de cláusulas distintas. El grafo tiene $N = 3m$ vértices, y $\varphi$ es satisfacible si y solo si tiene un independiente de tamaño $m$ (teorema 1 del capítulo 18). `independiente_max` devuelve el tamaño del independiente máximo, y con eso:

```python
def decide(phi):
    V, E, k = a_independiente(phi)                 # k = m
    tam, llamadas = independiente_max(len(V), E)   # llamadas a rec
    return tam >= k, llamadas
```

El código completo está en [`codigo/ej09_composicion.py`](codigo/ej09_composicion.py) (con las dos funciones copiadas de los capítulos). Cada fórmula al azar tiene $m$ cláusulas de tres variables distintas con signos al azar. Para cada $(n, m)$ se miden 40 fórmulas, y en todas el resultado se compara con la fuerza bruta sobre las $2^n$ asignaciones.

## Lo medido

```
alfa = 1.380278   alfa^3 = 2.6297   (alfa^3)^2 = 6.915   (alfa^3)^4 = 47.82

   n    m   N=3m  aristas   sat   llamadas: promedio   máximo     C(N)   2*a^N   |   2^n   2^N
   3    6    18       41  1.00                   38       61      361     661   |     8    262144
   3   12    36      135  0.93                  289      431   119727  218686   |     8 68719476736
   4    8    24       54  1.00                   75      169     2503    4573   |    16  16777216
   4   16    48      183  0.88                 1424     2475  5725233 10457278   |    16 281474976710656
   5   10    30       72  1.00                  234      427    17313   31624   |    32 1073741824
   5   20    60      233  0.88                 7801    16023 273772865 500052744   |    32 1152921504606846976
   6   12    36       86  1.00                  533     1111   119727  218686   |    64 68719476736
   6   24    72      278  0.88                33891    56631 13091444419 23911839038   |    64 4722366482869645213696

  base por variable de la cota 2 a^(3m) cuando m = c n:  a^(3c)
    m = 2n: 6.92   (contra 2 de la fuerza bruta)
    m = 4n: 47.82   (contra 2 de la fuerza bruta)

  crecimiento medido del promedio de llamadas de n a n+1 (m = c n):
    m = 2n: 2.0, 3.1, 2.3
    m = 4n: 4.9, 5.5, 4.3
```

Columnas: `N = 3m` es el número de vértices del grafo; `llamadas` son las de `rec` (promedio y máximo de 40 fórmulas); `C(N)` es la recurrencia del teorema 7, $C(N) = 1 + C(N-1) + C(N-4)$, que acota las llamadas sobre **cualquier** grafo de $N$ vértices; `2·a^N` es la cota cerrada $2\alpha^{3m}$; $2^n$ son los casos de la fuerza bruta sobre la fórmula y $2^N$ los de la fuerza bruta sobre el grafo.

![Gráfico con escala logarítmica vertical. Llamadas a rec en función de n de 3 a 6. La línea gris discontinua es 2 a la n. Las líneas azul y roja continuas son lo medido con m igual a 2n y a 4n, y las punteadas de arriba son la cota 2 alfa a la 3m para cada caso. Lo medido queda entre 2 a la n y la cota.](codigo/figuras/ej09_llamadas.svg)

Las comprobaciones con `assert` dicen que **la composición decide 3-SAT**, y que en cada fórmula las llamadas no superan $C(N) < 2\alpha^N$, como pide el teorema 7. Hay tres cosas que salen de la tabla.

1. **Lo medido está muy por encima de $2^n$.** Con $n = 6$: 533 contra 64 con $m = 2n$, y 33 891 contra 64 con $m = 4n$. La fuerza bruta sobre la fórmula no depende de $m$ en el número de casos ($2^n$ asignaciones, cada una se comprueba en $O(m)$). La composición sí depende.
2. **Lo medido está muy por debajo de la cota.** El peor caso del teorema 7 supone que cada nodo del árbol tiene un vértice de grado $\ge 3$ con exactamente grado 3, y que los dos hijos no se simplifican. Cada vértice del grafo de la reducción tiene grado al menos 2 (por su triángulo), y en cuanto la ramificación quita los vértices de grado alto, lo que queda son caminos y ciclos, que el lema 5 resuelve de golpe. Con $m = 2n$ lo medido es el 10 % de $C(N)$ con $n = 3$ y el 0,4 % con $n = 6$.
3. **El crecimiento por variable queda entre las dos.** El promedio de llamadas se multiplica por 2,0 a 3,1 al pasar de $n$ a $n+1$ con $m = 2n$, y por 4,3 a 5,5 con $m = 4n$. La fuerza bruta se duplica. La cota se multiplica por $\alpha^{3c}$: $6{,}92$ con $m = 2n$ y $47{,}8$ con $m = 4n$.

## Por qué: el tamaño de la instancia

`independiente_max` es un algoritmo para grafos. Su costo es una función de $N$, el número de vértices, y vale $O(\alpha^N)$. Lo que la reducción le da no es una instancia de tamaño $n$, sino de tamaño $N = 3m$:

- Con $m = 2n$, $N = 6n$: seis vértices por variable. La cota queda $\alpha^{6n} = (\alpha^6)^n \approx 6{,}9^n$.
- Con $m = 4n$, $N = 12n$: doce vértices por variable, y la cota es $\alpha^{12n} \approx 47{,}8^n$.

Es decir, el exponente de la cota es **$3c \log_2 \alpha \approx 1{,}39\,c$ bits por variable** si $m = cn$, y la fuerza bruta paga 1 bit por variable. Aunque $\alpha < 2$, el grafo tiene $3c$ vértices por variable, y $\alpha^{3c} > 2$ ya con $c = 1$ ($\alpha^3 \approx 2{,}63$). Más cláusulas por variable significa más vértices por variable.

El gráfico lo muestra: las dos cotas son rectas en escala logarítmica con pendientes distintas, la de $m = 4n$ casi el doble de empinada, y lo medido sigue la misma tendencia más abajo. La densidad $m/n$ pesa más que $n$.

Además, la fuerza bruta sobre la fórmula comprueba cada asignación en $O(m)$ y hace $2^n$ comprobaciones, así que comparar el **número de llamadas** con el de asignaciones favorece a la composición: una llamada a `rec` cuesta $O(N + |E|)$ y una asignación $O(m)$, y la llamada es más cara. Lo que importa es el exponente por variable, y ese es peor para la composición: $\approx 2{,}4$ y $\approx 4{,}9$ contra 2.

## Por qué el teorema 8 puede usar la reducción

El teorema 8 del capítulo 20 dice: si la ETH es cierta, conjunto independiente no se resuelve en tiempo $2^{o(N)}$. Su demostración es por contradicción, y **no corre `independiente_max`**. Supone un algoritmo $A$, hipotético, que resuelve conjunto independiente en $2^{g(N)}$ con $g(N)/N \to 0$, y lo usa como caja negra para resolver 3-SAT. De la reducción solo necesita dos propiedades:

1. **Es polinomial** en el tamaño de la fórmula: $O(m^2)$ para armar el grafo. Entra en el $\mathrm{poly}(n)$ del tiempo total.
2. **El grafo mide $O(n)$**, y eso **no** lo da la reducción sola: da $N = 3m$, y una fórmula de 3-SAT puede tener $m$ del orden de $n^3$ cláusulas. Si $m$ fuera superlineal en $n$, $2^{o(N)}$ no sería $2^{o(n)}$. Lo da el **lema de esparcimiento**: parte la fórmula en $t \le 2^{\varepsilon n}$ fórmulas con a lo sumo $cn$ cláusulas cada una. Entonces $N_i \le 3cn$, y $g(N_i) \le \varepsilon n$ para $n$ grande.

Así, el total es $\mathrm{poly}(n) \cdot 2^{\varepsilon n} \cdot 2^{\varepsilon n}$, que da $s_3 = 0$ y contradice la ETH.

**Que `independiente_max` sea mala como algoritmo para 3-SAT no estorba**, por tres razones:

- El teorema 8 es una cota inferior condicional: dice qué **no** puede existir. Lo que hace falta es que la reducción preserve la respuesta y el tamaño en forma lineal, y lo hace. La calidad de un algoritmo concreto no entra.
- `independiente_max` es un algoritmo exponencial en $N$: es compatible con el teorema, que solo excluye $2^{o(N)}$. Que la composición dé $(\alpha^{3c})^n$, peor que $2^n$, no contradice nada: la ETH solo dice que no hay algoritmo $2^{o(n)}$.
- La reducción cambia el parámetro de $n$ a $N = 3m$. El teorema 8 gasta ese factor $3c$ en una **constante** que se absorbe en el $o(\cdot)$: $2^{o(N)}$ con $N \le 3cn$ es $2^{o(n)}$ para cualquier constante $c$. El experimento muestra lo que pasa cuando el algoritmo usado **no** es subexponencial: el factor $3c$ pasa al exponente, y es lo que empeora la base.

## Casos de prueba

[`codigo/ej09_composicion.py`](codigo/ej09_composicion.py) comprueba con `assert`, en las 320 fórmulas (4 valores de $n$, 2 de $m$, 40 cada uno):

1. que `decide` coincide con la fuerza bruta sobre las $2^n$ asignaciones;
2. que las llamadas medidas son a lo sumo $C(N)$, y que $C(N) < 2\alpha^N$ (teorema 7).

Para reproducir los resultados y la figura:

```bash
python3 codigo/ej09_composicion.py
python3 codigo/ej09_figuras.py
```

## Conclusión

La composición decide 3-SAT, pero cuenta mucho más que la fuerza bruta: con $n = 6$ y $m = 24$ hace unas 34 000 llamadas contra 64 asignaciones. Se queda muy por debajo de su cota $2\alpha^{3m}$, porque el grafo de la reducción se resuelve en buena parte por caminos y ciclos. Lo que domina es el tamaño de la instancia: tres vértices por cláusula, y con $m = cn$ la base por variable es $\alpha^{3c}$, que crece con la densidad. El teorema 8 no sufre por eso: usa la reducción como paso polinomial que lleva $n$ variables a $O(n)$ vértices gracias al lema de esparcimiento, y el algoritmo que corre al otro lado es el hipotético $2^{o(N)}$.
