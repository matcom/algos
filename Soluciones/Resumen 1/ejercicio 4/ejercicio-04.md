# Ejercicio 4 — El contador binario en una máquina de Turing

*Tema 1: fundamentos. Resumen y ejercicios · dificultad ★★ · usa las conferencias 1 y 4*

## Enunciado

> El contador binario en una máquina de Turing, del ejercicio 7 de la conferencia 1. Demuestra con un potencial que $m$ incrementos desde 0 cuestan $O(m)$ pasos en total, aunque uno solo pueda costar $\Theta(\log m)$. Es la pregunta que la conferencia 1 dejó abierta. (C1, C4)

(Transcrito de la página 4 de `resumen.pdf`, leída como imagen.)

El ejercicio 7 de la conferencia 1 al que remite pide:

> Diseña una máquina de Turing de una cinta que sume 1 a un número escrito en binario, con el cabezal empezando en el bit menos significativo y volviendo a él al terminar. ¿Cuántos pasos da en el peor caso? Si se aplica $m$ veces seguidas empezando desde 0, ¿cuántos pasos da en total?

Así que hay tres cosas que hacer: **diseñar la máquina**, **contar sus pasos** (uno solo, y $m$ seguidos) y **demostrar con un potencial** que el total es $O(m)$.

## Respuesta

| Qué se pide | Respuesta |
|---|---|
| **La máquina** | 3 estados (`inc`, `ret`, `fin`) y 6 transiciones (sección 1). Sube con el acarreo hacia la izquierda y luego vuelve hasta el bit menos significativo |
| **Un incremento** | exactamente $2t + 2$ pasos, con $t$ = número de unos al final del número. **Peor caso** con $k$ bits: $2k+2$ (en $n = 2^k - 1$), es decir $\Theta(\log m)$ |
| **$m$ incrementos desde 0** | exactamente $\boxed{4m - 2\,\mathrm{popcount}(m)}$ pasos, que es $\le 4m = O(m)$ |
| **Potencial** | $\Phi = 2 \cdot (\text{número de unos})$. $\Phi_0 = 0$, $\Phi \ge 0$, y el costo amortizado de **cada** incremento es exactamente $4$ |
| **Cota mínima** | cualquier máquina que cumpla el enunciado necesita $\ge 2t$ pasos: la nuestra está a $+2$ de la cota por incremento |

Qué añade este documento a la respuesta mínima:

1. **La cuenta es exacta, no asintótica.** Se obtiene $4m - 2\,\mathrm{popcount}(m)$ por tres métodos (agregado, contabilidad, potencial) que coinciden, y la máquina simulada lo reproduce para todo $m$ probado, hasta $65\,536$.
2. **La máquina se demuestra correcta** con un invariante paso a paso ($\text{valor} + 2^i = n + 1$ durante el acarreo), ejecutado en cada configuración de cada corrida, y su terminación con dos potenciales (el de la conferencia 3, no el de la 4).
3. **El potencial de la conferencia 4 mide una deuda**: cada 1 de la cinta es una deuda de 2 pasos que un acarreo futuro tendrá que pagar. Es por eso que $\Phi = 2\cdot\#1$.
4. **Se ve por qué el enunciado dice "volviendo a él al terminar"**: la variante que no vuelve da el resultado correcto en un incremento aislado, y falla en el escenario de la pregunta ($m$ seguidos). Una batería de incrementos aislados no la ve nunca (sección 6).

Todo el código, las figuras y las pruebas están en esta carpeta.

---

## 0. Convenciones

- El número se escribe en binario sin ceros a la izquierda (el 0 es "0"). El bit $i$ (de peso $2^i$) está en la celda $x = -i$: el **bit menos significativo está en $x = 0$** y los más significativos a su izquierda. Las demás celdas están en blanco ($B$).
- El cabezal empieza en $x = 0$. Moverse a la izquierda ($L$) sube hacia los bits más significativos; moverse a la derecha ($R$), baja.
- Un **paso** es una transición ejecutada (leer, escribir, mover, cambiar de estado), costo 1 (el costo de la máquina de Turing de la conferencia 1, sección 3). Las transiciones del estado final no cuentan: no hay.
- Sea $n$ el valor antes del incremento, $k$ su número de bits, y $t = t(n)$ el número de **unos finales** de $n$ (los $t$ bits menos significativos que valen 1, con $t \le k$). Por ejemplo: $n = 10111_2 = 23$ tiene $k = 5$ y $t = 3$. Es la longitud del acarreo.

