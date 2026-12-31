# Pregunta 6: 

**Demostración.** Demuestra que la heurística gap no cambia la respuesta: que subir a $V + 1$ a todos los vértices entre el hueco y $V$ mantiene el invariante, no baja ninguna altura, y por lo tanto deja en pie las demostraciones de las §4 a §8.

---

## La operación

El gap de la §11: si en algún momento no hay ningún vértice distinto de $s$ a cierta altura $k$, con $1 \le k < V$, todo vértice $w \ne s$ con $k < h(w) < V$ sube a $h(w) = V + 1$. Escribimos $h$ para las alturas antes y $h'$ para las de después. No se toca el preflujo, solo las alturas.

Dos observaciones antes de empezar:

- $t$ no sube nunca: está a altura $0 < k$. Y $s$ no sube por definición. Así que $h'(s) = V$ y $h'(t) = 0$.
- El hueco $k$ es al menos 1, porque $t$ ocupa la altura 0.

## El gap mantiene el invariante y no baja ninguna altura

**Lema.** Si antes del gap se cumple el invariante, $h(x) \le h(y) + 1$ para toda arista residual $(x, y)$, entonces:

1. ninguna altura baja: $h'(w) \ge h(w)$ para todo $w$;
2. se sigue cumpliendo el invariante: $h'(x) \le h'(y) + 1$ para toda arista residual $(x, y)$;
3. ninguna altura pasa de $2V - 1$ si no pasaba antes.

*Demostración.* Llamemos $U = \{w \ne s : k < h(w) < V\}$ a los vértices que suben.

1. *No baja nada.* Los que no están en $U$ no cambian. Los de $U$ tenían $h(w) < V < V + 1 = h'(w)$.
2. *El invariante.* El preflujo no cambia, así que las aristas residuales son las mismas. Tomemos una, $(x, y)$, y miremos los cuatro casos.
   - *Ni $x$ ni $y$ están en $U$.* No cambia nada.
   - *$y \in U$ y $x \notin U$.* Solo sube el extremo de la derecha: $h'(x) = h(x) \le h(y) + 1 < h'(y) + 1$.
   - *Los dos en $U$.* $h'(x) = V + 1 \le (V + 1) + 1 = h'(y) + 1$.
   - *$x \in U$ y $y \notin U$.* Es el caso interesante. Como $y \notin U$, o bien $y = s$, o bien $h(y) \le k$, o bien $h(y) \ge V$.
     - Si $h(y) \le k$, en realidad $h(y) < k$, porque nadie distinto de $s$ está a altura $k$ (y $y \ne s$ en este subcaso). Entonces $h(x) \le h(y) + 1 \le k$, contra $h(x) > k$. **Esta arista no puede existir**: es lo que la §11 llama "no se llega a $t$ sin pasar por la altura $k$".
     - Si $y = s$ o $h(y) \ge V$, entonces $h'(y) = h(y) \ge V$ y $h'(x) = V + 1 \le h'(y) + 1$.
   
   En los cuatro casos se cumple. Además $h'(s) = V$ y $h'(t) = 0$, por las observaciones de arriba.
3. *La cota.* Los que suben quedan en $V + 1 \le 2V - 1$, porque $V \ge 2$. Los demás no cambian. $\square$

El valor $V + 1$ no es el único que funciona: el caso 4 pide $h'(x) \le V + 1$ y el paso 1 pide $h'(x) > h(x)$, que vale con cualquier valor $\ge V$. El script prueba también la variante que sube a $V$, y da el mismo flujo en las mismas redes. Con $V + 1$, los que suben pueden empujar de inmediato hacia $s$ por las inversas de las aristas de $s$, porque $V + 1 = h(s) + 1$.

## Las demostraciones de las §4 a §8 siguen en pie

Repasamos qué usa cada una.

