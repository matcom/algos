"""Utilidades comunes para dibujar figuras SVG sin librerías externas."""
import math
import os

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


def ruta_figura(nombre):
    """Ruta donde se guarda una figura: la carpeta figuras/ junto al código."""
    os.makedirs(CARPETA, exist_ok=True)
    return os.path.join(CARPETA, nombre)

AZUL, NARANJA, GRIS, TINTA, VERDE, ROJO = ("#2563eb", "#ea580c", "#9ca3af", "#1f2937",
                                           "#16a34a", "#dc2626")


class Lienzo:
    """Ejes con escala configurable (lineal o logarítmica en base 10)."""

    def __init__(self, ancho, alto, xr, yr, xlog, ylog, margen=(70, 20, 30, 55)):
        self.w, self.h = ancho, alto
        self.izq, self.der, self.arr, self.aba = margen
        self.xr, self.yr, self.xlog, self.ylog = xr, yr, xlog, ylog
        self.partes = []

    def _t(self, v, r, log):
        a, b = r
        if log:
            v, a, b = math.log10(v), math.log10(a), math.log10(b)
        return (v - a) / (b - a)

    def X(self, x):
        return self.izq + self._t(x, self.xr, self.xlog) * (self.w - self.izq - self.der)

    def Y(self, y):
        return self.h - self.aba - self._t(y, self.yr, self.ylog) * (self.h - self.arr - self.aba)

    def linea(self, pts, color, ancho=2.5, guiones=None):
        d = " ".join(f"{self.X(x):.1f},{self.Y(y):.1f}" for x, y in pts)
        g = f' stroke-dasharray="{guiones}"' if guiones else ""
        self.partes.append(f'<polyline points="{d}" fill="none" stroke="{color}" '
                           f'stroke-width="{ancho}"{g}/>')

    def punto(self, x, y, color, r=4.5):
        self.partes.append(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(y):.1f}" r="{r}" '
                           f'fill="{color}"/>')

    def texto(self, x, y, s, color=TINTA, tam=13, ancla="start", dx=0, dy=0, peso="normal"):
        self.partes.append(f'<text x="{self.X(x) + dx:.1f}" y="{self.Y(y) + dy:.1f}" '
                           f'font-size="{tam}" fill="{color}" text-anchor="{ancla}" '
                           f'font-weight="{peso}">{s}</text>')

    def ejes(self, xticks, yticks, xetiq, yetiq):
        x0, x1 = self.izq, self.w - self.der
        y0, y1 = self.h - self.aba, self.arr
        p = self.partes
        for v, s in xticks:
            X = self.X(v)
            p.append(f'<line x1="{X:.1f}" y1="{y1}" x2="{X:.1f}" y2="{y0}" stroke="#e5e7eb"/>')
            p.append(f'<text x="{X:.1f}" y="{y0 + 18}" font-size="12" fill="{TINTA}" '
                     f'text-anchor="middle">{s}</text>')
        for v, s in yticks:
            Y = self.Y(v)
            p.append(f'<line x1="{x0}" y1="{Y:.1f}" x2="{x1}" y2="{Y:.1f}" stroke="#e5e7eb"/>')
            p.append(f'<text x="{x0 - 8}" y="{Y + 4:.1f}" font-size="12" fill="{TINTA}" '
                     f'text-anchor="end">{s}</text>')
        p.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{TINTA}"/>')
        p.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{TINTA}"/>')
        p.append(f'<text x="{(x0 + x1) / 2}" y="{self.h - 12}" font-size="13" fill="{TINTA}" '
                 f'text-anchor="middle">{xetiq}</text>')
        p.append(f'<text x="16" y="{(y0 + y1) / 2}" font-size="13" fill="{TINTA}" '
                 f'text-anchor="middle" transform="rotate(-90 16 {(y0 + y1) / 2})">{yetiq}</text>')

    def guardar(self, nombre):
        with open(ruta_figura(nombre), "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" '
                    f'height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                    f'font-family="Helvetica, Arial, sans-serif">\n'
                    f'<rect width="100%" height="100%" fill="white"/>\n')
            f.write("\n".join(self.partes))
            f.write("\n</svg>\n")


def potencias(a, b, paso=1):
    return [(10.0 ** e, f"10<tspan dy='-6' font-size='9'>{e}</tspan>")
            for e in range(a, b + 1, paso)]


def svg_crudo(nombre, W, H, partes):
    """Escribe un SVG de W x H con fondo blanco y los elementos de `partes`."""
    with open(ruta_figura(nombre), "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
                f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">\n'
                f'<rect width="100%" height="100%" fill="white"/>\n' + "\n".join(partes)
                + "\n</svg>\n")


def texto_svg(x, y, s, tam=13, color=TINTA, ancla="middle", peso="normal"):
    return (f'<text x="{x}" y="{y}" font-size="{tam}" fill="{color}" '
            f'text-anchor="{ancla}" font-weight="{peso}">{s}</text>')


def caja_svg(x, y, w, h, s, relleno="white", borde=TINTA, tam=14, color=TINTA, rx=5):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{relleno}" '
            f'stroke="{borde}" stroke-width="1.5"/>'
            + texto_svg(x + w / 2, y + h / 2 + tam * 0.35, s, tam, color))


def barras_horizontales(nombre, titulo, etiquetas, valores, color=ROJO, ancho_etiq=250):
    """Barras horizontales de porcentajes (0 a 100) con su valor escrito al lado."""
    W, x0, y0, ancho_max = 760, ancho_etiq, 40, 760 - ancho_etiq - 80
    H = y0 + 55 * len(etiquetas) + 15
    p = [texto_svg(x0, 24, titulo, 13, TINTA, "start", "bold")]
    for k, (e, v) in enumerate(zip(etiquetas, valores)):
        y = y0 + k * 55
        w = max(2, ancho_max * v / 100)
        p.append(texto_svg(x0 - 12, y + 24, e, 13, TINTA, "end"))
        p.append(f'<rect x="{x0}" y="{y + 6}" width="{w}" height="28" '
                 f'fill="{color if v else GRIS}"/>')
        p.append(texto_svg(x0 + w + 8, y + 26, f"{v:.1f} %".replace(".", ","), 13, TINTA, "start"))
    p.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{H - 15}" stroke="{TINTA}"/>')
    svg_crudo(nombre, W, H, p)
