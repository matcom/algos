
import random
import statistics
import time
import csv
import math
import matplotlib.pyplot as plt

N = 10**5
RUNS = 10_000
SEED = 42

random.seed(SEED)

class Counter:
    def __init__(self):
        self.comparisons = 0

    def compare(self, a, b):
        self.comparisons += 1

        if a < b:
            return -1
        elif a > b:
            return 1
        else:
            return 0


def partition3(a, lo, hi, pivot, counter):
    lt = lo
    i = lo
    gt = hi

    while i <= gt:
        c = counter.compare(a[i], pivot)

        if c < 0:
            a[lt], a[i] = a[i], a[lt]
            lt += 1
            i += 1

        elif c > 0:
            a[i], a[gt] = a[gt], a[i]
            gt -= 1

        else:
            i += 1

    return lt, gt


def quickselect(a, k, counter):
    lo = 0
    hi = len(a) - 1

    while lo <= hi:
        pivot = a[random.randint(lo, hi)]

        lt, gt = partition3(a, lo, hi, pivot, counter)

        if k < lt:
            hi = lt - 1

        elif k > gt:
            lo = gt + 1

        else:
            return a[k]

    return None


def insertion_sort(a, lo, hi, counter):
    for i in range(lo + 1, hi + 1):
        value = a[i]
        j = i - 1

        while j >= lo:
            c = counter.compare(a[j], value)

            if c <= 0:
                break

            a[j + 1] = a[j]
            j -= 1

        a[j + 1] = value