---

## 1. La máquina

**Idea.** Sumar 1 es propagar un acarreo hacia la izquierda: cada 1 se vuelve 0 y el acarreo sigue; el primer 0 (o el blanco a la izquierda del bit más significativo) se vuelve 1 y el acarreo se acaba. Después hay que **volver** hasta el bit menos significativo, y la máquina no sabe dónde está: lo encuentra caminando a la derecha hasta el blanco que sigue al número y dando un paso atrás.

```python
INCREMENTAR = {
    # modo acarreo: sube hacia los bits más significativos
    ("inc", "1"): ("0", "L", "inc"),     # 1 + acarreo = 0, el acarreo sigue
    ("inc", "0"): ("1", "R", "ret"),     # 0 + acarreo = 1, el acarreo se acaba
    ("inc", "B"): ("1", "R", "ret"),     # el acarreo pasó el bit más significativo
    # modo retorno: caminar a la derecha hasta el blanco y dar un paso atrás
    ("ret", "0"): ("0", "R", "ret"),
    ("ret", "1"): ("1", "R", "ret"),
    ("ret", "B"): ("B", "L", "fin"),
}
```

Cada entrada es $(\text{estado}, \text{símbolo leído}) \to (\text{símbolo escrito}, \text{movimiento}, \text{estado nuevo})$. En términos formales es la máquina $M = (Q, \Sigma, \Gamma, \delta, q_0, q_f)$ con $Q = \{inc, ret, fin\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, B\}$, $q_0 = inc$, $q_f = fin$, y $\delta$ la tabla de arriba (determinista, con una sola transición por par).

![Diagrama de estados](ej04_fig1_maquina.png)

*Figura 1. El diagrama de estados de INCREMENTAR.*

### Una ejecución a mano

$n = 23 = 10111_2$, con $t = 3$ (figura 2). Los pasos 0 a 3 son el acarreo: tres unos que se vuelven ceros y el cuarto bit (un 0) que se vuelve 1. Los pasos 4 a 7 son la vuelta, y termina sobre el bit menos significativo con $11000_2 = 24$. Son $8 = 2\cdot3 + 2$ pasos.

![Ejecución paso a paso](ej04_fig2_ejecucion.png)

*Figura 2. Un incremento paso a paso. El cuadro naranja es el cabezal. 4 pasos para subir ($t + 1$) y 4 para volver ($t + 1$).*

(`python3 ej04_turing.py` imprime esta misma traza en texto.)

---

## 2. La máquina es correcta

**Contrato.** *Precondición:* la cinta tiene $n$ en forma canónica, el cabezal está en $x = 0$ y el estado es `inc`. *Postcondición:* la cinta tiene $n + 1$ en forma canónica, el cabezal está en $x = 0$ y el estado es `fin`. Como en la conferencia 3, la correctitud total son dos demostraciones: **parcial** (invariante) y **terminación** (potencial).

### 2.1 Invariantes (correctitud parcial)

Sea $V$ el valor que representan los unos de la cinta, $V = \sum_{x_j = -i,\ \text{celda}=1} 2^i$.

**Modo acarreo.** Con el cabezal en el bit $i$ ($x = -i$) y estado `inc`:

$$I_{inc}:\quad V + 2^i = n + 1 \;\;\wedge\;\; \text{los bits } 0, \dots, i-1 \text{ valen } 0 .$$

- *Inicialización* ($i = 0$): $V = n$, y $n + 2^0 = n+1$ ✓; no hay bits por debajo.
- *Mantenimiento* ($T_1$: lee 1, escribe 0, va a $i + 1$): $V$ baja $2^i$ y $i$ sube 1, así que $V' + 2^{i+1} = V - 2^i + 2^{i+1} = V + 2^i = n+1$ ✓, y el bit $i$ ahora es 0 ✓.
- *Salida* ($T_2$/$T_3$: lee 0 o blanco, escribe 1): $V' = V + 2^i = n + 1$ ✓. Escribe un 1 sobre un 0 o sobre un blanco: no puede haber un 1 ahí.

