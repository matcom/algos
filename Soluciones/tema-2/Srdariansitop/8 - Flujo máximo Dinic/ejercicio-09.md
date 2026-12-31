# Pregunta 9: 

**[cambio de hipótesis]** Las capacidades son reales. ¿Qué demostraciones del capítulo usan que son enteras? ¿Termina Dinic, y con qué cota? ¿Por qué el argumento de la §4 no basta para Ford-Fulkerson con caminos arbitrarios?

---

## Convenciones

Las capacidades son ahora números reales $c(u, v) \ge 0$, y suponemos aritmética real exacta: sumar, restar y comparar cuestan $O(1)$ y no redondean. (Con números de punto flotante aparece además el problema del redondeo, que es otro asunto; ver el final.) Todo lo demás es como en el capítulo: la misma red residual, los mismos algoritmos.

## ¿Qué demostraciones del capítulo usan que son enteras?

Recorremos el capítulo resultado por resultado.

| Resultado | ¿Usa enteros? | Por qué |
|---|---|---|
| §4, **Termina** (Ford-Fulkerson hace a lo sumo $C_s$ aumentos) | **sí** | Cada aumento sube el valor en al menos 1 porque las residuales son enteras. |
| §4, **integralidad** (hay un flujo máximo entero) | **sí** | Es la misma inducción: residuales enteras antes y después de cada aumento. Con capacidades reales no tiene sentido. |
| §5, Lemas 1 y 2 (flujo a través de un corte, $\lvert f\rvert \le c(S, T)$) | no | Solo suman y usan $0 \le f \le c$. |
| §6, Max-Flow Min-Cut | no | Las tres implicaciones usan capacidad positiva de un camino, alcanzables y el Lema 1. |
| §9, Lema 3 y corolario (la distancia sube, $\le V - 1$ fases) | no | Es un argumento sobre qué aristas tienen capacidad positiva y sus niveles. |
| §11, Lema 4 ($O(VE)$ por fase) | no | Cada aumento satura la arista que dio el mínimo: $x - x = 0$ es exacto para cualquier real. |
| §11, Teorema $O(V^2E)$ y la cota $O(VE^2)$ de Edmonds-Karp | no | Combinan el Lema 3 y el Lema 4. |
| §12, emparejamiento como flujo | **sí** | Necesita un flujo máximo entero para leer un emparejamiento (integralidad de la §4). |
| §12, Lema 5 (la residual de un flujo **entero** es unitaria) y la descomposición en caminos | **sí** | Parten de un flujo entero; con capacidades 1 Dinic lo produce, por la integralidad. |
| §12, Teorema ($2\sqrt V + 1$ fases) | **sí** | Usa el Lema 5, el Lema 6 aplicado a un flujo entero y la descomposición. Las redes unitarias tienen capacidades enteras, así que aquí la hipótesis se cumple sola. |

Hay un uso escondido más: el Teorema de la §6 dice cuándo un flujo es máximo, pero no que **exista** un flujo máximo. Con capacidades enteras, Ford-Fulkerson termina y lo construye. Con capacidades reales, la existencia la da Dinic, como se ve a continuación.

## ¿Termina Dinic, y con qué cota?

**Teorema.** Con capacidades reales y aritmética exacta, Dinic termina con un flujo máximo después de a lo sumo $V - 1$ fases y $O(V^2 E)$ operaciones.

*Demostración.*

1. *Fases.* El Lema 3 y su corolario no usan enteros: la distancia de $s$ a $t$ sube en al menos 1 por fase y no pasa de $V - 1$ mientras $t$ es alcanzable. Hay a lo sumo $V - 1$ fases.
2. *Cada fase termina en $O(VE)$ pasos.* En el Lema 4, cada llamada desde $s$ que llega a $t$ manda $y = \min$ de las capacidades del camino, y la arista que da ese mínimo queda con capacidad residual exactamente $0$. Esa arista no recupera capacidad en la fase. Así que hay a lo sumo $E$ aumentos por fase, cada uno de a lo sumo $V - 1$ pasos, y los pasos que no llegan a $t$ avanzan un puntero, a lo sumo $2E$ veces. Nada de esto depende de que las capacidades sean enteras: depende solo de que el mínimo se reste exactamente.
3. *Correcto.* Termina cuando $t$ no es alcanzable en la residual, y por el Teorema de la §6, (2) $\Rightarrow$ (1), el flujo es máximo. $\blacksquare$

