# Pregunta 5: 

**Demostración.** Demuestra que la regla de mayor etiqueta hace $O(V^3)$ empujes no saturantes con un argumento como el de pasadas de FIFO, sin el parámetro $K$ de la §10. ¿Qué papel juega la regla en tu argumento?

---

## El algoritmo y lo que se usa

La regla de mayor etiqueta (§10) **descarga** siempre un activo de altura máxima: empuja por su arista actual mientras tenga exceso y, si la lista se acaba, lo reetiqueta y termina la descarga. No usamos heurísticas. Del capítulo usamos:

- el **invariante** (§3): un empuje de $u$ a $v$ exige $h(u) = h(v) + 1$;
- que las alturas **no bajan** y que **solo cambian al reetiquetar** (§2);
- la cota de la §6: cada vértice distinto de $s$ y $t$ sube en total menos de $2V - 1$, así que **la suma de todas las subidas de altura es a lo sumo $(2V - 1)(V - 2) < 2V^2$**, y hay a lo sumo ese número de reetiquetados.

Sea $H$ la mayor altura de un activo, que está definida mientras el algoritmo no termina. Al empezar, los activos son los vecinos de $s$, todos a altura 0, así que $H = 0$. Una **fase** es un tramo maximal de operaciones durante el cual $H$ no cambia. Es lo que en FIFO es una pasada: el argumento es el mismo, cambiando "pasada" por "fase".

## Cuántas fases hay

**Lema 1.** $H$ solo sube por un reetiquetado, y sube exactamente lo que sube el vértice reetiquetado.

*Demostración.*

1. *Un empuje no sube $H$.* La regla elige un $u$ con $h(u) = H$, y el empuje va a un $v$ con $h(v) = H - 1$. Puede activar a $v$, que está debajo de $H$, y puede desactivar a $u$; ningún activo queda por encima de $H$.
2. *Un reetiquetado de $u$ sube $H$ lo mismo que sube $u$.* Antes, $h(u) = H$ porque la regla lo eligió. Después, $u$ sigue activo a altura $h'(u) > h(u)$, y los demás activos siguen a altura $\le H$. La nueva mayor altura es $h'(u)$, y $H$ sube $h'(u) - h(u)$. $\square$

**Lema 2.** Hay menos de $4V^2$ fases.

*Demostración.*

1. Cada fase, salvo la primera, empieza con un cambio de $H$. Contamos subidas y bajadas.
2. *Subidas.* Por el lema 1, cada subida viene de un reetiquetado distinto, así que son a lo sumo $(2V - 1)(V - 2)$. Y la suma de todo lo que sube $H$ es a lo sumo la suma de lo que suben las alturas, $(2V - 1)(V - 2)$.
3. *Bajadas.* $H$ es un entero, empieza en 0 y nunca es negativo, así que lo que baja en total no pasa de lo que sube: a lo sumo $(2V - 1)(V - 2)$. Cada bajada es de al menos 1, así que hay a lo sumo $(2V - 1)(V - 2)$ bajadas.
4. Fases: a lo sumo $1 + 2(2V - 1)(V - 2) = 4V^2 - 10V + 5 < 4V^2$, para $V \ge 1$. $\square$

## Cuántos no saturantes hay en una fase

**Lema 3.** En una fase, cada vértice hace a lo sumo un empuje no saturante. En particular, una fase tiene a lo sumo $V - 2$ empujes no saturantes.

*Demostración.*

1. *Las alturas no cambian dentro de la fase.* Un reetiquetado sube $H$ por el lema 1, así que termina la fase. Dentro de ella solo hay empujes, y sin reetiquetados no cambia ninguna altura.
2. *Todos los empujes de la fase salen de vértices a altura $H$*, porque la regla elige siempre un activo de altura máxima, que es $H$.
3. *Un vértice que hace un no saturante no recibe más exceso en la fase.* Tras un empuje no saturante, $u$ queda sin exceso. Para volver a empujar necesitaría que otro le empujara a él, y eso exige un vértice $w$ con $h(w) = h(u) + 1 = H + 1$ (por el paso 1, $h(u)$ sigue siendo $H$). Pero por el paso 2 todos los empujes de la fase salen de altura $H$. Nadie le da exceso, y $u$ no vuelve a empujar en la fase.
4. Los que empujan están a altura $H$ y son distintos de $s$ y $t$: a lo sumo $V - 2$. $\square$

## La cota

**Teorema.** La regla de mayor etiqueta hace menos de $4V^3$ empujes no saturantes.

*Demostración.* Por el lema 3, cada fase tiene a lo sumo $V - 2$ no saturantes, y por el lema 2 hay menos de $4V^2$ fases: en total, menos de $(V - 2) \cdot 4V^2 < 4V^3$. $\blacksquare$

Con los saturantes ($\le 2VE$, §7), los reetiquetados ($< 2V^2$) y los recorridos de listas ($O(VE)$ por el lema de la arista actual, §9), el tiempo es $O(V^3 + VE) = O(V^3)$, porque $E \le V^2$.

