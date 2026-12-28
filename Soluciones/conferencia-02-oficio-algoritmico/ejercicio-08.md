# Ejercicio 8 - La reducción al revés


> La reducción de la sección 8 va de distinción de elementos a par más cercano. ¿Hay una
> reducción en la dirección contraria? Si la hubiera, ¿qué se podría concluir?

## Qué quiere decir "en la dirección contraria"

La sección 8 transforma una entrada de distinción de elementos (DE) en una de par más
cercano (PMC) en $O(n)$ y sin pruebas de signo, de modo que la respuesta se lee
directamente. Escribo eso como $\text{DE} \le \text{PMC}$. La dirección contraria sería
$\text{PMC} \le \text{DE}$: transformar un conjunto de puntos en una lista de números
de modo que, sabiendo si la lista tiene repetidos, uno pueda responder la pregunta
sobre los puntos.

Hay que precisar qué versión de PMC, porque DE responde sí o no y PMC devuelve un par.
Para que tenga sentido tomo la versión de decisión: "dado $r > 0$, ¿hay dos puntos a
distancia menor que $r$?". Si la versión de decisión es difícil, la otra también lo
es, porque con el par más cercano se responde la de decisión con una comparación.

Y hay que decir cuánto puede costar la transformación. Una reducción solo transporta
información si la transformación es más barata que la cota que se quiere transportar.
En este caso, $o(n \log n)$ en el modelo de árboles de decisión algebraicos.

## Una reducción que existe, y por qué no sirve

Si no se limita el costo, siempre hay reducción: la transformación resuelve PMC con el
algoritmo de Bentley y Shamos en $O(n \log n)$ y devuelve la lista $[0, 0]$ si la
respuesta es sí y $[0, 1]$ si es no. DE sobre esa lista da la respuesta correcta. Es
una reducción válida y no dice nada, porque todo el trabajo lo hizo la transformación.
Este ejemplo tonto es la razón por la que una reducción siempre viene con el costo de
la transformación.

## Si hubiera una barata, ¿qué se concluiría?

Supongamos una reducción $\text{PMC} \le \text{DE}$ con transformación de costo
$o(n \log n)$, que además produce una lista de largo $O(n)$. Leída en sus dos
direcciones, como dice la sección 8:

- **Algoritmos hacia PMC.** Un algoritmo para DE da uno para PMC. DE se resuelve en
  $O(n \log n)$ ordenando y mirando vecinos, así que PMC se resolvería en
  $O(n \log n)$. Eso ya lo sabíamos por Bentley y Shamos.
- **Cotas mínimas hacia DE.** Una cota mínima para PMC daría una para DE. Pero la única
  cota que tenemos para PMC, $\Omega(n \log n)$, la sacamos justamente **de** DE, por
  Ben-Or. Llevarla de vuelta a DE es dar una vuelta en redondo.

O sea, no se concluiría nada nuevo sobre los costos. Lo único que se ganaría es saber
que los dos problemas son **equivalentes** en ese modelo: cada uno se reduce al otro,
así que cualquier mejora para uno se transporta al otro. Como ya sabemos que los dos
cuestan $\Theta(n \log n)$ en árboles de decisión algebraicos, eso tampoco agrega
información sobre el costo.

## Dónde sí importaría

Una reducción así se vuelve interesante en otro modelo, donde uno de los dos problemas
tenga un algoritmo más rápido que el otro. En la word RAM con parte entera y tablas
hash, DE se resuelve en $O(n)$ esperado: se mete cada número en una tabla hash y se
mira si ya estaba. Una reducción barata $\text{PMC} \le \text{DE}$, calculable en ese
modelo, daría inmediatamente un algoritmo $O(n)$ esperado para PMC. Ese algoritmo
existe, y es el de la sección 9, pero no viene de una reducción a DE: la rejilla hace
algo parecido a hashear cada punto en su celda, y lo que agrega es mirar las celdas
vecinas. "Dos puntos en la misma celda" es una pregunta de igualdad, como en DE, pero
"dos puntos a distancia menor que $\delta$" no lo es, porque dos puntos muy cercanos
pueden caer en celdas vecinas distintas. Esa diferencia es la que impide que el
problema de distancias se convierta directamente en uno de igualdades.

Lo general que me llevo: una reducción en la dirección en la que ya conocemos todo no
aporta, y la información está en la dirección en la que uno de los dos lados es
desconocido.
