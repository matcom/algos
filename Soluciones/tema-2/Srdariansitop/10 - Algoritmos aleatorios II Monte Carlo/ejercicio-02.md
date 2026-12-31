# Pregunta 2: 

Calcula cuántas rondas independientes de Freivalds con $r \in \{0,1\}^n$ hacen falta para que el error sea menor que $10^{-9}$, y cuántos bits aleatorios gasta eso con $n = 1\,000$. Repite la cuenta con la versión del ejercicio 1 y $q = 2^{16}$: ¿cuántas rondas y cuántos bits? Comprueba con código cada desigualdad que decide un número de rondas, la de $k$ y la de $k - 1$.

---

## La cuenta que decide $k$

Por el teorema de la §5, si $AB \ne C$, $k$ rondas independientes dicen "sí" las $k$ veces con probabilidad a lo sumo $2^{-k}$. Con la versión del ejercicio 1, cada ronda dice "sí" con probabilidad a lo sumo $1/q$, y por la misma independencia entre rondas el error de $k$ rondas es a lo sumo $q^{-k}$. Se busca el menor $k$ con
$$q^{-k} < 10^{-9} \iff q^k > 10^9.$$
Ese $k$ es el necesario, y no solo suficiente: la matriz con una sola entrada no nula (ejercicio 1) pasa cada ronda con probabilidad **exactamente** $1/q$, así que con $k - 1$ rondas su error es $q^{-(k-1)} \ge 10^{-9}$.

**Bits aleatorios.** Sortear $r_j$ uniforme en $\{0, \dots, q - 1\}$ con $q = 2^b$ cuesta exactamente $b$ bits; una ronda sortea las $n$ coordenadas, $nb$ bits, y $k$ rondas, $knb$.

## Con $r \in \{0, 1\}^n$ ($q = 2$)

- $k = 30$: $2^{30} = 1\,073\,741\,824 > 10^9$, así que el error es a lo sumo $2^{-30} \approx 9.31 \cdot 10^{-10} < 10^{-9}$.
- $k - 1 = 29$ no alcanza: $2^{29} = 536\,870\,912 \le 10^9$, y $2^{-29} \approx 1.86 \cdot 10^{-9}$.
- Bits con $n = 1\,000$: $30 \cdot 1\,000 \cdot 1 = $ **30 000 bits**. Multiplicaciones: $3kn^2 = 9 \cdot 10^7$.

## Con $q = 2^{16}$

- $k = 2$: $2^{32} = 4\,294\,967\,296 > 10^9$, error a lo sumo $2^{-32} \approx 2.33 \cdot 10^{-10}$.
- $k - 1 = 1$ no alcanza: $2^{16} = 65\,536 \le 10^9$, y $2^{-16} \approx 1.53 \cdot 10^{-5}$.
- Bits con $n = 1\,000$: $2 \cdot 1\,000 \cdot 16 = $ **32 000 bits**. Multiplicaciones: $3kn^2 = 6 \cdot 10^6$, quince veces menos.

Las cuatro desigualdades ($2^{30} > 10^9$, $2^{29} \le 10^9$, $2^{32} > 10^9$, $2^{16} \le 10^9$) las comprueba el script con enteros exactos, y también en la forma de fracciones $q^{-k} < 10^{-9} \le q^{-(k-1)}$.

## Lo que muestra la comparación

**Los bits no bajan.** Con $q = 2^{16}$ se gastan **más** bits que con $q = 2$ (32 000 contra 30 000), aunque haya 15 veces menos rondas. La razón: con $q = 2^b$, la cota es $q^{-k} = 2^{-bk}$, y solo depende de $bk$, los bits por coordenada. Para bajar de $10^{-9}$ hace falta $bk > \log_2 10^9 \approx 29.9$, es decir $bk \ge 30$. Con $b = 1$ se usan exactamente 30; con $b = 16$, el $k$ entero más chico es 2 y se usan 32, porque $k$ se redondea hacia arriba. El script recorre $q = 2^b$ para $b = 1, \dots, 32$: el mínimo de 30 000 bits lo logran exactamente los $b$ que dividen a 30 ($b = 1, 2, 3, 5, 6, 10, 15, 30$), y el peor es $b = 29$, con 58 000.

**Lo que sí baja es el tiempo**, de 30 rondas a 2. El precio es aritmético: con $r_j < 2^{16}$, las entradas de $Br$, $A(Br)$ y $Cr$ son 16 bits más largas. Con las cuentas módulo un primo $p \ge 2^{16}$ del ejercicio 1, esos números quedan acotados, siempre que alguna entrada de $AB - C$ no sea múltiplo de $p$.

**Conclusión.** Para error menor que $10^{-9}$ hacen falta 30 rondas con $r \in \{0, 1\}^n$ (porque $2^{29} \le 10^9 < 2^{30}$), que con $n = 1\,000$ gastan 30 000 bits aleatorios. Con $q = 2^{16}$ bastan 2 rondas (porque $2^{16} \le 10^9 < 2^{32}$), que gastan 32 000 bits: quince veces menos tiempo, pero no menos azar. Ningún $q = 2^b$ baja de 30 bits por coordenada, porque la cota $2^{-bk}$ solo depende del total $bk$.

## Código

`extra 02/generate.py` calcula $k$ con fracciones exactas y comprueba cada desigualdad con enteros. La salida, con la tabla completa de $b = 1, \dots, 32$, está en `salida.txt`. Además simula 200 000 rondas de la peor matriz con $q = 2^{16}$: pasan 1, cuando se esperaban unas 3. Es un número demasiado chico para medir algo, y lo dejamos solo como control de que la ronda casi nunca pasa.

**`fig1_error_por_rondas.png` (las rondas).** La cota del error en función de $k$, $2^{-k}$ y $2^{-16k}$, en escala logarítmica, contra la línea de $10^{-9}$: la primera la cruza en $k = 30$ y la segunda en $k = 2$.

**`fig2_bits_segun_q.png` (los bits).** Para $q = 2^b$ con $b = 1, \dots, 32$, los bits aleatorios necesarios con $n = 1\,000$, con $k$ escrito sobre cada barra, contra el mínimo de $30n$. Las barras tocan el mínimo solo cuando $b$ divide a 30; $q = 2$ (azul) está en el mínimo y $q = 2^{16}$ (naranja), un poco por encima.
