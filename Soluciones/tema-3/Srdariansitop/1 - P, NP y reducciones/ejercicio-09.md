# Pregunta 9: 

Supón que $P = NP$. Sea $L \in NP$ con verificador $V$ y cota $p$ para el certificado. Demuestra que hay un algoritmo polinomial que, dada $x \in L$, **encuentra** un certificado $c$ con $V(x, c) = \text{sí}$. Pista: define un problema de decisión sobre pares $(x, w)$, con $w$ un prefijo, y demuestra que está en NP. ¿Qué parte de tu argumento usa la hipótesis, y qué parte valdría sin ella?

---

**Notación.** $L \in$ NP con verificador $V$ polinomial y cota $p$ (un polinomio, que tomamos no decreciente): $x \in L$ si y solo si existe $c \in \{0,1\}^*$ con $|c| \le p(|x|)$ y $V(x, c) = $ sí. $w \sqsubseteq c$ significa que $w$ es prefijo de $c$, y $\varepsilon$ es la cadena vacía.

## El problema de los prefijos

$$\text{PREF}_V = \{(x, w) : \text{existe } c \text{ con } w \sqsubseteq c,\ |c| \le p(|x|),\ V(x, c) = \text{sí}\}.$$

**Lema 1.** $\text{PREF}_V \in$ NP.

*Demostración.* El certificado de $(x, w)$ es el mismo $c$. El verificador $V'((x, w), c)$ comprueba que $|c| \le p(|x|)$, que $w$ es prefijo de $c$ y que $V(x, c) = $ sí. Calcular $p(|x|)$, comparar el prefijo y correr $V$ es polinomial en $|x| + |c| \le |x| + p(|x|)$, y el certificado mide a lo sumo $p(|x|) \le p(|(x, w)|)$, polinomial en el tamaño de la entrada. Por definición, $(x, w) \in \text{PREF}_V$ si y solo si algún $c$ hace aceptar a $V'$. $\square$

Además, $x \in L \iff (x, \varepsilon) \in \text{PREF}_V$.

## La búsqueda

Por la hipótesis $P = NP$ y el Lema 1, $\text{PREF}_V$ tiene un decisor $D$ de tiempo polinomial.

```
busca(x):
    si no D(x, ε): devolver "x ∉ L"
    w ← ε
    repetir:
        si V(x, w) = sí: devolver w
        si D(x, w0): w ← w0
        si no:       w ← w1          (sin llamar a D)
```

**Lema 2 (invariante).** Al empezar cada vuelta, $(x, w) \in \text{PREF}_V$, y $|w| \le p(|x|)$.

*Demostración.* Al principio, $w = \varepsilon$ y $D(x, \varepsilon) = $ sí. Supongamos que vale al empezar una vuelta, y que $V(x, w) = $ no, porque si no el algoritmo devuelve $w$ y termina. Hay un $c$ con $w \sqsubseteq c$, $|c| \le p(|x|)$ y $V(x, c) = $ sí, y $c \ne w$ porque $V(x, w) = $ no. Entonces $c$ es más largo que $w$ y empieza por $w0$ o por $w1$.

- Si $D(x, w0) = $ sí, el nuevo $w = w0$ está en $\text{PREF}_V$.
- Si $D(x, w0) = $ no, ningún certificado aceptado extiende $w0$, así que $c$ extiende $w1$, y $w1 \in \text{PREF}_V$ sin necesidad de preguntarlo.

En los dos casos el nuevo $w$ es prefijo de un certificado de largo $\le p(|x|)$, así que $|w| \le p(|x|)$. $\square$

**Teorema.** Si $P = NP$, `busca` encuentra, para toda $x \in L$, un certificado $c$ con $V(x, c) = $ sí, en tiempo polinomial en $|x|$.

*Demostración.*

