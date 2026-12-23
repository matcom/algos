"""
Qué tan cerca de OPT queda cada cota EN LA RAÍZ (grafo completo), en 100 grafos por celda.
    python3 experimento_08_raiz.py
Imprime una tabla en Markdown (la del §6 de ejercicio-08.md).
"""
import random
import statistics as st

from experimento_08 import arbol_al_azar
from ejercicio_08 import cota_emparejamiento, cota_lp, cota_lp_fraccionaria, grafo_al_azar, vc_bb


def main():
    print("| familia | n | \\|M\\| / OPT | techo(LP) / OPT | LP (sin techo) / OPT | \\|M\\| = OPT | techo(LP) = OPT |")
    print("|---|--:|--:|--:|--:|--:|--:|")
    for fam in ("ralo", "medio", "arbol"):
        for n in (10, 20, 30):
            rng = random.Random(f"raiz-{fam}-{n}")
            rm, rl, rf, em, el = [], [], [], 0, 0
            while len(rm) < 100:
                E = (grafo_al_azar(n, 3 / (n - 1), rng) if fam == "ralo" else
                     grafo_al_azar(n, 0.2, rng) if fam == "medio" else arbol_al_azar(n, rng))
                if not E:
                    continue
                opt = vc_bb(E, cota_emparejamiento)[0]
                m, l, f = cota_emparejamiento(E), cota_lp(E), cota_lp_fraccionaria(E)
                assert m <= f <= opt and l <= opt
                rm.append(m / opt); rl.append(l / opt); rf.append(float(f) / opt)
                em += m == opt; el += l == opt
            print(f"| {fam} | {n} | {st.mean(rm):.3f} | {st.mean(rl):.3f} | {st.mean(rf):.3f} | {em} % | {el} % |")


if __name__ == "__main__":
    main()