**Modo retorno.** Con estado `ret` y el cabezal en $x \le 1$: $V = n + 1$, y todas las celdas de $x$ a $0$ son no blancas. La celda $x = 1$ es blanca porque la máquina **nunca escribe** a la derecha de $x = 0$ (las escrituras están en $x = -i \le 0$). Mientras lee una celda no blanca se mueve a la derecha sin escribir nada distinto de lo que leyó, y al leer el blanco de $x = 1$ pasa a `fin` y da un paso a la izquierda: queda en $x = 0$ ✓.

**Forma canónica del resultado.** Si $i < k$, el bit $i$ era un 0 *dentro* del número, así que el bit más significativo ($k - 1$) no cambió y sigue siendo 1; si $i = k$ el acarreo pasó el bit más significativo y el nuevo 1 en la celda $k$ es el nuevo bit más significativo. En $n = 0$ ($k = 1$, $i = 0$) el resultado es "1". En ningún caso hay ceros a la izquierda ni huecos. $\blacksquare$

### 2.2 Terminación (potenciales de la conferencia 3)

- **Modo acarreo:** $k + 1 - i$ (con $i \le k$ porque la máquina solo lee un 1 en los $k$ bits del número, y a partir de $i = k$ lee blanco): es un entero $\ge 0$ que baja 1 en cada vuelta y se acaba a lo sumo en $k + 1$ pasos.
- **Modo retorno:** $1 - x$ (la distancia al blanco de la derecha) baja 1 en cada paso, y al llegar a 0 la máquina pasa a `fin`.

### 2.3 El invariante, ejecutado

Como en el resto de los ejercicios, el invariante se puede correr. `gancho_invariantes(n)` se llama en **cada configuración** de la corrida y comprueba:

- en `inc`: $V + 2^i = n+1$ y los bits por debajo de $i$ son 0;
- en `ret`: $V = n+1$ y no hay blancos entre el cabezal y $x = 0$;
- en `fin`: $V = n + 1$ y el cabezal está en $x = 0$.

Se corre sobre **todos los $n < 1024$**; además, para $n < 4096$ se comprueba el resultado final (valor $n + 1$, forma canónica, cabezal en $x = 0$, estado `fin`), y se comprueba que el verificador **atrapa** una máquina mal escrita (que en el acarreo escribe 1 en vez de 0).

---

## 3. El costo de un incremento

**Teorema 1.** `INCREMENTAR` sobre $n$ con $t$ unos finales da exactamente $2t + 2$ pasos.

*Demostración.*
- **Acarreo.** Lee $t$ unos (cada uno: 1 paso, el cabezal sube) y luego un 0 o un blanco (1 paso, escribe el 1 y se mueve a la derecha). Son $t + 1$ pasos. Si $t = k$ (todo unos) el símbolo final es el blanco del bit $k$; si $t < k$ es el 0 del bit $t$. En ambos casos el 1 queda escrito en el bit $t$, la celda $x = -t$.
- **Retorno.** Después del último paso del acarreo el cabezal está en $x = -t + 1$. Las celdas $x = -t+1, \dots, 0$ son $t$ celdas no blancas: $t$ pasos hacia la derecha. Luego lee el blanco de $x = 1$ (1 paso, paso a la izquierda y `fin`). Son $t + 1$ pasos.

Total: $(t+1) + (t+1) = 2t + 2$. $\blacksquare$

(Para $t = 0$ y $n$ par: 2 pasos, uno para escribir el 1 y uno para volver. Con $n = 0$: la cinta "0" pasa a "1" en 2 pasos.)

**Peor caso.** Con $k$ bits, $t \le k$, y $t = k$ solo para $n = 2^k - 1$. El peor incremento sobre números de $k$ bits cuesta $\mathbf{2k + 2}$ y **es único** en cada longitud (las pruebas lo verifican para $k \le 12$). En una secuencia de $m$ incrementos desde 0, el contador nunca supera $m$, y el mayor costo es

$$\max_{n < m}\,(2t(n) + 2) = 2\lfloor \log_2 m \rfloor + 2 = \Theta(\log m),$$

con igualdad en el incremento que lleva de $2^{\lfloor \log_2 m \rfloor} - 1$ a $2^{\lfloor \log_2 m \rfloor}$. Esto responde la primera pregunta del ejercicio 7 de la conferencia 1: **el peor caso de un incremento es $\Theta(\log m)$**, y las pruebas comprueban que al duplicar $m$ el máximo sube exactamente 2 ($m$ hasta $2^{14}$).

![Costos y potencial](ej04_fig3_costos.png)