Edmonds-Karp también termina, con $O(VE)$ aumentos: el argumento de la §11 (y el del ejercicio 4) usa distancias y aristas que se saturan, nunca el tamaño de los aumentos.

Lo que se pierde es la integralidad: el flujo máximo puede no ser entero, porque las capacidades no lo son. El script lo comprueba con 289 redes al azar de 3 a 7 vértices con capacidades de la forma $a + b\sqrt5$, calculadas exactamente: Dinic termina en todas, la distancia sube en cada fase, hay a lo sumo $V - 1$ fases y a lo sumo $E$ aumentos por fase, y el valor coincide con el corte mínimo por fuerza bruta.

## ¿Por qué el argumento de la §4 no basta para Ford-Fulkerson con caminos arbitrarios?

El argumento de la §4 tiene dos partes: el valor del flujo está **acotado** por $C_s$, y cada aumento lo sube en **al menos 1**. La segunda es la que necesita enteros. Con capacidades reales, el valor sigue acotado y sigue subiendo, pero una sucesión creciente y acotada puede tener infinitos términos: basta que los aumentos tiendan a 0 y sumen una serie convergente. Peor todavía, el límite puede no ser el flujo máximo. Esto pasa de verdad.

Si las capacidades son **racionales**, el argumento se arregla: con un denominador común $q$, todas las residuales son múltiplos de $1/q$, cada aumento sube al menos $1/q$, y hay a lo sumo $q\,C_s$ aumentos (o, lo que es lo mismo, se multiplica todo por $q$). El problema es solo con irracionales, donde no hay ningún $\delta > 0$ que acote los aumentos por abajo.

**La red.** Sea $r = (\sqrt5 - 1)/2 \approx 0.618$, que cumple $r^2 = 1 - r$, o sea $r^k - r^{k+1} = r^{k+2}$ y $1 + r = 1/r$. La red tiene los vértices $s, v_1, v_2, v_3, v_4, t$, tres aristas especiales
$$e_1 = v_2 \to v_1 \ (1), \qquad e_2 = v_2 \to v_3 \ (1), \qquad e_3 = v_4 \to v_3 \ (r),$$
y seis aristas de capacidad $M = 3$: $s \to v_1$, $s \to v_2$, $s \to v_4$, $v_1 \to t$, $v_3 \to t$ y $v_4 \to t$ (es el ejemplo de Uri Zwick de 1995; el script prueba las 8 orientaciones de las especiales y las asignaciones de $1, 1, r$, y esta es la única con la que funciona la sucesión de abajo). Los caminos son

$$p_0 = s\,v_2\,v_3\,t, \quad p_1 = s\,v_4\,v_3\,v_2\,v_1\,t, \quad p_2 = s\,v_2\,v_3\,v_4\,t, \quad p_3 = s\,v_1\,v_2\,v_3\,t,$$

donde $p_1$ recorre $e_2$ al revés, $p_2$ recorre $e_3$ al revés y $p_3$ recorre $e_1$ al revés. Ford-Fulkerson aumenta por $p_0$ y después repite la ronda $p_1, p_2, p_1, p_3$.

**Lema (invariante).** Para $n = 0, 2, 4, \dots$: si antes de una ronda las capacidades residuales hacia adelante de $(e_1, e_2, e_3)$ son $(r^n, 0, r^{n+1})$, entonces los cuatro caminos de la ronda están en la residual, mandan $r^{n+1}, r^{n+1}, r^{n+2}, r^{n+2}$, y después las residuales son $(r^{n+2}, 0, r^{n+3})$.