**¿Por qué no hace falta $K$?** La §10 parte las fases en baratas y caras para demostrar algo más fino, $O(V^2\sqrt{E})$: necesita que las fases con muchos no saturantes sean pocas. Para $O(V^3)$ basta la cota trivial de $V$ no saturantes por fase.

## ¿Qué papel juega la regla?

La regla entra en dos sitios, pero solo uno es imprescindible.

- En el **lema 1**, que el reetiquetado sube $H$ exactamente lo que sube $u$ usa que $u$ estaba arriba. Con otra regla seguiría valiendo una versión más débil: un reetiquetado sube $H$ **a lo sumo** lo que sube el vértice, y eso basta para el lema 2. Pero con otra regla $H$ también puede bajar sin que nadie a altura $H$ haya terminado, y una fase ya no es un tramo en que "se trabaja arriba".
- En el **lema 3, paso 2**, es imprescindible. Que todos los empujes de una fase salgan de altura $H$ es lo que impide que alguien realimente a un vértice que ya se vació. Con otra regla, un vértice más alto puede volver a darle exceso a uno que acaba de hacer un no saturante, sin que $H$ cambie, y el lema 3 falla.

**Ejemplo de lo que pasa sin la regla.** El "peine": $s = 0$, $x = 1$, $y = 2$, $t = 3$, con $s \to y$ de capacidad $k$, $k$ aristas paralelas $y \to x$ de capacidad 1, y $x \to t$ de capacidad $k$. Con el genérico del capítulo (activo de **menor número**, que prefiere a $x$ sobre $y$):

1. $y$ sube a 1 y manda 1 unidad a $x$; $x$ sube a 1 y la manda a $t$ (no saturante).
2. $y$ sube a 2, y desde ese momento $H = 2$.
3. Se repite: $y$ satura una arista $y \to x$, $x$ queda activo y, como tiene menor número, se descarga en seguida con un no saturante a $t$.

Con $k = 8$, $x$ hace **6 no saturantes con $H = 2$ constante** (en general $k - 2$; el script lo comprueba para $k = 3, 5, 8, 20$). Con mayor etiqueta, en cambio, $y$ es el más alto y se descarga entero antes que $x$: manda las $k$ unidades, y $x$ las pasa a $t$ en un solo empuje, **saturante**. Hay 0 no saturantes en las mismas cuatro redes.

**Comprobación.** El script copia el bucle de `mayor_etiqueta` del capítulo (sin heurísticas) y le añade un registro por operación; comprueba que cuenta exactamente las mismas operaciones que la función del capítulo. Sobre 480 redes (400 al azar con $V = 3$ a $9$, 35 en capas y 45 embudos con $V = 10$ a $80$), comprueba con `assert` que la regla siempre elige un activo de altura máxima, que en cada fase todos los empujes salen de altura $H$, que ningún vértice hace dos no saturantes en una fase, que hay menos de $4V^2$ fases y que los no saturantes no pasan de $4V^3$. Los mayores cocientes vistos son 0.389 para fases$/4V^2$ y 0.0195 para no saturantes$/4V^3$: la cota es holgada en estas familias. En un embudo con $V = 40$ hubo 1 932 fases (de 6 400 permitidas) y 1 058 no saturantes, con a lo sumo uno por fase en casi todas: 1 027 fases tienen alguno. En las 400 redes al azar el genérico repitió no saturantes de un mismo vértice con $H$ constante solo en una red, y dos veces: hace falta una red como el peine para verlo.

**Conclusión.** $H$ solo sube al reetiquetar, y lo que sube en total está acotado por lo que suben las alturas, así que cambia menos de $4V^2$ veces y hay menos de $4V^2$ fases. Dentro de una fase la regla hace que todos los empujes salgan de altura $H$, y entonces nadie puede devolverle exceso a un vértice que se vació: un no saturante por vértice, a lo sumo $V$ por fase y menos de $4V^3$ en total. Ese segundo punto es el papel de la regla; sin ella, el peine muestra a un mismo vértice haciendo $k - 2$ no saturantes con $H$ fijo.

## Código

`extra 05/generate.py` contiene `mayor_etiqueta_vigilada`, el bucle de `mayor_etiqueta` de la §10 sin heurísticas y con un registro de las fases, y lo compara con la función del capítulo. La salida está en `salida.txt`.

**`fig1_cocientes.png` (comprobación experimental).** Fases$/4V^2$ y no saturantes$/4V^3$ en las 480 redes, por familia, en escala logarítmica. Todos los puntos quedan por debajo de la línea roja en 1. Respalda la demostración, pero no la sustituye.

**`fig2_fases_de_una_corrida.png` (una corrida por dentro).** El embudo con $V = 40$: arriba, el valor de $H$ en cada una de las 1 932 fases; abajo, cuántos vértices hay a altura $H$ (verde) y cuántos no saturantes se hicieron en la fase (azul). La barra azul nunca supera a la verde, que es el lema 3.

**`fig3_papel_de_la_regla.png` (sin la regla).** El genérico en el peine con $k = 8$: el valor de $H$ antes de cada operación, con los no saturantes de $x$ en naranja. Seis de ellos caen con $H = 2$, intercalados con los saturantes de $y$ que vuelven a darle exceso.
