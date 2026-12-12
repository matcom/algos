# Ejercicio: Evaluación de polinomios en un cuerpo finito (Schwartz-Zippel)

Sean:

\[
P(x)=(1+2x+3x^2)(4+5x)
\]

y:

\[
Q(x)=6+10x+23x^2+15x^3
\]

Trabajamos en el cuerpo finito \(\mathbb Z_{17}\), ya que 17 es primo.

---

## (a) Evaluación en \(r=4\) en \(\mathbb Z_{17}\)

Calculamos ambos polinomios sustituyendo \(x=4\) y reduciendo los resultados módulo 17.

**Lado izquierdo:**

\[
P(4)=(1+2(4)+3(4^2))(4+5(4))
\]

\[
P(4)=(1+8+48)(4+20)
\]

\[
P(4)=57\cdot24
\]

Reducimos módulo 17:

\[
57\equiv6\pmod{17}
\]

\[
24\equiv7\pmod{17}
\]

Por tanto:

\[
P(4)\equiv6\cdot7=42\equiv8\pmod{17}
\]

**Lado derecho:**

\[
Q(4)=6+10(4)+23(4^2)+15(4^3)
\]

Reducimos los coeficientes módulo 17:

\[
Q(4)\equiv6+40+6(16)-2(64)\pmod{17}
\]

Como:

\[
40\equiv6,\quad16\equiv-1,\quad64\equiv-4
\]

obtenemos:

\[
Q(4)\equiv6+6-6+8
\]

\[
\boxed{Q(4)\equiv14\pmod{17}}
\]

**Conclusión:**

Como:

\[
P(4)\not\equiv Q(4)\pmod{17}
\]

el test devuelve **NO**. La igualdad propuesta queda refutada.

---

## (b) Raíces del error en \(\mathbb Z_{17}\) y comparación con la cota

Para determinar cuándo el test podría equivocarse, calculamos el polinomio diferencia:

\[
D(x)=Q(x)-P(x)
\]

Primero expandimos el producto:

\[
P(x)=(1+2x+3x^2)(4+5x)
\]

\[
P(x)=4+(5+8)x+(10+12)x^2+15x^3
\]

Por tanto:

\[
P(x)=4+13x+22x^2+15x^3
\]

Ahora calculamos la diferencia:

\[
D(x)=
(6-4)+(10-13)x+(23-22)x^2
+(15-15)x^3
\]

Simplificando:

\[
\boxed{D(x)=x^2-3x+2}
\]

El test devuelve **SÍ** cuando:

\[
D(r)\equiv0\pmod{17}
\]

Buscamos las raíces:

\[
x^2-3x+2\equiv0\pmod{17}
\]

Factorizamos:

\[
(x-1)(x-2)\equiv0\pmod{17}
\]

Como \(\mathbb Z_{17}\) es un cuerpo, no tiene divisores de cero. Por tanto, las únicas raíces son:

\[
\boxed{r\in\{1,2\}}
\]

### Comparación con la cota de Schwartz-Zippel

El lema de Schwartz-Zippel establece que, para un polinomio no nulo de grado a lo sumo \(d\) sobre un cuerpo finito \(F\), la probabilidad de que se anule al evaluar en un elemento elegido uniformemente de \(F\) está acotada por:

\[
P(D(r)=0)\leq\frac{d}{|F|}
\]

En nuestro problema:

\[
|F|=17
\]

Aunque los polinomios originales tienen grado 3, su diferencia tiene grado 2:

\[
d=\deg(D)=2
\]

Por tanto, la cota más precisa es:

\[
P(\text{falso positivo})\leq\frac2{17}
\]

Como hemos encontrado exactamente dos raíces, la probabilidad real es:

\[
\boxed{P(\text{falso positivo})=\frac2{17}\approx11.76\%}
\]

Si utilizáramos solamente la cota general basada en el grado máximo 3, obtendríamos:

\[
\frac3{17}\approx17.65\%
\]

La probabilidad real es menor porque los términos cúbicos de los dos polinomios se cancelan al calcular la diferencia, reduciendo su grado efectivo a 2.

---

## (c) Polinomio óptimo para engañar al test y puntos ciegos módulo 17

### 1. Construcción de un polinomio que maximiza el error

Queremos construir un polinomio falso \(\widetilde Q(x)\), de grado 3, que maximice la probabilidad de que el test acepte incorrectamente la igualdad:

\[
\widetilde Q(x)=P(x)
\]

Para conseguirlo, necesitamos que la diferencia:

\[
D(x)=\widetilde Q(x)-P(x)
\]

tenga tres raíces distintas en \(\mathbb Z_{17}\).

Elegimos:

\[
D(x)=x(x-1)(x-2)
\]

Desarrollando:

\[
D(x)=x^3-3x^2+2x
\]

Definimos:

\[
\widetilde Q(x)=P(x)+D(x)
\]

Sustituyendo la expresión expandida de \(P(x)\):

\[
\widetilde Q(x)=
(4+13x+22x^2+15x^3)
+(x^3-3x^2+2x)
\]

Agrupando términos:

\[
\boxed{\widetilde Q(x)=4+15x+19x^2+16x^3}
\]

Reduciendo los coeficientes módulo 17:

\[
\boxed{\widetilde Q(x)=4+15x+2x^2+16x^3}
\]

