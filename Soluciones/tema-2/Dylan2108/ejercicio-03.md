# Ejercicio 3: de Monte Carlo a Las Vegas por reinicios

> 3. **[demostración]** (capítulos 8, 13 y 15) Un algoritmo Monte Carlo $M$ corre en
>    tiempo $T$ y devuelve un objeto (un corte, un producto, una asignación), que es
>    correcto con probabilidad al menos $p > 0$ para toda entrada. Un verificador
>    determinista decide en tiempo $T'$ si un objeto es correcto. (a) Construye con los
>    dos un algoritmo Las Vegas y demuestra que su tiempo esperado es a lo sumo
>    $(T + T')/p$ para toda entrada. ¿Qué tienen que cumplir las corridas de $M$?
>    (b) ¿Por qué no se puede aplicar a Freivalds? (c) Aplícalo a la contracción de
>    Karger con el verificador "calcula el corte mínimo global con $n - 1$ flujos
>    máximos y compara" del capítulo 15, §8. ¿Cuánto cuesta, y por qué no tiene sentido?
>    (d) El ejercicio 7 del capítulo 8 va en la otra dirección. Si aplicas (a) al
>    algoritmo que construye ese ejercicio, ¿qué obtienes?

**Código:** [`ejercicio-03.py`](ejercicio-03.py). Enumera todas las secuencias de
hasta seis lanzamientos de una moneda justa y comprueba la probabilidad de
seguir esperando el primer éxito.

**Resultado.** Con monedas nuevas en cada intento, el tiempo esperado es a lo
sumo $(T+T')/p$. En el caso del capítulo 8, el reinicio a los $2T$ da una
cota de $4T$.

**Intuición.** Cada fallo nos cuesta un intento, pero solo pagamos el segundo
si falló el primero, el tercero si fallaron los dos primeros, y así sucesivamente.

## (a) Repetir hasta que el verificador acepte

Fijamos una entrada $x$. Ejecutamos $M(x)$ y comprobamos su salida. Si el
verificador acepta, devolvemos esa salida; si la rechaza, empezamos de nuevo.
Toda respuesta que devolvamos será correcta por definición del verificador.

Sea $N$ el número de intentos, incluido el exitoso. Basta que, después de
cualquier historia de fallos, la probabilidad condicional de éxito siga siendo
al menos $p$. Las corridas independientes con monedas nuevas lo garantizan.
Reutilizar las mismas monedas podría repetir para siempre el primer error.

Para que $N>k$ tienen que fallar los primeros $k$ intentos. Por la regla del
producto, $\Pr(N>k)\le (1-p)^k$. La cota tiende a cero, así que terminamos
con probabilidad uno. Al sumar la probabilidad de pagar cada intento obtenemos

$$
\mathbb E[N]=\sum_{k\ge 0}\Pr(N>k)
\le \sum_{k\ge 0}(1-p)^k=\frac1p.
$$

Cada intento cuesta a lo sumo $T+T'$, lo que da la cota pedida para $x$.
Con éxitos independientes de probabilidad exactamente $1/2$, la desigualdad
para la cola es igualdad: de las $2^k$ secuencias solo una tiene todos los
intentos fallidos. Para $k=0,\ldots,6$ el programa obtiene
$1,1/2,1/4,1/8,1/16,1/32,1/64$.

## (b) ¿Qué certifica Freivalds?

Freivalds recibe $A,B,C$ y responde si $AB=C$. Para comprobar un «no»
basta conservar el vector $r$ y verificar que $A(Br)\ne Cr$ en $O(n^2)$
operaciones. En cambio, $A(Br)=Cr$ solo comprueba la igualdad sobre ese
vector. Por ejemplo, $r=0$ pasa para cualquier $C$. Esperar un testigo de
desigualdad tampoco sirve: si $AB=C$, nunca aparecerá.

Para verificar un «sí» hay que decidir la igualdad original. Se puede
recalcular $AB$ y compararlo con $C$; con ese verificador (a) sí se aplica
formalmente, pero ya resolvimos el problema. Freivalds por sí solo no da
un certificado barato para ambas respuestas.

## (c) Karger y los flujos

En el multigrafo conexo del capítulo 15, una contracción completa cuesta
$O(m\log^* n)$ con unión por rango y compresión, y encuentra un corte mínimo
con probabilidad al menos $1/\binom n2$. Para verificarlo fijamos una fuente
$s$ de grado mínimo $\delta$ y calculamos los $n-1$ flujos máximos hacia
los demás vértices. El menor valor es el óptimo global: todo corte mínimo
separa a $s$ de algún destino y cada corte entre dos vértices es un corte
del grafo. Comparamos ese óptimo con el número de aristas que cruzan el
corte devuelto.

Con capacidad unitaria en cada sentido, cada flujo vale a lo sumo $\delta$.
Ford-Fulkerson hace a lo sumo $\delta$ aumentos de costo $O(m)$ cada uno.
Así, verificar cuesta $O(n\delta m)=O(m^2)$ porque $n\delta\le 2m$.
Si repetimos la verificación en cada intento, (a) da tiempo esperado

$$
O\left(\binom n2 (m\log^* n+m^2)\right)=O(n^2m^2).
$$

Ya en la primera verificación podemos guardar el corte del flujo de menor
valor: tomamos los vértices alcanzables desde $s$ en su red residual.
Así obtenemos la solución determinista en $O(m^2)$, sin ninguna contracción.

## (d) Volver a Las Vegas

Sea $X$ el tiempo del algoritmo Las Vegas original, con $\mathbb E[X]\le T$.
Por Markov, $\Pr(X>2T)\le 1/2$. Al cortar a los $2T$ solo hay dos salidas:
una respuesta correcta o «no sé». Basta rechazar «no sé» y reiniciar con
monedas nuevas. Obtenemos otro algoritmo Las Vegas con a lo sumo dos
intentos en promedio y tiempo esperado a lo sumo $4T$, contando solo el
tiempo de ejecución del algoritmo original.

Si usamos la versión de $k$ intentos del ejercicio 7, cada bloque cuesta
a lo sumo $2kT$ y falla con probabilidad a lo sumo $2^{-k}$. La cota de (a)
por bloques es $2kT/(1-2^{-k})$. Si salimos al primer éxito, agrupar los
intentos no cambia la ejecución y sigue valiendo la cota de $4T$.
