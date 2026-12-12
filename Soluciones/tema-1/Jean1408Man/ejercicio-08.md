# Ejercicio 8: los elementos que aparecen más de n/3 veces

## Enunciado

★★ El elemento que aparece más de $n/3$ veces. Generaliza Boyer-Moore con dos candidatos,
enuncia el invariante reforzado y demuéstralo. Después escribe la versión que devuelve los
candidatos con contador positivo sin verificarlos, y busca un generador de pruebas que no la
atrape. Cuidado: el análogo del generador binario de la conferencia 3 sí la atrapa. (C3)

## Respuesta corta

- **Algoritmo:** una pasada con dos candidatos $c_1, c_2$ y dos contadores $k_1, k_2$. Un valor
  igual a un candidato vivo suma 1 a su contador. Un valor nuevo ocupa un lugar libre si lo
  hay. Si no hay lugar libre, el valor nuevo y una copia de cada candidato se **descartan
  juntos**: los dos contadores bajan 1. Después, una segunda pasada cuenta los dos
  candidatos y se queda con los que aparecen más de $n/3$ veces.
- **Invariante reforzado:** el prefijo procesado se parte en $k_1$ copias de $c_1$, $k_2$ copias
  de $c_2$ y grupos de **tres valores distintos**, y $c_1 \ne c_2$ cuando los dos contadores son
  positivos. Consecuencia: un valor que no es candidato vivo aparece a lo sumo una vez por
  grupo, es decir, a lo sumo $t/3$ veces en un prefijo de largo $t$.
- **Costo:** dos pasadas, tiempo $O(n)$ y memoria $O(1)$.
- **El atajo sin verificar** nunca omite una respuesta, pero puede devolver de más. El
  contraejemplo más chico es `A A B`: devuelve A y B, pero B aparece 1 vez, que no es más que
  $3/3$.
- **Un generador que no lo atrapa:** plantar **dos** ganadores, cada uno $\lfloor n/3 \rfloor + 1$
  veces, y rellenar con lo que sea. Con dos ganadores, los dos lugares de candidato quedan
  ocupados por ganadores y no queda lugar para un falso positivo. El generador de **3
  símbolos**, que es el análogo del binario, sí lo atrapa en el 36 % de los casos.

## Modelo

- **Entrada:** un arreglo $A$ de $n \ge 0$ elementos que solo se pueden comparar por
  igualdad (no hay orden ni hash).
- **Salida:** el conjunto de valores que aparecen más de $n/3$ veces, es decir, los $y$ con
  $3 \cdot \#y > n$. Tiene a lo sumo 2 elementos, porque tres valores con más de $n/3$
  apariciones cada uno sumarían más de $n$.
- **Costo:** comparaciones de igualdad y memoria extra, que debe ser $O(1)$.

## Algoritmo

```python
def dos_candidatos(A):
    c1 = c2 = None
    k1 = k2 = 0
    for x in A:
        if k1 > 0 and x == c1:
            k1 += 1
        elif k2 > 0 and x == c2:
            k2 += 1
        elif k1 == 0:
            c1, k1 = x, 1
        elif k2 == 0:
            c2, k2 = x, 1
        else:                       # x, c1 y c2 son tres valores distintos
            k1 -= 1
            k2 -= 1
    return (c1, k1), (c2, k2)

def tercio(A):
    (c1, _), (c2, _) = dos_candidatos(A)
    return {c for c in (c1, c2) if c is not None and 3 * A.count(c) > len(A)}
```

Un candidato es **vivo** si su contador es positivo. La implementación completa está en
[`codigo/ej08_tercio.py`](codigo/ej08_tercio.py).

## El invariante reforzado

Sea $A[0..t-1]$ el prefijo procesado después de $t$ iteraciones.

> **Invariante $I$.**
> 1. $k_1 \ge 0$ y $k_2 \ge 0$.
> 2. Si $k_1 > 0$ y $k_2 > 0$, entonces $c_1 \ne c_2$.
> 3. Los $t$ elementos del prefijo se pueden repartir en $k_1$ copias de $c_1$, $k_2$ copias de $c_2$ y $g$ **grupos de tres valores distintos entre sí**. En particular, $t = k_1 + k_2 + 3g$.

**Por qué "reforzado".** Lo que queremos al final es "todo valor que aparece más de $n/3$ veces
es candidato vivo". Esa frase sola no se puede demostrar por inducción: si se cumple para un
prefijo, no alcanza para saber qué pasa al agregar un elemento. La parte 3 dice **de dónde** sale
cada aparición de cada valor, y eso sí se mantiene paso a paso. La parte 2 es la que garantiza que
los grupos tengan tres valores distintos.

**Inicialización.** Con $t = 0$: $k_1 = k_2 = 0$, la parte 2 no dice nada y el prefijo vacío se
reparte en cero copias y $g = 0$ grupos.

**Mantenimiento.** Sea $x = A[t]$ y supongamos $I$ para el prefijo de largo $t$. Hay cinco casos,
uno por rama:

