from __future__ import annotations

import math
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CPP = HERE / "ejercicio-09.cpp"
SVG_PATH = HERE / "ejercicio-09.svg"
MD_PATH = HERE / "ejercicio-09.md"
COUNTS_PATH = HERE / "ejercicio-09.counts"


def svg_histogram(values: list[float], mean: float, bin_count: int, path: Path) -> None:
    """Escribe un histograma SVG de comparaciones/n, con eje de frecuencias."""
    if not values:
        raise ValueError("No hay mediciones para construir el histograma")

    width, height = 960, 560
    left, right, top, bottom = 90, 30, 45, 85
    plot_w = width - left - right
    plot_h = height - top - bottom
    minimum, maximum = min(values), max(values)
    if math.isclose(minimum, maximum):
        maximum = minimum + 1.0

    bins = [0] * bin_count
    bin_width = (maximum - minimum) / bin_count
    for value in values:
        index = min(bin_count - 1, int((value - minimum) / bin_width))
        bins[index] += 1
    peak = max(bins)
    if peak == 0:
        peak = 1

    def y_coord(count: float) -> float:
        return top + plot_h - count / peak * plot_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="480" y="25" text-anchor="middle" font-family="sans-serif" font-size="19">Distribución de comparaciones por elemento en Quickselect</text>',
    ]

    # Guías horizontales y etiquetas del eje vertical.
    for tick in range(6):
        count = peak * tick / 5
        y = y_coord(count)
        parts.append(
            f'<line x1="{left}" y1="{y:.2f}" x2="{left + plot_w}" y2="{y:.2f}" stroke="#dddddd"/>')
        parts.append(
            f'<text x="{left - 12}" y="{y + 4:.2f}" text-anchor="end" font-family="sans-serif" font-size="11">{count:.0f}</text>')

    bar_w = plot_w / bin_count
    for i, count in enumerate(bins):
        bar_h = count / peak * plot_h
        x = left + i * bar_w
        y = top + plot_h - bar_h
        parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{max(0, bar_w - 0.5):.2f}" height="{bar_h:.2f}" fill="#4c78a8"/>')

    # Ejes.
    parts.append(f'<line x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}" stroke="#222"/>')
    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}" stroke="#222"/>')

    # Media muestral.
    mean_x = left + (mean - minimum) / (maximum - minimum) * plot_w
    parts.append(
        f'<line x1="{mean_x:.2f}" y1="{top}" x2="{mean_x:.2f}" y2="{top + plot_h}" stroke="#e45756" stroke-width="2"/>')
    label_x = min(max(mean_x, left + 48), left + plot_w - 48)
    parts.append(
        f'<text x="{label_x:.2f}" y="{top + 15}" text-anchor="middle" font-family="sans-serif" font-size="12" fill="#a61b1b">media={mean:.3f}</text>')

    for i in range(6):
        value = minimum + i * (maximum - minimum) / 5
        x = left + i * plot_w / 5
        parts.append(
            f'<text x="{x:.2f}" y="{top + plot_h + 22}" text-anchor="middle" font-family="sans-serif" font-size="11">{value:.2f}</text>')

    parts.extend([
        f'<text x="{left + plot_w / 2:.2f}" y="{height - 22}" text-anchor="middle" font-family="sans-serif" font-size="13">Comparaciones / n</text>',
        f'<text transform="translate(22 {top + plot_h / 2:.2f}) rotate(-90)" text-anchor="middle" font-family="sans-serif" font-size="13">Frecuencia de corridas</text>',
        '</svg>',
    ])
    path.write_text("\n".join(parts), encoding="utf-8")


