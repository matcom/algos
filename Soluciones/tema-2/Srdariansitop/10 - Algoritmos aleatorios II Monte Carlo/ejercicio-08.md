# Pregunta 8: 

Alicia tiene un archivo de $n$ bits, que lee como un entero $x < 2^n$, y Beto otro, $y$, en otra ciudad. Quieren saber si $x = y$ sin enviar el archivo. Alicia elige un primo $p$ uniforme entre los primos menores o iguales que $T$ y le envía a Beto $p$ y $x \bmod p$; Beto responde "iguales" si $y \bmod p$ coincide. (a) ¿De qué lado es el error? (b) Demuestra que si $x \ne y$, a lo sumo $n$ primos dividen a $x - y$, y acota el error en función de $n$ y del número $\pi(T)$ de primos menores o iguales que $T$. (c) Con una criba, comprueba que $\pi(T) \ge T / \ln T$ para todo $T$ entre 17 y $2 \cdot 10^7$, y úsalo para elegir $T$ de modo que el error sea a lo sumo $1/n$ con $n = 1\,000$. (d) Suponiendo que esa desigualdad vale para todo $T \ge 17$, ¿cuántos bits viajan, en función de $n$?

---

## (a) De qué lado es el error

Si $x = y$, entonces $x \bmod p = y \bmod p$ para todo $p$, y Beto responde "iguales" siempre. Si Beto responde "distintos", los restos difieren, y eso demuestra que $x \ne y$. El único error posible es responder **"iguales" cuando $x \ne y$**, y pasa exactamente cuando $p \mid x - y$.

## (b) A lo sumo $n$ primos dividen a $x - y$

**Lema.** Si $0 < |x - y| < 2^n$, a lo sumo $n - 1$ primos distintos dividen a $x - y$.

*Demostración.* Si $q_1 < \dots < q_k$ son primos distintos que dividen a $x - y$, su producto también lo divide (son coprimos dos a dos), así que $2^k \le q_1 \cdots q_k \le |x - y| < 2^n$. Entonces $k < n$. $\square$

**Teorema.** Si $x \ne y$, el protocolo responde "iguales" con probabilidad a lo sumo $n/\pi(T)$.

*Demostración.* $p$ es uniforme entre los $\pi(T)$ primos $\le T$, y el protocolo se equivoca solo si $p$ es uno de los primos que dividen a $x - y$. Por el lema son a lo sumo $n - 1 \le n$, así que la probabilidad es a lo sumo $n/\pi(T)$. $\blacksquare$

## (c) La criba y la elección de $T$

**La desigualdad.** El script criba hasta $2 \cdot 10^7$ y calcula $\pi(T)$ para **todo** entero $T$ del tramo. En los $T$ de 17 a $2 \cdot 10^7$, $\pi(T) \ge T/\ln T$ siempre, con razón mínima $\pi(T)/(T/\ln T) = 1.068$ (en $T = 19\,904\,196$). Por debajo de 17 falla (en $T = 2, 3, 4, 5, 6, 9, 10$), y por eso el enunciado empieza en 17.

**Elegir $T$.** Por (b), basta que $n/\pi(T) \le 1/n$, es decir $\pi(T) \ge n^2 = 10^6$. Si $17 \le T \le 2 \cdot 10^7$, la criba garantiza $\pi(T) \ge T/\ln T$, así que basta con $T/\ln T \ge 10^6$. Como $T/\ln T$ es creciente para $T \ge 3$, una búsqueda binaria da el menor entero que la cumple:
$$T = 16\,626\,509, \qquad T/\ln T \approx 1\,000\,000.0 \quad (\text{con } T - 1 \text{ no alcanza}).$$
Está dentro del tramo comprobado, así que vale $\pi(T) \ge 10^6$; de hecho $\pi(16\,626\,509) = 1\,068\,792$, y el error es a lo sumo $1\,000/1\,068\,792 \approx 9.36 \cdot 10^{-4} \le 10^{-3}$. (Usando la criba directamente en vez de la desigualdad, alcanza $T = 15\,485\,863$, que es el primo número un millón.)