*Demostración.* Mientras no se diga otra cosa, las aristas de capacidad $M$ tienen residual mayor que 1 (se demuestra en el paso 5), así que nunca dan el mínimo, porque todo lo que se manda en una ronda es a lo sumo $r < 1$. La residual de la inversa de una especial es su flujo, que es su capacidad menos su residual hacia adelante.

1. *$p_1$.* Usa $e_3$ hacia adelante (residual $r^{n+1}$), la inversa de $e_2$ (residual $= $ flujo de $e_2 = 1$) y $e_1$ hacia adelante (residual $r^n$). Manda $\min(r^{n+1}, 1, r^n) = r^{n+1}$. Quedan: $e_1$ con $r^n - r^{n+1} = r^{n+2}$; $e_2$ con flujo $1 - r^{n+1}$, o sea residual $r^{n+1}$; $e_3$ con 0.
2. *$p_2$.* Usa $e_2$ hacia adelante (residual $r^{n+1}$) y la inversa de $e_3$ (residual $= $ flujo de $e_3 = r$). Manda $\min(r^{n+1}, r) = r^{n+1}$. Quedan $e_2$ con 0 y $e_3$ con flujo $r - r^{n+1}$, o sea residual $r^{n+1}$. Ahora son $(r^{n+2}, 0, r^{n+1})$.
3. *$p_1$ otra vez.* Manda $\min(r^{n+1}, 1, r^{n+2}) = r^{n+2}$. Quedan $e_1$ con 0, $e_2$ con residual $r^{n+2}$ y $e_3$ con $r^{n+1} - r^{n+2} = r^{n+3}$.
4. *$p_3$.* Usa la inversa de $e_1$ (residual $= $ flujo de $e_1 = 1$) y $e_2$ hacia adelante (residual $r^{n+2}$). Manda $r^{n+2}$. Quedan $e_1$ con residual $r^{n+2}$, $e_2$ con 0, y $e_3$ con $r^{n+3}$: $(r^{n+2}, 0, r^{n+3})$.
5. *Las aristas de capacidad $M$.* Sumando lo que pasa por cada una en todos los aumentos hasta cualquier momento: $s \to v_2$ lleva lo de $p_0$ y $p_2$, $1 + r + r^3 + r^5 + \dots < 1 + r/(1 - r^2) = 1 + r/r = 2$; $s \to v_4$ y $v_1 \to t$ llevan lo de $p_1$, $r + r^2 + r^3 + \dots < r/(1-r) = r/r^2 = 1/r = 1 + r < 2$; $v_3 \to t$ lleva lo de $p_0$ y $p_3$, $1 + r^2 + r^4 + \dots < 1 + r^2/(1-r^2) = 1 + r < 2$; $s \to v_1$ lleva lo de $p_3$, menos que $r$; $v_4 \to t$ lleva lo de $p_2$, menos que 1. Todas llevan menos de 2 y tienen residual mayor que $M - 2 = 1$. $\square$

Después de $p_0$, que manda $\min(M, 1, M) = 1$ y deja $e_2$ llena, las residuales son $(1, 0, r) = (r^0, 0, r^1)$, el caso $n = 0$. Por el lema y una inducción, **ninguna ronda termina el algoritmo**: siempre queda un camino de aumento, y Ford-Fulkerson con esta elección **no termina nunca**. La ronda que empieza con $n$ manda $2r^{n+1} + 2r^{n+2} = 2r^{n+1}(1 + r) = 2r^n$, así que después de $k$ rondas el valor es

$$1 + 2\sum_{j=0}^{k-1} r^{2j} \ \longrightarrow\ 1 + \frac{2}{1 - r^2} = 1 + \frac{2}{r} = 3 + 2r \approx 4.236,$$

mientras que el flujo máximo vale $2M + 1 = 7$: el flujo $s\,v_1\,t$ con $M$, $s\,v_4\,t$ con $M$ y $s\,v_2\,v_3\,t$ con 1 vale 7, y el corte $S = \{s, v_1, v_2\}$ tiene capacidad $c(s, v_4) + c(v_1, t) + c(v_2, v_3) = 3 + 3 + 1 = 7$. **El límite ni siquiera es el máximo.**

