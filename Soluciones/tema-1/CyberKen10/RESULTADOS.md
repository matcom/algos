# Tema 1 · Demostraciones, costos y cotas mínimas

Diseño y Análisis de Algoritmos · MatCom, 2026

[Índice de los doce ejercicios](README.md) · [Subproblema de ML](../../sub%20problema%20ML/TU-USUARIO/subproblema.md) · [Pruebas complementarias](verificar.py)

Cada solución conserva el enunciado, la descripción del algoritmo y las mediciones. La sección **Demostraciones y análisis** explica por qué funciona, cómo termina y qué cota se puede justificar en el modelo indicado. Se cuenta el costo del algoritmo sin las rutinas de verificación ni la creación de gráficas.

## Resultados

| Problema | Costo o resultado | Cota mínima o alcance |
|---|---|---|
| [01. Cola con dos pilas](ejercicio-01.md) | 21 operaciones de pila en la traza. $\Theta(1)$ amortizado. | $\Omega(m)$ para $m$ operaciones. |
| [02. Torneo](ejercicio-02.md) | $n+\lceil\log_2 n\rceil-2$ comparaciones en el peor caso. | Exacta, por adversario. |
| [03. Pila con mínimo](ejercicio-03.md) | $\Theta(1)$ en el peor caso para cada método. | Insertar y extraer el mínimo en otra estructura exige $\Omega(n\log n)$ comparaciones en alguna secuencia de $2n$ operaciones. |
| [04. Contador](ejercicio-04.md) | $4m-2w(m)$ pasos, donde $w$ cuenta los unos. | $\Theta(m)$ para los $m$ incrementos. |
| [05. Matriz](ejercicio-05.md) | $2n-1$ consultas para $n\ge1$ en el peor caso. | Exacta, por las dos antidiagonales. |
| [06. Mediana](ejercicio-06.md) | A lo sumo $\lceil\log_2(n+1)\rceil+1$. | Al menos $\lceil\log_2(2n)\rceil$ comparaciones binarias. |
| [07. Dos candidatos](ejercicio-07.md) | Dos pasadas, tiempo $\Theta(n)$ y espacio $O(1)$. | $\Omega(n)$ lecturas. |
| [08. Splay](ejercicio-08.md) | El lema da $O(n\log n)$. El teorema de acceso secuencial da $O(n)$. | Al menos $2n-2$ rotaciones para la secuencia desde el camino. |
| [09. Mezcla](ejercicio-09.md) | El atajo hace hasta $2n-2$ comparaciones y falla si $\max A<\max B$. | El mínimo en el peor caso de la mezcla correcta es $2n-1$. |
| [10. Pocos valores](ejercicio-10.md) | $O(n\log(k+1))$ comparaciones. | Se demuestra la expresión pedida y también $(n/2)\log_2 k$. |
| [11. Tutores](ejercicio-11.md) | Hasta $L$ propuestas y $O(n+m+L)$ tiempo con rangos de acceso constante. | Hay instancias con $\Omega(L)$ lecturas. |
| [12. Pico](ejercicio-12.md) | A lo sumo $2\lceil\log_2 n\rceil$ consultas. | Al menos $\lceil\log_2 n\rceil$ por adversario. |
| [ML. Aislamiento mínimo](../../sub%20problema%20ML/TU-USUARIO/subproblema.md) | Decisión NP-completa para dimensión variable. Razón golosa $H_n$. | Sin aproximación polinomial de factor $(1-\varepsilon)\ln n$ para $0<\varepsilon<1$ fijo, salvo que $\mathrm P=\mathrm{NP}$. |

## Reproducir las verificaciones

Desde la carpeta que contiene este archivo, con Python 3 y las aserciones activadas, se pueden ejecutar los siguientes comandos.

```bash
python verificar.py
python codigo/ejercicio_08.py --rangos
python "../../sub problema ML/TU-USUARIO/aislamiento_minimo.py"
```

Las pruebas complementarias recorren los doce ejercicios y el problema de aislamiento. Incluyen los casos límite, las familias de entradas usadas en las cotas, los empates y las 512 matrices binarias de incidencia de tamaño $3\times3$. Los archivos individuales conservan sus experimentos originales. Las figuras ya están incluidas. Para regenerarlas, se necesita `matplotlib` y la opción `--figuras` en los programas 04, 07, 08 y 10.

## Implementación y alcance

- La pila usa nodos enlazados para garantizar tiempo constante por operación en el modelo RAM.
- Los verificadores comprueban las condiciones matemáticas de cada ejercicio. En el análisis de splay se separan los rangos observados de la cota general.
- En el ejercicio 10 se conservan las mediciones de la lista y se añade una versión con árbol AVL. En el 11 se precalculan los rangos también al verificar parejas bloqueantes.
- Los experimentos de aislamiento usan los datos sintéticos del programa. La prueba de dificultad y la razón de aproximación son independientes de esos datos.

## Referencias

- MatCom. [Resumen de la Parte I](https://github.com/matcom/algos/blob/main/Lectures/2026/tema-1/resumen.md). Enunciados y modelos del tema.
- R. E. Tarjan (1985). [Sequential access in splay trees takes linear time](https://doi.org/10.1007/BF02579253). *Combinatorica*, 5, 367–378.
- I. Dinur y D. Steurer (2014). [Analytical Approach to Parallel Repetition](https://www.dsteurer.org/paper/productgames.pdf), corolario 1.5. STOC.