**Los bits.** Viajan $p$ y $x \bmod p$, los dos menores que $T < 2^{24}$: **48 bits**, contra los 1 000 del archivo.

**El peor caso.** El $x - y$ con más divisores primos es el producto de los primeros primos que cabe por debajo de $2^{1000}$: los primeros 129 (hasta el 727). Contra él, el error es $129/1\,068\,792 \approx 1.21 \cdot 10^{-4}$, ocho veces por debajo de la cota, porque el lema regala mucho (los primos no son todos 2). En 200 000 primos al azar $\le T$, 24 lo dividen ($1.20 \cdot 10^{-4}$).

## (d) Los bits en función de $n$

Suponiendo $\pi(T) \ge T/\ln T$ para todo $T \ge 17$, elegimos $T = \lceil 4n^2 \ln n \rceil$ para $n \ge 3$.

**Lema.** Para $n \ge 3$, $T = \lceil 4n^2 \ln n\rceil$ cumple $T \ge 17$ y $T/\ln T \ge n^2$.

*Demostración.* $T \ge 4 \cdot 9 \cdot \ln 3 > 39$. Además $T \le 4n^2 \ln n + 1 \le n^4$, porque $n^2 \ge 4\ln n + 1/n^2$ para $n \ge 3$ ($9 \ge 4.40 + 0.12$ en $n = 3$, y el lado izquierdo crece más rápido). Entonces $\ln T \le 4 \ln n$ y $T/\ln T \ge 4n^2 \ln n/(4 \ln n) = n^2$. $\square$

Entonces $\pi(T) \ge n^2$ y el error es a lo sumo $1/n$. Viajan $p$ y $x \bmod p$, cada uno con $\lceil \log_2 T \rceil$ bits:
Como $T \le 4n^2 \ln n + 1 \le 5n^2 \ln n$,
$$2\lceil \log_2 T \rceil \le 2\left(\log_2 5 + 2\log_2 n + \log_2 \ln n + 1\right) < 4\log_2 n + 2\log_2 \ln n + 7 = O(\log n).$$
Con $n = 1\,000$ son 50 bits (dos más que con el $T$ mínimo de (c)), con $n = 10^6$ son 92, y con $n = 10^9$ (un archivo de 125 MB), 134. El script comprueba además el lema con enteros para $n = 3, \dots, 10^6$.

**Conclusión.** El protocolo solo se equivoca diciendo "iguales" cuando $x \ne y$, y eso pasa cuando $p$ es uno de los a lo sumo $n - 1$ primos que dividen a $x - y$: error $\le n/\pi(T)$. La criba comprueba $\pi(T) \ge T/\ln T$ entre 17 y $2 \cdot 10^7$. Con $n = 1\,000$, $T = 16\,626\,509$ da error a lo sumo $9.4 \cdot 10^{-4} \le 1/n$ con 48 bits. En general, $T = \lceil 4n^2 \ln n \rceil$ da error $\le 1/n$ con $4\log_2 n + O(\log \log n)$ bits, en vez de $n$.

## Código

`extra 08/generate.py` hace la criba con numpy hasta $2 \cdot 10^7$ y todas las cuentas con enteros. La salida está en `salida.txt`.

**`fig1_pi_contra_T_lnT.png` (la criba).** La razón $\pi(T)/(T/\ln T)$ para todos los $T$ hasta 20 016, y para uno de cada 997 después, siempre por encima de la línea 1. La comprobación de verdad la hace el script, sobre **todos** los $T$.

**`fig2_error_segun_T.png` (el error).** Con $n = 1\,000$, la cota $n/\pi(T)$ y el error del peor caso (el producto de los primeros 129 primos) en función de $T$, contra $1/n$. La cota cruza $1/n$ cerca del $T$ elegido (naranja), y el peor caso queda ocho veces por debajo.

**`fig3_bits.png` (los bits).** Los bits que viajan con $T = \lceil 4n^2 \ln n\rceil$, para $n$ de 10 a $10^9$ en escala logarítmica, al lado de $4\log_2 n$: crecen como $\log n$.