*Figura 3. Izquierda: costo real de cada incremento (picos en $n = 2^k - 1$) y costo amortizado (4, constante). Centro: el potencial $\Phi$. Derecha: pasos totales contra $m$.*

---

## 4. El total: $m$ incrementos cuestan $O(m)$

### 4.1 La cota ingenua pierde un logaritmo

$m$ incrementos de costo $\le 2\lfloor \log_2 m \rfloor + 2$ cada uno darían $O(m \log m)$. Es verdadero, y es inútil: la peor operación miente (conferencia 4, sección 1). El carril largo (todo unos) se paga *una* vez cada $2^k$ incrementos. La figura 3 (derecha) muestra el hueco: para $m = 2^{16}$ la cota ingenua es $2\,228\,224$ y el total real es $262\,142$, **8,5 veces menos**.

### 4.2 Método del potencial

Sea la configuración de la cinta $C$ y definamos

$$\boxed{\;\Phi(C) = 2 \cdot (\text{número de unos en } C)\;}$$

**Qué deuda mide.** Cada 1 de la cinta es una deuda de 2 pasos: algún acarreo futuro lo convertirá en 0, y esa vuelta cuesta 1 paso para subir y 1 paso para volver (conferencia 4, sección 3: *un potencial mide el trabajo que la estructura deja pendiente*).

**Condiciones del método** (sección 2 de la conferencia 4):
- $\Phi_0 = 0$: la cinta "0" no tiene unos ✓.
- $\Phi \ge 0$ siempre ✓. (Es lo que hace que la suma telescópica sirva: "un potencial que puede terminar por debajo de donde empezó no demuestra nada".)

**Costo amortizado de un incremento.** Un incremento con $t$ unos finales convierte $t$ unos en ceros y un 0 (o un blanco) en un 1: el número de unos cambia en $1 - t$, y
$$\Delta\Phi = 2(1 - t).$$
El costo real es $2t + 2$. Entonces

$$\hat c = (2t + 2) + 2(1 - t) = 4 .$$

**Exactamente 4, siempre, para todo $t$**: cuando el acarreo es largo, el potencial cae justo lo que cuesta. Es la forma de la figura 1 de la conferencia 4: el costo real tiene picos, el amortizado es plano.

**Suma telescópica.** Después de $m$ incrementos desde 0 el contador vale $m$, que tiene $\mathrm{popcount}(m)$ unos:

$$\sum_{n=0}^{m-1} c_n \;=\; \sum \hat c_n - \Phi_m + \Phi_0 \;=\; 4m - 2\,\mathrm{popcount}(m) \;\le\; 4m .$$

**Teorema 2.** $m$ incrementos desde 0 cuestan **exactamente $4m - 2\,\mathrm{popcount}(m)$ pasos**, que es $\Theta(m)$ y $\le 4m$. $\blacksquare$

Con números (`python3 ej04_turing.py`, corriendo la máquina de verdad $m$ veces seguidas sobre la misma cinta):

| $m$ | pasos totales medidos | $4m - 2\,\mathrm{popcount}(m)$ | peor incremento | $m \cdot$ peor (cota ingenua) |
|---|---|---|---|---|
| 1 | 2 | 2 | 2 | 2 |
| 2 | 6 | 6 | 4 | 8 |
| 3 | 8 | 8 | 4 | 12 |
| 4 | 14 | 14 | 6 | 24 |
| 7 | 22 | 22 | 6 | 42 |
| 8 | 30 | 30 | 8 | 64 |
| 100 | 394 | 394 | 14 | 1 400 |
| 1 000 | 3 988 | 3 988 | 20 | 20 000 |
| 65 536 | 262 142 | 262 142 | 34 | 2 228 224 |

La igualdad se comprueba en las pruebas para **cada** $m \le 3000$ en una sola corrida encadenada (se acumula el costo de cada incremento y se compara en cada paso), y para $m = 2^{16}$ y $m = 2^{16} - 1$.

### 4.3 Los otros dos métodos (y que coinciden)

La conferencia 4 enseña tres métodos y dice que dan lo mismo. Aquí se ven los tres sobre el mismo problema.

**Agregado.** Cada incremento cambia $t + 1$ bits (los $t$ unos y el cero), y cada cambio de bit cuesta **exactamente 2 pasos** ($2t + 2 = 2(t+1)$: uno para llegar y otro para volver). El bit $i$ cambia cada vez que $n + 1$ es múltiplo de $2^i$, es decir $\lfloor m / 2^i \rfloor$ veces en $m$ incrementos. Entonces

