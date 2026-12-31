# Diseño y Análisis de Algoritmos

Conferencias, ejemplos, notas, ejercicios y más sobre la asignatura Diseño y Análisis de Algoritmos (MatCom, Universidad de La Habana).

Este repositorio es un fork del [repositorio del curso](https://github.com/matcom/algos), y además de su material contiene **mis soluciones** (Darian, `Srdariansitop`) a los ejercicios de los tres temas y al **subproblema** del proyecto, con su **web interactiva**.

## Web del subproblema: cobertura de horas críticas con saturación

**👉 [Abrir la web interactiva](https://srdariansitop.github.io/DAA-Exercises/)**

La web es una maqueta 3D de un barrio de casas que muestra el problema **CCH-S** y lo que demuestran los documentos del proyecto: que es difícil y que se puede aproximar. Con ella se puede:

- **Construir y editar un barrio:** casas, horas críticas, demandas, pesos y qué casas alimentan cada hora.
- **Probar estrategias:** instalar paneles a mano, ejecutar el algoritmo voraz paso a paso, o consultar el óptimo exhaustivo.
- **Comprobar la reducción:** cuando el barrio tiene forma de grafo, se ve que «¿hay cobertura de vértices?» y «¿se alcanza el máximo?» dan siempre la misma respuesta.

Se publica sola en GitHub Pages con cada push que toca su carpeta (`.github/workflows/deploy-demo.yml`). El [manual de uso](Soluciones/subproblema/Srdariansitop/Demo%20Subproblema/Manual%20de%20uso%20de%20la%20web%20CCH-S.pdf) explica cada herramienta.

**El problema.** Con un presupuesto limitado, hay que elegir en qué sitios instalar paneles fotovoltaicos con batería para cubrir la demanda de las horas críticas. El valor de una elección $X$ es

$$f(X) = \sum_{h \in H} w_h \cdot \min\Big\{d_h,\ \sum_{j \in X} a_{jh}\Big\},$$

donde el mínimo expresa la saturación: la energía que supera la demanda de una hora no cuenta. Sale de un proyecto de aprendizaje automático, que pronostica el consumo eléctrico horario de hogares con paneles solares, y generaliza la cobertura máxima.

| Documento | Contenido |
|---|---|
| [Enunciado](Soluciones/subproblema/Srdariansitop/enunciado_cobertura_horas_criticas.pdf) | Modelo, problema formal (optimización y decisión), casos particulares y plan de trabajo |
| [Demostración de NP-completitud](Soluciones/subproblema/Srdariansitop/demostracion_np_completitud.pdf) | Reducción desde cobertura de vértices, con las dos direcciones |
| [Aproximación](Soluciones/subproblema/Srdariansitop/Aproximacion%20CCH-S.pdf) | $f$ monótona y submodular, el voraz como $(1 - 1/e)$-aproximación, óptima salvo P = NP (Feige, 1998), y el caso de intervalos de horas resuelto en tiempo polinomial |
| [Código de la web](Soluciones/subproblema/Srdariansitop/Demo%20Subproblema/) | `index.html`, `css/` y `js/` (modelo, motor de algoritmos y escena 3D) |

## Mis soluciones a los ejercicios

Todas están en [`Soluciones/`](Soluciones/), un tema por carpeta. Dentro de cada clase:

- `ejercicio-NN.md` tiene el enunciado y, debajo de `---`, la solución: demostraciones formales (lemas y teoremas), análisis de complejidad y una conclusión.
- `extra NN/` tiene el `generate.py` del ejercicio, que implementa los algoritmos, los compara con la fuerza bruta y genera las figuras (`figK_*.png`, a veces GIF) y `salida.txt`. Cada número que cita la solución sale de esa salida.

Para regenerar las figuras de un ejercicio:

```bash
python "Soluciones/tema-3/Srdariansitop/9 - Resumen de la Parte III/extra 06/generate.py"
```

### Tema 1: fundamentos

[`Soluciones/tema-1/Srdariansitop/`](Soluciones/tema-1/Srdariansitop/): 14 ejercicios sobre eficiencia, el oficio algorítmico, correctitud, análisis amortizado y cotas mínimas.

### Tema 2: técnicas de diseño

[`Soluciones/tema-2/Srdariansitop/`](Soluciones/tema-2/Srdariansitop/): 112 ejercicios.

| Clase | Tema | Ejercicios |
|---|---|---|
| 1 | [Divide y vencerás y recurrencias](Soluciones/tema-2/Srdariansitop/1%20-%20Divide%20y%20vencer%C3%A1s%20y%20recurrencias/) | 10 |
| 2 | [Divide y vencerás la transformada rápida de Fourier](Soluciones/tema-2/Srdariansitop/2%20-%20Divide%20y%20vencer%C3%A1s%20la%20transformada%20r%C3%A1pida%20de%20Fourier/) | 10 |
| 3 | [Algoritmos aleatorios I Las Vegas y costo esperado](Soluciones/tema-2/Srdariansitop/3%20-%20Algoritmos%20aleatorios%20I%20Las%20Vegas%20y%20costo%20esperado/) | 10 |
| 4 | [Algoritmos golosos con argumentos de intercambio](Soluciones/tema-2/Srdariansitop/4%20-%20Algoritmos%20golosos%20con%20argumentos%20de%20intercambio/) | 11 |
| 5 | [Matroides](Soluciones/tema-2/Srdariansitop/5%20-%20Matroides/) | 11 |
| 6 | [Programación dinámica sobre árboles y subconjuntos](Soluciones/tema-2/Srdariansitop/6%20-%20Programaci%C3%B3n%20din%C3%A1mica%20sobre%20%C3%A1rboles%20y%20subconjuntos/) | 10 |
| 7 | [Optimizaciones de programación dinámica](Soluciones/tema-2/Srdariansitop/7%20-%20Optimizaciones%20de%20programaci%C3%B3n%20din%C3%A1mica/) | 10 |
| 8 | [Flujo máximo Dinic](Soluciones/tema-2/Srdariansitop/8%20-%20Flujo%20m%C3%A1ximo%20Dinic/) | 10 |
| 9 | [Flujo máximo push-relabel](Soluciones/tema-2/Srdariansitop/9%20-%20Flujo%20m%C3%A1ximo%20push-relabel/) | 10 |
| 10 | [Algoritmos aleatorios II Monte Carlo](Soluciones/tema-2/Srdariansitop/10%20-%20Algoritmos%20aleatorios%20II%20Monte%20Carlo/) | 10 |
| 11 | [Resumen de la Parte II](Soluciones/tema-2/Srdariansitop/11%20-%20Resumen%20de%20la%20Parte%20II/) | 10 |

### Tema 3: NP-completitud y aproximación

[`Soluciones/tema-3/Srdariansitop/`](Soluciones/tema-3/Srdariansitop/): 93 ejercicios.

| Clase | Tema | Ejercicios |
|---|---|---|
| 1 | [P, NP y reducciones](Soluciones/tema-3/Srdariansitop/1%20-%20P%2C%20NP%20y%20reducciones/) | 11 |
| 2 | [Cook-Levin SAT y 3-SAT](Soluciones/tema-3/Srdariansitop/2%20-%20Cook-Levin%20SAT%20y%203-SAT/) | 11 |
| 3 | [Reducciones desde 3-SAT a grafos](Soluciones/tema-3/Srdariansitop/3%20-%20Reducciones%20desde%203-SAT%20a%20grafos/) | 10 |
| 4 | [Reducciones a secuencias y números](Soluciones/tema-3/Srdariansitop/4%20-%20Reducciones%20a%20secuencias%20y%20n%C3%BAmeros/) | 11 |
| 5 | [Resolver exacto un problema NP-duro](Soluciones/tema-3/Srdariansitop/5%20-%20Resolver%20exacto%20un%20problema%20NP-duro/) | 10 |
| 6 | [Algoritmos de aproximación](Soluciones/tema-3/Srdariansitop/6%20-%20Algoritmos%20de%20aproximaci%C3%B3n/) | 10 |
| 7 | [TSP métrico y redondeo de programas lineales](Soluciones/tema-3/Srdariansitop/7%20-%20TSP%20m%C3%A9trico%20y%20redondeo%20de%20programas%20lineales/) | 10 |
| 8 | [Esquemas de aproximación](Soluciones/tema-3/Srdariansitop/8%20-%20Esquemas%20de%20aproximaci%C3%B3n/) | 10 |
| 9 | [Resumen de la Parte III](Soluciones/tema-3/Srdariansitop/9%20-%20Resumen%20de%20la%20Parte%20III/) | 10 |

En total son **219 ejercicios resueltos**, más el subproblema.

## Material del curso

### Orientación del Proyecto

- [Proyecto DAA - 2024](Proyectos/2024.md)

### Problemas

- [NP-Completitud](Problems/np.md)

### Evaluaciones

La evaluación del curso es basada en habilidades. El estudiante debe demostrar habilidades generales para el diseño y análisis de algoritmos, así como dominar las técnicas de solución de problemas por las estrategias greedy, programación dinámica, divide & conquer, y algoritmos de aproximación. Además, habilidades para la formalización y demostración de correctitud de algoritmos, demostración de cotas mínimas, y demostración de NP-completitud.

Durante el curso hay tres tipos de evaluaciones formales:

- Examen intrasemestral
- Problemas extraclase
- Proyecto

Los estudiantes que no demuestren las habilidades mínimas del curso al finalizar la evaluación del proyecto, tendrán la oportunidad de presentarse a un examen extraordinario, y un examen mundial, escritos.
