# Ejercicio 3: De Monte Carlo verificable a Las Vegas

> **Enunciado:** Un algoritmo Monte Carlo $M$ corre en tiempo $T$ y devuelve un objeto que es correcto con probabilidad al menos $p > 0$ para toda entrada. Un verificador determinista decide en tiempo $T'$ si un objeto es correcto. (a) Construye con los dos un algoritmo Las Vegas y demuestra que su tiempo esperado es a lo sumo $(T + T')/p$. ¿Qué tienen que cumplir las corridas de $M$? (b) ¿Por qué no se puede aplicar a Freivalds? (c) Aplícalo a la contracción de Karger con el verificador "calcula el corte mínimo global con $n-1$ flujos máximos y compara". ¿Cuánto cuesta y por qué no tiene sentido? (d) Si aplicas (a) al algoritmo que construye el ejercicio 7 del capítulo 8, ¿qué obtienes?


## 1. Enunciado preciso del problema

**Qué es la entrada.** Una instancia $I$, el algoritmo $M$ (tiempo a lo sumo $T$, acierta con probabilidad al menos $p$) y un verificador $V$ (tiempo a lo sumo $T'$, nunca se equivoca).

**Qué es la salida.** Un algoritmo que siempre responde correctamente y cuyo tiempo es una variable aleatoria de esperanza acotada para toda entrada.

## 2. Observación clave

El verificador permite reconocer un acierto. Entonces basta repetir $M$ hasta que $V$ acepte: el error desaparece y lo que pasa a ser aleatorio es el número de intentos.

## 3. Procedimiento

### (a) La construcción

```text
repetir:
    x ← M(I)            (con monedas nuevas)
    si V(I, x) acepta: devolver x
```

**Correctitud.** Solo se devuelve un objeto aceptado por $V$, que es determinista y exacto. El algoritmo nunca responde mal.

**Costo.** Sea $N$ el número de vueltas. Para llegar a la vuelta $k$ tienen que haber fallado las $k-1$ anteriores. Si las corridas son independientes,

$$\Pr[N \ge k] \le (1-p)^{k-1}.$$

Como $N$ toma valores enteros positivos,

$$\mathbb{E}[N] = \sum_{k \ge 1} \Pr[N \ge k] \le \sum_{k \ge 1} (1-p)^{k-1} = \frac{1}{p}.$$

Cada vuelta cuesta a lo sumo $T + T'$, así que el tiempo esperado es a lo sumo $(T+T')/p$. Además $\Pr[N = \infty] = \lim (1-p)^k = 0$: termina con probabilidad 1. $\square$

**Qué deben cumplir las corridas.** Cada una usa monedas nuevas, independientes de las anteriores, sobre la misma entrada sin modificar. Si se reutilizaran las monedas, $M$ repetiría la misma salida y, si esa salida fuera mala, el ciclo no terminaría.

### (b) Por qué no sirve con Freivalds

Freivalds cumple la hipótesis sobre $p$: si $AB = C$ acierta siempre y si $AB \neq C$ acierta con probabilidad al menos $1/2$. Lo que falta es un verificador barato. El objeto que devuelve es un "sí" o un "no". El "no" viene con un testigo $r$, pero el "sí" no viene con nada, y comprobarlo es exactamente el problema original: decidir si $AB = C$.

Se puede usar como verificador el producto escolar, con $T' = \Theta(n^3)$, y la cota $(T+T')/p$ seguiría siendo cierta. Pero entonces el verificador resuelve solo el problema y Freivalds sobra.

### (c) Karger con verificación por flujos

Los datos son:

- $p = \dfrac{2}{n(n-1)}$ (capítulo 15, §10).
- $T = O(m \log^* n)$ para una contracción: barajar y hacer a lo sumo $m$ operaciones de union-find.
- $T' = O(m^2)$: los $n-1$ flujos desde un vértice de grado mínimo (capítulo 15, §8), más contar las aristas del corte.

Entonces

$$\frac{T+T'}{p} = O\bigl((m \log^* n + m^2)\, n^2\bigr) = O(n^2 m^2).$$

Se puede mejorar calculando $\lambda(G)$ una sola vez y guardándolo, con lo que queda $O(m^2 + n^2 m \log^* n)$. Aun así no tiene sentido. Antes de poder aceptar la primera contracción ya se pagaron los $O(m^2)$ de los flujos, que son deterministas y además entregan el corte mínimo (se lee de la red residual, capítulo 13, §6). Se calcula la respuesta para luego adivinarla al azar.

La transformación es útil cuando verificar es mucho más barato que resolver.

### (d) Aplicado al ejercicio 7 del capítulo 8

Ese ejercicio parte de un algoritmo Las Vegas con tiempo esperado a lo sumo $T$, lo corta en $2T$ y responde "no sé" si no terminó. Por Markov, acierta con probabilidad al menos $1/2$ y nunca da una respuesta falsa.

El verificador es trivial: aceptar si la salida no es "no sé", con $T' = O(1)$. Aplicando (a) con $p = 1/2$:

$$\frac{2T + O(1)}{1/2} = 4T + O(1).$$

Vuelvo a tener un algoritmo Las Vegas, pero con cota $4T$ en lugar de $T$: el viaje de ida y vuelta pierde un factor 4.

Ese factor no mejora cambiando el punto de corte. Si se corta en $cT$, con $c > 1$, Markov da $p \ge 1 - 1/c$ y la cota es

$$\frac{cT}{1 - 1/c} = \frac{c^2}{c-1}\,T,$$

que se minimiza en $c = 2$ y vale $4T$. La pérdida es de la demostración (dos usos de cotas holgadas), no necesariamente del algoritmo.

## Interpretación

Monte Carlo y Las Vegas se pueden convertir uno en otro, pero no gratis. De Las Vegas a Monte Carlo basta un reloj y Markov. En la otra dirección hace falta un verificador, y la conversión solo conviene si $T'$ es pequeño frente a resolver el problema directamente.
