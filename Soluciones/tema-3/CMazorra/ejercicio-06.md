# Ejercicio 6. Christofides sobre la clausura métrica

> **[entrada que rompe]** (capítulos 19 y 22) Un compañero propone una
> aproximación para el TSP con distancias simétricas arbitrarias:
> reemplazar cada $d(u,v)$ por $d^*(u,v)$, el costo del camino más
> corto de $u$ a $v$, correr Christofides con $d^*$, y devolver el
> recorrido que sale. Dice que, como $d^*$ es métrica, la razón es $3/2$.
> (a) Demuestra que $d^*$ es métrica.
> (b) Su afirmación contradiría el teorema 1 del capítulo 22 si P ≠ NP.
> Encuentra el paso de su argumento que falla. Después construye una
> entrada de cuatro ciudades y una ejecución de Christofides con $d^*$
> (un árbol mínimo, un emparejamiento mínimo y un circuito euleriano
> entre los que el algoritmo permite elegir cuando hay empates) cuyo
> recorrido, medido con $d$, cueste más que $3/2$ del óptimo.
> (c) Si se permite pasar más de una vez por una ciudad, y se quiere
> el paseo cerrado más barato que visite todas, demuestra que la
> propuesta sí da razón $3/2$. ¿Qué tiene que ver esto con los atajos
> del capítulo 22, §4?

## Resumen

La clausura por caminos mínimos satisface la desigualdad triangular.
En una instancia de cuatro ciudades, una ejecución válida devuelve
un recorrido de costo 6 con la clausura y de costo 14 con las
distancias originales, cuyo óptimo es 6. Si se permiten repeticiones,
expandir cada tramo de la clausura a un camino mínimo conserva el
costo y da la garantía $3/2$ para el paseo cerrado.

[Capítulo 19, §7. El problema del viajante](../../../Lectures/2026/19-reducciones-numeros/notas.md) ·
[Capítulo 22, §§2, 4 y 7–8. Dureza, atajos y Christofides](../../../Lectures/2026/22-tsp-lp/notas.md)

## 1. Por qué la clausura es métrica

Tomamos distancias simétricas, nulas en la diagonal y positivas
entre ciudades distintas. Cada par tiene una arista directa de
costo finito. Con costos positivos, basta considerar caminos sin
repeticiones para alcanzar el mínimo. El camino vacío da
$d^*(u,u)=0$. Todo camino entre ciudades distintas usa al menos
una arista positiva, por lo que $d^*(u,v)>0$ si $u\ne v$.
Invertir un camino conserva su costo, así que $d^*$ es simétrica.

Para toda terna $u,v,w$, concatenamos un camino mínimo de $u$ a $v$
con uno de $v$ a $w$. Si la concatenación repite vértices, podemos
quitar los ciclos sin aumentar el costo. Por tanto,

$$d^*(u,w)\le d^*(u,v)+d^*(v,w).$$

Si se admiten costos cero entre ciudades distintas, la misma
prueba da una seudométrica y conserva la desigualdad que usan los
atajos y la cota de Christofides.

## 2. La garantía se mide en la clausura

Para un recorrido hamiltoniano $H$, escribe $c_d(H)$ para su costo
con $d$ y $\mathrm{OPT}_d$ para el óptimo del TSP con esos costos.
De $d^*(u,v)\le d(u,v)$, usando la arista directa como candidata,
se sigue $\mathrm{OPT}_{d^*}\le\mathrm{OPT}_d$. Si $H$ es el
recorrido que devuelve Christofides, el teorema del capítulo 22,
§8, garantiza

$$c_{d^*}(H)\le \tfrac32\,\mathrm{OPT}_{d^*}
\le \tfrac32\,\mathrm{OPT}_d.$$

El paso que falla es cambiar $c_{d^*}(H)$ por $c_d(H)$ en la
desigualdad. Sabemos que $c_{d^*}(H)\le c_d(H)$, de modo que la
cota superior para el primero no acota el segundo. Una garantía
polinomial de razón $3/2$ para $c_d(H)$ contradiría el teorema 1 del
capítulo 22 si $P\ne NP$.

## 3. Cuatro ciudades y una ejecución

Los costos de las aristas que salen de 0 son todos 1. Las aristas
$1$–$2$ y $2$–$3$ cuestan 2 y la arista $1$–$3$ cuesta 10.
En la clausura, $1$–$3$ pasa a costar 2, por el camino
$1\to0\to3$. Todas las demás distancias quedan iguales. Así,
$d^*(0,i)=1$ para cada hoja $i$ y $d^*(i,j)=2$ entre hojas distintas.