def parse_output(stdout: str):
    mean = minimum = maximum = elapsed = None
    markov = []
    cases = {}

    case_names = {
        "al_azar": "Al azar",
        "ordenada": "Ordenada",
        "todas_iguales": "Todas iguales",
    }
    algorithm_names = {
        "quickselect": "Quickselect",
        "mediana_medianas": "Mediana de las medianas",
        "hibrido": "Híbrido",
    }

    for line in stdout.splitlines():
        fields = line.split()
        if not fields:
            continue
        if fields[0] == "DISTRIBUTION":
            mean, minimum, maximum, elapsed = map(float, fields[1:5])
        elif fields[0] == "MARKOV":
            t, fraction, bound = map(float, fields[1:4])
            markov.append((t, fraction, bound))
        elif fields[0] == "CASE":
            _, case_key, algorithm_key, comparisons, ms, value, oracle = fields
            if int(value) != int(oracle):
                raise AssertionError(
                    f"Selección incorrecta en {case_key}/{algorithm_key}: {value} != {oracle}"
                )
            cases.setdefault(case_key, {})[algorithm_key] = (float(comparisons), float(ms))

    if None in (mean, minimum, maximum, elapsed):
        raise RuntimeError("La salida C++ no contiene el resumen de distribución")
    if len(markov) != 6 or len(cases) != 3:
        raise RuntimeError("La salida C++ está incompleta")

    ordered_cases = []
    for case_key in ("al_azar", "ordenada", "todas_iguales"):
        ordered_cases.append((case_names[case_key], cases[case_key], algorithm_names))
    return mean, minimum, maximum, elapsed, markov, ordered_cases


