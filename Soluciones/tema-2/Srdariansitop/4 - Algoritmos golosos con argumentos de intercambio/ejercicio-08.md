# Pregunta 8: 

**[entrada que rompe]** Para dar un cambio con monedas de valores $\{1, 3, 4\}$ y el menor número de monedas, la regla golosa toma siempre la moneda más grande que cabe. Encuentra el menor monto donde falla. Intenta un argumento de intercambio para esta regla y di en qué paso se rompe.

---

## Modelo

Monedas de valores $\{1, 3, 4\}$, en cantidad ilimitada. Para un monto entero $x \ge 1$ se busca la menor cantidad de monedas que sumen exactamente $x$; llamamos $\mathrm{opt}(x)$ a esa cantidad. Como hay monedas de 1, todo monto se puede pagar.

**La regla golosa.** Mientras quede monto, tomar la moneda más grande que no lo supera:

```
G(x): mientras x > 0: c ← la mayor moneda ≤ x; usar c; x ← x − c
```

**El óptimo**, para comparar, sale de la programación dinámica $\mathrm{opt}(0) = 0$, $\mathrm{opt}(y) = 1 + \min_{c \le y} \mathrm{opt}(y - c)$.

## Encuentra el menor monto donde falla

| $x$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Goloso | 1 | 1+1 | 3 | 4 | 4+1 | **4+1+1** |
| Monedas del goloso | 1 | 2 | 1 | 1 | 2 | **3** |
| $\mathrm{opt}(x)$ | 1 | 2 | 1 | 1 | 2 | **2** (3+3) |

**El menor monto es 6.** El goloso toma el 4 y le queda un resto de 2, que solo se paga con $1 + 1$: tres monedas. En cambio $3 + 3$ usa dos.

Para $x \le 5$ el goloso es óptimo, y se ve a mano: 1, 3 y 4 son una moneda; 2 no se puede con una sola moneda (no hay moneda de 2), así que $1 + 1$ es óptimo; 5 tampoco es una moneda, y $4 + 1$ usa dos. Y para 6 el goloso usa 3 cuando se puede con 2.

El script compara hasta 40: el goloso falla en $6, 10, 14, 18, 22, 26, 30, 34, 38$, siempre por una moneda. Por ejemplo, en 10 el goloso hace $4 + 4 + 1 + 1$ y el óptimo es $4 + 3 + 3$.

## Intenta un argumento de intercambio para esta regla

El esquema del capítulo es: tomar un óptimo, mirar la primera decisión donde difiere del goloso y cambiarlo para que haga lo mismo, sin que cueste más. Aquí la "primera decisión" del goloso para un monto $x$ es usar la moneda $c$, la mayor $\le x$. El argumento tendría dos partes.

**(I) Propiedad de la elección golosa.** *Para todo $x$ existe un óptimo que usa la moneda $c$.* El intento de prueba por intercambio:

1. Sea $O$ un óptimo para $x$ (un multiconjunto de monedas que suma $x$ con $\mathrm{opt}(x)$ monedas). Si $O$ contiene $c$, listo.
2. Si no, todas las monedas de $O$ son menores que $c$, y suman $x \ge c$.
3. **Paso clave:** *Hay un submulticonjunto $A \subseteq O$ cuyas monedas suman exactamente $c$.*
4. Si es así, se cambia $A$ por una sola moneda $c$: $O' = (O \setminus A) \cup \{c\}$ suma lo mismo y usa $|O| - |A| + 1 \le |O|$ monedas, porque $|A| \ge 1$. Entonces $O'$ es óptimo y usa $c$.

**(II) Subestructura.** Si un óptimo para $x$ usa $c$, lo que queda es un óptimo para $x - c$: si hubiera una forma de pagar $x - c$ con menos monedas, agregándole $c$ se pagaría $x$ con menos de $\mathrm{opt}(x)$. Entonces $\mathrm{opt}(x) = 1 + \mathrm{opt}(x - c)$, y por inducción en $x$ el goloso, que hace exactamente eso, es óptimo.