1. **$k_1 > 0$ y $x = c_1$:** $x$ es una copia más de $c_1$, y $k_1$ sube 1. Las partes 1 y 2 no
   cambian.
2. **$k_2 > 0$ y $x = c_2$:** igual, con $c_2$.
3. **$k_1 = 0$:** el reparto tenía cero copias de $c_1$, y ahora $c_1 = x$ con una copia, la de $x$.
   Para la parte 2: si $k_2 > 0$, la rama 2 no se tomó, así que $x \ne c_2$.
4. **$k_1 > 0$ y $k_2 = 0$:** igual con $c_2 = x$. Para la parte 2: la rama 1 no se tomó, así que
   $x \ne c_1$.
5. **$k_1 > 0$, $k_2 > 0$, $x \ne c_1$ y $x \ne c_2$:** por la parte 2, $c_1 \ne c_2$, así que $x$,
   $c_1$ y $c_2$ son **tres valores distintos**. Se forma un grupo nuevo con $x$, una de las $k_1$
   copias de $c_1$ y una de las $k_2$ copias de $c_2$. Quedan $k_1 - 1 \ge 0$ y $k_2 - 1 \ge 0$
   copias, que es lo que hace el código. La parte 2 sigue valiendo porque $c_1$ y $c_2$ no cambian.

En los cinco casos se cumple $I$ para el prefijo de largo $t + 1$. $\square$

La figura muestra el reparto en un ejemplo:

![El arreglo A A B C A A D B B A con el papel de cada elemento al terminar: tres copias de A como c1, una copia de B como c2, y dos grupos de tres valores distintos. Abajo, el estado de los candidatos después de cada elemento.](codigo/figuras/ej08_particion.svg)

**Conclusión.** De la parte 3 sale la consecuencia que buscamos.

> **Teorema.** Si un valor $y$ aparece más de $n/3$ veces en $A$, al terminar es un candidato vivo: $y = c_1$ con $k_1 > 0$, o $y = c_2$ con $k_2 > 0$.

*Demostración.* Supongamos que $y$ no es candidato vivo. En el reparto de la parte 3, ninguna de
las copias de candidatos vivos es $y$, y los candidatos con contador 0 no aportan copias. Entonces
cada aparición de $y$ está en un grupo, y cada grupo tiene **a lo sumo una** aparición de $y$,
porque sus tres valores son distintos. Así que $y$ aparece a lo sumo $g$ veces, y
$g = (n - k_1 - k_2)/3 \le n/3$. Contradicción. $\square$

Por eso la segunda pasada basta: los valores buscados están entre $c_1$ y $c_2$, y contar cuántas
veces aparece cada uno decide cuáles son. `tercio` es correcta.

En el ejemplo de la figura, $n = 10$: A aparece 5 veces y es la única respuesta. B es candidato
vivo pero aparece 3 veces, y $3 \cdot 3 = 9$ no es mayor que $10$. La segunda pasada lo descarta.

## Costo

- **Primera pasada:** a lo sumo 2 comparaciones de igualdad por elemento, $2n$ en total.
- **Segunda pasada:** 2 comparaciones por elemento, $2n$ en total.
- **Memoria:** dos candidatos, dos contadores y dos contadores para la verificación: $O(1)$.

Tiempo $O(n)$ y memoria $O(1)$. No se puede en $o(n)$: un algoritmo que no mira algún
elemento no sabe si ese elemento hace que un valor pase de $n/3$.

## El atajo: devolver los candidatos vivos sin verificar

```python
def tercio_atajo(A):
    (c1, k1), (c2, k2) = dos_candidatos(A)
    return {c for c, k in ((c1, k1), (c2, k2)) if k > 0}
```

**La mitad correcta.** Por el teorema, todo valor que aparece más de $n/3$ veces es candidato
vivo, así que el atajo **nunca omite** una respuesta.

**La mitad falsa.** Un candidato vivo no tiene por qué aparecer más de $n/3$ veces. El
contraejemplo más chico, encontrado probando todos los arreglos sobre $\{A, B, C\}$ por largo
creciente, es `A A B`. No hay grupos, y los contadores son $k_1 = 2$ y $k_2 = 1$. El atajo devuelve
$\{A, B\}$, pero B aparece una vez, y $3 \cdot 1 = 3$ no es mayor que $3$.

### Qué generadores de pruebas lo atrapan

Comparamos el atajo y la versión con verificación contra un oráculo que cuenta todo, con 4000
arreglos de largo 1 a 15 por generador:

```
               generador    atajo  con verificación
 dos ganadores plantados     0.0%              0.0%
     un ganador plantado    47.6%              0.0%
                 binario    34.5%              0.0%
              3 símbolos    36.0%              0.0%
              5 símbolos    49.8%              0.0%
```

![Porcentaje de arreglos que atrapan el atajo, según el generador. Solo el de dos ganadores plantados no lo atrapa nunca.](codigo/figuras/ej08_fallos.svg)