El script hace $1 + 4 \cdot 40 = 161$ aumentos con aritmética exacta en $\mathbb{Q}(\sqrt5)$ y comprueba con `assert`, antes de cada ronda, el invariante y que las aristas de capacidad $M$ tienen residual mayor que 1, y después de cada aumento, que se mandó lo que dice el lema. Los primeros nueve aumentos mandan $1, r, r, r^2, r^2, r^3, r^3, r^4, r^4$ ($\approx 1, 0.618, 0.618, 0.382, 0.382, 0.236, 0.236, 0.146, 0.146$) y el valor pasa por $1, 1.618, 2.236, 2.618, 3, 3.236, 3.472, 3.618, 3.764$. Tras los 161, el valor es $4.236067977500$ y le falta exactamente $2r^{79} \approx 6.2 \cdot 10^{-17}$ para $3 + 2r$. El `dinic` del capítulo, sobre la misma red y con la misma aritmética exacta, termina en **dos fases** (distancias 2 y 3) con el valor 7.

**Sobre el punto flotante.** El código del capítulo pregunta `cap[e] > 0`. Con números de punto flotante, una resta que debería dar 0 puede dejar un residuo de $10^{-16}$, y el algoritmo creería que la arista sigue en la residual. Los argumentos de arriba suponen restas exactas; en la práctica se usan enteros, fracciones o una tolerancia. El script usa números exactos de la forma $a + b\sqrt5$, con los que el código del capítulo corre sin cambios de fondo (solo se ajustan el 0 inicial y el `INF`, para que sean de ese tipo).

**Conclusión.** De las demostraciones del capítulo, solo la terminación y la integralidad de Ford-Fulkerson (§4) y lo que se apoya en flujos enteros (el emparejamiento y la §12) usan que las capacidades son enteras. Las cotas de Dinic y de Edmonds-Karp vienen de distancias y de aristas saturadas, y valen igual con capacidades reales: Dinic termina en a lo sumo $V - 1$ fases y $O(V^2 E)$ operaciones. El argumento de la §4 necesita que cada aumento suba al menos una cantidad fija, y con capacidades irracionales eso falla: en la red de Zwick, Ford-Fulkerson con caminos mal elegidos aumenta para siempre y converge a $3 + 2r$, lejos del máximo 7.

## Código

`extra 09/generate.py` implementa números exactos $a + b\sqrt5$ (con un orden exacto que compara $a^2$ con $5b^2$), Ford-Fulkerson con la sucesión de caminos elegida y el `dinic` del capítulo. La salida está en `salida.txt`.

**`fig1_red_y_caminos.png` (la red y los caminos).** La red de Zwick, con las tres aristas especiales en rojo y las de capacidad $M$ en gris, y los cuatro caminos $p_0, \dots, p_3$ en verde. Donde un camino usa una inversa, lo dice "inv.".

**`fig2_valor_no_converge_al_maximo.png` (no termina y no llega al máximo).** El valor del flujo después de cada uno de los 161 aumentos: sube cada vez menos y se pega a $3 + 2r \approx 4.236$ (morado), muy por debajo del flujo máximo 7 que encuentra Dinic (azul).

**`fig3_residuos_geometricos.png` (los aumentos tienden a 0).** En escala logarítmica, lo que manda cada aumento y las residuales de $v_2 \to v_1$ y $v_4 \to v_3$: bajan en línea recta, como $r^n$. Es lo que rompe el argumento de la §4: no hay un mínimo positivo para los aumentos.

**`fig4_dinic_con_reales.png` (Dinic sí termina).** Para las 289 redes con capacidades $a + b\sqrt5$, las fases de Dinic contra la cota $V - 1$ y el máximo de aumentos en una fase contra la cota $E$. Respalda la demostración, pero no la sustituye.
