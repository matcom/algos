# Ejercicio 8 - Cuando el amortizado no alcanza


> Da una aplicación donde una estructura con $O(1)$ amortizado por operación no sirve
> y hace falta $O(1)$ en el peor caso por operación. Explica qué se rompe.

## Una aplicación: procesar audio en tiempo real

Un programa de audio (un sintetizador, un efecto de guitarra, una llamada) recibe la
señal en bloques. A 48 000 muestras por segundo y con bloques de 256 muestras, el
sistema operativo le pide un bloque nuevo cada $256 / 48\,000 \approx 5{,}3$
milisegundos, y si el bloque no está listo a tiempo se oye un chasquido. No importa
cuánto tarde en promedio: importa que **ningún** bloque llegue tarde.

Supongamos que el programa guarda las muestras procesadas en un arreglo dinámico con
`append` (por ejemplo, para grabar). `append` es $O(1)$ amortizado, y en total el
programa hace menos de 3 escrituras por muestra. Pero cada vez que el arreglo se
llena, un solo `append` copia todo lo grabado: después de un minuto son casi tres
millones de muestras, y la copia crece con la grabación. En algún momento esa copia
sola tarda más que los 5,3 milisegundos que hay para el bloque, ese bloque llega tarde
y se oye. Lo mismo pasa con un juego que
tiene 16,7 ms para cada cuadro a 60 por segundo, o con una interfaz que no puede
congelarse.

## Qué se rompe

El costo amortizado garantiza el **total** de cualquier secuencia:
$\sum c_i \le \sum \hat c_i$. No dice nada de una operación suelta. En el arreglo
dinámico, una operación puede costar $\Theta(n)$, y la garantía sigue siendo verdadera
porque las anteriores fueron baratas. La aplicación de tiempo real necesita otra
garantía, $\max_i c_i = O(1)$, y esa el análisis amortizado no la da ni la puede dar:
el potencial "ahorra" en las operaciones baratas justamente para gastar todo de golpe
en la cara.

Hay un segundo caso donde se rompe, aunque no haya plazos: cuando la estructura se usa
**persistentemente**, o con "deshacer". El análisis amortizado supone una sola secuencia
de operaciones donde cada estado se usa una vez. Si se puede volver a un estado viejo,
un adversario guarda el estado justo antes de una operación cara (el arreglo lleno, el
contador en $011\ldots1$) y la repite desde ahí una y otra vez. El potencial acumulado
en ese estado se gasta en la primera repetición, y las siguientes no tienen con qué
pagarse. Con $m$ repeticiones, el costo es $\Theta(mn)$.

## Cómo se arregla: repartir la mudanza

Para el arreglo, la idea es no mudar todo de golpe. Cuando el arreglo de capacidad
$\text{cap}$ se llena, se pide el bloque de $2\,\text{cap}$ pero no se copia nada
todavía. Cada `append` posterior escribe el elemento nuevo en el bloque nuevo y además
muda **dos** elementos viejos. La mudanza de $\text{cap}$ elementos termina después de
$\text{cap}/2$ appends, cuando el arreglo tiene $1{,}5\,\text{cap}$ elementos, antes de
que el bloque nuevo se llene. Mientras dura, leer la posición $i$ mira en el bloque
viejo si $i$ todavía no se mudó, y en el nuevo si ya se mudó.

Cada `append` cuesta a lo sumo 3 en el peor caso: una escritura y dos copias.

```python
class ArregloIncremental:
    def __init__(self):
        self.actual, self.tam = [None], 0
        self.viejo, self.migrados = None, 0       # mudanza en curso, si la hay

    def append(self, x):
        costo = 1
        if self.viejo is None and self.tam == len(self.actual):
            self.viejo, self.migrados = self.actual, 0
            self.actual = [None] * (2 * len(self.viejo))
        self.actual[self.tam] = x
        self.tam += 1
        if self.viejo is not None:                # mudar a lo sumo dos
            for _ in range(2):
                if self.migrados < len(self.viejo):
                    self.actual[self.migrados] = self.viejo[self.migrados]
                    self.migrados += 1
                    costo += 1
            if self.migrados == len(self.viejo):
                self.viejo = None
        return costo

    def __getitem__(self, i):
        if self.viejo is not None and self.migrados <= i < len(self.viejo):
            return self.viejo[i]
        return self.actual[i]

def append_duplicando(estado):                    # el arreglo de la conferencia
    cap, tam = estado
    costo = 1 + (tam if tam == cap else 0)
    return costo, (cap * 2 if tam == cap else cap, tam + 1)

m = 1_000_000
a = ArregloIncremental()
peor_inc = max(a.append(i) for i in range(m))
assert all(a[i] == i for i in range(m))
estado, peor_dup, total_dup = (1, 0), 0, 0
for _ in range(m):
    c, estado = append_duplicando(estado)
    peor_dup, total_dup = max(peor_dup, c), total_dup + c
print(f"{m:,} append. Duplicando: el más caro costó {peor_dup:,} "
      f"(promedio {total_dup / m:.2f}). Incremental: el más caro costó {peor_inc}.")
```

```
1,000,000 append. Duplicando: el más caro costó 524,289 (promedio 2.05). Incremental: el más caro costó 3.
```

Las dos estructuras hacen casi el mismo trabajo total. La diferencia está en cómo lo
reparten: la primera hace todo en un append, y la incremental lo reparte entre muchos.

Dos letras chicas. Primero, el código supone que pedir un bloque de memoria cuesta
$O(1)$; en Python `[None] * k` lo inicializa y cuesta $O(k)$, y en un sistema real hay
que pedirle al sistema memoria sin inicializar. Segundo, el arreglo incremental ocupa
hasta 3 veces lo necesario durante la mudanza (el bloque viejo más el nuevo), y su
acceso tiene una comparación más. Pasar de amortizado a peor caso casi siempre cuesta
algo así: más memoria, más complejidad y una constante más grande.
