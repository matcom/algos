# Selección de predictores meteorológicos para el pronóstico fotovoltaico

Este trabajo extrae y formaliza un subproblema del proyecto
[Photovoltaic Generation Forecasting](https://github.com/ABELNoval/Photovoltaic-generation-forecasting):
seleccionar variables meteorológicas para construir modelos de regresión lineal
dispersa para la generación fotovoltaica.

El proyecto original estudia el pronóstico de generación solar. Aquí se analiza
la decisión combinatoria de conservar el menor número posible de predictores
opcionales sin exceder una tolerancia de error, junto con variantes relacionadas
de cobertura y sus propiedades de complejidad y aproximabilidad.

## Contenido

- [Subproblem.pdf](./Subproblem.pdf): informe con la formulación matemática, las reducciones
  de NP-dureza, el análisis de aproximabilidad y la discusión de los resultados.
- [experimento_pv_sas.py](./experimento_pv_sas.py): experimento reproducible de
  selección exacta y voraz de predictores.
- [README_EXPERIMENTOS.md](./README_EXPERIMENTOS.md): instrucciones detalladas
  para la validación temporal y las evaluaciones de 2016 y 2017.
- [experiments/](./experiments/): resultados CSV y predicciones generados en
  distintas ejecuciones.

## Problema estudiado

La formulación principal busca el subconjunto de menor cardinalidad de
predictores opcionales cuyo error de ajuste no supere una tolerancia relativa
respecto al modelo que utiliza todas las variables opcionales. En el esquema
del proyecto, las variables obligatorias incluyen radiación, nubosidad,
temperatura y codificaciones temporales; las cuatro opcionales son humedad,
viento, presión y precipitación.

El informe formaliza la NP-dureza mediante reducciones polinómicas y analiza
garantías de aproximación para la selección dispersa. También presenta como
variante teórica un problema de cobertura de requisitos meteorológicos y
temporales equivalente a Set Cover. Las garantías y reducciones se apoyan en
resultados conocidos de la literatura y se contextualizan para este problema;
no se presentan como teoremas originales.

## Experimento

El script compara:

- **Modelo obligatorio:** sin predictores opcionales.
- **Modelo completo:** con las cuatro variables opcionales.
- **Selección exacta:** enumera los 16 subconjuntos posibles.
- **Selección voraz:** selección iterativa por correlación y proyección
  ortogonal, inspirada en el algoritmo de Natarajan.

La evaluación utiliza validación temporal expansiva por meses dentro de
2014–2015. Solo se consideran horas diurnas y se descartan folds con menos de
120 días de entrenamiento (configurable). El script también permite evaluar
una selección en 2016 y realizar una evaluación final en 2017 con la selección
congelada.

### Ejecutar

Consulta [README_EXPERIMENTOS.md](./README_EXPERIMENTOS.md) antes de evaluar
2016 o 2017: la holgura y el método deben elegirse usando solo 2014–2015, y
2017 debe reservarse para una única evaluación final. El programa permite
configurar la holgura, el mínimo de días de entrenamiento y las opciones de
evaluación mediante argumentos de línea de comandos.

La ejecución genera:

- `cv_summary.csv`: métricas agregadas de los métodos y holguras.
- `cv_all_subsets.csv`: métricas para los 16 subconjuntos.
- `cv_fold_details.csv`: selección y métricas por fold.
- Archivos de métricas y predicciones para las evaluaciones solicitadas.

## Alcance y limitaciones

Los datos experimentales contienen meteorología histórica observada. Por ello,
los resultados miden selección de variables bajo condiciones meteorológicas
realizadas; por sí solos **no** miden la precisión de un pronóstico operativo
emitido con 24 horas de antelación. Para evaluar ese escenario hacen falta
pronósticos meteorológicos archivados junto con la hora en que estuvieron
disponibles.

El script implementa los experimentos de regresión dispersa; no realiza una
evaluación empírica del modelo PV-COVER/Set Cover. No deben asignarse costos o
coberturas inventados a variables meteorológicas para producir esa evaluación.

La potencia objetivo `power_norm` está normalizada por la capacidad AC; por
tanto, el RMSE ya está normalizado. El script también informa ese valor como
`nRMSE_pct`. Para los detalles metodológicos, resultados y limitaciones,
consulta el [informe](./daa.pdf) y las
[instrucciones experimentales](./README_EXPERIMENTOS.md).