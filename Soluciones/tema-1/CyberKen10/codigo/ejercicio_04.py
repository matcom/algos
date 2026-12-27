"""Ejercicio 4. El contador en la cinta: simulación paso a paso de la máquina."""
import sys
from pathlib import Path

B = "_"
# (estado, símbolo leído) -> (símbolo escrito, movimiento, estado nuevo)
# El número se escribe normal: el bit menos significativo está a la derecha.
DELTA = {
    ("sumar", "1"): ("0", -1, "sumar"),          # acarreo
    ("sumar", "0"): ("1", +1, "volver"),
    ("sumar", B): ("1", +1, "volver"),           # el número crece un bit
    ("volver", "0"): ("0", +1, "volver"),
    ("volver", B): (B, -1, "fin"),               # se pasó del bit menos significativo
}


def incrementar(cinta):
    """Suma 1 a la cinta (dict posición -> símbolo) con el bit menos significativo
    en la posición 0. Devuelve el número de pasos."""
    cabezal, estado, pasos = 0, "sumar", 0
    while estado != "fin":
        escribe, mueve, estado = DELTA[estado, cinta.get(cabezal, B)]
        cinta[cabezal] = escribe
        cabezal += mueve
        pasos += 1
    assert cabezal == 0
    return pasos


def leer(cinta):
    return "".join(cinta[i] for i in sorted(cinta) if cinta[i] != B)


def mi_potencial(bits):
    """Cada uno financia dos pasos cuando el acarreo lo alcance."""
    return 2 * bits.count("1")


def simular(m):
    cinta, costos, amortizados = {0: "0"}, [], []
    phi0 = phi = mi_potencial("0")
    for i in range(1, m + 1):
        c = incrementar(cinta)
        bits = leer(cinta)
        assert int(bits, 2) == i
        costos.append(c)
        nuevo = mi_potencial(bits)
        amortizados.append(c + nuevo - phi)
        assert amortizados[-1] == 4
        phi = nuevo
    assert phi >= phi0 and sum(costos) == 4 * m + phi0 - phi
    return costos, amortizados, phi0, phi


def figura(costos):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = 128
    promedio = [sum(costos[:i]) / i for i in range(1, n + 1)]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.bar(range(1, n + 1), costos[:n], color="#9db8d9", label="pasos de cada incremento")
    ax.plot(range(1, n + 1), promedio, color="#c0392b", label="promedio acumulado")
    ax.set_xlabel("incremento")
    ax.set_ylabel("pasos")
    ax.legend(frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(Path(__file__).resolve().parent.parent / "figuras/ejercicio-04.png", dpi=150)


if __name__ == "__main__":
    print("primeros incrementos:")
    cinta = {0: "0"}
    for _ in range(8):
        antes = leer(cinta)
        c = incrementar(cinta)
        print(f"{antes:>6} → {leer(cinta):<6}{c:>3} pasos")
    print(f"\n{'m':>8}{'total':>10}{'total/m':>9}{'el más caro':>13}")
    for m in [10, 100, 1000, 10_000, 100_000]:
        costos, am, phi0, phi = simular(m)
        print(f"{m:>8}{sum(costos):>10}{sum(costos) / m:>9.3f}{max(costos):>13}")
    print(f"potencial: costo amortizado entre {min(am)} y {max(am)}; "
          f"empieza en {phi0} y termina en {phi}")
    if "--figuras" in sys.argv:
        figura(costos)