1. El árbol mínimo es la estrella $T=\{01,02,03\}$, de costo 3.
   Tiene tres aristas de costo 1, la menor distancia entre ciudades
   distintas. Sus cuatro vértices tienen grado impar.
2. Elegimos el emparejamiento $M=\{12,03\}$, de costo $2+1=3$.
   Todo emparejamiento perfecto junta 0 con una hoja y junta las
   otras dos hojas entre sí, así que los tres empatan.
3. Un circuito euleriano de $T+M$ es $0\to2\to1\to0\to3\to0$.
   Recorre $03$ dos veces porque esa arista aparece en el árbol
   y también en el emparejamiento.
4. Al saltar la segunda visita a 0 se obtiene
   $H=0\to2\to1\to3\to0$. El atajo $1\to3$ cuesta 2 en la
   clausura, lo mismo que $1\to0\to3$, pero cuesta 10 con $d$.

Todo recorrido hamiltoniano usa dos aristas incidentes a 0 y
dos entre hojas, por lo que su costo con $d$ es al menos
$1+1+2+2=6$. La gira $0\to1\to2\to3\to0$ alcanza 6.
En cambio, la salida elegida tiene
$c_d(H)=1+2+10+1=14>\tfrac32\cdot6=9$.

El 10 no tiene nada de especial. Si la arista $1$–$3$ cuesta $L\ge2$,
la clausura es la misma, la ejecución anterior sigue siendo válida y
devuelve un recorrido de costo $4+L$, con óptimo 6. La razón
$(4+L)/6$ crece sin límite, así que la propuesta no garantiza $3/2$ ni
ninguna otra constante.

El fallo depende de los desempates. Sobre esta entrada, el código del
capítulo 22 elige el mismo árbol y el mismo emparejamiento, pero otro
circuito, y devuelve un recorrido de costo 6. En cambio, con el
emparejamiento $\{02,13\}$, que también es mínimo, todo circuito
euleriano recorre el triángulo $0,1,3$ y la arista $02$ de ida y vuelta.
Los atajos dejan siempre 1 y 3 consecutivos, y la salida cuesta 14.

## 4. Paseos cerrados y atajos

Sea $\mathrm{OPT}_{\mathrm{paseo}}(d)$ el menor costo de un
paseo cerrado que visite todas las ciudades. Entonces

$$\mathrm{OPT}_{\mathrm{paseo}}(d)=\mathrm{OPT}_{d^*}.$$

En una dirección, expandimos cada tramo de un recorrido óptimo
en $d^*$ a un camino mínimo con costos $d$. El paseo cerrado
resultante visita todas las ciudades y cuesta
$\mathrm{OPT}_{d^*}$. En la otra, toma cualquier paseo cerrado
con costos $d$ y conserva sus ciudades en orden de primera visita,
con regreso al inicio. Cada tramo de ese recorrido con $d^*$
cuesta a lo sumo el segmento correspondiente del paseo. La suma
da $\mathrm{OPT}_{d^*}\le\mathrm{OPT}_{\mathrm{paseo}}(d)$.

Por tanto, al expandir el recorrido de Christofides se obtiene
un paseo de costo $c_{d^*}(H)\le\tfrac32\,\mathrm{OPT}_{\mathrm{paseo}}(d)$.
Todo se hace en tiempo polinomial: Floyd–Warshall calcula la clausura en
$O(n^3)$, Christofides es polinomial y cada uno de los $n$ tramos se
expande a un camino de a lo sumo $n-1$ aristas.

En el ejemplo, expandir $1\to3$ reinstala el paso por 0 y
recupera el paseo de costo 6. Es el mismo principio de la §4:
un atajo no alarga el paseo cuando se cobra con una métrica.
Al cobrar con $d$ puede alargarlo. Usar el camino que representa
el atajo conserva el costo a cambio de permitir visitas repetidas.

## 5. Verificación numérica

El cuaderno [ejercicio-06.ipynb](ejercicio-06.ipynb) calcula la
clausura, verifica el árbol, el emparejamiento y el circuito, y
contrasta los costos con Held–Karp del capítulo 22, §1. También
expande el recorrido a un paseo con las distancias originales.
Ejecuta sus celdas con Python 3 y `matplotlib` para reproducir
los resultados y la figura.

![Figura 1. El costo del atajo con ambas distancias](ejercicio-06.png)

*Figura 1. El atajo $1\to3$ reemplaza los dos tramos de costo 1
que pasan por 0. Se cobra 2 con $d^*$ y 10 con $d$. Al expandirlo,
el paseo vuelve a costar 6.*

## 6. Conclusiones

La clausura representa el costo de viajar por caminos intermedios.
La garantía de Christofides se traslada al grafo original cuando
la solución puede recorrer esos caminos y repetir ciudades.