$$\text{cambios de bit} = \sum_{i \ge 0} \lfloor m/2^i \rfloor = m + \underbrace{\sum_{i\ge1}\lfloor m/2^i\rfloor}_{= \nu_2(m!) \,=\, m - \mathrm{popcount}(m)} = 2m - \mathrm{popcount}(m),$$

y los pasos son $2(2m - \mathrm{popcount}(m)) = 4m - 2\,\mathrm{popcount}(m)$ ✓. (La fórmula de Legendre $\nu_2(m!) = m - \mathrm{popcount}(m)$ equivale a $\sum_{n<m} t(n) = m - \mathrm{popcount}(m)$.) Una cota más simple: cada $1 \to 0$ necesita un $0 \to 1$ previo, y hay exactamente uno por incremento, así que $\sum t(n) \le m$ y el total es $\le 2m + 2m = 4m$.

**Contabilidad.** Se cobra 4 por incremento. De los 4: 2 pagan el "$+2$" (escribir el 1 y volver) y **los otros 2 quedan pegados como crédito al 1 recién escrito**. Cuando un acarreo convierte un 1 en 0, paga sus 2 pasos (ir y volver) con el crédito que tenía pegado. El saldo es exactamente $2\cdot(\text{número de unos}) \ge 0$: el invariante "todo 1 tiene 2 de crédito" garantiza que nunca es negativo. **Es el potencial sin nombres** (conferencia 4, sección 2).

Las pruebas comprueban los tres: la suma de $t$ para $m < 5000$; los cambios de bit ($\sum \lfloor m/2^i \rfloor = 2m - \mathrm{popcount}(m)$) y que los pasos son exactamente el doble para $m < 3000$; y el saldo de la contabilidad igual a $2\cdot\#1$ y $\ge 0$ en 5000 incrementos.

### 4.4 El costo amortizado es una garantía de peor caso sobre secuencias

Como se dijo en la conferencia 4: no es un caso promedio y no hay probabilidad. $4m - 2\,\mathrm{popcount}(m)$ es el costo **exacto** de la secuencia, determinista. Lo que no garantiza es el costo de un incremento suelto: el de $2^k - 1$ a $2^k$ sigue costando $2k + 2$ aunque venga después de miles de incrementos baratos.

---

## 5. ¿Se puede hacer mejor? (cota mínima)

**Teorema 3.** Toda máquina de Turing de una cinta que cumpla el enunciado (el número está escrito en binario con el bit menos significativo en $x = 0$ y el cabezal empieza y termina ahí) necesita al menos $2t(n)$ pasos para pasar de $n$ a $n + 1$.

*Demostración.* El bit $t$ (la celda $x = -t$) cambia: de 0 a 1, o de blanco a 1 si $t = k$. Para modificarla hay que tener el cabezal sobre ella, y el cabezal se mueve una celda por paso: son al menos $t$ pasos para llegar desde $x = 0$. El cabezal tiene que terminar en $x = 0$: otros $t$ pasos para volver. $\blacksquare$

La nuestra hace $2t + 2$: **a $+2$ de la cota por incremento.** Para el total, la cota por incremento da $\sum 2t(n) = 2(m - \mathrm{popcount}(m))$, y la trivial ($\ge 1$ paso por incremento) da $\Omega(m)$. Entonces el total $\Theta(m)$ es **óptimo salvo constantes**, y $O(1)$ amortizado por incremento no se puede mejorar.

(Sin el "volver", el acarreo solo costaría $t + 1$ pasos: es la mitad. El "volver" del enunciado es lo que duplica la constante.)

**Máquina de Turing contra RAM** (conferencia 1, secciones 3 y 4). En una RAM un incremento cuesta también $t + 1$ cambios de bit, sin necesidad de volver. Aquí la máquina de Turing paga el doble por mover el cabezal. La clave de que el costo de la máquina siga siendo $O(m)$ es que **la distancia que recorre el cabezal es exactamente el número de bits que cambia**: el acarreo es contiguo. Sin esa propiedad (el ejemplo del palíndromo de la conferencia 1) la máquina de una cinta paga mucho más que la RAM. Aquí el modelo cambia la constante, no el exponente.

---

## 6. Dos errores plausibles y qué ven las pruebas

