#include <cstdint>
#include <algorithm>
#include <chrono>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using i64 = long long;
using Clock = std::chrono::steady_clock;

// Cada llamada cuenta exactamente una comparación entre claves.
bool less_than(i64 x, i64 y, i64& comparisons) {
    ++comparisons;
    return x < y;
}

void insertion_sort(std::vector<i64>& a, i64& comparisons) {
    for (std::size_t i = 1; i < a.size(); ++i) {
        std::size_t j = i;
        while (j > 0 && less_than(a[j], a[j - 1], comparisons)) {
            std::swap(a[j], a[j - 1]);
            --j;
        }
    }
}

// Selección determinista por mediana de medianas, con grupos de cinco.
i64 median_of_medians(std::vector<i64> a, i64 k, i64& comparisons) {
    const i64 n = static_cast<i64>(a.size());
    if (k < 0 || k >= n) {
        throw std::out_of_range("rango invalido en median_of_medians");
    }

    if (n <= 5) {
        insertion_sort(a, comparisons);
        return a[static_cast<std::size_t>(k)];
    }

    std::vector<i64> medians;
    medians.reserve(static_cast<std::size_t>((n + 4) / 5));
    for (i64 start = 0; start < n; start += 5) {
        const i64 end = std::min(n, start + 5);
        std::vector<i64> group(a.begin() + start, a.begin() + end);
        insertion_sort(group, comparisons);
        medians.push_back(group[(group.size() - 1) / 2]);
    }

    const i64 pivot = median_of_medians(
        medians, (static_cast<i64>(medians.size()) - 1) / 2, comparisons);

    // Partición en < pivot, = pivot y > pivot. Se cuentan ambas
    // comparaciones cuando la primera no permite decidir la clasificación.
    std::vector<i64> less, equal, greater;
    less.reserve(a.size());
    equal.reserve(a.size());
    greater.reserve(a.size());
    for (i64 value : a) {
        if (less_than(value, pivot, comparisons)) {
            less.push_back(value);
        } else if (less_than(pivot, value, comparisons)) {
            greater.push_back(value);
        } else {
            equal.push_back(value);
        }
    }

    if (k < static_cast<i64>(less.size())) {
        return median_of_medians(less, k, comparisons);
    }
    if (k < static_cast<i64>(less.size() + equal.size())) {
        return pivot;
    }
    return median_of_medians(
        greater, k - static_cast<i64>(less.size() + equal.size()), comparisons);
}

// Quickselect aleatorio. Si limit >= 0, activa el híbrido al alcanzar
// o superar el presupuesto, después de terminar la partición en curso.
i64 quickselect(std::vector<i64>& a, i64 k, std::mt19937_64& rng,
                i64& comparisons, i64 limit = -1) {
    const i64 n = static_cast<i64>(a.size());
    if (k < 0 || k >= n) {
        throw std::out_of_range("rango invalido en quickselect");
    }

    i64 lo = 0;
    i64 hi = n;  // intervalo semiabierto [lo, hi)
    const i64 target = k;  // rango absoluto dentro del vector original
    std::uniform_int_distribution<i64> choose_pivot;

    while (lo < hi) {
        // La comprobación previa evita comenzar otra partición si el
        // presupuesto ya se alcanzó en una iteración anterior.
        if (limit >= 0 && comparisons >= limit) {
            std::vector<i64> remaining(a.begin() + lo, a.begin() + hi);
            return median_of_medians(remaining, target - lo, comparisons);
        }

        choose_pivot = std::uniform_int_distribution<i64>(lo, hi - 1);
        const i64 pivot_index = choose_pivot(rng);
        std::swap(a[static_cast<std::size_t>(pivot_index)],
                  a[static_cast<std::size_t>(hi - 1)]);
        const i64 pivot = a[static_cast<std::size_t>(hi - 1)];

        i64 left = lo;
        i64 right = hi - 1;
        i64 i = lo;
        while (i <= right) {
            if (less_than(a[static_cast<std::size_t>(i)], pivot, comparisons)) {
                std::swap(a[static_cast<std::size_t>(left)],
                          a[static_cast<std::size_t>(i)]);
                ++left;
                ++i;
            } else if (less_than(pivot, a[static_cast<std::size_t>(i)], comparisons)) {
                std::swap(a[static_cast<std::size_t>(i)],
                          a[static_cast<std::size_t>(right)]);
                --right;
            } else {
                ++i;
            }
        }

        // Si target cae en el bloque de iguales, la respuesta ya es pivot.
        if (target >= left && target <= right) {
            return pivot;
        }

        // El umbral se revisa tras acabar una partición. Por ello puede
        // sobrepasarse en el coste de esa partición, que es como máximo 2n.
        if (limit >= 0 && comparisons >= limit) {
            if (target < left) {
                std::vector<i64> remaining(a.begin() + lo, a.begin() + left);
                return median_of_medians(remaining, target - lo, comparisons);
            }
            std::vector<i64> remaining(a.begin() + right + 1, a.begin() + hi);
            return median_of_medians(remaining, target - (right + 1), comparisons);
        }

        if (target < left) {
            hi = left;
        } else {
            lo = right + 1;
        }
    }

    // Con un rango k válido, la partición siempre conserva un intervalo
    // no vacío que contiene el rango buscado.
    throw std::logic_error("quickselect termino con intervalo vacio");
}

template <class Function>
std::pair<double, double> measure_repeated(int repetitions, Function run) {
    long double total_comparisons = 0.0L;
    long double total_ms = 0.0L;
    for (int r = 0; r < repetitions; ++r) {
        const auto start = Clock::now();
        const i64 comparisons = run(r);
        const auto stop = Clock::now();
        total_comparisons += comparisons;
        total_ms += std::chrono::duration<double, std::milli>(stop - start).count();
    }
    return {static_cast<double>(total_comparisons / repetitions),
            static_cast<double>(total_ms / repetitions)};
}

