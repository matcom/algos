# Ejercicio 2 - Bajar el 7 del lema de la franja


> El lema de la franja da 7, y en la figura basta mirar 3. Mejora la constante con el
> mismo tipo de argumento: ¿cuántos puntos a distancia al menos $\delta$ entre sí caben
> de cada lado de $L$ dentro del rectángulo?

Respuesta corta: de cada lado caben a lo sumo **3**, no 4, porque las desigualdades del
algoritmo son estrictas y dejan fuera tres de las cuatro esquinas de cada mitad. Eso da
a lo sumo 6 puntos en el rectángulo, contando $p$ y $q$, y entonces basta comparar cada
punto con los **5** siguientes.

## El rectángulo, con los bordes bien puestos

Tomo $\delta = 1$ para no arrastrar la escala, $L$ en $x = \ell$ y $p$ a altura $p_y$.
Sea $q$ un punto de la franja, después de $p$ en el orden por $y$, con $d(p, q) < 1$.
Miro los puntos que quedan entre $p$ y $q$ en ese orden, incluidos ellos dos.

- Están en la franja, y el código usa `abs(x - corte) < delta`: $|x - \ell| < 1$,
  **estricto**.
- Su altura está entre $p_y$ y $q_y$, y $q_y - p_y \le d(p,q) < 1$: la $y$ está en
  $[p_y, p_y + 1)$, también **estricto** arriba.
- Los del lado izquierdo tienen $x \le \ell$, y los del derecho $x \ge \ell$.

Así que los puntos izquierdos que me interesan están en

$$H_I = (\ell - 1, \ell] \times [p_y, p_y + 1),$$

un cuadrado de lado 1 al que le faltan el borde de la izquierda y el de arriba. Lo
mismo del otro lado, $H_D = [\ell, \ell + 1) \times [p_y, p_y + 1)$. Y los puntos de un
mismo lado están a distancia al menos 1 entre sí, por la hipótesis de inducción, igual
que en la demostración de la conferencia.

## En un cuadrado cerrado caben 4, y solo en las esquinas

**Lema.** Si cuatro puntos de un cuadrado cerrado de lado 1 están a distancia al menos
1 entre sí, son las cuatro esquinas.

*Demostración.* Parto el cuadrado en cuatro cuadrantes cerrados de lado $1/2$. Cada
uno tiene diámetro $\sqrt 2 / 2 < 1$, así que contiene a lo sumo uno de los puntos. Si
un punto estuviera en dos cuadrantes a la vez (sobre una línea divisoria), esos dos
cuadrantes no podrían tener ningún otro punto, y los tres restantes tendrían que caber
en dos cuadrantes. Imposible. Así que hay exactamente un punto en cada cuadrante.

Pongo el cuadrado en $[0,1]^2$ y llamo $a, b, c, d$ a los puntos de los cuadrantes de
abajo a la izquierda, abajo a la derecha, arriba a la derecha y arriba a la izquierda.
Mido cuánto se aleja cada uno de su esquina con ocho holguras, todas en $[0, 1/2]$:

$$a = (p_1, p_2),\quad b = (1 - q_1, q_2),\quad c = (1 - r_1, 1 - r_2),\quad
d = (s_1, 1 - s_2).$$

Tomemos el par $a, b$. La distancia horizontal es $h = 1 - p_1 - q_1 \ge 0$ y la
vertical es $v = |q_2 - p_2| \le 1/2$. De $h^2 + v^2 \ge 1$ sale
$h \ge \sqrt{1 - v^2} \ge 1 - v^2$ (porque $\sqrt t \ge t$ para $t \in [0,1]$). O sea

$$p_1 + q_1 = 1 - h \le v^2 \le (p_2 + q_2)^2.$$

Lo mismo para los otros tres lados del ciclo $a \to b \to c \to d \to a$:

$$q_2 + r_2 \le (q_1 + r_1)^2, \qquad r_1 + s_1 \le (r_2 + s_2)^2, \qquad
s_2 + p_2 \le (s_1 + p_1)^2.$$

