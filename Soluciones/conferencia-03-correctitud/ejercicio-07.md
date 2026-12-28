# Ejercicio 7 - La búsqueda binaria que no termina


> Escribe la búsqueda binaria con el invariante de la sección 1. Después cambia
> `lo = mid + 1` por `lo = mid`, encuentra una entrada donde no termina y di en qué paso
> deja de bajar el potencial `hi - lo`.

## La búsqueda binaria y su demostración

Contrato. Precondición: `A` está ordenado de menor a mayor. Postcondición: devuelve una
posición `m` con `A[m] == x`, o `-1` si `x` no está.

```python
def busqueda_binaria(A, x):
    lo, hi = 0, len(A)
    # invariante: si x está en A, está en A[lo:hi]
    while lo < hi:
        m = (lo + hi) // 2
        if A[m] == x:
            return m
        if x < A[m]:
            hi = m
        else:
            lo = m + 1
    return -1
```

**Invariante:** si `x` está en `A`, está en `A[lo:hi]`.

- *Inicialización.* Al principio `A[lo:hi]` es `A` entero.
- *Mantenimiento.* Supongamos que vale y que la vuelta no termina con `return m`, así
  que `A[m] != x`. Si `x < A[m]`, como `A` está ordenado, todo `A[j]` con `j >= m` es
  al menos `A[m] > x`, así que `x` no está en `A[m:hi]`; si estaba en `A[lo:hi]`, está
  en `A[lo:m]`, que es lo que deja `hi = m`. Si `x > A[m]`, por lo mismo `x` no está en
  `A[lo:m+1]`, y está en `A[m+1:hi]`, que es lo que deja `lo = m + 1`.
- *Conclusión.* Si se sale por `return m`, la respuesta es correcta porque `A[m] == x`.
  Si se sale del ciclo, `lo >= hi`, así que `A[lo:hi]` es vacío, y por el invariante
  `x` no está: `-1` es correcto.

Eso es la correctitud parcial.

**Potencial:** $\Phi = $ `hi - lo`. Es entero, y dentro del ciclo es positivo. Como
`lo <= m < hi` (porque `m` es el piso del promedio y `lo < hi`), en cada vuelta que no
termina pasa una de dos cosas: `hi` baja a `m < hi`, o `lo` sube a `m + 1 > lo`. En las
dos $\Phi$ baja al menos 1, así que hay a lo sumo `len(A)` vueltas. De hecho queda en a
lo sumo la mitad, y por eso son $O(\log n)$, pero para la terminación basta con que
baje.

## El cambio

Con `lo = m` en vez de `lo = m + 1`, el invariante **sigue valiendo**: si `x > A[m]`,
`x` está en `A[m+1:hi]`, que está dentro de `A[m:hi]`. La correctitud parcial no se
rompe. Lo que se rompe es el potencial.

Si `hi - lo >= 2`, entonces `m = (lo + hi) // 2 >= lo + 1 > lo`, y `lo = m` sigue
subiendo. El problema es cuando **`hi - lo == 1`**: ahí `m = lo`, y si `x > A[m]` la
asignación `lo = m` no cambia nada. El estado es exactamente el mismo que antes de la
vuelta, y el ciclo se repite para siempre.

La entrada más chica es `A = [1]`, `x = 2`: `lo = 0`, `hi = 1`, `m = 0`, `A[0] = 1 < 2`,
`lo = 0`, y otra vez. Una un poco más grande, para ver cómo se llega a ese estado:

```python
def traza_rota(A, x, pasos):
    lo, hi = 0, len(A)
    for _ in range(pasos):
        m = (lo + hi) // 2
        print(f"  lo={lo} hi={hi} m={m} A[m]={A[m]}  potencial hi-lo={hi - lo}")
        if A[m] == x:
            return
        if x < A[m]:
            hi = m
        else:
            lo = m                      # el cambio

traza_rota([1, 3, 5, 7, 9], 6, 5)
```

```
  lo=0 hi=5 m=2 A[m]=5  potencial hi-lo=5
  lo=2 hi=5 m=3 A[m]=7  potencial hi-lo=3
  lo=2 hi=3 m=2 A[m]=5  potencial hi-lo=1
  lo=2 hi=3 m=2 A[m]=5  potencial hi-lo=1
  lo=2 hi=3 m=2 A[m]=5  potencial hi-lo=1
```

El potencial baja de 5 a 3 y de 3 a 1, y en la vuelta con `hi - lo = 1` y
`x > A[lo]` (aquí $6 > 5$) deja de bajar. Esa es la vuelta en la que falla el paso de
la demostración de terminación: `lo = m` con `m = lo` no es una subida.

## Exactamente cuándo se cuelga

Se puede decir más. La versión rota se cuelga **si y solo si `x` no está en `A` y
`x > A[0]`**.

- Si `x` está, el invariante (que sigue valiendo) dice que está en `A[lo:hi]`. Cuando
  se llega a `hi - lo = 1`, el único candidato es `A[lo]`, así que `A[lo] == x` y la
  vuelta termina con `return`. Antes de eso, el potencial sí baja.
- Si `x < A[0]`, nunca se ejecuta `lo = m` (siempre `x < A[m]`), solo `hi = m`, y eso
  sí baja el potencial. Termina con `-1`.
- Si `x` no está y `x > A[0]`, el intervalo se achica hasta `hi - lo = 1` con
  `A[lo] < x`, y ahí se queda.

Lo comprobé con un tope de vueltas, sobre arreglos de largo 1 a 11 y todos los valores
de `x` relevantes:

```python
def busqueda_binaria_rota(A, x, max_vueltas=1000):
    lo, hi, vueltas = 0, len(A), 0
    while lo < hi:
        vueltas += 1
        if vueltas > max_vueltas:
            return "no termina"
        m = (lo + hi) // 2
        if A[m] == x:
            return m
        if x < A[m]:
            hi = m
        else:
            lo = m
    return -1

casos = colgadas = 0
for n in range(1, 12):
    A = list(range(1, 2 * n, 2))                 # 1, 3, 5, ...
    for x in range(0, 2 * n + 2):
        r = busqueda_binaria_rota(A, x)
        cuelga = r == "no termina"
        assert cuelga == (x not in A and x > A[0])
        if not cuelga:
            assert r == busqueda_binaria(A, x)
        casos += 1
        colgadas += cuelga
print(casos, "casos,", colgadas, "se cuelgan, la caracterización vale en todos")
```

```
154 casos, 77 se cuelgan, la caracterización vale en todos
```

La mitad de los casos se cuelga, y aun así una batería de pruebas que solo busque
valores que están en el arreglo no lo vería nunca. Es la lección de la sección 1:
correctitud parcial y terminación son dos demostraciones distintas, y este cambio
rompe una sin tocar la otra.
