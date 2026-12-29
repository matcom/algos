# Pregunta 8: 

TAUTOLOGÍA pregunta si una fórmula booleana es verdadera con **toda** asignación. La clase **co-NP** contiene los problemas cuyo complemento está en NP. Demuestra que TAUTOLOGÍA está en co-NP, describiendo el certificado de que una fórmula **no** es tautología. Después, suponiendo que TAUTOLOGÍA es co-NP-completo (todo problema de co-NP se le reduce), demuestra que si TAUTOLOGÍA está en NP, entonces $NP = \text{co-NP}$.

---

**Definiciones.** Una fórmula booleana $\varphi$ con variables $x_1, \dots, x_n$ se escribe como una cadena de tamaño $|\varphi|$, con $n \le |\varphi|$. TAUTOLOGÍA $= \{\varphi : \varphi$ es verdadera con toda asignación$\}$. El complemento de un lenguaje $L$ es $\bar L$, todas las cadenas que no están en $L$, y co-NP $= \{L : \bar L \in \text{NP}\}$.

## TAUTOLOGÍA está en co-NP

Hay que mostrar que $\overline{\text{TAUTOLOGÍA}}$ está en NP. Ese complemento contiene las fórmulas que **no** son tautologías, y también las cadenas que no son fórmulas bien formadas.

**Certificado.** Una asignación $a \in \{0, 1\}^n$ con $\varphi(a) = $ falso.

**Verificador.** $V(x, a)$:

1. Si $x$ no es una fórmula bien formada, acepta. Eso se decide en tiempo polinomial: con una pila se reconoce si la cadena sigue la gramática de las fórmulas.
2. Si $a$ no tiene exactamente $n$ componentes en $\{0, 1\}$, rechaza.
3. Evalúa $\varphi(a)$ de abajo hacia arriba en el árbol de la fórmula, y acepta si y solo si da falso.

**Corrección.**

- *Si $\varphi$ no es tautología*, hay una asignación $a$ con $\varphi(a) = $ falso, y $V$ la acepta.
- *Si $V$ acepta $(\varphi, a)$* para una fórmula bien formada, entonces $\varphi(a) = $ falso, y $\varphi$ no es tautología.
- Las cadenas mal formadas están en el complemento y $V$ las acepta con cualquier certificado.

**Costo.** El certificado tiene $n \le |\varphi|$ bits. Evaluar la fórmula visita cada nodo del árbol una vez: $O(|\varphi|)$. Así que $\overline{\text{TAUTOLOGÍA}} \in$ NP, y TAUTOLOGÍA $\in$ co-NP.

Lo que no se conoce es la otra cosa: un certificado corto de que una fórmula **sí** es tautología. Para eso habría que convencer a alguien de que **todas** las $2^n$ asignaciones la hacen verdadera, y escribir la tabla de verdad no cabe en un polinomio.

**Ejemplo.** $\varphi = (x_1 \land x_2) \lor (\lnot x_1 \lor \lnot x_3)$ no es tautología. El certificado es $a = (1, 0, 1)$: con $x_1 = 1$ y $x_2 = 0$ el primer término es falso, con $x_1 = 1$ y $x_3 = 1$ el segundo también, y $\varphi(a) = $ falso. Es la única fila falsa de las 8.

## Si TAUTOLOGÍA está en NP, entonces NP = co-NP

**Lema.** Si $A \le_p B$ y $B \in$ NP, entonces $A \in$ NP.

*Demostración.* Es el Lema 1 del capítulo, en su versión con NP. Sea $f$ la reducción, calculada en tiempo $p$, y $V_B$ el verificador de $B$, con certificados de largo a lo sumo $q(|y|)$. $V_A(x, c)$ calcula $f(x)$ y corre $V_B(f(x), c)$. Por un lado, $x \in A \iff f(x) \in B \iff$ existe $c$ con $|c| \le q(|f(x)|)$ que $V_B(f(x), \cdot)$ acepta. Por otro, $|f(x)| \le p(|x|)$, así que el certificado mide a lo sumo $q(p(|x|))$ y $V_A$ corre en tiempo polinomial en $|x|$. Aquí se usa el mismo paso que el Lema 1 y el ejercicio 3. $\square$

