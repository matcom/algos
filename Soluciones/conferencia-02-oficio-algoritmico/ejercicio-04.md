# Ejercicio 4 - El par más lejano


> El par más **lejano** (el diámetro del conjunto). ¿Funciona el mismo divide y
> vencerás? Di exactamente cuál paso falla y por qué.

No funciona, o mejor dicho, funciona solo si el paso de combinar mira todos los pares
cruzados, y entonces cuesta $\Theta(n^2)$ y no gana nada sobre la fuerza bruta.

## El algoritmo adaptado

La adaptación obvia es: ordenar por $x$, partir por la mediana, calcular
recursivamente $\Delta_I$ y $\Delta_D$, las distancias **máximas** dentro de cada mitad,
tomar $\Delta = \max(\Delta_I, \Delta_D)$ y buscar un par cruzado que la supere.

Las dos primeras partes están bien. El par más lejano está entero a la izquierda,
entero a la derecha o cruzado, y la recursión resuelve los dos primeros casos. Lo que
falla es todo lo que la conferencia usa para que el tercer caso sea barato.

## Paso que falla 1: la franja

En el par más cercano, un par cruzado que mejora a $\delta$ está a distancia
**menor** que $\delta$, y como la distancia es al menos la diferencia de las $x$, sus
dos puntos están a menos de $\delta$ de $L$. Esa es la frase que reduce el problema a
la franja.

Para el diámetro, el par cruzado que mejora está a distancia **mayor** que $\Delta$. Una
cota inferior de la distancia no dice nada sobre dónde están los puntos: la
desigualdad $d(p,q) \ge |p_x - q_x|$ va en la dirección equivocada. Los dos puntos
pueden estar lejísimos de $L$, y de hecho lo normal es que estén en los extremos.

Un ejemplo con cuatro puntos sobre el eje $x$: $(0,0)$ y $(1,0)$ a la izquierda,
$(2,0)$ y $(3,0)$ a la derecha. Entonces $\Delta_I = \Delta_D = 1$, y como en el código
de la conferencia la recta de corte pasa por el primer punto de la derecha, $L$ es
$x = 2$. La franja $|x - 2| < \Delta$ contiene un solo punto, $(2,0)$, así que no hay
ningún par cruzado que mirar y el algoritmo devuelve 1. El diámetro real es 3, entre
$(0,0)$ y $(3,0)$, y los dos están fuera de la franja.

Ni siquiera hay otra región chica que sirva en su lugar: para cualquier punto $p$ de la
izquierda, su compañero más lejano a la derecha puede ser cualquiera, según dónde esté
$p$.

## Paso que falla 2: el empaquetamiento

Aunque uno supiera en qué región buscar, el lema de la franja usaba que los puntos de
un mismo lado están a distancia **al menos** $\delta$ entre sí, y por eso caben pocos
en un cuadradito. Aquí lo que se sabe es que los puntos de un mismo lado están a
distancia **a lo sumo** $\Delta$. Una cota superior de las distancias no impide que
haya muchos puntos amontonados: los $n/2$ puntos de una mitad pueden estar todos en
una bolita. No hay ninguna constante que acote cuántos candidatos mirar.

## Lo que cuesta, sin esas dos herramientas

Sin franja ni empaquetamiento, el paso de combinar tiene que mirar los
$(n/2)^2 = n^2/4$ pares cruzados, y la recurrencia queda

$$T(n) = 2T(n/2) + \Theta(n^2) = \Theta(n^2),$$

que es lo mismo que la fuerza bruta (por el Teorema Maestro, domina el trabajo de la
raíz).

## La raíz del problema

El divide y vencerás del par más cercano funciona porque "cercano" es una propiedad
**local**: un par cercano tiene sus dos puntos cerca uno del otro, y por tanto cerca de
cualquier recta que los separe. "Lejano" es una propiedad **global**, y partir el plano
en dos no la localiza.

Lo que sí funciona para el diámetro es otra idea: el par más lejano está formado por
dos vértices de la envolvente convexa. Se calcula la envolvente en $O(n \log n)$ y
después se recorre con dos punteros que giran alrededor de ella (los *calibres
rotatorios*) en $O(n)$. Son técnicas que no vimos en el curso.