La lección de las conferencias 2 a 5: *una batería que no prueba la entrada que la demostración nombra pasa en verde sobre un algoritmo incorrecto*. Dos errores de diseño de la máquina, con sus puntos ciegos.

**Error 1: `SIN_RETORNO`.** La máquina no vuelve: tras escribir el 1 pasa directamente a `fin`.

```python
SIN_RETORNO = {("inc","1"): ("0","L","inc"), ("inc","0"): ("1","R","fin"), ("inc","B"): ("1","R","fin")}
```

Un incremento **aislado** (cabezal puesto a mano en el bit menos significativo) da el resultado correcto en **todos** los $n < 4096$. Pero en el escenario de la pregunta, $m$ incrementos **seguidos**, la salida del primero es la entrada del segundo: tras el primer incremento el cabezal queda en $x = 1$ (una celda a la derecha del número) y el segundo incremento escribe un 1 en el blanco de $x = 1$: la cinta ya no contiene un número válido. **El requisito "volviendo a él al terminar" del enunciado existe por esto.**

**Error 2: `SIN_DESBORDE`.** Se olvida la transición $(inc, B)$: el acarreo que pasa el bit más significativo.

Se atasca solo cuando $n = 2^k - 1$ (todo unos). Entre $n < 4096$ falla exactamente en los 12 números $1, 3, 7, \dots, 4095$ (0,29 %). Con $n$ uniforme de hasta 20 bits hay 20 números malos entre $2^{20}$, así que una muestra cae en uno con probabilidad $20/2^{20} \approx 1{,}9\cdot10^{-5}$, y un lote de 2000 enteros al azar lo ve con probabilidad de solo $\approx 3{,}7\,\%$.

| batería | `SIN_RETORNO` | `SIN_DESBORDE` |
|---|---|---|
| incrementos aislados, $n$ al azar de hasta 20 bits | 0 % | $0{,}0019\,\%$ |
| incrementos aislados, todos los $n < 4096$ | 0 % | $0{,}29\,\%$ (12 de 4096) |
| $m$ incrementos seguidos desde 0 | **se ve ya en el 1.er incremento** (el cabezal no vuelve) | **se ve en el 2.º** ($n = 1$ es "1": todo unos) |

![Detección de errores](ej04_fig4_errores.png)

*Figura 4. Lo que ven tres baterías distintas. El escenario de la pregunta ($m$ incrementos seguidos desde 0) atrapa los dos errores; las baterías de incrementos aislados no ven el primero y casi nunca el segundo.*

**La enseñanza**, igual que en los ejercicios anteriores pero con un giro: aquí la batería *natural* (la del enunciado, $m$ seguidos desde 0) es la que atrapa los dos errores, porque $n = 1 = 2^1 - 1$ aparece en el segundo incremento y porque encadenar obliga a que el cabezal haya vuelto. Las baterías que "reinician" la máquina entre incrementos son las que se equivocan.

**Cómo atrapa esto la demostración.** El invariante del modo acarreo dice "$V + 2^i = n+1$, y la salida escribe un 1 sobre un 0 *o un blanco*": la frase "o un blanco" es la transición que `SIN_DESBORDE` no tiene. La postcondición dice "el cabezal está en $x = 0$ al terminar": es lo que `SIN_RETORNO` no cumple. Leer el contrato es leer la lista de casos que hay que probar (conferencia 3, sección 5).

---

## 7. Casos de prueba

`ej04_test.py` tiene **30 pruebas** (`python3 -m unittest ej04_test -v`, unos 4 segundos, solo librería estándar). Todas pasan.

