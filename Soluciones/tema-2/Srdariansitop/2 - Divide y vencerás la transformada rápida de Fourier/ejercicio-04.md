# Pregunta 4: 

Comprueba que 998244353 = 119 · 2^(23) + 1 admite una NTT de tamaño 2^(23) y no de tamaño 2^(24). Halla una raíz de orden 8 en Z_998244353 (los enteros módulo 998244353) y comprueba que su orden es exactamente 8, no un divisor de 8.


---

## Convenciones

$P = 998244353$ y $\mathbb{Z}_P$ son los enteros módulo $P$. Como en la §11, una **NTT de tamaño $N$** (con $N$ potencia de dos) necesita un $\omega \in \mathbb{Z}_P$ de **orden exactamente $N$** ($\omega^N = 1$ y $\omega^k \ne 1$ para $0 < k < N$), y que $N$ sea invertible módulo $P$, para la división de la inversa. Con eso valen las cuatro cosas que la §11 pide de $\omega$: $\omega^N = 1$, potencias $\omega^0, \dots, \omega^{N-1}$ distintas, $\omega^{N/2} = -1$ (por el lema de la §11) y poder dividir entre $\omega^k - 1$ y entre $N$. El **orden** de un $x \ne 0$ es el menor $d \ge 1$ con $x^d = 1$.

Dos hechos que usamos:
- **$P$ es primo.** El script lo comprueba dividiendo por todos los enteros hasta $\lfloor\sqrt P\rfloor = 31\,595$. Entonces $\mathbb{Z}_P$ es un cuerpo.
- **Pequeño teorema de Fermat** (el que usa la §11 para los inversos): $x^{P-1} = 1$ para todo $x \ne 0$ en $\mathbb{Z}_P$.

**Lema 1 (el orden divide).** Si $x \ne 0$ y $x^M = 1$, entonces el orden $d$ de $x$ divide a $M$. En particular, el orden de todo $x \ne 0$ divide a $P - 1$.

*Prueba.* Dividimos: $M = qd + r$ con $0 \le r < d$. Entonces $x^r = x^M (x^d)^{-q} = 1$, y como $d$ es el menor exponente positivo con $x^d = 1$, no puede ser $0 < r < d$: es $r = 0$. Lo segundo sale con $M = P - 1$, por Fermat. $\square$

---

## Comprueba que admite una NTT de tamaño 2^23

**La factorización.** $P - 1 = 998\,244\,352 = 119 \cdot 2^{23}$, con $119 = 7 \cdot 17$ impar. Los primos que dividen a $P - 1$ son $2$, $7$ y $17$, y la mayor potencia de 2 que divide a $P - 1$ es $2^{23}$: $(P-1) \bmod 2^{23} = 0$ y $(P-1) \bmod 2^{24} = 2^{23} = 8\,388\,608$.

**Teorema 1.** $\omega_{23} = 3^{119} \bmod P = 15\,311\,432$ tiene orden exactamente $2^{23}$, y $2^{23}$ es invertible módulo $P$. Por lo tanto $\mathbb{Z}_P$ admite una NTT de tamaño $2^{23}$.

**Demostración.**
1. $\omega_{23}^{2^{23}} = 3^{119 \cdot 2^{23}} = 3^{P-1} = 1$, por Fermat. Por el lema 1, el orden de $\omega_{23}$ divide a $2^{23}$, así que es $2^j$ para algún $j \le 23$.
2. Si fuera $j \le 22$, $2^j$ dividiría a $2^{22}$ y sería $\omega_{23}^{2^{22}} = 1$. Pero el script calcula $\omega_{23}^{2^{22}} = 998\,244\,352 = P - 1 = -1 \ne 1$. Entonces $j = 23$.
3. $2^{23} < P$ y $P$ es primo, así que $\gcd(2^{23}, P) = 1$ y $2^{23}$ tiene inverso; el script lo calcula ($2^{23} \cdot 998\,244\,234 \equiv 1$). $\blacksquare$

No hizo falta el teorema de la raíz primitiva que la §11 cita sin demostrar: basta la cuenta $\omega^{2^{22}} = -1$. (El $g = 3$ sale de `raiz_primitiva` de la §11, pero el argumento solo usa que $3^{(P-1)/2} = -1$.)

---

## Y no de tamaño 2^24

**Teorema 2.** En $\mathbb{Z}_P$ no hay ningún elemento de orden $2^{24}$; por lo tanto no hay NTT de tamaño $2^{24}$ (ni de ningún tamaño $2^e$ con $e \ge 24$).

**Demostración.** Si $\omega$ tuviera orden $2^{24}$, por el lema 1, $2^{24}$ dividiría a $P - 1 = 119 \cdot 2^{23}$, y entonces $2$ dividiría a $119$, que es impar. Para $e \ge 24$ es igual, porque $2^{24} \mid 2^e$. $\blacksquare$

**¿Y si se usa un $\omega$ con $\omega^{2^{24}} = 1$ que no tenga orden exacto?** No sirve. Su orden $2^j$ sería menor que $2^{24}$, así que $\omega^{2^j} = 1$ con $0 < 2^j < 2^{24}$, las potencias $\omega^0, \dots, \omega^{2^{24}-1}$ se repetirían, y los "puntos" de evaluación no serían distintos: el teorema de la §2 y el lema de la suma de la §6 dejan de valer. Por eso el `assert (p - 1) % N == 0` de `multiplicar_ntt` (§11) es exactamente la condición: el script comprueba que vale para $N = 2^{22}$ y $2^{23}$, y falla para $2^{24}$ y $2^{25}$.

