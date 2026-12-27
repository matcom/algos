# Ejercicio 7: dos candidatos y un atajo

## Enunciado

> **Dos candidatos y un atajo** (capítulo 3). El ejercicio 2 del capítulo 3
> generaliza Boyer-Moore con $k - 1$ candidatos. Toma $k = 3$: dos candidatos con su
> contador, para los elementos que aparecen más de $n/3$ veces. Escribe la versión
> correcta, con la segunda pasada, y la versión atajo que devuelve los candidatos con
> contador positivo sin verificarlos. Compáralas contra un oráculo que cuenta, con
> varios generadores de pruebas: alfabetos de 2, 3 y 5 símbolos, un elemento plantado
> más de $n/3$ veces y dos elementos plantados. Mide el porcentaje de fallos de cada
> versión con cada generador. ¿Qué generador no atrapa al atajo, y qué parte de la
> demostración lo explica? ¿Atrapa aquí el alfabeto binario al atajo? Mide con
> arreglos chicos ($n$ al azar entre 1 y 15) y con $n = 1000$. ¿Depende la respuesta
> de $n$? Explícalo con la demostración, y compara con lo que pasaba con el binario
> en el capítulo 3, §5.

## Algoritmo

Hay a lo sumo dos candidatos con su contador. Si llega un candidato, sube su contador. Si hay un lugar libre, el elemento nuevo entra como candidato. Si no, bajan los dos contadores y el que llega a 0 sale. La versión correcta cuenta de nuevo los candidatos en una segunda pasada. El atajo los devuelve sin verificar.

Código: [ejercicio_07.py](codigo/ejercicio_07.py).

## Comprobación

Salida de `python codigo/ejercicio_07.py`:

```text
n al azar entre 1 y 15 (10000 arreglos por generador)
     generador  correcta    atajo
    2 símbolos      0.0%    34.6%
    3 símbolos      0.0%    36.4%
    5 símbolos      0.0%    50.3%
    1 plantado      0.0%    48.6%
   2 plantados      0.0%     0.0%

n = 1000 (1000 arreglos por generador)
     generador  correcta    atajo
    2 símbolos      0.0%     0.0%
    3 símbolos      0.0%    48.0%
    5 símbolos      0.0%   100.0%
    1 plantado      0.0%    65.3%
   2 plantados      0.0%     0.0%

invariante: se cumple en 22881 prefijos
```

![Porcentaje de fallos del atajo según el generador y el tamaño.](figuras/ejercicio-07.png)

## Demostraciones y análisis

### Qué representan los contadores

Después de procesar un prefijo, sus elementos se pueden repartir en ternas canceladas de **tres símbolos distintos** y un resto con las copias indicadas por los contadores positivos de, como máximo, dos candidatos.

**Inicialización.** El prefijo vacío no tiene ternas ni candidatos.

**Mantenimiento.** Si el nuevo símbolo ya está en el resto, añadimos una copia. Si es nuevo y hay sitio, abrimos un contador en uno. Si ya hay dos símbolos distintos y llega un tercero, retiramos una copia de cada candidato y formamos con la nueva una terna. Borramos los contadores que lleguen a cero. Esto conserva la partición.

**Conclusión.** Hay a lo sumo $\lfloor n/3\rfloor$ ternas y cada una quita como máximo una copia de cada símbolo. Todo valor con frecuencia estrictamente mayor que $n/3$ sobrevive. La implicación inversa falla. En $[a,a,b]$ sobreviven ambos, pero solo $a$ aparece más de una vez. La segunda pasada conserva exactamente a los que cumplen $3f>n$.

El verificador descuenta el resto y comprueba que queden $3t$ copias, ninguna con multiplicidad mayor que $t$. Esto basta para formar las ternas. Si $t>0$, se quita una copia de los tres símbolos más frecuentes. Hay al menos tres, y todos los que tenían $t$ copias están entre ellos. Quedan $3(t-1)$ copias con multiplicidades a lo sumo $t-1$. Se repite hasta cero.

### Qué pruebas descubren el error

**Dos valores plantados.** Ambos superan el umbral y deben sobrevivir. Ocupan los dos puestos y no queda lugar para un falso positivo. El atajo siempre acierta en este generador. Con un solo valor plantado el otro puesto sí puede contener un falso positivo.

**Alfabeto binario.** No se forma ninguna terna. El atajo devuelve todo símbolo presente y falla cuando el menos frecuente aparece entre $1$ y $\lfloor n/3\rfloor$ veces. Si las elecciones son uniformes e independientes, por simetría

```math
\Pr(\text{fallo})=\frac{2}{2^n}\sum_{j=1}^{\lfloor n/3\rfloor}\binom{n}{j}.
```

Para $n$ uniforme entre 1 y 15, la media teórica es $34{,}29$ % y se observó $34{,}6$ %. Para $n=1000$ la probabilidad es aproximadamente $2{,}14\cdot10^{-26}$. Ver cero fallos en mil ensayos es esperable. En cambio, con un candidato y umbral $n/2$ se cancelan pares distintos. En binario el contador final es la diferencia absoluta de frecuencias. Si es positivo hay mayoría y si es cero hay empate.

### Costo y cota mínima

Cada pasada visita $n$ posiciones con trabajo constante por posición y termina al agotar el arreglo. El tiempo es $\Theta(n)$ y el espacio auxiliar, $O(1)$. Para ver la cota inferior, tomemos $\lfloor n/3\rfloor$ copias de $a$ y el resto de $b$. Si queda un $b$ sin leer, cambiarlo por $a$ hace que $a$ cruce el umbral sin alterar las lecturas. Hay que consultar al menos $n-\lfloor n/3\rfloor$ posiciones en esa entrada.