| clase | pruebas | qué comprueba |
|---|---|---|
| `TestMaquina` | 8 | 3 estados y 6 transiciones, determinista; ejemplos a mano ($0 \to 1$, $1 \to 10$, $7 \to 1000$, $23 \to 11000$); **todos** los $n < 4096$: resultado, forma canónica y cabezal de vuelta en $x=0$; los invariantes paso a paso en cada configuración ($n < 1024$); el verificador atrapa una máquina mal escrita; el acarreo es un ciclo de exactamente $t+1$ configuraciones en `inc`; forma canónica; 5000 incrementos encadenados, todos los intermedios correctos |
| `TestCostoExacto` | 5 | $2t + 2$ exacto para todo $n < 8192$; $t(n) = \nu_2(n+1)$; peor caso $2k+2$ único en cada longitud ($k \le 12$); el máximo entre los primeros $m$ es $2\lfloor\log_2 m\rfloor + 2$; al duplicar $m$ el máximo sube exactamente 2 |
| `TestPotencial` | 8 | $\Phi_0 = 0$ y $\Phi \ge 0$; **amortizado exactamente 4** en cada incremento ($n < 8192$); suma telescópica $= 4m - 2\,\mathrm{popcount}(m)$ para cada $m \le 3000$ en una corrida; con $m = 2^{16}$; agregado ($\sum t = m - \mathrm{popcount}(m)$; cambios de bit $= \sum\lfloor m/2^i\rfloor$ y pasos $= 2\times$ cambios); contabilidad (saldo $= 2\cdot\#1 \ge 0$); la cota ingenua es $> 8$ veces peor |
| `TestCotaMinima` | 2 | la máquina está exactamente a $+2$ de $2t$ en todo $n < 4096$; el cabezal llega exactamente hasta el bit $t$ y recorre $\ge 2t$ celdas |
| `TestErrores` | 7 | `SIN_RETORNO` da resultados correctos en incrementos aislados ($n < 4096$) y falla en el encadenado; `SIN_DESBORDE` falla en exactamente $1, 3, 7, \dots, 4095$ ($n<4096$) y en los 20 números $2^k - 1$ de hasta 20 bits; no lo ve un lote de 2000 al azar (con probabilidad calculada); lo ve el encadenado en el 2.º incremento; la máquina correcta pasa todas las baterías |

Una de las pruebas falló al escribirla, por un **error mío de cálculo** y no de la máquina: yo había afirmado que con $n$ de 20 bits la probabilidad de caer en el caso malo era $2^{-20}$, pero "todo unos" se da con *cualquier* longitud ($1, 3, 7, \dots$): son 20 números malos y la probabilidad es $20/2^{20}$. Con 20 000 muestras y la semilla fijada, la máquina se atascó. Se corrigió la afirmación (y la prueba ahora verifica los 20 casos malos exactos y calcula la probabilidad del lote). Es el mismo asunto del ejercicio: casos raros que no son tan raros como uno cree.

---

## 8. Qué se lleva de este ejercicio

1. **Hay que diseñar la máquina y demostrarla.** Un invariante ($V + 2^i = n + 1$) da la correctitud parcial; dos potenciales (distancia al borde) dan la terminación; es la forma de la conferencia 3 sobre un modelo de cómputo de la conferencia 1.
2. **Un incremento cuesta $2t + 2$** y el peor caso es $\Theta(\log m)$; $m$ incrementos cuestan **exactamente $4m - 2\,\mathrm{popcount}(m)$**: $\Theta(m)$, un logaritmo menos que la cota ingenua.
3. **El potencial $\Phi = 2\cdot\#1$ es la deuda**: cada 1 es una deuda de 2 pasos. Amortizado exactamente 4, y los tres métodos (agregado, contabilidad, potencial) dan la misma cuenta.
4. **La cota mínima por incremento es $2t$**: llegar al bit que cambia y volver. La máquina está a $+2$ de ella; el total $\Theta(m)$ es óptimo.
5. **"Volviendo a él al terminar" no es decoración.** Sin esa parte del contrato la máquina pasa todas las pruebas de incrementos aislados y falla en el escenario de la pregunta.

---

## Archivos de esta carpeta

| archivo | contenido |
|---|---|
| `ejercicio-04.md` | este documento |
| `ej04_turing.py` | el simulador de máquinas de Turing de una cinta; `INCREMENTAR` y las variantes incorrectas `SIN_RETORNO` y `SIN_DESBORDE`; las fórmulas ($2t+2$, $4m - 2\,\mathrm{popcount}(m)$, $\Phi$); el gancho que vigila los invariantes en cada paso. `python3 ej04_turing.py` imprime la traza de la sección 1 y la tabla de la sección 4.2 |
| `ej04_test.py` | las 30 pruebas. `python3 -m unittest ej04_test -v` |
| `ej04_figuras.py` | genera las cuatro figuras (`python3 ej04_figuras.py`; necesita `matplotlib`) |
| `ej04_fig1_maquina.png` | figura 1: diagrama de estados |
| `ej04_fig2_ejecucion.png` | figura 2: un incremento paso a paso |
| `ej04_fig3_costos.png` | figura 3: costos, potencial y total |
| `ej04_fig4_errores.png` | figura 4: qué ven las pruebas |
