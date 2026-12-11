**Nombre:** Fabio Víctor Alonso Bañobre

**Grupo:** C-411

**Repositorio:** https://github.com/fabio2k3/simbolicalab.git

## Descripción

**SimbólicaLab: la ley oculta** es un sitio web interactivo que recorre los tres temas de Diseño y Análisis de Algoritmos usando un problema que no se ve en clase: la **regresión simbólica**, es decir, descubrir la fórmula que generó un conjunto de datos (por ejemplo, la tercera ley de Kepler con ruido). El lector recibe datos que siguen una ley desconocida y va construyendo, capítulo a capítulo, un *solver* que la encuentre. Cada herramienta del curso aparece cuando el problema la necesita.

Cada capítulo sigue la misma plantilla (Problema, Algoritmo, Correctitud, Costo, ¿Se puede mejorar?, Laboratorio, Ejercicios) y tiene una capa intuitiva y otra formal desplegable, con demostraciones, contadores de operaciones y experimentos manipulables. El proyecto se organiza en tres actos (I: ¿cuánto cuesta buscar?, II: ¿cómo buscar con astucia?, III: ¿por qué sigue siendo difícil?), un laboratorio libre donde el usuario prueba su propio dataset y un capstone que compara todos los solvers en benchmarks.

### Cómo se ponen en práctica los contenidos de la asignatura

**Tema 1 – Fundamentos.** La regresión simbólica se define con precisión y se construye un enumerador de expresiones que sirve de **oráculo** para comprobar los demás algoritmos. Se estudia la explosión combinatoria del espacio de búsqueda, por qué se cuentan operaciones y no segundos, el modelo RAM frente a la máquina de Turing y el tamaño de la entrada en bits. La correctitud se verifica con invariantes, y el análisis amortizado y las cotas mínimas se aplican a las estructuras del enumerador.

**Tema 2 – Técnicas de diseño.** FFT para detectar frecuencias y proponer términos periódicos (con recurrencias resueltas por el teorema maestro); algoritmos **golosos y matroides** para seleccionar términos, mostrando dónde el goloso es óptimo y dónde falla; **programación dinámica** para hallar la mejor expresión por tamaño, con poda y frente de Pareto entre error y complejidad; y algoritmos probabilistas (Monte Carlo) para decidir equivalencia de expresiones.

**Tema 3 – Intratabilidad.**
- **P, NP y reducciones:** versión de decisión de la regresión simbólica, con su verificador polinomial; y la reducción de la suma de subconjuntos no acotada a la regresión simbólica (Virgolin y Pissis, TMLR 2022), implementada y verificada en ambos sentidos contra un oráculo. Se muestra que la dureza viene de que el tamaño de la fórmula crece exponencialmente con los bits de la entrada (pseudopolinomial frente a bits).
- **Algoritmos exactos:** *branch and bound* para elegir el mejor subconjunto de términos con una cota inferior demostrablemente válida, que además entrega una cota global certificada cuando se agota el presupuesto; *meet-in-the-middle* para la suma de subconjuntos; y el análisis de dónde vive el exponente de la fuerza bruta (ρ = u + 2√(b·t) por nodo, lineal en los datos).
- **Aproximación:** certificados a posteriori (cota inferior calculable del óptimo para cada resultado); la selección de términos bajo presupuesto como **mochila**, con DP, *branch and bound* de cota fraccionaria, FPTAS y golosa de razón 2, y la demostración de que solo equivale a la selección real cuando las columnas son ortogonales (con contraejemplo).
- **Heurísticas sin garantía:** recocido simulado y programación genética, comparados contra un control aleatorio y contra el óptimo exacto, con tasas de éxito, intervalos de Wilson y el análisis de reinicios (1/p corridas esperadas). Se documenta honestamente cuándo ayudan y cuándo no.

### Metodología
Cada algoritmo se contrasta con un oráculo de fuerza bruta, cuenta sus operaciones y viene acompañado de variantes con **errores plantados** que la batería de pruebas debe detectar. Solo para el núcleo del Tema 3 hay 333 pruebas automáticas, además de las de los Temas 1 y 2. Las afirmaciones teóricas citadas se registran con su fuente y su estado.