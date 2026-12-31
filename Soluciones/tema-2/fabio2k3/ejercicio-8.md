# Solución ejercicio 8 

## Metodología

- Se implementaron ambos algoritmos en python y se probaron cinco tamaños por familia
- Se utilizaron semillas fijas en las generaciones aleatorias y la mediana de tres ejecuciones para medir el tiempo
- Se registraron las fases y aristas examinadas de Dinic, y los empujes, reetiquetados e incrementos de altura de Push-Relabel. 
- Se añadieron contadores del trabajo del relabel global (aristas recorridas en sus dos recorridos en anchura y pasadas sobre los vértices), del gap (vértices recorridos) y de las revisiones de arista al descargar y al reetiquetar, para contar todo el trabajo de Push-Relabel y no solo empujes y reetiquetados
- Se verificó que ambos algoritmos obtuvieran el mismo flujo máximo en las 15 instancias.

## Resultados experimentales

A. Escaleras bipartitas
------------------------

| k | V | E | Flujo máx. | Fases | Aristas examinadas | Pushes totales | Relabels | Incremento alturas | Dinic (ms) | FIFO (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 14 | 21 | 6 | 3 | 220 | 34 | 9 | 34 | 0.0657 | 0.1015 |
| 5 | 32 | 55 | 15 | 5 | 923 | 111 | 34 | 541 | 0.2540 | 0.3542 |
| 7 | 58 | 105 | 28 | 7 | 2,386 | 212 | 60 | 2,379 | 0.6183 | 0.6200 |
| 9 | 92 | 171 | 45 | 9 | 4,873 | 349 | 94 | 4,278 | 1.6180 | 1.4244 |
| 11 | 134 | 253 | 66 | 11 | 8,648 | 522 | 136 | 5,993 | 2.5552 | 2.5058 |

En esta familia, Dinic requiere exactamente k fases. Como V=k^2+k+2, el número de fases crece como Θ(√(V)), aproximándose a la cota de fases de las redes unitarias. Push-Relabel presenta un aumento progresivo de empujes e incrementos de altura.

B. Embudo
----------

| V | E | Flujo máx. | Fases | Aristas examinadas | Pushes totales | Relabels | Gaps | Vértices elevados por gap | Incremento alturas | Dinic (ms) | FIFO (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 213 | 569 | 5 | 4,577 | 239 | 87 | 1 | 43 | 2,522 | 1.1617 | 1.4349 |
| 100 | 423 | 393 | 3 | 5,916 | 483 | 203 | 1 | 89 | 10,050 | 1.5761 | 2.6939 |
| 150 | 631 | 553 | 4 | 11,230 | 798 | 317 | 2 | 130 | 22,844 | 2.9472 | 4.6606 |
| 200 | 842 | 307 | 3 | 11,607 | 1,043 | 338 | 1 | 189 | 40,337 | 3.3855 | 4.8627 |
| 300 | 1,271 | 583 | 3 | 17,746 | 1,648 | 663 | 1 | 273 | 91,108 | 4.5498 | 8.9588 |

En el embudo, Dinic es más rápido en las cinco instancias probadas. Push-Relabel activa la heurística gap en todos los casos, elevando numerosos vértices que dejan de poder alcanzar el sumidero. No obstante, los empujes, reetiquetados e incrementos de altura aumentan considerablemente con el tamaño de la red.

C. Redes aleatorias en capas
-----------------------------

| Capas | V | E | Flujo máx. | Fases | Aristas examinadas | Pushes totales | Relabels | Gaps | Incremento alturas | Dinic (ms) | FIFO (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 20 | 40 | 12 | 1 | 215 | 65 | 19 | 1 | 248 | 0.1192 | 0.1856 |
| 4 | 26 | 46 | 13 | 1 | 286 | 86 | 28 | 1 | 649 | 0.1011 | 0.3514 |
| 5 | 32 | 62 | 9 | 1 | 381 | 74 | 19 | 1 | 988 | 0.1113 | 0.2326 |
| 6 | 38 | 67 | 12 | 1 | 430 | 141 | 40 | 0 | 1,578 | 0.1956 | 0.4586 |
| 7 | 44 | 78 | 8 | 1 | 491 | 120 | 46 | 2 | 2,060 | 0.1744 | 0.6156 |

Dinic resuelve las cinco redes en una sola fase. En esta familia presenta menos operaciones examinadas y menor tiempo que Push-Relabel. Sin embargo, al tratarse de redes aleatorias, estos resultados dependen de la conectividad y de las semillas utilizadas.

## Comparación con las cotas teóricas

**Qué cota se aplica a cada caso**

- Dinic en las escaleras: es una red unitaria (capacidades 1, sin aristas antiparalelas y cada vértice interno con una sola arista de entrada o de salida), así que se aplica O(E√V), con menos de 2√V + 1 fases y O(E) por fase.
- Dinic en el embudo y en las redes en capas: las capacidades son arbitrarias, así que solo se aplica O(V²E) (a lo sumo V - 1 fases, y O(VE) por fase).
- Push-Relabel FIFO en las tres familias: se aplica O(V³) a las operaciones (empujes + reetiquetados). El trabajo de las heurísticas (relabel global y gap) no está en esa cuenta y hay que contarlo aparte: cada relabel global cuesta O(V + E) y cada gap de esta implementación recorre los V vértices.

**Dinic: lo medido contra las cotas**

| Familia | V | E | Fases | 2√V+1 | Aristas examinadas | Exam. / (E√V) | Exam. / (V²E) |
|---|---:|---:|---:|---:|---:|---:|---:|
| escalera | 14 | 21 | 3 | 8.5 | 220 | 2.80 | 5.3e-2 |
| escalera | 32 | 55 | 5 | 12.3 | 923 | 2.97 | 1.6e-2 |
| escalera | 58 | 105 | 7 | 16.2 | 2,386 | 2.98 | 6.8e-3 |
| escalera | 92 | 171 | 9 | 20.2 | 4,873 | 2.97 | 3.4e-3 |
| escalera | 134 | 253 | 11 | 24.2 | 8,648 | 2.95 | 1.9e-3 |
| embudo | 50 | 213 | 5 | 15.1 | 4,577 | 3.04 | 8.6e-3 |
| embudo | 100 | 423 | 3 | 21.0 | 5,916 | 1.40 | 1.4e-3 |
| embudo | 150 | 631 | 4 | 25.5 | 11,230 | 1.45 | 7.9e-4 |
| embudo | 200 | 842 | 3 | 29.3 | 11,607 | 0.97 | 3.4e-4 |
| embudo | 300 | 1271 | 3 | 35.6 | 17,746 | 0.81 | 1.6e-4 |
| capas | 20 | 40 | 1 | 9.9 | 215 | 1.20 | 1.3e-2 |
| capas | 26 | 46 | 1 | 11.2 | 286 | 1.22 | 9.2e-3 |
| capas | 32 | 62 | 1 | 12.3 | 381 | 1.09 | 6.0e-3 |
| capas | 38 | 67 | 1 | 13.3 | 430 | 1.04 | 4.4e-3 |
| capas | 44 | 78 | 1 | 14.3 | 491 | 0.95 | 3.3e-3 |

**Push-Relabel FIFO: las operaciones de la cota O(V³)**

| Familia | V | Empujes + subidas locales | Op. / V² | Op. / V³ | Subida total de alturas / V² |
|---|---:|---:|---:|---:|---:|
| escalera | 14 | 42 | 0.21 | 1.5e-2 | 0.17 |
| escalera | 32 | 143 | 0.14 | 4.4e-3 | 0.53 |
| escalera | 58 | 270 | 0.08 | 1.4e-3 | 0.71 |
| escalera | 92 | 441 | 0.05 | 5.7e-4 | 0.51 |
| escalera | 134 | 656 | 0.04 | 2.7e-4 | 0.33 |
| embudo | 50 | 324 | 0.13 | 2.6e-3 | 1.01 |
| embudo | 100 | 683 | 0.07 | 6.8e-4 | 1.00 |
| embudo | 150 | 1,112 | 0.05 | 3.3e-4 | 1.02 |
| embudo | 200 | 1,379 | 0.03 | 1.7e-4 | 1.01 |
| embudo | 300 | 2,308 | 0.03 | 8.5e-5 | 1.01 |
| capas | 20 | 83 | 0.21 | 1.0e-2 | 0.62 |
| capas | 26 | 112 | 0.17 | 6.4e-3 | 0.96 |
| capas | 32 | 92 | 0.09 | 2.8e-3 | 0.96 |
| capas | 38 | 179 | 0.12 | 3.3e-3 | 1.09 |
| capas | 44 | 164 | 0.08 | 1.9e-3 | 1.06 |

**Push-Relabel FIFO: todo el trabajo medido, comparado con Dinic**

| Familia | V | Revisiones de arista | Relabel global | Gap | Trabajo total de Push-Relabel | Aristas examinadas por Dinic | Push-Relabel / Dinic |
|---|---:|---:|---:|---:|---:|---:|---:|
| escalera | 14 | 85 | 99 | 0 | 184 | 220 | 0.84 |
| escalera | 32 | 319 | 513 | 0 | 832 | 923 | 0.90 |
| escalera | 58 | 597 | 921 | 0 | 1,518 | 2,386 | 0.64 |
| escalera | 92 | 987 | 1,543 | 0 | 2,530 | 4,873 | 0.52 |
| escalera | 134 | 1,486 | 2,341 | 0 | 3,827 | 8,648 | 0.44 |
| embudo | 50 | 2,184 | 1,932 | 50 | 4,166 | 4,577 | 0.91 |
| embudo | 100 | 4,570 | 5,013 | 200 | 9,783 | 5,916 | 1.65 |
| embudo | 150 | 7,551 | 7,449 | 300 | 15,300 | 11,230 | 1.36 |
| embudo | 200 | 8,198 | 6,188 | 400 | 14,786 | 11,607 | 1.27 |
| embudo | 300 | 15,482 | 15,057 | 600 | 31,139 | 17,746 | 1.75 |
| capas | 20 | 242 | 159 | 20 | 421 | 215 | 1.96 |
| capas | 26 | 293 | 360 | 26 | 679 | 286 | 2.37 |
| capas | 32 | 271 | 230 | 32 | 533 | 381 | 1.40 |
| capas | 38 | 479 | 517 | 0 | 996 | 430 | 2.32 |
| capas | 44 | 516 | 586 | 88 | 1,190 | 491 | 2.42 |

En la última tabla, "Revisiones de arista" son las aristas que se miran al descargar un vértice y al reetiquetarlo, "Relabel global" son las aristas recorridas en sus dos recorridos en anchura más tres pasadas sobre los V vértices por llamada, y "Gap" son los V vértices recorridos cada vez que se ejecuta el bucle del gap. El trabajo total es la suma de las tres columnas y es el que corresponde comparar con las aristas examinadas de Dinic.

**Qué tan cerca queda lo medido**

- Dinic en escaleras: es el único caso donde la cota se ve de cerca. Las fases son exactamente k, que es entre 0.8 y 0.95 veces √V, es decir cerca de la mitad de 2√V + 1. Las aristas examinadas son entre 2.8 y 3.0 veces E√V para todos los tamaños, así que el crecimiento es Θ(E√V) con una constante pequeña.
- Dinic en embudo y en capas: la cota O(V²E) queda muy lejos. Hace entre 3 y 5 fases en el embudo (la cota permite V - 1, hasta 299) y 1 fase en las capas, y examina entre 5 y 21 veces E aristas, que es un 0.02 % o menos de V²E en el embudo con V = 300. Aquí la cota describe el peor caso, no estas redes.
- Push-Relabel FIFO, operaciones de la cota: quedan entre 0.03 V² y 0.21 V², muy por debajo de V³ (entre 8e-5 V³ y 1.5e-2 V³). La subida total de alturas es la excepción: en el embudo vale casi exactamente V² y en las capas entre 0.6 V² y 1.1 V², es decir, alrededor de la mitad del tope 2V² que usa la demostración.
- Push-Relabel FIFO, trabajo total contra Dinic: en las escaleras hace entre 0.44 y 0.90 veces el trabajo de Dinic (menos que Dinic), en el embudo entre 0.91 y 1.75 veces y en las capas entre 1.40 y 2.42 veces. El relabel global aporta entre el 38 % y el 62 % del trabajo total de Push-Relabel y el gap, a lo sumo el 7 %. Esto concuerda con los tiempos en el embudo y en las capas, donde Dinic es más rápido, pero no en las escaleras: allí Push-Relabel hace menos trabajo contado y aun así no es más rápido en los tamaños pequeños, porque cada operación de Python pesa distinto.

## Análisis

En las escaleras bipartitas, Dinic presenta un crecimiento del número de fases acorde con √V, y resulta más rápido en los tamaños pequeños. En los dos tamaños mayores, Push-Relabel obtiene tiempos ligeramente inferiores.

En los embudos, Dinic es más rápido en todas las instancias medidas. Push-Relabel activa el gap en todos los casos, elevando vértices que ya no pueden alcanzar el sumidero, pero las subidas de altura aumentan con V (casi V²) y el relabel global aporta cerca de la mitad de su trabajo total (48 % con V = 300).

En las redes aleatorias en capas, Dinic resulta más eficiente en las instancias generadas, ya que alcanza el flujo máximo en una sola fase. Push-Relabel necesita más empujes y reetiquetados. Estas redes son aleatorias con una sola semilla por tamaño, así que el resultado depende de la conectividad y de las semillas utilizadas.

**Por qué los conteos son más fiables que los segundos**

Las cotas cuentan operaciones en un modelo de máquina, no segundos, así que solo los conteos se pueden comparar con ellas. Los conteos no dependen del hardware, del sistema operativo ni de la carga de la máquina. Los tiempos, en cambio, aquí son de unos pocos milisegundos en Python, donde pesan más el intérprete, la asignación de memoria y las constantes de implementación que el algoritmo. Además, un conteo solo es fiable si cuenta todo el trabajo: los empujes y reetiquetados de Push-Relabel no incluyen el relabel global ni el gap, y por eso añadí contadores que los miden y comparé el trabajo total con las aristas de Dinic.

No medimos Push-Relabel sin heurísticas, así que no se puede afirmar cuánto trabajo ahorran el relabel global y el gap. Lo que sí muestran los datos es que la estructura de la red decide el rendimiento y que las cotas describen el peor caso, no el comportamiento observado en estas instancias.