En la práctica, esto limita los productos que se pueden hacer con una sola NTT módulo $P$ a $m \le 2^{23} = 8\,388\,608$ coeficientes, además de la condición $c_k < P$ de la §11.

---

## Halla una raíz de orden 8

Como $8 \mid P - 1$, tomamos
$$\omega_8 = 3^{(P-1)/8} \bmod P = 3^{124\,780\,544} \bmod P = 372\,528\,824 .$$
Es también $\omega_{23}^{2^{20}}$ (el script lo comprueba): elevar al cuadrado 20 veces la raíz de orden $2^{23}$, y cada cuadrado divide el orden entre 2, por el lema de la §11.

Sus potencias, calculadas por el script:

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| $\omega_8^k$ | 1 | 372 528 824 | 911 660 635 | 488 723 995 | 998 244 352 | 625 715 529 | 86 583 718 | 509 520 358 | 1 |

---

## Comprueba que su orden es exactamente 8

**Teorema 3.** $\omega_8 = 372\,528\,824$ tiene orden exactamente 8 en $\mathbb{Z}_P$.

**Demostración.**
1. $\omega_8^8 = 3^{P-1} = 1$ por Fermat (y el script lo confirma). Por el lema 1, el orden divide a 8: es 1, 2, 4 u 8.
2. Los tres primeros dividen a 4, así que si el orden fuera alguno de ellos sería $\omega_8^4 = 1$. Pero $\omega_8^4 = 998\,244\,352 = -1 \ne 1$ (porque $P$ es impar, $-1 \ne 1$). Así que el orden es 8. $\blacksquare$

Basta comprobar **una** potencia, $\omega^4$, y no las siete: los divisores propios de 8 dividen todos a 4. En general, $\omega$ tiene orden exactamente $2^e$ si y solo si $\omega^{2^{e-1}} = -1$, que es lo que se usó en el teorema 1. La tabla muestra además lo que dice el lema de la §11: $\omega^4 = -1$, las 8 potencias $\omega^0, \dots, \omega^7$ son distintas, y $\omega^2 = 911\,660\,635$ hace el papel de $i$, porque $(\omega^2)^2 = -1$; tiene orden 4. Las raíces de orden exactamente 8 son las 4 potencias impares, $\omega^1, \omega^3, \omega^5, \omega^7$ (el script calcula el orden de cada una: 8).

**Una NTT de tamaño 8 con esta raíz.** Con la `ntt` de la §11, $\omega_8$ y su inverso $\omega_8^{P-2}$, el producto $(1 + 2x + 3x^2 + 4x^3)(5 + 6x + 7x^2)$ sale $[5, 16, 34, 52, 45, 28]$, igual que con la `ingenua`.

**Conclusión.** $P - 1 = 119 \cdot 2^{23}$ con 119 impar. Como el orden de cualquier elemento divide a $P - 1$ (Fermat y el lema 1), hay elementos de orden $2^{23}$, por ejemplo $3^{119} = 15\,311\,432$, porque su potencia $2^{22}$ es $-1$, pero ninguno de orden $2^{24}$: hay NTT de tamaño $2^{23}$ y no de $2^{24}$. Una raíz de orden 8 es $\omega_8 = 3^{(P-1)/8} = 372\,528\,824$, y su orden es exactamente 8 porque $\omega_8^8 = 1$ y $\omega_8^4 = -1 \ne 1$.

## Código

`extra 04/generate.py` copia `factores_primos`, `raiz_primitiva` y `ntt` de la §11. Comprueba que $P$ es primo, factoriza $P - 1$, construye $\omega_{23}$ y $\omega_8$, calcula las potencias y los órdenes (buscando entre los divisores), el inverso de $2^{23}$, la condición del `assert` de `multiplicar_ntt` para $N = 2^{22}$ a $2^{25}$, y una NTT de tamaño 8 contra la `ingenua`. Todos los números de la solución salen de su salida.

**`fig1_potencias_de_w8.png` (Halla una raíz de orden 8).** Las 8 potencias de $\omega_8$ dispuestas como las raíces octavas de la figura 39 del capítulo, con su valor en $\mathbb{Z}_P$: 1 en verde, $-1 = \omega^4$ en rojo, las de orden 4 ($\omega^2$ y $\omega^6$) en naranja y las de orden exactamente 8 en azul. La disposición en círculo es solo una analogía: en $\mathbb{Z}_P$ no hay geometría, pero el patrón de órdenes es el mismo.

**`fig2_cadena_de_cuadrados.png` (Comprueba que admite una NTT de tamaño 2^23).** El orden de $\omega_{23}^{2^i}$ para $i = 0, \dots, 23$ (en $\log_2$), con el valor de algunos: cada cuadrado divide el orden entre 2, se llega a $-1$ (rojo) en $i = 22$ y a $1$ (verde) en $i = 23$. Los valores en $i = 20$ y $21$ son $\omega_8$ y $\omega_8^2$.

**`fig3_vuelta_completa.gif` (Comprueba que su orden es exactamente 8).** Las potencias $\omega_8^k$ para $k = 0, \dots, 8$, una por fotograma: se pasa por $-1$ en $k = 4$ y se vuelve a 1 recién en $k = 8$.
