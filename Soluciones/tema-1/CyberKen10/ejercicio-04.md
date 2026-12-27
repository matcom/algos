# Ejercicio 4: el contador en la cinta

## Enunciado

> **El contador en la cinta** (capítulos 1 y 4). Vuelve a la máquina de Turing del
> ejercicio 7 del capítulo 1, que suma 1 a un número binario con el cabezal en el bit
> menos significativo. Demuestra con un potencial que $m$ incrementos desde 0 cuestan
> $O(m)$ pasos en total, aunque uno solo pueda costar $\Theta(\log m)$. Di qué deuda
> mide tu potencial, y comprueba que el potencial termina al menos donde empezó.

## Algoritmo

La máquina tiene dos estados de trabajo. En `sumar` cambia cada 1 por 0 y avanza hacia los bits más significativos, hasta encontrar un 0 o un blanco, donde escribe 1. En `volver` regresa hasta pasarse del bit menos significativo y da un paso atrás. La tabla de transiciones es `DELTA`, en el código.

Código: [ejercicio_04.py](codigo/ejercicio_04.py).

## Comprobación

Salida de `python codigo/ejercicio_04.py`:

```text
primeros incrementos:
     0 → 1       2 pasos
     1 → 10      4 pasos
    10 → 11      2 pasos
    11 → 100     6 pasos
   100 → 101     2 pasos
   101 → 110     4 pasos
   110 → 111     2 pasos
   111 → 1000    8 pasos

       m     total  total/m  el más caro
      10        36    3.600            8
     100       394    3.940           14
    1000      3988    3.988           20
   10000     39990    3.999           28
  100000    399988    4.000           34
potencial: costo amortizado entre 4 y 4; empieza en 0 y termina en 12
```

![Pasos de los primeros 128 incrementos y su promedio acumulado.](figuras/ejercicio-04.png)

## Demostraciones y análisis

### Qué hace la máquina

Sea $t$ la cantidad de unos consecutivos al final del número. Tras $j$ pasos de acarreo, los $j$ unos ya visitados son ceros, los bits de la izquierda siguen intactos y el cabezal apunta al siguiente bit. Es cierto para $j=0$ y la transición sobre un $1$ lo conserva. Tras $t$ pasos se encuentra un cero o un blanco. Se escribe un uno y se cambia al estado de regreso.

El cambio numérico es $2^t-\sum_{i=0}^{t-1}2^i=1$. En el regreso, la máquina recorre los $t$ ceros recién escritos sin alterarlos y, al leer el blanco derecho, retrocede hasta el bit menos significativo. Ambas fases terminan porque el sufijo y el camino de regreso son finitos. El costo exacto es

```math
c(t)=\underbrace{t+1}_{\text{acarreo y escritura}}+
\underbrace{t+1}_{\text{regreso y ajuste}}=2t+2.
```

Así, $10\to11$ cuesta dos pasos y $111\to1000$ cuesta ocho.

### Potencial y deuda

Sea $w(b)$ la cantidad total de unos de la representación de $b$. Tomamos $\Phi(b)=2w(b)$. Cada uno guarda dos unidades para cuando lo alcance un acarreo. Una paga el paso que lo borra y otra el paso de vuelta por el cero que deja. Contamos todos los unos porque un bit interior también puede formar parte de un sufijo futuro.

En un incremento desaparecen $t$ unos y aparece uno. Por tanto,

```math
\Delta\Phi=2(1-t),\qquad \widehat c=(2t+2)+2(1-t)=4.
```

El potencial inicial es cero y el final es $2w(m)\ge0$. Al sumar, los potenciales intermedios se cancelan y queda

```math
T(m)=4m+\Phi(0)-\Phi(m)=4m-2w(m)\le4m.
```

Para $m=100\ 000$ la representación final contiene seis unos. De ahí los $399\ 988$ pasos de la medición. Como cada incremento cuesta al menos dos pasos, $2m\le T(m)\le4m$. El total es $\Theta(m)$, óptimo en orden si se deben realizar los $m$ incrementos.

### Peor incremento y espacio

Para encontrar $t$ unos finales hacen falta al menos $2^t-1$ como valor previo. Entre los primeros $m\ge1$ incrementos, el mayor $t$ alcanzable es $\lfloor\log_2 m\rfloor$, justo antes de escribir la mayor potencia de dos que no supera $m$. El máximo exacto es $2\lfloor\log_2 m\rfloor+2$ pasos. Un solo incremento puede costar $\Theta(\log m)$ y la cinta ocupa $\Theta(\log(m+1))$ celdas.
