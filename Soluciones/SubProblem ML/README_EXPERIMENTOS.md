# Experimentos PV-SAS

## 1. Copiar el script

Desde la raíz del repositorio `Photovoltaic-generation-forecasting`, copia
`experimento_pv_sas.py` en la raíz (o crea `experimentos/` y ajusta el comando).

## 2. Instalar dependencias

Activa el entorno virtual del proyecto e instala las dependencias:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

El script utiliza `numpy` y `pandas`, ya presentes en las dependencias del proyecto.

## 3. Ejecutar la validación temporal

```bash
python experimento_pv_sas.py \
  --data data/processed/dataset_ID003.csv \
  --out results/pv_sas \
  --slacks 0.01,0.05,0.10
```

La validación usa meses consecutivos de 2014-2015: en cada fold, los meses
anteriores son entrenamiento y el mes siguiente es validación. Solo se admiten
folds con al menos 120 días de entrenamiento.

Se comparan:

- `mandatory`: solo predictores obligatorios;
- `full`: predictores obligatorios y las cuatro variables opcionales;
- `exact`: enumeración de los 16 subconjuntos opcionales;
- `greedy`: selección voraz por correlación y proyección tipo QR.

La holgura `slack` define el umbral de ajuste: el RMSE de entrenamiento del
subconjunto debe ser como máximo `(1 + slack)` veces el RMSE del modelo completo.
Se recomienda comparar 1 %, 5 % y 10 % y elegir una configuración usando solo
la validación 2014-2015. No elegirla mirando 2016 o 2017.

## 4. Archivos generados

- `cv_summary.csv`: comparación agregada de los métodos y holguras.
- `cv_all_subsets.csv`: resultados de los 16 subconjuntos; sirve para construir
  una frontera entre número de variables y RMSE.
- `cv_fold_details.csv`: selección y resultados de cada mes de validación.

## 5. Evaluación de 2016

Una vez elegida una sola holgura con `cv_summary.csv`, ejecutar, por ejemplo:

```bash
python experimento_pv_sas.py \
  --data data/processed/dataset_ID003.csv \
  --out results/pv_sas \
  --slacks 0.05 \
  --test-2016
```

Sustituye `0.05` por la holgura seleccionada en la validación. Este paso entrena
con 2014-2015 y evalúa en 2016.

## 6. Evaluación final de 2017

Solo cuando el procedimiento esté fijado y no vayas a cambiar variables,
holgura ni método, ejecuta una vez:

```bash
python experimento_pv_sas.py \
  --data data/processed/dataset_ID003.csv \
  --out results/pv_sas \
  --slacks 0.05 \
  --test-2016 \
  --final-2017 \
  --final-method exact
```

La selección se congela con 2014-2015; los coeficientes se reajustan con los
datos anteriores a 2017 y se evalúa una sola vez en 2017.

## 7. Interpretación y limitación fundamental

`power_norm` ya es potencia dividida por la capacidad AC. Por eso el RMSE
calculado en esta variable ya está normalizado; el script también lo expresa
como porcentaje (`nRMSE_pct`). Se evalúa únicamente durante horas diurnas,
como establece la planificación del proyecto.

El dataset generado desde `Open-Meteo Archive` contiene meteorología histórica
observada. Por tanto, estas pruebas comparan selección de variables para
reconstrucción/estimación retrospectiva con meteorología realizada. No permiten
afirmar por sí solas la precisión del pronóstico del día siguiente. Para medir
el caso operacional hay que asociar a cada hora objetivo la predicción
meteorológica que realmente habría estado disponible en el instante de emisión
(por ejemplo, pronósticos archivados con su fecha de inicialización).

El bloque `PV-COVER` del artículo no se debe evaluar con costos inventados.
Para un experimento real de Set Cover hace falta definir de forma justificable
el universo de requisitos, qué candidato cubre cada requisito y el costo de
cada candidato. Si el proyecto no dispone de fuentes/sensores con costos o
coberturas diferentes, conviene dejar PV-COVER como variante teórica ilustrativa
u omitir su evaluación empírica.
