# Pregunta 10: 

**[cambio de hipótesis] ★** El Teorema 1 supone un solo matroide. Supón ahora que $\mathcal I = \mathcal I_1 \cap \mathcal I_2$ es la intersección de dos matroides sobre el mismo $E$. Demuestra que, para todo $w \ge 0$, el goloso obtiene al menos la mitad del peso óptimo. ¿En qué paso de la demostración del Teorema 1 aparece el factor 2?

---

## Modelo

$M_1 = (E, \mathcal I_1)$ y $M_2 = (E, \mathcal I_2)$ son matroides, y $\mathcal I = \mathcal I_1 \cap \mathcal I_2$. Esta familia cumple (I1) y (I2), pero en general no (I3) (§10). El goloso de la §1 usa el oráculo "¿$S \cup \{e\} \in \mathcal I_1 \cap \mathcal I_2$?". Lo que devuelve es $G = \{g_1, \dots, g_k\}$, en el orden en que tomó sus elementos, que es de peso no creciente. $O$ es un independiente de $\mathcal I$ de peso máximo y $w \ge 0$.

**Notación.** Para cada $e \in E$, sea $S_e$ el conjunto del goloso en el momento en que examina $e$. Si $e \notin G$, el goloso lo rechazó, así que $S_e \cup \{e\} \notin \mathcal I_1$ o $S_e \cup \{e\} \notin \mathcal I_2$. Se reparte $O \setminus G$ según el **motivo** del rechazo:

$$O_1 = \{\, o \in O \setminus G : S_o \cup \{o\} \notin \mathcal I_1 \,\}, \qquad O_2 = (O \setminus G) \setminus O_1 .$$

Todo $o \in O_2$ cumple $S_o \cup \{o\} \notin \mathcal I_2$. Así, $O \setminus G = O_1 \cup O_2$, y cada elemento de $O_t$ fue rechazado **por culpa de $M_t$**.

## El goloso obtiene al menos la mitad

**Lema.** Sea $t \in \{1, 2\}$ y sea $X \in \mathcal I_t$ tal que todo $x \in X \setminus G$ cumple $S_x \cup \{x\} \notin \mathcal I_t$. Entonces $w(X) \le w(G)$.

*Demostración.* Es la demostración del Teorema 1, hecha dentro de $M_t$. Sean $x_1, \dots, x_m$ los elementos de $X$ de mayor a menor peso. Veamos que $m \le k$ y que $w(g_i) \ge w(x_i)$ para todo $i \le m$.

Supongamos que no, y sea $i \le m$ el primer índice donde falla: o bien $i = k + 1$, o bien $i \le k$ y $w(x_i) > w(g_i)$.

1. Sean $A = \{g_1, \dots, g_{i-1}\}$ y $B = \{x_1, \dots, x_i\}$. $A \subseteq G \in \mathcal I \subseteq \mathcal I_t$, y $B \subseteq X \in \mathcal I_t$. Por herencia en $M_t$, los dos están en $\mathcal I_t$, y $|A| < |B|$.
2. Por (I3) **en $M_t$**, que sí es un matroide, hay $e \in B \setminus A$ con $A \cup \{e\} \in \mathcal I_t$. Como $B$ está ordenado, $w(e) \ge w(x_i)$.
3. **$e$ no está en $G$.** Si $i = k + 1$, entonces $A = G$ y $e \notin A$. Si $i \le k$ y $e \in G$, entonces $e = g_j$ con $j \ge i$, porque $e \notin A$, y $w(g_i) \ge w(g_j) = w(e) \ge w(x_i) > w(g_i)$, que es imposible.
4. Entonces $e \in X \setminus G$, y por hipótesis $S_e \cup \{e\} \notin \mathcal I_t$.
5. **Pero $S_e \subseteq A$.** Si $i \le k$, $w(e) \ge w(x_i) > w(g_i)$, así que el goloso examinó $e$ antes que $g_i$, y en ese momento solo había tomado elementos de $A$. Si $i = k + 1$, $S_e \subseteq G = A$.
6. Por herencia en $M_t$, $S_e \cup \{e\} \subseteq A \cup \{e\} \in \mathcal I_t$ implica $S_e \cup \{e\} \in \mathcal I_t$. Esto contradice el paso 4.

Con $m \le k$, la desigualdad posición por posición y $w \ge 0$, se obtiene $w(X) = \sum_{i \le m} w(x_i) \le \sum_{i \le m} w(g_i) \le w(G)$. $\square$

**Teorema.** Para todo $w \ge 0$, $w(G) \ge \tfrac12\, w(O)$.

**Demostración.** Para $t = 1, 2$, sea $O'_t = (O \cap G) \cup O_t$.

- **$O'_t \in \mathcal I_t$:** es un subconjunto de $O \in \mathcal I_1 \cap \mathcal I_2$.
- **Cumple la hipótesis del lema:** sus elementos fuera de $G$ son los de $O_t$, que fueron rechazados por culpa de $M_t$.

Por el lema, $w(O'_1) \le w(G)$ y $w(O'_2) \le w(G)$. Como $O = (O \cap G) \cup O_1 \cup O_2 \subseteq O'_1 \cup O'_2$ y los pesos son no negativos,