- **§4 (correctitud).** El lema del camino de vuelta no usa alturas. El teorema usa que, al terminar, no hay activos y el invariante vale con $h(s) = V$ y $h(t) = 0$, para concluir que no hay camino residual de $s$ a $t$. El lema mantiene las tres cosas. Si el algoritmo termina, el resultado es un flujo máximo.
- **§5 (el error con $h(s) = d(s, t)$).** Lo que señala es que la última línea de la §4 necesita $h(s) = V$. El gap no toca a $s$, así que $h(s) = V$ en todo momento, y en cualquier momento (no solo al final) el invariante impide un camino residual de $s$ a $t$.
- **§6 (las alturas no pasan de $2V - 1$).** La demostración dice que una altura solo cambia al reetiquetar un activo. Con el gap hay un segundo modo, pero por el punto 3 del lema deja la altura en $V + 1 \le 2V - 1$. En un reetiquetado posterior, el argumento de la §6 se aplica igual, porque solo usa el invariante y el camino de vuelta. El corolario cambia de redacción: cada vértice **sube** en total a lo sumo $2V - 1$, sea por reetiquetados o por gaps, porque las alturas no bajan y empiezan en 0. Los reetiquetados siguen siendo a lo sumo $(2V - 1)(V - 2)$, porque cada uno sube al menos 1.
- **§7 (saturantes, a lo sumo $2VE$).** Usa que entre dos saturantes sobre el mismo par $h(u) + h(v)$ crece al menos 2, que se apoya en el invariante (para empujar de vuelta hace falta $h(v) = h(u) + 1$) y en que las alturas no bajan; y que la suma no pasa de $4V - 3$. Las tres cosas valen.
- **§8 (no saturantes, el potencial $\Phi$).** Lo que sube $\Phi$ ya no viene solo de reetiquetados: un gap sube la altura de los activos que mueve. Pero la cuenta de la §8 lo cubre leyendo "reetiquetado" como "subida de altura": la suma de todas las subidas, por cualquier causa, es a lo sumo la suma de las alturas finales, $(2V - 1)(V - 2)$, porque las alturas no bajan. Los empujes se cuentan igual. Queda la misma cota, $4V^2(V + E)$.

El número de gaps también es finito: cada uno sube al menos un vértice, así que hay a lo sumo $(2V - 1)(V - 2)$. Por lo tanto el algoritmo con gap termina con un flujo máximo. **El gap no cambia la respuesta.** Lo que cambia es el costo propio de cada gap, que la §11 cuenta aparte.

## Qué pasa si se hace mal

El caso 4 del lema muestra que el gap tiene que subir a **todos** los vértices entre el hueco y $V$, no solo a los activos. El script prueba la variante que sube solo a los activos, y encuentra una red de 4 vértices donde rompe el invariante: $s \to v_2$ con capacidad 1 y $v_2 \to v_1$ con capacidad 1, sin aristas hacia $t$. El genérico manda la unidad de $v_2$ a $v_1$, $v_1$ sube a 2 y la devuelve, y $v_2$ sube a 3: las alturas son $(4, 2, 3, 0)$, con la altura 1 vacía. Subir solo a $v_2$, el único activo, lo deja en 5, mientras $v_1$, inactivo, se queda en 2. La arista residual $v_2 \to v_1$ baja ahora 3 escalones.

**Comprobación.** El script corre el genérico del capítulo con gap después de **cada** operación en que haya un hueco, que es lo más exigente: 3 000 redes al azar de 3 a 8 vértices, 554 gaps. En cada paso comprueba con `assert` el invariante, que ninguna altura baja y que ninguna pasa de $2V - 1$; al final, que el flujo coincide con el corte mínimo por fuerza bruta. También corre `mayor_etiqueta(gap=True)` del capítulo sobre 1 000 redes contra el mismo oráculo. Todo coincide. Sin contar los gaps, el genérico con gap hizo 13 302 operaciones contra 22 176 sin gap: menos en 529 redes, más en ninguna, y las mismas en las 2 471 donde no hubo hueco o no ahorró nada.

**Conclusión.** Subir a $V + 1$ a todo vértice entre el hueco y $V$ no baja ninguna altura. Mantiene el invariante porque la única arista que podría romperlo, de un vértice que sube a uno que se queda debajo del hueco, bajaría al menos dos escalones y no existe. Las §4 a §8 solo usan el invariante, que las alturas no bajan y que no pasan de $2V - 1$, así que siguen valiendo, con "reetiquetado" leído como "subida de altura" en las cuentas de las §6 y §8. El algoritmo con gap termina con el mismo flujo máximo.

## Código

`extra 06/generate.py` contiene `generico_con_gap`, el bucle del genérico del capítulo con el gap aplicado tras cada operación, y las variantes "subir a $V$" y "subir solo a los activos". La salida está en `salida.txt`.

**`fig1_casos_del_invariante.png` (la demostración).** Un esquema con $V = 6$ y el hueco en la altura 2: los vértices azules $x$ e $y$ suben a $V + 1$. Las aristas verdes son los casos que siguen cumpliendo el invariante; la roja, de $x$ a un vértice debajo del hueco, es la que no puede existir.

**`fig2_operaciones.png` (comprobación experimental).** Para cada una de las 3 000 redes, las operaciones del genérico sin gap contra las del genérico con gap. Ningún punto queda por encima de la diagonal. Respalda la demostración, pero no la sustituye.

**`fig3_variante_incorrecta.png` (subir solo a los activos).** El contraejemplo de 4 vértices, antes y después de subir solo a $v_2$: la arista residual $v_2 \to v_1$ (roja) baja de la altura 5 a la 2.