int main(int argc, char** argv) {
    try {
        const i64 n = 100000;
        const i64 runs = 10000;
        const i64 case_n = 50000;
        const int case_repetitions = 20;
        const std::string counts_path = (argc >= 2) ? argv[1] : "ejercicio-09.counts";

        // (a) Una única entrada con n claves distintas, reutilizada en
        // todas las corridas; las elecciones aleatorias de pivote cambian.
        std::mt19937_64 master_rng(20261213);
        std::vector<i64> base(static_cast<std::size_t>(n));
        for (i64 i = 0; i < n; ++i) base[static_cast<std::size_t>(i)] = i;
        std::shuffle(base.begin(), base.end(), master_rng);

        std::vector<double> normalized;
        normalized.reserve(static_cast<std::size_t>(runs));
        i64 minimum = (1LL << 62);
        i64 maximum = 0;
        long double sum = 0.0L;
        const auto distribution_start = Clock::now();

        for (i64 run = 0; run < runs; ++run) {
            std::vector<i64> a = base;
            i64 comparisons = 0;
            std::mt19937_64 run_rng(master_rng());
            const i64 result = quickselect(a, n / 2, run_rng, comparisons);
            if (result != n / 2) {
                throw std::runtime_error("Quickselect devolvio una mediana incorrecta");
            }
            normalized.push_back(static_cast<double>(comparisons) / n);
            minimum = std::min(minimum, comparisons);
            maximum = std::max(maximum, comparisons);
            sum += comparisons;
        }

        const double elapsed = std::chrono::duration<double>(
            Clock::now() - distribution_start).count();
        const double mean = static_cast<double>(sum / (runs * n));

        std::ofstream counts_file(counts_path);
        if (!counts_file) {
            throw std::runtime_error("no se pudo abrir el archivo de frecuencias: " + counts_path);
        }
        for (double value : normalized) counts_file << std::setprecision(12) << value << '\n';
        counts_file.close();

        std::cout << std::setprecision(10);
        std::cout << "DISTRIBUTION " << mean << ' '
                  << static_cast<double>(minimum) / n << ' '
                  << static_cast<double>(maximum) / n << ' ' << elapsed << '\n';

        const double thresholds[] = {1.5, 2.0, 3.0, 4.0, 5.0, 8.0};
        for (double t : thresholds) {
            i64 above = 0;
            for (double value : normalized) {
                if (value > t * mean) ++above;
            }
            const double fraction = static_cast<double>(above) / runs;
            std::cout << "MARKOV " << t << ' ' << fraction << ' ' << 1.0 / t << '\n';
        }

        // (c) Tres tipos de entrada. Se repite para amortiguar el ruido
        // temporal; Quickselect e híbrido usan semillas emparejadas.
        std::mt19937_64 case_rng(90210);
        std::vector<i64> random_input(static_cast<std::size_t>(case_n));
        for (i64 i = 0; i < case_n; ++i) random_input[static_cast<std::size_t>(i)] = i;
        std::shuffle(random_input.begin(), random_input.end(), case_rng);

        std::vector<i64> sorted_input(static_cast<std::size_t>(case_n));
        for (i64 i = 0; i < case_n; ++i) sorted_input[static_cast<std::size_t>(i)] = i;
        std::vector<i64> equal_input(static_cast<std::size_t>(case_n), 7);

        const std::vector<std::pair<std::string, const std::vector<i64>*>> cases = {
            {"al_azar", &random_input},
            {"ordenada", &sorted_input},
            {"todas_iguales", &equal_input}
        };

        for (const auto& entry : cases) {
            const std::string& name = entry.first;
            const std::vector<i64>& input = *entry.second;
            const i64 oracle = (name == "todas_iguales") ? 7 : case_n / 2;

            const auto quick_stats = measure_repeated(case_repetitions, [&](int r) {
                std::vector<i64> a = input;
                i64 comparisons = 0;
                std::mt19937_64 rng(8001 + static_cast<std::uint64_t>(r));
                const i64 value = quickselect(a, case_n / 2, rng, comparisons);
                if (value != oracle) throw std::runtime_error("Quickselect incorrecto en (c)");
                return comparisons;
            });

            const auto mom_stats = measure_repeated(case_repetitions, [&](int) {
                i64 comparisons = 0;
                const i64 value = median_of_medians(input, case_n / 2, comparisons);
                if (value != oracle) throw std::runtime_error("Mediana de medianas incorrecta en (c)");
                return comparisons;
            });

            const auto hybrid_stats = measure_repeated(case_repetitions, [&](int r) {
                std::vector<i64> a = input;
                i64 comparisons = 0;
                std::mt19937_64 rng(8001 + static_cast<std::uint64_t>(r));
                const i64 value = quickselect(a, case_n / 2, rng, comparisons, 4 * case_n);
                if (value != oracle) throw std::runtime_error("Hibrido incorrecto en (c)");
                return comparisons;
            });

            std::cout << "CASE " << name << " quickselect "
                      << quick_stats.first << ' ' << quick_stats.second << ' '
                      << oracle << ' ' << oracle << '\n';
            std::cout << "CASE " << name << " mediana_medianas "
                      << mom_stats.first << ' ' << mom_stats.second << ' '
                      << oracle << ' ' << oracle << '\n';
            std::cout << "CASE " << name << " hibrido "
                      << hybrid_stats.first << ' ' << hybrid_stats.second << ' '
                      << oracle << ' ' << oracle << '\n';
        }

        return 0;
    } catch (const std::exception& error) {
        std::cerr << "Error: " << error.what() << '\n';
        return 1;
    }
}