def write_markdown(mean, minimum, maximum, elapsed, markov, cases) -> None:
    lines = [
        "# Ejercicio 9: Quickselect, mediana de medianas e híbrido",
        "",
        "## (a) Distribución de Quickselect",
        "",
        "Se utilizó una única permutación fija de $n=100\\,000$ claves distintas y se ejecutó Quickselect 10 000 veces. En cada corrida se generó una secuencia nueva de pivotes aleatorios.",
        "",
        f"- Media muestral: **{mean:.4f} comparaciones por elemento**.",
        f"- Mínimo observado: **{minimum:.4f} comparaciones por elemento**.",
        f"- Máximo observado: **{maximum:.4f} comparaciones por elemento**.",
        f"- Tiempo de las 10 000 corridas: **{elapsed:.2f} s**.",
        "",
        "El histograma está en [ejercicio-09.svg](./ejercicio-09.svg). La línea vertical indica la media muestral.",
        "",
        "| $t$ | Fracción observada con $X>t\\bar X$ | Cota de Markov $1/t$ |",
        "|---:|---:|---:|",
    ]
    for t, fraction, bound in markov:
        lines.append(f"| {t:g} | {fraction:.4%} | {bound:.4%} |")

    lines.extend([
        "",
        "Definimos $X=C/n$, donde $C$ es el número de comparaciones de una corrida; $\\bar X$ es la media muestral de esa variable. Markov establece $\\Pr(X\\ge t\\mathbb E[X])\\le 1/t$ para una variable aleatoria no negativa. Como $\\mathbb E[X]$ no se conoce exactamente, la tabla utiliza $\\bar X$ como estimación empírica: es una comparación experimental, no una verificación rigurosa de la cota teórica. La fracción se calcula con la desigualdad estricta $X>t\\bar X$, que está contenida en el evento acotado por Markov cuando se usa la media teórica.",
        "",
        "## (b) Híbrido y análisis de complejidad",
        "",
        "El híbrido ejecuta Quickselect hasta que el contador alcanza o supera $4n$. En ese momento termina la partición que estaba realizando y aplica mediana de las medianas al subarreglo que todavía contiene el rango buscado. Si el rango buscado cae en el bloque de claves iguales, devuelve el pivote directamente.",
        "",
        "**Peor caso.** En cada partición de tres vías, cada elemento se compara con el pivote como máximo dos veces. Por tanto, una partición cuesta a lo sumo $2n$ comparaciones. Antes de la partición que cruza el umbral se han realizado menos de $4n$ comparaciones; después de ella, el total es menor que $6n$. La mediana de las medianas aplicada al subarreglo restante cuesta $O(n)$ en el peor caso, pues ese subarreglo tiene a lo sumo $n$ elementos. Así, el coste total del híbrido está acotado por $6n+O(n)=O(n)$, independientemente de los pivotes aleatorios.",
        "",
        "**Esperanza.** Como el coste está acotado por $O(n)$ para toda secuencia de pivotes, su esperanza también está acotada por $O(n)$. No hace falta apoyarse en la esperanza de Quickselect original.",
        "",
        "## (c) Mediciones",
        "",
        "Se usaron entradas de $n=50\\,000$ elementos. Cada combinación entrada/algoritmo se ejecutó 20 veces; la tabla muestra los promedios de comparaciones y tiempo. Quickselect y el híbrido usan semillas emparejadas en cada repetición. Los tiempos incluyen la copia de la entrada cuando el algoritmo la necesita.",
        "",
        "| Entrada | Algoritmo | Comparaciones promedio | Tiempo promedio (ms) |",
        "|---|---|---:|---:|",
    ])
    for case_name, results, names in cases:
        for algorithm_key in ("quickselect", "mediana_medianas", "hibrido"):
            comparisons, ms = results[algorithm_key]
            lines.append(
                f"| {case_name} | {names[algorithm_key]} | {comparisons:.1f} | {ms:.3f} |"
            )

    lines.extend([
        "",
        "En la entrada con todas las claves iguales, la hipótesis de claves distintas que suele simplificar el análisis clásico de Quickselect no se cumple. Esto no invalida la desigualdad de Markov, que solo requiere una variable aleatoria no negativa con esperanza finita. Además, esta implementación usa partición en tres vías: identifica el bloque de claves iguales y termina en una sola pasada, por lo que el caso sigue costando $O(n)$.",
        "",
        "**Convención de conteo:** se cuenta cada evaluación de una comparación entre dos claves. Por eso una clasificación puede consumir una o dos comparaciones; el contador no se limita a contar elementos inspeccionados.",
        "",
    ])
    MD_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    if not CPP.exists():
        raise FileNotFoundError(f"No se encontró el archivo C++: {CPP}")

    with tempfile.TemporaryDirectory(prefix="ejercicio09-") as temp_dir:
        binary = Path(temp_dir) / "ejercicio-09"
        subprocess.run(
            ["g++", "-O3", "-std=c++17", "-Wall", "-Wextra", str(CPP), "-o", str(binary)],
            check=True,
        )
        completed = subprocess.run(
            [str(binary), str(COUNTS_PATH)],
            check=True,
            text=True,
            capture_output=True,
            cwd=HERE,
        )

    mean, minimum, maximum, elapsed, markov, cases = parse_output(completed.stdout)
    counts = [float(line) for line in COUNTS_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(counts) != 10000:
        raise RuntimeError(f"Se esperaban 10000 mediciones y se encontraron {len(counts)}")

    svg_histogram(counts, mean, 60, SVG_PATH)
    write_markdown(mean, minimum, maximum, elapsed, markov, cases)

    print("n=100000, corridas=10000")
    print(f"media={mean:.4f}, minimo={minimum:.4f}, maximo={maximum:.4f}, tiempo={elapsed:.2f}s")
    for t, fraction, bound in markov:
        print(f"t={t:g}: observada={fraction:.4%}, Markov={bound:.4%}")
    print("\nMediciones de (c):")
    for case_name, results, names in cases:
        print(case_name)
        for algorithm_key in ("quickselect", "mediana_medianas", "hibrido"):
            comparisons, ms = results[algorithm_key]
            print(f"  {names[algorithm_key]}: {comparisons:.1f} comparaciones, {ms:.3f} ms")
    print(f"\nArchivos generados: {MD_PATH.name}, {SVG_PATH.name}, {COUNTS_PATH.name}")


if __name__ == "__main__":
    main()