La medida que decrece sería el monto que falta pagar: cada paso fija una moneda más del óptimo igual a la del goloso.

## Di en qué paso se rompe

**Se rompe en el paso 3.** La parte (II) es correcta para cualquier sistema de monedas; el problema es (I).

Con $x = 6$, el goloso elige $c = 4$, y el único óptimo es $O = \{3, 3\}$, que no usa el 4. Los submulticonjuntos no vacíos de $O$ suman 3 o 6, nunca 4. No hay nada que cambiar por un 4, y la conclusión de (I) es falsa: **ningún** óptimo para 6 usa la moneda 4. El goloso, al tomar el 4, ya se condenó a 3 monedas.

**Por qué no pasa en el capítulo.** En el Lema 3 de la §5, el intercambio de dos tareas vecinas siempre se puede hacer, y lo que hay que demostrar es que no empeora. Aquí el intercambio ni siquiera existe en general: para reemplazar monedas por una de valor $c$ hace falta que unas monedas del óptimo sumen **exactamente** $c$, y en $\{1, 3, 4\}$ el 4 no se arma con treses. La regla de la §12 aplica: "si no aparece la medida, sospecha de la regla".

**Dos matices que muestra el código.**
- El paso 3 se rompe también en $x = 9$ (el óptimo $\{3, 3, 3\}$ no tiene monedas que sumen 4), pero allí el goloso acierta igual, porque existe **otro** óptimo, $\{4, 4, 1\}$, que sí usa el 4. Que un paso de la demostración falle no prueba que la regla falle; para eso hace falta la entrada concreta, que es el 6.
- En 10 el goloso falla, pero la parte (I) vale (el óptimo $\{4, 3, 3\}$ usa el 4): el error está más abajo en la recursión, al pagar el resto $10 - 4 = 6$. Hasta 40, el 6 es el **único** monto donde ningún óptimo usa la moneda del goloso, y todos los demás fallos heredan ese.

**Comparación.** Con las monedas $\{1, 5, 10, 25\}$ el goloso no falla en ningún monto hasta 200, y el paso 3 no se rompe en ningún monto hasta 100 (comprobado con el mismo código). Allí el intercambio sí existe; por ejemplo, un cambio de 30 sin la moneda de 25, como $10 + 10 + 10$, no tiene monedas que sumen 25, pero tampoco es óptimo ($25 + 5$ usa dos). Este ejercicio no demuestra que ese sistema sea siempre bueno para el goloso; solo lo comprueba en esos montos.

**Conclusión.** El menor monto donde falla la regla golosa con $\{1, 3, 4\}$ es 6: $4 + 1 + 1$ contra $3 + 3$. El argumento de intercambio se rompe en el paso que pide encontrar, en un óptimo que no usa la moneda más grande, monedas que sumen exactamente esa moneda para cambiarlas por ella: con $\{3, 3\}$ no hay monedas que sumen 4.

## Código

`extra 08/generate.py` implementa la regla golosa, el óptimo por programación dinámica, la lista de todos los óptimos de cada monto y la prueba del paso 3 (subsuma exacta). La salida, con la tabla hasta 15 y las listas hasta 40, queda en `salida.txt`.

**`fig1_goloso_vs_optimo.png` (Encuentra el menor monto donde falla).** Para cada monto de 1 a 40, el número de monedas del goloso (verde si coincide, rojo si usa más) y el del óptimo (azul). La primera barra roja es la del 6; las demás aparecen cada 4.

**`fig2_monto_6.png` (el contraejemplo).** Las monedas del goloso para 6, $4 + 1 + 1$, y las del óptimo, $3 + 3$.

**`fig3_paso_que_se_rompe.png` (Di en qué paso se rompe).** A la izquierda, el óptimo $\{3, 3\}$ para 6, donde no hay monedas que sumen 4 y el paso 3 no se puede hacer. A la derecha, para comparar, el sistema $\{1, 5, 10, 25\}$, donde el paso no se rompe en ningún monto hasta 100.