**El generador que no lo atrapa** planta dos valores distintos, cada uno $\lfloor n/3 \rfloor + 1$
veces, y rellena el resto al azar. Hace falta $n \ge 4$ para que quepan los dos.

> **Proposición.** Si dos valores aparecen más de $n/3$ veces, el atajo devuelve exactamente esos dos.

*Demostración.* Por el teorema, los dos son candidatos vivos. Solo hay dos lugares de candidato,
así que no queda ninguno para otro valor. $\square$

Este generador es el análogo del generador de "mayoría plantada" para Boyer-Moore con un
candidato, pero aquí hay que plantar **dos** respuestas. Con una sola, el segundo lugar queda
libre, puede quedar ocupado por un valor del relleno con contador positivo, y el atajo falla en
casi la mitad de los casos.

**Por qué el análogo del generador binario sí lo atrapa.** Con un solo candidato y dos
símbolos, el contador final es exactamente la diferencia entre las dos cuentas, así que
"contador positivo" equivale a "mayoría", y el atajo de un candidato es correcto sobre
alfabetos binarios. El análogo con dos candidatos son **3 símbolos**, y la equivalencia se
pierde. Si al final $c_1$ y $c_2$ son dos de los tres símbolos y el tercero no es candidato, el
reparto da

$$
\#c_2 = k_2 + g \quad\text{y}\quad \frac{n}{3} = g + \frac{k_1 + k_2}{3},
$$

así que $\#c_2 > n/3$ equivale a $2k_2 > k_1$, y eso no lo garantiza $k_2 > 0$. En `A A B` es
$k_1 = 2$ y $k_2 = 1$: $2 \cdot 1 > 2$ es falso. Con un contador, ser más que el otro símbolo
era lo mismo que ser mayoría. Con dos contadores, ser más que el tercer símbolo no es lo mismo
que pasar de $n/3$. El generador binario también atrapa el atajo, por la misma razón: con dos
símbolos nunca se forma un grupo, los contadores son las cuentas, y "contador positivo" solo
significa "aparece".

**La lección es la de siempre.** La hipótesis del teorema es "si $y$ aparece más de $n/3$ veces".
Lo que esa hipótesis no cubre son los lugares de candidato **que no ocupa una respuesta**, y ahí
es donde el atajo falla. Un generador de pruebas tiene que producir arreglos con menos de dos
respuestas.

## Casos de prueba

[`codigo/ej08_tercio.py`](codigo/ej08_tercio.py) comprueba con `assert`:

1. **Invariante vigilado:** en 3000 arreglos al azar (largo hasta 40, alfabetos de 2, 3, 4 y 10
   símbolos) y 1000 por generador, después de cada elemento se comprueban las tres partes de $I$:
   contadores no negativos, $c_1 \ne c_2$ si los dos están vivos, y que el prefijo se reparte
   exactamente en las copias y los grupos (que tienen tres valores distintos). También se
   comprueba la consecuencia: todo valor que no es candidato vivo aparece a lo sumo $g \le t/3$
   veces.
2. **Contra el oráculo:** `tercio` coincide con contar todo en todos esos arreglos.
3. **La proposición:** con dos ganadores plantados, el atajo coincide con el oráculo.
4. **El atajo:** la tabla de arriba y el contraejemplo mínimo.

Salida del script para algunos arreglos chicos:

```
contraejemplo mínimo del atajo: AAB
      AAB: candidatos (A, 2), (B, 1); atajo ['A', 'B'], correcto ['A']
      ABC: candidatos (A, 0), (B, 0); atajo [], correcto []
     AABC: candidatos (A, 1), (B, 0); atajo ['A'], correcto ['A']
     ABAB: candidatos (A, 2), (B, 2); atajo ['A', 'B'], correcto ['A', 'B']
    AABBC: candidatos (A, 1), (B, 1); atajo ['A', 'B'], correcto ['A', 'B']
   AABBCC: candidatos (A, 0), (B, 0); atajo [], correcto []
```

Para reproducir los resultados y las figuras:

```bash
python3 codigo/ej08_tercio.py
python3 codigo/ej08_figuras.py
```

## Conclusión

- **Algoritmo:** dos candidatos con contadores. Cuando llega un tercer valor distinto, se
  descartan juntos tres valores distintos.
- **Invariante reforzado:** el prefijo se reparte en copias de los candidatos vivos y grupos de
  tres valores distintos, con $c_1 \ne c_2$ si los dos están vivos. Un valor que no es candidato
  vivo aparece a lo sumo una vez por grupo, es decir, a lo sumo $n/3$ veces.
- **Costo:** dos pasadas, $O(n)$ tiempo y $O(1)$ memoria.
- **El atajo sin verificar** nunca omite respuestas, pero da falsos positivos (`A A B`). Un
  generador que planta dos ganadores no lo atrapa nunca, porque no deja ningún lugar de
  candidato libre. El generador de 3 símbolos, análogo del binario, sí lo atrapa, porque con
  dos contadores "contador positivo" ya no equivale a "aparece más de $n/3$ veces".
