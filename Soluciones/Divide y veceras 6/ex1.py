import sys; sys.path.insert(0, '.')
from capitulo6_funciones import *

def traza(x, y, cuenta, prof=0, nodos=None, padre=None):
    """Igual que karatsuba(umbral=1) pero registra cada llamada: (profundidad, n, x, y, padre)."""
    n = max(len(x), len(y))
    idx = len(nodos)
    nodos.append(dict(prof=prof, n=n, x=a_entero(x), y=a_entero(y), padre=padre, mult=0))
    if n <= 1:
        antes = cuenta[0]
        r = escolar(x, y, cuenta)
        nodos[idx]['mult'] = cuenta[0] - antes
        nodos[idx]['res'] = a_entero(r)
        return r
    n, m, a, b, c, d = partir(x, y)
    ac = traza(a, c, cuenta, prof + 1, nodos, idx)
    bd = traza(b, d, cuenta, prof + 1, nodos, idx)
    s = traza(sumar(a, b), sumar(c, d), cuenta, prof + 1, nodos, idx)
    medio = restar(restar(s, ac), bd)
    r = recortar(sumar(sumar(desplazar(ac, 2 * m), desplazar(medio, m)), bd))
    nodos[idx]['res'] = a_entero(r)
    return r

cuenta = [0]
nodos = []
r = traza(a_digitos(1234), a_digitos(5678), cuenta, nodos=nodos)
print("1234 x 5678 =", a_entero(r), "  esperado", 1234 * 5678, "  mult. de un dígito:", cuenta[0])
print("llamadas totales:", len(nodos))
for i, nd in enumerate(nodos):
    marca = ""
    if nd['padre'] is not None:
        pn = nodos[nd['padre']]['n']
        if nd['n'] > pn / 2: marca = f"   <-- n={nd['n']} > {pn}/2"
    print("  " * nd['prof'] + f"#{i} n={nd['n']}  {nd['x']} × {nd['y']} = {nd['res']}" + (f"  [{nd['mult']} mult]" if nd['n']<=1 else "") + marca)
# versión de la §3 con umbral por defecto, para contrastar la cuenta
c2=[0]; karatsuba(a_digitos(1234), a_digitos(5678), c2); print("cuenta con karatsuba() del capítulo:", c2[0])
# cuántas llamadas de cada tamaño por nivel
from collections import Counter
for p in range(max(nd['prof'] for nd in nodos)+1):
    print("nivel", p, sorted(Counter(nd['n'] for nd in nodos if nd['prof']==p).items()))