1. *Termina.* Cada vuelta alarga $w$ en un bit, y por el Lema 2, $|w| \le p(|x|)$. Así que hay a lo sumo $p(|x|) + 1$ vueltas.
2. *Lo que devuelve es correcto.* Solo devuelve un $w$ con $V(x, w) = $ sí.
3. *No se queda sin salida.* Al llegar a un $w$ con $|w| = p(|x|)$, el Lema 2 dice que hay un $c$ aceptado con $w \sqsubseteq c$ y $|c| \le p(|x|)$. Entonces $c = w$, y la comprobación $V(x, w)$ lo devuelve a más tardar en esa vuelta.
4. *Costo.* A lo sumo $1 + p(|x|)$ llamadas a $D$ y otras tantas a $V$, todas sobre entradas de tamaño $O(|x| + p(|x|))$. Cada una es polinomial, así que el total es polinomial. $\blacksquare$

## Qué usa la hipótesis y qué no

- **Sin la hipótesis.** El Lema 1 ($\text{PREF}_V \in$ NP) y el Lema 2, con la cuenta de llamadas, valen siempre. Juntos dicen: *con un oráculo para un problema de NP, encontrar un certificado cuesta $p(|x|) + 1$ preguntas y trabajo polinomial*. Es la misma autorreducibilidad del ejercicio 4, donde el oráculo de VERTEX-COVER daba la cobertura.
- **Con la hipótesis.** Lo único que usa $P = NP$ es que el oráculo $D$ se pueda **reemplazar** por un algoritmo polinomial. Sin la hipótesis, $D$ existe como verificador (de NP), pero no se sabe decidirlo rápido, y el algoritmo que queda es polinomial **relativo a un oráculo**.

Hay un detalle sutil: el teorema no da un algoritmo concreto. Dice que si $P = NP$ hay un $D$ polinomial, pero no cuál es. La búsqueda es tan eficiente como el $D$ que se tenga.

**Ejemplo.** Suma de subconjuntos con $a = (7, 3, 11, 5, 8, 2)$ y $T = 15$, y el certificado como vector característico de 6 bits. La búsqueda baja por el árbol de prefijos:

- $D$ acepta $0$, $00$ y $000$: hay una solución que no usa ni 7, ni 3, ni 11.
- Rechaza $0000$, así que sigue por $0001$.
- Rechaza $00010$, así que sigue por $00011$.
- Rechaza $000110$, así que sigue por $000111$, que $V$ acepta: $5 + 8 + 2 = 15$.

En total hace 7 llamadas a $D$, igual a la cota $p(|x|) + 1 = 6 + 1$. La búsqueda prefiere el bit 0, por eso no toma $7 + 8$ ni $7 + 3 + 5$, y devuelve la solución lexicográficamente menor.

**Comprobación.** Como la hipótesis no se puede ejecutar, $D$ se simula con fuerza bruta: prueba todas las extensiones de $w$. Se probaron 600 instancias al azar, de suma de subconjuntos y de clique, con certificados de $n \le 10$ bits:

- en las instancias "sí", la búsqueda siempre devuelve un certificado que $V$ acepta;
- en las instancias "no", nunca devuelve uno;
- ninguna corrida pasa de $n + 1$ llamadas a $D$.

Lo caro es $D$: con $n = 10$, la fuerza bruta llega a mirar 3 955 certificados en una sola corrida, mientras que la búsqueda hace a lo sumo 11 llamadas.

**Conclusión.** El problema de los prefijos está en NP, con el mismo certificado. Con un decisor para él, un certificado se construye bit a bit con a lo sumo $p(|x|) + 1$ preguntas, porque si $w$ se puede extender y $w0$ no, entonces $w1$ sí. Todo eso vale sin hipótesis. $P = NP$ solo se usa para que el decisor sea un algoritmo polinomial, y con eso, encontrar certificados es tan fácil como decidir si existen.

## Código

`extra 09/generate.py` implementa los verificadores de suma de subconjuntos y de clique, un decisor de prefijos por fuerza bruta (el papel que $P = NP$ haría polinomial) que cuenta llamadas, y la búsqueda bit a bit. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_arbol_de_prefijos.png` (el ejemplo).** El árbol de prefijos de 6 bits con el camino que sigue la búsqueda: en verde los prefijos que $D$ acepta, en rojo los que rechaza, y en naranja el certificado $000111$.

**`fig2_llamadas.png` (qué usa la hipótesis).** Por $n$: las llamadas a $D$, sobre la cota $n + 1$, y los certificados que mira el $D$ de fuerza bruta, que crecen como $2^n$, en escala logarítmica.
