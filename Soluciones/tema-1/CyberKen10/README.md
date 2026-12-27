# Tema 1: soluciones de los ejercicios

Diseño y Análisis de Algoritmos, MatCom, 2026

Soluciones de los ejercicios del [Resumen de la Parte I](https://github.com/matcom/algos/blob/main/Lectures/2026/tema-1/resumen.md).

| | Ejercicio | Código |
|---|---|---|
| 1 | [La cola, paso a paso](ejercicio-01.md) | [código](codigo/ejercicio_01.py) |
| 2 | [El torneo, paso a paso](ejercicio-02.md) | [código](codigo/ejercicio_02.py) |
| 3 | [Pila con mínimo, y lo que no se puede](ejercicio-03.md) | [código](codigo/ejercicio_03.py) |
| 4 | [El contador en la cinta](ejercicio-04.md) | [código](codigo/ejercicio_04.py) |
| 5 | [Buscar en una matriz ordenada](ejercicio-05.md) | [código](codigo/ejercicio_05.py) |
| 6 | [La mediana de dos arreglos](ejercicio-06.md) | [código](codigo/ejercicio_06.py) |
| 7 | [Dos candidatos y un atajo](ejercicio-07.md) | [código](codigo/ejercicio_07.py) |
| 8 | [Splay sobre las claves en orden](ejercicio-08.md) | [código](codigo/ejercicio_08.py) |
| 9 | [Una mezcla que ahorra una comparación](ejercicio-09.md) | [código](codigo/ejercicio_09.py) |
| 10 | [Ordenar con pocos valores](ejercicio-10.md) | [código](codigo/ejercicio_10.py) |
| 11 | [Tutores de tesis](ejercicio-11.md) | [código](codigo/ejercicio_11.py) |
| 12 | [Buscar un pico, el ciclo completo](ejercicio-12.md) | [código](codigo/ejercicio_12.py) |

## Cómo ejecutar

Hace falta Python 3. Solo las figuras de los ejercicios 4, 7, 8 y 10 usan `matplotlib`.

```bash
python codigo/ejercicio_07.py
python codigo/ejercicio_07.py --figuras
```


Los ejercicios 1 a 7 y 12 verifican los invariantes o potenciales correspondientes en los casos instrumentados. El costo de medir, comprobar y dibujar se excluye del análisis del algoritmo. El ejercicio 8 admite `--rangos` para reproducir la segunda tabla y el 10 compara la salida de la lista con la del árbol AVL.

## Material adicional

- [Aislamiento mínimo con margen](../../sub%20problema%20ML/TU-USUARIO/subproblema.md). Incluye la reducción, el certificado, la garantía y la cota de inaproximabilidad.
- [Resumen de resultados y pruebas adicionales](RESULTADOS.md).
