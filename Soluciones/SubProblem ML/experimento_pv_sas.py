#!/usr/bin/env python3
"""Experimento de selección dispersa de predictores para el proyecto fotovoltaico.

Ejecutar desde la raíz del repositorio:
  python experimentos_pv_sas.py --data data/processed/dataset_ID003.csv \
      --out results/pv_sas --slacks 0.01,0.05,0.10

El script:
  1. Hace validación temporal expansiva dentro de 2014-2015.
  2. Compara el modelo obligatorio, el modelo completo, la selección exacta
     por enumeración (2^4 subconjuntos) y una selección voraz tipo QR/OMP
     descrita en el artículo.
  3. Opcionalmente evalúa una única configuración en 2016 y, por separado,
     en 2017 cuando se active explícitamente --final-2017.

IMPORTANTE: dataset_ID003.csv usa meteorología histórica observada. Este
experimento estudia selección de predictores bajo condiciones meteorológicas
realizadas; no es, por sí solo, una evaluación operacional de un pronóstico
emitido 24 horas antes. Para eso se necesitan pronósticos meteorológicos
archivados/vintages disponibles al instante de emisión.
"""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

TIME_COL = "timestamp_utc"
TARGET = "power_norm"
DAY_FLAG = "is_day"
MANDATORY = [
    "ghi",
    "cloud_total",
    "cloud_low",
    "cloud_mid",
    "cloud_high",
    "temperature",
    "hour_sin",
    "hour_cos",
    "doy_sin",
    "doy_cos",
]
OPTIONAL = ["humidity", "wind", "pressure", "precipitation"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/processed/dataset_ID003.csv"))
    parser.add_argument("--out", type=Path, default=Path("results/pv_sas"))
    parser.add_argument(
        "--slacks",
        default="0.01,0.05,0.10",
        help="Holguras relativas sobre el RMSE de entrenamiento del modelo completo.",
    )
    parser.add_argument(
        "--test-2016",
        action="store_true",
        help="Evalúa en 2016 una selección obtenida exclusivamente con 2014-2015.",
    )
    parser.add_argument(
        "--final-2017",
        action="store_true",
        help="Evalúa en 2017 una sola configuración; ejecutar solo cuando esté congelada.",
    )
    parser.add_argument(
        "--final-method",
        choices=("exact", "greedy"),
        default="exact",
        help="Método cuya selección de variables se congela para 2017.",
    )
    parser.add_argument(
        "--min-train-days",
        type=int,
        default=120,
        help="Mínimo de días distintos para admitir un fold mensual de validación.",
    )
    return parser.parse_args()


def load_dataset(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"No existe {path}. Ejecuta el script desde la raíz del repositorio "
            "o indica la ruta correcta con --data."
        )
    df = pd.read_csv(path)
    needed = [TIME_COL, TARGET, DAY_FLAG, *MANDATORY, *OPTIONAL]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise ValueError(f"Faltan columnas del esquema del proyecto: {missing}")

    df[TIME_COL] = pd.to_datetime(df[TIME_COL], utc=True, errors="coerce")
    for col in [TARGET, DAY_FLAG, *MANDATORY, *OPTIONAL]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Solo horas diurnas. No se usa is_day como predictor: solo como filtro.
    df = df.loc[df[DAY_FLAG].eq(1) & df[TARGET].notna() & df[TIME_COL].notna()].copy()
    df = df.sort_values(TIME_COL).reset_index(drop=True)
    if df.empty:
        raise ValueError("No quedan observaciones diurnas válidas después del filtrado.")

    years = sorted(df[TIME_COL].dt.year.unique().tolist())
    print(f"Filas diurnas válidas: {len(df):,}")
    print(f"Periodo: {df[TIME_COL].min()} — {df[TIME_COL].max()}")
    print(f"Años disponibles: {years}")
    return df


def fit_scaler(train: pd.DataFrame, valid: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Imputa y estandariza usando exclusivamente estadísticas del train."""
    cols = MANDATORY + OPTIONAL
    medians = train[cols].median(numeric_only=True).fillna(0.0)
    x_train = train[cols].fillna(medians).astype(float)
    x_valid = valid[cols].fillna(medians).astype(float)
    means = x_train.mean(axis=0)
    stds = x_train.std(axis=0, ddof=0).replace(0.0, 1.0).fillna(1.0)
    x_train = ((x_train - means) / stds).replace([np.inf, -np.inf], 0.0).fillna(0.0)
    x_valid = ((x_valid - means) / stds).replace([np.inf, -np.inf], 0.0).fillna(0.0)
    return x_train.to_numpy(dtype=float), x_valid.to_numpy(dtype=float)


def matrices(
    train: pd.DataFrame, other: pd.DataFrame
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    x_train, x_other = fit_scaler(train, other)
    q = len(MANDATORY)
    z_train = np.column_stack([np.ones(len(train)), x_train[:, :q]])
    z_other = np.column_stack([np.ones(len(other)), x_other[:, :q]])
    x_train_optional = x_train[:, q:]
    x_other_optional = x_other[:, q:]
    y_train = train[TARGET].to_numpy(dtype=float)
    y_other = other[TARGET].to_numpy(dtype=float)
    return z_train, x_train_optional, y_train, z_other, x_other_optional, y_other


def fit_predict(
    z_train: np.ndarray,
    x_train: np.ndarray,
    y_train: np.ndarray,
    z_eval: np.ndarray,
    x_eval: np.ndarray,
    support: tuple[int, ...],
) -> tuple[np.ndarray, np.ndarray, float]:
    design_train = np.column_stack([z_train, x_train[:, support]]) if support else z_train
    design_eval = np.column_stack([z_eval, x_eval[:, support]]) if support else z_eval
    coef, *_ = np.linalg.lstsq(design_train, y_train, rcond=None)
    pred_train = design_train @ coef
    pred_eval = design_eval @ coef
    rmse_train = float(np.sqrt(np.mean((y_train - pred_train) ** 2)))
    return pred_train, pred_eval, rmse_train


def rmse(y: np.ndarray, pred: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y - pred) ** 2)))


def metric_row(y: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    errors = pred - y
    mse = float(np.mean(errors**2))
    total = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - float(np.sum(errors**2)) / total if total > 0 else float("nan")
    value_rmse = float(np.sqrt(mse))
    return {
        "n": int(len(y)),
        "MAE": float(np.mean(np.abs(errors))),
        "RMSE": value_rmse,
        # power_norm = potencia/capacidad AC; por tanto RMSE ya está normalizado.
        "nRMSE_pct": 100.0 * value_rmse,
        "R2": r2,
    }


def all_supports() -> list[tuple[int, ...]]:
    return [
        subset
        for size in range(len(OPTIONAL) + 1)
        for subset in itertools.combinations(range(len(OPTIONAL)), size)
    ]


def exact_select(
    z: np.ndarray, x: np.ndarray, y: np.ndarray, slack: float
) -> tuple[tuple[int, ...], float, float]:
    """Enumera los 16 subconjuntos y minimiza cardinalidad sujeto a RMSE <= tau."""
    records = []
    for support in all_supports():
        _, _, train_rmse = fit_predict(z, x, y, z, x, support)
        records.append((support, train_rmse))
    full_rmse = next(value for support, value in records if len(support) == len(OPTIONAL))
    tau = full_rmse * (1.0 + slack) + 1e-12
    feasible = [(support, value) for support, value in records if value <= tau]
    chosen, chosen_rmse = min(feasible, key=lambda item: (len(item[0]), item[1], item[0]))
    return chosen, tau, chosen_rmse


def orthonormal_basis(z: np.ndarray) -> np.ndarray:
    u, singular_values, _ = np.linalg.svd(z, full_matrices=False)
    if len(singular_values) == 0:
        return np.empty((z.shape[0], 0))
    tolerance = max(z.shape) * np.finfo(float).eps * singular_values[0]
    rank = int(np.sum(singular_values > tolerance))
    return u[:, :rank]


def natarajan_greedy(
    z: np.ndarray, x: np.ndarray, y: np.ndarray, epsilon: float
) -> tuple[int, ...]:
    """Implementación numérica del voraz por correlación/proyección tipo QR.

    Primero elimina el espacio generado por las variables obligatorias. Después
    selecciona la columna restante con mayor correlación absoluta con el residuo,
    proyecta las demás columnas y el residuo sobre su complemento ortogonal y
    renormaliza. La solución final se reajusta por mínimos cuadrados.
    """
    q = orthonormal_basis(z)
    b = y - q @ (q.T @ y)
    a = x - q @ (q.T @ x)

    norms = np.linalg.norm(a, axis=0)
    active_original = [j for j, value in enumerate(norms) if value > 1e-12]
    if not active_original:
        return tuple()

    work = a[:, active_original] / norms[active_original]
    residual = b.copy()
    selected: list[int] = []

    while np.linalg.norm(residual) > epsilon + 1e-10 and work.shape[1] > 0:
        correlations = np.abs(work.T @ residual)
        pos = int(np.argmax(correlations))
        direction = work[:, pos]
        original_index = active_original[pos]
        selected.append(original_index)

        residual = residual - direction * float(direction @ residual)

        keep_positions = [j for j in range(work.shape[1]) if j != pos]
        if not keep_positions:
            work = np.empty((len(y), 0))
            active_original = []
            break

        remaining = work[:, keep_positions]
        remaining = remaining - np.outer(direction, direction @ remaining)
        new_norms = np.linalg.norm(remaining, axis=0)
        valid = new_norms > 1e-12
        work = remaining[:, valid] / new_norms[valid]
        active_original = [active_original[j] for j, ok in zip(keep_positions, valid) if ok]

    return tuple(selected)


def make_monthly_folds(df: pd.DataFrame, min_train_days: int):
    dev = df[df[TIME_COL].dt.year.isin([2014, 2015])].copy()
    months = sorted(dev[TIME_COL].dt.to_period("M").unique())
    folds = []
    for month in months:
        month_start = month.start_time.tz_localize("UTC")
        next_month = (month + 1).start_time.tz_localize("UTC")
        train = dev[dev[TIME_COL] < month_start]
        valid = dev[(dev[TIME_COL] >= month_start) & (dev[TIME_COL] < next_month)]
        train_days = train[TIME_COL].dt.floor("D").nunique()
        if train_days >= min_train_days and len(valid) >= 24:
            folds.append((str(month), train.copy(), valid.copy()))
    if not folds:
        raise ValueError(
            "No se pudieron construir folds mensuales en 2014-2015. Comprueba "
            "que el dataset cubra esos años o reduce --min-train-days."
        )
    return folds


def names(support: Iterable[int]) -> str:
    values = [OPTIONAL[j] for j in support]
    return ";".join(values) if values else "(ninguna)"


def run_cv(df: pd.DataFrame, out: Path, slacks: list[float], min_train_days: int) -> None:
    folds = make_monthly_folds(df, min_train_days)
    method_buffers: dict[tuple[float, str], tuple[list[np.ndarray], list[np.ndarray]]] = {}
    subset_buffers: dict[tuple[int, ...], tuple[list[np.ndarray], list[np.ndarray]]] = {}
    fold_rows = []

    for fold_name, train, valid in folds:
        ztr, xtr, ytr, zva, xva, yva = matrices(train, valid)
        # Resultados de los 16 subconjuntos para obtener la frontera exacta.
        for support in all_supports():
            _, pred_valid, train_rmse = fit_predict(ztr, xtr, ytr, zva, xva, support)
            key = support
            subset_buffers.setdefault(key, ([], []))
            subset_buffers[key][0].append(yva)
            subset_buffers[key][1].append(pred_valid)

        # Baseline obligatorio y modelo con las cuatro variables secundarias.
        for method, support in (
            ("mandatory", tuple()),
            ("full", tuple(range(len(OPTIONAL)))),
        ):
            _, pred_valid, _ = fit_predict(ztr, xtr, ytr, zva, xva, support)
            method_buffers.setdefault((0.0, method), ([], []))
            method_buffers[(0.0, method)][0].append(yva)
            method_buffers[(0.0, method)][1].append(pred_valid)

        for slack in slacks:
            exact_support, tau, exact_train_rmse = exact_select(ztr, xtr, ytr, slack)
            _, exact_pred, _ = fit_predict(ztr, xtr, ytr, zva, xva, exact_support)

            greedy_support = natarajan_greedy(ztr, xtr, ytr, tau * np.sqrt(len(ytr)))
            _, greedy_pred, greedy_train_rmse = fit_predict(
                ztr, xtr, ytr, zva, xva, greedy_support
            )

            for method, pred in (("exact", exact_pred), ("greedy", greedy_pred)):
                method_buffers.setdefault((slack, method), ([], []))
                method_buffers[(slack, method)][0].append(yva)
                method_buffers[(slack, method)][1].append(pred)

            fold_rows.append({
                "fold_month": fold_name,
                "slack": slack,
                "train_rows": len(train),
                "validation_rows": len(valid),
                "tau_train_RMSE": tau,
                "exact_features": names(exact_support),
                "exact_n_features": len(exact_support),
                "exact_train_RMSE": exact_train_rmse,
                "exact_validation_RMSE": rmse(yva, exact_pred),
                "greedy_features": names(greedy_support),
                "greedy_n_features": len(greedy_support),
                "greedy_train_RMSE": greedy_train_rmse,
                "greedy_validation_RMSE": rmse(yva, greedy_pred),
            })

    summary_rows = []
    for (slack, method), (ys, preds) in method_buffers.items():
        y = np.concatenate(ys)
        pred = np.concatenate(preds)
        row = {"slack": slack, "method": method}
        row.update(metric_row(y, pred))
        summary_rows.append(row)

    subset_rows = []
    for support, (ys, preds) in subset_buffers.items():
        y = np.concatenate(ys)
        pred = np.concatenate(preds)
        row = {
            "features": names(support),
            "n_features": len(support),
            "support_indices": ",".join(map(str, support)),
        }
        row.update(metric_row(y, pred))
        subset_rows.append(row)

    pd.DataFrame(summary_rows).sort_values(["method", "slack"]).to_csv(
        out / "cv_summary.csv", index=False
    )
    pd.DataFrame(subset_rows).sort_values(["n_features", "RMSE"]).to_csv(
        out / "cv_all_subsets.csv", index=False
    )
    pd.DataFrame(fold_rows).to_csv(out / "cv_fold_details.csv", index=False)

    print("\nValidación temporal 2014-2015 (resultados agregados):")
    print(pd.DataFrame(summary_rows).sort_values(["method", "slack"]).to_string(index=False))
    print(f"\nFolds mensuales utilizados: {len(folds)}")
    print(f"Resultados guardados en: {out.resolve()}")


def choose_on_train(
    train: pd.DataFrame, slack: float
) -> tuple[tuple[int, ...], tuple[int, ...], float, float]:
    ztr, xtr, ytr, _, _, _ = matrices(train, train)
    exact_support, tau, exact_train_rmse = exact_select(ztr, xtr, ytr, slack)
    greedy_support = natarajan_greedy(ztr, xtr, ytr, tau * np.sqrt(len(ytr)))
    return exact_support, greedy_support, tau, exact_train_rmse


def evaluate_holdout(
    train: pd.DataFrame,
    test: pd.DataFrame,
    out: Path,
    slack: float,
    methods: list[tuple[str, tuple[int, ...]]],
    prefix: str,
) -> None:
    ztr, xtr, ytr, zte, xte, yte = matrices(train, test)
    rows = []
    predictions = pd.DataFrame({TIME_COL: test[TIME_COL].astype(str), "actual": yte})
    for method, support in methods:
        _, pred, train_rmse = fit_predict(ztr, xtr, ytr, zte, xte, support)
        row = {"method": method, "features": names(support), "n_features": len(support),
               "train_RMSE": train_rmse, "slack": slack}
        row.update(metric_row(yte, pred))
        rows.append(row)
        predictions[f"prediction_{method}"] = pred
    pd.DataFrame(rows).to_csv(out / f"{prefix}_metrics.csv", index=False)
    predictions.to_csv(out / f"{prefix}_predictions.csv", index=False)
    print(f"\nEvaluación {prefix}:")
    print(pd.DataFrame(rows).to_string(index=False))


def main() -> None:
    args = parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    df = load_dataset(args.data)
    try:
        slacks = sorted({float(v.strip()) for v in args.slacks.split(",") if v.strip()})
    except ValueError as error:
        raise SystemExit("--slacks debe ser una lista como 0.01,0.05,0.10") from error
    if not slacks or any(value < 0 for value in slacks):
        raise SystemExit("Indica al menos una holgura no negativa.")

    run_cv(df, args.out, slacks, args.min_train_days)

    if args.final_2017 and not args.test_2016:
        raise SystemExit("Para proteger la evaluación final, ejecuta --final-2017 junto con --test-2016.")

    if args.test_2016 or args.final_2017:
        if len(slacks) != 1:
            raise SystemExit(
                "Para evaluar 2016/2017 indica una sola holgura, por ejemplo --slacks 0.05. "
                "Primero compara varias holguras usando solo la validación 2014-2015."
            )
        selected_slack = slacks[0]
        train_1415 = df[df[TIME_COL].dt.year.isin([2014, 2015])].copy()
        if train_1415.empty:
            raise SystemExit("No hay datos 2014-2015 para entrenar la selección.")
        exact_support, greedy_support, tau, exact_train_rmse = choose_on_train(
            train_1415, selected_slack
        )
        print("\nSelección congelada con datos 2014-2015:")
        print(f"  slack: {selected_slack:.3f}; tau: {tau:.6f}")
        print(f"  exacta: {names(exact_support)} (RMSE train={exact_train_rmse:.6f})")
        print(f"  voraz:  {names(greedy_support)}")

        if args.test_2016:
            test_2016 = df[df[TIME_COL].dt.year.eq(2016)].copy()
            if test_2016.empty:
                raise SystemExit("No hay filas diurnas del año 2016 en el dataset.")
            methods = [
                ("mandatory", tuple()),
                ("exact", exact_support),
                ("greedy", greedy_support),
                ("full", tuple(range(len(OPTIONAL)))),
            ]
            evaluate_holdout(train_1415, test_2016, args.out, selected_slack,
                             methods, "2016_comparison")

        if args.final_2017:
            # La selección queda congelada; solo se reajustan coeficientes
            # usando todo lo anterior a 2017. No se vuelve a seleccionar.
            if args.final_method == "exact":
                fixed_support = exact_support
            else:
                fixed_support = greedy_support
            train_pre2017 = df[df[TIME_COL].dt.year < 2017].copy()
            test_2017 = df[df[TIME_COL].dt.year.eq(2017)].copy()
            if train_pre2017.empty or test_2017.empty:
                raise SystemExit("No hay datos suficientes para la evaluación final de 2017.")
            evaluate_holdout(
                train_pre2017,
                test_2017,
                args.out,
                selected_slack,
                [(f"final_{args.final_method}", fixed_support)],
                "2017_final_UNA_SOLAVEZ",
            )
            print("\nAVISO: no reajustes variables ni holgura después de consultar 2017.")


if __name__ == "__main__":
    main()