Esta construcción cumple las siguientes propiedades:

- Tiene grado 3.
- Es distinto de \(P(x)\) en \(\mathbb Z_{17}[x]\).
- La diferencia tiene exactamente tres raíces:

\[
D(x)=0
\iff x\in\{0,1,2\}
\]

Por tanto, el test puede aceptar incorrectamente la igualdad en exactamente tres de los 17 posibles valores de evaluación.

La probabilidad de falso positivo es:

\[
\boxed{P(\text{error})=\frac3{17}}
\]

**Conclusión:** Sí, se alcanza la cota de Schwartz-Zippel. Este es un caso óptimo para un polinomio diferencia no nulo de grado 3 sobre \(\mathbb Z_{17}\).

### 2. Afirmaciones falsas invisibles módulo 17

Existe un problema adicional: el test puede no detectar determinadas afirmaciones falsas con probabilidad del 100 %.

Supongamos que la diferencia entre los polinomios es:

\[
Q(x)-P(x)=17K(x)
\]

donde:

\[
K(x)\in\mathbb Z[x],\qquad K(x)\neq0
\]

Entonces, al reducir los coeficientes módulo 17:

\[
Q(x)-P(x)\equiv0\pmod{17}
\]

El polinomio diferencia se convierte en el polinomio cero dentro de \(\mathbb Z_{17}[x]\).

Por tanto:

\[
Q(r)\equiv P(r)\pmod{17}
\]

para los 17 valores posibles de \(r\).

Esto significa que el test siempre acepta la igualdad, aunque los polinomios originales sean diferentes en \(\mathbb Z[x]\).

**Ejemplo:**

El producto correcto es:

\[
P(x)=4+13x+22x^2+15x^3
\]

Pero supongamos que alguien afirma que el resultado es:

\[
Q'(x)=21+13x+22x^2+15x^3
\]

La diferencia es:

\[
Q'(x)-P(x)=17
\]

Por tanto:

\[
Q'(x)\equiv P(x)\pmod{17}
\]

para cualquier valor de evaluación.

El test no detectará el error, independientemente del valor de \(r\).

**Advertencia:** La cota de Schwartz-Zippel exige que el polinomio diferencia sea no nulo en el cuerpo utilizado. Si todos sus coeficientes son múltiplos de 17, esa hipótesis no se cumple y no podemos aplicar la cota.

---

## (d) Rondas independientes frente a reutilización de \(r\)

Queremos reducir la probabilidad de falso positivo por debajo de:

\[
10^{-6}
\]

### 1. Rondas independientes

Si elegimos un nuevo valor \(r_i\) uniformemente al azar e independientemente en cada ronda, la probabilidad de aceptar incorrectamente en todas las rondas se multiplica.

Utilizando la cota general para polinomios diferencia de grado máximo 3:

\[
P(\text{error})\leq
\left(\frac3{17}\right)^k
\]

Queremos encontrar el menor entero \(k\) que satisfaga:

\[
\left(\frac3{17}\right)^k<10^{-6}
\]

Tomando logaritmos:

\[
k\log_{10}\left(\frac3{17}\right)<-6
\]

Despejando:

\[
k>\frac{6}{\log_{10}(17/3)}
\]

Calculando:

\[
k>\frac6{0.7533}
\]

\[
k>7.96
\]

Por tanto, necesitamos:

\[
\boxed{k=8\text{ rondas independientes}}
\]

Comprobamos:

\[
\left(\frac3{17}\right)^8
\approx9.40\times10^{-7}
\]

Y efectivamente:

\[
9.40\times10^{-7}<10^{-6}
\]

**Precisión para el ejemplo concreto del apartado (b):**

Como allí la diferencia tiene grado 2 y exactamente dos raíces, podemos utilizar la probabilidad real:

\[
P(\text{error})=\frac2{17}
\]

En ese caso necesitamos:

\[
\left(\frac2{17}\right)^k<10^{-6}
\]

Tomando logaritmos:

\[
k>\frac6{\log_{10}(17/2)}
\]

\[
k>6.46
\]

Por tanto, bastan:

\[
\boxed{k=7\text{ rondas independientes}}
\]

Así, ocho rondas proporcionan la garantía general para grado 3, mientras que siete son suficientes para el polinomio concreto del apartado (b).

### 2. Reutilización del mismo valor \(r\)

Supongamos que todas las rondas utilizan el mismo valor aleatorio \(r\).

En ese caso, todas las evaluaciones son idénticas:

\[
P(r)\stackrel{?}{=}Q(r)
\]

Si el test acepta en la primera ronda, también aceptará en todas las siguientes.

Si rechaza en la primera ronda, también rechazará en todas las siguientes.

Por tanto, repetir la misma evaluación no aporta información adicional.

La probabilidad de falso positivo permanece igual que en una sola ronda:

- Para el polinomio del apartado (b):

  \[
  \boxed{\frac2{17}}
  \]

- Para el polinomio construido en el apartado (c):

  \[
  \boxed{\frac3{17}}
  \]

En consecuencia, reutilizar el mismo \(r\) no permite reducir la probabilidad de error por muchas veces que repitamos el test.

**Conclusión:** La reducción exponencial de la probabilidad de falso positivo requiere valores de evaluación elegidos de manera independiente en cada ronda.

---