def mom_pivot(a, lo, hi, counter):
    size = hi - lo + 1

    if size <= 5:
        insertion_sort(a, lo, hi, counter)
        return a[lo + size // 2]

    medians = []

    start = lo

    while start <= hi:
        end = min(start + 4, hi)

        insertion_sort(a, start, end, counter)

        median_index = start + (end - start) // 2
        medians.append(a[median_index])

        start += 5

    median_counter = Counter()

    median_value = mom_select(
        medians,
        len(medians) // 2,
        median_counter
    )

    counter.comparisons += median_counter.comparisons

    return median_value


def mom_select(a, k, counter):
    lo = 0
    hi = len(a) - 1

    while lo <= hi:
        size = hi - lo + 1

        if size <= 5:
            insertion_sort(a, lo, hi, counter)
            return a[k]

        pivot = mom_pivot(a, lo, hi, counter)

        lt, gt = partition3(a, lo, hi, pivot, counter)

        if k < lt:
            hi = lt - 1

        elif k > gt:
            lo = gt + 1

        else:
            return a[k]

    return None


def median_of_medians(a, k, counter):
    return mom_select(a, k, counter)


def hybrid_select(a, k, counter):
    lo = 0
    hi = len(a) - 1
    budget = 4 * len(a)

    while lo <= hi:
        if counter.comparisons >= budget:
            remaining = a[lo:hi + 1]

            local_counter = Counter()

            result = median_of_medians(
                remaining,
                k - lo,
                local_counter
            )

            counter.comparisons += local_counter.comparisons

            return result

        pivot = a[random.randint(lo, hi)]

        lt, gt = partition3(a, lo, hi, pivot, counter)

        if k < lt:
            hi = lt - 1

        elif k > gt:
            lo = gt + 1

        else:
            return a[k]

    return None


def random_input(n):
    return random.sample(range(n * 10), n)


def sorted_input(n):
    return list(range(n))


def equal_input(n):
    return [7] * n


def experiment_quickselect():
    print("\n" + "=" * 70)
    print("APARTADO (A): QUICKSELECT - 10 000 CORRIDAS")
    print("=" * 70)

    base = random_input(N)
    k = N // 2

    comparisons = []

    for run in range(RUNS):
        a = base.copy()
        counter = Counter()

        quickselect(a, k, counter)

        comparisons.append(counter.comparisons)

        if (run + 1) % 1000 == 0:
            print(f"Corridas completadas: {run + 1}/{RUNS}")

    mean_comparisons = statistics.mean(comparisons)
    mean_normalized = mean_comparisons / N

    normalized = [c / N for c in comparisons]

    print("\nResultados Quickselect:")
    print(f"n: {N}")
    print(f"Corridas: {RUNS}")
    print(f"Media comparaciones: {mean_comparisons:.2f}")
    print(f"Media comparaciones/n: {mean_normalized:.6f}")
    print(f"Minimo: {min(comparisons)}")
    print(f"Maximo: {max(comparisons)}")
    print(f"Desviacion estandar: {statistics.stdev(comparisons):.2f}")

    plt.figure(figsize=(10, 6))

    plt.hist(normalized, bins=50, edgecolor="black")

    plt.xlabel("Comparaciones / n")
    plt.ylabel("Frecuencia")
    plt.title("Distribucion de comparaciones normalizadas de Quickselect")
    plt.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig("quickselect_distribucion.png", dpi=300)
    plt.show()


    t_values = [1.5, 2, 3, 4, 5, 10]

    print("\nComparacion con Markov:")
    print("-" * 65)
    print(f"{'t':>8} {'Empirica':>15} {'Markov':>15}")
    print("-" * 65)

    empirical_tail = []

    for t in t_values:
        threshold = t * mean_comparisons

        probability = sum(
            c > threshold for c in comparisons
        ) / RUNS

        markov_bound = min(1.0, 1.0 / t)

        empirical_tail.append(probability)

        print(
            f"{t:>8.2f} "
            f"{probability:>14.6f} "
            f"{markov_bound:>14.6f}"
        )

    plt.figure(figsize=(9, 6))

    markov_values = [1 / t for t in t_values]

    plt.plot(
        t_values,
        empirical_tail,
        marker="o",
        label="Probabilidad empirica"
    )

    plt.plot(
        t_values,
        markov_values,
        marker="s",
        linestyle="--",
        label="Cota de Markov"
    )

    plt.xlabel("t")
    plt.ylabel("P(C > t * E[C])")
    plt.title("Quickselect: cola empirica frente a Markov")
    plt.legend()
    plt.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig("quickselect_markov.png", dpi=300)
    plt.show()


    with open("quickselect_comparaciones.csv", "w", newline="") as f:
        writer = csv.writer(f)

        writer.writerow(["corrida", "comparaciones", "comparaciones_normalizadas"])

        for i, c in enumerate(comparisons):
            writer.writerow([i + 1, c, c / N])

    return mean_comparisons


def measure_algorithm(algorithm, base, k, repetitions=5):
    comparison_results = []
    time_results = []

    for _ in range(repetitions):
        a = base.copy()
        counter = Counter()

        start = time.perf_counter()

        algorithm(a, k, counter)

        elapsed = time.perf_counter() - start

        comparison_results.append(counter.comparisons)
        time_results.append(elapsed)

    return {
        "comparaciones": statistics.mean(comparison_results),
        "comparaciones_min": min(comparison_results),
        "comparaciones_max": max(comparison_results),
        "tiempo_ms": statistics.mean(time_results) * 1000
    }



def experiment_algorithms():
    print("\n" + "=" * 70)
    print("APARTADO (C): COMPARACION DE ALGORITMOS")
    print("=" * 70)

    algorithms = {
        "Quickselect": quickselect,
        "Mediana de medianas": median_of_medians,
        "Hibrido": hybrid_select
    }

    input_types = {
        "Aleatoria": random_input,
        "Ordenada": sorted_input,
        "Claves iguales": equal_input
    }

    results = []

    for input_name, generator in input_types.items():

        print(f"\nEntrada: {input_name}")
        print("-" * 65)

        base = generator(N)
        k = N // 2

        for algorithm_name, algorithm in algorithms.items():

            result = measure_algorithm(
                algorithm,
                base,
                k,
                repetitions=5
            )

            row = {
                "entrada": input_name,
                "algoritmo": algorithm_name,
                **result
            }

            results.append(row)

            print(
                f"{algorithm_name:25s} | "
                f"Comparaciones: {result['comparaciones']:12.2f} | "
                f"Tiempo: {result['tiempo_ms']:10.3f} ms"
            )


    with open("ejercicio9_resultados.csv", "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "entrada",
                "algoritmo",
                "comparaciones",
                "comparaciones_min",
                "comparaciones_max",
                "tiempo_ms"
            ]
        )

        writer.writeheader()
        writer.writerows(results)


    for input_name in input_types:

        subset = [
            r for r in results
            if r["entrada"] == input_name
        ]

        names = [r["algoritmo"] for r in subset]
        values = [r["comparaciones"] for r in subset]

        plt.figure(figsize=(9, 6))

        plt.bar(names, values)

        plt.ylabel("Comparaciones")
        plt.title(f"Comparaciones - Entrada {input_name}")
        plt.xticks(rotation=15)
        plt.grid(axis="y", alpha=0.3)

        plt.tight_layout()

        filename = (
            "comparaciones_"
            + input_name.lower().replace(" ", "_")
            + ".png"
        )

        plt.savefig(filename, dpi=300)
        plt.show()



if __name__ == "__main__":

    print("EXPERIMENTO EJERCICIO 9")
    print(f"n = {N}")
    print(f"Corridas Quickselect = {RUNS}")

    mean_quickselect = experiment_quickselect()

    experiment_algorithms()

    print("\nExperimentos terminados.")
    print("Archivos generados:")
    print("- quickselect_distribucion.png")
    print("- quickselect_markov.png")
    print("- quickselect_comparaciones.csv")
    print("- ejercicio9_resultados.csv")
    print("- comparaciones_aleatoria.png")
    print("- comparaciones_ordenada.png")
    print("- comparaciones_claves_iguales.png")