A la izquierda, sumando las cuatro, aparece cada holgura exactamente una vez: da
$S$, la suma de las ocho. A la derecha hay cuatro cuadrados de números en $[0, 1]$,
y para $t \in [0,1]$ vale $t^2 \le t$, así que la suma de la derecha es a lo sumo la
suma de los cuatro números, que también es $S$. Queda $S \le (\text{derecha}) \le S$:
todas las desigualdades son igualdades. En particular, cada par sumado $t$ cumple
$t^2 = t$, así que vale 0 o 1. Además $v = p_2 + q_2$, o sea $|q_2 - p_2| = p_2 + q_2$,
lo que obliga a que uno de los dos sea 0, y entonces $p_2 + q_2 \le 1/2 < 1$. Lo mismo
pasa con los otros tres pares. Todos valen 0, todas las holguras son 0, y los puntos
son las esquinas. $\square$

## En cada mitad caben 3

$H_I$ está dentro del cuadrado cerrado $[\ell - 1, \ell] \times [p_y, p_y + 1]$. Si
tuviera cuatro puntos a distancia al menos 1 entre sí, por el lema serían las cuatro
esquinas de ese cuadrado. Pero $H_I$ no contiene la esquina $(\ell - 1, p_y)$ (le falta
el borde izquierdo), ni las dos de arriba (le falta el borde superior). Solo tiene la
esquina $(\ell, p_y)$. Así que en $H_I$ caben a lo sumo 3. Por simetría, en $H_D$
también.

Tres sí caben, así que la cuenta de cada mitad no se puede bajar con este argumento.
Por ejemplo, en $H_I$ con $\ell = 0$ y $p_y = 0$: $(0, 0)$, $(-0{,}98;\ 0{,}2)$ y
$(-0{,}2;\ 0{,}98)$ están a distancias $1{,}0002$, $1{,}0002$ y $1{,}103$ entre sí.

## La constante nueva

En el rectángulo hay a lo sumo $3 + 3 = 6$ puntos, contando a $p$ y a $q$. Entre $p$ y
$q$ quedan a lo sumo 4, y sus posiciones en el orden por $y$ difieren en a lo sumo
**5**. Basta comparar cada punto de la franja con los 5 siguientes. El resto de la
demostración de correctitud no cambia.

¿Por qué la conferencia llega a 7? Porque parte el rectángulo en ocho cuadraditos
cerrados y no mira los bordes. Si en cada mitad se usara solo "caben a lo sumo 4" (las
esquinas), también saldrían 8 puntos y otra vez 7. La mejora sale de juntar dos cosas:
que 4 puntos solo caben en las esquinas, y que el algoritmo compara con `<`.

## Lo que dicen las pruebas

Corrí el divide y vencerás de la sección 7 con distintos números de vecinos contra la
fuerza bruta. Uso puntos enteros de una rejilla de $5 \times 5$, que dan muchas
distancias iguales y muchos puntos sobre la recta de corte, que es justo lo que tensa
el lema, y además algunas nubes uniformes.

```python
import random
# fuerza_bruta y par_mas_cercano(P, vecinos) son los de la conferencia 2

def rejilla(n, lado, rng):
    todos = [(x, y) for x in range(lado) for y in range(lado)]
    return rng.sample(todos, n)

rng = random.Random(7)
casos = [rejilla(rng.randint(4, 14), 5, rng) for _ in range(30_000)]
casos += [[(rng.random(), rng.random()) for _ in range(12)] for _ in range(5_000)]
print(f"{'vecinos':>8} {'fallos':>7}")
for v in range(1, 8):
    fallos = sum(abs(fuerza_bruta(P)[0] - par_mas_cercano(P, v)[0]) > 1e-12 for P in casos)
    print(f"{v:>8} {fallos:>7}")
```

```
 vecinos  fallos
       1      84
       2       2
       3       0
       4       0
       5       0
       6       0
       7       0
```

Con 5 no hay fallos, como garantiza la demostración. Con 3 y 4 tampoco los hay en estas
pruebas, lo que sugiere que la cuenta todavía es holgada (la figura de la conferencia
también muestra un caso con 3). Pero eso no es una demostración: es la misma lección
de la sección 7, y lo que yo puedo garantizar es 5.