$$w(O) \;\le\; w(O'_1) + w(O'_2) \;\le\; 2\, w(G). \qquad \blacksquare$$

(Los elementos de $O \cap G$ se cuentan dos veces, lo cual solo agranda el lado derecho.)

**La cota es justa.** El camino de tres aristas $a\text{–}b\text{–}c\text{–}d$ es bipartito, con lado izquierdo $\{a, c\}$ y derecho $\{b, d\}$, y sus emparejamientos son la intersección de dos matroides de partición (§10). Con $w(ab) = w(cd) = 1$ y $w(bc) = 1 + \delta$, el goloso toma $bc$ y se bloquea: la razón es $(1 + \delta)/2$. El script da 0,750, 0,550 y 0,505 para $\delta = 0{,}5$, $0{,}1$ y $0{,}01$, así que ninguna constante mayor que $1/2$ sirve. En el reparto del teorema:

- $cd \in O_1$: choca con $bc$ en $c$, del lado izquierdo;
- $ab \in O_2$: choca en $b$, del lado derecho;
- cada parte pesa $1 \le w(G)$, y juntas pesan $2 \le 2\,w(G)$.

## En qué paso aparece el factor 2

En la demostración del Teorema 1, el paso clave es el 6 de arriba: (I3) da un $e$ que se puede agregar a $A$, la herencia dice que también se podía agregar a $S_e$, y entonces **el oráculo habría dicho que sí**. Ahí se usa que el oráculo pregunta por **la misma familia** en la que se aplicó (I3).

Con $\mathcal I = \mathcal I_1 \cap \mathcal I_2$ ese paso se rompe por dos lados.

- **(I3) no vale en $\mathcal I$.** Solo se puede aplicar en cada $M_t$ por separado, y entonces da $A \cup \{e\} \in \mathcal I_t$, no $A \cup \{e\} \in \mathcal I$.
- **La herencia da solo media respuesta.** De ahí sale $S_e \cup \{e\} \in \mathcal I_t$, pero el oráculo pudo rechazar a $e$ **por culpa del otro matroide**. No hay contradicción.

La salida es pedir la contradicción solo para los elementos que el goloso rechazó por culpa de $M_t$. Eso obliga a repartir el óptimo en dos partes, $O'_1$ y $O'_2$, y a correr el argumento del Teorema 1 una vez en cada matroide. Cada pasada acota **una** parte por $w(G)$, y el factor 2 aparece al **sumar las dos cotas**, en la última desigualdad del teorema: $w(O) \le w(O'_1) + w(O'_2) \le 2\,w(G)$. Con un solo matroide no hay reparto ($O_2 = \emptyset$ y $O'_1 = O$), y la misma cuenta da $w(O) \le w(G)$, que es el Teorema 1. Con $k$ matroides habría $k$ partes y el factor sería $k$: es el resultado de Korte y Hausmann que cita la §10.

**Conclusión.** Cada elemento del óptimo que el goloso rechazó lo rechazó por culpa de uno de los dos matroides. Los rechazados por culpa de $M_t$, junto con lo que el óptimo comparte con $G$, forman un independiente de $M_t$, y dentro de $M_t$ la demostración del Teorema 1 funciona sin cambios y lo acota por $w(G)$. Sumando las dos partes, $w(O) \le 2\,w(G)$. El factor 2 es el precio de esa suma, y el camino de tres aristas muestra que no se puede mejorar.

## Código

`extra 10/generate.py` corre el goloso del capítulo y una versión que registra, para cada elemento, el conjunto $S_e$ en el momento en que lo examina. Con eso reparte el óptimo en $O_1$ y $O_2$. Recorre los $68 \times 68 = 4624$ pares de matroides sobre 4 elementos de la §6, con 3 funciones de peso al azar cada uno (enteros de 0 a 5, con empates), es decir, 13872 instancias. En todas comprueba con `assert`:

- que el goloso coincide con el del capítulo y que $2\,w(G) \ge w(O)$;
- que $O'_t \in \mathcal I_t$ y que cada elemento de $O_t$ fue rechazado por $M_t$;
- que $w(O'_t) \le w(G)$ para $t = 1, 2$.

En las 12525 instancias con óptimo positivo, el goloso falló en 124, y en 7 la razón fue exactamente $1/2$. La salida queda en `salida.txt`.

**`fig1_reparto.png` (La cota es justa).** El camino de tres aristas con pesos 1; 1,5; 1. El goloso toma la arista del medio, y el óptimo se reparte en $O_1 = \{cd\}$ (rechazada por el lado izquierdo) y $O_2 = \{ab\}$ (por el derecho). Cada parte pesa a lo sumo $w(G)$.

**`fig2_razones.png` (El goloso obtiene al menos la mitad).** El histograma, en escala logarítmica, de la razón goloso/óptimo en las 12525 instancias con óptimo positivo. El mínimo es exactamente $1/2$.

**`fig3_lema.png` (el lema).** Para cada instancia, el punto $(w(O'_1)/w(G),\ w(O'_2)/w(G))$. Todos quedan en el cuadrado $[0,1]^2$, como dice el lema. Respalda la demostración, pero no la sustituye.