**Teorema.** Si TAUTOLOGÍA es co-NP-completo y TAUTOLOGÍA $\in$ NP, entonces NP = co-NP.

*Demostración.*

1. *co-NP $\subseteq$ NP.* Sea $A \in$ co-NP. Como TAUTOLOGÍA es co-NP-completo, $A \le_p$ TAUTOLOGÍA. Como TAUTOLOGÍA $\in$ NP, el Lema da $A \in$ NP.
2. *NP $\subseteq$ co-NP.* Sea $A \in$ NP. Por la definición de co-NP, $\bar A \in$ co-NP, porque su complemento, $\bar{\bar A} = A$, está en NP. Por el paso 1, $\bar A \in$ NP. Entonces $A$ es un lenguaje cuyo complemento está en NP, es decir, $A \in$ co-NP.
3. Las dos inclusiones dan NP = co-NP. $\blacksquare$

La hipótesis "co-NP-completo" se usa solo en el paso 1, y basta con su mitad "co-NP-duro": que todo problema de co-NP se reduzca a TAUTOLOGÍA. El paso 2 es pura simetría de las definiciones: la inclusión en un sentido da la otra.

**De dónde sale la completitud.** $\varphi$ es insatisfacible si y solo si $\lnot \varphi$ es tautología, y $\varphi \mapsto \lnot\varphi$ es una reducción de $\overline{\text{SAT}}$ a TAUTOLOGÍA (las cadenas mal formadas se mandan a una no-tautología fija). Como SAT es NP-completo (capítulo 17), todo problema de co-NP se reduce a $\overline{\text{SAT}}$: si $\bar A \le_p$ SAT con $f$, la misma $f$ da $A \le_p \overline{\text{SAT}}$. Así que TAUTOLOGÍA es co-NP-completo, y el teorema dice que encontrar certificados cortos de tautología probaría NP = co-NP, algo que se cree falso.

**Comprobación.** Se generaron 2 400 fórmulas al azar con $n$ de 1 a 8 variables y hasta $3n$ conectivos. En todas, el verificador acepta algún certificado si y solo si la fuerza bruta dice que la fórmula no es tautología, y $\varphi$ es tautología si y solo si $\lnot\varphi$ es insatisfacible. Ningún certificado mal formado fue aceptado, y el verificador visita exactamente un nodo por símbolo de la fórmula (cociente máximo 1.000). Entre esas fórmulas, la fracción de tautologías es 0.120 con $n = 1$ y 0.087 con $n = 8$.

**Conclusión.** Una asignación que hace falsa a $\varphi$ certifica que $\varphi$ no es tautología. Tiene $n$ bits y se comprueba evaluando la fórmula en tiempo lineal, así que TAUTOLOGÍA está en co-NP. Si además estuviera en NP, por ser co-NP-completo todo co-NP se reduciría a un problema de NP y quedaría dentro de NP. Por simetría, NP también quedaría dentro de co-NP, y las dos clases serían iguales.

## Código

`extra 08/generate.py` genera fórmulas al azar, implementa el verificador de no-tautología con conteo de pasos, y lo compara con la fuerza bruta y con la equivalencia "$\varphi$ es tautología si y solo si $\lnot\varphi$ es insatisfacible". La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_certificado.png` (el ejemplo).** La tabla de verdad de $\varphi$, con la única fila falsa, $(1, 0, 1)$, en rojo: es el certificado.

**`fig2_complementos.png` (de dónde sale la completitud).** Por número de variables: la fracción de fórmulas que son tautologías y la de negaciones insatisfacibles, que coinciden, y la fracción media de filas falsas, es decir, de certificados disponibles.
